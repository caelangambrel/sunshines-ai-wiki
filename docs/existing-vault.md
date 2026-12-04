# Bringing an existing vault over

The recipe never touches a vault on its own. Adopting one is a planned migration you approve first.

## The plan the agent should show you before changing anything

1. **Snapshot.** Commit the vault to git (or copy it) so every step can be undone.
2. **Add the rule files** next to your notes: `AGENTS.md`, `HOME.md`, `_meta/`, `templates/`, `scripts/`, and the empty folders that don't exist yet. Then run `python3 scripts/agents.py install <vault>` from the recipe to add every agent's files and skills; it keeps any file of yours with the same name. Nothing existing is renamed in this step.
3. **Map your folders.** The agent proposes a table like the one below and waits for your yes.
4. **Move in small batches** (20 files or fewer), running `python3 scripts/vault.py lint` after each batch. Obsidian's "Automatically update internal links" (on in the template settings) keeps links working when files move inside Obsidian; outside Obsidian, the agent rewrites links itself and lint confirms.
5. **Backfill provenance last.** Old notes rarely say where an ask came from. The agent marks those `source_app: unknown` and lists them, rather than guessing.

## Typical folder mapping

| Common existing folder | Goes to | Note type |
|---|---|---|
| Inbox | `00-inbox/` | unchanged |
| Ideas | `items/` | `item`, `kind: idea` |
| Tasks, To-do | `items/` | `item`, `kind: task` or `ask` |
| People | `wiki/people/` | `person` |
| Accounts, Brands, Companies | `wiki/orgs/` (facts) and `areas/` (your responsibilities) | `org`, `area` |
| Projects | `projects/` | `project` |
| Meetings | `raw/meeting/<YYYY>/` for notes and transcripts, plus items for any asks in them | `raw`, `item` |
| Daily | stays as is, or `raw/journal/<YYYY>/` | `raw` |
| Templates | `templates/` (merge, keep yours) | none |
| A folder named after one person | `wiki/people/<name>.md` plus that person's items | `person`, `item` |

Related: [Getting started](getting-started.md)
