#!/usr/bin/env python3
"""Connect Sunshine's AI Wiki to every AI agent from one shared source.

The skills live once, in skills/. The rules live once, in vault-template/AGENTS.md
(for a vault) and SKILL.md / AGENTS.md (for this repo). Every agent-specific file
or folder (.agents/skills, .claude/skills, .cursor/rules, .kiro/steering, ...) is
generated from this script, so they can't drift apart.

  python3 scripts/agents.py sync          # write every agent file and skill link
  python3 scripts/agents.py check         # fail if anything is missing or out of date
  python3 scripts/agents.py sync --copy   # real copies instead of symlinks (Windows)
  python3 scripts/agents.py install ~/Vaults/X   # add or update them in a vault you already have
  python3 scripts/agents.py zip dist/     # zip the skills for apps that take uploads

Places it writes: the repo root, vault-template/ and examples/demo-vault/.
Standard library only, Python 3.9+.
"""
import argparse
import os
import shutil
import sys
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SKILLS = REPO / "skills"
VAULTS = [REPO / "vault-template", REPO / "examples" / "demo-vault"]
NAME = "sunshines-ai-wiki"

# Folders each agent scans for Agent Skills (SKILL.md). Each gets one entry per skill
# in skills/, pointing back at skills/<name>.
SKILL_DIRS = {
    ".agents/skills": "Codex, OpenCode, OpenClaw, Gemini CLI, GitHub Copilot, Hermes (after `hermes skills trust`)",
    ".claude/skills": "Claude Code",
    ".cursor/skills": "Cursor",
    ".windsurf/skills": "Windsurf",
    ".kiro/skills": "Kiro",
    ".pi/skills": "Pi",
    ".grok/skills": "Grok Build",
}


def skill_names():
    return sorted(p.name for p in SKILLS.iterdir() if (p / "SKILL.md").is_file())


def skill_lines():
    """One line per skill, taken from skills/README.md so the summaries live in one place."""
    summary = {}
    for line in (SKILLS / "README.md").read_text().splitlines():
        if line.startswith("- [") and "](" in line and "): " in line:
            summary[line[3:line.index("]")]] = line.split("): ", 1)[1].strip().rstrip(".")
    return "\n".join(f"- `{n}`: {summary.get(n, 'see its SKILL.md')}." for n in skill_names())


def vault_body(link_to_agents, skill_dir):
    return f"""# Sunshine's AI Wiki vault

This folder is a Sunshine's AI Wiki vault. Every rule is in [AGENTS.md]({link_to_agents}): read it at the start of every session and follow it. This file only points there.

Skills for the workflows are in `{skill_dir}/`:

{skill_lines()}

Never edit anything in `raw/`. Run `python3 scripts/vault.py lint` after you change notes.
"""


def repo_body(link_prefix, skill_dir):
    return f"""# Sunshine's AI Wiki (recipe)

This repo is the recipe, not a vault. To make or run a vault, follow [SKILL.md]({link_prefix}SKILL.md). To change the recipe itself, follow [AGENTS.md]({link_prefix}AGENTS.md).

The skills are in `skills/` (also linked in `{skill_dir}/`). Never put real names, messages or photos in this repo.
"""


# Rule files: path -> (frontmatter, skill folder named in the body). Bodies are made by
# vault_body or repo_body, with links fixed for each file's depth.
RULE_FILES = {
    ".cursor/rules/sunshines-ai-wiki.mdc": (
        "---\ndescription: Sunshine's AI Wiki rules. Apply to every request in this folder.\nglobs:\nalwaysApply: true\n---\n\n",
        ".cursor/skills"),
    ".windsurf/rules/sunshines-ai-wiki.md": ("---\ntrigger: always_on\n---\n\n", ".windsurf/skills"),
    ".kiro/steering/sunshines-ai-wiki.md": ("---\ninclusion: always\n---\n\n", ".kiro/skills"),
    ".agent/rules/sunshines-ai-wiki.md": (
        "---\nalwaysApply: true\ndescription: Sunshine's AI Wiki rules.\n---\n\n", ".agents/skills"),
    ".clinerules/sunshines-ai-wiki.md": ("", ".agents/skills"),
    ".github/copilot-instructions.md": ("", ".agents/skills"),
    ".hermes.md": ("", ".agents/skills"),
}


