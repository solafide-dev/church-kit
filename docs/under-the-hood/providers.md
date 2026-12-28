# Providers, ways in, and falling back

How the kit reaches an outside system, how a church chooses the way, and what happens when that way fails.

## The four words

| Word | What it is | Where |
| --- | --- | --- |
| Provider | one outside system | `providers/NAME/provider.toml`; a church's own in `custom/providers/NAME/`, called `custom-NAME` |
| Service, action | what can be asked of it: `posting.post`, `repository.send` | `[services.*]` in that file |
| Way | how to get in: a `program` or the `agent` | `[[ways]]` |
| Tool | what of the church's work wants the action: `through = "posting.post"` | `tools/NAME/tool.toml` |

Two providers may offer the same service. The tool names only the service, and `tools.provider_of` finds the provider: the one that is named; else the one called like the place; else the only one that offers it.

```mermaid
flowchart TD
  S[step of a flow] --> T[tool]
  T --> V[service.action]
  V --> P[provider]
  P --> W{way in}
  W -- program --> C["WAY_SERVICE_ACTION<br>in provider.py"]
  W -- agent --> I["WAY.md, written<br>into the job"]
```

A program way is a Python function whose name is made of the three words: the way `token` for `posting.post` is `token_posting_post` (`providers.call`). An agent way is a text: `providers.instructions` takes what stands in `WAY.md` before the first heading and what stands below
`## posting.post`, puts the church's settings into it, and adds `## posting.find` as "Before you do it, look first", and the church's notes from `resources/NAME/notes.md`.

If `WAY.md` has no heading for the action, nothing says so: the job then has the general part alone.

## The church's side

One file, `config/NAME.toml`:

<!-- church: outside, git -->
```console
$ cat config/custom-hall.toml
way = "wire"
fallback = ["by-hand"]

[setup]
trial_post = true
hand_tried = true
```

- `way`: the one in use. A service that only one way serves needs none (`providers.chosen`).
- `fallback`: others, in order.
- `[setup]`: what a person has confirmed.
- Everything else is a setting that `provider.toml` names.

In a church with an admin, a changed `way` or `fallback` waits for a yes (`agreed.in_force`). What stands below `[setup]` counts at once.

## When is a way ready

`providers.setup_state` goes through the way's list. Each item has a check:

| Check | Done when | If not |
| --- | --- | --- |
| `program:git` | it is on the path | stops the step |
| `python:yt_dlp` | the module is there | stops the step, or is fetched first |
| `setting:NAME` | the setting is filled in | stops the step |
| `secret:NAME`, `credential:NAME` | the key is on this machine, or in the agent's store | stops the step |
| `confirm:NAME` | `NAME = true` below `[setup]` | does not stop `churchkit do`; `churchkit check` warns |

So a step can run whose way nobody ever tried. For posting by a program `churchkit go` waits for the trial (`runner.awaiting_trial`).

## Falling back is a text

**The kit never changes over to another way by itself.** When a program way fails in a step, `runner.Job.through` raises `runner.WayFailed`, and `runner._do` writes the agent a job. What is in it comes from `providers.repair`.

<!-- hidden:
mkdir -p work/2026-12-27-the-good-shepherd work/hall
printf x > work/2026-12-27-the-good-shepherd/recording.mp3
churchkit flows write
churchkit pass 2026-12-27-the-good-shepherd approve --by "the pastor"
echo shut > work/hall/weather
-->
```console
$ churchkit go
2026-12-27-the-good-shepherd: Post the sermon to a place
  The Hall, the way "wire", failed: The Hall answered 503.
  so this one is now the agent's. What to do is written in /home/you/church/work/2026-12-27-the-good-shepherd/hall/job.md

ran 0 steps
waiting:
  2026-12-27-the-good-shepherd  hall: code (it did not finish)
$ sed -n '/### The Hall: the way "wire" failed/,/^## What to hand back/p' work/2026-12-27-the-good-shepherd/hall/job.md
### The Hall: the way "wire" failed

This church gets in to The Hall by the way "wire". It failed just now:

    The Hall answered 503.

Do these in order. The work still has to be done.

1. **Repair it.** `agent/setup.md` has the steps by which each key and connection was made. Follow them to make it work again (a key that has run out is made again; a sign-in that has lapsed is signed in again; where the message speaks of neither, both stay as they are), run `churchkit provider custom-hall --check`, and then run this step again. Do not ask a person to type a password or a sign-in code into the chat.

2. **If you cannot repair it now, fall back.** This church has also set up: by-hand. Use the first that works. Before you do anything that puts something up, look at the place itself: if the failed try got part of the way, finish that one; never do it twice. Do not fall back to anything that costs money.

### Getting in to The Hall: the way "by-hand"

Go to the Hall.

Pin the title and the words up on the wall.

When you learn something that would have saved you time here (a page that moved, a button's new name, an order that works), write it in `resources/custom-hall/notes.md` before you finish, so the next run starts from it.

3. **Tell the church**, in the way it chose to be told (`churchkit tell`): that the usual way failed, what you did instead, and what needs fixing. Write it in `agent/hurdles.md` too. The next run starts from "wire" again.

## What to hand back
```

```mermaid
flowchart TD
  A[program fails] --> B[job.md]
  B --> C[agent repairs]
  C --> D[churchkit do:<br>the program again]
  B --> E[agent uses the<br>next way]
  E --> F[answer.json,<br>churchkit do]
  A -. nothing changed<br>in between .-> G[next churchkit go:<br>the program again]
```

Things to know about it:

- **The exit code is 0,** and the count says "ran 0 steps". What failed stands in the lines above it.
- **The step stays a program's.** The next `churchkit go` or `churchkit do` tries the program again, until there is an `answer.json`. If the agent is posting by hand meanwhile, both post: [Posting](posting.md) shows it.
- **`churchkit next` says nothing of it.** The failure stands in `job.md` alone.
- **A fallback that is a program** is not run. The job tells the agent to write another `way` in the settings, to run the step, and to put it back. In a church with an admin that change waits for a yes, so the step goes the old way.
- **A post that may still arrive** is the exception. Where the place's program says so (`providers.MayYetCome`), the job forbids every other way.
- **Without a step there is no job.** `churchkit save`, `churchkit pull` and `churchkit send` print what failed and end with 1. They name no fallback.
- **An answering model** (`gemini`) falls back to the church's agent, always and with no setting: the job is written as if it had been the agent's.

## A fallback counts only once it is proved

`providers.fallbacks` leaves out a way whose set-up is not all done or confirmed, and `churchkit check` calls it an error. But a confirmation is kept by its name, and several ways of one provider share a name: Facebook's three, YouTube's two and Drive's two. There a trial by one way
proves all of them for the kit ([churchkit provider](commands/provider.md)).

## Who makes sure

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| A step runs only with a way whose program, settings and keys are there (`providers.lacking`) | To repair the way, or to use the next one | Whether it did, or stopped at the first sentence |
| An unproved fallback is not named in the job (`providers.fallbacks`) | To use no way that costs money | What a way costs: `provider.toml` has no field for it |
| A failure of the way is told apart from "do not send this" (`private.NotSaved`) | To tell the church, and to write it in `agent/hurdles.md` | Whether the church heard |
| | To put a changed `way` back | Whether it was put back |
