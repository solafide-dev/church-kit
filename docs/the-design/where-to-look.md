# Where to look

This table is for an agent that works on ChurchKit. Nobody reads all of The Design for one piece of work. Find yours on the left.

**Read the pages in the second column whole, and all of them,** because each one counts on the others. The third column is for looking up a name or a field. Something that's marked **Open** there isn't settled, and [the open questions](open-questions.md) say what's missing. If you've never seen The Design, begin with [the whole picture](the-whole-picture.md).

| If you work on | Read whole, together | Look up in | In `spec/` | Decisions on |
| --- | --- | --- | --- | --- |
| **A flow,** or how one runs | [Flows](flows.md), [Running](running.md), [Approvals](approvals.md), [The outbox](outbox.md) | [The list of tools](tool-list.md), for what each one needs and makes. [What a church writes](church-files.md), [Work files](work-files.md), [Data](data.md) | `schemas/`: `flow`, `run`, `flow-answer`. `tools.yaml`, `examples.yaml` | Flows, Asking, Schedule |
| **A message,** a question or a yes | [Approvals](approvals.md), [People](people.md), [Flows](flows.md) | [Lists](lists.md#messages), [Work files](work-files.md#question) | `messages.yaml`. `schemas/`: `question`, `asking` | Asking, People |
| **People,** roles and permissions | [People](people.md), [Approvals](approvals.md) | [Records](records.md#person), [Lists](lists.md#commands) | `schemas/`: `person`, `people-settings` | People, Limits |
| **Sending,** and being late | [The outbox](outbox.md), [Approvals](approvals.md), [Flows](flows.md) | [Work files](work-files.md#outbox-entry), [Tools](tools.md#tools-that-send) | `schemas/`: `outbox-entry`, `post` | Sending, Asking |
| **The agent,** a skill or the schedule | [The agent](agent.md), [Running](running.md), [Flows](flows.md), [Approvals](approvals.md) | [Lists](lists.md#skills), [What a church writes](church-files.md#the-schedule) | `skills.yaml`, `schedule.yaml`. `schemas/`: `agent`, `schedule`, `schedule-state` | Agent, Schedule |
| **A tool** | [Tools](tools.md), [Agent tasks](agent-tasks.md), [Running](running.md) | [The list of tools](tool-list.md), [Tool files](tool-files.md), [Data](data.md) | `tools.yaml`. `schemas/`: `contract`, `worker-step`, `agent-task` | Tools, Agent |
| **A provider** | [Tools](tools.md), [Agent tasks](agent-tasks.md), [The outbox](outbox.md) | [The list of providers](provider-list.md), [Tool files](tool-files.md#provider) | `providers/`. `schemas/`: `provider`, `configured-provider` | Tools, Sending, Limits |
| **A record,** a field, a schema or the log | [Data](data.md), [The log](log.md) | [Records](records.md), [Work files](work-files.md), [Small files](made-files.md) | `schemas/`, `pages.yaml`, `files.yaml` | Records, Files |
| **A command** | [Running](running.md), [People](people.md), [Approvals](approvals.md) | [Lists](lists.md#commands), [Data](data.md#names) | `commands.yaml`. `schemas/`: `flow-answer` | Commands, People |
| **Recordings** and transcripts | [Recordings](recordings.md), [Data](data.md) | [The list of tools](tool-list.md), [Records](records.md), [Running](running.md#what-stays-in-work) | `tools.yaml`. `schemas/`: `sermon`, `transcript` | Recordings, Records |
| **Clips** | [Clips](clips.md), [Flows](flows.md), [Approvals](approvals.md), [The outbox](outbox.md) | [The list of tools](tool-list.md#clips), [Records](records.md#clip) | `tools.yaml`. `schemas/`: `clip`, `heard` | Clips, Asking, Sending |
| **Services,** songs, bulletins, slides | [Services](services.md), [The look](look.md) | [Records](records.md), [Small files](made-files.md) | `schemas/`: `service`, `line`, `song`, `bulletin-block` | Services, Look |
| **The website,** or the look | [The website](website.md), [The look](look.md), [Without a frame](website-form.md) | [The outbox](outbox.md#before-anything-is-sent), [Small files](made-files.md), [The list of providers](provider-list.md) | `schemas/`: the ones that begin with `website-`, and `agreed` | Website, Look |
| **Setup,** or a new version | [Setup](setup.md), [The agent](agent.md) | [Tools](tools.md#setting-one-up), [Lists](lists.md#what-became-of-the-old-settings), [The list of providers](provider-list.md) | `moved.yaml`. `schemas/`: `church-settings`, `version-state` | Versions, Agent, Files |
| **Something that breaks,** or a report | [Trouble](trouble.md), [Running](running.md), [The outbox](outbox.md) | [Tools](tools.md#how-a-tool-can-end), [Lists](lists.md#messages) | `schemas/`: `fault`, `report`, `provider-state` | Versions, Tools |
| **What's private,** or what an AI may say | [Safe](safe.md), [The agent](agent.md) | [The log](log.md#whats-never-in-it), [Data](data.md#where-everything-is) | `schemas/`: `common` | Limits, Files |
| **The Design itself** | [The whole picture](the-whole-picture.md), [The words](words.md) | [Open questions](open-questions.md), and each page that says the same thing | `README.md`, `questions.yaml`, `make.py` | Writing, ChurchKit |

The last column has the topics that the maintainer's decisions are sorted by. They count more than a page. Nothing is decided here: if this table and a page don't agree, the page is right, and the table is corrected.