def files_for(root: Path, is_vault: bool):
    """Every generated text file for one place: {relative path: content}."""
    files = {}
    for rel, (front, skill_dir) in RULE_FILES.items():
        depth = rel.count("/")
        prefix = "../" * depth
        body = vault_body(prefix + "AGENTS.md", skill_dir) if is_vault else repo_body(prefix, skill_dir)
        files[rel] = front + body
    if is_vault:
        imp = "Read [AGENTS.md](AGENTS.md) and follow it. It is the only rule file for this vault; this file only points there.\n\n@AGENTS.md\n"
        files["CLAUDE.md"] = imp
        files["GEMINI.md"] = imp
    else:
        files["CLAUDE.md"] = repo_body("", ".claude/skills")
        files["GEMINI.md"] = repo_body("", ".agents/skills")
    files[".aider.conf.yml"] = "# Aider: load the rules file into every chat.\nread:\n  - AGENTS.md\n"
    files[".agent/workflows/sunshines-ai-wiki.md"] = antigravity_workflows(root, is_vault)
    return files


def antigravity_workflows(root, is_vault):
    lines = ["---", "name: sunshines-ai-wiki", "description: Sunshine's AI Wiki workflows.", "commands:"]
    base = ".agents/skills" if is_vault else "skills"
    for name in skill_names():
        lines += [f"  - name: {name}", f"    skill: {base}/{name}/SKILL.md"]
    lines += ["---", "", f"Each command runs the matching skill (paths are from the folder root). The rules are in {'AGENTS.md' if is_vault else 'SKILL.md'}.", ""]
    return "\n".join(lines)


def places():
    return [(REPO, False)] + [(v, True) for v in VAULTS]


def link_target(link: Path):
    return os.path.relpath(SKILLS, link.parent)


def sync(copy=False):
    changed = 0
    for root, is_vault in places():
        for rel, text in files_for(root, is_vault).items():
            p = root / rel
            if p.is_file() and not p.is_symlink() and p.read_text() == text:
                continue
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text)
            changed += 1
            print(f"wrote {p.relative_to(REPO)}")
        for sd in SKILL_DIRS:
            d = root / sd
            d.mkdir(parents=True, exist_ok=True)
            names = set(skill_names())
            for old in d.iterdir():
                if old.name not in names:
                    remove(old)
                    print(f"removed {old.relative_to(REPO)}")
            for name in sorted(names):
                link = d / name
                want = os.path.join(link_target(link), name)
                if not copy and link.is_symlink() and os.readlink(link) == want:
                    continue
                if copy and link.is_dir() and not link.is_symlink() and same_tree(link, SKILLS / name):
                    continue
                remove(link)
                if copy:
                    shutil.copytree(SKILLS / name, link)
                else:
                    os.symlink(want, link)
                changed += 1
                print(f"linked {link.relative_to(REPO)}")
    print(f"{changed} change(s)")
    return 0


def remove(p: Path):
    if p.is_symlink() or p.is_file():
        p.unlink()
    elif p.is_dir():
        shutil.rmtree(p)


def is_ours(skill_dir: Path):
    """An older or current copy of one of our skills (safe to update in place)."""
    f = skill_dir / "SKILL.md"
    return f.is_file() and "Sunshine's AI Wiki" in f.read_text()[:600]


def same_tree(a: Path, b: Path):
    fa = {p.relative_to(a): p.read_bytes() for p in a.rglob("*") if p.is_file()}
    fb = {p.relative_to(b): p.read_bytes() for p in b.rglob("*") if p.is_file()}
    return fa == fb


