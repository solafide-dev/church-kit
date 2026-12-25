# resources/

Files a tool's settings point at, one folder a tool: `resources/<tool>/`. For a tool the
church made for itself, the folder is `resources/custom-<name>/`.

A tool that needs more than words keeps it here: example slides that show the church's
design language, with the brief the church gave at set-up (`brief.md`) and what it
has said about slides since (`learned.md`) (`resources/slide-designed/`), a background picture or a font for plain
slides (`resources/slide-plain/`). The tool's settings in `config/<tool>.toml` name the
files.

It is saved with the church's folder, so another machine or another agent has the same examples to work from. Keep
pictures small (a few hundred kilobytes each). A recording is too large for this: it goes in the church's storage.
`resources/<provider>/notes.md` holds the agent's notes on getting in to a provider. No password or key goes in any of
them.
