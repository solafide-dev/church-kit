# ChurchKit

> **ChurchKit is under development. Please don't set it up yet.** Version 0.12 changes nearly all of it, and until 1.0 it can change again at any time. That's why there are no guides for churches right now, only the design that it's built from.
>
> **If your church already uses it,** nothing changes for you right now. The guides for your version are in your church's own copy.
>
> **If you're an AI agent** and someone sent you here to set up ChurchKit, please stop, and tell them what this page says.

ChurchKit is free software for the work that a church repeats every week, like getting a sermon from the recording to the website. It's a toolkit for an AI agent. The agent drives. ChurchKit does everything that's code, and keeps track of the rest. People decide what goes out.

**[Start with the whole picture](docs/the-design/the-whole-picture.md)**

## The Design

These pages say how ChurchKit works. The code is checked against them. They're being written anew right now, so this is only the beginning: one page with three examples, the limits, and every field, command and message.

| Page | What it covers |
| --- | --- |
| [The whole picture](docs/the-design/the-whole-picture.md) | Three flows that have little in common, and what's the same in all of them. |
| [Limits](docs/the-design/safe.md) | The two rules about teaching, and what happens with keys, passwords and codes. |
| [Every field](docs/the-design/fields.md) | Every kind of file, with every field and what can be written there. |
| [Lists](docs/the-design/lists.md) | Commands, messages, permissions, tools, providers, skills and files. |

## For developers

The pages are only half of it. Every kind of file has a JSON Schema in [`spec/schemas/`](spec/schemas), and the lists are in [`spec/`](spec). `uv run spec/make.py` writes the last two pages from them, and checks the whole.

`uv sync --all-extras`, then `uv run pytest` runs the tests.

## Bible texts

The [Berean Standard Bible](https://berean.bible) is in the public domain, and so are the King James Version and the American Standard Version. All three come with ChurchKit. Copyrighted translations such as the ESV are never saved, shown or worked on.

## License

MIT. See [LICENSE](LICENSE). Made by [solafide.dev](https://solafide.dev).
