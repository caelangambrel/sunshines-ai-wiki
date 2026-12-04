# Agent skills

This folder is the only copy of the skills. Every vault carries them in `.agents/skills/`, `.claude/skills/` and the other agent folders, all generated from here by `python3 scripts/agents.py sync` (see [Connect your agent](../docs/connect-your-agent.md)). Each skill points the agent at the matching section of the vault's `AGENTS.md`.

- [wiki-ingest](wiki-ingest/SKILL.md): inbox and pasted messages into raw, items and wiki
- [wiki-query](wiki-query/SKILL.md): answer from the vault, find photos, list what's open (read only)
- [wiki-lint](wiki-lint/SKILL.md): health check with safe fixes only
- [wiki-review](wiki-review/SKILL.md): the weekly review
