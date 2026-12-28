# Making it look like your church

Your sermon website can use the same colors, fonts and logo as your sermon artwork, slides and bulletins. You set them once
([Your church's look](../../../docs/design-language.md)).

## What to say to your agent

> Make our sermon website look like our church's main website. Here's the address. Show me the home page and one sermon.

> Use a lighter header, and make the links dark green.

The rest of this page is for your agent, or for you at a command line.

The website's layout has its own settings: a theme, a few options, and a stylesheet or templates if you need
more. They're under `[website]` in `design/design.toml`, and the
files go in `design/website/`.

A new copy of ChurchKit starts with a sample look, and `uv run kit check` reminds you until
you replace it. To try things out on your own computer:

```sh
uv run kit make website --quick
uv run python -m http.server -d dist 8000      # then open http://localhost:8000
```

## Start with a theme

```toml
# design/design.toml
[website]
theme = "classic"
```

| Theme | Look |
| --- | --- |
| `classic` | Black header, blue accent, rounded corners. |
| `midnight` | Black and gold, dark on every device, engraved-style capitals. |
| `paper` | Light header, warm background, serif headings. |
| `bold` | Colored header, square corners, condensed headings. |

A theme gives you a starting set of colors and fonts. Your own settings
replace them.

## Colors and fonts

```toml
[colors]
accent = "#8a2f2f"
band = "#1f2a3a"
band-text = "#f5efe4"

[colors.dark]              # the website in dark mode, where it differs
accent = "#d98a7a"

[fonts]
display = "Lora"
body = "Figtree"

[website.fonts]            # how a web page gets them
stylesheet = "https://fonts.googleapis.com/css2?family=Lora:wght@500;700&family=Figtree&display=swap"
display = '"Lora", Georgia, serif'
body = '"Figtree", system-ui, sans-serif'
```

Change `accent` first: links, buttons and highlights follow it. `band` is the header.
These are the same colors the card, the slides and the bulletin draw with, so a sermon's
picture and its page match. If you add your own color names under `[colors]`, your cards, slides and bulletins can use them. The website ignores them.

`[fonts]` names the church's fonts by family, for everything. A web page loads a font from
an address and names what to show while it loads, which a slide does not, so the website
has `[website.fonts]` for that: the stylesheet that loads them (a Google Fonts link works)
and the full list for headings and for the body. Left out, the website keeps its
theme's fonts: a page cannot show a font it was not told where to load.

A card or a slide is drawn by a program, which needs the font's files on this machine
(`design/fonts/`). A font the website loads from the web is not there until its files are
brought in: `uv run kit design take`, and `uv run kit check` says which are missing.

## Name, logo and icons

```toml
[website]
wordmark_bold = "Grace"
wordmark_plain = "Community Church"
logo = "mark.svg"
```

- `wordmark_bold` and `wordmark_plain` are the name in the header.
- `logo` is the file name of the header logo, in `design/website/`. SVG or PNG. Leave it
  empty for no logo. The logo for what is drawn (the card, the slides, the bulletin) is
  `logo` at the top of `design/design.toml`, a PNG or JPG in `design/art/`: often the same
  mark in another kind of file.
- A file in `design/website/` replaces the built-in file of the same name: `favicon.svg`,
  `favicon.ico`, `apple-touch-icon.png` (180×180) and `share.png` (1200×630, the picture
  shown when a link is shared).
- Every file there is sent with the website, to its folder `assets/`: `design/website/map.pdf` is at
  `/assets/map.pdf`, and not at the top. Pages of notes (`.md`) and a folder `templates/` are left out.

The website's name in the browser tab and in link previews is `title` in
`config/make-website.toml`.

## Shape and layout

```toml
[website.style]
sermon_list = "cards"       # "rows" (compact text) or "cards" (a grid with pictures)
radius = "12px"             # roundness of boxes; "0px" for square
pills = "round"             # passage and topic labels: "round" or "square"
wordmark_case = "upper"     # "upper" or "normal"
heading_case = "upper"      # "upper" or "normal"
logo_height = "2rem"
width = "normal"            # "narrow", "normal" or "wide"
```

Cards suit a church whose sermons each have a picture: its card, or a YouTube thumbnail.

## The footer

The footer names the church (`[church]` in `church.toml`: its `name`, `location`, and
`url` for a link to the main website) and where people follow its sermons
([Listening and watching](players.md)).

`credit = false` in `config/make-website.toml` removes the line "Created with the Sermon
Indexer tool from solafide.dev".

## Inside the church's own website

Sermon pages that are inside the church's main website have that website's look, and the only settings on this page that affect them are `sermon_list` and your own page templates. [The pages without a frame](form.md#its-look) says how they are given their colors.

## Going further

- `stylesheet = "custom.css"` under `[website]` loads a stylesheet of your own from
  `design/website/`, after the built-in one. Use it for anything the settings do not reach.
- `templates = "design/website/templates"` names a folder of replacement page templates. A
  file there with the same name as one in `tools/make-website/templates/` is used
  instead. A page you replace stops receiving improvements when ChurchKit is
  [updated](../../../docs/updating.md), so prefer settings, a stylesheet, and
  [sections of your own](sections.md).

Do not edit anything inside `tools/make-website/`. An update would undo it or be
blocked by it.

## A church that set this up before version 0.8

Its look was `[branding]` in `church.toml` and the folder `branding/`. `uv run kit migrate`
moves both to `design/`, and every page comes out as it did.
