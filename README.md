# Sunshine's AI Wiki

**A recipe for an Obsidian vault that an AI keeps for you: it remembers everything people send you, where it came from, what you said back, and whether it's done.**

Most "LLM wiki" setups compile what you *read* into knowledge. This one also tracks what people *ask* you. Every text, email, Slack message, voice note and photo goes in once, verbatim, with its source. The AI turns it into linked notes you can search in seconds ("where are the setup pictures Jordan sent me?") and into items you can track to done.

It blends the best of four open-source LLM wiki projects (credits below) into one plain-markdown recipe that works in Obsidian, on GitHub and with every major AI agent.

![How a message flows through the vault: you send it in, it lands in the inbox, a verbatim copy goes to raw, asks become items and knowledge goes to the wiki, then projects and outputs](assets/flow.svg)

## The layers

```
00-inbox/   drop anything here
raw/        the originals, verbatim, with app, sender and time. Never edited.
items/      one note per ask, idea, task, promise or decision, with status
wiki/       what the AI compiles: people, orgs, concepts, topics, places
projects/   things with a finish line          (PARA)
areas/      ongoing responsibilities           (PARA)
outputs/    briefs, plans, drafts, saved answers, weekly reviews
archive/    finished projects and areas
```

The flow only goes one way: **inbox → raw → items + wiki → projects → outputs**.

## Four rules that make it trustworthy

1. **Raw never changes.** Every raw file and photo is hashed (SHA-256). Lint catches any edit.
2. **Every claim is grounded.** Numbers, dates, names and quotes in the wiki must be found word for word in a raw file before they're written, and are cited with footnotes.
3. **Every item knows where it came from.** Sender, app, time, how to find the thread, a link to the raw copy, and your reply.
4. **Guesses are marked.** Anything the AI concluded rather than read is tagged `^[inferred]`. Conflicting sources get a Disputed callout, never a silent rewrite.

## Quick start

```bash
git clone https://github.com/caelangambrel/sunshines-ai-wiki.git
cd sunshines-ai-wiki
python3 scripts/new_vault.py ~/Vaults/MyVault --skills ~/.claude/skills
```

Open `~/Vaults/MyVault` in Obsidian (**Open folder as vault**), fill in `_meta/vault.md`, drop something in `00-inbox/`, start your agent in that folder and say **"ingest my inbox"**.

Want to look first? Open [`examples/demo-vault/`](examples/demo-vault/HOME.md) as a vault: a tiny fictional vault with three iMessages, three items (two with photos), one idea promoted to a project, two wiki pages and a saved open-items list. One untouched message waits in its inbox for you to try an ingest.

Full guide: [docs/getting-started.md](docs/getting-started.md).

## Use it with your agent

Every vault already carries the files each agent looks for, all pointing at one shared copy of the rules and skills. Start the agent inside the vault folder and it works.

| Agent | What it reads in the vault |
|---|---|
| Codex, Antigravity, OpenCode, OpenClaw, Pi, Windsurf, Hermes | `AGENTS.md` and `.agents/skills/` |
| Claude Code | `CLAUDE.md` and `.claude/skills/` (or the plugin in `.claude-plugin/`) |
| Gemini CLI | `GEMINI.md` and `.agents/skills/` (or `gemini-extension.json`) |
| Cursor | `AGENTS.md` and `.claude/skills/` |
| GitHub Copilot | `AGENTS.md`, `.github/copilot-instructions.md` and `.agents/skills/` |
| Grok Build | `AGENTS.md` and `.grok/skills/` |
| Kiro | `AGENTS.md` and `.kiro/skills/` |
| Cline, Aider | `AGENTS.md` (Aider through `.aider.conf.yml`) |
| Manus, ChatGPT, Grok app | Upload a skill zip (`python3 scripts/agents.py zip dist/`) or paste the chat prompt |

To use it in every vault in Claude Code: `/plugin install sunshines-ai-wiki --marketplace caelangambrel/sunshines-ai-wiki`.

Already have a vault? `python3 scripts/agents.py install ~/Vaults/MyVault` adds the agent files and skills and changes nothing else. Details, plus Hey Clicky and Composio: [docs/connect-your-agent.md](docs/connect-your-agent.md).

## What's in this repo

