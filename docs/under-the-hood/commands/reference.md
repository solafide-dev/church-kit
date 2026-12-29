# `churchkit reference`

Writes the guides that are read straight off the kit's own files, so that they say what those files say.

<!-- church: small -->

## When to reach for it

- **In a church, seldom:** for the page of a provider of the church's own that has a `guide.md`. `churchkit check` says when it is out of date.
- **For those who work on the kit:** after every change to a contract, a tool's `tool.toml`, a provider or a skill.

It is not where an agent looks something up. For that: `churchkit tasks`, `churchkit pieces`, `churchkit tools`, `churchkit tool NAME`, `churchkit providers`, `churchkit provider NAME`.

| | |
| --- | --- |
| **Needs** | Nothing: no network, no key, no yes |
| **Code** | `cli.cmd_reference`, `reference.main`, `reference.pages` |

## What is written, from what

| Page | Written by | From |
| --- | --- | --- |
| `docs/tasks.md` | `reference.tasks_page` | `contracts/`, without the church's own |
| `docs/tools.md` | `reference.tools_page` | Each `tool.toml` in `tools/` |
| `docs/providers.md` | `reference.providers_page` | Each `provider.toml` in `providers/` |
| `docs/providers/` | `reference.provider_page` | A provider's `guide.md` and `provider.toml` |
| `tools/make-website/docs/settings.md` | `reference.website_page` | That tool's `tool.toml` |
| `skill.yaml` beside each `SKILL.md` in `.agents/skills/` | `reference.skill_yaml` | The top of the `SKILL.md` |
| `custom/providers/NAME/README.md` | `reference.provider_page` | A provider of the church's own with a `guide.md` |

```mermaid
flowchart TD
  A[Make every page<br/>in memory] --> B[Compare with<br/>the files]
  B -->|the same| C[Nothing written]
  B -->|differs, --check| D[Name it, exit 1]
  B -->|differs| E[Write it]
```

## What it prints

```console
$ churchkit reference --check
$ churchkit reference
The reference pages already match the kit.
```

`--check` writes nothing, and says nothing where all is right. A page that was changed by hand is written again, and the change is gone:

```console
$ echo "A line of ours." >> docs/tools.md
$ churchkit reference --check
docs/tools.md is out of date. Run `churchkit reference`.
[exit 1]
$ churchkit reference
wrote docs/tools.md
$ tail -1 docs/tools.md
- ffmpeg is installed (it tells the kit what kind of file arrived). Install ffmpeg from ffmpeg.org, or with the machine's package manager (`winget install ffmpeg`, `brew install ffmpeg`, `apt install ffmpeg`).
```

A `SKILL.md` without the lines at its top that say its name is not a refusal but a fault of the kit's, and no page is written:

<!-- church: small -->

```console
$ echo "No name at the top." > .agents/skills/$(ls .agents/skills | head -1)/SKILL.md
$ churchkit reference
ChurchKit itself broke here (IndexError in kit/reference.py, skill_about). It is not you, and not the church's data, so there is nothing to look for in the files.
The church has not been asked yet whether you may report such things. Ask once: churchkit report ask. After a yes: churchkit report fault
Then go on with what you were asked. Say in a sentence what does not work just now, and don't make up what the command would have said.
[exit 1]
```

## Run twice, or broken off

Safe. Only pages that differ are written, one after the other. One that broke off goes on at the next run.

## Exit codes

| Code | When |
| --- | --- |
| 0 | Written, or nothing to write |
| 1 | With `--check`: a page is out of date. Or the command fell over |

## Where it leaves the agent

It knows which files were written, and nothing else is to be done but save. Of the kit's own pages a church's agent has none to write: they came right with the version, and what it changed there is replaced
([What an update replaces](../what-an-update-replaces.md)). The command does not say so.

A provider that has something wrong in its `provider.toml` is passed over without a word (`reference.pages`); `churchkit check` says what is wrong with it.

## Who makes sure of what

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| Each page is what its source says, letter for letter (`reference.stale`) | Not to edit the pages by hand (a remark at the top of most) | That what the sources say is what the code does |
| `churchkit check` names the page of a church's own provider that is out of date (`kit/check.py`) | | In a church: the kit's own pages, which `churchkit check` does not compare |

## Goes with

`churchkit providers`, `churchkit tools`, `churchkit tasks`, [skills](skills.md).
