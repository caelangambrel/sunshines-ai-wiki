# Connect your agent

Every vault made from this recipe already carries the files each agent looks for. Start your agent **inside the vault folder** and it finds the rules (`AGENTS.md`) and the four skills on its own. Nothing to install.

All of these files are generated from one source by `scripts/agents.py`: the skills live once in [`skills/`](../skills/README.md) and the rules once in the vault's `AGENTS.md`. Every other file only points there, so they can't drift apart.

## Agents that read the vault folder

| Agent | Reads the rules from | Finds the skills in | Notes |
|---|---|---|---|
| **Codex** (ChatGPT's coding agent) | `AGENTS.md` | `.agents/skills/` | Built in. Type `$wiki-ingest` or just ask. |
| **Claude Code** | `CLAUDE.md` (imports `AGENTS.md`) | `.claude/skills/` | Or install the plugin, below. |
| **Gemini CLI** | `GEMINI.md` (imports `AGENTS.md`) | `.agents/skills/` | Or install as an extension, below. |
| **Antigravity** | `AGENTS.md` | `.agents/skills/` | |
| **OpenCode** | `AGENTS.md` | `.agents/skills/`, `.claude/skills/` | |
| **OpenClaw** | `AGENTS.md` | `.agents/skills/` | Use the vault as the workspace, or add it under `skills.load.extraDirs`. |
| **Hermes** | `AGENTS.md` | `.agents/skills/` | Project skills load after `hermes skills trust` in the vault. To use them everywhere, add the vault's `.agents/skills` to `skills.external_dirs` in `~/.hermes/config.yaml`. Don't add a `.hermes.md`: Hermes loads only the first context file it finds, and that one comes before `AGENTS.md`. |
| **Cursor** | `AGENTS.md` | `.claude/skills/` (current builds also `.agents/skills/`) | |
| **GitHub Copilot** | `AGENTS.md`, `.github/copilot-instructions.md` | `.agents/skills/`, `.claude/skills/` | |
| **Grok Build** | `AGENTS.md`, `CLAUDE.md` | `.grok/skills/` (terminal), `.agents/skills/` (agents window) | |
| **Windsurf** (now Devin Local) | `AGENTS.md` | `.agents/skills/` | |
| **Kiro** | `AGENTS.md` | `.kiro/skills/` (IDE), `.agents/skills/` (CLI) | |
| **Pi** | `AGENTS.md` | `.agents/skills/` | |
| **Cline** | `AGENTS.md` | ask for the workflow by name; it reads the skill file | |
| **Aider** | `.aider.conf.yml` loads `AGENTS.md` | none (Aider has no skills); ask for the workflow by name | |

These are hidden folders: Obsidian doesn't show them, and `vault.py` skips them.

### Install once, use in every vault

- **Claude Code plugin:** in Claude Code 2.1.275 or later, run `/plugin install sunshines-ai-wiki --marketplace caelangambrel/sunshines-ai-wiki`. On older versions, run `/plugin marketplace add caelangambrel/sunshines-ai-wiki`, then `/plugin install sunshines-ai-wiki@sunshines-ai-wiki`. The repo is private for now, so this works only for accounts with access to it.
- **Gemini CLI extension:** `gemini extensions install https://github.com/caelangambrel/sunshines-ai-wiki`.
- **Any skills folder:** `python3 scripts/new_vault.py <vault> --skills ~/.agents/skills` (Codex, Gemini CLI, Antigravity, OpenCode, OpenClaw, Pi, Hermes and Grok Build all read `~/.agents/skills`) or `--skills ~/.claude/skills` for Claude Code.
- **Whole repo as one skill:** the root [`SKILL.md`](../SKILL.md) makes this repo a skill by itself, like karpathy-llm-wiki. Clone it into a skills folder (for example `git clone https://github.com/caelangambrel/sunshines-ai-wiki ~/.claude/skills/sunshines-ai-wiki`) and it can make new vaults and route to the four workflows.

### A vault you already have

```bash
python3 scripts/agents.py install ~/Vaults/MyVault
```

Adds the agent files and real copies of the skills. It changes nothing else, keeps any file of yours that has the same name (your own `CLAUDE.md`, say; `--force` replaces it), and updates older copies of these skills. Run it again after you pull a new version of the recipe. To bring the vault's folders onto the recipe, see [Bringing an existing vault over](existing-vault.md).

## Apps that don't read a folder on your computer

These run in the cloud or beside your cursor, so they can't see your vault folder unless you give it to them. There is no native hook; here is what does work.

First make the upload files:

```bash
python3 scripts/agents.py zip dist/
```

That writes one zip per skill and `dist/sunshines-ai-wiki.zip` (the root skill, all four skills, the vault template and `new_vault.py`). No vault content goes into it.

| App | What works | What doesn't |
|---|---|---|
| **Manus** | **Skills → + Add → Upload a skill** with a zip from `dist/`, or **Import from GitHub** once the repo is public. Then let Manus work on a vault it can reach: a private GitHub repo of your vault through its GitHub connector, or files you upload. | It can't see a vault that only lives on your Mac. |
| **ChatGPT** (the chat app) | Upload a skill zip from `dist/` where your plan offers custom skills, or paste the chat prompt below. Good for turning a pasted text or screenshot into ready-to-save notes. | It can't write into your vault; you copy what it gives you into `00-inbox/` or the vault. For real work on files use Codex, above. |
| **Grok** (grok.com and the app) | Grok Skills: upload `skills/wiki-ingest/SKILL.md` (or tell Grok to save the chat prompt below as a skill). | Same as ChatGPT: it can't write into your vault. **Grok Build** (the coding agent) is different and reads the vault directly, see the table above. |
| **Hey Clicky** | It's a voice helper beside your cursor that can see your screen and start agents. Its docs show no way to load rule files, skills or MCP servers. Ask it to start Claude Code, Codex or another agent above inside your vault folder, then talk to that agent. | No setup file exists for it, so there's nothing to add to the repo. |
| **Composio** | Composio gives an agent your apps (Gmail, Slack, Calendar). It doesn't load skills itself. Pair it with any agent above: Composio fetches the messages, this recipe files them. Its setup command for coding agents is in Composio's own docs. | It isn't a place the wiki runs. |

### The chat prompt (any chat app)

Paste this, then paste or attach the message, email or screenshot:

> You help me keep a Sunshine's AI Wiki vault in Obsidian. For what I paste next, give me markdown files I can save. (1) One raw note: frontmatter `type: raw`, `title`, `source_app`, `from`, `to`, `sent_at`, `source_ref`, `source_link`, `attachments`, `tags: [raw]`, then the original words exactly as sent, never reworded. (2) One item note per ask, idea, task, promise or decision in it: frontmatter `type: item`, `kind` (ask, idea, task, promise or decision), `title`, `status: inbox`, `from`, `to`, `source_app`, `sent_at`, `raw` (a relative link to the raw note), `attachments`, `tags: [item]`, then `## Original` quoting the exact words, `## My reply` with "No reply yet", and `## Notes`. Only use names, dates, numbers and quotes that are in what I pasted; leave a field empty rather than guess. Mark anything you concluded with `^[inferred]`. Name files `YYYY-MM-DD-sender-short-title.md`.

Save what it gives you into the vault's `00-inbox/`. The next time an agent from the table above runs **"ingest my inbox"**, it checks and files them properly (hashes the raw copy, links people, updates the wiki).

Related: [Getting started](getting-started.md), [Bringing in your messages, mail and photos](bringing-in-sources.md)
