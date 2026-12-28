# Running it on a schedule

> "I want it done by Sunday afternoon without anyone having to remember."

ChurchKit doesn't start by itself. You can have your agent start it on a schedule, set a timer on a computer, or use GitHub.

## What to say to your agent

> Every Sunday at three, look for the new recording and get started.

> Every Friday morning, remind everyone who's serving on Sunday.

> Every day at noon, post whatever is due today, and let me know if something got missed.

Then ask, **"Can you really start on your own, with nobody in the chat?"** Agents differ here. A good one tries it once while you
watch, and tells you how you'd notice if it ever stopped.

**Someone still has to answer.** A schedule can get everything ready, but it can't say yes for you. Tell your agent how to reach
you when you're not in the chat ([People](people.md), [email](providers/email.md)).

---

The rest of this page is for your agent, or for you at a command line.

## A reminder

`uv run kit remind --role slides --every "Saturday 09:00"` writes the flow, and prints the one line to put on your schedule
([Flows](flows.md#a-flow-that-runs-for-the-church-as-a-whole)).

## What the schedule runs

Whatever starts it, it runs the same command:

```sh
uv run kit go --start     # look for what is new, then do every step a program can do
```

If nobody reads what the schedule prints, only run this one. Don't add `uv run kit next`. When something has changed, `next` marks the new question as
asked, so only run it if you're really going to ask someone.

## What a timer can and cannot do

A timer can only run programs. So on a schedule, ChurchKit can import, download, even out the volume, transcribe, make cards and slides from your approved design, make videos, captions and bulletins, and save. If you set
`answered_by = "gemini"` on the writing tools ([Settings](settings.md)), it also writes the
summaries and the posts.

It can't do your agent's jobs, like posting through a website or designing a new card each week, and it can't approve anything. Those steps wait.

So:

| The flow | On a timer alone |
| --- | --- |
| [A website from what you already post](website-from-posts.md), with Gemini writing the summaries | Finishes by itself. Nobody has to do anything. |
| The same, with an agent writing the summaries | Gets as far as the transcript. The agent does its part the next time it runs. |
| Any flow with a pause | Gets everything ready, and waits for approval. |
| The bulletin, from a service that's already in ChurchKit | Makes it again whenever the service changes. |

## An agent's own schedule

Most agents with their own computer can start themselves, with a schedule, a reminder
or an incoming message. If your flow needs the agent anyway, this is the best way to run it.

Each time it starts, the agent should:

1. Look for a new recording, and start the sermon with it:
   `uv run kit start weekly --file ...`. If your flow imports sermons, skip this, because
   `go --start` does it.
2. Run `uv run kit go --start`.
3. Run `uv run kit next`, and do its own steps.
4. At a pause, ask for approval the way the church chose, and wait for an answer.

Good to know:

- You can't start some agents from outside. An email to the agent when there's a new recording may
  work. Have it check on a schedule too, in case it misses the email.
- A scheduled run is different from one you start in
  the chat. Nobody is there to press approve, and sign-ins may have expired. Test
  a scheduled run before you count on it ([Start here](start.md), stage 9).
- Write what starts the work, and where it is set, in `agent/setup.md`.

## A job that comes around

A flow [for the church as a whole](flows.md#a-flow-that-runs-for-the-church-as-a-whole) is begun afresh each time, so its schedule
runs two commands:

```sh
uv run kit run friday && uv run kit go friday
```

`uv run kit run` won't start a new run if the last one isn't finished. Have the agent tell you when that happens.
For a yearly job, like servicing the furnace, use a [record with a date](data-types.md) and a step that says "not yet" until the date is close. Then a daily
`uv run kit go` is all you need.

## Something that goes out on a day

You can give a clip or a sermon a day to go out, `goes_out`, and a time ([On its day](clips.md#on-its-day)). ChurchKit posts it between that time and midnight, in your church's time zone. So the schedule has to run
`uv run kit go` **on that day, after that time.** It's best to run it more than once. If a connection dropped the first time, the second run finishes the job.

- Run it every day. It only posts what's due.
- A timer uses the computer's time zone. If that isn't your church's, adjust for it, and leave some time before midnight.
- When `kit go` prints **"to tell the church:"**, something missed its day. Have your agent pass that on, or check with `uv run kit clips`.

## A timer on your own computer

If the computer is on at that time, it can run every step that's a program. It uses your
own internet connection, which YouTube allows, and your graphics card if you have one.

**Linux or macOS,** with cron (`crontab -e`). Sundays at three in the afternoon:

```
0 15 * * 0  cd /home/you/church-kit && uv run kit go --start >> work/schedule.log 2>&1
```

**Windows,** with Task Scheduler:

```
schtasks /Create /TN "ChurchKit" /SC WEEKLY /D SUN /ST 15:00 /TR "cmd /c cd /d C:\church-kit && uv run kit go --start >> work\schedule.log 2>&1"
```

The log is in `work/`, so it stays on the computer. Saving has to work from that account without asking for
anything ([Saving the church's work](saving.md#choosing-how-it-gets-there)).

## GitHub's schedule

GitHub can run ChurchKit on its own computers, so yours doesn't have to be on. This works well for
**a podcast, with Gemini writing the summaries.** YouTube blocks GitHub, so for that you need
your own computer or an agent's.

A private repository gets 2,000 free minutes a month. GitHub needs about an hour to transcribe an hour of
preaching. That's plenty for a sermon each week, but not for years of old ones.

Run it by hand the first time (the **Run workflow** button) and read its log.

Write this file as `.github/workflows/sermons.yml`, and save it (`uv run kit save "A schedule"`). GitHub only accepts this file from a
token that's allowed to change workflows ([GitHub](providers/github.md)). If the church has written `paths` in `config/github.toml`, `.github/workflows` has to be among
them, or the next save stops and says so. Without a token that may do it, add the file on the repository's page
(**Add file**, **Create new file**), and run `uv run kit pull`:

```yaml
name: Look for new sermons

on:
  schedule:
    - cron: "0 21 * * 0"        # Sundays at 21:00 UTC. GitHub's clock is UTC.
  workflow_dispatch:

permissions:
  contents: write               # to save the new sermon
  actions: write                # to start the website's workflow afterwards

concurrency:
  group: sermons
  cancel-in-progress: false

jobs:
  sermons:
    runs-on: ubuntu-latest
    timeout-minutes: 180
    steps:
      - uses: actions/checkout@v4

      - uses: astral-sh/setup-uv@v5
        with:
          enable-cache: true

      - name: Install ffmpeg
        run: sudo apt-get update && sudo apt-get install -y ffmpeg

      - name: Keep the speech-to-text model between runs
        uses: actions/cache@v4
        with:
          path: ~/.cache/huggingface
          key: whisper-large-v3-turbo

      - run: uv sync --locked --extra transcribe

      - name: Say who is saving
        run: |
          git config user.name "github-actions[bot]"
          git config user.email "41898282+github-actions[bot]@users.noreply.github.com"

      - name: Find new sermons, and do every step a program can
        env:
          GEMINI_API_KEY: ${{ secrets.GEMINI_API_KEY }}
        run: uv run kit go --start --limit 3

      - name: Have the website made
        env:
          GH_TOKEN: ${{ github.token }}
        run: gh workflow run site.yml
```

What it needs, and why each part is there:

- **The flow ends with `save`,** and `way = "git-push"` in `config/github.toml`. That step saves the new sermon.
- **`GEMINI_API_KEY` as a repository secret** (Settings, Secrets and variables, Actions),
  and `answered_by = "gemini"` in `config/read-transcript.toml`.
- **The last step rebuilds the website.** When one workflow saves something, GitHub doesn't start the others by itself.
- **`--limit 3`** keeps each run short. GitHub's computers don't have graphics cards, so
  transcribing is slow. It's better to do a lot of old sermons
  on your own computer ([A website from what you already post](website-from-posts.md)).
- **The time** is in UTC, and GitHub may start late when it's busy.
- **If a step fails,** the run is red in the Actions tab. You don't lose anything,
  and the next run picks up where this one stopped.

## Starting when a recording arrives

Recordings don't always arrive on time. If your church sends them through something that can send a message, like a form or a
shared folder with notifications, have that message start the agent. Keep the timer as
a backup.

## Whichever you choose

- **Someone still has to check in.** `uv run kit next` lists what's waiting for your
  agent or for a person. If nobody looks, a sermon can wait for approval
  for weeks.
- **You can run it as often as you like.** It doesn't repeat finished steps, and an import only adds
  what's new.
- **Two runs at the same time are fine** in the same folder on one computer. If one is already doing a step,
  the other skips it. Two computers, or two copies of the folder, don't know about
  each other, so only let one of them post.
- **If something changes after a question was asked,** `uv run kit next` asks it again.
