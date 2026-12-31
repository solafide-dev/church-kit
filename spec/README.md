# What The Design is made from

[The Design](../docs/the-design/the-whole-picture.md) says how ChurchKit works. This folder has its schemas and lists, and the program that holds everything together.

| Here | What it is |
| --- | --- |
| `schemas/` | A JSON Schema for every kind of file. The descriptions in them are the text on the page "Every field" |
| `commands.yaml`, `messages.yaml`, `permissions.yaml`, `tools.yaml`, `providers.yaml`, `skills.yaml`, `schedule.yaml`, `files.yaml` | The lists |
| `pages.yaml` | Every page that there will be, and how many words the core may have |
| `examples.yaml` | What is set up at the churches in the examples |
| `decisions.yaml` | The numbers of the makers' decisions. `make.py` writes it |
| `play.py` | Plays each flow on a page through by the contracts of its tools, and says what's wrong with it. It runs no tool. `make.py` uses it too |
| `make.py` | Writes the pages "Every field" and "Lists", and checks the whole |
| `before/` | How it was until it was written anew. It's only there to look things up, and nothing uses it |

```text
uv run spec/make.py           write the two pages, then check
uv run spec/make.py --check   check only
uv run spec/play.py           show how each flow plays through, step by step
```

## Every rule says where it comes from

Nothing is in The Design because it seemed sensible. Every rule names the decision that it goes back to, and `make.py` refuses one that doesn't.

- **On a page,** the mark stands at the end of a paragraph, a list item or a table row: `<!-- d124 -->`. `d` is a decision on ChurchKit, `root-d` one on all the projects.
- **If no decision says it, but something that was decided doesn't work without it:** `<!-- d124 needs: one sentence on why -->`. `make.py` lists these each time.
- **What only tells an example** has `<!-- example -->`.
- **A block of code** has the schema that it fits on the line above: `<!-- fits: flow -->`.
- **In a schema** it's `x-from` and `x-needs`, and in a list `from` and `needs`.

A gap that no decision fills isn't filled here. It's written down on the task, and the maintainer is asked.
