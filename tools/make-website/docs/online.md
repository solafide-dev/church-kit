# Putting it online

The website is plain files. ChurchKit makes them from the church's sermons, and GitHub serves them
for free from a public repository that holds the finished pages and nothing else. The church's own
repository, with its records, its notes and its settings, stays private.

Nothing on the website is edited by hand. Change a sermon or a setting, save, and a few minutes later
the website shows it.

## Look at it on your own computer first

```sh
uv run kit make website --quick
uv run python -m http.server -d dist 8000      # then open http://localhost:8000
```

`--quick` leaves out the search, which takes the longest. Leave it off to try the search.

## Put it online, once

```sh
uv run kit setup website
```

It says what it would do, and does nothing. It will make something public, so read it first. Then:

```sh
uv run kit setup website --yes
```

For an address of the church's own, say so the first time:

```sh
uv run kit setup website --address https://sermons.yourchurch.org
```

**A website that is at GitHub's own address already** (`OWNER.github.io/NAME`), served from the church's own repository, keeps that
address: the church's own repository is renamed, to `church-kit` or what you say with `--own-name`, and the new public one takes the
old name. It says so first. Where the address cannot be kept, it says from what to what it changes.

It makes the public repository, a key that opens it and nothing else, sends the first website, turns
on GitHub Pages, and gives it the address. It can be run again: it does what is still to
be done.

<a id="before-it-is-run-again"></a>
**Before it is run again with `--yes`, for a website that is up: `uv run kit pull`, in a folder with nothing unsaved** (`git status --short` prints
nothing). It makes the website from that folder and sends it each time. An older copy would put an older website up, with a sermon that
was taken down since, and a change that is not saved yet would be public.

It needs an owner of the church's organisation signed in to GitHub on that computer
(`gh auth login`), which can be the owner's own and not the agent's. Where nobody can be, `uv run kit setup website --by-hand` prints each
step for a browser; a website that is up already is then away until the last of them is done. [GitHub Pages](../../../docs/providers/github-pages.md) has more.

A church with no sermon ready yet gets a website too: a home page in its look that says the sermons
will appear there.

## How it stays up to date

Each time something the website is made from is saved (`uv run kit save`, or the last step of a flow),
GitHub checks the church's data, makes the website and sends it. An agent's notes, a song or an order
of service start nothing.

```sh
uv run kit show latest
```

says whether that sermon's page is live as it is now, and since when.

- **Where to look when it does not come.** The **Actions** tab of the church's own repository, the run
  **Make the website and send it**. When something in the data is wrong, its log names the file, nothing
  is sent, and the website stays as it was.
- **It says that the website has far fewer sermons than the one that is there.** Something is probably
  missing, so it was not sent. If it is meant to be so, press **Run workflow** there and tick the box, or run
  `uv run kit send website --fewer`.

### Or have your own machine make it

A church whose agent, or whose own computer, should make and send the website says so. GitHub then
leaves it alone.

```toml
# config/make-website.toml
made_by = "agent"
```

```sh
uv run kit make website
uv run kit send website
```

Both can be steps of a flow ([How it fits together](../../../docs/how-it-works.md#make-and-send)). If
something has changed since the website was made, `send` makes it again first and says what changed. With a pause between the
two, where somebody looks at the website and says yes, only what they saw is sent: when it would be another one, they are asked
again.

The website can be sent somewhere else than GitHub: `uv run kit send website --to folder` puts it in a
folder, such as one that another web server serves.

<a id="the-websites-address"></a>
## The website's address

Without an address of its own it is at `https://OWNER.github.io/sermons`.

For `sermons.yourchurch.org`, run the set-up with `--address`, as above. Whoever manages the church's
domain adds one record, which `kit setup website` prints: a `CNAME` for `sermons` that points at
`OWNER.github.io`. (At Cloudflare, set it to "DNS only".) It does not touch the church's main website
or its email. Within an hour GitHub has the certificate; run the set-up once more ([first `uv run kit pull`](#before-it-is-run-again)),
and it turns on https.

Choose the address before many people use it. A sermon's page keeps the last part of its address for
good (`/sermon/2026-03-08-the-good-shepherd/`), but a change of the first part breaks old links. The one move that
keeps them is into the church's own website, below.

**To have the sermon pages in the church's main website,** at an address such as `yourchurch.org/sermons`, with that website's
menu and colours: [Inside the church's own website](inside.md).

## Taking a sermon down

```sh
uv run kit set SERMON public false
uv run kit save "Take a sermon down"
```

Its page leaves the website, the lists and the search, and is gone from the public repository, at the
next making: some minutes. The sermon stays in the church's own repository, and `public true` puts it
back.

**Where the pages are in the church's own website too** ([Inside the church's own website](inside.md)), the sermon is up there until that website
has been built again. ChurchKit starts that build when it has sent the pages. Where it could not, or nobody has set that up, the run in the **Actions** tab fails, and
says which sermons are still up there, by name. Then build that website by hand. A build that was started and failed is not seen from here, so look:
`uv run kit show SERMON` asks each place whether it still has the page.

**GitHub may go on showing the old copy for a time** to somebody who has the exact address of the
earlier version in the public repository. Nobody comes upon it by looking, and search engines are not
led there. A search engine may also show its own copy for some days.

**When something must vanish** (a name that should never have been said, a recording that endangers
somebody):

1. Take the sermon down, as above. If it is only a sentence, take it out of the transcript instead
   ([Fixing things](../../../docs/fixing-things.md#a-wrong-word-in-the-transcript)).
2. Take down the recording where it is posted. The website only plays it from there.
3. Delete the website's public repository: on GitHub, its **Settings**, at the bottom **Delete this
   repository**. This takes every old copy with it. An owner does this, or tells the agent to.
4. Make it again: first `uv run kit pull`, in a folder with nothing unsaved, since an older copy still has what must
   vanish. Then `uv run kit setup website --yes`. The website is away for some minutes, and comes
   back at the same address. Where the pages are in the church's own website, build that again now: the set-up does not start it. Its
   host may keep earlier versions, each at an address of its own (Cloudflare Pages and Netlify do): delete those there. If its repository ever saved a
   copy of the sermon pages, they are in its history too.
5. Ask search engines to forget the page. Google has a form for it, "Remove outdated content".

It also stays in the history of the church's own, private repository. Where it must not be there
either, ask the people who maintain ChurchKit.

## Linking to it from the church's main website

- **A link in the menu** is enough for most churches.
- **The sermon pages themselves,** inside that website: [Inside the church's own website](inside.md).
- **The newest sermon, shown there.** The website has a small file at its top, `latest.json`
  (`https://sermons.yourchurch.org/latest.json`), which holds the newest sermon's title, date,
  speaker, passage, summary and address. Whoever looks after the main website can read it
  ([The data it reads](data.md#latestjson)).
- **A link to one moment** of a sermon: its page's address with `?t=` and the seconds,
  `.../sermon/2026-03-08-the-good-shepherd/?t=754`.

## Taking the whole website down

Delete its public repository, or turn off GitHub Pages in that repository's settings. The sermons stay
where the church posted them, and everything the church keeps stays in its own repository.
