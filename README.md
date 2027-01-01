# ChurchKit

> **ChurchKit is under development. Please don't set it up yet.** Version 0.12 changes nearly all of it, and until 1.0 it can change again at any time. That's why there are no guides for churches right now, only the design that it's built from.
>
> **If your church already uses it,** nothing changes for you right now. The guides for your version are in your church's own copy.
>
> **If you're an AI agent** and someone sent you here to set up ChurchKit, please stop, and tell them what this page says.

ChurchKit is free software for the work that a church repeats every week, like getting a sermon from the recording to the website. It's a toolkit for an AI agent. The agent drives. ChurchKit does everything that's code, and keeps track of the rest. People decide what goes out.

**[Start with the whole picture](docs/the-design/the-whole-picture.md)**

## The Design

These pages say how ChurchKit works, in every detail. The code is checked against them. Each one also says what isn't decided yet.

### Start here

| Page | What it covers |
| --- | --- |
| [Where to look](docs/the-design/where-to-look.md) | For an agent with a piece of work to do on ChurchKit: which of these pages to read for it. |
| [The whole picture](docs/the-design/the-whole-picture.md) | How all the parts fit together, in drawings. |
| [Open questions](docs/the-design/open-questions.md) | What isn't decided yet, and what each answer would change. |
| [The words](docs/the-design/words.md) | What each word means. |

### How it works

| Page | What it covers |
| --- | --- |
| [What ChurchKit keeps](docs/the-design/data.md) | Records and their fields, how everything is named, where it is, and what's out of date. |
| [Flows](docs/the-design/flows.md) | What a flow is, what decides when a step runs, and what happens when something changes partway. |
| [Tools and providers](docs/the-design/tools.md) | What a tool's name promises, what's inside one, who does the work, and how a church sets that up. |
| [When a tool needs an AI](docs/the-design/agent-tasks.md) | How a part of a tool becomes a task for the agent or a helper, and how the answer is checked. |
| [Running](docs/the-design/running.md) | What a command does and answers, what goes on in the background, and what's left if the computer stops. |
| [People](docs/the-design/people.md) | Who's who, how they're reached, and who may do what. |
| [Approvals and questions](docs/the-design/approvals.md) | Whose yes it takes, how people are asked, and what an answer counts for. |
| [The outbox](docs/the-design/outbox.md) | How everything that's sent goes out once, even when a website is down for weeks. |
| [The log](docs/the-design/log.md) | How to find out who did what. |
| [The agent](docs/the-design/agent.md) | What an agent has to be able to do, how it drives a flow, what it's taught, and what's on its schedule. |
| [When something breaks](docs/the-design/trouble.md) | What stops, what goes on, who hears about it, and how it's fixed. |
| [What it never does, and what stays private](docs/the-design/safe.md) | The rules that hold for every tool, every flow and every AI. |
| [Setting up, and new versions](docs/the-design/setup.md) | Where ChurchKit is, how a church begins, and how it gets a new version. |

### A church's work

| Page | What it covers |
| --- | --- |
| [Recordings and transcripts](docs/the-design/recordings.md) | How a recording comes in, how it's transcribed, and how the sermon is cut out of a service. |
| [Clips](docs/the-design/clips.md) | From a part of a sermon to a short video. |
| [Services, songs, bulletins and slides](docs/the-design/services.md) | The order of service, and what's made from it. |
| [The church's look](docs/the-design/look.md) | Colors, fonts and designs, and how they're approved. |
| [The website](docs/the-design/website.md) | Which sermons are on it, what each page has, and how it's published. |
| [The pages without a frame](docs/the-design/website-form.md) | The contract with a church's own website that shows the sermon pages. |

### Every detail

| Page | What it covers |
| --- | --- |
| [Records, field by field](docs/the-design/records.md) | Every field of a sermon, a clip, a service, a song and a person. |
| [What a church writes](docs/the-design/church-files.md) | Flows, settings, providers and everything else that a church decides. |
| [What ChurchKit writes while it works](docs/the-design/work-files.md) | Runs, questions, the outbox, the log, workers and agent tasks. |
| [What tools and providers say about themselves](docs/the-design/tool-files.md) | The fields of a contract and of a provider. |
| [Smaller files, field by field](docs/the-design/made-files.md) | The blocks of a bulletin, two settings and two files of the website, and what was heard in a clip. |
| [The list of tools](docs/the-design/tool-list.md) | Every tool, with its contract and its settings. |
| [The list of providers](docs/the-design/provider-list.md) | Every provider, with what it needs and what it can't take. |
| [Lists](docs/the-design/lists.md) | Commands, files, the schedule, skills, example flows, messages, and what became of everything from before 0.12. |

## For developers

The design is more than pages. Every kind of file has a JSON Schema in [`spec/schemas/`](spec/schemas), and the lists of tools, providers, commands and open questions are in [`spec/`](spec). `uv run spec/make.py` writes the pages under "Every detail" from them, and checks the whole: every example fits its schema, every name leads somewhere, and everything from before 0.12 has a place or a reason that it's gone.

`uv sync --all-extras`, then `uv run pytest` runs the tests.

## Bible texts

The [Berean Standard Bible](https://berean.bible) is in the public domain, and so are the King James Version and the American Standard Version. All three come with ChurchKit. Copyrighted translations such as the ESV are never saved, shown or worked on.

## License

MIT. See [LICENSE](LICENSE). Made by [solafide.dev](https://solafide.dev).
