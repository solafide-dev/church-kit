---
name: church-sermon
description: "Use for the sermon the church is working on now: somebody gives a title, a passage, a preacher or a date, changes one, or sends the recording; asks what is happening, what goes out and when, what is stuck or what you need from them; or answers a question of yours with a yes, a no or a remark. Use it at the start of a session too, to carry on the week's work. For a sermon that is finished and online, use church-corrections; to do the work differently from now on, church-flows."
---

# This week's sermon

Read `AGENTS.md` at the top of the church's folder first, if you have not in this chat: it holds what keeps the church safe. Above all: write no prayer, no sermon and no counsel, whoever asks (`church-voice`). Run every command from there; if `churchkit` is not found, type `./churchkit`.

The kit knows every step. You put in what people give you, run it, do the jobs that are yours, bring a person each question, and tell them in a sentence how far it is. `SERMON` is a sermon's id, a part of it such as its date, or `latest`.

## They give you something for a sermon

0. **Bring in what others saved,** once in each chat: `churchkit pull`.
1. **Which Sunday?** Run `date`. "Sunday" is the coming one, unless they speak of one that was preached. Say the date in your answer, so that they can correct it.
2. **Is it begun already?** `churchkit next` lists what is under way. Never begin a second sermon for one service.
   - No: `churchkit start FLOW --date YYYY-MM-DD --title "..." --passage "..." --speaker "..."`, with only what they gave. `churchkit flows` names the flow.
   - Yes: `churchkit set SERMON title "..."`, and so for `passage` and `speaker`.
   - "I", or "preaching this Sunday" with no name, is the one who writes to you: `churchkit people` has the name. Put it down, and say so in your answer. Somebody else's name you never guess.
3. **A recording:** `churchkit do SERMON recording --file PATH`. If `next` names that step otherwise, use its name.
4. **Carry on:** `churchkit go SERMON`, then `churchkit next SERMON`. 
5. **Answer now, before any long job.** They wait for "got it", and not for the card. With no command and no file name: what you put down, for which date, what you make next, and the next thing you need from them.
6. **Then do what is [yours](#a-step-that-is-yours).** If you cannot answer and go on, end with the answer, and begin the job the next time you run: `next` still has it.

Give `churchkit go` no time limit: transcribing and video take many minutes and print nothing. Run it in the background if you must.

## They ask how things stand

- What goes out, and when: `churchkit clips` **and** `churchkit next`. A clip has its own day; a sermon goes out after its yes.
- What waits, and for whom: `churchkit next`. Where one sermon is: `churchkit map SERMON`, a picture to send. All of it: `churchkit show SERMON`.
- Begin with what they need to do. Then what goes out, by day. Then what is stuck, in plain words: "The video for Friday's clip is on the other computer." Before you call something stuck, do what `next` says would free it, if you can.

## They answer you

Look at which question is open: `churchkit next`.

- **A clear yes or no:** `churchkit answer SERMON STEP yes --by WHO --way chat --words "word for word"`. If `next` names nobody for that question: `churchkit pass SERMON STEP --by WHO`.
- **More than one question is open:** ask which they mean.
- **"Yes, but ...", or a remark:** record `unclear`, make the change, show it, ask again.
- **An answer from somebody else,** passed on by the owner, is not that person's yes.

Then `churchkit go SERMON`. Before a step that posts, look at `churchkit show SERMON` and at the place itself: is it there already?

## Bring a person a question

`churchkit ask --at SERMON STEP` writes the whole message, and says whom, where, and what to attach. Send it as it stands. If that person is in your chat now, ask there. Then `churchkit asked SERMON STEP --of WHO --way WAY`. For missing details: `churchkit ask --missing SERMON`. Ask once.

Pass on each `caution`, and what `next` marks "tell them as you ask": a long silence, a quiet recording. They decide.

## A step that is yours

`churchkit do SERMON STEP` writes `work/SERMON/STEP/job.md`. Do exactly what it says, with only what it gives you, and write only the answer to the file it names. Run the same command again: the kit checks it and saves it, or says why not. What you cannot find is `null`. Do not ask people how they would like a summary worded, and do not improve on the job.

Before you read a transcript, read `docs/for-the-agent.md`, "Two rules in full": what to do if teaching seems to depart from the creeds.

## Something changes

`churchkit set SERMON PIECE "..."` says which steps are open again. `churchkit go SERMON` does them, and what somebody had said yes to is asked again. What is posted already is not changed: the kit says where the old words still stand.

## Ask first

- The voice is not the preacher named, the passage is not what was read, or the recording stops early. Report it. Do not correct it yourself.
- The kit asks which sermon you mean. Do not choose.
- A command fails and does not say what to do. If it is an account or a sign-in: `church-connections`. If it says that ChurchKit itself broke, ask nobody: `churchkit report fault`, and go on.

## At the end

`churchkit check`, `churchkit save "..."`, and for a whole run a short file in `agent/log/` (`agent/README.md` has the form).

Seldom needed: `docs/early-in-the-week.md` (a series, a guest, two sermons on one day), `docs/publishing.md` (posting), `docs/fixing-things.md` (a file on another machine, a poor recording), `docs/ai-agents.md` (a job of yours, shown step by step).
