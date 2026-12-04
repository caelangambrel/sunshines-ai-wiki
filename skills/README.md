# Agent skills

Install with `python3 scripts/new_vault.py <vault> --skills ~/.claude/skills`, or copy these folders into your agent's skills folder. Each one points the agent at the matching section of the vault's `AGENTS.md`.

- [wiki-ingest](wiki-ingest/SKILL.md): inbox and pasted messages into raw, items and wiki
- [wiki-query](wiki-query/SKILL.md): answer from the vault, find photos, list what's open (read only)
- [wiki-lint](wiki-lint/SKILL.md): health check with safe fixes only
- [wiki-review](wiki-review/SKILL.md): the weekly review
