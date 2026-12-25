# resources/

Files a tool's settings point at, one folder a tool: `resources/<tool>/`. For a tool the
church made for itself, the folder is `resources/custom-<name>/`.

A tool that needs more than words keeps it here: the church's own words and the pictures that a block of the bulletin prints
(`resources/make-bulletin/`), say. The tool's settings in `config/<tool>.toml` name the files. What belongs to the church's look, its
logo, its fonts and the examples of its cards, is in `design/`.

It is saved with the church's folder, so another machine or another agent has the same examples to work from. Keep
pictures small (a few hundred kilobytes each). A recording is too large for this: it goes in the church's storage.
`resources/<provider>/notes.md` holds the agent's notes on getting in to a provider. No password or key goes in any of
them.
