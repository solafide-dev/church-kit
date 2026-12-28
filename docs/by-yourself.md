# Set up by yourself

This page is for you if you're comfortable with a command line and with GitHub. If you're not, use
[Start here](start.md). You send an AI agent one message and answer its questions.

You can run all of this without an agent. Two or three steps take judgment (summarizing a sermon,
writing a post), and those need an agent, a free Gemini key, or you.

## What you need

- **A free GitHub organization for the church.** It keeps the church's files, private, and serves
  its website. Better the church's than your own account, so that it does not hang on one person.
- **A computer** with [git](https://git-scm.com), [uv](https://docs.astral.sh/uv/) and
  [GitHub's own program, `gh`](https://cli.github.com). For sound and video,
  [ffmpeg](https://ffmpeg.org) as well. A graphics card makes transcribing much faster and is not
  needed.

It costs nothing. An address of the church's own (`sermons.yourchurch.org`) is free if the church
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

Do not press **Fork**: GitHub does not let a fork be private.

## 2. Get it running

```sh
git clone https://github.com/grace-chapel/church-kit.git    # if gh did not do it
cd church-kit
uv sync
uv run kit check
```

`check` should say 0 errors. Every command in these guides is run from this folder.

## 3. Say who the church is

Open `church.toml`. Each setting is explained beside it. Set the church's `name` and `timezone`
now; the colors can wait
([Making it look like your church](../tools/make-website/docs/look.md)). In
`config/make-website.toml` set the website's `title`.

Then say how your work is saved, and save it:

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

## 4. Give the website its place

The website has a repository of its own, which anyone can read, and which holds only finished pages.

```sh
uv run kit setup website
uv run kit setup website --yes
```

The first says what it will do. The second does it: it makes the repository, a key for it, and turns
on GitHub Pages. For an address of the church's own, add
`--address https://sermons.yourchurch.org`; it then says which one record whoever manages the domain
has to add. Without it the address is `https://grace-chapel.github.io/sermons`.

From now on, whenever you save something the website shows, GitHub makes it again within a few
minutes. [Putting it online](../tools/make-website/docs/online.md) has the rest.

## 5. Choose what you want done

Pick the nearest, and follow its page:

| You want | Read |
| --- | --- |
| A website from sermons you already post | [A website from what you already post](website-from-posts.md) |
| Everything done from one recording | [Automate the whole week](automate-the-week.md) |
| To begin before the sermon is preached | [Early in the week](early-in-the-week.md) |
| A recording with nothing known about it | [One recording and nothing else](automate-the-week.md#when-the-recording-is-all-you-have) |
| The sermon cut out of a live stream | [A sermon video from your live stream](from-a-live-stream.md) |
| Video for a podcast | [Add video to your podcast](podcast-to-video.md) |
| Old recordings online | [Put years of old recordings online](old-recordings.md) |
| What is missing filled in | [Fill the gaps](fill-the-gaps.md) |
| The bulletin and the slides for Sunday | [Orders of service](orders-of-service.md) |
| Something else | [Your own flow](your-own-flow.md) |

Each comes down to three things: copy an example flow into `flows/`, install what its tools need, and
write the few settings only the church can give.

```sh
uv run kit flows          # "ready", or exactly what is still missing
uv run kit tools          # every tool, and whether it is set up on this machine
```

## 6. Decide who does the steps that take judgment

- **A coding agent on your computer.** Open the folder in it and say: "Read `AGENTS.md`, then run
  `uv run kit next` and do the steps that are yours." No key is needed.
- **A free Gemini key.** Make one at [Google AI Studio](https://aistudio.google.com/apikey), put it
  in a file named `.env` at the top of the folder (`GEMINI_API_KEY=...`), and say which tools use it:

  ```toml
  # config/read-transcript.toml
  answered_by = "gemini"
  ```

  `uv run kit go` then does those steps itself.
- **Code, for the sermon's card.** It is made new each week by an agent, unless you say otherwise: `uv run kit design way card template`
  has code draw it, plainly in your colors until you have a design of your own ([Your church's look](design-language.md)).
- **You.** `uv run kit do SERMON STEP` writes the job in plain words. Write the answer where it says,
  and run the same command again.

## 7. Do one sermon, and look

Follow your page for the first one. To see the website on your own computer:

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

Run your flow's command (for most, `uv run kit go --start`), do what `uv run kit next` says is
waiting, and the flow's last step saves. To have it begin without you, read
[Running it on a schedule](on-a-schedule.md).

## Posting without an agent

Post the sermon yourself as you always have, then tell the kit where it is. The posting step counts
as done, and nothing is posted twice:

```sh
uv run kit set latest posts '{"at": "youtube", "url": "https://www.youtube.com/watch?v=abc123XYZ_0", "when": "2026-03-08T18:20:00Z"}'
uv run kit set latest media '{"at": "youtube", "kind": "video", "url": "https://www.youtube.com/watch?v=abc123XYZ_0"}'
```

The first says that it was posted there. The second says that it can be played from there, which is
what the website goes by.

The words written for each place are in `uv run kit show latest`. The card is in `data/pictures/`,
and the video and subtitles are in `work/<sermon>/`.

A step with the tool `find-post` looks for the post and does this for you
([Posting your sermons](publishing.md#a-place-you-post-to-by-hand)).
