# Inside the church's own website

You can put your sermon pages in your church's main website, at an address like `yourchurch.org/sermons`, with the same header, menu, footer,
colors and fonts. The search, the players, the transcripts and the Scripture index all still work.

ChurchKit keeps building the pages and publishing them to their own public repository. Your main website picks them up from there each time it's built.

## What to say to your agent

> Put our sermon pages in our main website at yourchurch.org/sermons, so they look like the rest of our site. Keep our old links working. Tell me first whether our
> website can do this.

## Whether it fits your church

This works if your main website is **built from files by a program,** like one that GitHub Actions, Cloudflare Pages or Netlify builds. Someone who knows that website, or an agent, has to
change it once.

It doesn't work with website builders like Squarespace, Wix or most WordPress hosting, because you can't add a folder of pages there. Put a link in your menu
instead ([Linking to it](online.md#linking-to-it-from-the-churchs-main-website)).

## The three stages

Your old address works at every stage, and you can always go back one stage ([Going back](#going-back)).

| Stage | In `config/make-website.toml` | At the old address (`url`) | In your main website | Which one search engines show |
| --- | --- | --- | --- | --- |
| Before | `url` alone | The website | Nothing | The old one |
| Both | `inside = "https://yourchurch.org/sermons"` | The website, same as before | The pages, once that website is built with them | The old one |
| Moved | the same, and `moved = true` | Every page sends people to the new one | The pages | The new one |

Search engines never see two competing copies. Both copies of a page name the same address as the right one (`canonical`), and that changes when you move.

**Don't change `url` at any stage.** It's the address GitHub uses for the pages' own repository. After you move, it's the old address, and old links still go there.

## 1. Have the pages made

```toml
# config/make-website.toml
url = "https://sermons.yourchurch.org"        # as it was
inside = "https://yourchurch.org/sermons"     # where the pages go
```

**Put this line above the first `[section]` in the file,** such as `[bible]`. If it's below one, it becomes part of that section and ChurchKit doesn't see it. `uv run kit check` tells you if that happens.

`inside` has to be on your main website's address, and it can't be under `url`, with or without `www.` Otherwise the old address would end up sending people back to itself. `uv run kit check` refuses it.

**Does `yourchurch.org/sermons` already redirect to your sermon website?** Remove that redirect when you add the pages (step 2). It won't confuse ChurchKit, which only counts an answer from that exact address.

```sh
uv run kit check
uv run kit save "Make the sermon pages for our own website too"
```

GitHub builds and publishes them with the next update. They go in the folder `inside/` of the pages' public repository, on the branch `site`. The run says "NOBODY STARTS A BUILD". That's fine for now.

If you don't have a sermon website yet, [set that up](online.md#put-it-online-once) first. The free GitHub address is enough.

## 2. Put them in the church's own website

The person or agent who builds that website follows [The pages without a frame](form.md). At the start of each build, the website downloads the folder, puts its own
header and footer around each page, and copies everything else as it is. **If the build keeps its output folder from one time to the next, it has to empty the folder of sermon pages first.**
Otherwise, a sermon you took down stays up.

These pages now look like your main website. ChurchKit still uses your branding settings for the separate sermon website, the sermon artwork, the slides and the bulletin.

Put it online and test it, on a phone too. Play a sermon, click a time in the transcript, open a Scripture reference, and search for something. You can add it to your website's menu now.

<a id="having-the-website-built-again"></a>
## 3. Have the website built again by itself

A new sermon shows up in your main website after the website is rebuilt. ChurchKit can start that every time it publishes new pages, without anybody's personal token.

**A website that GitHub Actions builds.** Put this file in the website's repository, as `.github/workflows/sermon-pages.yml`, with the name of the workflow that builds and publishes the website in the last line:

```yaml
name: The sermon pages are new

# ChurchKit moves the tag `sermon-pages` when it has sent new pages. This starts the website's own build.
on:
  push:
    tags: [sermon-pages]

permissions:
  actions: write

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - run: gh workflow run "$BUILD" --repo "$GITHUB_REPOSITORY" --ref "${{ github.event.repository.default_branch }}"
        env:
          GH_TOKEN: ${{ github.token }}
          BUILD: deploy.yml
```

The workflow it names has to allow being started like this, and to run for its own branch alone, not for a tag:

```yaml
on:
  push:
    branches: [main]
  workflow_dispatch:
```

Then, in the church's own copy of ChurchKit:

```toml
# config/church-website.toml
way = "key"
repository = "your-organization/website"
```

```sh
uv run kit pull                    # in a folder with nothing unsaved
uv run kit setup website           # says what it would do
uv run kit setup website --yes     # an owner is signed in to GitHub
uv run kit save "Have our website built again when the sermon pages are new"
```

This makes a key that only opens the website's repository, and saves it as a secret in your church's own repository. It doesn't change the website.

**A website that a web host builds.** Make a build hook there. It's an address that starts a build. At Cloudflare Pages it is in the project's **Settings**, **Builds**, **Deploy hooks**; at Netlify, in the
site's **Build hooks**. Keep the address as the secret `CHURCH_WEBSITE_HOOK` of the church's own repository: on GitHub, **Settings**, **Secrets and variables**, **Actions**, **New repository secret**. Then:

```toml
# config/church-website.toml
way = "hook"
```

**Test it.** Change something the pages show, like a line in the newest sermon's summary (`uv run kit show latest` lists what it has), and save it. Then look in the **Actions** tab of your church's own repository. The last step should say that the build started. A few minutes later, `uv run kit show latest` tells you whether the latest version is live in each
place.

**The run fails, and GitHub sends an email about it, when:**

- it couldn't start a build. It tells you why, and which sermons are still in your main website after you took them down;
- nothing is set up to start builds (you haven't chosen a `way`), and a sermon you took down is still there;
- your main website has the newest pages but still shows a sermon you took down, because its build only adds pages;
- you've told ChurchKit that the sermons moved, but the pages aren't there ([Move](#4-move)).

By then, ChurchKit has already published its own website. The next run checks again, even if nothing is new. If a build fails after it starts, only the main website's own list of builds shows it. `uv run kit show` tells you whether the pages arrived.

## 4. Move

When the pages work at the new address:

```toml
# config/make-website.toml
moved = true
```

```sh
uv run kit save "The sermons are in our own website"
```

The next time the website is published, each page at the old address starts sending people to the same page in your main website. Links to one moment (`?t=754`), a search or a chapter still work. If a page doesn't exist anymore,
your main website says so. **Don't change your domain settings.** Keep the record for `sermons.yourchurch.org` and the pages' repository for as long as people may have old links.

`latest.json` stays at the old address too, with the sermon's new address in it.

Then update your own links, like the ones in your main menu, your emails, YouTube and your podcast description. The old ones still work, but the new one is shorter.

**ChurchKit checks before it moves anything.** It makes sure the pages are in your main website first. Until they are, it keeps publishing the old website with your latest changes,
and each run fails and tells you why. `uv run kit show SERMON` tells you what's at each address.

- **The pages aren't there.** Nothing is at that address, it redirects somewhere else, or it's a different page. ChurchKit checks the first page separately, because an old redirect may be left on just that one. Set `moved = false` until the pages are there.
- **ChurchKit couldn't check.** The address may be wrong (look at how you wrote `inside`), the website may be down, or its host may block programs. Open that exact address in a browser. If you see your sermons with your website's menu, write
  `looked = "https://yourchurch.org/sermons"` next to `moved = true`, and save. This only counts for that one address, and only when ChurchKit can't check for itself.

After you've moved, it's fine if your main website goes down for an hour. Nothing else has to wait.

<a id="going-back"></a>
## Going back

**From moved to both:** set `moved = false` and save. In a few minutes, the website is back at its old address.

<a id="back-to-before"></a>
**Back to before,** with no sermon pages in your main website. Do these in order:

1. If `moved` is `true`, set it to `false`, save, and wait until the old address shows the website again.
2. Take the pages out of your main website: the part that downloads and builds them, the menu link, and `.github/workflows/sermon-pages.yml` if it's there. Rebuild it, and make sure `yourchurch.org/sermons` is gone. You can redirect that address to the old one afterward.
3. Take `inside` out of `config/make-website.toml`, delete `config/church-website.toml`, and save. Then delete the key or the hook, if you made one.

If you do step 3 before step 2, the pages stay in your main website and never update, even when you take a sermon down. ChurchKit watches for that. Each run publishes the website, and then fails and tells you the pages are still there, until they're gone.

## Taking a sermon down

Do it the same way as before: `uv run kit set SERMON public false`, and save. **The sermon stays in your main website until that's rebuilt,** and ChurchKit starts the rebuild. If it can't, the run fails and names the sermon. If a rebuild
starts and then fails, only that website's own list of builds shows it, so check with `uv run kit show SERMON`. If the page is still there, rebuild the website by hand. If you took down a lot of sermons and that website is slow, ChurchKit stops checking after a while and tells you how many it didn't get to.
Don't delete a sermon's file. If you do, ChurchKit can't check on it. Use `public false` and leave the file. [Putting it online](online.md#taking-a-sermon-down) has the rest, including what to do if something has to be completely gone.

## When something is wrong

- **The pages look plain.** The stylesheet named in `site.json` isn't loading, or `files/` wasn't copied to the right address.
- **The search says its index is not available, or a passage doesn't open.** `files/` isn't where `base` says, or the web host changed the files. They have to stay exactly as they are.
- **The website's build stops because the form is newer than it knows.** A ChurchKit update changed how the pages are handed over. The website that's online doesn't change. Update your website's side with [The pages without a frame](form.md).
- **`uv run kit show latest` says it doesn't know.** Your main website doesn't have `made.json` from `files/`, or its address redirects somewhere else. The message says which.
- **"Nothing there listens".** The workflow above isn't in the website's repository, it isn't on the main branch yet, or the tag isn't under `on`, `push`, `tags`.
- **"Kept an old one".** The website's build adds new pages but never removes old ones. It has to empty its folder of sermon pages first ([What to do with it](form.md#what-to-do-with-it)).
