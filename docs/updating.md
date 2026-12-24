# Updating

Your repository is your own copy of ChurchKit, so later improvements do not arrive by
themselves. `CHANGELOG.md` at the top of the repository lists what changed in each
version and anything a church has to do. Read it before updating.

A person at a terminal can do this, and so can an AI agent: give it this page.

## Whose files are whose

Your files and the project's are kept apart so that an update cannot collide with them.

**Yours.** An update never changes these, and if git asks, keep your version:

- `church.toml`
- everything in `config/`, `data/`, `resources/`, `branding/`, `custom/` and `agent/`,
  except the `README.md` in each
- your flows: `flows/*.toml`, and the pages the kit writes for them (`flows/*.md` and
  `flows/README.md`)
- a schedule of your own: any file in `.github/workflows/` other than `site.yml`

**The project's.** An update replaces these, and if git asks, take the project's version:

- `kit/`, `contracts/`, `docs/`, `tests/`, `flows/examples/`
- `tools/` and `providers/`, the kit's tools, its website and its ways in
- `.github/workflows/site.yml`
- `AGENTS.md`, `README.md`, `CHANGELOG.md`, `LICENSE`, `pyproject.toml`, `uv.lock`,
  `.gitignore`, `.env.example`
- the `README.md` inside `agent/`, `config/`, `custom/`, `flows/`, `resources/` and
  `branding/`

