# custom/

What this church has made for itself, in the kit's own formats. Nothing in here is
replaced when the kit is updated.

| Folder | What goes in it | It is called |
| --- | --- | --- |
| `types/<name>.json` | A kind of record of the church's own: a retreat, a class. | `custom-<name>` |
| `pieces/<name>.json` | A piece of data of the church's own, on a sermon or any other record. | `custom-<name>` |
| `tasks/<name>.json` | A job the kit has no task for. | `custom-<name>` |
| `tools/<name>/` | A tool: for one of the kit's tasks done the church's way, or for a task of its own. | `custom-<name>` |
| `providers/<name>/` | A system the church uses, and the ways in to it. | `custom-<name>` |
| `checks/<name>.toml` | A rule every sermon is held to by `uv run kit check`. | `custom-<name>` |
| `blocks/<name>.typ` | A part of the bulletin. | `custom-<name>` |
| `skills/<name>/SKILL.md` | A skill for the church's agent: how this church does one job (`AGENTS.md`, "Skills of your own"). | by its own name |

Make a folder when there is something to put in it. The kit puts `custom-` in front of
each name, so a flow names the tool in `tools/slide-church/` as `custom-slide-church`,
and its settings are `config/custom-slide-church.toml`.

`docs/custom.md` shows how each is made, and `docs/bulletin.md` a block. How things look is in `design/`. `uv run kit check` checks everything here, and
`uv run kit tools`, `uv run kit tasks`, `uv run kit pieces` and `uv run kit checks`
list it beside the kit's own.

What is saved here stays in the repository's history. Never write a password, a key, a sign-in
code, an email address, a phone number or a private link in these files.
