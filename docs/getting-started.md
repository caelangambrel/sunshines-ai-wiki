# Getting started

## 1. Make a vault

```bash
git clone https://github.com/caelangambrel/sunshines-ai-wiki.git
cd sunshines-ai-wiki
python3 scripts/new_vault.py ~/Vaults/Personal --skills ~/.claude/skills
```

`new_vault.py` copies `vault-template/` and refuses to write into a folder that already has files, so it can't overwrite a vault. The new vault already carries the four skills (ingest, query, lint, review) in each agent's folder. `--skills` also copies them into a global skills folder so they work outside the vault; it skips any skill that's already there.

Make one vault per world that doesn't cross-link: for example one for each job or client, one for personal life. Each vault gets its own `_meta/vault.md`.

## 2. Open it in Obsidian

Open Obsidian, choose **Open folder as vault**, and pick the new folder. The template's settings already:

- create relative markdown links (they work in Obsidian, on GitHub and in any editor),
- put new notes and pasted images in `00-inbox/`,
- use `templates/` for the core Templates plugin,
- turn on Bases (Obsidian 1.9 or later) for the dashboards in `_meta/dashboards/`.

## 3. Tell it who you are

Fill in `_meta/vault.md`: owner, time zone, scope, key people, channels.

## 4. Start your agent in the vault folder

The vault already has the files every major agent looks for (Codex, Claude Code, Cursor, Gemini CLI, OpenCode, OpenClaw, Hermes, Copilot, Grok Build and more), so there's nothing to set up. Which file each one reads, and what to do for cloud apps like Manus and ChatGPT: [Connect your agent](connect-your-agent.md). Then:

- "Ingest my inbox."
- "What's still open from Jordan?"
- "Where are the setup photos Jordan sent me?"
- "Run the weekly review."
- "Lint the vault."

## 5. Keep it current on its own (optional)

Schedule a nightly prompt (a Claude Code routine, cron, or any scheduler) in the vault folder:

> Read AGENTS.md. Ingest everything in 00-inbox/. Then run lint and rewrite wiki/hot.md. Do not move, rename or delete anything; list anything you're unsure about in wiki/hot.md for me to decide.

## 6. Back it up

The vault is a folder of markdown. Put it in a **private** git repo, or your usual sync. If you ever make a vault repo public, uncomment the block in the vault's `.gitignore` so `raw/`, `items/` and `wiki/people/` stay private.

## Tools

```bash
python3 scripts/vault.py manifest   # hash new raw files (run after every ingest)
python3 scripts/vault.py lint       # health check
python3 scripts/vault.py index      # rebuild items/INDEX.md
python3 scripts/vault.py find WORDS # search bodies, frontmatter and photo descriptions
```

Standard library only, Python 3.9 or later.

Related: [Connect your agent](connect-your-agent.md), [How it blends](how-it-blends.md), [Bringing an existing vault over](existing-vault.md)
