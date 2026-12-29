# `churchkit make`

Makes something from the church's data on this machine: the whole website, or one thing of one sermon or service. It sends nothing.

<!-- church: outside, git -->
```console
$ churchkit make
bulletin             Make the bulletin
card                 Make the sermon's card
clip                 Make a clip from its sound
openlp               Make a song file for OpenLP
presentation         Make the slides
subtitles            Make subtitles from the transcript
video                Make a video from the audio and the picture
website              Sermon Indexer: the website
`churchkit make website` puts it in dist/. What is made for one sermon, or one order of service, takes its name: churchkit make video SERMON
$ churchkit make website --quick
built 1 sermon pages (1 with transcripts) -> /home/you/church/dist
$ ls dist
all
assets
bible
favicon.ico
index.html
latest.json
made.json
refs
scripture
sermon
topics
$ ls dist/sermon
2026-12-20-the-vine
```

| Option | What it does |
| --- | --- |
| `WHAT` | what to make: a tool whose name begins with `make-`, without that. Left out, it lists them |
| `SERMON` | for what is made for one: whose. A service is `service/ID` |
| `--quick`, `--no-pagefind` | the website without its search index |
| `--base /PATH/` | the website, to be looked at under another path than that of its address |
| `--example`, `--example short` | a bulletin from a made-up service |

## Two different commands

`cli.cmd_make` asks `making.one_at_a_time`, which reads the contract of the tool's task, and then goes one of two ways:

```mermaid
flowchart TD
  A[churchkit make WHAT] --> B{for one, or<br>for all?}
  B -- "for one" --> C[churchkit use<br>make-WHAT SERMON]
  C --> D[work/SERMON/ and<br>the record]
  B -- "for all" --> E[making.make]
  E --> F[dist/]
```

- **For one** it is the same as `churchkit use make-WHAT SERMON`: the tool runs outside any flow, its result goes on the record, and no step of a flow is marked as done. A thing the agent makes gives a job, not a file.
- **For all** it is `making.make`, which only the website uses among the kit's own tools. It holds the tool's settings to its contract, and runs `run_all` in the tool's `tool.py`.

A tool of the church's own called `make-X` in `custom/tools/` is in the list as `custom-X`, and `making._maker` finds it by `X` too.

## The website

It reads every sermon that is not hidden, its transcript and its picture, `data/topics.json`, `config/make-website.toml`, `church.toml`, `design/` and `branding/`. It writes `dist/`, which git ignores, and nothing else.

1. `stops` in `tools/make-website/build.py` looks at the settings, the look and the templates. If one is wrong it ends here, and the old `dist/` stays.
2. It **empties `dist/`**.
3. It writes each page, one JSON file for each chapter of the Bible, `latest.json`, and the search index unless `--quick`.
4. Last, `live.mark` writes `made.json`: by which kit, when, and for each sermon a digest of what its page shows.

```console
$ cat dist/made.json
{
 "base": "/",
 "kit": "0.12.0",
 "at": "2026-12-28T15:01:00+00:00",
 "from": "de4155c3d4",
 "of": "4348ecb89d20",
 "sermons": {
  "2026-12-20-the-vine": {
   "as": "cc5b422c4b05"
  }
 }
}
```

Because `made.json` comes last, a `dist/` that was broken off has none, and [churchkit send](send.md) refuses it.

Which sermons are on it is told by `records.is_public`: the record says `public`, and it has a title, a date, and something to play or a transcript to read. "The Good Shepherd" waits for its yes here, so it has no page. More of that
on [the sermon website](../website.md).

**It is made from the files as they are now,** saved or not. A correction that is only on this machine is on the website that this machine makes and sends.

**`--quick` can reach the public.** The website it made has no search, and nothing in `made.json` says so. See [churchkit send](send.md).

## When it refuses

```console
$ churchkit make hymnal
There is no tool that makes 'hymnal'. What can be made: bulletin, card, clip, openlp, presentation, subtitles, video, website.
[exit 1]
$ churchkit make video
Say for which: churchkit make video SERMON (or service/..., for an order of service).
[exit 1]
$ churchkit make website 2026-12-20-the-vine
website is made from everything the church has, and not from one sermon: churchkit make website
[exit 1]
$ churchkit make video 2026-12-20-the-vine
  needs recording, picture, which this sermon does not have
Not ready.
[exit 1]
$ echo 'colour = "red"' >> config/make-website.toml
$ churchkit make website
config/make-website.toml: 'colour' is not a setting of make-website. Its settings: bible, blocks, credit, inside, listen_label, listen_url, looked, made_by, moved, player, readable, switch, title, url.
[exit 1]
$ ls dist | wc -l
11
```

On GitHub's own run, where a website goes out as soon as it is made, `making.make` also asks `agreed.stops`. With the step it is given there, which has no flow, that function always answers "go on". So this look stops nothing.

## For an agent

- **Reach for it** to look at a website before it goes out, or, in a church where the agent makes the website (`made_by = "agent"`), before `churchkit send website`. In a flow the step does it. Where GitHub makes the website, what is made here
  goes nowhere, and only shows how it will look.
- **Afterwards you know** how many sermons have a page, not which, and not which were left out. `churchkit show SERMON` says why one is not on it.
- **It leaves you** in `dist/`, with no word that nothing was sent, nor what to run next.

It is safe to run twice. Each website replaces the last one in `dist/`. Exit 0 when it was made, and 1 otherwise.

## Who makes sure

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| Only sermons that may be shown get a page (`records.is_public`) | To look at the pages before they go out | What the words on a page say: an address in a summary is shown |
| With a wrong setting or template nothing of the old website is taken away (`stops` in `tools/make-website/build.py`) | To leave `--quick` out for a website that is to be sent (only the help says "for a look") | Whether what it is made from was saved |
| Notes on who gave what, and the history, reach no page (`load` in `tools/make-website/build.py`) | | |
