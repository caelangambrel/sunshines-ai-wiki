# Working on the Sunshine's AI Wiki recipe

This file is for an AI agent changing this repo. To **use** the recipe (make or run a vault), follow [SKILL.md](SKILL.md) instead.

## Layout

| Path | What it is | Edit it? |
|---|---|---|
| `SKILL.md` | Entry-point skill: make a vault, then route to the four workflows | Yes |
| `skills/` | The four workflow skills. **The only copy.** | Yes |
| `vault-template/AGENTS.md` | The rules inside every vault. **The only copy.** | Yes, then copy to the demo |
| `vault-template/` | Everything else a new vault starts with | Yes |
| `examples/demo-vault/` | Fictional worked example; shares rules, script, templates and dashboards with the template | Keep in step |
| `scripts/agents.py` | Generates every agent file and folder | Yes |
| `.agents/`, `.claude/`, `.cursor/`, `.windsurf/`, `.kiro/`, `.pi/`, `.grok/`, `.agent/`, `.clinerules/`, `.github/copilot-instructions.md`, `.hermes.md`, `.aider.conf.yml`, `CLAUDE.md`, `GEMINI.md` (here and in each vault) | Generated pointers and skill links | **No.** Run `python3 scripts/agents.py sync` |
| `.claude-plugin/`, `plugin.json`, `gemini-extension.json` | Plugin manifests | Yes (bump the version in all three together) |
| `docs/` | Guides | Yes |
| `tests/` | `python3 -m unittest discover tests` | Yes |

## Rules

1. **One source.** Change a skill in `skills/`, a vault rule in `vault-template/AGENTS.md`. Never edit a generated copy. After any change to `skills/` or `scripts/agents.py`, run `python3 scripts/agents.py sync`; `python3 scripts/agents.py check` must say 0 problems.
2. **Keep the demo in step.** A change to `vault-template/AGENTS.md`, `HOME.md`, `scripts/vault.py`, `.obsidian/app.json`, a template or a dashboard is copied to `examples/demo-vault/`. A test checks this.
3. **Plain markdown and standard-library Python 3.9+ only.**
4. **Never weaken the four invariants** in `vault-template/AGENTS.md` section 2.
5. **No real personal data.** Examples use fictional people (Alex Rivera, Jordan Lee) and `555` phone numbers.
6. **Relative markdown links** so notes work in Obsidian, on GitHub and in editors.
7. Before you finish: `python3 -m unittest discover tests` passes and `python3 examples/demo-vault/scripts/vault.py --vault examples/demo-vault lint` shows 0 errors.
