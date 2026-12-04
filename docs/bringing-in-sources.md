# Bringing in your messages, mail and photos

Everything enters the vault the same way: put it in `00-inbox/`, then tell your agent "ingest my inbox". The agent splits it into raw files (one per message, or per burst from one sender), copies photos into `raw/attachments/`, and makes an item for every ask, idea or promise. What follows is how to get each kind of source into the inbox in a form the agent can read.

Start small: one conversation, one month. Check the items it makes, then do the next batch. A big export goes through the bulk-ingest plan in [AGENTS.md](../vault-template/AGENTS.md) (the agent shows the plan and waits for your yes).

## Texts

| Source | How to export | Drop in the inbox |
|---|---|---|
| iMessage and SMS on a Mac | [imessage-exporter](https://github.com/ReagentX/imessage-exporter) (free, open source). Give your terminal Full Disk Access in System Settings first. | The `.txt` file for the conversation, plus its attachments folder |
| Android SMS | An SMS backup app that exports XML or HTML | The export file |
| WhatsApp | In the chat: More, Export chat, Include media | The `.zip` it makes |
| A few messages | Screenshot them, or copy and paste into a note | The screenshots, or the note |

An example iMessage export of one year as text, with attachments copied next to it:

```bash
imessage-exporter -f txt -c clone -s 2025-01-01 -e 2026-01-01 -o ~/Desktop/imessage-2025
```

Run `imessage-exporter --help` for the current flags, including how to pick a single conversation. Then copy only the conversations you want into `00-inbox/`, not the whole export.

## Email

- **A few emails:** forward or save each as a `.eml` file into `00-inbox/`, or copy the text into a note with a first line like "Email from Jordan Lee, 14 March 2025, subject Newsletter".
- **A whole mailbox or label:** Google Takeout gives you an `.mbox` file. Export one label, not the whole account.
- **With an agent that has a mail connector:** ask it to save the matching emails to `00-inbox/` as notes, one per email, with sender, date, subject and the permalink. Those fill `source_link`.

## Slack and other chat

- **A thread:** copy the messages into a note and paste the thread's link on the first line. The link becomes `source_link`.
- **A whole workspace:** a workspace admin can export public channels as JSON. Copy only the channels you need into `00-inbox/`.

## Photos, screenshots and files

Drop them straight into `00-inbox/` (Obsidian puts pasted images there already). Add one line in a note next to them saying who sent them, when and where ("iMessage from Jordan, 2 April 2025"), because a photo file alone doesn't say who sent it. The agent writes a description of each photo as its alt text, which is what makes "where are the setup pictures" findable later.

## Calls, voice notes and meetings

Save the transcript or the meeting notes as a note in `00-inbox/` with the date and who was there. `source_app` becomes `call`, `voice` or `meeting`.

## Privacy

Exports hold other people's messages and often codes, card numbers and addresses. The agent redacts codes and numbers at ingest ([AGENTS.md](../vault-template/AGENTS.md), section 8), but you choose what goes in: export only the conversations the vault is for. Never push a real vault's `raw/`, `items/` or `wiki/people/` to a public repo.

Related: [Getting started](getting-started.md), [Bringing an existing vault over](existing-vault.md)