If something of the project's did not suit your church and you changed it, an update
will collide with the change. That is why everything a church makes for itself goes in
`custom/` ([Make your own](custom.md)), and why a change the kit itself should have is
better asked for in [an issue](https://github.com/solafide-dev/church-kit/issues).

## Update

```sh
uv run kit update
```

It takes the kit's newest version from its repository on GitHub and merges it into your
folder, here, with git: your copy keeps the kit's history, so the next update merges from
this one. Where a file was changed on both sides, it settles it by the two lists above
and says which: one of yours keeps yours, one of the project's takes the project's. It
sends nothing. Save anything waiting first (`uv run kit save "..."`); it will not merge
into changes that are not saved.

Then, in this order:

```sh
uv sync                     # with the extras your church uses: --extra transcribe, --extra youtube
uv run kit version          # what changed; do each entry's part "For the church's agent"
uv run kit flows write
uv run kit check            # 0 errors: kit save sends nothing until then
uv run kit make website            # open dist/index.html and look at it
uv run kit version --read
uv run kit save "Take in ChurchKit 0.6.8"
```

`uv run kit save` sends the update and what it asked of the church as **one** saved
change, whichever way your church saves ([Saving the work](saving.md)). With `git-push`
it is a push. With the `token` way, the files that changed go to GitHub in one commit
whose parents are your repository's last commit and the kit's version that was merged,
so GitHub keeps the kit's history as a push would. The website is then rebuilt once,
from the whole of it. Never send the kit's files in parts, or the church's settings
ahead of the kit that knows them: a website run between the two fails.

If GitHub will not take the kit's history with the token's commit, nothing is sent and
the kit says what to do: press **Sync fork** on your repository's page on GitHub, run
`git pull` here, and save again. If the update changes `.github/workflows/site.yml`,
GitHub accepts it only from a token that may also change workflows ("Workflows: read and
write"); the token way's page says how to make one
([GitHub](providers/github.md)).

`uv run kit check` reads everything and changes nothing. `uv run kit flows write` writes
your flows' pages again, in case a tool they use has changed; it writes the pages of the
example flows in `flows/examples/` as the kit ships them, whatever ways in your church
chose, so they never collide at the next update. If the check says to run
`uv run kit migrate`, see "Moving from 0.2 to 0.3" or "Moving from the earlier layout"
below.

If the run's `publish` job fails, choose **Re-run failed jobs**
([Putting it online](../tools/make-website/docs/online.md#how-it-gets-published)).

**By hand, with git.** `uv run kit update` is these commands, with conflicts settled for
you:

```sh
git remote add upstream https://github.com/solafide-dev/church-kit.git   # once
git fetch upstream
git merge upstream/main
git checkout --ours church.toml                      # a conflict in one of yours: keep yours
git checkout --theirs .github/workflows/site.yml     # one of the project's: take the project's
git add church.toml .github/workflows/site.yml
git commit
```

**If the church has a prompt of its own** (a file named `config/<tool>.prompt.md`),
compare it with the tool's after every update: `tools/<tool>/prompt.md` may have been
improved, and the church's copy does not follow it
([Settings](settings.md#shaping-what-an-agent-is-asked)).

**A tool of your own carries on as it was.** If the update brings a tool of the kit's
that does the same job, yours is still the one your flow names. Try the kit's with
`uv run kit use` and choose.

GitHub's **Sync fork** button does the merge on GitHub when nothing collides. It cannot
run the checks or write your flows' pages again, and the website is rebuilt from the
kit's new version before your church's changes arrive, so `uv run kit update` is the
way to update.

A copy made with "Use this template" instead of Fork shares no history with the project,
and needs `git merge upstream/main --allow-unrelated-histories` the first time, by hand.

## After an update: what changed

Every version of the kit has an entry in `CHANGELOG.md`: what changed, what a church has
to do, and a part written to the church's agent, "For the church's agent": what to do
now, what to check, and what to leave alone. The kit keeps track of which version your
church has taken in, in `agent/kit-version`, and of which entries of
`agent/decisions.md` your agent has read, in `agent/decisions-read`, so that nobody has
to remember, or to tell the agent.

**Every `kit` command says what is still to be taken in, first.** While the kit is newer
than the version recorded, each command begins with the part "For the church's agent" of
every version between, oldest first, then does its work as usual. The same notice shows
each entry of `agent/decisions.md` not yet marked as read: what a person, another agent,
or the people who maintain ChurchKit did here, and who decided it. So whoever updates the
kit, or changes how the work is done, the church's agent finds out the next time it runs
anything, and is told what to do.

```sh
uv run kit version                   # the kit's version, every entry since the one taken in, and unread decisions
uv run kit version --since 0.3.0     # every entry after 0.3.0, whatever is recorded
uv run kit version --read            # record that this version is taken in and every decision read
```

The notice goes to the error stream, so a script that reads what a command prints sees
the same as before. It is not printed where CI runs (`CI` or `GITHUB_ACTIONS` set, as on
GitHub), so the website's run is quiet; `KIT_QUIET=1` silences it for a script of your
own. It never stops a command. `uv run kit check` also warns while a version is not taken
in.

A church that has never recorded a version is shown the newest entry alone, with the
earlier ones listed; use `--since` with the last version you know you went through. The
first time `--read` is run, nothing records which decisions were read, so the notice asks
for the whole of `agent/decisions.md` to be read once.

Before running `--read`:

1. Do what each version's part for the church's agent says, oldest first.
2. Read each decision it shows. It stands as written.
3. Look at what is new: `uv run kit tools`, `uv run kit providers`, `uv run kit checks`,
   and the guides the entries name.
4. Ask whether any of it would improve how your church's sermons are handled: a new
   tool for a step in one of your flows, a check to turn on, a setting.

An agent does all of this unasked, and comes to the church with what changed and what it
would recommend ([Working with an AI agent](ai-agents.md#when-the-kit-is-updated)).

## New settings

A new setting always has a default in its tool, so your `config/` files keep working as
they are. `uv run kit tool NAME` shows every setting a tool has, what each means, and
what is in force for your church. [The tools](tools.md) lists them all. When a setting a
tool cannot work without is missing, `uv run kit check` says which, and where to write
it.

## Moving from 0.5 to 0.6

In 0.6 sermons come **in** through providers too, as they already went out: the tools
that import from YouTube and from a podcast, and the one that fetches a recording, ask
the provider `youtube` or `podcast` to read or download, and where sermons come from is
the provider's setting. A failed read now becomes the agent's job to repair, as a
failed post does ([Providers and ways in](providers-and-ways-in.md#when-a-way-in-fails)).
Merge, `uv sync` (with the extras you use), then:

```sh
uv run kit migrate
uv run kit check
```

What `uv run kit migrate` moves:

| Before | After |
| --- | --- |
| `playlist` in `config/import-youtube.toml` | `import_from` in `config/youtube.toml`. `playlist` there stays what it was: the playlist a posted video is added to. |
| `pause` in `config/import-youtube.toml` | `pause` in `config/youtube.toml`. |
| `feed` in `config/import-podcast.toml` | `feed` in `config/podcast.toml`. |
| `feed` in `config/spotify.toml` | The same `feed` in `config/podcast.toml`, which `also_feed` now reads. Where the two addresses differed, the move keeps the import's and says so: check it. |
| A step's `with` that gave one of these | The same, in the provider's file. |

A settings file left with nothing in it is removed. A church that posts to YouTube by
the website still imports by the program yt-dlp, because that is the only way in that
brings sermons in.

Then, once, on a machine that can transcribe:

```sh
uv run kit transcripts --fix
```

Whisper sometimes left a stretch of a recording out of a transcript, often a reading of
Scripture, without saying so. This measures each older transcript against its recording,
lists the ones missing words and transcribes those again
([Fixing things](fixing-things.md#words-missing-from-a-transcript)). New transcripts
fill such stretches themselves.

The `CHANGELOG.md` entry for 0.6.0 lists the rest, each with what a church has to do.

## Moving from 0.4 to 0.5

Version 0.5 is the first called ChurchKit. Two things changed shape: every outside
system the work reaches became a **provider**, with the ways in to it
([Providers and ways in](providers-and-ways-in.md)); and five tools that each knew
their own outside system became two that work through providers. One command moves a
church:

```sh
git merge upstream/main
uv sync
uv run kit migrate --dry-run     # says what it would do, and changes nothing
uv run kit migrate
uv run kit check
uv run kit providers
uv run kit make website                 # and look at dist/index.html
uv run kit save "Move to ChurchKit 0.5"     # or `git push`, where that is how you save
```

What `uv run kit migrate` does:

| Before | After |
| --- | --- |
| A step with `tool = "post-youtube"` | `tool = "post"` with `place = "youtube"`. The step keeps its name, so a sermon half way through carries on. |
| A step with `tool = "post-podcast"` | `tool = "post"` with `place = "spotify"`. Spotify is a place of its own now; `podcast` is the feed. |
| A step with `tool = "post-facebook"` | `tool = "post"` with `place = "facebook"`. |
| A step with `tool = "push-to-github"` or `"send-to-github"` | `tool = "send"`. |
| `config/post-youtube.toml` and the others | `config/youtube.toml`, `config/spotify.toml`, `config/facebook.toml`, with `way = "website"`. What `how` said becomes `resources/<provider>/notes.md`. |
| `config/push-to-github.toml`, `config/send-to-github.toml` | `config/github.toml`, with the way in that tool was (`git-push`, `token`), and `config/send.toml` for the note saved with each change. |
| `"podcast"` among the places `write-posts` writes for, and `[per_place.podcast]` | `"spotify"`, where the church posted there. Wording already written for a sermon half way through is kept for it. |

Then look at four things yourself:

- **The way in to each place.** The move writes `way = "website"`, because it cannot
  tell how the agent was posting. If your agent posts through a connection of its own,
  change it to `"built-in"`. `uv run kit provider youtube` describes each.
- **A fallback.** Where a second way in is set up and checked, list it as `fallback`,
  so the work goes on when the first fails.
- **How the church is told and asked.** Nothing is written for this, so it is the
  agent's chat. A church whose person approves by email wants `ask = "email"` in
  `config/notify.toml`, and who is written to in `config/email.toml`
  ([Providers and ways in](providers-and-ways-in.md#telling-and-asking-the-church)).
- **`also_feed` in `config/spotify.toml`, and the show's `feed` in
  `config/podcast.toml`,** so that a sermon posted to Spotify also gets its audio file's
  address from the show's feed
  ([Spotify](providers/spotify.md)).

If `uv run kit` then stops with "attempted relative import with no known parent
package", the kit's own program was not put back when its name changed: run
`uv sync --reinstall-package church-kit`.

A tool of the church's own that posts or saves carries on as it was. The kit's `post`
and `send` may now do what it does; try them, and choose.

The repository itself was renamed with the kit. GitHub sends the old address on to the
new one, so `git fetch upstream` keeps working. To name it rightly:
`git remote set-url upstream https://github.com/solafide-dev/church-kit.git`. A
church's own repository, and its website's address, do not change.

## Moving from 0.3 to 0.4

Merge, `uv sync`, `uv run kit flows write`, `uv run kit check`. Then
`uv run kit version`, and `uv run kit version --read` when you have been through what it
prints ("After an update: what changed", above). A church moving from 0.3 straight to
0.5 needs nothing from this section beyond that.

## Moving from 0.2 to 0.3

Version 0.3 gave a church a folder of its own, `custom/`, for the tools and other things
it makes, and set the website apart from the tools as a product
([How it fits together](how-it-works.md)). A church on 0.2 that has made nothing of its
own has almost nothing to do; one that has written tools has them moved for it.

Expect `church.toml` and `config/make-website.toml` to collide in the merge, because the
comments in the kit's copies changed. They are yours: **keep yours**
(`git checkout --ours church.toml config/make-website.toml`, then `git add` them and
`git commit`).

```sh
git merge upstream/main
uv sync
uv run kit migrate --dry-run      # says what it would do
uv run kit migrate
uv run kit check
uv run kit make website
```

| Before | After |
| --- | --- |
| A tool of the church's own was a folder in `tools/`, beside the kit's. | It is in `custom/tools/`, and it is called with `custom-` in front: `tools/slide-church/` is now `custom/tools/slide-church/`, the tool `custom-slide-church`. `migrate` moves the folder. |
| Its settings were `config/slide-church.toml`, its files in `resources/slide-church/`. | `config/custom-slide-church.toml` and `resources/custom-slide-church/`. `migrate` renames them. |
| A flow named it `tool = "slide-church"`. | `tool = "custom-slide-church"`. `migrate` changes the church's flows, and the notes in sermons' records of which tool filled a piece. |
| The website was the tool `sermon-index`, in `tools/sermon-index/`, and "build the website" was a task. | It is the product `sermon-index`, in `tools/make-website/`. Its settings are still `config/make-website.toml`, and `uv run kit make website` still builds it. `migrate` corrects any path to `tools/sermon-index/` in `church.toml` and `config/make-website.toml`. |

What it leaves to you:

- **Code in a tool of your own that names its own folder** (`tools/slide-church/...`)
  or reads `resources/slide-church/` by name needs the new path. `job.resources` is
  already right.
- **A folder in `tools/` with code and no `tool.toml`** is moved to `custom/tools/` and
  named. It is not a tool until it has one; if the kit has no task for what it does, give
  it a task of its own ([Make your own](custom.md#a-task)).
- **A flow step that built the website** (`tool = "sermon-index"`) has to go: delete the
  step, and take it out of any `after`. `uv run kit check` names the flow.
- **Page templates of your own** copy from `tools/make-website/templates/` now.
- **An agent's notes** in `agent/` that name `tools/<name>/` should be corrected, and
  the agent told the tool's new name.

Sermon ids, the data's format and every address on the website are unchanged.

## Moving from the earlier layout

Version 0.2 rearranged the kit around tasks, tools and flows
([How it fits together](how-it-works.md)). A church set up before it has its settings in
one long `church.toml`, its summaries in `data/summaries/`, and a workflow that gathered
sermons on a schedule. One command moves it.

1. **Merge the update,** as above. Expect `church.toml` to collide: **keep yours**
   (`git checkout --ours church.toml`). It is the old one, and the next step reads your
   settings out of it. If `.github/workflows/site.yml` collides, take the project's.
2. **See what would change:**

   ```sh
   uv sync
   uv run kit migrate --dry-run
   ```

3. **Do it:**

   ```sh
   uv run kit migrate
   ```

4. **Check, build and look,** then commit and push:

   ```sh
   uv run kit check
   uv run kit make website
   git add -A
   git commit -m "Move to the new layout"
   git push
   ```

It can be run again safely. A sermon that has already been moved is left alone.

### What it does

| Before | After |
| --- | --- |
| `church.toml` held every setting. | `church.toml` keeps `[church]` and `[branding]`, with your comments. Each tool's settings go to `config/<tool>.toml`: the website's, the import from your feed or playlist, the transcriber's, the reader's. Only what you had changed from the defaults is written. |
| A sermon's summary, topics and sections were in `data/summaries/<id>.json`. | They are in the sermon's own record, and `data/summaries/` is removed. |
| Corrections were in `data/overrides.json`. | Each is applied to its sermon as a person's word, which no tool replaces, and the file is removed. |
| A record had `audio_url`, `youtube_id`, `published_to` and the like. | Where a sermon is posted is under `places` in its record ([the data format](data-format.md)). |
| Nothing said what filled a piece. | Each piece notes whether a person, a program or an agent gave it. What came from your feed or playlist is noted as the import's, and summaries as the reader's, with the model that wrote them. |
| A transcript had every number on a line of its own. | One sentence to a line. The words and times are the same. |
| The weekly job was described in settings. | It is a flow, `flows/website.toml`, with a page beside it. Every sermon is on that flow, and one that already has its transcript and summary is marked as having finished it. |

Sermon ids do not change, so every address on your website stays the same.

### What it tells you, and leaves to you

- **The schedule is gone.** GitHub used to look for new sermons on a clock. The kit no
  longer ships a schedule: GitHub rebuilds the website when something is pushed, and
  nothing else. [Running it on a schedule](on-a-schedule.md) has the ways to start the
  work, one of which is GitHub on a clock again.
- **`agent/flow.md` is no longer read.** If your agent kept one, the flow in `flows/` is
  the job now. Have the agent write those steps into a flow with you
  ([Your own flow](your-own-flow.md)), move what it says about each tool into `config/`,
  and delete the file.
- **`agent/tools/` has moved.** A tool your agent wrote now lives in `custom/tools/`, in
  a folder of its own with a `tool.toml` ([Make your own](custom.md)).
- **A correction for a sermon that no longer exists** is dropped, and named.
- **Page templates of your own** in `branding/` were written for the earlier website. The
  folder they copy from is now `tools/make-website/templates/`, and the pages have
  changed; compare yours with the new ones
  ([Making it look like your church](../tools/make-website/docs/look.md)).

The first time you run a flow afterwards, read
[A website from what you already post](website-from-posts.md): the import has a `since`
setting that keeps it to sermons from a given day on, which matters if your feed or
playlist holds more than you have on the website.
