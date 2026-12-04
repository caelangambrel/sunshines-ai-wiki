---
name: wiki-query
description: "Use for any question a Sunshine's AI Wiki vault can answer: 'what did X ask me about Y', 'where are the photos X sent', 'what's still open', 'what do I know about Z', 'when did X tell me that'. Read-only unless the user asks to save the answer."
---

# Query

1. Find the vault (the folder with `AGENTS.md`), read `AGENTS.md`, `_meta/vault.md`, `wiki/index.md` and `wiki/hot.md`.
2. Follow **AGENTS.md section 6.2 (Query)**:
   - Search names, aliases, synonyms, channel and date range, not only the literal words. `python3 scripts/vault.py find <words>` searches bodies, frontmatter and image alt text in one pass, treats photo, picture, pic, image and screenshot as the same word, takes a whole question, and ranks the notes that match the most words first, items before raw files.
   - For photos, search alt text and the `attachments` field, then show the images themselves.
   - For "what's open", run `python3 scripts/vault.py open` (add `--from "Name"` for one sender), or read `items/INDEX.md`.
   - Never answer "nothing found" until the index, a full-text search of `wiki/`, `items/` and `raw/`, and a frontmatter search are all empty. Say where you looked.
3. Answer with links to the item and the raw file, and say where and when it came from ("by iMessage on 14 March 2025").
4. Write nothing, unless the user says to save it. A saved answer goes to `outputs/` from `templates/output.md`, and the log gets a `query-saved` line.
