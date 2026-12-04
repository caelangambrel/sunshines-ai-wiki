#!/usr/bin/env python3
"""Sunshine's AI Wiki: deterministic vault tools. Standard library only, Python 3.9+.

Usage (run from the vault root, or pass --vault PATH):
  python3 scripts/vault.py manifest   # record SHA-256 of new raw files and attachments
  python3 scripts/vault.py lint       # report problems; exit 1 if any error
  python3 scripts/vault.py index      # rebuild items/INDEX.md from item frontmatter
  python3 scripts/vault.py find TEXT  # search frontmatter, alt text and bodies (knows photo = picture = pic ...)
  python3 scripts/vault.py open [--from NAME] [--save]  # list open items; --save writes it to outputs/

The script never edits anything in raw/ and never deletes a file.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import sys
from pathlib import Path
from urllib.parse import unquote

SKIP_DIRS = {".obsidian", ".git", ".trash", "node_modules", "templates", "scripts"}
MANIFEST = Path("_meta/raw-manifest.json")
BASE_FIELDS = ["type", "title", "created", "updated", "tags"]
REQUIRED = {
    "raw": ["source_app", "from", "sent_at", "collected_at"],
    "item": ["kind", "status", "from", "source_app", "sent_at", "raw"],
    "person": ["aliases", "relationship"],
    "org": ["aliases"],
    "concept": ["sources"],
    "topic": ["sources"],
    "place": ["sources"],
    "project": ["status", "outcome"],
    "area": ["status"],
    "output": ["sources"],
    "meta": [],
}
ITEM_KINDS = {"ask", "idea", "task", "promise", "decision", "info"}
ITEM_STATUSES = ["inbox", "todo", "doing", "waiting", "someday", "done", "dropped"]
OPEN_STATUSES = {"inbox", "todo", "doing", "waiting", "someday"}
LINK_RE = re.compile(r"(!?)\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
WIKILINK_RE = re.compile(r"!?\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|[^\]]*)?\]\]")
CODE_RE = re.compile(r"```.*?```|`[^`\n]*`", re.S)
COMMENT_RE = re.compile(r"<!--.*?-->", re.S)
# Words people use for the same thing. A search term matches if any word in its group is found.
SYNONYMS = [
    {"photo", "photos", "picture", "pictures", "pic", "pics", "image", "images", "img", "screenshot",
     "screenshots", "screen", "shot", "jpg", "jpeg", "png", "heic"},
    {"video", "videos", "clip", "clips", "mov", "mp4", "recording"},
    {"file", "files", "attachment", "attachments", "doc", "document", "pdf"},
    {"text", "texts", "sms", "imessage", "message", "messages", "msg"},
    {"email", "emails", "mail", "gmail", "outlook"},
    {"ask", "asks", "asked", "request", "requested", "todo", "task", "tasks"},
    {"idea", "ideas", "suggestion", "suggested", "proposal"},
    {"setup", "set-up", "set up", "setting up", "layout", "arrangement"},
]
PLACEHOLDER_QUOTES = {"Sender's words, verbatim, copied from the raw file."}
TYPE_RANK = {"item": 0, "project": 1, "person": 2, "org": 2, "concept": 2, "topic": 2, "place": 2,
             "output": 3, "raw": 4}


# ---------- frontmatter ----------

def parse_scalar(v: str):
    v = v.strip()
    if v == "":
        return ""
    if v.startswith("[") and v.endswith("]"):
        inner = v[1:-1].strip()
        if not inner:
            return []
        return [parse_scalar(x) for x in split_list(inner)]
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
        return v[1:-1]
    return v


def split_list(s: str):
    out, buf, q = [], "", None
    for ch in s:
        if q:
            buf += ch
            if ch == q:
                q = None
        elif ch in "\"'":
            q = ch
            buf += ch
        elif ch == ",":
            out.append(buf.strip())
            buf = ""
        else:
            buf += ch
    if buf.strip():
        out.append(buf.strip())
    return out


def read_note(path: Path):
    """Return (frontmatter dict or None, body, error or None). Handles the flat YAML this recipe uses."""
    text = path.read_text(encoding="utf-8", errors="replace")
    if not text.startswith("---"):
        return None, text, None
    lines = text.split("\n")
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        return None, text, "frontmatter is not closed with ---"
    fm, key = {}, None
    for raw in lines[1:end]:
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if raw.startswith((" ", "\t")) and key is not None:
            s = raw.strip()
            if s.startswith("- "):
                if not isinstance(fm.get(key), list):
                    fm[key] = []
                fm[key].append(parse_scalar(s[2:]))
            continue
        m = re.match(r"^([A-Za-z0-9_\-]+):(.*)$", raw)
        if not m:
            return fm, "\n".join(lines[end + 1:]), f"cannot parse frontmatter line: {raw!r}"
        key = m.group(1)
        val = m.group(2)
        val = re.sub(r"\s+#.*$", "", val) if not val.strip().startswith(("\"", "'")) else val
        fm[key] = parse_scalar(val)
    return fm, "\n".join(lines[end + 1:]), None


def empty(v) -> bool:
    return v is None or v == "" or v == []


def norm(text: str) -> str:
    """Lowercase, straight quotes, markdown emphasis removed, whitespace collapsed: for quote matching."""
    text = text.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
    text = re.sub(r"[*_]", "", text)
    return re.sub(r"\s+", " ", text).strip().lower()


def original_quotes(body: str):
    """Blockquote lines under the '## Original' heading of an item (callouts and placeholders skipped)."""
    m = re.search(r"^## Original\s*$(.*?)(?=^## |\Z)", body, re.M | re.S)
    if not m:
        return []
    out = []
    for line in m.group(1).splitlines():
        if line.startswith(">"):
            q = line.lstrip(">").strip()
            if q and not q.startswith("[!") and q not in PLACEHOLDER_QUOTES:
                out.append(q)
    return out


# ---------- walking ----------

def iter_files(root: Path):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS and not d.startswith("."))
        for f in sorted(filenames):
            if f.startswith("."):
                continue
            yield Path(dirpath) / f


def md_files(root: Path):
    return [p for p in iter_files(root) if p.suffix == ".md"]


def rel(root: Path, p: Path) -> str:
    return p.relative_to(root).as_posix()


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_manifest(root: Path) -> dict:
    p = root / MANIFEST
    if not p.exists():
        return {"version": 1, "files": {}}
    return json.loads(p.read_text(encoding="utf-8"))


def raw_payloads(root: Path):
    raw = root / "raw"
    if not raw.exists():
        return []
    return [p for p in iter_files(raw) if p.name != "README.md"]


# ---------- commands ----------

def cmd_manifest(root: Path, args) -> int:
    man = load_manifest(root)
    files = man.setdefault("files", {})
    added, changed = [], []
    today = dt.date.today().isoformat()
    for p in raw_payloads(root):
        r = rel(root, p)
        h = sha256(p)
        if r not in files:
            files[r] = {"sha256": h, "recorded": today}
            added.append(r)
        elif files[r]["sha256"] != h:
            changed.append(r)
    (root / MANIFEST).write_text(json.dumps(man, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"manifest: {len(added)} new raw files recorded, {len(files)} total")
    for r in changed:
        print(f"ERROR raw file changed since it was recorded (not updated): {r}")
    return 1 if changed else 0


def resolve_link(root: Path, src: Path, target: str):
    target = unquote(target.split("#", 1)[0])
    if not target or re.match(r"^[a-z][a-z0-9+.\-]*:", target, re.I):
        return None  # anchor-only or external URL
    base = root if target.startswith("/") else src.parent
    return (base / target.lstrip("/")).resolve()


def cmd_lint(root: Path, args) -> int:
    errors, warns = [], []
    today = dt.date.today()
    notes = md_files(root)
    by_name = {}
    inbound = {rel(root, p): 0 for p in notes}
    parsed = {}

    for p in notes:
        by_name.setdefault(p.name.lower(), []).append(rel(root, p))
        fm, body, err = read_note(p)
        parsed[p] = (fm, body)
        r = rel(root, p)
        if err:
            errors.append(f"{r}: {err}")
        if fm is None:
            if not r.startswith("00-inbox/") and p.name not in {"CLAUDE.md", "GEMINI.md"}:
                warns.append(f"{r}: no frontmatter")
            continue
        t = fm.get("type")
        if t not in REQUIRED:
            errors.append(f"{r}: unknown or missing type: {t!r}")
            continue
        for k in BASE_FIELDS + REQUIRED[t]:
            if k not in fm:
                errors.append(f"{r}: missing field '{k}'")
        if t == "item":
            for k in ["from", "source_app", "sent_at", "raw"]:
                if k in fm and empty(fm[k]):
                    errors.append(f"{r}: item has no provenance: '{k}' is empty")
            if fm.get("kind") and fm["kind"] not in ITEM_KINDS:
                warns.append(f"{r}: unusual kind '{fm['kind']}'")
            st = fm.get("status")
            if st and st not in ITEM_STATUSES:
                errors.append(f"{r}: unknown status '{st}'")
            raw_ref = str(fm.get("raw") or "")
            # Vault-root path is the convention; a path relative to the note also works.
            if raw_ref and not (root / raw_ref).exists() and not (p.parent / raw_ref).exists():
                errors.append(f"{r}: raw file not found: {raw_ref}")
            for a in fm.get("attachments") or []:
                if a and not (root / str(a)).exists():
                    errors.append(f"{r}: attachment not found: {a}")
            upd = str(fm.get("updated") or "")[:10]
            try:
                age = (today - dt.date.fromisoformat(upd)).days
            except ValueError:
                age = None
            if age is not None and st in OPEN_STATUSES - {"someday"} and age > 30:
                warns.append(f"{r}: open item untouched for {age} days")
            if age is not None and st == "waiting" and age > 7:
                warns.append(f"{r}: waiting for {age} days, nudge someone?")
            if st == "done" and empty(fm.get("done_at")):
                warns.append(f"{r}: done but done_at is empty")

    # grounding: every line quoted under "## Original" in an item must be in its raw file
    for p, (fm, body) in parsed.items():
        if not fm or fm.get("type") != "item" or empty(fm.get("raw")):
            continue
        raw_path = root / str(fm["raw"])
        if not raw_path.exists():
            continue
        raw_text = norm(raw_path.read_text(encoding="utf-8", errors="replace"))
        for q in original_quotes(body):
            if norm(q) not in raw_text:
                errors.append(f"{rel(root, p)}: quote not found in its raw file: {q[:70]!r}")

    # links
    for p, (fm, body) in parsed.items():
        r = rel(root, p)
        text = CODE_RE.sub("", COMMENT_RE.sub("", body))
        for m in LINK_RE.finditer(text):
            dest = resolve_link(root, p, m.group(3))
            if dest is None:
                continue
            if not dest.exists():
                errors.append(f"{r}: broken link -> {m.group(3)}")
                continue
            try:
                inbound[rel(root, dest)] = inbound.get(rel(root, dest), 0) + 1
            except ValueError:
                warns.append(f"{r}: link leaves the vault -> {m.group(3)}")
        for m in WIKILINK_RE.finditer(text):
            name = m.group(1).strip().split("/")[-1].lower()
            cands = by_name.get(name if name.endswith(".md") else name + ".md", [])
            if not cands and not (root / m.group(1).strip()).exists():
                errors.append(f"{r}: broken wikilink -> [[{m.group(1)}]]")
            elif len(cands) > 1:
                errors.append(f"{r}: ambiguous wikilink [[{m.group(1)}]] -> {cands}")
            elif cands:
                inbound[cands[0]] = inbound.get(cands[0], 0) + 1

    # raw immutability
    man = load_manifest(root).get("files", {})
    for p in raw_payloads(root):
        r = rel(root, p)
        if r not in man:
            warns.append(f"{r}: raw file not in manifest (run: vault.py manifest)")
        elif man[r]["sha256"] != sha256(p):
            errors.append(f"{r}: RAW FILE CHANGED after it was recorded")
    for r in man:
        if not (root / r).exists():
            errors.append(f"{r}: raw file in manifest is missing")

    # duplicates and orphans
    for name, paths in by_name.items():
        if len(paths) > 1 and name not in {"readme.md", "index.md"}:
            warns.append(f"duplicate basename {name}: {paths}")
    for r, n in inbound.items():
        if n == 0 and not r.startswith(("raw/", "00-inbox/", "items/")) and Path(r).name not in {"HOME.md", "AGENTS.md", "CLAUDE.md", "GEMINI.md", "README.md", "INDEX.md"}:
            warns.append(f"{r}: orphan (nothing links here)")

    for e in errors:
        print(f"ERROR {e}")
    for w in warns:
        print(f"WARN  {w}")
    print(f"lint: {len(notes)} notes, {len(errors)} errors, {len(warns)} warnings")
    return 1 if errors else 0


def cmd_index(root: Path, args) -> int:
    items = []
    for p in sorted((root / "items").glob("*.md")):
        if p.name in {"INDEX.md", "README.md"}:
            continue
        fm, _, _ = read_note(p)
        if fm and fm.get("type") == "item":
            items.append((p, fm))
    old, _, _ = read_note(root / "items" / "INDEX.md") if (root / "items" / "INDEX.md").exists() else (None, "", None)
    created = str((old or {}).get("created") or dt.date.today().isoformat())
    out = [
        "---", "type: meta", "title: Items", f"created: {created}",
        f"updated: {dt.date.today().isoformat()}", "tags: [meta]", "---", "",
        "# Items", "",
        "Generated by `python3 scripts/vault.py index`. Do not edit by hand.", "",
    ]
    if not items:
        out.append("No items yet.")

    def row(p, fm):
        title = str(fm.get("title") or p.stem).replace("|", "/")
        cells = [f"[{title}]({p.name})", fm.get("kind", ""), fm.get("from", ""),
                 fm.get("source_app", ""), str(fm.get("sent_at", ""))[:10], fm.get("due", "")]
        return "| " + " | ".join(str(c) for c in cells) + " |"

    for st in ITEM_STATUSES:
        group = [(p, fm) for p, fm in items if fm.get("status") == st]
        if not group:
            continue
        out += [f"## {st.capitalize()} ({len(group)})", "",
                "| Item | Kind | From | Via | Sent | Due |", "|---|---|---|---|---|---|"]
        out += [row(p, fm) for p, fm in sorted(group, key=lambda x: str(x[1].get("sent_at", "")))]
        out.append("")
    senders = {}
    for p, fm in items:
        if fm.get("status") in OPEN_STATUSES:
            senders[fm.get("from", "unknown")] = senders.get(fm.get("from", "unknown"), 0) + 1
    if senders:
        out += ["## Open by sender", ""]
        out += [f"- {s}: {n}" for s, n in sorted(senders.items(), key=lambda x: -x[1])]
        out.append("")
    out += ["Up: [Home](../HOME.md)", ""]
    (root / "items" / "INDEX.md").write_text("\n".join(out), encoding="utf-8")
    print(f"index: {len(items)} items written to items/INDEX.md")
    return 0


# Question words dropped from a search, so "where are the pictures Jordan sent me" finds the pictures.
STOPWORDS = {
    "a", "an", "and", "any", "are", "about", "all", "at", "by", "can", "did", "do", "does", "find", "for",
    "from", "get", "give", "got", "had", "has", "have", "he", "her", "him", "his", "i", "in", "is", "it",
    "its", "me", "my", "of", "on", "or", "our", "say", "said", "send", "sent", "she", "show", "that",
    "the", "their", "them", "they", "this", "to", "us", "was", "we", "were", "what", "whats", "when",
    "where", "wheres", "which", "who", "why", "with", "you", "your",
    "how", "much", "many", "will", "would", "could", "should", "be", "been", "there", "if", "so",
    "want", "wanted", "need", "needed", "ask", "asked", "tell", "told", "know", "let", "please",
}


def search_terms(args_text):
    """Split, lowercase and strip punctuation; drop question words unless nothing else is left."""
    words = [w.strip("?.,!:;\"'()").lower() for a in args_text for w in a.split()]
    words = [w[:-2] if w.endswith("'s") else w for w in words if w]
    kept = [w for w in words if w.replace("'", "") not in STOPWORDS]
    return kept or words


def expand(term: str):
    """A term and the words people use for the same thing, plus a simple plural/singular."""
    t = term.lower()
    words = {t}
    for group in SYNONYMS:
        if t in group:
            words |= group
    for w in list(words):
        if len(w) > 4 and w.endswith("ves"):
            words.add(w[:-3] + "f")
        if len(w) > 3 and w.endswith("s"):
            words.add(w[:-1])
        else:
            words.add(w + "s")
    return words


def matches(text: str, words) -> bool:
    for w in words:
        if " " in w or "-" in w:
            if w in text:
                return True
        elif re.search(r"(?<![a-z0-9])" + re.escape(w) + r"(?![a-z0-9])", text):
            return True
    return False


def cmd_find(root: Path, args) -> int:
    terms = search_terms(args.text)
    groups = [expand(t) for t in terms]
    scored, hidden = [], 0
    for p in md_files(root):
        text = p.read_text(encoding="utf-8", errors="replace")
        low = text.lower()
        hits = sum(1 for g in groups if matches(low, g))
        if hits:
            scored.append((hits, p, text))
    # Notes with every word come first. A question rarely has every word in the note
    # ("What did Sam want ...?"), so with none, show the notes that match the most words,
    # as long as that is at least half of them.
    best = max((h for h, _, _ in scored), default=0)
    need = len(groups) if best == len(groups) else max(best, (len(groups) + 1) // 2)
    partial = bool(scored) and best < len(groups)
    results = []
    for hits, p, text in scored:
        if hits < need:
            continue
        fm, _, _ = read_note(p)
        fm = fm or {}
        kind = fm.get("type", "")
        if (kind == "meta" or p.name in ("CLAUDE.md", "GEMINI.md")) and not args.all:
            hidden += 1
            continue
        results.append((-hits, TYPE_RANK.get(kind, 5), -len(re.findall(r"!\[", text)), rel(root, p), fm, text))
    results.sort(key=lambda x: x[:4])
    for _, _, _, r, fm, text in results:
        kind = fm.get("type", "")
        line = f"{r}  [{kind}]"
        if fm.get("from"):
            line += f"  from {fm['from']}"
            if fm.get("source_app"):
                line += f" via {fm['source_app']}"
            if fm.get("sent_at"):
                line += f" on {str(fm['sent_at'])[:10]}"
        if kind == "item" and fm.get("status"):
            line += f"  status: {fm['status']}"
        print(line)
        for alt, src in re.findall(r"!\[([^\]]*)\]\(([^)]+)\)", text):
            if any(matches(alt.lower(), g) for g in groups):
                target = resolve_link(root, root / r, src)
                where = rel(root, target) if target and target.is_relative_to(root) else src
                print(f"    image: {alt} -> {where}")
    extra = f" ({hidden} index and rules pages hidden, add --all to see them)" if hidden else ""
    how = f"match {best} of the {len(groups)} words in" if partial and results else "match"
    print(f"find: {len(results)} notes {how} {' '.join(terms)!r}{extra}")
    return 0


def open_items(root: Path, sender: str = ""):
    out = []
    for p in sorted((root / "items").glob("*.md")):
        fm, _, _ = read_note(p)
        if not fm or fm.get("type") != "item" or fm.get("status") not in OPEN_STATUSES:
            continue
        if sender and sender.lower() not in str(fm.get("from", "")).lower():
            continue
        out.append((p, fm))
    order = {s: i for i, s in enumerate(ITEM_STATUSES)}
    out.sort(key=lambda x: (order.get(x[1].get("status"), 9), str(x[1].get("due") or "9999"), str(x[1].get("sent_at", ""))))
    return out


def cmd_open(root: Path, args) -> int:
    items = open_items(root, args.sender)
    today = dt.date.today().isoformat()
    who = f" from {args.sender}" if args.sender else ""
    lines = []
    for p, fm in items:
        bits = [fm.get("status", ""), fm.get("kind", ""), f"from {fm.get('from', '?')}",
                f"via {fm.get('source_app', '?')}", f"sent {str(fm.get('sent_at', ''))[:10]}"]
        if fm.get("due"):
            bits.append(f"due {fm['due']}")
        lines.append((p, fm, ", ".join(b for b in bits if b)))
    for p, fm, desc in lines:
        print(f"{rel(root, p)}  {fm.get('title', p.stem)}  ({desc})")
    print(f"open: {len(items)} open items{who}")
    if args.save:
        slug = "open-items" if not args.sender else re.sub(r"[^a-z0-9]+", "-", args.sender.lower()).strip("-") + "-open-items"
        out = root / "outputs" / f"{today}-{slug}.md"
        out.parent.mkdir(exist_ok=True)
        sources = [rel(root, p) for p, _ in items]
        body = [
            "---", "type: output", f"title: Open items{who}, {today}", "kind: list",
            "sources: [" + ", ".join(sources) + "]", f"created: {today}", f"updated: {today}",
            "tags: [output, open-items]", "---", "",
            f"# Open items{who}, {today}", "",
            f"Generated by `python3 scripts/vault.py open{' --from ' + repr(args.sender) if args.sender else ''} --save`.", "",
        ]
        if not lines:
            body.append("Nothing open.")
        for p, fm, desc in lines:
            body.append(f"- [ ] [{str(fm.get('title') or p.stem)}](../items/{p.name}): {desc}")
        body += ["", "Related: [Items](../items/INDEX.md)", ""]
        out.write_text("\n".join(body), encoding="utf-8")
        print(f"saved: {rel(root, out)}")
        idx = root / "outputs" / "README.md"
        if idx.exists() and f"]({out.name})" not in idx.read_text(encoding="utf-8"):
            text = idx.read_text(encoding="utf-8")
            entry = f"- [Open items{who}, {today}]({out.name}): saved by `vault.py open --save`\n"
            text = text.replace("\nUp:", "\n" + entry + "\nUp:", 1) if "\nUp:" in text else text + "\n" + entry
            idx.write_text(text, encoding="utf-8")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--vault", default=".", help="vault root (default: current directory)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("manifest")
    sub.add_parser("lint")
    sub.add_parser("index")
    f = sub.add_parser("find")
    f.add_argument("text", nargs="+")
    f.add_argument("--all", action="store_true", help="also show index, log and rules pages")
    o = sub.add_parser("open")
    o.add_argument("--from", dest="sender", default="", help="only items from this sender (part of the name is enough)")
    o.add_argument("--save", action="store_true", help="also write the list to outputs/")
    args = ap.parse_args(argv)
    root = Path(args.vault).resolve()
    if not (root / "AGENTS.md").exists():
        print(f"not a vault (no AGENTS.md): {root}", file=sys.stderr)
        return 2
    return {"manifest": cmd_manifest, "lint": cmd_lint, "index": cmd_index, "find": cmd_find, "open": cmd_open}[args.cmd](root, args)


if __name__ == "__main__":
    sys.exit(main())
