# The pages without a frame

This page is a contract with a program that isn't ChurchKit's: the one that builds the church's main website. It says exactly what ChurchKit gives it when the sermon pages go inside that website, and what it has to do with that. [The website](website.md#inside-the-churchs-own-website) has the rest.

> **In development.** This isn't the core. It's gone over when its turn comes. This is form 1, as it is today, and nothing in it changes with this design.

ChurchKit makes the content of each page. Your website adds its own header, menu, footer, colors and
fonts. Everything is in one folder, `inside/`, and ChurchKit replaces the whole folder each time, so never edit anything in it.

## What is in the folder

| | |
| --- | --- |
| `site.json` | The facts about all of it: the number of the form, the address, the sections, the lines that must be shown, the topics. |
| `pages.json` | A list of every page: its address, kind, title, description, picture and scripts. |
| `sermons.json` | A list of every sermon, newest first, for a card or a list anywhere on your website. |
| `pages/` | For each page, two pieces of HTML: `top.html` (the heading and what goes with it) and `main.html` (the rest). |
| `files/` | What the pages fetch, to be served as it is: the stylesheet, the scripts, the search index, the Bible, the pictures. |

## What to do with it

1. **Look at `form` in `site.json`.** This page is about form **1**. The number goes up only when a website that knew the last one
   would come out wrong, so stop your build with a plain message when it is higher than you know. A new fact beside the others does
   not raise it: pass over a key you do not know.
2. **Empty the folder that is served at `base`** (`/sermons/`), where your build keeps its output from one time to the next. **A sermon that was taken down is not in the form any more, and
   that is all that says so:** a page of it that was left lying there stays up. Then **copy everything in `files/` to it.** Do not bundle, rename or minify it. The scripts find the rest by where they
   are.
3. **Make a page for each item of `pages.json`,** at its `href`. In your own layout, put in `pages/<path>top.html` and
   `pages/<path>main.html`, in that order, each as it is.
4. **On each of them, load what `styles` in `site.json` names, and what the page's `scripts` name,** each as
   `<script type="module" src="...">`.
5. **Show each line of `must_show` on every sermon page.** Under the pages is a good place.
6. **Link the `sections`** somewhere on the sermon pages: search, Scripture, topics, all sermons.

Then say your colors and fonts, below. That is all of it, in a few lines of Python:

```python
import json, shutil
from pathlib import Path

inside, out = Path("inside"), Path("public")
site = json.loads((inside / "site.json").read_text())
if site["form"] > 1:
    raise SystemExit("The sermon pages are newer than this website knows. See ChurchKit's page, The pages without a frame.")
sermons = out / site["base"].strip("/")
if sermons.exists():
    shutil.rmtree(sermons)  # a sermon that was taken down must not stay
shutil.copytree(inside / "files", sermons)
for page in json.loads((inside / "pages.json").read_text()):
    parts = [(inside / "pages" / page["path"] / name).read_text() for name in ("top.html", "main.html")]
    to = out / page["href"].strip("/") / "index.html"
    to.parent.mkdir(parents=True, exist_ok=True)
    to.write_text(my_layout(page, site, *parts))
```

**The pages are made for one address.** Every address in the form begins with `base`, which comes from `inside` in the church's
settings. A website that has them anywhere else stops working in small ways, so stop the build when `base` is not where you put them.

**Everything in `site.json`, `pages.json` and `sermons.json` is plain text,** as somebody typed it, and has to be escaped before it stands in HTML: a title, a speaker, a summary, a topic. The one
exception is `html` in `must_show`. `top.html` and `main.html` are HTML, and safe as they are.

## `site.json`

