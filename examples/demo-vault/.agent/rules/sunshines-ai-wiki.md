---
alwaysApply: true
description: Sunshine's AI Wiki rules.
---

# Sunshine's AI Wiki vault

This folder is a Sunshine's AI Wiki vault. Every rule is in [AGENTS.md](../../AGENTS.md): read it at the start of every session and follow it. This file only points there.

Skills for the workflows are in `.agents/skills/`:

- `wiki-ingest`: inbox and pasted messages into raw, items and wiki.
- `wiki-lint`: health check with safe fixes only.
- `wiki-query`: answer from the vault, find photos, list what's open (read only).
- `wiki-review`: the weekly review.

Never edit anything in `raw/`. Run `python3 scripts/vault.py lint` after you change notes.
