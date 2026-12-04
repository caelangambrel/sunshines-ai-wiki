# How it blends the four repos

Sunshine's AI Wiki is not a fork of any of these. It takes the strongest idea from each, adds a tracking layer none of them have, and drops what a personal, multi-vault setup doesn't need. Full credits and license notices: [NOTICE](../NOTICE).

| Repo | What it's best at | What this recipe takes | What it leaves out, and why |
|---|---|---|---|
| [karpathy-llm-wiki](https://github.com/Astro-Han/karpathy-llm-wiki) (MIT) | The cleanest statement of Karpathy's pattern in one skill | `raw/` vs `wiki/`; the grounding invariant (every number, date and quote must be found in raw before it's written); ingest triage (new, update, disputed, no material); Outdated and Disputed status blocks; lint split into safe fixes, mechanical reports and judgment calls | Topic subfolders inside `raw/` (here raw is split by channel and year, because "where did this come from" is the question we ask most) |
| [obsidian-wiki](https://github.com/Ar9av/obsidian-wiki) (MIT) | Session memory and scale: 39 skills, manifest, hot cache | `hot.md` so every new session starts warm; a source manifest; marking inferred claims; a per-vault settings file that overrides defaults; people/orgs vs concepts split | The Python package, web UI, session mining and graph exports. Great, but heavy; add them later if you want them |
| [claude-obsidian](https://github.com/AgriciDaniel/claude-obsidian) (MIT) | Safety: nothing gets lost | A visible inbox that's never auto-deleted; SHA-256 hashes that prove raw files never changed; PARA (projects, areas, archive) for things you act on; flat frontmatter; show a plan before any bulk write | The transaction engine and claim ledgers (a lint check gives most of the safety at a fraction of the complexity) |
| [llmwiki](https://github.com/lucasastorian/llmwiki) (Apache 2.0) | Reading experience and MCP | Footnote citations back to the source; an overview hub page; keeping the owner's own notes separate from what a source says; a nightly routine as the way to keep it current | The hosted app, database and Chrome extension. The vault stays plain files, so any MCP server or the Obsidian app can sit on top |

## What's new here

None of the four tracks **asks**. They compile knowledge. This recipe adds the `items/` layer: one note per ask, idea, task, promise or decision someone sent you, with:

- **Provenance**: who sent it (name and the number, address or handle it came from), which app, when, how to find the thread again, and a link to the verbatim raw copy.
- **The original**: their exact words and photos, embedded.
- **Your reply**: what you said back, and when.
- **Status**: inbox, todo, doing, waiting, someday, done or dropped, plus notes and the outcome.

Photos get a written description at ingest, so "where are the setup pictures Jordan sent me" is a text search, not a scroll. `vault.py find` knows that picture, photo, pic, image and screenshot mean the same thing, and ranks items before raw files.

Two more checks that none of the four run mechanically:

- **Quotes are checked against the source.** Lint fails when a line quoted under an item's Original is not in its raw file, so an agent can't put words in someone's mouth.
- **Open items are one command away.** `vault.py open --from "Name" --save` lists what's still open and saves it to `outputs/` for the weekly review.

## Agent support

Of the four, only obsidian-wiki ships files for many agents: `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.hermes.md`, `.agents/skills/` (which Codex loads, so it already works with Codex), `.claude/skills/`, `.claude-plugin/`, `.cursor/`, `.windsurf/`, `.kiro/`, `.pi/skills/`, `.agent/` and Copilot instructions. karpathy-llm-wiki is a single root `SKILL.md` (Codex can load it as a skill, but it has no Codex-specific files). claude-obsidian ships `AGENTS.md`, `GEMINI.md`, a Claude plugin, Cursor, Windsurf and Copilot rules. llmwiki has an `AGENTS.md` for its web app and an MCP server.

This recipe started from obsidian-wiki's set, then checked each folder against that agent's own docs (Dec 2026) and kept only what an agent actually needs. Cursor, Windsurf, Kiro, Antigravity, Cline and Pi now read `AGENTS.md` and `.agents/skills/` or `.claude/skills/` by themselves, so their extra rule folders were dropped. `.hermes.md` was dropped too, because Hermes loads only the first context file it finds and it hid `AGENTS.md`. What's left: `.agents/skills/`, `.claude/skills/`, `.kiro/skills/` (Kiro IDE), `.grok/skills/` (Grok Build terminal), `CLAUDE.md` and `GEMINI.md` (they import `AGENTS.md`), Copilot instructions and Aider's config. It keeps karpathy-llm-wiki's root `SKILL.md` so the repo installs as one skill, and puts the same files **inside every vault**, so the agent works from the vault folder. All of them are generated from `skills/` and `AGENTS.md` by `scripts/agents.py`, and a test fails if any copy drifts. See [Connect your agent](connect-your-agent.md).

Related: [Connect your agent](connect-your-agent.md), [Getting started](getting-started.md), [Bringing in your messages, mail and photos](bringing-in-sources.md), [Bringing an existing vault over](existing-vault.md)
