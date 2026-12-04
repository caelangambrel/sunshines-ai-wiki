---
name: wiki-lint
description: "Use when the user asks to check, lint, audit or clean a Sunshine's AI Wiki vault, or before a weekly review: broken links, orphans, items without provenance, changed raw files, stale open items."
---

# Lint

1. Find the vault and read `AGENTS.md`.
2. Run `python3 scripts/vault.py lint` and show its output before saying anything about the vault's state.
3. Follow **AGENTS.md section 6.3 (Lint)**: make only the safe fixes it lists (missing index entries, a broken link with exactly one candidate, `updated`). Report everything else for the user to decide. Never touch `raw/`.
4. Run lint again, report the before and after counts, and append one line to `wiki/log.md`.
