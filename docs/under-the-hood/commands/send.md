# `churchkit send`

Puts something that was made where it is needed, now and outside any flow: the website in its public repository, or a file in a folder, in Drive or in an email.

<!-- church: outside, git -->
<!-- hidden:
mkdir -p ../window
printf 'path = "%s"\n' "$(cd ../window && pwd)" > config/folder.toml
-->
```console
$ churchkit send website --to folder
The website has not been made yet, so there is nothing to send. Run `churchkit make website` first.
[exit 1]
$ churchkit make website --quick
built 1 sermon pages (1 with transcripts) -> /home/you/church/dist
$ churchkit send website --to folder
  made.json is in /home/you/window: 1338 file(s) new or changed
$ churchkit send website --to folder
  made.json is in /home/you/window, as it was already
$ ls ../window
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
```

| Option | What it does |
| --- | --- |
| `WHAT` | `website`, or a piece that is a file: `bulletin`, `video`, `subtitles` and so on |
| `SERMON` | for a piece: whose |
| `--to PLACE` | a provider that offers `delivery.send`. Left out: `to` in `config/send.toml`, and for the website else `github-pages` |
| `--way WAY` | this once by another way in than the one chosen |
| `--fewer` | send the website though it has no sermons, or fewer than half |

## Step by step

`cli.cmd_send` calls `making.send`:

```mermaid
flowchart TD
  A[making.send] --> B{place and<br>way in there?}
  B -- no --> X[exit 1]
  B -- yes --> C{a program?}
  C -- no --> J[prints a job<br>for the agent]
  C -- yes --> D{the website?}
  D -- no --> S[send the file]
  D -- yes --> E{changed since<br>it was made?}
  E -- yes --> F[make it again]
  F --> G
  E -- no --> G{far fewer<br>sermons?}
  G -- yes --> X
  G -- no --> S
```

1. The place is found (`tools.provider_problems`), and its way in with `providers.lacking`.
2. `files` in `tools/send/tool.py` says what goes. For the website it asks `live.unfit` whether `dist/` holds one made for its address, and `live.stale` whether anything changed since. Then **it makes the website again by itself**.
3. The place's program gets it there. For the website it writes since when each page has been there (`live.carried_on`), and asks `live.fewer`.
4. `making.have_it_built` has the church's own website built again, where the sermon pages are inside it.

It writes in `dist/` (the marks in `made.json`), and at the place. It notes nothing on a sermon's record: `churchkit show` does not know that a bulletin was sent.

## It is made again when something changed

```console
$ churchkit set 2026-12-20-the-vine public false
2026-12-20-the-vine: public = false
  its page comes off the website, because it is hidden
$ churchkit send website --to folder | grep -E "made again|nothing was sent"
The website to be sent has no sermons, and the one that is there has 1, so nothing was sent. Look at what is missing: `churchkit check`. If it is meant to be so: churchkit send website --fewer (or, where GitHub sends it: the repository's page on GitHub, Actions, "Make the website and send it", Run workflow, and tick the box).
  the website was made again first, since something changed after it was made (off it now: The Vine)
$ churchkit send website --to folder --fewer
  made.json is in /home/you/window: 156 file(s) new or changed, 1 taken away
$ find ../window/sermon
../window/sermon
../window/sermon/2026-12-20-the-vine
```

The page is gone, and its empty folder stays. (`grep` leaves out what the search index prints while it is made.)

`live.fewer` stops a website with no sermons, or with fewer than half and at least three less than the one that is there. That is to catch a folder that lost its data. It also holds back the taking down of a church's only sermon until somebody types
`--fewer`.

## The search that stays away

A website made with `--quick` and sent to GitHub Pages has no search. When it is made whole afterwards and sent again, the comparison leaves the search index out (`_send` in `providers/github-pages/provider.py`), finds everything as it was, and sends nothing.
The search is missing until some page changes. Here GitHub is a folder on this machine:

