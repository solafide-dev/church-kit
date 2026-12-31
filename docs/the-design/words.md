# The words

Each word means one thing, everywhere in ChurchKit.

**Decided on this page:** agent, agent task, configured provider, contract, field, flow, helper, log, outbox, permission, provider, record, role, step and tool. The rest follows from them. The one that's new and still open is "part".

> **Open:** [Which tools are there, and what are they called?](open-questions.md#tool-names)

| Word | What it means | More |
| --- | --- | --- |
| **Account** | Which channel, page, mailbox or folder a configured provider belongs to, by its name | [Tools and providers](tools.md#a-configured-provider) |
| **Admin** | Someone with the role `admin`. They have every permission, and hear when something breaks | [People](people.md#the-owner-and-the-admins) |
| **Agent** | The church's AI. It drives the flows, does agent tasks and talks to people. A church has one | [The agent](agent.md) |
| **Agent task** | A part of a tool that an AI does. It has a folder, exact instructions, and an answer to fill in | [When a tool needs an AI](agent-tasks.md) |
| **Approval** | A person's yes to one version of one field. A step with an `approval` line isn't done without it | [Approvals](approvals.md) |
| **Configured provider** | A provider that this church has set up, with an id | [Tools and providers](tools.md#a-configured-provider) |
| **Contract** | What goes into a tool and what comes out. The tool's name stands for it | [Tools and providers](tools.md#the-contract) |
| **Entry** | One thing in the outbox | [The outbox](outbox.md) |
| **Field** | One thing on a record, like a title. `sermon.title` is its full name | [What ChurchKit keeps](data.md) |
| **Fingerprint** | A mark that changes if anything in a file or a text changes | [What ChurchKit keeps](data.md#what-a-field-remembers) |
| **Flow** | What a church wants done with one kind of record, as a list of steps | [Flows](flows.md) |
| **Helper** | An AI that ChurchKit starts for one agent task: a new session of the agent itself, or an outside one | [When a tool needs an AI](agent-tasks.md#who-does-it-the-agent-or-a-helper) |
| **Ingest** | Bringing in a recording from somewhere, and finding the sermon that it belongs to | [Recordings](recordings.md#how-a-recording-comes-in) |
| **Kind** | What sort of record it is, like a sermon or a song | [What ChurchKit keeps](data.md#records-and-fields) |
| **Look each morning** | What the agent does every day at nine: it goes through everything that's open. It finds what got stuck or was forgotten | [The agent](agent.md#the-look-each-morning) |
| **Log** | Everything that happened, in order. Nothing in it changes | [The log](log.md) |
| **Makers** | The people who make ChurchKit. In the log, `makers` is a change that came from them | [When something breaks](trouble.md#when-churchkit-is-wrong) |
| **Message** | What one person is asked or told. Each one has an id | [Approvals](approvals.md#how-a-message-goes-out) |
| **Outbox** | Where everything goes before it's sent | [The outbox](outbox.md) |
| **Owner** | The person who writes to the agent in its own chat | [People](people.md#the-owner-and-the-admins) |
| **Part** | One thing that happens inside a tool | [Tools and providers](tools.md#inside-a-tool) |
| **Permission** | Something that a person can be allowed to do, like `run-flow`. It comes with a role, or one person has it | [People](people.md#permissions) |
| **Provider** | Whoever does the work of a tool, in one certain way | [Tools and providers](tools.md#what-makes-something-a-provider) |
| **Question** | Something that ChurchKit asked people. Each of them gets a message | [Approvals](approvals.md#the-question) |
| **Record** | One sermon, service, song, clip or person | [What ChurchKit keeps](data.md) |
| **Prompt** | What the agent is told when a task on its schedule starts it | [The agent](agent.md#the-schedule) |
| **Quiet hours** | When ChurchKit writes to nobody | [Approvals](approvals.md#when-nobody-answers) |
| **Reminder** | A task that the agent puts on its own schedule when it stops waiting for something. Also, a message to someone who hasn't answered | [Running](running.md#waiting) |
| **Role** | What someone is at the church or takes care of, like elder. A flow can ask everyone who has it, and it can bring permissions | [People](people.md#roles) |
| **Run** | One flow at work on one record. It has an id, like `7c31`. It's short: a day or two, and not weeks | [Flows](flows.md#where-a-step-can-be) |
| **Runbook** | The exact steps for doing something on a website. It comes with the provider | [When a tool needs an AI](agent-tasks.md#runbooks-and-notes) |
| **Schema** | What can be written in a file, field by field | [What ChurchKit keeps](data.md#the-schemas) |
| **Skill** | A page that teaches the agent which command to use | [The agent](agent.md#skills) |
| **Step** | One line in a flow: a tool, its settings, what this church wants to wait for, and who has to say yes | [Flows](flows.md) |
| **Test** | The first thing that a tool of a provider posts. The church looks at it before any other goes out | [Tools and providers](tools.md#the-test) |
| **There** | A field is there if it's filled in, fits its schema, has every yes that it needs, and isn't out of date | [What ChurchKit keeps](data.md#when-a-field-is-there) |
| **Tool** | Does one thing, like `transcribe` | [Tools and providers](tools.md) |
| **Worker** | A program that does one part of one tool in the background | [Running](running.md#the-agent-the-commands-and-the-workers) |

## Words that are gone

These were used before, and aren't anymore. If one of them shows up on a page, that's a mistake.

| Before | Now |
| --- | --- |
| Piece | Field |
| Job, task | Agent task. For what a tool promises: contract |
| Capability | Tool |
| Connection, way in | Provider, or configured provider. Only something that the agent's own app is connected to, like its mailbox, is still called a connection |
| Place | The id of a configured provider |
| Service, for something like posting or messaging | Tool. A **service** is what a church holds on Sunday |
| `go`, `next` | `churchkit flow status` and `churchkit flow do` |
| Title, for what someone is at the church | Role. A **title** is what a sermon or a song is called |
| Card, for a sermon's picture | Picture. The tool `make-card` is `make-picture` |
