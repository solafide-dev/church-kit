# Running it on a schedule

> "I want it done by Sunday afternoon without anyone having to remember."

A flow says what gets done. Something still has to start it. You have three choices: your agent's own schedule, a timer on a
computer, or GitHub.

## What to say to your agent

> Every Sunday at three, look for the new recording and get started.

> Every Friday morning, remind everyone who's serving on Sunday.

> Every day at noon, post whatever is due today, and let me know if something got missed.

Then ask, **"Can you really start on your own, with nobody in the chat?"** Agents differ here. A good one tries it once while you
watch, and tells you how you'd notice if it ever stopped.

**Someone still has to answer.** A schedule can get everything ready, but it can't say yes for you. Tell your agent how to reach
you when you're not in the chat ([People](people.md), [email](providers/email.md)).

---

The rest of this page is for your agent, or for you at a keyboard.

## What the schedule runs

Whatever starts it, it runs the same command:

```sh
uv run kit go --start     # look for what is new, then do every step a program can do
```

A schedule with nobody reading what it prints runs that and no more. `uv run kit next` is for whoever will ask the
person: it puts a question that has changed anew, and counts it as asked.

## What a timer can and cannot do

A timer can run programs. So a scheduled run does everything in a flow that is code:
importing, fetching, leveling, transcribing, cards and slides from the church's design, videos, subtitles, bulletins, saving. With
`answered_by = "gemini"` on the thinking tools ([Settings](settings.md)), it reads the
transcript and writes the posts as well.

A step that is the agent's (posting through a website, a card that is new each week) and a pause wait for the agent and for a
person. The timer does what it can, and leaves those.

So:

| The flow | On a timer alone |
| --- | --- |
| [A website from what you already post](website-from-posts.md), with Gemini reading | Finishes by itself. Nobody does anything. |
| The same, with an agent reading | Gets as far as the transcript. The agent does the reading when it next looks. |
| Any flow with a pause | Gets everything ready, and waits for the yes. |
| The bulletin, from a service that is here | Made again whenever the service has changed. |

## An agent's own schedule

An agent with its own computer usually has a way to wake itself: a schedule, a reminder,
or a message arriving. That is the natural way to run a flow that needs the agent
anyway.

Have it, each time it wakes:

1. Look for a new recording, wherever the church puts one, and take it in:
   `uv run kit start weekly --file ...`. For a flow that imports, there is nothing to
   look for; `go --start` does it.
2. Run `uv run kit go --start`.
3. Run `uv run kit next`, and do each step that is its own.
4. At a pause, ask the person in the way the church chose, and stop until they answer.

Good to know:

- Some agents cannot be called from outside. An email to the agent's mailbox when a recording is sent can wake such a
  one. Have it look on a schedule as well, in case the email is missed.
- A run started by a schedule, with nobody there, behaves differently from one started in
  a chat: approval cards have nobody to press them, and sign-ins may have expired. Prove
  a scheduled run before relying on it ([Start here](start.md), stage 9).
- Write what starts the work, and where it is set, in `agent/setup.md`.

## A job that comes around

A flow [for the church as a whole](flows.md#a-flow-that-runs-for-the-church-as-a-whole) is begun afresh each time, so its schedule
runs two commands:

```sh
uv run kit run saturday && uv run kit go saturday
```

`uv run kit run` refuses while the last run is unfinished. That is worth knowing about: have the agent tell the church.
A yearly job, such as the furnace, can be a [record with a date](data-types.md) and a step that says "not yet" until the date is close. Then the daily
`uv run kit go` is all it takes.

## Something that goes out on a day

A clip or a sermon may have a day, `goes_out`, and an hour ([On its day](clips.md#on-its-day)). Its posting steps run between that hour, or the beginning of the day, and midnight, by the church's clock. So the schedule has to run
`uv run kit go` **on that day, after that hour,** and best more than once: a second run finds nothing to do, or does what a dropped line left undone.

- Run it every day, and only what is due goes out. A schedule for the posting days alone does as well, until a day is moved.
- The hour of a timer is the machine's. Where that is not the church's, reckon it over, and leave some room before midnight.
- What `kit go` prints after **"to tell the church:"** is a day that went by. A run that nobody reads tells nobody: have the agent pass it on, or look with `uv run kit clips`.

## A timer on your own computer

A computer that is on when the timer fires can run the whole of a flow's code, on your
own connection, which YouTube allows, and on your graphics card if it has one.

**Linux or macOS,** with cron (`crontab -e`). Sundays at three in the afternoon:

```
0 15 * * 0  cd /home/you/church-kit && uv run kit go --start >> work/schedule.log 2>&1
```

**Windows,** with Task Scheduler:

```
schtasks /Create /TN "ChurchKit" /SC WEEKLY /D SUN /ST 15:00 /TR "cmd /c cd /d C:\church-kit && uv run kit go --start >> work\schedule.log 2>&1"
```

`work/` is not saved, so the log stays on the machine. Saving must work from that account without asking for
anything ([Saving the church's work](saving.md#choosing-how-it-gets-there)).

## GitHub's schedule

GitHub can run the kit on a timer on its own machines, with no computer of the church's switched on. It suits
**a podcast feed, with Gemini doing the reading.** YouTube refuses GitHub's machines, so what comes from there needs
a computer of the church's or an agent's.

GitHub gives a private repository 2,000 free minutes a month. An hour of preaching takes its machines about an hour to
transcribe, so a sermon a week fits well, and a back catalog does not.

Run it by hand the first time (the **Run workflow** button) and read its log.

Write this file as `.github/workflows/sermons.yml`, and save it (`uv run kit save "A schedule"`). GitHub takes it from a
token only when that may change workflows ([GitHub](providers/github.md)). If the church has written `paths` in `config/github.toml`, `.github/workflows` has to be among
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
- **The last step has the website made.** What a workflow saves does not start other workflows by itself.
- **`--limit 3`** keeps one run short. GitHub's machines have no graphics card, and
  transcribing takes them long. A back catalog is better
  done on a computer of your own ([A website from what you already post](website-from-posts.md)).
- **The time** is in UTC, and GitHub may start a scheduled run late when it is busy.
- **If a step fails,** the run shows red in the Actions tab, nothing half-done is lost,
  and the next run picks up where this one stopped.

## Starting when a recording arrives

A timer is the simplest trigger, but a recording does not arrive on a timer. Where the
church hands recordings over through something that can send a message (a form, a
shared folder that notifies), have that message wake the agent, and keep the timer as
the fallback. The first step is then the same either way: take the recording in.

## Whichever you choose

- **Someone still has to look.** `uv run kit next` is the list of what is waiting for an
  agent or a person. A timer that nobody reads the result of will leave sermons at a
  pause for weeks.
- **A run is safe to repeat.** A step that is done is not done again, and an import adds
  only what is new.
- **Two runs at once are safe** in the same folder on one machine: a step that one is doing,
  the other leaves to it, says so, and goes on with the rest. Two machines do not know of
  each other: let one of them do the posting.
- **A question asked by a scheduled run is about what was there then.** If something changes
  before the answer, `uv run kit next` puts it anew.
