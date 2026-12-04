# Contributing

Thanks for helping make Sunshine's AI Wiki better.

## Good contributions

- A clearer rule in `vault-template/AGENTS.md` (show the problem it fixes).
- A new ingest channel (WhatsApp export, voicemail transcript, a meeting tool) with its raw format.
- A lint check that catches a real problem, with a test.
- Better dashboards, templates or docs.
- Translations of the README.

## Ground rules

1. **Plain markdown and standard-library Python only.** A vault must work with nothing installed but Obsidian and Python 3.9.
2. **Never weaken the four invariants** (raw is immutable, claims are grounded, items have provenance, inference is marked).
3. **No real personal data.** Examples use fictional people. Never commit real messages, photos, names or account details.
4. **Keep the demo in step.** If you change `vault-template/AGENTS.md`, `scripts/vault.py` or a template, copy the change into `examples/demo-vault/`. A test checks this.
5. **One source for agents.** Skills live only in `skills/`. Never edit the copies in `.agents/`, `.claude/`, `.cursor/` and the other agent folders; change `skills/` or `scripts/agents.py`, then run `python3 scripts/agents.py sync`.
6. Run `python3 -m unittest discover tests` before opening a pull request.

## How to submit

Fork, branch, commit with a clear message, open a pull request that says what changed and why. By contributing, you agree your contribution is licensed under the Apache License 2.0, as section 5 of the [LICENSE](LICENSE) describes.
