# Set up by yourself

This page is for you if you're comfortable with a command line and with GitHub. If you're not, use
[Start here](start.md). You send an AI agent one message and answer its questions.

You can run all of this without an agent. For the two or three steps that take judgment, like summarizing a sermon or
writing a post, you can use an agent, a free Gemini key, or do them yourself.

## What you need

- **A free GitHub organization for the church.** It stores your church's private files and hosts
  the website. Use the church's own account instead of yours, so it doesn't depend on one person.
- **A computer** with [git](https://git-scm.com), [uv](https://docs.astral.sh/uv/) and
  [GitHub's own program, `gh`](https://cli.github.com). For sound and video,
  [ffmpeg](https://ffmpeg.org) as well. A graphics card makes transcribing much faster, but you don't need
  one.

It's all free. You can also use your own address (`sermons.yourchurch.org`) if your church already
owns its domain.

## 1. Make the church's repository

Open the [kit's page on GitHub](https://github.com/solafide-dev/church-kit) and press **Use this template**,
**Create a new repository**.

- **Owner:** the church's organization.
- **Name:** `church-kit`, or what you like.
- **Private.**

Or, with `gh` signed in (`gh auth login`), one command makes it and copies it to your computer:

```sh
gh repo create grace-chapel/church-kit --private --template solafide-dev/church-kit --clone
```

Don't press **Fork**. GitHub doesn't let you make a fork private.

## 2. Get it running

```sh
git clone https://github.com/grace-chapel/church-kit.git    # if gh did not do it
cd church-kit
uv sync
uv run kit check
```

`check` should say 0 errors. Run every command in these guides from this folder.

## 3. Say who the church is

Open `church.toml`. Each setting has an explanation next to it. Set the church's `name` and `timezone`
now. The colors can wait
([Making it look like your church](../tools/make-website/docs/look.md)). In
`config/make-website.toml` set the website's `title`.

Then choose how to save your work, and save it:

```toml
# config/github.toml
way = "git-push"

[setup]
can_push = true
```

```sh
uv run kit provider github --check
uv run kit save "Who we are"
```

## 4. Put the website online

The website has its own public repository, which only has the finished pages.

```sh
uv run kit setup website
uv run kit setup website --yes
```

The first command tells you what it will do. The second one does it. It makes the repository and a key for it, and turns
on GitHub Pages. To use your own address, add
`--address https://sermons.yourchurch.org`. It then tells you which record to add for your domain. Otherwise, the address is `https://grace-chapel.github.io/sermons`.

From now on, the website updates a few minutes after you save something it shows. [Putting it online](../tools/make-website/docs/online.md) has more.

## 5. Choose what you want done

Pick the closest one, and follow its page. [What you could do with it](ideas.md) has more ideas.

| You want | Read |
| --- | --- |
| A website from sermons you already post | [A website from what you already post](website-from-posts.md) |
| Everything done from one recording | [Automate the whole week](automate-the-week.md) |
| To start before the sermon is preached | [Early in the week](early-in-the-week.md) |
| Something done with a recording and no other details | [One recording and nothing else](automate-the-week.md#when-the-recording-is-all-you-have) |
| Just the sermon from a livestream | [A sermon video from your live stream](from-a-live-stream.md) |
| Video for a podcast | [Add video to your podcast](podcast-to-video.md) |
| Old recordings online | [Put years of old recordings online](old-recordings.md) |
| Missing summaries, transcripts or artwork added | [Fill the gaps](fill-the-gaps.md) |
| Short clips for social media | [Clips](clips.md) |
| The bulletin and the slides for Sunday | [Make a bulletin](bulletin.md), [Orders of service](orders-of-service.md) |
| Your songs in one library | [Songs](songs.md) |
| To keep track of retreats, events or anything else | [Keeping track of anything else](data-types.md) |
| Something else | [Your own flow](your-own-flow.md) |

For most of these, you do three things: copy an example flow into `flows/`, install what its tools need, and
fill in a few settings.

```sh
uv run kit flows          # "ready", or exactly what is still missing
uv run kit tools          # every tool, and whether it is set up on this machine
```

## 6. Decide who does the steps that take judgment

- **A coding agent on your computer.** Open the folder in it and say: "Read `AGENTS.md`, then run
  `uv run kit next` and do the steps that are yours." You don't need a key.
- **A free Gemini key.** Make one at [Google AI Studio](https://aistudio.google.com/apikey), put it
  in a file named `.env` at the top of the folder (`GEMINI_API_KEY=...`), and say which tools use it:

  ```toml
  # config/read-transcript.toml
  answered_by = "gemini"
  ```

  `uv run kit go` then does those steps itself.
- **A program, for the sermon's artwork.** Normally an agent makes a new card each week. `uv run kit design way card template`
  has a program make it instead, with a plain design in your colors until you add your own ([Your church's look](design-language.md)).
- **You.** `uv run kit do SERMON STEP` writes the job in plain English. Write the answer where it tells you to,
  and run the same command again.

## 7. Try it once

Follow your guide and do one. To see the website on your own computer:

```sh
uv run kit make website --quick
uv run python -m http.server -d dist 8000
```

Open http://localhost:8000. `--quick` leaves out the search. When it is right:

```sh
uv run kit save "Our first sermon"
uv run kit show latest
```

`show` says when its page is live.

## 8. Each week

Run your flow's command (usually `uv run kit go --start`), and do what `uv run kit next` says is
waiting. The flow's last step saves everything. To have it start without you, see
[Running it on a schedule](on-a-schedule.md).

## Posting without an agent

Post the sermon yourself, the way you always have, and then tell ChurchKit where it is. It marks the posting step
as done and won't post the sermon again:

```sh
uv run kit set latest posts '{"at": "youtube", "url": "https://www.youtube.com/watch?v=abc123XYZ_0", "when": "2026-03-08T18:20:00Z"}'
uv run kit set latest media '{"at": "youtube", "kind": "video", "url": "https://www.youtube.com/watch?v=abc123XYZ_0"}'
```

The first command says the sermon was posted there. The second one lets the website play it from
there.

`uv run kit show latest` shows the description for each place. The card is in `data/pictures/`,
and the video and captions are in `work/<sermon>/`.

The tool `find-post` can look for your post and do this for you
([Posting your sermons](publishing.md#a-place-you-post-to-by-hand)).