<!-- church: outside, git -->
<!-- hidden:
git init -q --bare "$HOME/hub/grace-chapel/sermons.git"
git config --global url."$HOME/hub/".insteadOf "https://github.com/"
printf 'way = "git-push"\nrepository = "grace-chapel/sermons"\n' > config/github-pages.toml
-->
```console
$ churchkit make website --quick
built 1 sermon pages (1 with transcripts) -> /home/you/church/dist
$ churchkit send website
  sent the website to grace-chapel/sermons: 1339 file(s) are different, besides the search index. GitHub shows it at https://sermons.example.com within a few minutes
$ churchkit make website > /dev/null
$ ls dist | grep pagefind
pagefind
$ churchkit send website
  the website is as it was, so nothing was sent
$ git --git-dir "$HOME/hub/grace-chapel/sermons.git" ls-tree --name-only site
.nojekyll
CNAME
README.md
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
```

A website that `send` had to make again by itself is whole: it never uses `--quick`.

## When it refuses

```console
$ churchkit send bulletin
Say where: churchkit send bulletin ... --to PLACE. The places: drive, email, folder, github-pages.
[exit 1]
$ churchkit send website --to mars
--to: 'to' is 'mars', which is not a place anything can be sent to. The places: drive, email, folder, github-pages.
[exit 1]
$ churchkit send video --to folder
Say whose: churchkit send video SERMON --to folder (or service/..., for an order of service).
[exit 1]
$ churchkit send video 2026-12-20-the-vine --to folder
2026-12-20-the-vine has no video on this machine. Make it first, or send it from the machine that made it.
[exit 1]
$ churchkit send website --way wire
GitHub Pages has no way 'wire'. Its ways in: key, token, git-push.
[exit 1]
$ churchkit make website --quick --base /look/ > /dev/null
$ churchkit send website
The website in dist/ was made to be looked at under /look/, and it is served under / (`url` in config/make-website.toml), so its links would lead nowhere. Run `churchkit make website` again, without --base.
[exit 1]
$ printf 'repository = "grace-chapel/sermons"\n' > config/github-pages.toml
$ churchkit send website
Nothing was sent. No way has to be chosen: GitHub's Action makes the website and sends it to grace-chapel/sermons each time something it shows is saved, by the way "key". That key is a secret of the church's own repository, which cannot be read back, so this machine does not have it and cannot try it. Whether what was sent is live: `churchkit show latest`. What the Action did: the Actions tab of the church's repository on GitHub.
To send it from this machine all the same, say how this machine gets in: `churchkit send website --way git-push` where it is signed in to GitHub, or `--way token` where it has a token for that repository. For a church whose agent is to send it each time, write `made_by = "agent"` in config/make-website.toml.
[exit 1]
```

The last one is the usual state of a church whose website GitHub makes: there, nobody has to run this command.

To a place whose way in is the agent's (`email`, and `drive`), it prints the job and ends with 0. **Nothing was sent then,** and nobody asks later whether it was: outside a flow there is no answer to hand in.

## For an agent

- **Reach for it** when the church's agent makes the website (`made_by = "agent"`), or when a person asks for a file now. A file that is needed each week is a step with the tool `send`. To put a sermon or a clip up for people to watch, it is
  not this command but a step with `post`.
- **Afterwards you know** how many files were different. Whether it is live is another question: `churchkit show SERMON` asks the website.
- **It leaves you** with "within a few minutes", and no command to look.

Twice is safe with a folder and with GitHub Pages: what is the same is not sent again. Broken off, GitHub has the old website or the new one, since it is one push. A folder can be left with half of the files, and the next send puts in the rest.

## Who makes sure

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| Nothing goes to the church's own repository in place of a website (`_repository` in `providers/github-pages/provider.py`) | By email and Drive: to look first, and never send twice (`tools/send/prompt.md`) | Whether an email or a file in Drive went out |
| A sermon that was taken off is not sent (`live.stale`) | To send only what a person has seen: this command asks for no yes | Whether the website has its search |
| A clip is sent only when it may go (`clips.may_go`) | | Who can open the folder it went to |
