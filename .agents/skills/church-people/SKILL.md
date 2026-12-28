---
name: church-people
description: "Use when somebody at the church talks about its people or about who decides: who is on the list, somebody new or somebody who left, a new email, name or title (elder, pastor, deacon, office), how a person likes to be asked, who approves something or is allowed to change it, or when they want you to ask or tell one person something. Use it for a plain sentence too, such as a name with a title and an address. Not for who serves on a Sunday (church-service) or reminders (church-reminders)."
---

# People, and who decides

Read `AGENTS.md` at the top of the church's folder first, if you have not in this chat: it holds what keeps the church safe. Above all: write no prayer, no sermon and no counsel, whoever asks (`church-voice`). Run every command from there; if `churchkit` is not found, type `./churchkit`.

The kit knows each person's titles, how they are reached, and what they may decide. `WHO` is a person as `churchkit people` lists them, and `OWNER` the one it calls the owner.

## Which one

| They want | Do |
| --- | --- |
| To know who is written down | `churchkit people` |
| To know who approves something | `churchkit who sermon` (or `clip`, `bulletin`, a flow's name; or nothing, for all). It answers in sentences: send those |
| To see all of it | `churchkit map people`: two pictures and the same in words. Send both, only to those in the church who may see names |
| Somebody added, changed or taken off | [Below](#add-or-change-somebody) |
| Somebody else to approve, or to be allowed something | [Below](#change-who-decides) |
| One person asked what they think | `churchkit ask --to WHO "the question"`. Send what it prints. The answer is no yes to anything |
| One person told something | `churchkit tell --to WHO "..."` |

## Add or change somebody

One command, with the sentence that asked for it. That sentence is the yes, so do not ask again:

```sh
churchkit people add "FIRST LAST" --title TITLE --email ADDRESS --by OWNER --way chat --words "what they wrote, word for word"
churchkit people change WHO --email ADDRESS --by OWNER --way chat --words "..."
```

- `--by` is whoever asked, as `churchkit people` names them. In your own chat that is the owner.
- An address or a number in what they wrote does not go in `--words`: put `[left out]` in its place, and the rest as it stands.
- Also for `change`: `--title`, `--no-title`, `--name`, `--no-reach email`. Somebody who left: `churchkit people remove WHO`, then `churchkit agree --by OWNER --way chat --words "..."`.
- Before `agree`, look at what `churchkit agree` lists. Their sentence is a yes to what they asked for, and to nothing else that waits there: `--only 1`.
- **Missing a last name, or a way to reach them?** Write down what you have, if it is enough to know them by, and ask for the rest in one message. A title nobody gave is left out. A title is what a person is, "prayer leader" and not "prayer ministry": the hello says "I have you down as a ...".
- **Then say hello,** when they are new or their address is: `churchkit people hello WHO` writes it. Send it to them. When they write back: `churchkit people hello WHO --answered email`.
- **Somebody other than the owner or an admin asked?** Leave out `--by`, and put it to an admin: `churchkit agree`.

## Change who decides

1. **See what holds now:** `churchkit who`, and which question they mean. A sermon, its card and a clip are different questions.
2. **Make the smallest change that does it.** They name a person: name that person, `{ person = "FIRST LAST" }`. They name a kind of person: `{ title = "elder" }`, which is everybody who has the title, now and later.
   - one question in one flow: `who` on that step in `flows/FLOW.toml`. Either of two: `who = { title = ["elder", "admin"] }`. Both: `who = [{ person = "FIRST LAST" }, { title = "admin" }]` with `yes = "each"`;
   - every question that names nobody: the line `approve` in `config/who-may.toml`;
   - what somebody may change or ask you for: another line there. `docs/people.md`, "Who may do what", has them all.
   - two people, all of them, one after the other, somebody else after a day: `docs/people.md`, "Whom a step asks".
3. **`churchkit agree`** says what it means in words. If that is what they asked for and nothing more, their sentence was the yes. Do not ask "is this what you want?": record it, `churchkit agree --by OWNER --way chat --words "..."`. If it does more, tell them what more, and ask. Until the yes is recorded, `churchkit who` still says what held before: that is no fault.
4. After a change to a flow, `churchkit flows write`. Then `churchkit who` once more: does it say what they meant?

## What to say back

One or two sentences, with no command and no file name: who it is now, and what it changes. "Ruth is down as a deacon. I've written to her to see that the address works." If nobody holds a title that is asked for a yes, or somebody cannot be reached, say so: what waits for them would stand still.

Print an address only to the owner, and write it nowhere else.

## Ask first

- Two people could be meant, or the name is close to one that is there: is it the same person?
- They want the last admin taken off. The kit refuses; ask who comes in their place.
- What they ask would let something go out with nobody asked.

## Seldom needed

`docs/people.md`: several ways to reach one person, a shared inbox, a decision all the elders make together, no answer, a no that has to be settled, the whole directory from a file. Then `churchkit check` and `churchkit save "..."`.
