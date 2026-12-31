---
name: church-corrections
description: "Use when something about a sermon that is done or online is wrong or has to go: a misspelled name, a wrong preacher, title or date, a word misheard in the transcript, the wrong topic, a cut that starts late or loses the ending, a sermon to be taken off the website or put back, a video that is gone, a step to be done over. For the sermon still being worked on, use church-sermon."
---

# Put something right, or take it down

Read `AGENTS.md` at the top of the church's folder first, if you have not in this chat: it holds what keeps the church safe. Above all: write no prayer, no sermon and no counsel, whoever asks (`church-voice`). Run every command from there; if `churchkit` is not found, type `./churchkit`.

Begin with `churchkit show SERMON`. Read the part you need, and then do it:

- `docs/fixing-things.md`: each of these has its own heading
- `docs/publishing.md`: what is posted already has to be put right at the place itself

Before you finish: `churchkit check`, and `churchkit save "..."` if anything changed.
