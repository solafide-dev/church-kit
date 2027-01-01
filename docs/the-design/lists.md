<!-- Made by spec/make.py. Change what it's made from in spec/, and not this page. -->

# Lists

The commands, the files, the schedule, the skills, the example flows and the messages, what became of everything from before 0.12, and the small shapes that are used everywhere.

> **Proposed.** All of these lists are a first draft, apart from how a command is made.

## Commands

Each one is typed after `churchkit`. `--help` after any of them says more. [Those about a flow](running.md#what-a-command-answers) answer with JSON, and with `--plain` in plain text. The others print something to be read, and with `--json` the data. Every command also takes `--church FOLDER`, to work with another church's folder, like a copy to try something on.

**How they're made:** a thing, what to do with it, one id at most, and everything else with a full name. What the agent says has happened is in the past tense, like `task finished` and `message sent`.

**Who said it** is in `--from`, like `--from person.john-carter`. Without it, it was said in the agent's main chat, and that counts as an admin's. It's written down as [`system`](people.md#the-admins), because nobody has said which person it was. What the agent does on its own, with nobody asking for it, is `--from agent`. If it came in a message, three more flags say from where: `--by` is the way, like `gmail`, `--address` is the address or the name that it came from there, and `--message-id` is the id of the message. All of them go with every command. A command that changes something for someone who wrote a message does nothing without them, or if the address isn't one that's saved for that person. ChurchKit compares the address with the ones that are saved for that person. If it isn't one of them, it doesn't count. What's said in the main chat, the agent itself with `--from agent`, and the schedule need none of the three.

**If it was time for it,** `flow start` and `tool use` take `--from schedule.NAME`, like `--from schedule.post-a-clip`. [The schedule](agent.md#when-the-schedule-starts-something) says when that counts.

**The permission** is what that person has to have. `change-RECORD-KIND` stands for the kind of the record, like `change-sermon`. An admin has all of them. [People](people.md#permissions) says who has which.

**If a command changes something that someone asked for,** the agent shows them first what it is now and what it would be, because its instructions say so. [The command then does it](approvals.md#what-comes-in-without-being-asked).

### Flows

| Command | What it does | Permission | Before 0.12 |
| --- | --- | --- | --- |
| `flow list [--running]` | Lists the church's flows: what each one is for, when it last ran, and what's running on it. With `--running`, only the flows that are running now, with the id of each run. | None | `flows` |
| `flow show FLOW [--changed]` | Shows a flow as a table and a picture. With `--changed`, what a change would do. | None | `map`, `flows` |
| `flow start FLOW --record RECORD [--FIELD VALUE] [--from PERSON] [--for PERSON]` | Starts a flow on a record, and answers with the id of this run, like `7c31`. With `--record new`, it begins the record, with the fields that are given. If none are, the flow's first step has to bring one, and until then [the run has no record](flows.md#which-record-it-works-on). If the flow is running on that record already, it says where that run stands. If it was finished there, that run goes on from where it was, with the same id. If it was stopped there, it's the same, but [only a person has it go on](flows.md#a-flow-that-was-stopped-stays-stopped). If it had been stopped before it had begun, this only takes the stop off. From the schedule, this starts nothing for a stopped flow, and asks nothing. From the agent, for a recording that came in, it starts nothing either, and answers with the question to send. Either way, what the record has already isn't made again. Only for the church as a whole, each start is a new run, and what was made the last time doesn't count as done. No run waits for another one, and none ends another. If someone handed in a recording and no flow works on that sermon, [the agent starts one](approvals.md#whose-it-is-and-where-it-goes) with `--from agent`, and `--for` says whose recording it is. | `run-flow`, or none for the agent itself if someone handed in a recording for that sermon, and none for whoever stopped it there, or someone else with the same role | `start`, `run`, `join` |
| `flow status [RUN] [--picture]` | Says where a running flow stands, and what needs the agent now. Without an id, it's everything that's open. With `--picture`, it draws it. | None | `next`, `go`, `map` |
| `flow do RUN --step STEP [--record RECORD]` | Opens what the agent has to do for a step, and hands it over: an agent task, or messages to send. If the step works on several records, like the clips of a sermon, `--record` says which one. | None | `do` |
| `flow wait [RUN] [--at-most DURATION]` | Answers as soon as there's something for the agent, or when the flow is over. Without an id, it's about every flow and every question that's open. It never takes longer than `--at-most`, or than `waits` in `config/agent.yaml`. | None | New |
| `flow redo RUN --step STEP [--record RECORD] --reason WORDS [--from PERSON]` | Does a step over when nobody wants it different, like after a file was damaged. If the step works on several records, like the clips of a sermon, `--record` says which one. If someone wants it different, it's `feedback add`. | `run-flow`, or none for the agent itself | `do` |
| `flow stop RUN [--record RECORD] --reason WORDS [--from PERSON]` | Stops a running flow, until [someone who may has it go on](flows.md#a-flow-that-was-stopped-stays-stopped). It's also [for a finished one](flows.md#stopping-a-flow-thats-finished), even if all of what it made is out: that stays out, and the answer says where it is. If [the flow hasn't begun on a record yet](flows.md#stopping-a-flow-before-it-has-begun), it takes the flow's name in the place of the id, and `--record`. Then the schedule and the agent find it stopped. If there's no sermon or service for that day, one begins with its date. It takes what the flow still has in the outbox out of it, and [what the flow made and what hasn't gone out doesn't go out](flows.md#taking-a-sermon-off-a-flow). If someone said not to post this sermon, the agent [notes that on the sermon first](flows.md#taking-a-sermon-off-a-flow), with `record set`, and then runs this. | `run-flow` | `leave` |
| `flow hold RUN --reason WORDS [--from PERSON]` | Puts a flow on hold, also one that's finished, like one whose clips still wait for their day. Nothing of it goes out until it's let go, [whoever or whatever would send it](flows.md#when-a-flow-is-on-hold). If it works on a sermon, no clip of that sermon goes out either. What doesn't go out is still made. If the agent does it on its own, it's `--from agent`, and the admins hear it. If the agent holds it already and a person wants it held, this with `--from` and that person makes it theirs. | `run-flow`, or none for the agent itself | New |
| `flow let-go RUN [--reason WORDS] [--from PERSON]` | Lets a flow go that's on hold. What the agent held, it can let go itself, with `--from agent`, and it tells the same people what it found and did. What a person held, only a person lets go. | `run-flow`, or none for what the agent held itself | New |
| `flow write FLOW --file PATH [--from PERSON]` | Adds a flow, or puts a whole new version in its place, from a file. It's checked first. The agent shows the change and asks, and then runs this. | `change-flow` | New |
| `flow set FLOW [--step STEP] --field FIELD --value VALUE [--from PERSON]` | Changes one thing in a flow, or in one of its steps. `flow unset` takes it out. Both are checked first. | `change-flow` | New |
| `flow add-step FLOW --step STEP --tool TOOL [--SETTING VALUE] [--from PERSON]` | Adds a step, with the settings that its tool takes. `flow remove-step` takes one out. | `change-flow` | New |
| `flow rename FLOW --to NAME [--from PERSON]` | Gives a flow another name. Everything that's running on it moves along. | `change-flow` | New |
| `flow put-away FLOW [--from PERSON]` | Moves a flow that nobody needs to `flows/put-away/`. `flow bring-back` takes it out again. | `change-flow` | `flows` |

### What the agent does for a flow

| Command | What it does | Permission | Before 0.12 |
| --- | --- | --- | --- |
| `task list` | Lists the agent tasks that are open, and since when | None | New |
| `task show TASK` | Hands over an agent task again, and says where it stands | None | New |
| `task finished TASK` | Hands in an agent task. The answer is in the task's file. If something doesn't fit, it says what, and the task stays open. | None | `do` |
| `task failed TASK --because KIND --reason WORDS` | Says that an agent task couldn't be done. `--because` is `signed-out`, `refused` or `something-else`. It's only `signed-out` if the agent couldn't sign in again, and no admin had the code. `--reason` says at which step and what was there. | None | New |
| `message list [--for PERSON]` | Lists who was asked or told something, and whose answer is still open | None | `asked` |
| `message show MESSAGE` | Hands over a message again: to whom it goes, by which way, and what it has to say | None | New |
| `message sent MESSAGE [--message-id ID] [--words WORDS]` | Says that the agent has sent a message. `--message-id` is the id that it has there, if there is one. If the agent put it in its own words, `--words` is exactly what it sent. | None | New |
| `message failed MESSAGE --reason WORDS` | Says that a message couldn't be sent. ChurchKit takes the next way to reach that person, and the admins hear that and why. | None | New |
| `message answered MESSAGE --meaning MEANING --their-words WORDS [--from PERSON] [--brought-by PERSON] [--message-id ID] [--about FIELD] [--chose NUMBER] [--FIELD VALUE] [--ask WHO] [--override]` | Hands in what someone answered, word for word. Without `--about`, it's about all of it. If they said something different about one field, like the words for one page, it's run once for each, with `--about`. `--meaning` is one of `yes`, `no`, `change`, `found`, `now`, `later`, `stop` and `unclear`. Without `--from`, it's the person whom the message went to. If it was said in the main chat and nobody said who it was, it's `--from system`. If someone else brought their answer, `--brought-by` says who. It counts, and the log says so. If they were asked for something, like a title, each thing has a place of its own: `--title "The Good Shepherd"`. `--chose` says which number they took, and can be there several times. `later` fits every question: nothing changes, and it stays open. `stop` cancels exactly what the message says, or with `--about` only that one. The answer says what else falls away with it, and who now isn't told. If something that they were shown has changed since, the answer says so. If someone says "Not quite" to a request, what's right goes in the same way: `--meaning change --reach gmail=grace.lee@example.org`. After a no, `--override` decides it. If an admin says whom to ask instead, like about a flow that's stuck, it's `--meaning found`, and `--ask` says who: a person or a role. [They're asked the same thing](approvals.md#when-nobody-answers), and the log has both, who said so and who answered. | admin, and only with `--override` or `--ask` | `answer`, `pass` |
| `message new [--to PERSON] [--kind KIND] [--about THING] [--step STEP] [--record RECORD] [--words WORDS]` | Writes to someone in the way they're reached, and answers with what to send. Without `--kind`, it only tells them something, and it needs `--to` and `--words`. With `--kind`, it's one of [the messages](#messages) that the agent decides on: `help`, `stuck`, `noticed`, `trouble`, `code-needed`, `no-clip-ready`, `looks-off` for something that's too late, `clips-at-all`, `change-or-cancel`, `what-still-matters`, `is-this-the-one` or `is-this-the-change`. `help` goes to whoever the step names under `ask`. `what-still-matters` also makes a `looks-off` for each clip that waits. `clips-at-all` goes to whoever turned the clips down, and `change-or-cancel` to whoever said no, both with `--to`, and the last two to whoever asked for something. The others go to the admins. ChurchKit fills in what it knows, and `--words` is what only the agent knows, like why. `--about` says what it belongs to: a run like `run/7c31`, a record, a provider, or an entry like `outbox/c2d8`. If one step of a run is stuck, `--step` says which, and `--record` which record, if the step works on several. What's answered is then about that one only. If the message asks something, its numbered answers are in it, and the answer comes back with `message answered`. If the same question is open already, that one is brought up again. | None | `ask`, `tell` |
| `worker show WORKER [--log]` | Shows something that's running in the background, and how far it is. With `--log`, what it printed. `worker list` shows all of them. | None | New |

### The church's data

| Command | What it does | Permission | Before 0.12 |
| --- | --- | --- | --- |
| `record new KIND [--FIELD VALUE] [--from PERSON] [--message-id ID]` | Begins a record, like next week's sermon. The agent [shows it first](approvals.md#what-comes-in-without-being-asked) and asks. | `change-RECORD-KIND`, or none for the agent itself | `start` |
| `record show RECORD [--field FIELD]` | Shows a record: every field, who gave it, who said yes, and where it was posted | None | `show` |
| `record set RECORD --field FIELD --value VALUE [--file PATH] [--comment WORDS] [--from PERSON] [--message-id ID]` | Saves what a person said. The agent [shows what would change](approvals.md#what-comes-in-without-being-asked) and asks, and then runs this. `--comment` says what was mended, and why. It stays with the field. A file is given with `--file` in the place of `--value`. If the words are the agent's, even if it only improved someone's, it's `--from agent`. That never takes the place of what a person gave. A sermon's `public` and `not_to_be_posted` the agent never sets by itself. Part of a field has its name after a dot, like `lines.4.title`. | `change-RECORD-KIND`, or none for the agent itself. For a sermon's `public`, it's `post`. For its `not_to_be_posted`, it's `run-flow`, and to take that off, also none for whoever said it, or someone else with the same role | `set` |
| `record unset RECORD --field FIELD [--from PERSON] [--message-id ID]` | Takes a field off, so that a step can make it. The agent shows it first and asks. What a person gave, the agent never takes off by itself. For a sermon's `public` and `not_to_be_posted`, it takes what `record set` takes. | `change-RECORD-KIND`, or none for the agent itself | `unset` |
| `record find KIND [--words WORDS] [--FIELD VALUE] [--missing FIELD] [--ready-to-post PROVIDER] [--made-before VERSION]` | Looks for records. `--missing` finds those that lack a field, without an empty sermon [whose flow was stopped](flows.md#which-record-it-works-on), `--ready-to-post` those that have every yes they need and whose flow named that provider, so their words for it are there, without the ones that are posted there or in the outbox for it already, or hidden there, or [canceled](approvals.md#where-a-no-is-kept) as a whole or for every post that its flow names there, or whose flow or whose sermon's flow is on hold, or whose own flow was stopped, and `--made-before` those that an older ChurchKit made. One with a day of its own in `goes_out` is on the list with that day. A clip isn't left out because its sermon isn't out yet, was hidden or isn't to be posted. The list says so next to it, and [someone is asked](outbox.md#before-anything-is-sent) before it goes out. | None | `find`, `songs`, `clips` |
| `feedback add RECORD --field FIELD --their-words WORDS [--meaning MEANING] [--from PERSON] [--message-id ID]` | Says what someone wants different about something that was made. It's kept with that version, and the step that made it does it over. If it was canceled, this takes it up again. With `--meaning stop`, it says that one post, one clip or the sermon's page isn't to go out, [also if it isn't made yet and nobody was asked](approvals.md#where-a-no-is-kept). The field is the post, like `posts.church-page.post-message`, a clip's `video` for the whole clip, or a sermon's `public` for only its page on the website. On a sermon, `posts.church-page` is for everything of it that goes there, each of its clips too, also one that's begun later. What's in the outbox of it is taken out. `--meaning yes` takes it back. Without `--meaning`, it's `change`. | `change-RECORD-KIND`, or none if they were asked about it. With `--meaning stop`, it's `run-flow`. For something that was canceled, admin, or none for whoever canceled it | New |
| `log show [--about THING] [--since DATE]` | Shows what happened, with all of it or with one record, field or person | None | `show` |
| `log add --about THING --words WORDS` | Adds a note to the log | None | `note` |
| `transcript correct RECORD --wrong WORDS --right WORDS [--at SECONDS] [--from PERSON]` | Corrects a word in a transcript, and in the clips from it, everywhere or only `--at` one place. If someone asked for it, the agent shows it first and asks. [A misheard name](agent.md#when-something-looks-wrong) it corrects itself, with `--from agent`, and tells the admins. A clip that has its yes is held, and [someone is asked](#clip-changed). What's posted isn't changed. `transcript check` looks for gaps, `transcript put-back` with `--at` brings back a line that was left out, and `transcript try` with `--hint` shows whether a hint helps. | `change-sermon`, or none for the agent itself | `transcripts` |
| `service set-serving RECORD --does WORDS --name NAME [--from PERSON]` | Writes down who does something in a service, like the slides | `change-service`, or none for the agent itself | `serving` |
| `song same SONG --other SONG [--from PERSON]` | Says that two songs are the same, and puts them together. The first one stays, and gets what only the other one had. If their words differ, it asks whose count. `song different` says that they aren't the same. | `change-song` | `songs` |
| `topic rename TOPIC --to NAME [--from PERSON]` | Gives a topic another name, on the list and in every sermon that has it. `topic list` shows the church's list, `topic add` with `--group` puts one on it, and `--about` and `--synonym` say what it means and which other words there are for it. `topic change` changes that, with `--about`, `--add-synonym` and `--remove-synonym`. `topic remove` takes one off. | `change-sermon` | New |

### Tools, providers and the outbox

| Command | What it does | Permission | Before 0.12 |
| --- | --- | --- | --- |
| `tool list` | Lists every tool | None | `tools`, `tasks` |
| `tool show TOOL [--task]` | Shows a tool: its contract, and every setting with where it comes from. With `--task`, what the agent is asked. | None | `tool`, `tasks` |
| `tool use TOOL [--record RECORD] [--SETTING VALUE] [--from PERSON] [--message-id ID]` | Uses one tool, outside a flow. If it changes something, the agent shows it first and asks. If it would post a clip whose flow was stopped, it says so and why, and only posts it for an admin. | `post` if it sends something, or else `change-RECORD-KIND`, and none to hand in a recording | `use`, `make`, `send` |
| `provider list` | Lists every provider: those that are set up, and those that would work here | None | `providers` |
| `provider show ID` | Shows one, with its settings and everything that names it | None | `provider`, `place` |
| `provider add ID --provider PROVIDER [--from PERSON]` | Sets one up, step by step, under the id that the church's flows use for it. The last steps show that it works, like with a short test video that's deleted again. | `change-setting` | `provider` |
| `provider write NAME --file PATH [--from PERSON]` | Adds a provider of the church's own with its tools, or changes one, from a folder. It's checked first. `provider remove` takes it off. | `change-setting`, if it sends something | New |
| `runbook write TOOL --file PATH [--from PERSON]` | Puts a text of the church's own in the place of ChurchKit's instructions for an agent task. `runbook show` shows both, and `runbook remove` brings ChurchKit's back. | None | New |
| `provider set ID --field FIELD --value VALUE [--from PERSON]` | Changes one of its settings. `provider unset` takes one out. | `change-setting` | New |
| `provider check [ID]` | Checks one, or all that are due | None | `provider` |
| `provider off ID [--from PERSON]` | Turns one off. `provider on` turns it on again. | `change-setting` | `place` |
| `outbox list` | Lists what's waiting to be sent, and why. Apart from that, it shows the files that someone said not to send, with who said it. Their entries [stay as long as that counts](approvals.md#where-a-no-is-kept), and nothing about them is stuck. | None | New |
| `outbox show ENTRY` | Shows one thing that's waiting, exactly as it will go out | None | New |
| `outbox send [ENTRY] [--from PERSON]` | Sends what can be sent now. What code or a helper can send goes out in the background. For the rest, it hands over the messages, or opens one agent task. With an id, it's that one, also if it failed and is fixed now. What was there before [a gap](outbox.md#if-there-was-a-gap), or comes from a run from before it, is held: this leaves it, and says so. It also leaves every post and message whose words were written on an earlier day, whenever it was put in, and lists it, so that the agent [reads those words first](outbox.md#when-its-late-and-when-its-there-already). With its id, that one is sent. Something that a person said not to send is never sent without an id. With its id and `--from`, whoever said it, or an admin, takes that back, and it goes through every check again. For anybody else, the agent too, it's refused. | none. To take back a no, admin, or none for whoever said it | New |
| `outbox let-go --reason WORDS [--from PERSON]` | Lets go what's held because of [a gap](outbox.md#if-there-was-a-gap), if the gap doesn't matter. The agent does that on purpose, with `--from agent`, and the log keeps the reason. If it does matter, the agent asks with `message new --kind what-still-matters`, and each thing is let go by the answer about it. | `run-flow`, or none for the agent itself | New |
| `outbox drop ENTRY --reason WORDS [--from PERSON]` | Takes something out before it goes. That's a no, and [it's kept](approvals.md#where-a-no-is-kept): no flow, no task and no `tool use` picks it up again. Only whoever said it, or an admin, takes it back. An entry is for one post with one provider, so only that one is canceled. | `run-flow` | New |

### People and what they may do

| Command | What it does | Permission | Before 0.12 |
| --- | --- | --- | --- |
| `person list [--asked] [--picture]` | Shows who's who. With `--asked`, who's asked what, for all flows and all changes. With `--picture`, it draws it. | None | `people`, `who`, `map` |
| `person show PERSON` | Shows one person: their roles, how they're reached, and everything they may do, with where it comes from | None | New |
| `person add --name NAME [--role ROLE] [--reach WAY=ADDRESS] [--from PERSON]` | Writes someone down. Their id is made from the name. `--role` and `--reach` can be there several times. | `change-person`, and everything that the new person would get | `people` |
| `person change PERSON [--name NAME] [--add-role ROLE] [--remove-role ROLE] [--add-permission PERMISSION] [--remove-permission PERMISSION] [--add-reach WAY=ADDRESS] [--remove-reach WAY] [--first-reach WAY] [--every-way VALUE] [--add-called NAME] [--remove-called NAME] [--from PERSON]` | Changes someone. `--first-reach` says which way is tried first, and the others stay in their order. `--every-way` is `true` or `false`: whether they're asked by every way at the same time. `--add-called` adds another name that the church uses for them, like "Pastor John". Nobody can give what they don't have themselves. | `change-person`, and everything that the other person may do or would get. None for someone's own address, by a way that already worked | New |
| `person remove PERSON [--from PERSON]` | Takes someone off. | `change-person`, and everything that the other person may do | New |
| `person import --file PATH [--from PERSON]` | Brings in a list of people from a table | `change-person` | `people` |
| `person find --words WORDS` | Looks someone up in the list that the church keeps somewhere else, and keeps nothing of it | None | `people` |
| `role list` | Lists the church's roles, what each one may do, and who has it. `role show` has the details of one. | None | New |
| `role add ROLE --called NAME [--permission PERMISSION] [--from PERSON]` | Adds a role. `--permission` can be there several times, or not at all. | `change-person`, and every permission that is given | New |
| `role change ROLE [--called NAME] [--add-permission PERMISSION] [--remove-permission PERMISSION] [--from PERSON]` | Changes a role. `role remove` takes one off the list, after it has shown who has it and which flows ask it. | `change-person`, and every permission that the role has or gets | New |
| `permission list` | Lists every permission: what it allows, which commands take it, and who has it | None | New |
| `permission check PERMISSION --from PERSON` | Says whether someone may do something, and whether the message came from them. | None | `may`, `requests` |
| `change list` | Lists every change that waits for a yes: what someone without the permission asked for, and what was changed by hand in the file of a flow, a setting, a person, a skill or a rule of the church's own, or a provider of its own that sends something. `change show` has the details of one. | None | `agree` |

### The church's settings and what it adds

| Command | What it does | Permission | Before 0.12 |
| --- | --- | --- | --- |
| `setting list [--of PART]` | Lists every setting, what it is now, and what it could be. `--of` is `church`, `people`, `agent` or a tool, like `churchkit.make-title-card`. | None | New |
| `setting show SETTING` | Shows one: what it does, what it is, where that comes from, and what it could be | None | New |
| `setting set SETTING --value VALUE [--from PERSON]` | Changes a setting, like `church.time_zone`, `people.look_up_in`, `agent.waits` or `churchkit.make-title-card.way`. It's checked first. The agent shows the change and asks. `setting unset` takes it out, so that what ChurchKit comes with counts again. | `change-setting` | New |
| `field list [--kind KIND]` | Lists every field of every record, with what can be written in it. `field show` has the details of one. | None | `pieces` |
| `field write FIELD --file PATH [--from PERSON]` | Adds a field of the church's own, or changes one. `field remove` takes it off. It's the same with `kind write` for a kind of record, and with `block write` for a block of the bulletin, whose schema is next to its file. Each of them has `list`, `show` and `remove`. They send nothing, so they take no permission. | None | New |
| `rule write RULE --file PATH [--from PERSON]` | Adds a rule of the church's own, or changes one. It takes a permission, because a rule changes what goes out. `rule list` shows all of them, `rule show` one, and `rule remove` takes one off. | `change-setting` | New |
| `skill write SKILL --file PATH [--from PERSON]` | Adds a skill of the church's own, or changes one, and links it to where the agent looks. Each change takes an admin's yes. `skill list` shows all of them, `skill show` one, and `skill remove` takes one off. | admin | New |
| `schedule show` | Lists everything that should be on the agent's own schedule: when, and with which words. It says first what's new or has changed, and what didn't start. | None | New |
| `schedule set NAME [--cron CRON] [--at MOMENT] [--about RECORD] [--prompt WORDS] [--from PERSON]` | Adds a task to that list, or changes one. `--about` names the record that the task is about, like a retreat. If that record's date changes, `needs_you` says so. It also says so if a record of the church's own kind has a date, a flow works on that kind, and [no task names it](agent.md#what-should-be-on-it). `schedule remove` takes one off. | `change-flow`, or none for the agent itself if `needs_you` says that a record with a date has no task yet, or that its task has to move | New |
| `schedule updated [NAME]` | Says that the agent's own schedule matches the list now, for one task or for all of them | None | New |
| `schedule started NAME` | Says that a task on the schedule has started. That's how ChurchKit notices one that didn't, and for the next 24 hours, [`--from schedule.NAME`](agent.md#when-the-schedule-starts-something) counts for that task. If it's late, it says since when, and the agent decides what to do. | None | New |
| `look status` | Says how far the church's look is. `look show` shows it, `look begin` with `--design` starts from one that comes along, `look add` with `--file` and `--license` adds a font or a picture, and `look remember` with `--words` keeps what the church said about it. | None | `design` |
| `look approve [--from PERSON] [--message-id ID]` | Saves the yes to the church's look | `change-setting` | New |

### ChurchKit itself

| Command | What it does | Permission | Before 0.12 |
| --- | --- | --- | --- |
| `check` | Reads everything, says what's wrong, and changes nothing | None | `check`, `checks` |
| `repository save [--words WORDS]` | Saves to the church's repository now | None | `save` |
| `repository fetch` | Brings in what others saved, like someone who changed something on GitHub, or big work that was done elsewhere, and says what's new since this agent last worked here | None | `pull` |
| `setup next` | Says what's next in the setup | None | `setup` |
| `setup run PART` | Runs one part of the setup by itself: `skills`, `fetch`, `website`, `send-from-here` or `new-agent`. `skills` makes the links to the skills again. It checks that they're there, that the agent's own instructions have the line for ChurchKit, and that the computer finds the command `churchkit`. The first time, the agent makes the links itself, and puts the command there. `send-from-here` notes that this folder is the church's now, like on a new computer after the old one broke. Until then, it's a copy, and sends nothing. `new-agent` notes that [another agent](agent.md#changing-agents) works here now: every task on the schedule has to be set up again, and every provider that went through the old agent has to be checked again. Every question that's still open and went out through the old agent is asked again. Then it has the new agent try what it can do, as at setup, and writes what worked into `config/agent.yaml`. | None | `skills`, `fetch` |
| `version show` | Says which version this is, and what's new since the last one that the agent dealt with | None | `version` |
| `version update [--to VERSION] [--from PERSON]` | Gets a new version, and moves the data if it has to | `change-setting` | `update`, `migrate` |
| `version updated` | Says that the agent has done its part of an update | None | New |
| `report send --kind KIND [--about THING] [--FIELD VALUE]` | Tells the people who make ChurchKit about something. `--about` names a bug that was kept, like `fault/0-12-0-keyerror-3f9a`, and ChurchKit writes the report from that. For everything else, each part of [the report](work-files.md#report) has a flag of its own, like `--ran` and `--happened`. The agent takes out names, addresses and keys. It goes out if the church has said yes to [reports](trouble.md#reporting-a-problem). | None | `report` |
| `report find --words WORDS` | Searches what others wrote. `report remove` takes one of the church's own down again. | None | New |

### What became of the others

| Before 0.12 | Why it's gone |
| --- | --- |
| `build` | What `make-website` was called before 0.8 |
| `remind` | Telling someone something is a step with `churchkit.notify`. Reminding everyone who serves is a flow of the church's own. |
| `save-order` | For now, it's only [an idea](services.md#ideas-for-later). |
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
| `custom/skills/<name>/SKILL.md` | A skill of its own |  |
| `custom/blocks/<name>.typ` | A block of its own for the bulletin |  |
| `custom/blocks/<name>.yaml` | What can be written in that block, as a JSON Schema |  |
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
| `data/title-cards/<id>.jpg` | Its Sermon Title Card, 400 KB at most |  |
| `data/services/<id>.json` | A service | [Order of service](records.md#order-of-service) |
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
| `data/log/<year>-<month>.jsonl` | The log, one line for each thing that happened | [Log line](work-files.md#log-line) |
| `data/versions/<kind>/<id>/<field>/` | Older versions of words and pictures, like `title_card/1.jpg`, and what each one was drawn from, like `title_card/2/card.typ`. Also what people are choosing from right now |  |
| `data/providers/<id>.json` | How a provider is doing | [How a provider is doing](work-files.md#how-a-provider-is-doing) |
| `data/agreed/<kind>/<id>.json` | A flow, a setting, a person, a design, a skill or a rule of the church's own, or a provider of its own that sends something, as someone said yes to it | [What was agreed](work-files.md#what-was-agreed) |
| `data/agreed/custom/` | The files of those skills, rules and providers as they were when someone said yes to them. These are the ones that count. Everything else in `custom/` runs as it is |  |
| `data/agreed/look/` | The files in `design/` as they were when someone said yes to the look. Everything that's made goes by these, and so does the website that GitHub makes |  |
| `data/schedule.json` | When everything on the schedule last ran, and whether there was a gap | [What's known about the schedule](work-files.md#whats-known-about-the-schedule) |
| `data/churchkit.json` | Which form the data is in, and what the agent has caught up with | [What this church has taken in](work-files.md#what-this-church-has-taken-in) |
| `data/reports/<code>.json` | A report to the people who make ChurchKit | [Report](work-files.md#report) |

### Only on this computer

| File | What it is | Its fields |
| --- | --- | --- |
| `work/<kind>/<id>/` | A record's big files: recording, video, subtitles. And when each word was said |  |
| `work/messages/<message>/` | The files that go along with a message, each with the date at the front of its name |  |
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
| `private/<kind>/<id>.json` | A record of a kind that the church keeps only here, like a service if its settings say so. Its runs, its questions and its outbox are in `private/` too. It's the only copy, so ChurchKit never cleans it up |  |
| `~/.churchkit/computer.json` | Which church folder on this computer is the one in use. It's outside that folder | [This computer](work-files.md#this-computer) |

## The schedule

What has to run regularly, whatever flows a church has. [The agent](agent.md#the-schedule) explains it.

| Name | Cron | What the agent is told | What it's for |
| --- | --- | --- | --- |
| `what-is-open` | `0 8,12,17 * * *` | Look at whatever ChurchKit has open, and at what came in by mail, and do what needs you now. If there's nothing, say nothing. Use the skill churchkit-flows. | A few looks a day, at times that the church sets. It finds what's open or new: a flow that needs the agent, a question without an answer, something in the outbox, mail that came in, a sign-in that has to be checked, a save that didn't work, a new version. Once a week, it also has the agent compare its own schedule with the church's list |

## Skills

> **Open:** [Which skills are there exactly, and what does each one say?](open-questions.md#skills)

The names have `churchkit-` in front of them where the agent sees them, so that they don't get mixed up with skills of its own.

| Skill | When the agent uses it | Its commands |
| --- | --- | --- |
| `flows` | A flow has to run, one that the agent is responsible for is still open, or someone answers something that ChurchKit asked. [It's written out](agent.md#the-skill-for-flows) | `flow start`, `flow status`, `flow do`, `flow wait`, `flow redo`, `flow stop`, `flow hold`, `flow let-go`, `task finished`, `task failed`, `message new`, `message show`, `message sent`, `message failed`, `message answered`, `feedback add`, `transcript correct`, `record show`, `record set` |
| `writing-flows` | Someone wants something done every week, or done differently. First, it has the agent read what each tool needs and makes, and notice if the same piece of information can come from two steps. It asks who should approve what people will see, and what a step should wait for | `flow list`, `flow show`, `flow write`, `flow set`, `flow add-step`, `flow rename`, `flow put-away`, `tool list`, `tool show`, `change list` |
| `correcting` | Someone gives something, or says that a title, a name or a post is wrong. It shows what it is now and what it would be, and waits for a yes. Only a misheard name the agent corrects by itself, everywhere that it stands, and tells the admins. A name can stand in a summary, too, also the preacher's, and nothing writes that again by itself. So the agent looks there when a name is corrected. Then the sermon and its page are right, and it lists what still shows the old one. The person picks what else to change | `record new`, `record set`, `record unset`, `feedback add`, `transcript correct`, `topic rename`, `tool use` |
| `scheduling` | A command says that something has to go on the schedule, someone asks whether everything is on it, or it's time to compare the two, like once a week. It uses the agent's own scheduled tasks, the ones that repeat and the ones that run once | `schedule show`, `schedule set`, `schedule updated`, `schedule started` |
| `ingesting` | Someone hands over a recording, or old ones should be brought in. For a folder, the agent brings in one file after the other, and asks if it gets stuck. For many old sermons, a short script starts a small flow once for each one | `tool use`, `tool show`, `provider list`, `message answered` |
| `finding` | "When did we last preach on Romans?" "Who approved that?" | `record find`, `record show`, `log show`, `log add` |
| `using-tools` | Someone wants one thing done, like one clip or this week's bulletin. What there is to know about each tool is in the tool itself | `tool use`, `tool list`, `tool show`, `record find`, `message new` |
| `outbox` | Something hasn't gone out, or shouldn't. If the words of something were written on an earlier day, it has the agent read them before it's sent. What someone said not to send, the agent never takes up again by itself. What's held because of a gap, the agent asks about, or lets go with a reason | `outbox list`, `outbox show`, `outbox send`, `outbox let-go`, `outbox drop`, `message new` |
| `providers` | A website, a mailbox or a key has to be connected, or has stopped working | `provider list`, `provider add`, `provider set`, `provider check`, `provider off` |
| `questions` | Someone should be asked or told something, or a message has come in | `message list`, `message new`, `message answered`, `permission check`, `tool use` |
| `people` | Someone new, a new address, a role, or "Can Sam ask for that?" | `person list`, `person add`, `person change`, `role list`, `role add`, `role change`, `permission list`, `permission check`, `change list` |
| `look` | How something looks | `look status`, `look show`, `look begin`, `look add`, `look remember`, `look approve` |
| `building` | The church needs something that ChurchKit doesn't have, or asks what else it can do. It looks first at what others have shared | `report find`, `report send`, `tool show`, `field write`, `rule write`, `skill write`, `provider write`, `runbook write`, `check` |
| `trouble` | Something failed | `flow status`, `worker show`, `provider check`, `check`, `report send` |
| `setup` | ChurchKit is new here, or this agent is. It has the agent ask how the church's texts should sound, with an example. If only the agent is new, it begins with `setup run new-agent`, and tries what it can do, as at the first setup. At the end, the agent compares its own schedule with the church's list, and fixes what's missing | `setup next`, `setup run`, `check`, `provider add`, `setting set`, `schedule show`, `schedule updated` |
| `updates` | There's a new version. After each update, the agent compares its own schedule with the church's list, and fixes what's missing | `version show`, `version update`, `version updated`, `change list`, `check`, `schedule show`, `schedule updated` |

### Where the old skills went

| Before 0.12 | What it said is now in |
| --- | --- |
| `church-sermon` | `flows`, `questions` and `outbox` |
| `church-flows` | `writing-flows` |
| `church-reminders` | `writing-flows`. Reminding people is a flow with one step |
| `church-corrections` | `correcting` |
| `church-people` | `people` |
| `church-connections` | `providers` |
| `church-search` | `finding` |
| `church-old-sermons` | `flows` and `ingesting`, and an example flow for an archive |
| `church-clips` | `using-tools`. What makes a good clip is in the tools `find-clips` and `make-clip` |
| `church-service` | `using-tools`, `correcting`, and the tools for services |
| `church-bulletin` | `using-tools`, and the tools `make-bulletin` and `make-slides` |
| `church-songs` | `finding`, `correcting`, and the tools for songs |
| `church-look` | `look` |
| `church-website` | `correcting` for a page, `using-tools` to publish, and `setup` for its address |
| `church-build` | `building` |
| `church-ideas` | `building` |
| `church-report` | `trouble` |
| `church-voice` | The instructions that the agent always has. Setup puts the two rules about teaching there, word for word |
| `church-setup` | `setup` |
| `church-update` | `updates` |

## Example flows

> **Open:** [Which example flows come along?](open-questions.md#examples)

These come with ChurchKit's program. A church's own flow is begun from the closest one.

| Example | Works on | What it's for | Before 0.12 |
| --- | --- | --- | --- |
| `sunday` | `sermon` | This week's sermon: it asks for the title, and goes from the recording in a folder to the Sermon Title Card, the posts and the website | `weekly`, `sunday`, `from-drive` |
| `from-a-file` | `sermon` | One recording that someone hands over, with nothing else known about it | `from-a-file` |
| `live-stream` | `sermon` | The whole service was streamed. The sermon is found in it, cut out and posted by itself, and the stream is hidden. The stream's title, description and picture are the service's, so the step that brings it in leaves them out: `exclude: [sermon.title, sermon.description, sermon.title_card]` | `live-stream` |
| `ask-for-title` | `sermon` | On Saturday evening, it asks for the title and the passage if they aren't there yet | New |
| `podcast` | `sermon` | Every morning, it takes the next new episode of the church's podcast: a transcript, a summary and a page, and it can go to YouTube too | `website`, `podcast-to-video` |
| `archive` | `sermon` | One old recording: a transcript, a summary and a page. For a whole folder, a short script starts it once for each | `archive` |
| `fill-gaps` | `sermon` | Sermons that are here already, and lack a transcript, a summary or a Sermon Title Card. It's for one of them, and a short script starts it once for each | `fill-gaps` |
| `clips` | `sermon` | A few short clips from one sermon, each with one yes for the clip and its words. A task on the schedule or a person starts it once the sermon has its transcript, and another task posts them | New |
| `service` | `service` | In development: the order of service, a bulletin and slides | `service` |
| `songs` | `church` | In development: the church's songs, brought in from where they're kept | `songs` |
| `new-look` | `church` | In development: the whole website made again, after the church's look changed | New |

## Messages

> **Open:** [What exactly does each message say?](open-questions.md#messages)

What everything that ChurchKit writes to people has to say. The agent can put it in its own words, as long as everything to approve is in it. What a preacher, a hymn or a person said stays exact. What's in braces is filled in. If a blank is empty, its line is left out. The subject is only for a mailbox. What [the provider says under `subject`](provider-list.md#gmail) stands in front of it, like `Sermons: Is this okay?`.

**A message that asks something has a table:** each answer, what the agent hands in as `--meaning`, and what it does. Each of them belongs to [a kind of question](work-files.md#question). "Not now", "I'll send it tonight" and "I don't have one yet" are `later` for every question, also where the table has no line for it: nothing changes, the question stays open, and the agent decides when to bring it up again. Any other answer that's none of these is `unclear`, and the person is asked once more. Every answer that's offered has a number, and keeps it, whatever words the agent uses. If one isn't offered this time, the others are counted anew, so there's never a gap. [The question's file](work-files.md#question) keeps what each number meant in that message. Without an answer, nothing happens. [The admins hear once that it's stuck](#stuck). A message without a table only tells something. A few are what the agent says by itself, before it runs a command, and ChurchKit keeps no question for those.

### approval

**When:** A step has made something, and has an `approval` line. **To:** whoever is asked.

> **Is this okay? {record}**
>
> Hi {name}! This is the AI agent that helps {church}.
>
> {question} It's for {record}.
>
> {what it is, whole, with everything that the yes is for}
>
> Good to know: {notes}
>
> Reply with a number, or in your own words:
> {if there are several to choose from, each one has a number, and the other answers are counted on from there}
> 1 - Yes. It's then used for {what comes next}
> 2 - No, try again. Tell me what should be different {if the tool picks another one after a no, like for a clip: "No. Tell me what should be different, or I'll pick another part"}
> 3 - No, {exactly what a cancel stops: "don't post this sermon" for the whole flow, "don't use this clip" for a clip, "don't send this post" for one post}
>
> This {field} doesn't go out without a yes.

**Kind of question:** `approval`

| They say | Meaning | What it does |
| --- | --- | --- |
| 1, or a clear yes | `yes` | It's saved with the version that they saw. When there are enough, the step is done |
| The number of one of the choices, if the step made several, like three Sermon Title Cards | `yes` | With `--chose`: that one has its yes, and the others aren't used |
| One thing about one part of it, like "The YouTube text is good, Facebook is too long" | `change` | It's handed in once for each part, with `--about`. The part that's good has its yes, and only the other one is done over |
| 2, or what should be different | `change` | Their words are kept with that version, and the step does it over |
| If the message says that another one is picked after a no, like for a clip: 2 or a plain no, with nothing about what should be different | `no` | That clip is canceled, and [another part is picked](clips.md#when-someone-says-no-to-a-clip) |
| 3, or a clear cancel | `stop` | [Exactly what that answer says](approvals.md#what-it-says) is canceled. "Don't post this sermon" stops the whole flow for it, and that it isn't to be posted is kept with the sermon. So [nothing of it goes out from any flow](outbox.md#before-anything-is-sent). One that names only a clip or a post cancels only that, and if they name one post of several, it's handed in with `--about`. What can't be done without it is skipped, and nobody is asked about that, [apart from a finished post that would have linked to it](approvals.md#after-a-no). They hear what was stopped, what else falls away with it, and who now isn't told. If something of it is out already, like the sermon's page on the website, they hear where, and [are asked whether it should be taken down](#changed-their-mind) |
| "Let me think about it", or "Later" | `later` | Nothing changes, and the question stays open. The agent decides when to bring it up again |
| Yes, with the exact words that should be there | `yes` | The words are put in, and that version has their yes |

### approval-again

**When:** It was made over because someone wanted something different. **To:** whoever the step names.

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

### changed-after-your-yes

**When:** Something changed that already had its yes, and they aren't asked about the new one, like when an elder corrects a word. **To:** everyone whose yes it had, apart from whoever changed it.

> **Something you said yes to has changed: {record}**
>
> Hi {name}! You said yes to the {field} for {record}, and {who} has changed it since.
>
> It said: {before}
> Now it says: {now}
>
> You don't have to do anything. If it isn't right, tell me.

### not-needed-anymore

**When:** Nobody has to answer anymore, because the flow was stopped, what it was about was canceled, something that they were to post by hand [is held](outbox.md#before-anything-is-sent), or the question goes to someone else now. Not after someone else's yes, and not if someone else gave what was asked for: then nobody gets a message. There's one exception: if several people were asked to [post something by hand](#please-post) and one says that it's up, the others hear that it's done. **To:** everyone who was asked and hasn't answered.

> **You don't have to answer: {record}**
>
> You don't have to answer my question about the {field} for {record} anymore: {why}.

### not-needed-there

**When:** It turned up before they answered. **To:** whoever was asked for help.

> **I've got it: {record}**
>
> The {field} for {record} is here now, so you don't have to do anything. Thanks!

### answered-the-old-one

**When:** Someone answered about a version that isn't used anymore. **To:** whoever answered.

> **A newer one is coming: {record}**
>
> Thanks! There's a newer {field} for {record} on its way, so I'll ask you about that one.

### not-clear-to-me

**When:** The answer isn't clear, or it's in the words of their own AI and not in theirs. **To:** whoever answered.

> **One more question: {record}**
>
> Thanks, {name}. I'm not sure I understood you. Is the {field} for {record} okay the way it is, or should something be different?

It's the same question as in [`approval`](#approval), with the same answers.

### which-one-counts

**When:** A yes and a no came in from the same person at about the same time. **To:** whoever answered.

> **Yes or no? {record}**
>
> Hi {name}, I got a yes and a no from you about the {field} for {record}. Which one counts?
>
> Reply with a number, or in your own words:
> 1 - The yes
> 2 - The no

**Kind of question:** `approval`

| They say | Meaning | What it does |
| --- | --- | --- |
| 1, the yes | `yes` | That one counts, and the other one doesn't |
| 2, the no | `change` | The same, the other way around |

### change-or-cancel

**When:** Someone doesn't want something to go out, as an answer or in a chat, and could also mean that it should be changed. Nothing of it goes out until they've answered. In a chat where they're there, the agent just says it. If the answer comes later, like by email, it's kept as a question. **To:** whoever said it.

> **Change it, or don't send it? {record}**
>
> Thanks, {name}. What should I do with {what it is} for {record}?
>
> Reply with a number, or in your own words:
> 1 - Change something first. Tell me what
> 2 - Don't send it at all

**The agent decides when to send it,** with `churchkit message new --kind change-or-cancel`.

**Kind of question:** `approval`

| They say | Meaning | What it does |
| --- | --- | --- |
| 1, and what to change | `change` | It's held, corrected, and shown again |
| 2 | `stop` | What they were asked about is canceled, and nothing else. If that's a whole sermon, it's kept with it that it isn't to be posted, and [its flows are stopped](flows.md#taking-a-sermon-off-a-flow). If it's in the outbox already, it's taken out. [It stays canceled](approvals.md#where-a-no-is-kept) |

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

**Kind of question:** `choose`

| They say | Meaning | What it does |
| --- | --- | --- |
| 1 | `found` | With `--chose 1`: only that one is canceled, and taken out if it's in the outbox. [It stays canceled](approvals.md#where-a-no-is-kept) |
| 2 | `found` | With `--chose 2`: the flow is stopped, and everything of it that hasn't gone out is taken out. For a sermon, it counts as "Don't post this sermon" |
| 3 | `found` | With `--chose 3`: nothing is canceled, and what they were asked before is still open |

### clips-at-all

**When:** Someone said a plain no to a clip for the second time at the same sermon. **To:** whoever turned the clips down.

> **Do you want clips from this sermon? {record}**
>
> That's the second clip from {record} that isn't right. Do you want clips from this sermon at all?
>
> Reply with a number, or in your own words:
> 1 - Yes. Pick another part
> 2 - Yes, and I'll tell you what to look for
> 3 - No, no more clips from this one

**The agent decides when to send it,** with `churchkit message new --kind clips-at-all`.

**Kind of question:** `choose`

| They say | Meaning | What it does |
| --- | --- | --- |
| 1 | `found` | With `--chose 1`: another part is picked |
| 2, and what to look for | `found` | With `--chose 2`: another part is picked, with their words |
| 3 | `found` | With `--chose 3`: no more clips are begun from this sermon. The ones that have their yes stay |

### stuck

**When:** A flow can't go on, because nobody has answered, too few people can be reached, or something doesn't come. It goes out once, after the step's `help_after` or when the agent decides. If the admins themselves were asked for what's missing, with [`help`](#help) or [`missing`](#missing), that was their message, and they don't get this one too. When to bring it up again is up to the agent. **To:** the admins.

> **This is stuck: {record}**
>
> This flow is stuck: {flow}, for {record, and if the step works on several, which one}, because {why}. {who was asked, how and when}. How do we proceed?
>
> Reply with a number, or in your own words:
> 1 - Fix it. {what would help, like "Say yes or no yourself, or tell me whom else to ask"}
> 2 - Later. I'll bring it up again
> 3 - Cancel it. {what that stops}

**The agent decides when to send it,** with `churchkit message new --kind stuck`. If the step has `help_after`, ChurchKit makes it after that time.

**Kind of question:** `stuck`

| They say | Meaning | What it does |
| --- | --- | --- |
| 1, and what's missing | `found` | It's saved, and the flow goes on |
| 1, and whom to ask | `found` | With `--ask`: [that person is asked](approvals.md#when-nobody-answers), and their yes counts |
| A yes, if that's what it waits for | `yes` | It counts, because an admin can approve everything |
| What should be different | `change` | The step does it over |
| 2 | `later` | Nothing changes. The agent decides when to bring it up again, and it never drops it by itself |
| 3 | `stop` | What the answer says is canceled: [the flow is stopped](flows.md#taking-a-sermon-off-a-flow), and nothing that it made goes out anymore. If it's about one of several records, like one clip, only that one is canceled, and the others go on |

### changed-their-mind

**When:** Someone says no, or wants a change, after it went out. Or someone said not to post a sermon, and something of it is out already, like its page on the website. Or someone [stopped a flow that was finished](flows.md#stopping-a-flow-thats-finished), and what it made is out, like a bulletin in a folder. **To:** whoever wants it different, and an admin. If someone said not to post the sermon, or stopped a finished flow, only they.

> **It's already up: {record}**
>
> {who} wrote about the {field} for {record}: "{words}"
>
> It's already up: {link}. What should I do?
>
> Reply with a number, or in your own words:
> 1 - Change it there. Tell me what it should say
> 2 - Hide it, or take it away
> 3 - Leave it the way it is

**Kind of question:** `held`

| They say | Meaning | What it does |
| --- | --- | --- |
| 1, and what it should say | `change` | `change-post` brings the new words. It takes someone who has the permission `post`. If they had said not to post the sermon, this change isn't held because of that: [they've just picked it](outbox.md#before-anything-is-sent) |
| 2 | `stop` | `hide-post` hides it. For a sermon's page on the website, it's `record set` with `--field public --value false`. Both take the same permission. A file in a folder, the agent takes away itself, and [that's a no to that file](approvals.md#where-a-no-is-kept) |
| 3 | `no` | It stays the way it is |

### missing

**When:** A step `churchkit.ask` asks for something, like the title and the passage. It asks for all of it together, at the start of the flow. **To:** whoever the step names under `who`.

> **What I still need: {record}**
>
> Hi {name}! This is the AI agent that helps {church}. {words, the question that the step asks, like "What's the title of today's sermon, and which passage is it?"} It's for {record}. I still need {the fields}. Could you send me that? If you only know part of it, send me that part.

**Kind of question:** `missing`

| They say | Meaning | What it does |
| --- | --- | --- |
| What's missing, or a part of it | `found` | It's saved as given by that person. What's still missing is asked again |
| "I'll send it tonight", or "I don't have one yet" | `later` | Nothing changes, and the question stays open. The agent decides when to bring it up again |
| "There's no service this week, cancel it" | `stop` | The flow is stopped for this record, and the agent stops [the others that the schedule starts for that day](flows.md#stopping-a-flow-before-it-has-begun) |
| They can't give it at all, like "I don't know, ask someone else" | `no` | The admins hear that the flow is stuck |

### please-post

**When:** Something goes out by hand, like a clip on Instagram. **To:** whoever the provider names under `who`.

> **Could you post this? {record}**
>
> Hi {name}! This is the AI agent that helps {church}. {what it is} for {record} is ready for {account}. Could you post it? The video and its cover are attached, and these are the words:
>
> {the words}
>
> Reply with a number, or in your own words:
> 1 - It's up. Send me the link if you can
> 2 - Later. Ask me again
> 3 - Don't post it

**Kind of question:** `do`

| They say | Meaning | What it does |
| --- | --- | --- |
| 1, with the link if they have it | `yes` | It's saved that it's up, with the link if there is one. If others were asked, too, they hear that it's done |
| 2 | `later` | Nothing changes. The agent decides when to bring it up again |
| 3 | `stop` | It's taken out, and canceled for that page. [It stays canceled](approvals.md#where-a-no-is-kept), and nobody is asked to post it again |

### help

**When:** A step has waited longer than its `help_after`, or the agent decides that it has waited long enough. If it goes to the admins, it's the only message that they get about it. **To:** whoever the step names under `ask`. Without it, the admins.

> **I need a hand: {record}**
>
> Hi {name}! This is the AI agent that helps {church}. I'm still waiting for the {field} for {record}. I've looked in {where} since {when}, and it isn't there.
>
> Reply with a number, or in your own words:
> 1 - Here it is. Attach it, or tell me which file it is
> 2 - It's there now. I'll look again
> 3 - Later. Ask me again
> 4 - There won't be one this time. Cancel it

**The agent decides when to send it,** with `churchkit message new --kind help`. If the step has `help_after`, ChurchKit makes it after that time.

**Kind of question:** `help`

| They say | Meaning | What it does |
| --- | --- | --- |
| 1, with the file or its name | `found` | It's saved with the sermon, and the flow goes on |
| 2 | `now` | ChurchKit looks again right away |
| 3 | `later` | Nothing changes. The agent decides when to bring it up again |
| 4 | `stop` | The flow is stopped for this sermon, and the agent stops [the others that the schedule starts for that day](flows.md#stopping-a-flow-before-it-has-begun) |

### is-this-the-one

**When:** Someone sent a file or a detail without being asked. In a chat where they're there, the agent just says it. If the answer comes later, like by email, it's kept as a question. **To:** whoever sent it.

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

**The agent decides when to send it,** with `churchkit message new --kind is-this-the-one`.

**Kind of question:** `confirm`

| They say | Meaning | What it does |
| --- | --- | --- |
| 1 | `yes` | The agent saves it there |
| 2, and which one | `change` | It's shown again, with the other one |
| 3 | `no` | Nothing is done |

### is-this-the-change

**When:** Someone asked for something to be changed or done. In a chat where they're there, the agent just says it. If the answer comes later, like by email, it's kept as a question. **To:** whoever asked for it.

> **Is this what you mean? {record}**
>
> Here's what I'd change for {record}:
>
> {each field, as it is now and as it would be}
>
> This would be made again: {what}. The sermon's page on the website shows it then, too.
>
> This is posted already, and I won't change it unless you say so: {each post that would still show the old one, by its name, like "the video on YouTube"}.
>
> Reply with a number, or in your own words:
> 1 - Yes, change it, and leave the posts as they are
> 2 - Yes, and change the posts, too. Tell me which if you don't mean all of them
> 3 - Not quite. Tell me what's different
> 4 - Never mind
>
> I won't change anything until you say so.

**The agent decides when to send it,** with `churchkit message new --kind is-this-the-change`.

**Kind of question:** `confirm`

| They say | Meaning | What it does |
| --- | --- | --- |
| 1 | `yes` | The agent runs the command, and exactly what was shown is done. No post is changed. If something that they were shown has changed in the meantime, [they're shown it as it would be now](approvals.md#the-agent-shows-it-and-one-command-does-it), and asked again |
| 2, and which posts if it isn't all of them | `yes` | The same, and the agent changes those posts, too, with `change-post`. It's only offered if something is posted that would still show the old one |
| 3, and what's right | `change` | The agent shows the new change to them |
| 4 | `no` | Nothing is changed |

### may-they

**When:** Someone asked for something that takes a permission, they don't have it, and [they want it passed on](approvals.md#whose-it-is-and-where-it-goes). That's for a flow, a setting and a person, and for everything else that takes one. Nothing is changed before the yes. One yes is enough. **To:** whoever has every permission that it takes. If nobody has all of them, the admins.

> **Is this okay? {who} asked for something**
>
> {who} asked me for something that isn't theirs to change: "{words}"
>
> This is what it would do: {what would change, as it is now and as it would be}
>
> {what is still waiting for someone's yes because of what would be taken out, like "The Sermon Title Card of The Good Shepherd is still waiting for John Carter."}
>
> {if they asked that something isn't posted, or is canceled: whether the agent has put it on hold, or whether it goes on as planned until there's an answer}
>
> Reply with a number, or in your own words:
> 1 - Yes, do it. {what is still waiting, like "The card"} goes on waiting
> 2 - Yes, and let it go out without that yes
> 3 - Not quite. Tell me what's different
> 4 - No
>
> I won't do anything until you say so.

**Kind of question:** `confirm`

| They say | Meaning | What it does |
| --- | --- | --- |
| 1 | `yes` | It's done, and whoever asked for it [hears that](#request-done). What was already waiting for someone's yes goes on waiting |
| 2 | `yes` | With `--override`: it's done, and what the message names goes out without that yes. It's only offered to an admin, and only if something is waiting because of it |
| 3, and what's right | `change` | What's right is handed in with it, like `--reach gmail=grace.lee@example.org`. The new change is shown to them, as the same question |
| 4 | `no` | Nothing is done, and whoever asked for it [hears that](#request-turned-down) |

### start-it-again

**When:** Something new came in for a record [for which someone stopped a flow](flows.md#a-flow-that-was-stopped-stays-stopped), like a recording. `flow start` makes it. It's one question for everything that they stopped for that day, and isn't sent again at every look while nobody has answered. The schedule alone asks nothing. **To:** whoever stopped it. If they can't be asked, an admin.

> **Shall I start it again? {record}**
>
> Hi {name}! {who, "You" if it was them} stopped {each flow that they stopped for that day} for {record} on {day}. {if they said not to post the sermon: that they said so, and that a yes takes that back, too} {what came in, like "Its recording has come in"}. Shall I start it again?
>
> Reply with a number, or in your own words:
> 1 - Yes, start it again
> 2 - No, leave it stopped
>
> Until you say so, nothing of it goes out.

**Kind of question:** `confirm`

| They say | Meaning | What it does |
| --- | --- | --- |
| 1 | `yes` | [Everything that the cancel did is taken back](flows.md#a-flow-that-was-stopped-stays-stopped), also that the sermon isn't to be posted, if they had said that. Each flow goes on from where it was. What someone said no to apart from that stays so |
| 2 | `no` | It stays stopped, and nothing of it goes out |
| "Later" | `later` | It stays stopped, and the question stays open |

### request-done

**When:** Something that someone asked for in a message is done. **To:** whoever asked for it.

> **Done: {record}**
>
> Hi {name}! What you asked for is done: {what was changed}.

### request-turned-down

**When:** Whoever was asked about it said no to something that someone asked for. **To:** whoever asked for it.

> **Not done: {record}**
>
> Hi {name}! You asked me for this: "{words}" {who} said no to it, so I haven't done anything.

### stranger-sent-something

**When:** A recording came from an address that isn't saved for anyone. **To:** the admins.

> **Someone I don't know sent a recording**
>
> A recording came in from {address}, and I don't know who that is. I haven't opened it. If it's for the church, tell me who sent it, and I'll go on from there.

**Kind of question:** `confirm`

| They say | Meaning | What it does |
| --- | --- | --- |
| Who it is | `found` | They're saved as a person, and the recording goes the usual way |
| It's not for the church | `no` | It's left where it is |

### which-one

**When:** Two recordings, services or songs could be right. **To:** whoever the step names under `ask`. Without it, the admins.

> **Which one is it? {record}**
>
> Hi {name}! This is the AI agent that helps {church}. For {record}, there are two that could be right, and I don't want to guess:
>
> {the choices, each with a number}
>
> Which one is it?

**Kind of question:** `choose`

| They say | Meaning | What it does |
| --- | --- | --- |
| One of them | `found` | With `--chose`: the tool begins again with that one |
| None of them | `no` | It's as if none had been found, and the step goes on looking |

### send-again

**When:** Something that went out by email was made again. **To:** whoever approves it, or an admin.

> **The old one has gone out: {record}**
>
> There's a new {field} for {record}, because {why}. The old one went out by email to {who has it}. Should I send them the new one?
>
> Reply with a number, or in your own words:
> 1 - Yes, send it to them
> 2 - No, leave it

**Kind of question:** `held`

| They say | Meaning | What it does |
| --- | --- | --- |
| 1 | `yes` | The new one goes to the same people |
| 2 | `no` | Nobody gets it. The old one stays the last that they have |

### change-waits

**When:** The file of a flow, a setting, a person, a skill or a rule of the church's own, or a provider of its own that sends something, was changed by hand. If someone asks the agent for a change that they may not make, it's [`may-they`](#may-they), and no file is changed before the yes. **To:** whoever may say yes to it.

> **Is this change okay? {what}**
>
> The file of {what} was changed by hand. Here's what would be different:
>
> {each difference}
>
> {what is still waiting for someone's yes because of what would be taken out, like "The Sermon Title Card of The Good Shepherd is still waiting for John Carter."}
>
> Reply with a number, or in your own words:
> 1 - Yes. {what is still waiting, like "The card"} goes on waiting
> 2 - Yes, and let it go out without that yes
> 3 - No
>
> Until you say yes, {what happens until then}.

**Kind of question:** `change`

| They say | Meaning | What it does |
| --- | --- | --- |
| Yes | `yes` | The change counts from now on. What was already waiting for someone's yes goes on waiting |
| Yes, and let it go out without that yes | `yes` | With `--override`: the change counts, and what the message names goes out without that yes. It's only offered to an admin |
| No | `no` | The file goes back to what it was |
| What should be different | `change` | The change is corrected and shown again |

### trouble

**When:** Something broke, and the agent can't mend it itself. That's a provider, a program, a step, a file with a mistake, saving, a post that's wrong there, or ChurchKit itself. When to bring it up again is up to the agent. **To:** the admins.

> **{what broke} isn't working**
>
> {what broke} isn't working: {why}. This is waiting because of it: {what's waiting}. Everything else goes on.
>
> To fix it: {what to do}.

**The agent decides when to send it,** with `churchkit message new --kind trouble`.

### key-ends

**When:** Two weeks before. **To:** the admins.

> **A key for {provider} ends on {day}**
>
> The key for {provider} ends on {day}. After that, {what stops}. It takes a new one: {what to do}.

### code-needed

**When:** A website asks for a code when the agent signs in, and the agent can't get it itself. **To:** the admins.

> **I need a code for {provider}**
>
> {provider} asks for a code, and sent it to {where}. Could you tell me what it says? You can write it here or in an email. Please never send me a password.

**The agent decides when to send it,** with `churchkit message new --kind code-needed`.

**Kind of question:** `missing`

| They say | Meaning | What it does |
| --- | --- | --- |
| The code | `found` | The agent signs in with it |
| Not now | `later` | The provider stays as it is, and what needs it waits |

### on-hold

**When:** The agent put a flow on hold, because something looks wrong. **To:** the admins.

> **I've stopped this for now: {record}**
>
> I've put {flow} for {record} on hold, because {why}. Nothing of it goes out for now.
>
> {what the agent is doing about it, like "I've corrected the name in the transcript and in the summary. The words for YouTube are being written again, and after their yes I'll let it go."}
>
> If you see it differently, reply with a number, or in your own words:
> 1 - Let it go out as it is
> 2 - Change something first. Tell me what
> 3 - Cancel it

**Kind of question:** `held`

| They say | Meaning | What it does |
| --- | --- | --- |
| 1 | `yes` | The flow is let go with `churchkit flow let-go` |
| 2, and what should be different | `change` | It's corrected, and gets every yes again that it needs. Then the flow is let go |
| 3 | `stop` | The flow is stopped, and [nothing that it made goes out anymore](flows.md#taking-a-sermon-off-a-flow). If that's taken back, it's on hold again |
| "Leave it until I've looked" | `later` | The question stays open, and it's their hold from then on. The agent runs `churchkit flow hold` with `--from` and that person, and can't let it go by itself anymore |

### let-go

**When:** The agent let go a flow that it had put on hold itself. **To:** whoever heard that it was on hold.

> **It goes on: {record}**
>
> {flow} for {record} goes on. What I found: {why it was on hold}. What I did: {what was done}.

### late

**When:** A step `churchkit.notify` tells someone about a post, and that can't go out because its provider is down, or because it waits for the link of another one that can't go out. When the post is up, they get the message that the step has. **To:** whoever the flow tells about a post.

> **It's ready, and it's late: {record}**
>
> Hi {name}! {what it is} for {record} is ready, and it isn't on {provider} yet: {why}. I'll write again when it's up.

### no-clip-ready

**When:** It's time to post a clip, and [none is ready](clips.md#posting-them-on-their-days): none that has its yes is left, or those that are left are on hold or have a day of their own, and wait for it in the outbox. **To:** the admins.

> **No clip to post today**
>
> I was going to post a clip today, and there's no approved one that can go out. {what's waiting for a yes, or is on hold and why, if there's something}

**The agent decides when to send it,** with `churchkit message new --kind no-clip-ready`.

### only-copy

**When:** The time to clean up has come, and the recording isn't posted or saved anywhere else. Or the sermon was canceled, also if a part of it is out. **To:** an admin.

> **May I delete this recording? {record}**
>
> Hi {name}! I usually delete a recording 14 days after it's posted. {why I ask, like "The Good Shepherd isn't posted anywhere, so what I have may be the only copy. If it's deleted, nobody can bring it back." or "The Good Shepherd was canceled after its page was online, and the rest can only go out if I keep this."} It takes up {size}. I won't delete it unless you say so.
>
> Reply with a number, or in your own words:
> 1 - Keep it
> 2 - Send a copy to {a folder that's set up}, then delete it here
> 3 - Delete it

**Kind of question:** `choose`

| They say | Meaning | What it does |
| --- | --- | --- |
| 1 | `found` | With `--chose 1`: it's kept, and nobody asks again |
| 2 | `found` | With `--chose 2`: it's copied there. It's deleted here once ChurchKit has seen the copy |
| 3 | `found` | With `--chose 3`: it's deleted, and the log says who said so. Without this answer, it never is |

### noticed

**When:** The agent looked at something that was made, and thinks that it's wrong. **To:** the admins.

> **I noticed something: {record}**
>
> I noticed something about {record}: {notes}
>
> {what the agent did about it, like correcting a misheard name, and where}. {whether the flow is on hold because of it}. If it should be different, tell me.

**The agent decides when to send it,** with `churchkit message new --kind noticed`.

### not-sure

**When:** Something may have been posted, and the agent looked and can't tell. **To:** the admins.

> **I can't tell whether it's posted: {record}**
>
> I don't know whether {record} is on {provider}. {what was tried, and what it showed}. I haven't posted it again.
>
> Reply with a number, or in your own words:
> 1 - Post it again. If it's there already, it's there twice then
> 2 - Leave it

**Kind of question:** `look`

| They say | Meaning | What it does |
| --- | --- | --- |
| 1 | `yes` | The entry is `waiting` again, keeps [that a person said so](outbox.md#when-a-person-says-go-ahead), and is sent |
| 2 | `no` | The entry is `unchecked`, and it isn't sent again. [That stays so](approvals.md#where-a-no-is-kept). If they give a link, with `--link`, it's `there` |

### gone-there

**When:** A post isn't there anymore. **To:** the admins.

> **A post is gone: {record}**
>
> The post of {record} isn't on {provider} anymore, and I didn't take it down. What should I do?
>
> Reply with a number, or in your own words:
> 1 - Leave it. It stays down
> 2 - Post it again

**Kind of question:** `look`

| They say | Meaning | What it does |
| --- | --- | --- |
| 1, or a clear no | `no` | It's left down, and the link is taken off the record. That's a no to this post, and [it stays](approvals.md#where-a-no-is-kept): nothing posts it again |
| 2 | `yes` | It's put in the outbox again. ChurchKit looks once more before it's sent |

### looks-off

**When:** Something has every yes that it needs, and still doesn't look right. [These are the cases](approvals.md#when-something-looks-off). It's also for something that's late and whose words are about a day that has passed, which the agent judges, and for a post whose link will never come, because the other post was canceled. If its words have the address of the sermon's page, and the page was canceled or no flow of the church puts sermons on the website, the agent writes them without it and hands them in with `--words`. If several things hold it, one message names all of them. Each clip has a message of its own, for every page that it would go to, also after a gap, when several are waiting. Then `churchkit message new --kind what-still-matters` makes them, together with [the list](#what-still-matters). **To:** whoever caused it, like the person who hid the sermon or said not to post it. That's also so if there are other reasons on top of it. If one person hid it and another one said not to post it, both are asked, and it takes both, or an admin's word. Otherwise, or if that person can't be asked, an admin.

> **Should this go out? {record}**
>
> Hi {name}! {what it is} for {record} is ready to go out, and I've held it: {why, with every reason if there are several, and for a clip, where it would go}.
>
> {if its words had to change, like without the address of a page that won't come: the words as they would go out}
>
> Reply with a number, or in your own words:
> 1 - Send it anyway
> 2 - Fix it first. Tell me what
> 3 - Don't send it

**The agent decides when to send it,** with `churchkit message new --kind looks-off`. That's for something whose words are about a day that has passed. In the other cases, ChurchKit makes it.

**Kind of question:** `held`

| They say | Meaning | What it does |
| --- | --- | --- |
| 1 | `yes` | It's sent, a clip on every page that its flow names. If the message showed other words, like without the address of a page, it goes out with those, and this is their yes. Every reason that the message named is settled, and [that's kept](outbox.md#when-a-person-says-go-ahead) |
| 2, and what to fix | `change` | It's corrected, and gets every yes again that it needs |
| 3 | `stop` | It's canceled, and taken out of the outbox. A clip is canceled on every page. [It stays canceled](approvals.md#where-a-no-is-kept): nothing picks it up again, also if the reason goes away. About a website with far fewer sermons, it's a no to that version only: no sermon is canceled, and the one that was on its way waits for the next version |

### clip-changed

**When:** A clip that has its yes and hasn't gone out was changed, because a word in it was corrected, or the sermon's title, passage or speaker. Or the transcript says something else there now, and nobody corrected it on purpose. **To:** whoever the step's `approval` line names, and it takes as many yeses as it says. Without such a line, whoever approved it, or an admin.

> **Please look at a clip: {record}**
>
> The clip {record} changed, because {why}. It said: "{before}" Now it says: "{now}"
>
> It isn't going out until someone has looked. Is it still okay?
>
> Reply with a number, or in your own words:
> 1 - Yes
> 2 - No, change it. Tell me what
> 3 - Don't use this clip

**Kind of question:** `held`

| They say | Meaning | What it does |
| --- | --- | --- |
| 1 | `yes` | The yes counts for what it says now. When there are enough, the clip can go out |
| 2, and what should be different | `change` | The clip is made again, and shown |
| 3 | `stop` | The clip is canceled |

### plain-design

**When:** The approved design didn't work, like with a very long title. **To:** whoever approved the design, or an admin.

> **The design doesn't work this time: {record}**
>
> The church's design didn't work for the {field} for {record}: {why}. I've held it.
>
> Reply with a number, or in your own words:
> 1 - Use the plain design this time. {a picture of it}
> 2 - Change something first. Tell me what
> 3 - Leave it out this time

**Kind of question:** `held`

| They say | Meaning | What it does |
| --- | --- | --- |
| 1 | `yes` | ChurchKit's plain design is used, this one time |
| 2, and what to do | `change` | The design or the words are changed, and shown |
| 3 | `stop` | It isn't made this time |

### nobody-has-that-role

**When:** A flow or a setting names a role that nobody has. **To:** an admin.

> **Nobody is "{role}" anymore**
>
> {what} asks for a yes from {role}, and nobody has that role anymore. Whom should I ask instead?
>
> Reply with a number, or in your own words:
> 1 - Ask someone else. Tell me who
> 2 - Nobody. I'll ask an admin each time

**Kind of question:** `missing`

| They say | Meaning | What it does |
| --- | --- | --- |
| 1, and whom to ask | `found` | With `--ask`: they're asked this time, and their yes counts. The flow or the setting is changed, too, and shown first |
| 2 | `no` | It stays, and an admin is asked each time |

### what-still-matters

**When:** A flow on the schedule should have started and didn't. The agent asks once, before anything from before is sent. There's no fixed number of days for it, and the agent decides whether it's long enough to ask. Clips aren't in it. Each clip that waits has [a message of its own](#looks-off), and the same command makes those, too. **To:** the admins.

> **What still matters?**
>
> I haven't worked on this since {day}. Before I go on, I'd like to know what still matters. I haven't sent anything.
>
> {a list with numbers, without clips: what's waiting to go out and the day it's from, which flows are still open and what they wait for, and what should have started and didn't, with the day of each}
>
> Reply with the numbers that I should still do, or in your own words. The rest stays as it is until you say so.

**The agent decides when to send it,** with `churchkit message new --kind what-still-matters`.

**Kind of question:** `held`

| They say | Meaning | What it does |
| --- | --- | --- |
| The numbers that still matter, like "1 and 3" | `yes` | With `--chose 1 --chose 3`: those are let go, and go on. What they didn't mention stays held |
| None of it | `no` | The flows are stopped, and what waits in the outbox is taken out. [That stays so](approvals.md#where-a-no-is-kept) |

### key-got-out

**When:** A key was saved or sent where it doesn't belong. **To:** an admin.

> **Please make a new key for {provider}**
>
> The key for {provider} was {where it got out}. I've taken it away there, but that isn't enough, because someone may have seen it. It has to be made new: {what to do}. Until then, {what waits}.

### second-way-used

**When:** Someone couldn't be reached the usual way, and the next one was used. Or a step of the church's own tried one way, and then the other. **To:** the admins.

> **{provider} didn't work, so I used {the other one}**
>
> {provider} didn't work for {what it was for, like a message to John Carter}: {why}. I used {the other one}. {provider} still has to be fixed: {what to do}.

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
| `remind.role` | Gone. Reminding everyone who serves is a flow of the church's own. Asking whoever serves on a day comes later |
| `remind.title` | `to`, like `role.deacon` |
| `remind.person` | `to`, like `person.john-carter` |
| `remind.message` | `words` |
| `save.provider` | `saves_with` in the church's settings |
| `save.message` | `note` |
| `take-in.date_when_missing` | Gone. If nothing says the date, the agent asks |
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
| `email.to` | `approval` and `ask` in a flow. What breaks, the admins hear |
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
| `youtube.altered_note` | Gone. It's said where YouTube asks |
| `youtube.channel` | `account` |
| `facebook.page` | `account` |
| `spotify.show` | `account` |
| `answered_by` | `helpers` in `config/agent.yaml` |
| `model` | The setting `model` of the helper's provider |
| `answered_by of read-picture` | `helpers` in `config/agent.yaml`, for a helper that can work with files. Otherwise, the agent does it |
| `way` | Which provider the church picked, like `youtube-browser` or `youtube-agent` |
| `fallback` | Gone. A provider never tries a second way by itself. A church can build a step that does, or change the provider under the same id |
| `details-from-service.service` | Gone for now. It's only [an idea](services.md#ideas-for-later) |
| `library-from-planner.titles` | Gone for now. It's only [an idea](services.md#ideas-for-later) |
| `make-bulletin.paper` | Gone for now. It's only [an idea](services.md#ideas-for-later) |
| `make-bulletin.hymnal` | Gone for now. It's only [an idea](services.md#ideas-for-later) |
| `make-bulletin.readings` | Gone for now. It's only [an idea](services.md#ideas-for-later) |
| `make-bulletin.leaders` | Gone for now. It's only [an idea](services.md#ideas-for-later) |
| `make-bulletin.posture` | Gone for now. It's only [an idea](services.md#ideas-for-later) |
| `make-bulletin.postures` | Gone for now. It's only [an idea](services.md#ideas-for-later) |
| `make-openlp.arrangement` | Gone for now. It's only [an idea](services.md#ideas-for-later) |
| `make-presentation.hand_on` | Gone. The slides are in whatever form the tool gives |
| `service-from-a-person.date` | Gone for now. It's only [an idea](services.md#ideas-for-later) |
| `service-from-a-person.name` | Gone for now. It's only [an idea](services.md#ideas-for-later) |
| `service-from-a-person.file` | Gone for now. It's only [an idea](services.md#ideas-for-later) |
| `service-from-a-person.text` | Gone for now. It's only [an idea](services.md#ideas-for-later) |
| `service-from-planner.date` | Gone for now. It's only [an idea](services.md#ideas-for-later) |
| `service-from-planner.name` | Gone for now. It's only [an idea](services.md#ideas-for-later) |
| `service-from-saved-order.date` | Gone for now. It's only [an idea](services.md#ideas-for-later) |
| `service-from-saved-order.order` | Gone for now. It's only [an idea](services.md#ideas-for-later) |
| `service-from-saved-order.name` | Gone for now. It's only [an idea](services.md#ideas-for-later) |
| `take-from-storage.date_when_missing` | Gone. If nothing says the date, the agent asks |

### And of the old files

| Before 0.12 | Now |
| --- | --- |
| `church.toml` | `config/church.yaml`. In it, `url` is `website`, `timezone` is `time_zone`, and `[work] at_once` is `at_once` |
| `config/notify.toml` | Gone. The admins hear when something breaks. Each person is reached in their own way |
| `config/requests.toml` | Permissions, in `config/people.yaml` and on each person. If someone asks for what they may not do, the agent tells them so, and offers to pass it on. Only if they want that, whoever has that permission is asked, and the admins if nobody has it. `through` is gone: a request counts if it comes from an address that's saved for that person |
| `config/who-may.toml` | Roles and their permissions, in `config/people.yaml`. `missing` is a step in a flow that asks, `approve` is on each step, and whoever has `change-setting` approves a design |
| `config/people.toml` | `look_up_in` in `config/people.yaml` |
| `config/data.toml` | `kept` in `config/church.yaml` for services and songs, and in `config/people.yaml` for people. A kind of the church's own says it itself |
| `config/reports.toml` | `reports` in `config/church.yaml`. If the agent can't sign in at GitHub, a person gets a link by itself |
| `config/<check>.toml` | `custom/rules/<name>.yaml`. `needs` and `since` are the same, and `places` are more lines in `needs`, like `sermon.posts.youtube.post-video.link`. A rule always holds something back, so there's no `level` |
| `custom/checks/<name>.py` | Gone. A rule of the church's own says what has to be there, and what it has to look like |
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
| `FOLDER_PATH` | `inbox`, `done` and `made` of the provider `folder` |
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
| `ask` | `churchkit.ask`, a step that says who gives it |
| `missing` | `churchkit.ask`, a step that says who gives it |
| `expects` | Gone. A sermon that lacks something waits for it, and the others go on |
| `ahead` | Gone. If it's time for a clip and its sermon isn't out yet, someone is asked, each time |
| `[steps.<id>]` | A line in the list `steps`, with a `name` |
| `tool` | `tool`, with the provider in front of it: `whisper.transcribe` |
| `pause` | `approval`, on the step that makes what's approved. The question comes from the tool |
| `who` | `approval` |
| `yes` | `how_many` |
| `no_answer` | Gone. If nobody answers, the admins hear once that it's stuck |
| `who = "agent"` | Gone. ChurchKit checks what can be checked. For something that only the agent can see, a church builds a tool that says `not-yet` until it's so |
| `needs` | `requires` |
| `after` | `requires: [step.level]`. Most of the time, it isn't needed anymore |
| `with` | `settings` |
| `what` | The setting `what` of `put-file` |
| `to` | The provider in front of the tool, or the setting `to` of `notify` |
| `gives` | Gone. The tools are smaller now, like `find-sermon` for just the start and the end |
| `only_when_named` | Gone. `goes_to` on a clip says where it's posted |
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
| `sung` in a line, and in `songs` | Gone for now. What was sung is only [an idea](services.md#ideas-for-later) |
| `picture` of a sermon | `title_card` |
| `filled` in a transcript | `heard_again` |
| `sermon_bounds` of a sermon | `sermon_bounds` of each copy in `media` |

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
| `duration` | A length of time. | A number and `m`, `h` or `d`, put together from large to small, like `5m`, `5h30m` or `2d` |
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
| `person_or_system` | One person. Or `system`: the agent's main chat, if nobody said which person it was. It counts as an admin. | `person.` and their id, like `person.john-carter`, or `system` for [the agent's main chat](people.md#the-admins) |
| `permission` | Something that a person can be allowed to do. An admin can do all of it, and everything else. | A [permission](people.md#permissions), like `run-flow`, or `change-` and a kind of record, like `change-sermon` |
| `record` | One certain record. | Its kind, a slash and its id, like `sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6` |
| `thing` | One certain thing that ChurchKit keeps: a record, a flow, a provider, a setting. | Its kind, a slash and its id, like `sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6` or `provider/main-channel` |
| `field` | A field, with the kind of record in front. | The kind of record, a dot and the field, like `sermon.passage` |
| `step` | A step of the same flow. | `step.` and its name, like `step.level` |
| `tool` | Who does it, and what. | The id of a configured provider, a dot and one of its tools, like `whisper.transcribe` |
| `command` | A command, word by word. What stands in capitals is filled in. | A list of words, like `["churchkit", "flow", "status"]` |
| `by` | Who or what did it. | `person`: Somebody at the church<br>`agent`: The church's agent<br>`helper`: A helper<br>`tool`: Code, with no AI and no person<br>`hand`: Someone changed the file, and ChurchKit doesn't know who |
