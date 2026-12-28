---
name: church-search
description: "Use when somebody wants to find or count something in what the church has kept: which sermons were on a book, a passage or a subject, what the pastor said about something, who preached when, when a song was last sung, how many sermons a year had, a summary for the annual meeting. Read only: it changes nothing."
---

# Find something in the church's own sermons

Read `AGENTS.md` at the top of the church's folder first, if you have not in this chat: it holds what keeps the church safe. Run every command from there.

Begin with `uv run kit show SERMON`. Read the part you need, and then do it:

- `docs/data-format.md`: where sermons (`data/sermons/`), transcripts, services and songs stand, and what each holds
- `docs/songs.md`: when a song was sung

Before you finish: `uv run kit check`, and `uv run kit save "..."` if anything changed.