| Path | What it is |
|---|---|
| [vault-template/](vault-template/HOME.md) | Copy this to start a vault |
| [vault-template/AGENTS.md](vault-template/AGENTS.md) | The rules every agent follows: layers, invariants, note types, ingest, query, lint, review |
| [vault-template/templates/](vault-template/templates/item.md) | Note templates: raw, item, person, org, concept, project, area, output |
| [vault-template/scripts/vault.py](vault-template/scripts/vault.py) | `manifest`, `lint`, `index`, `find`, `open`. Standard library only, Python 3.9+ |
| [vault-template/_meta/dashboards/](vault-template/_meta/dashboards/README.md) | Obsidian Bases tables: open items, ideas, waiting, photos |
| [SKILL.md](SKILL.md) | The whole recipe as one skill: makes a vault, then routes to the four workflows |
| [skills/](skills/README.md) | Agent Skills: `wiki-ingest`, `wiki-query`, `wiki-lint`, `wiki-review`. The only copy; every agent folder links here |
| [scripts/agents.py](scripts/agents.py) | Generates every agent file (`sync`, `check`), adds them to an existing vault (`install`), zips skills for upload (`zip`) |
| `.agents/`, `.claude/`, `.kiro/`, `.grok/`, `.github/`, `CLAUDE.md`, `GEMINI.md`, `.aider.conf.yml` | Agent files, generated. Only what an agent that skips `AGENTS.md` or `.agents/skills` needs. Same set inside every vault |
| [.claude-plugin/](.claude-plugin/plugin.json), [plugin.json](plugin.json), [gemini-extension.json](gemini-extension.json) | Install as a Claude Code plugin, an agent plugin or a Gemini CLI extension |
| [AGENTS.md](AGENTS.md) | Rules for an agent changing this repo |
| [scripts/new_vault.py](scripts/new_vault.py) | Makes a new vault; refuses to touch a folder that isn't empty |
| [examples/demo-vault/](examples/demo-vault/HOME.md) | A small worked example |
| [docs/](docs/README.md) | Getting started, connecting your agent, bringing in texts and email, adopting an existing vault, how it blends the four repos |
| [tests/](tests/test_vault.py) | `python3 -m unittest discover tests` |

## Say this to your agent

| You say | It does |
|---|---|
| "Ingest my inbox" | Raw copies with provenance, items for every ask, wiki updates, index, log, hot cache |
| "What's still open from Jordan?" | Reads item status, answers with links |
| "Where are the setup pictures Jordan sent me?" | Finds them by their written description (picture, photo, pic and screenshot all match) and shows them |
| "Turn the newsletter idea into a project" | Makes the project note, links the items to it, logs it |
| "Mark the studio ask done, here's what happened" | Sets status and outcome, logs it |
| "Run the weekly review" | New items, waiting on others, due soon, ideas worth starting |
| "Lint the vault" | Broken links, orphans, missing provenance, changed raw files, stale items |

## Try the search yourself

```bash
cd examples/demo-vault
python3 scripts/vault.py find "Where are the setup pictures Jordan sent me?"
python3 scripts/vault.py open --from Jordan
```

The first prints the item, who sent it, how and when, and the path of each photo. No note contains the word "pictures": the search knows it means the same as photo, and it drops question words like "where" and "sent".

## Credits

Built on ideas from these projects. Thank you to their authors.

- [Astro-Han/karpathy-llm-wiki](https://github.com/Astro-Han/karpathy-llm-wiki) (MIT): raw/wiki split, grounding invariant, triage, status blocks, lint design
- [Ar9av/obsidian-wiki](https://github.com/Ar9av/obsidian-wiki) (MIT): hot cache, source manifest, inferred-claim marking, per-vault config
- [AgriciDaniel/claude-obsidian](https://github.com/AgriciDaniel/claude-obsidian) (MIT): never-deleted inbox, hashed raw sources, PARA routing, plan before bulk writes
- [lucasastorian/llmwiki](https://github.com/lucasastorian/llmwiki) (Apache 2.0): footnote citations, overview hub, owner notes vs source claims, nightly routine

And the idea that started them all: [Andrej Karpathy's LLM Wiki gist](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f). What was taken from each, and what was left out: [docs/how-it-blends.md](docs/how-it-blends.md). License notices: [NOTICE](NOTICE).

## License

Apache License 2.0. Copyright 2026 Caelan Gambrel. See [LICENSE](LICENSE) and [NOTICE](NOTICE). Contributions welcome: [CONTRIBUTING.md](CONTRIBUTING.md).