def check():
    problems = []
    for root, is_vault in places():
        for rel, text in files_for(root, is_vault).items():
            p = root / rel
            if not p.is_file() or p.read_text() != text:
                problems.append(f"out of date: {p.relative_to(REPO)}")
        for sd in SKILL_DIRS:
            d = root / sd
            names = set(skill_names())
            have = {x.name for x in d.iterdir()} if d.is_dir() else set()
            for extra in sorted(have - names):
                problems.append(f"not in skills/: {(d / extra).relative_to(REPO)}")
            for name in sorted(names):
                link = d / name
                if not link.exists():
                    problems.append(f"missing: {link.relative_to(REPO)}")
                elif link.is_symlink():
                    if link.resolve() != (SKILLS / name).resolve():
                        problems.append(f"points elsewhere: {link.relative_to(REPO)}")
                elif not same_tree(link, SKILLS / name):
                    problems.append(f"copy differs from skills/{name}: {link.relative_to(REPO)}")
    for p in problems:
        print(p)
    print(f"{len(problems)} problem(s). Fix with: python3 scripts/agents.py sync")
    return 1 if problems else 0


def install(target, force=False):
    """Add the agent files and real skill copies to a vault outside this repo.

    Writes only the generated files listed in this script. A file that already exists
    with other content (your own CLAUDE.md, say) is left alone unless --force.
    Nothing else in the vault is read, moved or changed.
    """
    vault = Path(target).expanduser().resolve()
    if not vault.is_dir():
        print(f"no such folder: {vault}", file=sys.stderr)
        return 1
    if not (vault / "AGENTS.md").is_file():
        print(f"warning: {vault} has no AGENTS.md yet. Copy vault-template/AGENTS.md there "
              "(see docs/existing-vault.md) or the agent files will point at nothing.")
    skipped = 0
    for rel, text in files_for(vault, True).items():
        p = vault / rel
        if p.exists() and p.read_text() != text and not force:
            print(f"kept your {rel} (differs; use --force to replace it)")
            skipped += 1
            continue
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)
        print(f"wrote {rel}")
    for sd in SKILL_DIRS:
        for name in skill_names():
            dest = vault / sd / name
            if dest.exists() and not is_ours(dest) and not force:
                print(f"kept your {sd}/{name} (not ours; use --force to replace it)")
                skipped += 1
                continue
            remove(dest)
            shutil.copytree(SKILLS / name, dest)
            print(f"installed {sd}/{name}")
    print(f"done, {skipped} kept as they were")
    return 0


def make_zip(out_dir):
    out = Path(out_dir).expanduser().resolve()
    out.mkdir(parents=True, exist_ok=True)
    made = []
    for name in skill_names():
        z = out / f"{name}.zip"
        with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
            for f in sorted((SKILLS / name).rglob("*")):
                if f.is_file():
                    zf.write(f, f"{name}/{f.relative_to(SKILLS / name)}")
        made.append(z)
    bundle = out / f"{NAME}.zip"
    with zipfile.ZipFile(bundle, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.write(REPO / "SKILL.md", f"{NAME}/SKILL.md")
        for f in sorted(SKILLS.rglob("*")):
            if f.is_file():
                zf.write(f, f"{NAME}/skills/{f.relative_to(SKILLS)}")
        for f in sorted((REPO / "vault-template").rglob("*")):
            if f.is_file() and not any(part.startswith(".") and part not in (".obsidian", ".gitignore") for part in f.relative_to(REPO / "vault-template").parts):
                zf.write(f, f"{NAME}/vault-template/{f.relative_to(REPO / 'vault-template')}")
        zf.write(REPO / "scripts" / "new_vault.py", f"{NAME}/scripts/new_vault.py")
    made.append(bundle)
    for z in made:
        print(f"made {z}")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("sync", help="write every agent file and skill link")
    s.add_argument("--copy", action="store_true", help="real copies instead of symlinks")
    sub.add_parser("check", help="fail if anything is missing or out of date")
    i = sub.add_parser("install", help="add agent files and skills to a vault outside this repo")
    i.add_argument("vault")
    i.add_argument("--force", action="store_true", help="replace files that differ")
    z = sub.add_parser("zip", help="zip the skills for upload")
    z.add_argument("out", help="folder for the zip files")
    a = ap.parse_args()
    if a.cmd == "sync":
        return sync(a.copy)
    if a.cmd == "check":
        return check()
    if a.cmd == "install":
        return install(a.vault, a.force)
    return make_zip(a.out)


if __name__ == "__main__":
    sys.exit(main())
