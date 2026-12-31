---
name: church-setup
description: "Use when the church is new to this and nothing is set up yet, when a new agent or a new computer takes over the work, or when somebody asks how it all fits together or what would happen if you were gone."
---

# Begin, or move

Read `AGENTS.md` at the top of the church's folder first, if you have not in this chat: it holds what keeps the church safe. Above all: write no prayer, no sermon and no counsel, whoever asks (`church-voice`). Run every command from there; if `churchkit` is not found, type `./churchkit`.

Begin with `churchkit check`. Read the part you need, and then do it:

- `docs/start.md`: from nothing, stage by stage
- `docs/by-yourself.md`: without an agent
- `docs/how-it-works.md`: the overview
- `docs/for-the-agent.md`, "Stay replaceable", and `agent/setup.md`: moving

A new agent or a new machine: `./churchkit skills link` first, from the top of the church's folder. It puts `churchkit` on the path, links the skills where you look for them, and adds one line to your own instructions. What drawing, transcribing or YouTube need, the kit gets when it is first used; ahead of time: `churchkit fetch services transcribe youtube`.

Before you finish: `churchkit check`, and `churchkit save "..."` if anything changed.
