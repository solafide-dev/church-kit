<!-- Made by spec/make.py. Change what it's made from in spec/, and not this page. -->

# Lists

The commands, the files, the schedule, the skills, the example flows and the messages, what became of everything from before 0.12, and the small shapes that are used everywhere.

> **Proposed.** All of these lists are a first draft.

## Commands

> **Open:** [What are the commands called?](open-questions.md#commands)

Each one is typed after `churchkit`. `--help` after any of them says more. [Those about a flow](running.md#what-a-command-answers) answer with JSON, and with `--plain` in plain text. The others print something to be read, and with `--json` the data. Every command also takes `--church FOLDER`, to work with another church's folder, like a copy to try something on.

### Flows

| Command | What it does | Before 0.12 |
| --- | --- | --- |
| `flow start FLOW [RECORD] [--FIELD VALUE] [--by PERSON]` | Starts a flow. It begins the record if there isn't one, with the fields that are given. If the record is on that flow already, it says where it stands, and if that was over, it goes on from there. The record can be given by its date, its title or the first characters of its id. If too many runs of that flow are going on, it waits until there's room, or [the oldest one ends](flows.md#how-many-copies-and-for-how-long). With `--replace`, the oldest one always ends. `--by` says who asked for it. | `start`, `run`, `join` |
| `flow status [FLOW RECORD or CODE]` | Says where a flow stands, and what can be done now. Without a name, it's everything that's open. With the code of a worker or an agent task, it's that one, and with `--log` what the worker printed. | `next`, `go`, `map` |
| `flow do FLOW RECORD STEP` | Opens what the agent has to do for a step, and hands it over: an agent task, or messages to send | `do` |
| `flow answer CODE` | Hands in an agent task. If something doesn't fit, it says what, and the task stays open. | `do` |
| `flow wait [FLOW RECORD or CODE]` | Answers as soon as there's something for the agent, or when it's over. It never takes longer than `waits` in `config/agent.yaml`. | New |
| `flow show FLOW [RECORD] [--changed]` | Shows a flow as a table and a picture. With a record, it draws where that one stands. With `--changed`, it shows what a change would do. | `map`, `flows` |
| `flow list` | Lists the church's flows: when each one starts, when it last ran, and what's on it | `flows` |
| `flow again FLOW RECORD STEP [--by PERSON] [--note WORDS]` | Does a step over. The note says what should be different, in that person's own words. Without `--by`, it's the owner. | `do` |
| `flow stop FLOW RECORD` | Takes a record off a flow, and takes what it still has in the outbox out of it | `leave` |
| `flow rename FLOW NAME` | Gives a flow another name. Everything that's on it moves along. | New |
| `flow put-away FLOW` | Moves a flow that nobody needs to `flows/put-away/`. `flow bring-back` takes it out again. | `flows` |

### The church's data

| Command | What it does | Before 0.12 |
| --- | --- | --- |
| `new KIND --FIELD VALUE` | Begins a record, like next week's sermon. Like `set`, it shows it first. | `start` |
| `set RECORD FIELD VALUE [--by PERSON --message ID] [--note WORDS]` | Saves what a person said. It first [shows what would change](approvals.md#what-comes-in-without-being-asked), and does it after the yes. Without `--by`, that's the owner. For anyone else, `--message` names the message it was in. If the words are the agent's, even if it only improved someone's, it's `--by agent`. A file is given as a path. Part of a field has its name after a dot, like `lines.4.title`. | `set` |
| `unset RECORD FIELD` | Takes a field off, so that a step can make it. Like `set`, it shows it first. | `unset` |
| `show RECORD [FIELD]` | Shows a record: every field, who gave it, who said yes, and where it was posted | `show` |
| `find KIND [WORDS] [--FIELD VALUE]` | Looks for records. `--missing FIELD` finds those that lack one, and `--made-before VERSION` those that an older ChurchKit made. | `find`, `songs`, `clips` |
| `log [RECORD, FIELD or PERSON] [--since DAY]` | Shows what happened | `show` |
| `note RECORD WORDS` | Adds a note to the log | `note` |
| `field list [KIND]` | Lists every field, with what can be written in it | `pieces` |
| `transcript correct RECORD --from WORDS --to WORDS` | Corrects a word in a transcript, and in the clips from it. Like `set`, it shows it first. `transcript check` looks for gaps, `transcript put-back RECORD TIME` brings back a line that was left out, `transcript again` makes a new one, and `transcript try --hint WORD` shows whether a hint helps. | `transcripts` |
| `service save-order RECORD NAME` | Keeps an order of service for others to begin from | `save-order` |
| `service serving DAY ROLE NAME` | Writes down who does something on a day | `serving` |
| `song same ID ID` | Says that two songs are the same, and puts them together. The first one stays, and gets what only the other one had. If their words differ, it asks whose count. `song different` says that they aren't the same. | `songs` |
| `topic rename OLD NEW` | Gives a topic another name, on the list and in every sermon that has it. Like `set`, it shows it first. | New |

### Tools and providers

| Command | What it does | Before 0.12 |
| --- | --- | --- |
| `use PROVIDER.TOOL [RECORD] [--SETTING VALUE] [--by PERSON --message ID]` | Uses one tool, outside a flow. If it changes something, it first shows what, and does it after the yes. `--by` and `--message` are the same as with `set`. | `use`, `make`, `send` |
| `tool list` | Lists every tool | `tools`, `tasks` |
| `tool show NAME [--task]` | Shows a tool: its contract, and every setting with where it comes from. With `--task`, what the agent is asked. | `tool`, `tasks` |
| `provider list` | Lists every provider: those that are set up, and those that would work here | `providers` |
| `provider show ID` | Shows one, and everything that names it | `provider`, `place` |
| `provider add PROVIDER ID` | Sets one up, step by step | `provider` |
| `provider check [ID]` | Checks one, or all that are due | `provider` |
| `provider off ID` | Turns one off. `provider on` turns it on again. | `place` |
| `outbox show [CODE]` | Shows what's waiting to be sent, and why | New |
| `outbox send [CODE] [--test]` | Sends what can be sent now. What code or a helper can send goes out in the background. For the rest, it hands over the messages, or opens one agent task. With a code, it's that one, also if it failed and is fixed now. With `--test`, it's the first one of a new provider. | New |
| `outbox sent CODE [--failed WHY]` | Says that the agent has sent a message, or that it couldn't | New |
| `outbox drop CODE` | Takes something out before it goes | New |

### People

| Command | What it does | Before 0.12 |
| --- | --- | --- |
| `people [--asked]` | Shows who's who. With `--asked`, who's asked what. | `people`, `who`, `map` |
| `people add NAME` | Writes someone down. `people change`, `people remove` and `people hello` do what they say. | `people` |
| `people admin NAME --instead-of NAME --why WORDS` | Makes someone an admin when the only one is gone | `people` |
| `people import FILE` | Brings in a list of people from a table | `people` |
| `people find WORDS` | Looks someone up in the list that the church keeps somewhere else, and keeps nothing of it | `people` |
| `may ACTION --by PERSON [--from ADDRESS]` | Says whether someone may do or ask for something. For a request that came in a message, `--from` is the address it came from. | `may`, `requests` |
| `question list [--for PERSON]` | Lists what's open, and who's asked | `asked` |
| `question ask CODE` | Hands over the messages that ask people. The agent sends them. If a program can send one, it's sent by itself. | New |
| `question sent CODE --to PERSON [--message ID] [--failed WHY]` | Says that the agent has asked someone. `--message` is the id that the message has there, if there is one. With `--failed`, it couldn't be sent, and ChurchKit takes the next way to reach them. | New |
| `question answer CODE --by PERSON --means MEANS --words WORDS` | Hands in an answer. `--means` is one of `yes`, `no`, `change`, `found`, `now`, `stop` and `unclear`. After a yes to something that was asked for, it's done. If the question asked for something, like a title, each thing has a place of its own: `--title "The Good Shepherd"`. If the answer is only about one of several things, `--about` says which, and `--chose` which one they took. After a no, `--override` decides it, by someone who may. For something that didn't come from the owner in the chat, `--message` names the message it was in. | `answer`, `pass` |
| `ask WHO WORDS` | Asks someone what they think. It's never a yes to anything. | `ask` |
| `tell WHO WORDS` | Sends someone a message, in the way they're reached | `tell` |
| `change list` | Lists changes to flows, settings, people and `custom/` that wait for a yes. `change show` has the details. | `agree` |

### ChurchKit itself

| Command | What it does | Before 0.12 |
| --- | --- | --- |
| `schedule show` | Lists everything that should be on the agent's schedule: when, and with which words. It says first what's new or has changed, and what didn't start. | New |
| `schedule set-up [NAME]` | Says that the agent has it on its schedule now, one task or all of them | New |
| `schedule started NAME` | Says that a task on the schedule has started. That's how ChurchKit notices one that didn't. If it's more than 20 hours late, it refuses, and says what to ask the owner. | New |
| `check` | Reads everything, says what's wrong, and changes nothing | `check`, `checks` |
| `save [WORDS]` | Saves to the church's repository now | `save` |
| `get` | Brings in what was saved from another computer, and says what's new since this agent last worked here | `pull` |
| `look PART` | The church's look: `look status`, `look show`, `look begin` for a design to start from, `look add` for a font or a picture with its license, `look approve`, `look remember` | `design` |
| `setup` | Says what's next in the setup. Its parts can be run by themselves: `setup skills`, `setup fetch`, `setup website`, `setup copy`, `setup send-from-here`. | `setup`, `skills`, `fetch` |
| `update [--to VERSION]` | Gets a new version, and moves the data if it has to. `update show` says what's new, and `update done` that the agent has done its part. | `update`, `version`, `migrate` |
| `report KIND [WORDS]` | Tells the people who make ChurchKit about something. `report look WORDS` searches what others wrote, and `report remove CODE` takes a report down again. | `report` |

### What became of the others

| Before 0.12 | Why it's gone |
| --- | --- |
| `build` | What `make-website` was called before 0.8 |
| `remind` | A reminder is a step with `churchkit.notify`, in a flow for services. |
| `plan` | Nobody has to work out the order of the steps anymore. The agent writes the list. |
| `edges` | Showing the words at each end is part of the question about a cut. |
| `reference` | It writes pages for the people who make ChurchKit. It isn't for churches. |

## Files

Everything that isn't ChurchKit's own. [What ChurchKit keeps](data.md#where-everything-is) says which folders are saved to the church's repository.

### What a church writes

| File | What it is | Its fields |
| --- | --- | --- |
| `flows/<name>.yaml` | A flow | [Flow](church-files.md#flow) |
| `flows/put-away/<name>.yaml` | A flow that nobody needs anymore | [Flow](church-files.md#flow) |
| `config/schedule.yaml` | What the agent should have on its own schedule, and what it's told each time | [The schedule](church-files.md#the-schedule) |
| `config/church.yaml` | The church's settings | [The church's settings](church-files.md#the-churchs-settings) |
| `config/people.yaml` | Its titles, and where its own list of people is | [Titles](church-files.md#titles) |
| `config/who-may.yaml` | Who may do what | [Who may do what](church-files.md#who-may-do-what) |
| `config/agent.yaml` | Its agent, and what it can do | [The agent](church-files.md#the-agent) |
| `config/providers/<id>.yaml` | One configured provider | [Configured provider](church-files.md#configured-provider) |
| `custom/providers/<name>/provider.yaml` | A provider of its own. Next to it are a runbook or a Python file for each tool, and `set-up.md` if setting it up is long | [Provider](tool-files.md#provider) |
| `custom/runbooks/<provider>/<tool>.md` | The whole text of an agent task in the church's own words. It takes the place of ChurchKit's. If the agent only does one part of the tool, it's `<tool>.<part>.md` |  |
| `custom/kinds/<name>.yaml` | A kind of record of its own | [A kind of record of the church's own](church-files.md#a-kind-of-record-of-the-churchs-own) |
| `custom/fields/<name>.yaml` | One more field on a kind that ChurchKit has | [A field of the church's own](church-files.md#a-field-of-the-churchs-own) |
| `custom/rules/<name>.yaml` | A rule of its own | [A rule of the church's own](church-files.md#a-rule-of-the-churchs-own) |
| `custom/rules/<name>.py` | A rule that the fields of a rule can't say: a function `check(record)` that returns what's wrong, one sentence for each thing |  |
| `custom/skills/<name>/SKILL.md` | A skill of its own |  |
| `custom/blocks/<name>.typ` | A block of its own for the bulletin |  |
| `design/` | Its look: colors, fonts, the logo, designs, and what the agent wrote down about its style |  |
| `resources/<provider>/notes.md` | The agent's notes about how a website works |  |
| `resources/<provider>/` | Files that a provider's settings point to, like this week's news for the bulletin |  |
| `agent/notes.md` | What the agent has to know about this church and what fits nowhere else |  |
| `agent/for-the-church.md` | A short page for the people at the church: what happens each week, and what they do |  |
| `data/topics.json` | Its list of topics. A new church begins with ChurchKit's own list, 53 topics in 7 groups | [The church's topics](records.md#the-churchs-topics) |
| `.env` | Its keys, on this computer only |  |

### Records

| File | What it is | Its fields |
| --- | --- | --- |
| `data/sermons/<id>.json` | A sermon | [Sermon](records.md#sermon) |
| `data/transcripts/<id>.json` | Its transcript, one sentence on each line | [Transcript](records.md#transcript) |
| `data/pictures/<id>.jpg` | Its picture, 400 KB at most |  |
| `data/services/<id>.json` | A service | [Order of service](records.md#order-of-service) |
| `data/saved-orders/<id>.json` | An order that others are begun from | [Saved order](records.md#saved-order) |
| `data/songs/<id>.json` | A song | [Song](records.md#song) |
| `data/clips/<id>.json` | A clip | [Clip](records.md#clip) |
| `data/people/<id>.json` | A person | [Person](records.md#person) |
| `data/church.json` | The church as a whole | [The church as a record](records.md#the-church-as-a-record) |
| `data/own/<kind>/<id>.json` | A record of a kind of the church's own |  |

### What ChurchKit writes while it works

| File | What it is | Its fields |
| --- | --- | --- |
| `data/runs/<flow>/<record id>.json` | One flow at work on one record | [Run](work-files.md#run) |
| `data/questions/<code>.json` | A question, until what it's about has gone out | [Question](work-files.md#question) |
| `data/outbox/<code>.json` | Something on its way out | [Outbox entry](work-files.md#outbox-entry) |
| `data/log/<year>-<month>/<computer>.jsonl` | The log, one line for each thing that happened | [Log line](work-files.md#log-line) |
| `data/versions/<kind>/<id>/<field>/` | Older versions of words and pictures, like `picture/1.jpg`, and what each one was drawn from, like `picture/2/card.typ`. Also what people are choosing from right now |  |
| `data/providers/<computer>/<id>.json` | How a provider is doing on one computer | [How a provider is doing](work-files.md#how-a-provider-is-doing) |
| `data/agreed/<kind>/<id>.json` | A flow, a setting, a person, a design or something in `custom/`, as someone said yes to it | [What was agreed](work-files.md#what-was-agreed) |
| `data/agreed/custom/` | The files in `custom/` as they were when someone said yes to them. These are the ones that run |  |
| `data/schedule.json` | When everything on the schedule last ran | [What's known about the schedule](work-files.md#whats-known-about-the-schedule) |
| `data/computers.json` | Which computers there are, and which one sends | [Computers](work-files.md#computers) |
| `data/churchkit.json` | Which form the data is in, and what the agent has caught up with | [What this church has taken in](work-files.md#what-this-church-has-taken-in) |
| `data/reports/<code>.json` | A report to the people who make ChurchKit | [Report](work-files.md#report) |

### Only on this computer

| File | What it is | Its fields |
| --- | --- | --- |
| `work/<kind>/<id>/` | A record's big files: recording, video, subtitles. And when each word was said |  |
| `work/workers/<code>/step.json` | What a worker has to do | [Worker: what to do](work-files.md#worker-what-to-do) |
| `work/workers/<code>/status.json` | What it's doing | [Worker: status](work-files.md#worker-status) |
| `work/workers/<code>/result.json` | What came out | [Worker: result](work-files.md#worker-result) |
| `work/workers/<code>/files/` | The files that it made |  |
| `work/workers/<code>/log.txt` | Everything it printed |  |
| `work/agent-tasks/<code>/task.md` | What the agent has to do |  |
| `work/agent-tasks/<code>/answer.json` | Its answer | [Agent task: answer](work-files.md#agent-task-answer) |
| `work/agent-tasks/<code>/files/` | The files that it made or downloaded |  |
| `work/agent-tasks/<code>/status.json` | Where the task stands | [Agent task: status](work-files.md#agent-task-status) |
| `work/faults/<id>.json` | A bug in ChurchKit | [A bug that happened](work-files.md#a-bug-that-happened) |
| `work/locks/` | Locks, so that two commands don't get in each other's way |  |
| `private/<kind>/<id>.json` | A record of a kind that the church keeps only here. Its runs, its questions and its outbox are in `private/` too. It's the only copy, so ChurchKit never cleans it up |  |
| `~/.churchkit/computer.json` | Which computer this is. It's outside the church's folder | [This computer](work-files.md#this-computer) |

## The schedule

> **Open:** [What has to be on the schedule: one look a day, or a check for each thing?](open-questions.md#schedule-list)

What has to run regularly, whatever flows a church has. [The agent](agent.md#the-schedule) explains it.

| Name | Cron | What the agent is told | What it's for |
| --- | --- | --- | --- |
| `every-morning` | `0 9 * * *` | Look after everything that ChurchKit has open, until there's nothing left that you can do now. Use the skill churchkit-flows. | Finds what got stuck or was forgotten: a flow that nobody went on with, a question without an answer, something in the outbox, a reply in the mailbox, a sign-in that has to be checked, a save that didn't work, a new version |

## Skills

> **Open:** [Which skills are there exactly, and what does each one say?](open-questions.md#skills)

The names have `churchkit-` in front of them where the agent sees them, so that they don't get mixed up with skills of its own.

| Skill | When the agent uses it | Its commands |
| --- | --- | --- |
| `flows` | A flow has to run, one that the agent is responsible for is still open, or someone answers something that ChurchKit asked. [It's written out](agent.md#the-skill-for-flows) | `flow start`, `flow status`, `flow do`, `flow answer`, `flow wait`, `flow again`, `flow stop`, `question ask`, `question sent`, `question answer` |
| `writing-flows` | Someone wants something done every week, or done differently. First, it has the agent read what each tool needs and makes, and notice if the same piece of information can come from two steps. It asks who should approve what people will see, and what a step should wait for | `flow list`, `flow show`, `flow rename`, `flow put-away`, `tool list`, `tool show`, `change list` |
| `correcting` | Someone gives something, or says that a title, a name or a post is wrong. It shows what it is now and what it would be, and waits for a yes | `new`, `set`, `unset`, `transcript correct`, `topic rename`, `use` |
| `scheduling` | A command says that something has to go on the schedule, or someone asks whether everything is on it. It uses the agent's own scheduled tasks, the ones that repeat and the ones that run once | `schedule show`, `schedule set-up`, `schedule started` |
| `ingesting` | Someone hands over a recording, or old ones should be brought in. ChurchKit goes through a folder by itself. The agent only gets the ones that need an answer | `use`, `tool show`, `provider list`, `question answer` |
| `finding` | "When did we last preach on Romans?" "Who approved that?" | `find`, `show`, `log`, `note` |
| `using-tools` | Someone wants one thing done, like one clip or this week's bulletin. What there is to know about each tool is in the tool itself | `use`, `tool list`, `tool show` |
| `outbox` | Something hasn't gone out, or shouldn't | `outbox show`, `outbox send`, `outbox sent`, `outbox drop` |
| `providers` | A website, a mailbox or a key has to be connected, or has stopped working | `provider list`, `provider add`, `provider check`, `provider off` |
| `questions` | Someone should be asked or told something, or a message has come in | `question list`, `question answer`, `ask`, `tell`, `use` |
| `people` | Someone new, a new address, a title, or "Can Ruth ask for that?" | `people`, `people add`, `may`, `change list` |
| `look` | How something looks | `look` |
| `building` | The church needs something that ChurchKit doesn't have, or asks what else it can do. It looks first at what others have shared | `report`, `tool show`, `check` |
| `trouble` | Something failed | `flow status`, `provider check`, `check`, `report` |
| `setup` | ChurchKit is new here, or this agent is | `setup`, `check`, `provider add` |
| `updates` | There's a new version | `update`, `change list`, `check` |
| `voice` | Someone asks for a sermon, a prayer or advice, or a sermon seems to leave the creeds | None |

### Where the old skills went

| Before 0.12 | What it said is now in |
| --- | --- |
| `church-sermon` | `flows`, `questions` and `outbox` |
| `church-flows` | `writing-flows` |
| `church-reminders` | `writing-flows`. A reminder is a flow with one step |
| `church-corrections` | `correcting` |
| `church-people` | `people` |
| `church-connections` | `providers` |
| `church-search` | `finding` |
| `church-old-sermons` | `flows` for the commands, and an example flow for an archive |
| `church-clips` | `using-tools`. What makes a good clip is in the tools `find-clips` and `make-clip` |
| `church-service` | `using-tools`, `correcting`, and the tools for services |
| `church-bulletin` | `using-tools`, and the tools `make-bulletin` and `make-slides` |
| `church-songs` | `finding`, `correcting`, and the tools for songs |
| `church-look` | `look` |
| `church-website` | `correcting` for a page, `using-tools` to publish, and `setup` for its address |
| `church-build` | `building` |
| `church-ideas` | `building` |
| `church-report` | `trouble` |
| `church-voice` | `voice`. Its first line is at the top of every other skill, too |
| `church-setup` | `setup` |
| `church-update` | `updates` |

## Example flows

> **Open:** [Which example flows come along?](open-questions.md#examples)

These come with ChurchKit's program. A church's own flow is begun from the closest one.

| Example | Works on | What it's for | Before 0.12 |
| --- | --- | --- | --- |
| `sunday` | `sermon` | This week's sermon: from the recording in a folder to the picture, the posts and the website | `weekly`, `sunday`, `from-drive` |
| `from-a-file` | `sermon` | One recording that someone hands over, with nothing else known about it | `from-a-file` |
| `live-stream` | `sermon` | The whole service was streamed. The sermon is found in it, cut out and posted by itself, and the stream is hidden | `live-stream` |
| `ask-for-title` | `sermon` | On Saturday evening, it asks for the title and the passage if they aren't there yet | New |
| `new-episodes` | `church` | Every morning, it brings in what's new on the church's podcast | New |
| `podcast` | `sermon` | For each sermon that came from the podcast: a transcript, a summary and a page, and it can go to YouTube too | `website`, `podcast-to-video` |
| `archive` | `sermon` | A folder of old recordings, a few at a time | `archive` |
| `fill-gaps` | `sermon` | Sermons that are here already, and lack a transcript, a summary or a picture | `fill-gaps` |
| `clips` | `clip` | From a part of a sermon to a short video on three websites | New |
| `service` | `service` | The order of service, a bulletin, slides, and a reminder for everyone who serves | `service` |
| `songs` | `church` | The church's songs, brought in from where they're kept | `songs` |
| `new-look` | `church` | The whole website made again, after the church's look changed | New |

## Messages

> **Open:** [What exactly does each message say?](open-questions.md#messages)

The words of everything that ChurchKit writes to people. What's in braces is filled in. If a blank is empty, its line is left out. The subject is only for a mailbox.

### approval

**When:** A step has made something, and has an `approval` line. **To:** whoever is asked.

> **Is this okay? {record}**
>
> Hi {name}! This is the AI agent that helps {church}.
>
> {question} It's for {record}.
>
> {what it is, whole}
>
> Good to know: {notes}
>
> Reply with a number, or in your own words:
> 1 - Yes. It's then used for {what comes next}
> 2 - No, try again. Tell me what should be different
> 3 - No, {what a cancel would stop, like "don't post this sermon"}
>
> This {field} doesn't go out without a yes.

### approval-again

**When:** It was made over because someone wanted something different. **To:** whoever the step names, and whoever wanted it different.

> **The new {field} for {record}**
>
> Here's the new {field} for {record}. {who} asked for this: "{note}"
>
> {what it is, whole}
>
> Is it okay now?

### change-asked

**When:** One person wants a change. **To:** everyone else who was asked.

> **You don't have to answer: {record}**
>
> {who} asked for a change to the {field} for {record}, so you don't have to answer my last message. You'll get the new one when it's ready.

### changed-meanwhile

**When:** Something changed while they were being asked, like the title, and it's being made again. **To:** everyone who was asked.

> **You don't have to answer: {record}**
>
> The {what changed} for {record} has changed, so I'm making the {field} again. You don't have to answer my last message. You'll get the new one when it's ready.

### answered-the-old-one

**When:** Someone answered about a version that isn't used anymore. **To:** whoever answered.

> **A newer one is coming: {record}**
>
> Thanks! There's a newer {field} for {record} on its way, so I'll ask you about that one.

### settled

**When:** There are enough yeses. **To:** everyone who hasn't answered yet.

> **It's settled: {record}**
>
> {who} said yes to the {field} for {record}, so you don't have to answer anymore. Thanks!

### not-needed-anymore

**When:** Nobody has to say yes anymore, because it isn't going out, someone gave it another way, or someone else is asked now. **To:** everyone who was asked.

> **You don't have to answer: {record}**
>
> You don't have to answer my question about the {field} for {record} anymore: {why}.

### next-person

**When:** The yeses that are needed haven't come in time. **To:** whoever is next.

> **Is this okay? {record}**
>
> Hi {name}! This is the AI agent that helps {church}. I haven't heard back from {who}, so I'm asking you.
>
> {the question, as it was asked}

### find-out

**When:** The rule says `can_approve` is false. **To:** someone who can find out, and can't approve.

> **Could you ask {who}?**
>
> Hi {name}! This is the AI agent that helps {church}. I need an answer from {who}, and I haven't been able to reach them.
>
> {the question, as it was asked}
>
> Could you ask them, and tell me what they say, in their own words? You don't have to decide it yourself.

### found-out

**When:** Someone who can't approve brought back an answer. **To:** whoever may say yes to it.

> **{who} says: {record}**
>
> {who found out} asked {who} about the {field} for {record}. This is what came back: "{words}"
>
> Is that a yes for you, too?

### reminder

**When:** A day has gone by without an answer, and the step doesn't say what happens then. **To:** whoever was asked.

> **Still waiting: {record}**
>
> Hi {name}, I still need your answer about the {field} for {record}. Is it okay as it is?

### reminder-missing

**When:** The same, for something that's missing or that someone has to choose. **To:** whoever was asked.

> **Still missing: {record}**
>
> Hi {name}, for {record}, I still need {what was asked for}. Do you have it, or do you know who does?

### not-clear-to-me

**When:** The answer isn't clear, or it's from their own AI and not from them. **To:** whoever answered.

> **One more question: {record}**
>
> Thanks, {name}. I'm not sure I understood you. Is the {field} for {record} okay the way it is, or should something be different?

### which-one-counts

**When:** A yes and a no came in from the same person at about the same time. **To:** whoever answered.

> **Yes or no? {record}**
>
> Hi {name}, I got a yes and a no from you about the {field} for {record}. Which one counts?

### change-or-cancel

**When:** Someone said no to something that's about to go out, and didn't say what they mean. **To:** whoever answered.

> **Change it, or don't send it? {record}**
>
> Thanks, {name}. What should I do with {what it is} for {record}?
>
> Reply with a number, or in your own words:
> 1 - Change something first. Tell me what
> 2 - Don't send it at all

### really-cancel

**When:** It sounds as if someone wants to cancel something, and it isn't clear whether they do, or how much. **To:** whoever wants to cancel.

> **Should I cancel it? {record}**
>
> Just to be sure, {name}. What should I cancel for {record}?
>
> Reply with a number, or in your own words:
> 1 - Only {what it is}
> 2 - Everything that hasn't gone out yet
> 3 - Nothing. Go on as planned
>
> This is out already, and stays: {what's posted, and where}.

### nobody-answered

**When:** Everyone was asked, and the yeses that are needed didn't come. After that, once a week. **To:** an admin.

> **Nobody has answered: {record}**
>
> I still don't have the answer about the {field} for {record}. I asked {who, how and when}. You can say yes or no yourself, or tell me who else to ask. Until then, it waits.

### too-few-people

**When:** Fewer people can be reached than yeses are needed. **To:** an admin.

> **I can't reach enough people: {record}**
>
> The {field} for {record} needs {how many} yeses, and I can only reach {who}. You can say yes yourself, or tell me who else to ask.

### changed-their-mind

**When:** Someone says no, or wants a change, after it went out. **To:** whoever wants it different, and an admin.

> **It's already up: {record}**
>
> {who} wrote about the {field} for {record}: "{words}"
>
> It's already up: {link}. Should I change it there, or hide it?

### not-one-of-us

**When:** An answer came from an address that isn't saved for anyone who was asked. **To:** an admin.

> **An answer from someone else: {record}**
>
> I got an answer about the {field} for {record} from an address that I don't know. It says that it's from {who it says}. I haven't counted it. If it really is, tell me, and I'll save the address.

### answered-unasked

**When:** Someone whom ChurchKit knows answered, and wasn't asked. **To:** an admin.

> **Someone else answered: {record}**
>
> {who} wrote about the {field} for {record}: "{words}"
>
> I hadn't asked {who}, so I haven't counted it. Should I ask {who} from now on?

### missing

**When:** A person has to give something, and no step is left that could make it. **To:** whoever `missing` names.

> **What I still need: {record}**
>
> Hi {name}! This is the AI agent that helps {church}. For {record}, I still need {the fields}. Could you send me that? If you only know part of it, send me that part.

### help

**When:** A step has waited longer than its `ask_after`. **To:** whoever the step names under `ask`, or `missing`.

> **I need a hand: {record}**
>
> Hi {name}! This is the AI agent that helps {church}. I'm still waiting for the {field} for {record}. I've looked in {where} since {when}, and it isn't there.
>
> Reply with a number, or in your own words:
> 1 - Here it is. Attach it, or tell me which file it is
> 2 - It's there now. I'll look again
> 3 - There won't be one this time. Cancel it

### not-needed-there

**When:** It turned up before they answered. **To:** whoever was asked for help.

> **I've got it: {record}**
>
> The {field} for {record} is here now, so you don't have to do anything. Thanks!

### stranger-sent-something

**When:** A recording came from an address that isn't saved for anyone. **To:** an admin.

> **Someone I don't know sent a recording**
>
> A recording came in from {address}, and I don't know who that is. I haven't opened it. If it's for the church, tell me who sent it and I'll go on from there.

### is-this-the-one

**When:** Someone sent a file or a detail without being asked. **To:** whoever sent it.

> **Is this the right one? {record}**
>
> Thanks, {name}! I got {what came in}. I'd add it to this one:
>
> {the record, with everything that's on it: its title, its day, its passage, its speaker, and what's still missing}
>
> Reply with a number, or in your own words:
> 1 - Yes, that's the one
> 2 - No, it's for another one. Tell me which
> 3 - Never mind
>
> I won't do anything with it until you say so.

### is-this-the-change

**When:** Someone asked for something to be changed or done. **To:** whoever asked for it.

> **Is this what you mean? {record}**
>
> Here's what I'd change for {record}:
>
> {each field, as it is now and as it would be}
>
> This would be made again: {what}. This is posted already, and would be changed there too: {where}.
>
> Reply with a number, or in your own words:
> 1 - Yes, change it
> 2 - Not quite. Tell me what's different
> 3 - Never mind
>
> I won't change anything until you say so.

### which-one

**When:** Two recordings, services or songs could be right. **To:** whoever `missing` names.

> **Which one is it? {record}**
>
> Hi {name}! This is the AI agent that helps {church}. For {record}, there are two that could be right, and I don't want to guess:
>
> {the choices, with a number}
>
> Which one is it?

### opinion

**When:** Someone wants to know what they think. **To:** whoever is asked.

> **A question for you**
>
> Hi {name}! This is the AI agent that helps {church}. I have a question for you.
>
> {the question}
>
> Just reply in your own words. Nothing is posted because of your answer.

### decision

**When:** The church decides something. **To:** everyone who decides.

> **Your yes or no**
>
> Hi {name}! This is the AI agent that helps {church}. I need a yes or a no from you, and from {who else decides}. It's about this:
>
> {the exact words}
>
> If you'd like it to be different, tell me how. Everyone then sees the new version before it counts.

### day-passed

**When:** Something had a day to go out, and nothing ran on that day. **To:** whoever `missing` names.

> **When should it go out? {record}**
>
> {record} was supposed to go out on {day}, and it didn't. It's ready. When should it go out?

### test

**When:** The first thing a tool of a provider has posted. **To:** an admin.

> **Does this look right? The first post on {provider}**
>
> This is the first one that I've posted on {provider}: {link}. {who can see it}
>
> Does everything look right? If it does, {what happens to it now}, and from now on they go out by themselves.

### test-waits

**When:** Something is ready to go out with a tool that hasn't had its test. **To:** an admin.

> **May I post the first one? {provider}**
>
> {what it is} for {record} is ready, and it would be the first one that I post on {provider}. {who can see it at first}
>
> May I send this one, so that you can look at it? Until you've seen one, the others wait.

### send-again

**When:** Something that went out by email was made again. **To:** whoever approves it, or an admin.

> **The old one has gone out: {record}**
>
> There's a new {field} for {record}, because {why}. The old one went out by email to {who has it}. Should I send them the new one?

### hello

**When:** They've been written down. **To:** someone who will be asked for something, and is new or has a new address.

> **Hello from the AI agent that helps {church}**
>
> Hi {name}! This is the AI agent that helps {church}. I may write to you here when the church has a question for you. Could you write back a word or two, so I know that this reaches you?

### serving

**When:** A church has a step for it. These words are only a start. **To:** whoever serves.

> **You're on {role} this {day}**
>
> Hi {name}! You're on {role} this {day}, at {time}. If you can't make it, let me know.

### change-waits

**When:** A flow, a setting, a person or something in `custom/` was changed. **To:** whoever may say yes to it.

> **Is this change okay? {what}**
>
> {who} changed {what}. Here's what would be different:
>
> {each difference}
>
> Is that okay? Until you say yes, {what happens until then}.

### new-admin

**When:** The only admin was gone, and someone else was made one. **To:** everyone with a title.

> **{new admin} now decides about ChurchKit**
>
> {who} can't be reached anymore, so {new admin} now decides about how ChurchKit works here. The reason: {why}. If that isn't right, tell me.

### provider-broke

**When:** A provider stopped working. **To:** whoever `problems` names.

> **{provider} isn't working**
>
> {provider} isn't working: {why}. This is waiting because of it: {what's waiting}. Everything else goes on.
>
> To fix it: {what to do}. After that, it goes out by itself.

### computer

**When:** The disk is full, or a program isn't there. **To:** whoever `problems` names.

> **Something is missing on the computer**
>
> {why} on {computer}. This is waiting because of it: {what's waiting}. Everything else goes on.
>
> To fix it: {what to do}.

### flow-ended

**When:** A flow ended before it was finished, because its time was up or a newer one took its place. **To:** whoever `problems` names.

> **Not finished: {record}**
>
> I stopped working on {record}, because {why}. This wasn't finished: {each step, and what it was waiting for}.
>
> What's done is saved, and what was already on its way still goes out. If you still want the rest, or if something that was missing turns up, tell me and I'll go on with it.

### only-copy

**When:** The time to clean up has come, and the recording isn't posted or saved anywhere else. **To:** an admin.

> **This may be the only copy: {record}**
>
> Hi {name}! I usually delete a recording a week after it's posted. {record} isn't posted anywhere, so what I have may be the only copy. It takes up {size}.
>
> Reply with a number, or in your own words:
> 1 - Keep it
> 2 - Send a copy to {a folder that's set up}, then delete it here
> 3 - Delete it

### step-failed

**When:** A step can't be done, after every try. **To:** whoever `problems` names.

> **I couldn't finish: {record}**
>
> I couldn't {what the tool does} for {record}: {why}. This is waiting because of it: {what's waiting}. {what to do}

### noticed

**When:** A tool or the agent noticed something, and nobody is asked about anything that it's about. **To:** whoever `problems` names.

> **I noticed something: {record}**
>
> I noticed something about {record}: {notes}
>
> Nothing waits for this. If it should be different, tell me.

### not-sure

**When:** Something may have been posted, and ChurchKit can't tell. **To:** whoever `problems` names.

> **Is it there? {record}**
>
> I can't tell whether {record} was posted on {provider}. Could you look, and tell me if it's there? I won't post it again until I know.

### wrong-there

**When:** A post is up, something about it is wrong, and it can't be corrected from here. **To:** whoever `problems` names.

> **Something isn't right with a post: {record}**
>
> {record} is up on {provider}: {link}. But {what's wrong}, and I can't change that from here. Could someone correct it there?

### gone-there

**When:** A post isn't there anymore. **To:** whoever `problems` names.

> **A post is gone: {record}**
>
> The post of {record} isn't on {provider} anymore. Did someone take it down on purpose? If so, I'll leave it. If not, I can post it again.

### dropped

**When:** Something was too late to be useful. **To:** whoever `problems` names.

> **It didn't go out: {what it is}**
>
> {what it is} for {record} didn't go out in time, because {why}. I've dropped it.

### looks-off

**When:** Something has every yes that it needs, and still doesn't look right. [These are the cases](approvals.md#when-something-looks-off). **To:** whoever caused it, or an admin.

> **Should this go out? {record}**
>
> Hi {name}! {what it is} for {record} is ready to go out, and I've held it: {why}.
>
> Reply with a number, or in your own words:
> 1 - Send it anyway
> 2 - Fix it first. Tell me what
> 3 - Don't send it

### clip-changed

**When:** The transcript now says something else in a clip that hasn't gone out, and nobody corrected it on purpose. **To:** whoever approved it, or an admin.

> **Please look at a clip: {record}**
>
> The words in the clip {record} changed. It said: "{before}" Now it says: "{now}"
>
> It isn't going out until someone has looked. Is it still okay?

### plain-design

**When:** A design didn't work, like with a very long title. **To:** whoever approved the design, or an admin.

> **I used the plain design: {record}**
>
> The church's design didn't work for the {field} for {record}: {why}. I used the plain one, so that it can go out in time.

### file-has-a-mistake

**When:** A file can't be read, or something in it isn't allowed. **To:** whoever `problems` names.

> **A mistake in {file}**
>
> There's a mistake in {file}: {why}. {what happens until it's fixed}

### nobody-has-that-title

**When:** A flow or a setting names a title or a role that nobody has. **To:** an admin.

> **Nobody is "{title}" anymore**
>
> {what} asks for a yes from {title}, and nobody has that anymore. Who should I ask instead?

### key-ends

**When:** Two weeks before. **To:** an admin.

> **A key for {provider} ends on {day}**
>
> The key for {provider} ends on {day}. After that, {what stops}. It takes a new one: {what to do}.

### didnt-run

**When:** A task in `config/schedule.yaml` is more than 20 hours late. **To:** whoever `problems` names.

> **Something on my schedule didn't run**
>
> {what} should have started {when}, and it didn't. I haven't made up for it. If you still want it, tell me for which day. If this happens again, my schedule has to be looked at.

### long-gap

**When:** Nothing has run for more than 7 days. **To:** the owner.

> **What still matters?**
>
> I haven't worked on anything since {day}. Before I go on, I'd like to know what still matters. I haven't sent anything.
>
> {a list with numbers: what's waiting to go out and the day it's from, which flows were still open and what they were waiting for, and what should have started and didn't}
>
> Reply with the numbers that I should still do, or in your own words. I'll drop the rest.

### key-got-out

**When:** A key was saved or sent where it doesn't belong. **To:** an admin.

> **Please make a new key for {provider}**
>
> The key for {provider} was {where it got out}. I've taken it away there, but that isn't enough, because someone may have seen it. It has to be made new: {what to do}. Until then, {what waits}.

### second-way-used

**When:** A step of the church's own tried one way, and then the other. **To:** whoever `problems` names.

> **{provider} didn't work, so I used {the other one}**
>
> {provider} didn't work for {record}: {why}. I used {the other one}, and it's {where it is}. {provider} still has to be fixed: {what to do}.

### old-one-went-up

**When:** An older version went up after a newer one was made, and ChurchKit corrected it. **To:** whoever `problems` names.

> **I had to correct a post: {record}**
>
> An older version of {record} was up on {provider} for {how long}. I've corrected it: {link}. What was different: {what}.

### not-saved

**When:** Saving to the repository hasn't worked for a day. **To:** whoever `problems` names.

> **The church's work isn't being saved**
>
> I haven't been able to save the church's work to its repository since {when}: {why}. Nothing is lost. It's all on {computer}. To fix it: {what to do}.

### bug

**When:** ChurchKit itself broke. **To:** whoever `problems` names.

> **ChurchKit has a bug**
>
> ChurchKit itself has a bug, and it stopped this: {what}. It isn't anything you did. {whether it was reported}

## What became of the old settings

Every setting that isn't here kept its name.

| Before 0.12 | Now |
| --- | --- |
| `cut-recording.copy` | `quick`, because `copy` means something else in other tools |
| `fetch-recording.height` | The setting of the same name of `ingest-recording` at the provider `youtube-public` |
| `fetch-recording.place` | The provider before the dot says where the recording comes from |
| `fetch-recording.provider` | The provider comes before the dot |
| `find-clips.sermon` | The record that the tool is used on |
| `find-clips.why` | `churchkit set`, after the clip has begun |
| `find-post.place` | `of`: the tool that would have posted it |
| `find-post.provider` | The provider comes before the dot |
| `hand-over.file` | The setting `file` of `ingest-recording` at the provider `folder` |
| `hide-stream.place` | `copy` |
| `hide-stream.how` | Gone. The provider's own instructions say how, like those of `youtube-browser` |
| `import-archive.folder` | The setting `folder` of `ingest-recording` at the provider `folder` |
| `import-archive.endings` | `kinds` |
| `import-podcast.provider` | The provider comes before the dot |
| `import-podcast.place` | The id of the configured provider |
| `import-podcast.feed_file` | The setting of the same name of the provider `podcast-feed` |
| `import-youtube.provider` | The provider comes before the dot |
| `import-youtube.place` | The id of the configured provider |
| `import-youtube.video` | The setting `video` of `ingest-recording` at the provider `youtube-public` |
| `library-from-openlp.folder` | The setting `folder` of the provider `openlp` |
| `library-from-planner.file` | It's in the agent task's answer |
| `make-bulletin.ccli_licence` | `ccli_license` in the church's settings |
| `make-presentation.ccli_licence` | `ccli_license` in the church's settings |
| `make-website.made_by` | The church picks a provider: `github-pages` or `github-pages-action` |
| `plan.date` | `sermon.date` |
| `plan.title` | `sermon.title` |
| `plan.speaker` | `sermon.speaker` |
| `plan.passage` | `sermon.passage` |
| `post.place` | The id of the configured provider |
| `post.provider` | The provider comes before the dot |
| `post-clip.place` | The id of the configured provider |
| `post-clip.provider` | The provider comes before the dot |
| `post-story.place` | The id of the configured provider |
| `post-story.provider` | The provider comes before the dot |
| `remind.role` | `to`, like `role.slides` |
| `remind.title` | `to`, like `title.deacon` |
| `remind.person` | `to`, like `person.john-carter` |
| `remind.message` | `words` |
| `save.provider` | `saves_with` in the church's settings |
| `save.message` | `note` |
| `take-in.date_when_missing` | The setting of the same name on `ingest-recording` |
| `take-in.speaker` | The setting of the same name on `ingest-recording` |
| `take-in.file` | The setting `file` of `ingest-recording` at the provider `folder` |
| `take-in.date` | `sermon.date` |
| `take-in.title` | `sermon.title` |
| `take-in.passage` | `sermon.passage` |
| `read-transcript.title_from` | `title_when_missing`. To read a title from a picture, there's the tool `read-picture` |
| `read-transcript.whole_service` | The tool `find-sermon` |
| `write-clip-posts.places` | `for` |
| `write-clip-posts.per_place` | `per_post` |
| `write-posts.places` | `for` |
| `write-posts.per_place` | `per_post` |
| `drive.kinds` | The setting `kinds` of `ingest-recording` |
| `email.to` | `problems` and `missing` in the church's settings, and `approval` in a flow |
| `email.answers_from` | The same. An answer counts if it comes from someone who was asked |
| `email.made_to` | The setting `to` of `notify` |
| `facebook.credential` | `keys` in the configured provider |
| `folder.path` | `made` |
| `gemini.credential` | `keys` in the configured provider |
| `github.upstream` | `updates.from` in the church's settings |
| `github.credential` | `keys` in the configured provider |
| `github.look_for_updates` | `updates.look` in the church's settings |
| `github.hold` | `updates.stay_on` in the church's settings |
| `spotify.also_feed` | `looks_with`, with a provider of the kind `podcast-feed` |
| `youtube.altered` | `sermon.ai_content` |
| `youtube.altered_note` | `ai_note` of `write-posts` and `write-clip-posts` |
| `youtube.channel` | `account` |
| `facebook.page` | `account` |
| `spotify.show` | `account` |
| `answered_by` | `helpers` in `config/agent.yaml` |
| `model` | The setting `model` of the helper's provider |
| `answered_by of read-picture` | The agent. Gemini could read a picture. It gets tasks with only words now |
| `way` | Which provider the church picked, like `youtube-browser` or `youtube-agent` |
| `fallback` | Gone. A provider never tries a second way by itself. A church can build a step that does, or change the provider under the same id |

### And of the old files

| Before 0.12 | Now |
| --- | --- |
| `church.toml` | `config/church.yaml`. In it, `url` is `website`, `timezone` is `time_zone`, and `[work] at_once` is `at_once` |
| `config/notify.toml` | `problems` in `config/church.yaml`. Each person is reached in their own way |
| `config/requests.toml` | `requests` in `config/who-may.yaml`. `through` is gone: a request counts if it comes from an address that's saved for that person |
| `config/who-may.toml` | `config/who-may.yaml`. Titles are in `config/people.yaml`, `missing` is in `config/church.yaml`, `approve` is on each step of a flow, and `approve_design` is `approve_look` |
| `config/people.toml` | `look_up_in` in `config/people.yaml` |
| `config/data.toml` | Gone. A kind of the church's own says where it's kept |
| `config/reports.toml` | `reports` in `config/church.yaml`. If the agent can't sign in at GitHub, a person gets a link by itself |
| `config/<check>.toml` | `custom/rules/<name>.yaml`. `level` is `breaks`, `needs` and `since` are the same, and `places` are more lines in `needs`, like `sermon.posts.youtube.post-video.link` |
| `custom/checks/<name>.py` | `custom/rules/<name>.py` |
| `design/approved/` | `data/agreed/look/` |
| `config/<provider>.toml` | `config/providers/<id>.yaml` |
| `config/<tool>.toml` | `tools` in `config/providers/<id>.yaml` |
| `config/<tool>.prompt.md` | The setting `instructions` for what's added. A whole text of the church's own is `custom/runbooks/<provider>/<tool>.md` |
| `data/progress/` | `data/runs/`, `data/questions/`, and the fields of each record |
| `data/kit.json` | `data/churchkit.json` |
| `design/design.toml` | `design/design.yaml` |
| `design/bulletin.toml` | The settings of `make-bulletin` |
| `design/language.md` | The same place |
| `branding/` | `design/` |
| `resources/<tool>/` | `resources/<provider>/`. For ChurchKit's own tools, that's `resources/churchkit/` |
| `FOLDER_PATH` | `inbox`, `done` and `made` of the provider `folder`. Only the computer that sends uses them |
| `agent/decisions.md` | The log |
| `agent/kit-version` | `data/churchkit.json` |
| `agent/reports/` | `data/reports/` |
| `agent/flows.json` | Gone. A flow that nobody needs is in `flows/put-away/` |

### And of what a flow could say

| Before 0.12 | Now |
| --- | --- |
| `on` | `works_on` |
| `every` | `cron` in `config/schedule.yaml` |
| `starts` | It was only a note for people. When a flow runs is in `config/schedule.yaml` now |
| `ask` | Gone. What a step needs and no step makes is asked of a person by itself |
| `missing` | `missing` in the church's settings |
| `expects` | Gone. A sermon that lacks something waits for it, and the others go on |
| `ahead` | The same, for a flow of clips. It isn't settled yet |
| `[steps.<id>]` | A line in the list `steps`, with a `name` |
| `tool` | `tool`, with the provider in front of it: `whisper.transcribe` |
| `pause` | `approval`, on the step that makes what's approved. The question comes from the tool |
| `who` | `approval` |
| `yes` | `how_many` |
| `no_answer` | `if_nobody_answers` |
| `who = "agent"` | Gone. ChurchKit checks what can be checked. For something that only the agent can see, a church builds a tool that says `not-yet` until it's so |
| `needs` | `requires` |
| `after` | `requires: [step.level]`. Most of the time, it isn't needed anymore |
| `with` | `settings` |
| `what` | The setting `what` of `put-file` |
| `to` | The provider in front of the tool, or the setting `to` of `notify` |
| `gives` | Gone. The tools are smaller now, like `find-sermon` for just the start and the end |
| `only_when_named` | Gone. `goes_to` on a sermon or a clip says where it's posted |
| `says` | Gone. The picture of a flow uses the names of the steps and the titles of the tools |
| `note` | `about` for the whole flow. For one step, a line that begins with `#` |

### And of a record's fields

Every field that isn't here kept its name.

| Before 0.12 | Now |
| --- | --- |
| `url` and `file_url` in `media` | `link` and `file_link` |
| `url` in links | `link` |
| `id` in `files` and `copies` | `id_there` |
| `wording` | `posts`, with the words of each post |
| `clip.wording` | `posts`, the same as for a sermon |
| `history` | `sources` for the version that's there now, `data/versions/` for the older ones, and the log for who changed what and why |
| `at_once` of a person | `every_way` |
| `sung` in a line, and in `songs` | `service.sung`, a field of its own |

## Small shapes

These are used in many places. They're in `spec/schemas/common.schema.json`.

| Shape | What it is | How it's written |
| --- | --- | --- |
| `id` | A name that ChurchKit can use in a file name and in a flow. A new one has 80 characters at most. | Small letters, digits and hyphens, like `main-channel` |
| `field-name` | The name of a field. | Small letters, digits and underscores, like `sermon_bounds` |
| `code` | A short code that ChurchKit makes up for something that's open. | Four of the characters `0` to `9` and `a` to `f`, like `4f2a` |
| `date` | A day, by the church's clock. | A date, like `2026-03-08` |
| `clock` | A time of day, by the church's clock. | A time on a 24-hour clock, like `10:30` |
| `when` | An exact moment, in universal time. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `duration` | A length of time. | An ISO 8601 duration, like `PT5M` for five minutes, `PT2H` for two hours or `P2D` for two days |
| `cron` | When something happens again and again, by the church's time zone. | Cron with five fields, like `0 15 * * 0` for Sundays at three |
| `moment` | A day and a time. | An ISO 8601 date and time with its offset, like `2026-03-11T12:00:00-05:00` |
| `seconds` | A place in a recording, in seconds from its start. | A number of seconds, like `591.4` |
| `passage` | A Bible passage. | A reference that starts with a book of the Bible, like `John 10:1-18`. Several are joined with `; ` |
| `address` | A web address. | An address that starts with `https://` |
| `fingerprint` | A mark that changes when what it was made from changes in any way. | `sha256:` and 64 characters. ChurchKit works it out |
| `version` | Which version of something, counted from 1. | A whole number from 1 |
| `who` | Somebody, by what they are, by what they do that day, or by name. | `title.` with a title, `role.` with a role, or `person.` with a person's id, like `title.elder` |
| `anyone` | One or several. Any of them will do. | A list like `[title.elder]` or `[title.elder, person.ada-vale]` |
| `person` | One person. | `person.` and their id, like `person.john-carter` |
| `record` | One certain record. | Its kind, a slash and its id, like `sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6` |
| `thing` | One certain thing that ChurchKit keeps: a record, a flow, a provider, a setting. | Its kind, a slash and its id, like `sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6` or `provider/main-channel` |
| `field` | A field, with the kind of record in front. | The kind of record, a dot and the field, like `sermon.passage` |
| `step` | A step of the same flow. | `step.` and its name, like `step.level` |
| `tool` | Who does it, and what. | The id of a configured provider, a dot and one of its tools, like `whisper.transcribe` |
| `command` | A command, word by word. What stands in capitals is filled in. | A list of words, like `["churchkit", "flow", "status"]` |
| `by` | Who or what did it. | `person`: Somebody at the church<br>`agent`: The church's agent<br>`helper`: A helper<br>`tool`: Code, with no AI and no person<br>`hand`: Someone changed the file, and ChurchKit doesn't know who |
