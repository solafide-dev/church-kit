# What The Design is made from

[The Design](../docs/the-design/the-whole-picture.md) says how ChurchKit works. Part of it is written by hand, in `docs/the-design/`. The pages under "Every detail" and the open questions are made from the files in this folder.

| Here | What it is |
| --- | --- |
| `schemas/` | A JSON Schema for every kind of file and every record. The descriptions in them are the text on the pages |
| `tools.yaml` | Every tool, with its contract |
| `providers/` | Every provider |
| `questions.yaml` | What isn't decided yet, with what was decided before that touches it. `talk: true` is for a question that has to be talked over. For the others, the maintainer's yes is enough |
| `commands.yaml` | Every command, with what a person has to have for it. `make.py` holds every command that's written anywhere to this list |
| `files.yaml`, `schedule.yaml`, `skills.yaml`, `examples.yaml`, `messages.yaml` | The lists |
| `moved.yaml` | What became of the settings, the files, the keys of a flow and the fields of before 0.12 |
| `pages.yaml` | Which schema is shown on which page |
| `make.py` | Writes the pages, and checks the whole |

```text
uv run spec/make.py           write the pages, then check
uv run spec/make.py --check   check only
```

It fails if an example doesn't fit its schema, if a name on a page leads nowhere, if a command that's written somewhere isn't on the list or has a flag that it doesn't have, if a flow on a page couldn't run, if a question is on no page, or if something from before 0.12 has neither a place nor a reason that it's gone. `tests/test_docs.py` runs it.

## Words in the schemas that are our own

JSON Schema lets a schema have more words than it knows. These are ours:

| Word | What it says |
| --- | --- |
| `x-write` | What can be written there, for a person |
| `x-refers-to` | What kind of thing a name points to: a tool, a field, a role, a permission, a person, a record, a step |
| `x-key` | For a table: what stands on the left |
| `x-status` | `decided`, `partly`, `today` (carried over from before 0.12), `in-development` (not the core: it's gone over when its turn comes), or `proposed` |
| `x-explained` | With `partly`: the page that says which parts are decided |
| `x-given` | `churchkit` if only ChurchKit writes this field, and a person can't give it |
| `x-open` | The questions that this depends on |
| `x-kept` | Where the file is, or where the field is |
| `x-writer` | Who writes the file |
| `x-format` | `yaml`, `json` or `jsonl` |
| `x-also` | What else is checked, that a schema can't say |
| `x-is-schema` | The values are JSON Schemas themselves |

## How it's kept

1. **A decision comes first.** Something that isn't decided is a question in `questions.yaml`, and the page that depends on it has a mark. Each page that explains how something works begins with what's decided on it. Everything else there is a proposal, and it comes to the maintainer before it's built.
2. **When a question is settled,** it's taken off the list, and what was decided goes into the list at the top of its page. The pages, schemas and lists that it touches are changed in the same piece of work, and `make.py` runs.
3. **Code is checked against The Design.** Whoever checks a piece of work reads the pages that it's about. If the code has to be different, The Design is changed first, with the maintainer's word.
4. **Whatever a page names is defined on a page.** A new name for something is added to `docs/the-design/words.md`.