[Its schema, field by field](made-files.md#the-pages-without-a-frame-all-of-them)

| Key | What it holds |
| --- | --- |
| `form` | The number of this form: `1`. |
| `kit` | The version of ChurchKit that made it. |
| `url`, `base` | The full address (`https://yourchurch.org/sermons`), and its path with a slash at both ends (`/sermons/`). |
| `title`, `church`, `language` | The name of the sermon pages, the church's name, and the language of ChurchKit's own words (`en`). |
| `count` | How many sermons there are. With none there is still a page at `base` that says they will appear there. |
| `styles` | The stylesheets, as addresses. |
| `sections` | The ways around the sermons, in order: `kind`, `label`, `href`. `speakers` is there only when more than one person has preached. |
| `listen` | Where people follow the sermons, as `label` ("Listen on Spotify") and `href`, or `null`. |
| `must_show` | The lines that have to be on the page: `about` (`bible`, `transcripts` or `credit`), and the line as `html` and as `text`. |
| `topics` | Every topic preached on: `name`, `group`, `about`, `href`, and how many `sermons` and `sections` of others. |

## `pages.json`

[Its schema, field by field](made-files.md#the-pages-without-a-frame-each-page)

| Key | What it holds |
| --- | --- |
| `path` | Its folder in `pages/`: `sermon/2026-03-08-the-good-shepherd/`, or `""` for the first one. |
| `href` | Its address on the website. |
| `canonical` | The full address for `<link rel="canonical">`. Use it as it is: until the church has moved, it names the old address, where search engines know the page. |
| `kind` | `search` (the first page), `all`, `sermon`, `topics`, `topic`, `scripture`, `book` or `speakers`. |
| `section` | The `kind` of the section it belongs to, to mark in a menu. |
| `sermon` | For a sermon's page: its `id` in `sermons.json`. |
| `title`, `description` | For the head of the page. The title is without the website's name. |
| `picture` | The Sermon Title Card, for link previews, or `""` if the sermon has none: use your website's own then. |
| `scripts` | What makes the player or the search work. |

Link previews, icons and the site map are your website's to make. Leave a page out of the site map while its `canonical` is not on your website.

## `sermons.json`

[Its schema, field by field](made-files.md#the-pages-without-a-frame-each-sermon)

`id`, `href`, `title`, `date` (`2026-03-08`), `date_text` (`March 8, 2026`), `speaker`, `passage`, `passage_href` (its place in the
Scripture index), `summary`, `topics`, `picture`, `minutes`, and:

- `plays`: `"video"`, `"audio"`, or `""` for one that is only there to read, and `action`, the word for a button to it: "Watch", "Listen" or "Read".
- `players`: how it can be played, the church's first choice first: `kind` (`audio` or `youtube`), `url`, `id` (YouTube's), `offset`, `label`.

What is not known is `""`, an empty list, or `null` for `minutes`. `picture` is the Sermon Title Card, which not every church has. It may be an address on another website, such as a video's thumbnail.

## Its look

**Every class, id and variable begins with `ck-`,** so nothing of yours reaches the pages by having the same name, and nothing of
theirs reaches yours. The stylesheet has no rule for a bare `body`, `h1` or `a`.

**Your headings, paragraphs and links are theirs.** `h1`, `h2`, `h3`, running text and plain links follow your own rules. ChurchKit's own parts (a
player, a row in a list, a card) do not.

**Colors and fonts are variables.** Say them on `.ck`, or on `:root`:

```css
.ck {
  --ck-surface: #fff;        /* the ground of a player, a card, a row, the search box */
  --ck-text: #222;           /* words on it */
  --ck-muted: #5a5f66;       /* small print */
  --ck-line: #ddd;           /* borders */
  --ck-accent: #9a3b1b;      /* labels, and what is pressed or playing */
  --ck-on-accent: #fff;      /* words on the accent */
  --ck-accent-soft: #f6e9e4; /* the ground of a label */
  --ck-sticky-top: 4.5rem;   /* how far down the player stops, under a header that stays */
}
```

There are also `--ck-reading` (behind Scripture read aloud), `--ck-mark` and `--ck-on-mark` (a word that was searched for), `--ck-shadow`, `--ck-radius`,
`--ck-pill-radius`, `--ck-display` and `--ck-sans` (fonts, where they are not to be yours), `--ck-heading-size`, `--ck-heading-case` and
`--ck-heading-spacing` (the small headings between parts).

One that is not said follows the text around it, so the pages can be read before any is. **Say `--ck-surface` and `--ck-text`
together:** what floats over the page has a light or a dark ground by the browser's choice until you do. For a dark look, give the variables other values;
nothing in the pages asks the browser about it by itself.

`top.html` is in `<div class="ck ck-top">` and `main.html` in `<div class="ck ck-main">`. Both also say which page they are, in `data-ck-page`: leave that, since ChurchKit tells by it whether a page is still up. A heading on a colored ground has its own values:
`.ck-top { --ck-text: #fff; --ck-muted: #cdd; }`.

**To change one part,** begin the rule with `body .ck`: `body .ck .ck-player { border: 0; }`.

**Give the pages no parent with `overflow: hidden`,** or the player no longer stays in view.

## What the scripts do on your page

They act only on what is inside `.ck`. They use `?t=` (play from a moment), `?q=` and the filters (search), and `?highlight=`. So a search box anywhere
on your website can lead to the search: `<form action="/sermons/"><input name="q" type="search"></form>`.

The player is YouTube's own or the browser's. A passage opens over the page in the browser's top layer. "Save transcript as PDF" prints the sermon without your header and footer.

**A website with a strict Content-Security-Policy** has to allow: scripts from itself with `'wasm-unsafe-eval'` (the search), scripts from `https://www.youtube.com`, frames from
`https://www.youtube-nocookie.com`, and sound from where the church's recordings are.

**A search of your own** that reads your finished pages, such as Pagefind, finds the sermon pages like any others. Leave `/sermons/` out of it if you do not want that.

## Fetching it, and building again

The folder is in the public repository that ChurchKit sends to, on the branch `site`. It needs no key to read:

```sh
rm -rf sermon-pages && git clone --quiet --depth 1 --branch site https://github.com/OWNER/sermons sermon-pages
```

It is then in `sermon-pages/inside`. Do that at the beginning of every build. How ChurchKit starts a build when the pages are new is in
[the list of providers](provider-list.md).

**`files/made.json` has to be served with the rest** (`/sermons/made.json`): that one, and not the one beside `inside/`, which is about the old website. ChurchKit asks your website for it, to tell the church whether a sermon is live, and
whether a build is still needed. Its `inside` is a few letters that change whenever anything in the folder does.
