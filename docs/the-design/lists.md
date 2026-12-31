<!-- Made by spec/make.py. Change what it's made from in spec/, and not this page. -->

# Lists

The commands, the files, the schedule, the skills, the example flows and the messages, what became of everything from before 0.12, and the small shapes that are used everywhere.

> **Proposed.** All of these lists are a first draft, apart from how a command is made.

## Commands

Each one is typed after `churchkit`. `--help` after any of them says more. [Those about a flow](running.md#what-a-command-answers) answer with JSON, and with `--plain` in plain text. The others print something to be read, and with `--json` the data. Every command also takes `--church FOLDER`, to work with another church's folder, like a copy to try something on.

**How they're made:** a thing, what to do with it, one id at most, and everything else with a full name. What the agent says has happened is in the past tense, like `task finished` and `message sent`.

**Who said it** is in `--from`, like `--from person.john-carter`. Without it, that's the owner, in the agent's chat. If it came in a message, three more flags say from where: `--by` is the way, like `gmail`, `--address` is the address or the name that it came from there, and `--message-id` is the id of the message. All of them go with every command. ChurchKit compares the address with the ones that are saved for that person. If it isn't one of them, nothing is done, and [an admin hears about it](#not-one-of-us). The owner in the chat, the agent itself with `--from agent`, and the schedule need none of the three.

**If it was time for it,** `flow start` and `tool use` take `--from schedule.NAME`, like `--from schedule.post-a-clip`. [The schedule](agent.md#when-the-schedule-starts-something) says when that counts.

**The permission** is what that person has to have. `change-RECORD-KIND` stands for the kind of the record, like `change-sermon`. [People](people.md#permissions) says who has which.

### Flows

| Command | What it does | Permission | Before 0.12 |
| --- | --- | --- | --- |
| `flow list [--running]` | Lists the church's flows: what each one is for, when it last ran, and what's running on it. With `--running`, only the flows that are running now, with the id of each run. | None | `flows` |
| `flow show FLOW [--changed]` | Shows a flow as a table and a picture. With `--changed`, what a change would do. | None | `map`, `flows` |
| `flow start FLOW --record RECORD [--FIELD VALUE] [--from PERSON] [--replace-oldest]` | Starts a flow on a record, and answers with the id of this run, like `7c31`. With `--record new`, it begins the record, with the fields that are given. If none are, the flow's first step has to bring one, and until then [the run has no record](flows.md#which-record-it-works-on). If the flow is running on that record already, it says where that run stands. If too many are running, it waits until there's room, or [the oldest one ends](flows.md#how-many-copies-and-for-how-long). With `--replace-oldest`, the oldest one always ends. | `run-flow` | `start`, `run`, `join` |
| `flow status [RUN] [--picture]` | Says where a running flow stands, and what can be done now. Without an id, it's everything that's open. With `--picture`, it draws it. | None | `next`, `go`, `map` |
| `flow do RUN --step STEP [--record RECORD]` | Opens what the agent has to do for a step, and hands it over: an agent task, or messages to send. If the step works on several records, like the clips of a sermon, `--record` says which one. | None | `do` |
| `flow wait [RUN] [--at-most DURATION]` | Answers as soon as there's something for the agent, or when the flow is over. Without an id, it's about every flow and every question that's open. It never takes longer than `--at-most`, or than `waits` in `config/agent.yaml`. | None | New |
| `flow redo RUN --step STEP --reason WORDS [--from PERSON]` | Does a step over when nobody wants it different, like after a file was damaged. If someone wants it different, it's `feedback add`. | `run-flow` | `do` |
| `flow stop RUN --reason WORDS [--from PERSON]` | Ends a running flow, and takes what it still has in the outbox out of it | `run-flow` | `leave` |
| `flow write FLOW --file PATH [--from PERSON]` | Adds a flow, or puts a whole new version in its place, from a file. It's checked first, and [shown like every change](people.md#how-a-change-waits-for-its-yes). | `change-flow` | New |
| `flow set FLOW [--step STEP] --field FIELD --value VALUE [--from PERSON]` | Changes one thing in a flow, or in one of its steps. `flow unset` takes it out. Both are checked and shown first. | `change-flow` | New |
| `flow add-step FLOW --step STEP --tool TOOL [--SETTING VALUE] [--from PERSON]` | Adds a step, with the settings that its tool takes. `flow remove-step` takes one out. | `change-flow` | New |
| `flow rename FLOW --to NAME [--from PERSON]` | Gives a flow another name. Everything that's running on it moves along. | `change-flow` | New |
| `flow put-away FLOW [--from PERSON]` | Moves a flow that nobody needs to `flows/put-away/`. `flow bring-back` takes it out again. | `change-flow` | `flows` |

### What the agent does for a flow

| Command | What it does | Permission | Before 0.12 |
| --- | --- | --- | --- |
| `task list` | Lists the agent tasks that are open, and since when | None | New |
| `task show TASK` | Hands over an agent task again, and says where it stands | None | New |
| `task finished TASK` | Hands in an agent task. The answer is in the task's file. If something doesn't fit, it says what, and the task stays open. | None | `do` |
| `task failed TASK --because KIND --reason WORDS` | Says that an agent task couldn't be done. `--because` is `signed-out`, `refused` or `something-else`, and `--reason` says at which step and what was there. | None | New |
| `message list [--for PERSON]` | Lists who was asked or told something, and whose answer is still open | None | `asked` |
| `message show MESSAGE` | Hands over a message again: to whom it goes, by which way, and the exact words | None | New |
| `message sent MESSAGE [--message-id ID]` | Says that the agent has sent a message. `--message-id` is the id that it has there, if there is one. | None | New |
| `message failed MESSAGE --reason WORDS` | Says that a message couldn't be sent. ChurchKit takes the next way to reach that person. | None | New |
| `message answered MESSAGE --meaning MEANING --their-words WORDS [--from PERSON] [--message-id ID] [--about LETTER] [--chose LETTER] [--FIELD VALUE] [--override]` | Hands in what someone answered, word for word. If they said different things about several, it's run once for each, with `--about`. Without `--about`, it's about everything that's still open in that question. `--meaning` is one of `yes`, `no`, `change`, `found`, `now`, `stop` and `unclear`. Without `--from`, it's the person whom the message went to. If they were asked for something, like a title, each thing has a place of its own: `--title "The Good Shepherd"`. `--chose` says which one they took, and can be there several times. If someone says "Not quite" to a request, what's right goes in the same way: `--meaning change --passage "John 10:1-20"`. After a no, `--override` decides it. | `override`, and only with `--override` | `answer`, `pass` |
| `message new --to PERSON --words WORDS [--wants-answer]` | Sends someone a message, in the way they're reached. With `--wants-answer`, what they say is brought back. It's never a yes to anything. | None | `ask`, `tell` |
| `worker show WORKER [--log]` | Shows something that's running in the background, and how far it is. With `--log`, what it printed. `worker list` shows all of them. | None | New |

### The church's data

| Command | What it does | Permission | Before 0.12 |
| --- | --- | --- | --- |
| `record new KIND [--FIELD VALUE] [--from PERSON] [--message-id ID]` | Begins a record, like next week's sermon. It [shows it first](approvals.md#what-comes-in-without-being-asked). | `change-RECORD-KIND` | `start` |
| `record show RECORD [--field FIELD]` | Shows a record: every field, who gave it, who said yes, and where it was posted | None | `show` |
| `record set RECORD --field FIELD --value VALUE [--file PATH] [--from PERSON] [--message-id ID]` | Saves what a person said. It first [shows what would change](approvals.md#what-comes-in-without-being-asked), and does it after the yes. A file is given with `--file` in the place of `--value`. If the words are the agent's, even if it only improved someone's, it's `--from agent`. Part of a field has its name after a dot, like `lines.4.title`. | `change-RECORD-KIND` | `set` |
| `record unset RECORD --field FIELD [--from PERSON] [--message-id ID]` | Takes a field off, so that a step can make it. It shows it first. | `change-RECORD-KIND` | `unset` |
| `record find KIND [--words WORDS] [--FIELD VALUE] [--missing FIELD] [--ready-to-post PROVIDER] [--not-sung-since DATE] [--made-before VERSION]` | Looks for records. `--missing` finds those that lack a field, `--ready-to-post` those that have every yes they need, the oldest first, without the ones that are posted there or in the outbox for it already, or hidden, or canceled as a whole or for that provider, `--not-sung-since` the songs that haven't been sung since that day, and `--made-before` those that an older ChurchKit made. | None | `find`, `songs`, `clips` |
| `feedback add RECORD --field FIELD --their-words WORDS [--from PERSON] [--message-id ID]` | Says what someone wants different about something that was made. It's kept with that version, and the step that made it does it over. | `change-RECORD-KIND`, or none if they were asked about it | New |
| `log show [--about THING] [--since DATE]` | Shows what happened, with all of it or with one record, field or person | None | `show` |
| `log add --about THING --words WORDS` | Adds a note to the log | None | `note` |
| `transcript correct RECORD --wrong WORDS --right WORDS [--at SECONDS] [--from PERSON]` | Corrects a word in a transcript, and in the clips from it, everywhere or only `--at` one place. It shows it first. `transcript check` looks for gaps, `transcript put-back` with `--at` brings back a line that was left out, and `transcript try` with `--hint` shows whether a hint helps. | `change-sermon` | `transcripts` |
| `service save-order RECORD --name NAME` | Keeps an order of service for others to begin from | `change-service` | `save-order` |
| `service set-serving RECORD --does WORDS --name NAME [--from PERSON]` | Writes down who does something in a service, like the slides | `change-service` | `serving` |
| `song same SONG --other SONG [--from PERSON]` | Says that two songs are the same, and puts them together. The first one stays, and gets what only the other one had. If their words differ, it asks whose count. `song different` says that they aren't the same. | `change-song` | `songs` |
| `topic rename TOPIC --to NAME [--from PERSON]` | Gives a topic another name, on the list and in every sermon that has it. It shows it first. | `change-sermon` | New |

### Tools, providers and the outbox

| Command | What it does | Permission | Before 0.12 |
| --- | --- | --- | --- |
| `tool list` | Lists every tool | None | `tools`, `tasks` |
| `tool show TOOL [--task]` | Shows a tool: its contract, and every setting with where it comes from. With `--task`, what the agent is asked. | None | `tool`, `tasks` |
| `tool use TOOL [--record RECORD] [--SETTING VALUE] [--from PERSON] [--message-id ID]` | Uses one tool, outside a flow. If it changes something, it first shows what, and does it after the yes. | `post` if it sends something, or else `change-RECORD-KIND` | `use`, `make`, `send` |
| `provider list` | Lists every provider: those that are set up, and those that would work here | None | `providers` |
| `provider show ID` | Shows one, with its settings and everything that names it | None | `provider`, `place` |
| `provider add ID --provider PROVIDER [--from PERSON]` | Sets one up, step by step, under the id that the church's flows use for it | `change-setting` | `provider` |
| `provider set ID --field FIELD --value VALUE [--from PERSON]` | Changes one of its settings. `provider unset` takes one out. | `change-setting` | New |
| `provider check [ID]` | Checks one, or all that are due | None | `provider` |
| `provider off ID [--from PERSON]` | Turns one off. `provider on` turns it on again. | `change-setting` | `place` |
| `outbox list` | Lists what's waiting to be sent, and why | None | New |
| `outbox show ENTRY` | Shows one thing that's waiting, exactly as it will go out | None | New |
| `outbox send [ENTRY] [--test]` | Sends what can be sent now. What code or a helper can send goes out in the background. For the rest, it hands over the messages, or opens one agent task. With an id, it's that one, also if it failed and is fixed now. With `--test`, it's the first one of a new provider. | None | New |
| `outbox drop ENTRY --reason WORDS [--from PERSON]` | Takes something out before it goes | `run-flow` | New |

### People and what they may do

| Command | What it does | Permission | Before 0.12 |
| --- | --- | --- | --- |
| `person list [--asked]` | Shows who's who. With `--asked`, who's asked what, for all flows and all changes. | None | `people`, `who`, `map` |
| `person show PERSON` | Shows one person: their roles, how they're reached, and everything they may do, with where it comes from | None | New |
| `person add --name NAME [--role ROLE] [--reach WAY=ADDRESS] [--from PERSON]` | Writes someone down. Their id is made from the name. `--role` and `--reach` can be there several times. | `change-person` | `people` |
| `person change PERSON [--name NAME] [--add-role ROLE] [--remove-role ROLE] [--add-permission PERMISSION] [--remove-permission PERMISSION] [--add-reach WAY=ADDRESS] [--remove-reach WAY] [--from PERSON]` | Changes someone. Nobody can give what they don't have themselves. | `change-person`, and everything that the other person may do | New |
| `person remove PERSON [--from PERSON]` | Takes someone off. The last admin can't be taken off. | `change-person`, and everything that the other person may do | New |
| `person hello PERSON` | Sends the short hello again, by each way that hasn't been answered yet | None | New |
| `person replace-admin PERSON --instead-of PERSON --reason WORDS` | Makes someone an admin when the only one is gone | None | `people` |
| `person import --file PATH [--from PERSON]` | Brings in a list of people from a table | `change-person` | `people` |
| `person find --words WORDS` | Looks someone up in the list that the church keeps somewhere else, and keeps nothing of it | None | `people` |
| `role list` | Lists the church's roles, what each one may do, and who has it. `role show` has the details of one. | None | New |
| `role add ROLE --called NAME [--permission PERMISSION] [--from PERSON]` | Adds a role. `--permission` can be there several times, or not at all. | `change-person`, and every permission that is given | New |
| `role change ROLE [--called NAME] [--add-permission PERMISSION] [--remove-permission PERMISSION] [--from PERSON]` | Changes a role. `role remove` takes one off the list, after it has shown who has it and which flows ask it. | `change-person`, and every permission that the role has or gets | New |
| `permission list` | Lists every permission: what it allows, which commands take it, and who has it | None | New |
| `permission check PERMISSION --from PERSON` | Says whether someone may do something, and whether the message came from them. | None | `may`, `requests` |
| `change list` | Lists changes to flows, settings, people and `custom/` that wait for a yes. `change show` has the details of one. | None | `agree` |

### The church's settings and what it adds

| Command | What it does | Permission | Before 0.12 |
| --- | --- | --- | --- |
| `setting list [--of PART]` | Lists every setting, what it is now, and what it could be. `--of` is `church`, `agent` or a tool, like `churchkit.make-picture`. | None | New |
| `setting show SETTING` | Shows one: what it does, what it is, where that comes from, and what it could be | None | New |
| `setting set SETTING --value VALUE [--from PERSON]` | Changes a setting, like `church.time_zone`, `agent.waits` or `churchkit.make-picture.size`. It's checked and shown first. `setting unset` takes it out, so that what ChurchKit comes with counts again. | `change-setting` | New |
| `field list [--kind KIND]` | Lists every field of every record, with what can be written in it. `field show` has the details of one. | None | `pieces` |
| `field write FIELD --file PATH [--from PERSON]` | Adds a field of the church's own, or changes one. `field remove` takes it off. It's the same with `kind write` for a kind of record, and `rule write` for a rule. Each of them has `list`, `show` and `remove`. | `change-setting` | New |
| `schedule show` | Lists everything that should be on the agent's own schedule: when, and with which words. It says first what's new or has changed, and what didn't start. | None | New |
| `schedule set NAME [--cron CRON] [--at MOMENT] [--prompt WORDS] [--from PERSON]` | Adds a task to that list, or changes one. `schedule remove` takes one off. | `change-flow` | New |
| `schedule updated [NAME]` | Says that the agent's own schedule matches the list now, for one task or for all of them | None | New |
| `schedule started NAME` | Says that a task on the schedule has started. That's how ChurchKit notices one that didn't, and for the next 24 hours, [`--from schedule.NAME`](agent.md#when-the-schedule-starts-something) counts for that task. If it's more than 20 hours late, it refuses, and says what to ask the owner. | None | New |
| `look status` | Says how far the church's look is. `look show` shows it, `look begin` with `--design` starts from one that comes along, `look add` with `--file` and `--license` adds a font or a picture, and `look remember` with `--words` keeps what the church said about it. | None | `design` |
| `look approve [--from PERSON] [--message-id ID]` | Saves the yes to the church's look | `change-look` | New |

### ChurchKit itself

| Command | What it does | Permission | Before 0.12 |
| --- | --- | --- | --- |
| `check` | Reads everything, says what's wrong, and changes nothing | None | `check`, `checks` |
| `repository save [--words WORDS]` | Saves to the church's repository now | None | `save` |
| `repository fetch` | Brings in what was saved from another computer, and says what's new since this agent last worked here | None | `pull` |
| `setup next` | Says what's next in the setup | None | `setup` |
| `setup run PART` | Runs one part of the setup by itself: `skills`, `fetch`, `website`, `copy` or `send-from-here` | None | `skills`, `fetch` |
| `version show` | Says which version this is, and what's new since the last one that the agent dealt with | None | `version` |
| `version update [--to VERSION] [--from PERSON]` | Gets a new version, and moves the data if it has to | `change-setting` | `update`, `migrate` |
| `version updated` | Says that the agent has done its part of an update | None | New |
| `report send --kind KIND [--about THING] [--FIELD VALUE]` | Tells the people who make ChurchKit about something. `--about` names a bug that was kept, like `fault/0-12-0-keyerror-3f9a`, and ChurchKit writes the report from that. For everything else, each part of [the report](work-files.md#report) has a flag of its own, like `--ran` and `--happened`. It goes out if the church has said yes to [reports](trouble.md#reporting-a-problem). | None | `report` |
| `report find --words WORDS` | Searches what others wrote. `report remove` takes one of the church's own down again. | None | New |

### What became of the others

| Before 0.12 | Why it's gone |
| --- | --- |
| `build` | What `make-website` was called before 0.8 |
| `remind` | Telling someone something is a step with `churchkit.notify`. Reminding whoever serves on a day comes later. |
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
| `config/people.yaml` | Its roles, what each one may do, and where its own list of people is | [Roles](church-files.md#roles) |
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
| `data/runs/<run>.json` | One flow at work on one record, named by its id | [Run](work-files.md#run) |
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

What has to run regularly, whatever flows a church has. [The agent](agent.md#the-schedule) explains it.

| Name | Cron | What the agent is told | What it's for |
| --- | --- | --- | --- |
| `every-morning` | `0 9 * * *` | Look after everything that ChurchKit has open, until there's nothing left that you can do now. Use the skill churchkit-flows. | Finds what got stuck or was forgotten: a flow that nobody went on with, a question without an answer, something in the outbox, a reply in the mailbox, a sign-in that has to be checked, a save that didn't work, a new version |

## Skills

> **Open:** [Which skills are there exactly, and what does each one say?](open-questions.md#skills)

The names have `churchkit-` in front of them where the agent sees them, so that they don't get mixed up with skills of its own.

| Skill | When the agent uses it | Its commands |
| --- | --- | --- |
| `flows` | A flow has to run, one that the agent is responsible for is still open, or someone answers something that ChurchKit asked. [It's written out](agent.md#the-skill-for-flows) | `flow start`, `flow status`, `flow do`, `flow wait`, `flow redo`, `flow stop`, `task finished`, `task failed`, `message show`, `message sent`, `message failed`, `message answered`, `feedback add` |
| `writing-flows` | Someone wants something done every week, or done differently. First, it has the agent read what each tool needs and makes, and notice if the same piece of information can come from two steps. It asks who should approve what people will see, and what a step should wait for | `flow list`, `flow show`, `flow write`, `flow set`, `flow add-step`, `flow rename`, `flow put-away`, `tool list`, `tool show`, `change list` |
| `correcting` | Someone gives something, or says that a title, a name or a post is wrong. It shows what it is now and what it would be, and waits for a yes | `record new`, `record set`, `record unset`, `feedback add`, `transcript correct`, `topic rename`, `tool use` |
| `scheduling` | A command says that something has to go on the schedule, or someone asks whether everything is on it. It uses the agent's own scheduled tasks, the ones that repeat and the ones that run once | `schedule show`, `schedule set`, `schedule updated`, `schedule started` |
| `ingesting` | Someone hands over a recording, or old ones should be brought in. ChurchKit goes through a folder by itself. The agent only gets the ones that need an answer | `tool use`, `tool show`, `provider list`, `message answered` |
| `finding` | "When did we last preach on Romans?" "Who approved that?" | `record find`, `record show`, `log show`, `log add` |
| `using-tools` | Someone wants one thing done, like one clip or this week's bulletin. What there is to know about each tool is in the tool itself | `tool use`, `tool list`, `tool show`, `record find`, `message new` |
| `outbox` | Something hasn't gone out, or shouldn't | `outbox list`, `outbox show`, `outbox send`, `outbox drop` |
| `providers` | A website, a mailbox or a key has to be connected, or has stopped working | `provider list`, `provider add`, `provider set`, `provider check`, `provider off` |
| `questions` | Someone should be asked or told something, or a message has come in | `message list`, `message new`, `message answered`, `permission check`, `tool use` |
| `people` | Someone new, a new address, a role, or "Can Sam ask for that?" | `person list`, `person add`, `person change`, `role list`, `role add`, `role change`, `permission list`, `permission check`, `change list` |
| `look` | How something looks | `look status`, `look show`, `look begin`, `look add`, `look remember`, `look approve` |
| `building` | The church needs something that ChurchKit doesn't have, or asks what else it can do. It looks first at what others have shared | `report find`, `report send`, `tool show`, `field write`, `check` |
| `trouble` | Something failed | `flow status`, `worker show`, `provider check`, `check`, `report send` |
| `setup` | ChurchKit is new here, or this agent is | `setup next`, `setup run`, `check`, `provider add`, `setting set` |
| `updates` | There's a new version | `version show`, `version update`, `version updated`, `change list`, `check` |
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
| `podcast` | `sermon` | Every morning, it takes the next new episode of the church's podcast: a transcript, a summary and a page, and it can go to YouTube too | `website`, `podcast-to-video` |
| `archive` | `sermon` | A folder of old recordings, a few at a time | `archive` |
| `fill-gaps` | `sermon` | Sermons that are here already, and lack a transcript, a summary or a picture | `fill-gaps` |
| `clips` | `sermon` | A few short clips from one sermon, each with a yes of its own. A task on the schedule posts them | New |
| `service` | `service` | The order of service, a bulletin and slides | `service` |
| `songs` | `church` | The church's songs, brought in from where they're kept | `songs` |
| `new-look` | `church` | The whole website made again, after the church's look changed | New |

## Messages

> **Open:** [What exactly does each message say?](open-questions.md#messages)

The words of everything that ChurchKit writes to people. What's in braces is filled in. If a blank is empty, its line is left out. The subject is only for a mailbox.

**A message that asks something has a table:** each answer, what the agent hands in as `--meaning`, and what it does. Each of them belongs to [a kind of question](work-files.md#question). An answer that's none of these is `unclear`, and the person is asked once more. Answers have numbers, and things have letters. If an answer isn't offered this time, the others are counted anew, so there's never a gap. [The question's file](work-files.md#question) keeps what each number meant in that message. Without an answer, nothing happens, apart from [reminders and the next person](approvals.md#when-nobody-answers). A message without a table only tells something.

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
> {if it shows several things: Each one has a letter, and each answer a number. So "A 1, B 2: shorter" is a yes to A, and B is made again.}
> 1 - Yes. It's then used for {what comes next}
> 2 - No, try again. Tell me what should be different
> 3 - No, {what a cancel would stop, like "don't post this sermon"}
>
> This {field} doesn't go out without a yes.

**Kind of question:** `approval`

| They say | Meaning | What it does |
| --- | --- | --- |
| 1, or a clear yes. If there are several, "A 1" | `yes` | It's saved with the version that they saw. When there are enough, the step is done |
| Only a number, and the message shows several things | `unclear` | Nothing counts yet. The agent asks which one is meant |
| "A and C", if there are several to choose from, like parts of a sermon | `yes` | With `--chose A --chose C`: those are made. The others are passed over |
| 2, or what should be different | `change` | Their words are kept with that version, and the step does it over |
| 3, or a clear cancel | `stop` | It's canceled, and so is what can't be done without it. They hear what was stopped |
| Yes, with the exact words that should be there | `yes` | The words are put in, and that version has their yes |

### approval-again

**When:** It was made over because someone wanted something different. **To:** whoever the step names, and whoever wanted it different.

> **The new {field} for {record}**
>
> Here's the new {field} for {record}. {who} asked for this: "{note}"
>
> {what it is, whole}
>
> Is it okay now?

It's the same question as in [`approval`](#approval), with the same answers.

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

### still-open

**When:** The message that they got was about several things, and only some of them are settled. It takes the place of `change-asked`, `changed-meanwhile`, `settled` and `not-needed-anymore`. **To:** everyone who still has something to answer.

> **Part of it is settled: {record}**
>
> About my last message on {record}:
>
> {what is settled, each with its letter and why, like "B, the open gate: John Carter asked for a change. You'll get the new one when it's ready."}
>
> {what is still open, like "A, the lost sheep, and C, the hired hand, still need your answer."}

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

It's the same question as in [`approval`](#approval), with the same answers.

### find-out

**When:** The rule says `can_approve` is false. **To:** someone who can find out, and can't approve.

> **Could you ask {who}?**
>
> Hi {name}! This is the AI agent that helps {church}. I need an answer from {who}, and I haven't been able to reach them.
>
> {the question, as it was asked}
>
> Could you ask them, and tell me what they say, in their own words? You don't have to decide it yourself.

**Kind of question:** `approval`

| They say | Meaning | What it does |
| --- | --- | --- |
| What the other person said | `found` | It's shown to whoever may say yes. It isn't a yes yet |
| They can't find out | `no` | The next one is asked, or an admin |

### found-out

**When:** Someone who can't approve brought back an answer. **To:** whoever may say yes to it.

> **{who} says: {record}**
>
> {who found out} asked {who} about the {field} for {record}. This is what came back: "{words}"
>
> Is that a yes for you, too?

It's the same question as in [`approval`](#approval), with the same answers.

### reminder

**When:** A day has gone by without an answer, and the step doesn't say what happens then. **To:** whoever was asked.

> **Still waiting: {record}**
>
> Hi {name}, I still need your answer about the {field} for {record}. Is it okay as it is?

It's the same question as in [`approval`](#approval), with the same answers.

### reminder-missing

**When:** The same, for something that's missing or that someone has to choose. **To:** whoever was asked.

> **Still missing: {record}**
>
> Hi {name}, for {record}, I still need {what was asked for}. Do you have it, or do you know who does?

It's the same question as in [`missing`](#missing), with the same answers.

### not-clear-to-me

**When:** The answer isn't clear, or it's from their own AI and not from them. **To:** whoever answered.

> **One more question: {record}**
>
> Thanks, {name}. I'm not sure I understood you. Is the {field} for {record} okay the way it is, or should something be different?

It's the same question as in [`approval`](#approval), with the same answers.

### which-one-counts

**When:** A yes and a no came in from the same person at about the same time. **To:** whoever answered.

> **Yes or no? {record}**
>
> Hi {name}, I got a yes and a no from you about the {field} for {record}. Which one counts?

**Kind of question:** `approval`

| They say | Meaning | What it does |
| --- | --- | --- |
| The yes | `yes` | That one counts, and the other one doesn't |
| The no | `change` | The same, the other way around |

### change-or-cancel

**When:** Someone said no to something that's about to go out, and didn't say what they mean. **To:** whoever answered.

> **Change it, or don't send it? {record}**
>
> Thanks, {name}. What should I do with {what it is} for {record}?
>
> Reply with a number, or in your own words:
> 1 - Change something first. Tell me what
> 2 - Don't send it at all

**Kind of question:** `approval`

| They say | Meaning | What it does |
| --- | --- | --- |
| 1, and what to change | `change` | It's held, corrected, and shown again |
| 2 | `stop` | It's dropped from the outbox |

### really-cancel

**When:** It sounds as if someone wants to cancel something, and it isn't clear whether they do, or how much. **To:** whoever wants to cancel.

> **Should I cancel it? {record}**
>
> Just to be sure, {name}. What should I cancel for {record}?
>
> Reply with a letter, or in your own words:
> A - Only {what it is}
> B - Everything that hasn't gone out yet
> C - Nothing. Go on as planned
>
> This is out already, and stays: {what's posted, and where}.

**Kind of question:** `choose`

| They say | Meaning | What it does |
| --- | --- | --- |
| A | `found` | With `--chose A`: only that one is dropped |
| B | `found` | With `--chose B`: the flow is stopped, and everything of it that hasn't gone out is dropped |
| C | `found` | With `--chose C`: nothing is canceled, and what they were asked before is still open |

### nobody-answered

**When:** Everyone was asked, and the yeses that are needed didn't come. After that, once a week. **To:** an admin.

> **Nobody has answered: {record}**
>
> I still don't have the answer about the {field} for {record}. I asked {who, how and when}. {whom a yes goes over, like "John Carter and Paul Reed turned the last one down. If you say yes, that goes over both of them."} You can say yes or no yourself, or tell me who else to ask. Until then, it waits.

**Kind of question:** `approval`

| They say | Meaning | What it does |
| --- | --- | --- |
| Yes | `yes` | It counts, and the step is done. If the message says whom it goes over, it's handed in with `--override` |
| What should be different | `change` | The step does it over |
| No, not at all | `stop` | It's canceled |
| Someone else to ask | `found` | That person is asked. Their yes counts if the admin says so |

### too-few-people

**When:** Fewer people can be reached than yeses are needed. **To:** an admin.

> **I can't reach enough people: {record}**
>
> The {field} for {record} needs {how many} yeses, and I can only reach {who}. You can say yes yourself, or tell me who else to ask.

It's the same question as in [`approval`](#approval), with the same answers.

### changed-their-mind

**When:** Someone says no, or wants a change, after it went out. **To:** whoever wants it different, and an admin.

> **It's already up: {record}**
>
> {who} wrote about the {field} for {record}: "{words}"
>
> It's already up: {link}. Should I change it there, or hide it?

**Kind of question:** `held`

| They say | Meaning | What it does |
| --- | --- | --- |
| Change it there, and what it should say | `change` | `change-post` brings the new words. It takes someone who has the permission `post` |
| Hide it | `stop` | `hide-post` hides it. That takes the same permission |
| Leave it | `no` | It stays the way it is |

### not-one-of-us

**When:** An answer came from an address that isn't saved for anyone who was asked. **To:** an admin.

> **An answer from someone else: {record}**
>
> I got an answer about the {field} for {record} from an address that I don't know. It says that it's from {who it says}. I haven't counted it. If it really is, tell me, and I'll save the address.

**Kind of question:** `confirm`

| They say | Meaning | What it does |
| --- | --- | --- |
| It really is them | `yes` | The address is saved for that person, and then what they wrote counts |
| It isn't | `no` | It doesn't count, and the log says so |

### answered-unasked

**When:** Someone whom ChurchKit knows answered, and wasn't asked. **To:** an admin.

> **Someone else answered: {record}**
>
> {who} wrote about the {field} for {record}: "{words}"
>
> I hadn't asked {who}, so I haven't counted it. Should I ask {who} from now on?

**Kind of question:** `confirm`

| They say | Meaning | What it does |
| --- | --- | --- |
| Ask them from now on | `yes` | The flow is changed, and [shown first](people.md#how-a-change-waits-for-its-yes) |
| No | `no` | Nothing changes |

### missing

**When:** A person has to give something, and no step is left that could make it. **To:** whoever `missing` names.

> **What I still need: {record}**
>
> Hi {name}! This is the AI agent that helps {church}. For {record}, I still need {the fields}. Could you send me that? If you only know part of it, send me that part.

**Kind of question:** `missing`

| They say | Meaning | What it does |
| --- | --- | --- |
| What's missing, or a part of it | `found` | It's saved as given by that person. What's still missing is asked again |
| They don't have it | `no` | The next person is asked, or an admin |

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

**Kind of question:** `help`

| They say | Meaning | What it does |
| --- | --- | --- |
| 1, with the file or its name | `found` | It's saved with the sermon, and the flow goes on |
| 2 | `now` | ChurchKit looks again right away |
| 3 | `stop` | The flow is stopped for this sermon |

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

**Kind of question:** `confirm`

| They say | Meaning | What it does |
| --- | --- | --- |
| Who it is | `found` | They're saved as a person, and the recording goes the usual way |
| It's not for the church | `no` | It's left where it is |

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

**Kind of question:** `confirm`

| They say | Meaning | What it does |
| --- | --- | --- |
| 1 | `yes` | It's saved there |
| 2, and which one | `change` | It's shown again, with the other one |
| 3 | `no` | Nothing is done |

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

**Kind of question:** `confirm`

| They say | Meaning | What it does |
| --- | --- | --- |
| 1 | `yes` | Exactly what was shown is done |
| 2, and what's right | `change` | What's right is handed in with it, like `--passage "John 10:1-20"`. It stays [the same question](approvals.md#how-the-command-holds-to-it), and the new change is shown to them |
| 3 | `no` | Nothing is changed |

### may-they

**When:** Someone asked for something that they may not do. **To:** an admin.

> **Is this okay? {who} asked for something**
>
> {who} asked me for something that isn't theirs to change: "{words}"
>
> This is what it would do: {what would change, as it is now and as it would be}
>
> Reply with a number, or in your own words:
> 1 - Yes, do it
> 2 - Not quite. Tell me what's different
> 3 - No
>
> I won't do anything until you say so.

**Kind of question:** `confirm`

| They say | Meaning | What it does |
| --- | --- | --- |
| 1 | `yes` | It's done, and whoever asked for it [hears that](#request-done) |
| 2, and what's right | `change` | What's right is handed in with it, like `--passage "John 10:1-20"`. It stays [the same question](approvals.md#how-the-command-holds-to-it), and the new change is shown to them |
| 3 | `no` | Nothing is done, and whoever asked for it [hears that](#request-turned-down) |

### request-done

**When:** Something that someone asked for in a message is done. **To:** whoever asked for it.

> **Done: {record}**
>
> Hi {name}! What you asked for is done: {what was changed}.

### request-turned-down

**When:** An admin said no to something that someone asked for. **To:** whoever asked for it.

> **Not done: {record}**
>
> Hi {name}! You asked me for this: "{words}" {who} said no to it, so I haven't done anything.

### request-closed

**When:** Nobody has answered for a week, so what someone asked for isn't done. **To:** whoever asked for it.

> **Closed: {record}**
>
> Hi {name}! You asked me for this: "{words}" I haven't had the answer that I needed from {who} for a week, so I've closed it. Nothing was changed. If you still want it, tell me again.

### which-one

**When:** Two recordings, services or songs could be right. **To:** whoever `missing` names.

> **Which one is it? {record}**
>
> Hi {name}! This is the AI agent that helps {church}. For {record}, there are two that could be right, and I don't want to guess:
>
> {the choices, each with a letter}
>
> Which one is it?

**Kind of question:** `choose`

| They say | Meaning | What it does |
| --- | --- | --- |
| One of them | `found` | With `--chose`: the tool begins again with that one |
| None of them | `no` | It's as if none had been found, and the step goes on looking |

### opinion

**When:** Someone wants to know what they think. **To:** whoever is asked.

> **A question for you**
>
> Hi {name}! This is the AI agent that helps {church}. I have a question for you.
>
> {the question}
>
> Just reply in your own words. Nothing is posted because of your answer.

**Kind of question:** `plain`

| They say | Meaning | What it does |
| --- | --- | --- |
| Anything | `found` | It's kept with the question, and whoever wanted to know hears it |

### decision

**When:** The church decides something. **To:** everyone who decides.

> **Your yes or no**
>
> Hi {name}! This is the AI agent that helps {church}. I need a yes or a no from you, and from {who else decides}. It's about this:
>
> {the exact words}
>
> If you'd like it to be different, tell me how. Everyone then sees the new version before it counts.

**Kind of question:** `decision`

| They say | Meaning | What it does |
| --- | --- | --- |
| Yes | `yes` | It counts for exactly those words |
| Yes, but different | `change` | Everyone gets the new version |
| No | `no` | It isn't decided. The owner hears how it came out |

### day-passed

**When:** Something had a day to go out, and nothing ran on that day. **To:** whoever `missing` names.

> **When should it go out? {record}**
>
> {record} was supposed to go out on {day}, and it didn't. It's ready. When should it go out?

**Kind of question:** `missing`

| They say | Meaning | What it does |
| --- | --- | --- |
| A new day | `found` | It's saved as `goes_out`, and it goes out then |
| Not anymore | `stop` | It's dropped |

### test

**When:** The first thing a tool of a provider has posted. **To:** an admin.

> **Does this look right? The first post on {provider}**
>
> This is the first one that I've posted on {provider}: {link}. {who can see it}
>
> Does everything look right? If it does, {what happens to it now}, and from now on they go out by themselves.

**Kind of question:** `test`

| They say | Meaning | What it does |
| --- | --- | --- |
| It looks right | `yes` | It's made public or taken down, as the message says. From now on, the others go out by themselves |
| What's wrong | `change` | It's corrected, and shown again |
| It shouldn't be there | `stop` | It's hidden. The others still wait for a test |

### test-waits

**When:** Something is ready to go out with a tool that hasn't had its test. **To:** an admin.

> **May I post the first one? {provider}**
>
> {what it is} for {record} is ready, and it would be the first one that I post on {provider}. {who can see it at first}
>
> May I send this one, so that you can look at it? Until you've seen one, the others wait.

**Kind of question:** `test`

| They say | Meaning | What it does |
| --- | --- | --- |
| Yes | `yes` | This one is posted as [the test](tools.md#the-test) |
| No | `no` | It waits, and so do the others |

### send-again

**When:** Something that went out by email was made again. **To:** whoever approves it, or an admin.

> **The old one has gone out: {record}**
>
> There's a new {field} for {record}, because {why}. The old one went out by email to {who has it}. Should I send them the new one?

**Kind of question:** `confirm`

| They say | Meaning | What it does |
| --- | --- | --- |
| Yes | `yes` | The new one goes to the same people |
| No | `no` | Nobody gets it. The old one stays the last that they have |

### hello

**When:** They've been written down. **To:** someone who will be asked for something, and is new or has a new address.

> **Hello from the AI agent that helps {church}**
>
> Hi {name}! This is the AI agent that helps {church}. I may write to you here when the church has a question for you. Could you write back a word or two, so I know that this reaches you?

**Kind of question:** `plain`

| They say | Meaning | What it does |
| --- | --- | --- |
| Any friendly word | `found` | `answered` is filled in for that way of reaching them. It isn't a yes to anything, and nobody is reminded if no answer comes |

### change-waits

**When:** A flow, a setting, a person or something in `custom/` was changed. **To:** whoever may say yes to it.

> **Is this change okay? {what}**
>
> {who} changed {what}. Here's what would be different:
>
> {each difference}
>
> {what is still waiting for someone's yes because of what would be taken out, like "The picture of The Good Shepherd is still waiting for John Carter."}
>
> Reply with a number, or in your own words:
> 1 - Yes. {what is still waiting, like "The picture"} goes on waiting
> 2 - Yes, and let it go out without that yes
> 3 - No
>
> Until you say yes, {what happens until then}.

**Kind of question:** `change`

| They say | Meaning | What it does |
| --- | --- | --- |
| Yes | `yes` | The change counts from now on. What was already waiting for someone's yes goes on waiting |
| Yes, and let it go out without that yes | `yes` | With `--override`: the change counts, and what the message names goes out without that yes. It's only offered to someone who has the permission `override` |
| No | `no` | The file goes back to what it was |
| What should be different | `change` | The change is corrected and shown again |

### new-admin

**When:** The only admin was gone, and someone else was made one. **To:** everyone with a role.

> **{new admin} now decides about ChurchKit**
>
> {who} can't be reached anymore, so {new admin} now decides about how ChurchKit works here. The reason: {why}. If that isn't right, tell me.

### provider-broke

**When:** A provider stopped working. As long as it's broken, once a week after that, with what's waiting by then. **To:** whoever `problems` names.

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
> Hi {name}! I usually delete a recording a week after it's posted. {record} isn't posted anywhere, so what I have may be the only copy. If it's deleted, nobody can bring it back. It takes up {size}. I won't delete it unless you say so.
>
> Reply with a letter, or in your own words:
> A - Keep it
> B - Send a copy to {a folder that's set up}, then delete it here
> C - Delete it

**Kind of question:** `choose`

| They say | Meaning | What it does |
| --- | --- | --- |
| A | `found` | With `--chose A`: it's kept, and nobody asks again |
| B | `found` | With `--chose B`: it's copied there. It's deleted here once ChurchKit has seen the copy |
| C | `found` | With `--chose C`: it's deleted, and the log says who said so. Without this answer, it never is |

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

**Kind of question:** `look`

| They say | Meaning | What it does |
| --- | --- | --- |
| It's there | `found` | The entry is closed as `there`, with `--link` if they give one |
| It isn't there | `no` | The entry is `waiting` again, keeps [that a person has looked](outbox.md#when-a-person-says-go-ahead), and is sent |

### wrong-there

**When:** A post is up, something about it is wrong, and it can't be corrected from here. **To:** whoever `problems` names.

> **Something isn't right with a post: {record}**
>
> {record} is up on {provider}: {link}. But {what's wrong}, and I can't change that from here. Could someone correct it there?

**Kind of question:** `do`

| They say | Meaning | What it does |
| --- | --- | --- |
| It's corrected | `now` | ChurchKit looks again |
| Leave it | `no` | It stays as it is, and nobody asks again |

### gone-there

**When:** A post isn't there anymore. **To:** whoever `problems` names.

> **A post is gone: {record}**
>
> The post of {record} isn't on {provider} anymore. Did someone take it down on purpose? If so, I'll leave it. If not, I can post it again.

**Kind of question:** `look`

| They say | Meaning | What it does |
| --- | --- | --- |
| Yes, on purpose | `yes` | It's left, and the link is taken off the record |
| No | `no` | It's put in the outbox again. ChurchKit looks once more before it's sent |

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

**Kind of question:** `held`

| They say | Meaning | What it does |
| --- | --- | --- |
| 1 | `yes` | It's sent. The entry keeps [that they settled this](outbox.md#when-a-person-says-go-ahead) |
| 2, and what to fix | `change` | It's corrected, and gets every yes again that it needs |
| 3 | `stop` | It's dropped |

### clip-changed

**When:** The transcript now says something else in a clip that hasn't gone out, and nobody corrected it on purpose. **To:** whoever approved it, or an admin.

> **Please look at a clip: {record}**
>
> The words in the clip {record} changed. It said: "{before}" Now it says: "{now}"
>
> It isn't going out until someone has looked. Is it still okay?

**Kind of question:** `held`

| They say | Meaning | What it does |
| --- | --- | --- |
| It's still okay | `yes` | The yes counts for what it says now, and it can go out. The entry keeps that |
| What should be different | `change` | The clip is made again, and shown |
| Don't use it | `stop` | The clip is canceled |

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

### nobody-has-that-role

**When:** A flow or a setting names a role that nobody has. **To:** an admin.

> **Nobody is "{role}" anymore**
>
> {what} asks for a yes from {role}, and nobody has that role anymore. Who should I ask instead?

**Kind of question:** `missing`

| They say | Meaning | What it does |
| --- | --- | --- |
| Who to ask | `found` | The flow or the setting is changed, and shown first |
| Nobody | `no` | It stays, and an admin is asked each time |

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

**Kind of question:** `held`

| They say | Meaning | What it does |
| --- | --- | --- |
| Yes, and for which day | `yes` | The agent starts it for that day |
| No | `no` | It isn't made up |

### long-gap

**When:** Nothing has run for more than 7 days. **To:** the owner.

> **What still matters?**
>
> I haven't worked on anything since {day}. Before I go on, I'd like to know what still matters. I haven't sent anything.
>
> {a list with letters: what's waiting to go out and the day it's from, which flows were still open and what they were waiting for, and what should have started and didn't}
>
> Reply with the letters that I should still do, or in your own words. I'll drop the rest.

**Kind of question:** `held`

| They say | Meaning | What it does |
| --- | --- | --- |
| The letters that still matter | `yes` | With `--about`, once for each: it goes on |
| The rest | `no` | It's dropped |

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
| `find-clips.why` | `churchkit record set`, after the clip has begun |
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
| `remind.role` | Gone for now. Asking or reminding whoever serves on a day comes later |
| `remind.title` | `to`, like `role.deacon` |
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
| `config/requests.toml` | Permissions, in `config/people.yaml` and on each person. If someone asks for what they may not do, an admin is asked. `through` is gone: a request counts if it comes from an address that's saved for that person |
| `config/who-may.toml` | Roles and their permissions, in `config/people.yaml`. `missing` is in `config/church.yaml`, `approve` is on each step of a flow, and `approve_design` is the permission `change-look` |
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
| `ahead` | The same, for a flow that makes clips. Each clip gets the field `ahead` from it |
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
| `titles` of a person | `roles`. A person can have several, so nothing counts as something else anymore |
| `role` in `serving` | `does` |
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
| `who` | Everyone with a role, or one person. | `role.` with a role from the church's list, or `person.` with a person's id, like `role.elder` |
| `anyone` | One or several: roles, people, or both. Any of them will do. | A list like `[role.elder]` or `[role.elder, person.ada-vale]` |
| `person` | One person. | `person.` and their id, like `person.john-carter` |
| `permission` | Something that a person can be allowed to do. | A [permission](people.md#permissions), like `run-flow`, or `change-` and a kind of record, like `change-sermon` |
| `record` | One certain record. | Its kind, a slash and its id, like `sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6` |
| `thing` | One certain thing that ChurchKit keeps: a record, a flow, a provider, a setting. | Its kind, a slash and its id, like `sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6` or `provider/main-channel` |
| `field` | A field, with the kind of record in front. | The kind of record, a dot and the field, like `sermon.passage` |
| `step` | A step of the same flow. | `step.` and its name, like `step.level` |
| `tool` | Who does it, and what. | The id of a configured provider, a dot and one of its tools, like `whisper.transcribe` |
| `command` | A command, word by word. What stands in capitals is filled in. | A list of words, like `["churchkit", "flow", "status"]` |
| `by` | Who or what did it. | `person`: Somebody at the church<br>`agent`: The church's agent<br>`helper`: A helper<br>`tool`: Code, with no AI and no person<br>`hand`: Someone changed the file, and ChurchKit doesn't know who |
| `letter` | The letter of one thing in a message that shows several. The first one is `A`. After `Z` comes `AA`. | A capital letter, like `A` |
