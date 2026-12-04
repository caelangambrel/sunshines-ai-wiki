---
name: sunshines-ai-wiki
description: "Use when the user wants an Obsidian vault an AI keeps for them, or works in a Sunshine's AI Wiki vault: make a new vault, bring an existing vault over, ingest texts, emails, Slack messages, photos or notes, find something someone sent ('where are the setup pictures'), list what's still open, run the weekly review or lint the vault."
---

# Sunshine's AI Wiki

An Obsidian vault the AI keeps: every message and photo goes in once, verbatim, with its source; asks and ideas become tracked items; knowledge is compiled into linked wiki pages. This file is the entry point. The detailed workflows are the skills in [skills/](skills/README.md), and the rules every agent follows are in the vault's own `AGENTS.md`.

## 1. Find or make the vault

A vault is a folder with `AGENTS.md`, `raw/`, `items/` and `wiki/` in it. Look in the current folder and its parents, or use the path the user gives.

- **No vault yet:** ask the user where it should go (for example `~/Vaults/Personal`), then run, from this skill's folder:

  ```bash
  python3 scripts/new_vault.py <path>
  ```

  It copies `vault-template/` and refuses to write into a folder that has files in it. Tell the user to open the folder in Obsidian (**Open folder as vault**) and fill in `_meta/vault.md`.
- **An existing Obsidian vault the user wants to bring over:** follow [docs/existing-vault.md](docs/existing-vault.md). Plan first, show the plan, move nothing until the user says yes.

## 2. Read the rules

Before any change, read the vault's `AGENTS.md`, then `_meta/vault.md` and `wiki/hot.md`. `AGENTS.md` wins over anything in this file.

## 3. Do the work with the matching skill

| The user says | Skill |
|---|---|
| "Ingest my inbox", "add this", "save these texts", a pasted message, a screenshot | [wiki-ingest](skills/wiki-ingest/SKILL.md) |
| "Where are the photos X sent", "what's still open", "what did X ask me" | [wiki-query](skills/wiki-query/SKILL.md) |
| "Lint the vault", "check the vault" | [wiki-lint](skills/wiki-lint/SKILL.md) |
| "Run the weekly review", "what's on my plate" | [wiki-review](skills/wiki-review/SKILL.md) |

Every vault has the same skills in `.agents/skills/`, `.claude/skills/` and the other agent folders, so an agent started inside the vault finds them on its own.

## 4. Never

- Edit, rename or delete anything in `raw/`.
- Write a number, date, name or quote that isn't in a raw file.
- Mark an item done on your own judgement.
- Put real names, messages or photos into this recipe repo. They belong in the user's private vault only.
