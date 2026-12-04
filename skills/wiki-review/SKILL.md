---
name: wiki-review
description: "Use for the weekly review of a Sunshine's AI Wiki vault, or when the user asks 'what's on my plate', 'what am I waiting on', 'which ideas should I start'."
---

# Weekly review

1. Find the vault, read `AGENTS.md`, `_meta/vault.md` and `wiki/hot.md`.
2. Follow **AGENTS.md section 6.4 (Review)**: lint, `python3 scripts/vault.py open --save` for the open list, new items since the last review by sender, waiting items and who they wait on, anything due in 14 days, ideas that could become projects.
3. Ask the user to decide status on anything unclear. Never mark an item done on your own judgement.
4. Save the review to `outputs/<YYYY-MM-DD>-weekly-review.md` and append a `review` line to the log.
