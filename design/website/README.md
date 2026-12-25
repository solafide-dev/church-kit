# design/website/

The website's own files, a part of the church's look. An update of the kit replaces nothing in here but this page.

- **Icons and pictures:** `favicon.svg`, `favicon.ico`, `apple-touch-icon.png`, `share.png`
  and the logo in the header. A file here replaces the built-in one of the same name.
- **`custom.css`** (any name): a stylesheet of your own, named as `stylesheet` under `[website]`
  in `design/design.toml`.
- **`templates/`:** page templates of your own, named as `templates` there.

See `tools/make-website/docs/look.md`. Files ending in `.md` and the `templates` folder are not copied
into the built site. The colours, the fonts and the look of everything else are in the folder above:
`docs/design-language.md`.
