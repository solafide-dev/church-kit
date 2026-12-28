---
name: church-build
description: "Use when the church wants something the kit does not come with: keep track of events, a retreat, weddings, funerals, visitors, volunteers or building maintenance; a checklist that comes around; small group questions, daily readings, a Spanish summary or a large-print copy from a sermon; a rule nothing may go out without; a system that is not supported; or when you find yourself doing something by hand a second time."
---

# Keep track of something else, or make what is not there yet

Read `AGENTS.md` at the top of the church's folder first, if you have not in this chat: it holds what keeps the church safe. Above all: write no prayer, no sermon and no counsel, whoever asks (`church-voice`). Run every command from there; if `churchkit` is not found, type `./churchkit`.

Begin with `churchkit report look "WORDS"`. Read the part you need, and then do it:

- `docs/data-types.md`: a new kind of record, with its steps
- `docs/custom.md`: a tool, a task, a provider, a check, a piece of data
- `docs/for-the-agent.md`, "Use a tool. Do nothing by hand twice"

Before you finish: `churchkit check`, and `churchkit save "..."` if anything changed.
