---
name: church-bulletin
description: "Use when somebody wants the printed bulletin, handout or service sheet: make this Sunday's, add an announcement or an event, change its layout, paper, fold or text size, make it look like an old one they like, print the full words of the songs, or approve it."
---

# The bulletin

Read `AGENTS.md` at the top of the church's folder first, if you have not in this chat: it holds what keeps the church safe. Above all: write no prayer, no sermon and no counsel, whoever asks (`church-voice`). Run every command from there; if `churchkit` is not found, type `./churchkit`.

Begin with `churchkit make bulletin --example`. Read the part you need, and then do it:

- `docs/bulletin.md`: making, changing and approving it
- `docs/orders-of-service.md`: the service it is made from

Before you finish: `churchkit check`, and `churchkit save "..."` if anything changed.
