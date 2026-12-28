---
name: church-service
description: "Use for the service itself: somebody sends or changes an order of service (a photo, an email, a list, the planning system), wants slides or a file for PowerPoint or OpenLP, the words of a reading, an order kept to start from next time (Christmas Eve, communion), or says who is on slides, sound, music, ushers or the nursery that day. For the printed handout, use church-bulletin."
---

# Sunday's service: the order, the slides, who serves

Read `AGENTS.md` at the top of the church's folder first, if you have not in this chat: it holds what keeps the church safe. Above all: write no prayer, no sermon and no counsel, whoever asks (`church-voice`). Run every command from there; if `churchkit` is not found, type `./churchkit`.

Begin with `churchkit serving --help`. Read the part you need, and then do it:

- `docs/orders-of-service.md`: taking one in, changing it, slides, saved orders
- `docs/design-language.md`, "Slides": how they look

Before you finish: `churchkit check`, and `churchkit save "..."` if anything changed.
