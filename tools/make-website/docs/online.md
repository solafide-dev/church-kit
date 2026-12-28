# Putting it online

ChurchKit builds your sermon website, and GitHub puts it online for free. Only the finished pages are public. Your church's
other files stay private.

You never edit the website by hand. When you change a sermon or a setting and save it, the website updates a few minutes
later.

## What to say to your agent

> Put our sermon website online. Before you do, show me what it looks like and what will be public.

> We'd like it at sermons.yourchurch.org.

The rest of this page is for your agent, or for you at a command line.

## Look at it on your own computer first

```sh
uv run kit make website --quick
uv run python -m http.server -d dist 8000      # then open http://localhost:8000
```

`--quick` skips the search, which takes the longest to build. To try the search, leave it off.

## Put it online, once

```sh
uv run kit setup website
```

This only tells you what it's going to do. Read it first, because the next command makes something public:

```sh
uv run kit setup website --yes
```

If you want your own address, add it the first time:

```sh
uv run kit setup website --address https://sermons.yourchurch.org
```

**If your website is already at a GitHub address** (`OWNER.github.io/NAME`) and comes from your church's own repository, it keeps that
address. ChurchKit renames your church's own repository to `church-kit`, or whatever you choose with `--own-name`, and gives the old name to the new public
one. It tells you before it does this. If it can't keep the address, it tells you what the new one will be.

The command creates the public repository, makes a key that only opens that one, publishes the first website, turns
on GitHub Pages, and sets the address. If it gets interrupted, run it again, and it picks up where it left off.

<a id="before-it-is-run-again"></a>
**If your website is already online, run `uv run kit pull` before you run this again with `--yes`, and make sure nothing is unsaved** (`git status --short` prints
nothing). The command rebuilds the website from that folder every time. An old copy could bring back a sermon that
you took down, and an unsaved change would become public.

An owner of your church's organization has to be signed in to GitHub on that computer
(`gh auth login`). It can be the owner's own computer instead of the agent's. If that isn't possible, `uv run kit setup website --by-hand` prints each
step for a browser. A website that's already online will be down until you finish the last step. [GitHub Pages](../../../docs/providers/github-pages.md) has more.

You don't need any sermons yet. Until you have one, the home page says that sermons
will appear there.

## How it stays up to date

When you save a change to something the website shows, GitHub rebuilds the website and publishes it. Saving a song, an order
of service or your agent's notes doesn't change the website.

```sh
uv run kit show latest
```

tells you whether the latest version of that sermon's page is live, and since when.

- **If the website doesn't update,** look in the **Actions** tab of your church's own repository, at the run called
  **Make the website and send it**. If something is wrong with a file, the log tells you which one. The old website stays up until it's fixed.
- **If it says the website has far fewer sermons than before,** something is probably
  missing, so ChurchKit didn't publish it. If you meant to remove that many, click **Run workflow** there and check the box, or run
  `uv run kit send website --fewer`.

### Or have your own machine make it

You can also have your agent's computer, or your own, build and publish the website. Then GitHub
won't.

```toml
# config/make-website.toml
made_by = "agent"
```

```sh
uv run kit make website
uv run kit send website
```

Both can be steps in a flow ([How it fits together](../../../docs/how-it-works.md#make-and-send)). If
something changed after the website was built, `send` rebuilds it first and tells you what changed. If your flow stops between the
two steps so someone can approve the website, ChurchKit only publishes the version they saw. If it has changed, it asks them
again.

You can publish the website somewhere other than GitHub. `uv run kit send website --to folder` puts it in a
folder that another web server can use.

<a id="the-websites-address"></a>
## The website's address

If you don't choose an address, your website is at `https://OWNER.github.io/sermons`.

For `sermons.yourchurch.org`, run the setup with `--address`, as above. Then the person who manages your church's
domain adds one record, which `kit setup website` prints: a `CNAME` for `sermons` that points to
`OWNER.github.io`. (At Cloudflare, set it to "DNS only".) This doesn't affect your main website
or your email. GitHub needs up to an hour to set up security. Then run the setup one more time ([`uv run kit pull` first](#before-it-is-run-again))
to turn on https.

Choose your address before you share it widely. The end of a sermon's address never changes
(`/sermon/2026-03-08-the-good-shepherd/`), but if you change the first part, old links break. The one exception is moving
the pages into your main website.

**To put your sermon pages in your main website,** at an address like `yourchurch.org/sermons`, with that website's
menu and colors, see [Inside the church's own website](inside.md).

## Taking a sermon down

```sh
uv run kit set SERMON public false
uv run kit save "Take a sermon down"
```

In a few minutes, the sermon is gone from the website, its lists and its search. Your church still has it in its private files, and `public true` puts it
back.

**If your sermon pages are also in your main website** ([Inside the church's own website](inside.md)), the sermon stays up there until that website
is rebuilt. ChurchKit starts the rebuild. If it can't, or nobody has set that up, the run in the **Actions** tab fails and
names the sermons that are still up. Rebuild the main website by hand. ChurchKit can't tell whether a rebuild failed after it started, so check:
`uv run kit show SERMON` looks for the page in both places.

**GitHub may keep showing the old page for a while** to someone who has the exact address of the
old version. Nobody would run across it, but a search engine may also keep its own copy for a few days.

**If something has to be completely gone,** like a name that never should have been said, or a recording that puts someone in
danger:

1. Take the sermon down, as above. If it's only a sentence, take it out of the transcript instead
   ([Fixing things](../../../docs/fixing-things.md#a-wrong-word-in-the-transcript)).
2. Take down the recording where you posted it. The website plays it from there.
3. Delete the website's public repository. On GitHub, open its **Settings**, scroll to the bottom, and choose **Delete this
   repository**. This removes every old copy. An owner has to do it, or tell the agent to.
4. Create it again. Run `uv run kit pull` first, in a folder with nothing unsaved, because an older copy still has what you're trying to
   remove. Then run `uv run kit setup website --yes`. The website will be down for a few minutes and come
   back at the same address. If your sermon pages are in your main website too, rebuild it now, because this command doesn't. Its web
   host may keep old versions at their own addresses (Cloudflare Pages and Netlify do), so delete those there. If the main website's repository ever saved a
   copy of the sermon pages, they're in its history too.
5. Ask search engines to remove the page. Google has a form for this called "Remove outdated content."

It's also still in the history of your church's private repository. If it can't stay there
either, ask the people who maintain ChurchKit for help.

## Linking to it from the church's main website

- **A link in the menu** is enough for most churches.
- **You can put the sermon pages themselves** inside that website: [Inside the church's own website](inside.md).
- **You can show your newest sermon on your home page.** Your sermon website has a small file, `latest.json`
  (`https://sermons.yourchurch.org/latest.json`), with the newest sermon's title, date,
  speaker, passage, summary and address. The person who runs your main website can use it
  ([The data it reads](data.md#latestjson)).
- **You can link to one moment** in a sermon. Add `?t=` and the number of seconds to the page's address:
  `.../sermon/2026-03-08-the-good-shepherd/?t=754`.

## Taking the whole website down

Delete its public repository, or turn off GitHub Pages in that repository's settings. Your sermons stay
where you posted them, and you keep all your church's files.
