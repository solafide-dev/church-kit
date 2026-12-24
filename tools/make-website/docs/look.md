# Making it look like your church

The look is `[branding]` in `church.toml`, plus files in the `branding/` folder. Both are
at the top of the church's copy of ChurchKit. A new copy begins with the starter's
example look, and `uv run kit check` says so until the church's own replaces it. The
same look is used for the slides ChurchKit draws, so it is chosen once; with an agent,
that is part of set-up (ChurchKit's `docs/start.md`, stage 6). To try things on your own computer:

```sh
uv run kit make website --no-pagefind
uv run python -m http.server -d dist 8000      # then open http://localhost:8000
```

## Start with a theme

```toml
[branding]
theme = "classic"
```

| Theme | Look |
| --- | --- |
| `classic` | Black header, blue accent, rounded corners. |
| `midnight` | Black and gold, dark on every device, engraved-style capitals. |
| `paper` | Light header, warm background, serif headings. |
| `bold` | Coloured header, square corners, condensed headings. |

Anything you set below is laid over the theme.

## Name, logo and icons

- `wordmark_bold` and `wordmark_plain` are the name in the header.
- `logo` is the file name of the header logo, in `branding/`. SVG or PNG. Leave it empty
  for no logo.
- A file in `branding/` replaces the built-in file of the same name: `favicon.svg`,
  `favicon.ico`, `apple-touch-icon.png` (180×180) and `share.png` (1200×630, the picture
  shown when a link is shared).

The website's name in the browser tab and in link previews is `title` in
`config/make-website.toml`.

## Colours and fonts

`[branding.colors]` and `[branding.colors.dark]` set colours for light and dark mode.
Change `accent` first: links, buttons and highlights follow it. `band` is the header.
`[branding.fonts]` sets the heading and body fonts and the stylesheet that loads them (a
Google Fonts link works).

ChurchKit's plain slide (the tool `slide-plain`) takes its background, its words and its
accent from the same colours (`band`, `band-text` and `accent`), unless its own settings
say otherwise, so a sermon's picture and the website match. On a light band the words
are dark, on a dark band light: a colour that could not be read on the background is
passed over for one that can.

## Shape and layout

```toml
[branding.style]
sermon_list = "cards"       # "rows" (compact text) or "cards" (a grid with pictures)
radius = "12px"             # roundness of boxes; "0px" for square
pills = "round"             # passage and topic labels: "round" or "square"
wordmark_case = "upper"     # "upper" or "normal"
heading_case = "upper"      # "upper" or "normal"
logo_height = "2rem"
width = "normal"            # "narrow", "normal" or "wide"
```

Cards suit a church whose sermons each have a picture: a slide, or a YouTube thumbnail.

## The footer

The footer names the church (`[church]` in `church.toml`: its `name`, `location`, and
`url` for a link to the main website) and where people follow its sermons
([Listening and watching](players.md)).

`credit = false` in `config/make-website.toml` removes the line "Created with the Sermon
Indexer tool from solafide.dev".

## Going further

- `stylesheet = "custom.css"` under `[branding]` loads a stylesheet of your own from
  `branding/`, after the built-in one. Use it for anything the settings do not reach.
- `templates = "branding/templates"` names a folder of replacement page templates. A
  file there with the same name as one in `tools/make-website/templates/` is used
  instead. A page you replace stops receiving improvements when ChurchKit is
  [updated](../../../docs/updating.md), so prefer settings, a stylesheet, and
  [sections of your own](sections.md).

Do not edit anything inside `tools/make-website/`. An update would undo it or be
blocked by it.
