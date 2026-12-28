# Inside the church's own website

The sermon pages can be part of the church's main website: at `yourchurch.org/sermons`, with that website's header, menu, footer,
colours and fonts. The search, the players, the transcripts and the Scripture index are the same as on a website of their own.

ChurchKit goes on making the pages and sending them to their public repository. The church's own website takes them from there each time it is built.

## Whether it fits your church

It fits when the main website is **made from files by a program,** and somebody can change it: a website that GitHub Actions builds, or one at a host
such as Cloudflare Pages or Netlify. A person who knows that website, or an agent, does the work there once.

It does not fit a website made in a builder in the browser, such as Squarespace, Wix or most WordPress hosting, which takes no folder of pages. A link in its menu
does there ([Linking to it](online.md#linking-to-it-from-the-churchs-main-website)).

## The three stages

The old address works at every one of them, and you can go back from each to the one before ([Going back](#going-back)).

| Stage | In `config/make-website.toml` | At the old address (`url`) | In the church's own website | The page search engines are told of |
| --- | --- | --- | --- | --- |
| Before | `url` alone | The website | Nothing | The old one |
| Both | `inside = "https://yourchurch.org/sermons"` | The website, as it was | The pages, once that website is built with them | The old one |
| Moved | the same, and `moved = true` | Every page leads to its new one | The pages | The new one |

So a search engine never has two pages to choose between: each page names one address as the right one (`canonical`), in both places the same, and it changes with the move.

**`url` stays what it is, at every stage.** It is the address that GitHub serves from the pages' own repository. After a move it is the old address, which people's links lead to.

## 1. Have the pages made

```toml
# config/make-website.toml
url = "https://sermons.yourchurch.org"        # as it was
inside = "https://yourchurch.org/sermons"     # where the pages go
```

**Write the line above the first `[section]` of the file,** such as `[bible]`: below one, it would belong to that section, and nothing would see it. `uv run kit check` names a line that stands so.

`inside` is at the main website's own address, and never below `url`, with `www.` or without: the old address leads there one day, and would then lead to itself. `uv run kit check` refuses it.

**Does `yourchurch.org/sermons` lead to the old sermon website today?** Take that redirect out when the pages are put there (step 2). The kit is not misled by it: only an answer from that very address counts as the pages.

```sh
uv run kit check
uv run kit save "Make the sermon pages for our own website too"
```

GitHub makes and sends them with the next website. They are in the folder `inside/` of the pages' public repository, on the branch `site`. The run says "NOBODY STARTS A BUILD", which is right for now.

A church with no sermon website yet does the [ordinary set-up](online.md#put-it-online-once) first. GitHub's own address for it is enough.

## 2. Put them in the church's own website

Whoever builds that website, a person or an agent, follows [The pages without a frame](form.md). In short: at the beginning of each build it fetches the folder, puts its own
header and footer around each page, and copies the rest as it is. **A build that keeps its output folder from one time to the next has to empty the folder of sermon pages first.**
Otherwise a sermon that was taken down stays up.

The church's look is that website's now. ChurchKit's settings for the look go on being used for the website that stands alone, the card, the slides and the bulletin.

Put it online, and look: a sermon plays, a time in the transcript plays from there, a reference opens its passage, the search finds something, and all of it on a phone. The website's menu can lead there already.

<a id="having-the-website-built-again"></a>
## 3. Have the website built again by itself

A new sermon shows in the church's own website when that is built again. ChurchKit starts that build each time it has sent new pages. No token of a person's is needed.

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
repository = "your-organisation/website"
```

```sh
uv run kit pull                    # in a folder with nothing unsaved
uv run kit setup website           # says what it would do
uv run kit setup website --yes     # an owner is signed in to GitHub
uv run kit save "Have our website built again when the sermon pages are new"
```

The set-up makes a key that opens the website's repository and no other, and keeps it as a secret of the church's own repository. It does not change the website.

**A website that a host builds.** Make a build hook there: an address that starts a build when it is called. At Cloudflare Pages it is in the project's **Settings**, **Builds**, **Deploy hooks**; at Netlify, in the
site's **Build hooks**. Keep the address as the secret `CHURCH_WEBSITE_HOOK` of the church's own repository: on GitHub, **Settings**, **Secrets and variables**, **Actions**, **New repository secret**. Then:

```toml
# config/church-website.toml
way = "hook"
```

**See that it works.** Change something these pages show, and save it. `uv run kit show latest` lists what the newest sermon has: a line of its summary will do. (Its title may not be on the church's own website at all.) Then look in the **Actions** tab of the church's own repository: the last step says that the build was started. Some minutes later `uv run kit show latest` says, for each place, whether the sermon is live
as it is now.

**The run fails, and GitHub writes to whoever looks after it, when:**

- a build could not be started. It says why, and which sermons are still up in the church's own website though they were taken down;
- nobody starts builds (no `way` is chosen yet) and a sermon that was taken down is still up there;
- the website has the newest pages and serves one of a sermon that was taken down all the same, because its build only adds;
- the sermons are to have moved, and the pages are not there ([Move](#4-move)).

The website that ChurchKit sends has gone out by then. The next run looks again, also when nothing is new. What happens in a build after it was started, only the website's own list of builds says, and `uv run kit show` whether the pages came.

## 4. Move

When the pages answer at the new address:

```toml
# config/make-website.toml
moved = true
```

```sh
uv run kit save "The sermons are in our own website"
```

From the next sending on, each page at the old address leads to the same page in the church's own website, and keeps what stands behind it: a link to one moment (`?t=754`), a search, a chapter. An address
that no page has any more leads there too, and the website says that there is no such page. **Nothing changes with the domain:** the record for `sermons.yourchurch.org` stays, and the pages' repository goes on being served. Keep both for as long as there may be old links.

`latest.json` stays at the old address as well, with the new address of the sermon in it.

Then put right what the church itself gives out: the link in its main menu, in its emails, at YouTube, in a podcast's description. The old ones work, and a new one is shorter.

**Not before the pages answer there.** ChurchKit asks the church's own website first, and does not move until it knows. Meanwhile the website goes out as before the move, with what is new
and without what was taken down, and each run fails and says why. `uv run kit show SERMON` says what each address has.

- **The pages are not there:** nothing answers there, it leads to another place such as the old website, or it is some other page. The first page is asked for by itself, since an old redirect may be left on that alone. Write `moved = false` until they are.
- **It could not be asked:** there is no such website (look at how `inside` is written), it is away, or its host turns programs away. Open that very address in a browser. If the sermons are there, with your website's menu, write
  `looked = "https://yourchurch.org/sermons"` beside `moved = true`, and save. It is your word for that one address, and counts only where the kit can learn nothing itself.

After the move, a main website that is away for an hour holds nothing up.

<a id="going-back"></a>
## Going back

**From moved to both:** set `moved = false` and save. The website is at its old address again within some minutes.

<a id="back-to-before"></a>
**Back to before,** with no sermon pages in the church's own website, in this order:

1. Set `moved = false`, if it is `true`, save, and wait until the old address shows the website again.
2. Take the pages out of the church's own website (its address may lead to the old one afterwards): the part that fetches them and makes them, the link in its menu, and `.github/workflows/sermon-pages.yml` where it is there. Build it, and see that `yourchurch.org/sermons` is gone.
3. Take `inside` out of `config/make-website.toml`, delete `config/church-website.toml`, and save. Then delete the key or the hook, where one was made.

With step 3 before step 2 the pages stay up there with nothing to change them, also when a sermon is taken down. So ChurchKit goes on looking: each run sends the website, and then fails and says that they are still there, until they are gone.

## Taking a sermon down

As before: `uv run kit set SERMON public false`, and save. **The sermon is in the church's own website until that has been built again,** which the kit starts. If the build could not be started, the run fails and names the sermon. If a build
was started and failed, only that website's own list of builds says so: `uv run kit show SERMON` asks whether the page is still there. Build the website by hand then. Where many were taken down and that website is slow, the kit stops asking after a time, and says how many it could not ask about.
A sermon whose file was deleted from the church's records cannot be asked about at all: take one down with `public false`, and leave its file. [Putting it online](online.md#taking-a-sermon-down) has the rest, and what to do when something must vanish.

## When something is wrong

- **The pages look bare.** The stylesheet named in `site.json` is not loaded, or `files/` was not copied to the same address.
- **The search says its index is not available, or a passage does not open.** `files/` is not where `base` says, or the host changes the files. They have to be served as they are.
- **The website's build stops at a form that is newer than it knows.** An update of ChurchKit changed the form. The website that is online stays as it is. Bring the website's part up to date by [The pages without a frame](form.md).
- **`uv run kit show latest` says that it is not known.** The church's own website does not serve `made.json` from `files/`, or its address leads to another place. The line says which.
- **"Nothing there listens".** The workflow above is not in the website's repository, or not on its main branch yet, or the tag is not under `on`, `push`, `tags`.
- **"Kept an old one".** The website's build adds the new pages and never takes one away. It has to empty its folder of sermon pages first ([What to do with it](form.md#what-to-do-with-it)).
