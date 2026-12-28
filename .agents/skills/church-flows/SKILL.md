---
name: church-flows
description: "Use when somebody wants to see, understand or change how the church's work is done: what happens each week and in what order, a step added, dropped or moved, a place they post to started or stopped (YouTube, Spotify, Facebook, the podcast), being asked before something or no longer asked, a job you should take over from now on, or an old routine nobody needs. Use it for 'from now on', 'every week', 'stop doing', 'instead of', even if nobody says 'flow'. Answering \"got it\" changes nothing: you will not remember, and the work goes on as before until it is changed with this skill. For one sermon only, use church-sermon."
---

# How the work is done, and changing it

Read `AGENTS.md` at the top of the church's folder first, if you have not in this chat: it holds what keeps the church safe. Above all: write no prayer, no sermon and no counsel, whoever asks (`church-voice`). Run every command from there; if `churchkit` is not found, type `./churchkit`.

Each of the church's jobs is a flow: a file `flows/NAME.toml` that names each step, who does it, and what it waits for. Say "how we do the sermon" to people, and not "the flow".

## Show it

```sh
churchkit map              # all the jobs in one picture, and in words
churchkit map FLOW         # one, step by step
```

**Give them the picture itself:** attach the file it names. If you cannot attach here, say where it is. For all the jobs the command prints words too: send them as they are. For one job, read the picture and `flows/FLOW.md`, and say in three or four sentences what they do and where they are asked. Add nothing that is not there. `churchkit flows` is for you: it says what is not set up.

## Change it

**Show first, then change.** They said what they want; they have not seen what goes with it. So a change to the steps takes two messages: the picture, and after their yes, "done".

1. **Find all of it.** For a place they post to: `churchkit place NAME` lists every flow and setting that names it, and what the website plays from there. Otherwise read `flows/FLOW.toml`.
2. **Change a copy:** `cp flows/FLOW.toml work/FLOW.toml`, and edit the copy. How each change is written: [references/changes.md](references/changes.md).
3. **Make the picture:** `churchkit map FLOW --to work/FLOW.toml`. Read all it lists. If something is there that nobody asked for, mend the copy.
4. **Send the picture, and ask one question.** Say in plain words what goes, what is new, and what they would miss: a reminder that stops, a sound the website played from there, a yes nobody is asked for any more. **Then wait. Change nothing yet.**
5. **When they say yes** (`OWNER` is whom `churchkit people` calls the owner):
   ```sh
   cp work/FLOW.toml flows/FLOW.toml      # and the settings from step 1, in config/
   churchkit flows write
   churchkit flows                       # is it sound, and is each tool set up? Programs the kit gets by itself
   churchkit agree                       # does it list this change, and only this?
   churchkit agree --by OWNER --way chat --words "their yes, word for word"
   ```
6. Write in `agent/decisions.md` what changed, why, and who decided. Then `churchkit check` and `churchkit save "..."`. If saving fails, the change holds here all the same: say "it is changed, and not backed up yet", and go to `church-connections`.

**One exception.** If the only thing that changes is who is asked for a yes, use `church-people`: their sentence is enough.

**If somebody other than the owner or an admin asks,** show it to them if you like, and put the question of step 4 to an admin.

## Take on a new job

Ask how they do it now, what starts it, what they want at the end, and who says yes. Ask only for what they have not said. Then find the nearest example in [references/ways-to-begin.md](references/ways-to-begin.md), copy it into `work/`, and go on at step 3 above. Try it on one sermon before you count on it.

- **A job for one time only** gets no flow: `docs/looking-after-flows.md`, "A job you only do once".
- **It is no sermon, service, song or clip:** `church-build`. **It only reminds:** `church-reminders`.
- **It needs an account that is not connected:** `church-connections`, before you promise it.

## One that is not needed

If `churchkit flows` says one looks left over, ask once: keep it, or put it away? Then `churchkit flows keep NAME --by WHO`, or `away`. `back` brings it back. Nothing that it made is lost.

## What to say back

No command and no file name, unless they ask. Before: "Here is how it would go. The one thing you would notice: ... Shall I change it?" After: what is different from now on, and when they will first see it. Name what is posted already and stays.

## Seldom needed

`docs/flows.md` (the file, all of it), `docs/your-own-flow.md` (changes, and a draft by `churchkit plan`), `docs/settings.md` (a tool's settings), `docs/looking-after-flows.md` (the pictures; a step that is gone).
