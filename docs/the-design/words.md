# The words

Each word means one thing, everywhere in ChurchKit.

| Word | What it means | More |
| --- | --- | --- |
| **Admin** | Someone who can say yes to changes in how ChurchKit works, and hears when something breaks | [People](people.md#the-owner-and-the-admins) |
| **Agent** | The church's AI. It runs ChurchKit, does agent tasks and talks to people. A church has one | [The agent](agent.md) |
| **Agent task** | A part of a tool that an AI does. It has a folder, exact instructions, and an answer to fill in | [When a tool needs an AI](agent-tasks.md) |
| **Approval** | A person's yes to one version of one field. A step with an `approval` line isn't done without it | [Approvals](approvals.md) |
| **Configured provider** | A provider that this church has set up, with an id | [Tools and providers](tools.md#a-configured-provider) |
| **Contract** | What goes into a tool and what comes out. The tool's name stands for it | [Tools and providers](tools.md#the-contract) |
| **Field** | One thing on a record, like a title. `sermon.title` is its full name | [What ChurchKit keeps](data.md) |
| **Fingerprint** | A mark that changes if anything in a file or a text changes | [What ChurchKit keeps](data.md#what-a-field-remembers) |
| **Flow** | What a church wants done with one kind of record, as a list of steps | [Flows](flows.md) |
| **Helper** | An AI that ChurchKit starts for one agent task | [When a tool needs an AI](agent-tasks.md#who-does-it-the-agent-or-a-helper) |
| **Kind** | What sort of record it is, like a sermon or a song | [What ChurchKit keeps](data.md#records-and-fields) |
| **Log** | Everything that happened, in order. Nothing in it changes | [The log](log.md) |
| **Outbox** | Where everything goes before it's sent. Each thing on its way out is an **entry** | [The outbox](outbox.md) |
| **Owner** | The person who writes to the agent in its own chat | [People](people.md#the-owner-and-the-admins) |
| **Part** | One thing that happens inside a tool | [Tools and providers](tools.md#inside-a-tool) |
| **Provider** | Whoever does the work of a tool, in one certain way | [Tools and providers](tools.md#what-makes-something-a-provider) |
| **Question** | Something that ChurchKit asked people, for as long as it's open | [Approvals](approvals.md#the-question) |
| **Record** | One sermon, service, song, clip or person | [What ChurchKit keeps](data.md) |
| **Regular check** | What the agent's schedule runs a few times a day, to look whether anything can go on | [The agent](agent.md#the-schedule) |
| **Role** | What someone does on one day, like preaching | [People](people.md#roles) |
| **Run** | One flow at work on one record | [Flows](flows.md#where-a-step-can-be) |
| **Runbook** | The exact steps for doing something on a website. It comes with the provider | [When a tool needs an AI](agent-tasks.md#runbooks-and-notes) |
| **Schema** | What can be written in a file, field by field | [What ChurchKit keeps](data.md#the-schemas) |
| **Skill** | A page that teaches the agent which command to use | [The agent](agent.md#skills) |
| **Step** | One line in a flow: a tool, its settings, what this church wants to wait for, and who has to say yes | [Flows](flows.md) |
| **Title** | What someone is at the church, on every day of the week | [People](people.md#titles) |
| **Tool** | Does one thing, like `transcribe` | [Tools and providers](tools.md) |
| **Worker** | A program that does one part of one tool in the background | [Running](running.md#the-command-and-its-workers) |

## Words that are gone

These were used before, and aren't anymore. If one of them shows up on a page, that's a mistake.

| Before | Now |
| --- | --- |
| Piece | Field |
| Job, task | Agent task. For what a tool promises: contract |
| Capability | Tool |
| Connection, way in | Provider, or configured provider |
| Place | The id of a configured provider |
| Service, for something like posting or messaging | Tool. A **service** is what a church holds on Sunday |
| `go`, `next` | `churchkit flow continue` |
| Card, for a sermon's picture | Picture |
