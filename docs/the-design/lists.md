<!-- Made by spec/make.py. Change what it's made from in spec/, and not this page. -->

# Lists

The commands, the files, the schedule, the skills, the messages, and the small shapes that are used everywhere.

## Commands

> **Proposed.** Open: [Which commands are there, and what does each one print?](open-questions.md#commands)

Each one is typed after `churchkit`. `--help` after any of them says more.

### Flows

| Command | What it does | Before 0.12 |
| --- | --- | --- |
| `flow start FLOW [RECORD] [--FIELD VALUE]` | Starts a flow. It begins the record if there isn't one, with the fields that are given. `--missing FIELD` takes every record that lacks it, and `--limit N` only the newest few. | `start`, `run`, `join` |
| `flow continue [FLOW or RECORD]` | Goes on with whatever can go on | `next`, `go`, `do` |
| `flow answer CODE` | Hands in an agent task, and goes on | `do` |
| `flow status [FLOW, RECORD or CODE]` | Shows how far everything is, and changes nothing. With `--log`, what a worker printed. | `next`, `map` |
| `flow show FLOW [--changed]` | Shows a flow as a table and a picture. With `--changed`, what a change would do. | `map`, `flows` |
| `flow list` | Lists the church's flows: when each one starts, when it last ran, and what's on it | `flows` |
| `flow again RECORD STEP [--note WORDS]` | Does a step over. The note says what should be different. | `do` |
| `flow stop RECORD [FLOW]` | Takes a record off a flow | `leave` |
| `flow put-away FLOW` | Moves a flow that nobody needs to `flows/put-away/`. `flow bring-back` takes it out again. | `flows` |

### The church's data

| Command | What it does | Before 0.12 |
| --- | --- | --- |
| `new KIND --FIELD VALUE` | Begins a record, like next week's sermon | `start` |
| `set RECORD FIELD VALUE [--by PERSON] [--note WORDS]` | Saves what a person said. A file is given as a path. | `set` |
| `unset RECORD FIELD` | Takes a field off, so that a step can make it | `unset` |
| `show RECORD [FIELD]` | Shows a record: every field, who gave it, who said yes, and where it was posted | `show` |
| `find KIND [WORDS] [--FIELD VALUE]` | Looks for records. `--missing FIELD` finds those that lack one, and `--made-before VERSION` those that an older ChurchKit made. | `find`, `songs`, `clips` |
| `log [RECORD, FIELD or PERSON] [--since DAY]` | Shows what happened | `show` |
| `note RECORD WORDS` | Adds a note to the log | `note` |
| `field list [KIND]` | Lists every field, with what can be written in it | `pieces` |
| `transcript correct RECORD --from WORDS --to WORDS` | Corrects a word in a transcript. `transcript check` looks for gaps, `transcript again` makes a new one, and `transcript try --hint WORD` shows whether a hint helps. | `transcripts` |
| `service save-order RECORD NAME` | Keeps an order of service for others to begin from | `save-order` |
| `service serving DAY ROLE NAME` | Writes down who does something on a day | `serving` |
| `song same ID ID` | Says that two songs are the same, and puts them together. `song different` says that they aren't. | `songs` |

### Tools and providers

| Command | What it does | Before 0.12 |
| --- | --- | --- |
| `use PROVIDER.TOOL [RECORD] [--SETTING VALUE]` | Uses one tool, outside a flow | `use`, `make`, `send` |
| `tool list` | Lists every tool | `tools`, `tasks` |
| `tool show NAME [--task]` | Shows a tool: its contract, and every setting with where it comes from. With `--task`, what the agent is asked. | `tool`, `tasks` |
| `provider list` | Lists every provider: those that are set up, and those that would work here | `providers` |
| `provider show ID` | Shows one, and everything that names it | `provider`, `place` |
| `provider add PROVIDER ID` | Sets one up, step by step | `provider` |
| `provider check [ID]` | Checks one, or all that are due | `provider` |
| `provider off ID` | Turns one off | `place` |
| `outbox show [CODE]` | Shows what's waiting to be sent, and why | New |
| `outbox send` | Sends what can be sent | New |
| `outbox drop CODE` | Takes something out before it goes | New |

### People

| Command | What it does | Before 0.12 |
| --- | --- | --- |
| `people [--asked]` | Shows who's who. With `--asked`, who's asked what. | `people`, `who`, `map` |
| `people add NAME` | Writes someone down. `people change`, `people remove` and `people hello` do what they say. | `people` |
| `people admin NAME --instead-of NAME --why WORDS` | Makes someone an admin when the only one is gone | `people` |
| `people import FILE` | Brings in a list of people from a table | `people` |
| `may ACTION --by PERSON` | Says whether someone may do or ask for something | `may`, `requests` |
| `question list [--for PERSON]` | Lists what's open, and who's asked | `asked` |
| `question answer CODE --by PERSON --means yes --words WORDS` | Hands in an answer. `--means` is one of `yes`, `no`, `change`, `found` and `unclear`. | `answer`, `pass` |
| `question check` | Reads replies, reminds people, and asks the next person | New |
| `ask WHO WORDS` | Asks someone what they think. It's never a yes to anything. | `ask` |
| `tell WHO WORDS` | Sends someone a message, in the way they're reached | `tell` |
| `change list` | Lists changes to flows, settings and people that wait for a yes. `change show` has the details. | `agree` |

### ChurchKit itself

| Command | What it does | Before 0.12 |
| --- | --- | --- |
| `check` | Reads everything, says what's wrong, and changes nothing | `check`, `checks` |
| `save [WORDS]` | Saves to the church's repository now | `save` |
| `get` | Brings in what was saved from another computer | `pull` |
| `look PART` | The church's look: `look status`, `look show`, `look approve`, `look remember` | `design` |
| `setup` | Says what's next in the setup. Its parts can be run by themselves: `setup skills`, `setup fetch`, `setup website`, `setup copy`, `setup send-from-here`. | `setup`, `skills`, `fetch` |
| `update [--to VERSION]` | Gets a new version, and moves the data if it has to. `update show` says what's new, and `update done` that the agent has done its part. | `update`, `version`, `migrate` |
| `report KIND` | Tells the people who make ChurchKit about something. `report look WORDS` searches what others wrote. | `report` |

### What became of the others

| Before 0.12 | Why it's gone |
| --- | --- |
| `remind` | A reminder is a step with `churchkit.send-message`, in a flow for services. |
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
| `config/church.yaml` | The church's settings | [The church's settings](church-files.md#the-churchs-settings) |
| `config/people.yaml` | Its titles | [Titles and roles](church-files.md#titles-and-roles) |
| `config/who-may.yaml` | Who may do what | [Who may do what](church-files.md#who-may-do-what) |
| `config/agent.yaml` | Its agent, and what it can do | [The agent](church-files.md#the-agent) |
| `config/providers/<id>.yaml` | One configured provider | [Configured provider](church-files.md#configured-provider) |
| `custom/providers/<name>/` | A provider of its own: `provider.yaml`, and a file for each tool | [Provider](tool-files.md#provider) |
| `custom/kinds/<name>.yaml` | A kind of record of its own | [A kind of record of the church's own](church-files.md#a-kind-of-record-of-the-churchs-own) |
| `custom/rules/<name>.yaml` | A rule of its own | [A rule of the church's own](church-files.md#a-rule-of-the-churchs-own) |
| `custom/skills/<name>/SKILL.md` | A skill of its own |  |
| `custom/blocks/<name>.typ` | A block of its own for the bulletin |  |
| `design/` | Its look: colors, fonts, designs |  |
| `branding/` | Its logo |  |
| `resources/<provider>/notes.md` | The agent's notes about how a website works |  |
| `resources/<provider>/` | Files that a provider's settings point to, like this week's announcements |  |
| `data/topics.json` | Its list of topics | [The church's topics](records.md#the-churchs-topics) |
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
| `data/<kind>/<id>.json` | A record of a kind of the church's own |  |

### What ChurchKit writes while it works

| File | What it is | Its fields |
| --- | --- | --- |
| `data/runs/<flow>/<record id>.json` | One flow at work on one record | [Run](work-files.md#run) |
| `data/questions/<code>.json` | A question, while it's open | [Question](work-files.md#question) |
| `data/outbox/<code>.json` | Something on its way out | [Outbox entry](work-files.md#outbox-entry) |
| `data/log/<year>-<month>/<computer>.jsonl` | The log, one line for each thing that happened | [Log line](work-files.md#log-line) |
| `data/versions/<kind>/<id>/<field>/` | Older versions of words and pictures |  |
| `data/providers/<id>.json` | How a provider is doing | [How a provider is doing](work-files.md#how-a-provider-is-doing) |
| `data/agreed/<kind>/<id>.json` | A flow, a setting or a person as someone said yes to it | [What was agreed](work-files.md#what-was-agreed) |
| `data/schedule.json` | When each required schedule last ran | [The schedule: when each one ran](work-files.md#the-schedule-when-each-one-ran) |
| `data/computers.json` | Which computers there are, and which one sends | [Computers](work-files.md#computers) |
| `data/churchkit.json` | Which version this is, and which form the data is in | [ChurchKit's version here](work-files.md#churchkits-version-here) |
| `data/reports/<code>.json` | A report to the people who make ChurchKit | [Report](work-files.md#report) |

### Only on this computer

| File | What it is | Its fields |
| --- | --- | --- |
| `work/<kind>/<id>/` | A record's big files: recording, video, subtitles |  |
| `work/workers/<code>/step.json` | What a worker has to do | [Worker: what to do](work-files.md#worker-what-to-do) |
| `work/workers/<code>/status.json` | What it's doing | [Worker: status](work-files.md#worker-status) |
| `work/workers/<code>/result.json` | What came out | [Worker: result](work-files.md#worker-result) |
| `work/workers/<code>/log.txt` | Everything it printed |  |
| `work/agent-tasks/<code>/task.md` | What the agent has to do |  |
| `work/agent-tasks/<code>/answer.json` | Its answer | [Agent task: answer](work-files.md#agent-task-answer) |
| `work/agent-tasks/<code>/status.json` | Where the task stands | [Agent task: status](work-files.md#agent-task-status) |
| `work/faults/<id>.json` | A bug in ChurchKit | [A bug that happened](work-files.md#a-bug-that-happened) |
| `work/locks/` | Locks, so that two commands don't get in each other's way |  |

## The schedule

What has to run regularly. [The agent](agent.md#the-schedule) explains it.

| Name | How often | What it runs | What it does |
| --- | --- | --- | --- |
| `outbox` | Every 3 hours | `churchkit outbox send` | Sends what's waiting |
| `work` | Every 3 hours | `churchkit flow continue` | Goes on with flows that can go on, and hands over agent tasks that nobody finished |
| `questions` | Every hour | `churchkit question check` | Reads replies, reminds people, and asks the next person. Not at night. |
| `providers` | Every week | `churchkit provider check` | Checks the ones that haven't been used, so a problem shows up before Sunday |

## Skills

> **Proposed.** Open: [Which skills are there, and what's in each one?](open-questions.md#skills)

| Skill | When the agent uses it | Its commands | Before 0.12 |
| --- | --- | --- | --- |
| `flows` | A flow is running, or the schedule started it | `flow start`, `flow continue`, `flow answer`, `flow status` | `church-sermon` |
| `writing-flows` | Someone wants something done every week, or wants it done differently. It asks who should approve what people will see. | `flow list`, `flow show`, `tool list`, `change list` | `church-flows`, `church-reminders` |
| `changing-something` | Someone says that a title, a name or a post is wrong. It shows the new version before it's saved, if people will see it. | `show`, `set`, `flow again`, `use` | `church-corrections` |
| `questions` | Someone answered, or the schedule started it | `question list`, `question answer`, `question check` | `church-sermon` |
| `outbox` | Something hasn't gone out, or the schedule started it | `outbox show`, `outbox send`, `outbox drop` | New |
| `people` | Someone new, a new address, a title, or "Who approves that?" | `people`, `people add`, `may`, `change list` | `church-people` |
| `providers` | A website, a mailbox or a key has to be connected, or has stopped working | `provider list`, `provider add`, `provider check` | `church-connections` |
| `finding` | "When did we last preach on Romans?" | `find`, `show`, `log` | `church-search` |
| `old-sermons` | Sermons from before ChurchKit, or many at one time | `flow start`, `find` | `church-old-sermons` |
| `clips` | Short parts of a sermon | `find`, `use`, `flow start` | `church-clips` |
| `services` | An order of service, a bulletin, slides, or who serves | `new`, `service save-order`, `service serving`, `use` | `church-service`, `church-bulletin` |
| `songs` | Songs, their words, and when they were sung | `find`, `song same`, `use` | `church-songs` |
| `look` | How something looks | `look` | `church-look` |
| `website` | The sermon website, or taking a sermon down | `use`, `set`, `setup website` | `church-website` |
| `building` | The church needs something that ChurchKit doesn't have. It looks first at what others have shared. | `report`, `tool show`, `check` | `church-build`, `church-ideas` |
| `trouble` | Something failed | `flow status`, `provider check`, `report` | `church-report` |
| `voice` | Someone asks for a sermon, a prayer or advice, or a sermon seems to leave the creeds | None | `church-voice` |
| `setup` | ChurchKit is new here, or this agent is | `setup`, `check` | `church-setup` |
| `updates` | There's a new version | `update`, `change list`, `check` | `church-update` |

## Messages

> **Proposed.** Open: [What exactly does each message say?](open-questions.md#messages)

The words of everything that ChurchKit writes to people. What's in braces is filled in. If a blank is empty, its line is left out.

### approval

**When:** A step has made something, and has an `approval` line. **To:** whoever is asked.

> Hi {name}! This is the AI agent that helps {church}.
>
> {question} It's for {record}.
>
> {what it is, whole}
>
> Good to know: {notes}
>
> If it's good, just say so. It's then used for {what comes next}. If something should be different, tell me what, and you'll get a new one. Nothing goes out without a yes.

### approval-again

**When:** It was made over. **To:** everyone who was asked before.

> Here's the new {field} for {record}. {who} asked for this: "{note}"
>
> {what it is, whole}
>
> Is it okay now?

### change-asked

**When:** One person wants a change. **To:** everyone else who was asked.

> {who} asked for a change to the {field} for {record}, so you don't have to answer my last message. You'll get the new one when it's ready.

### settled

**When:** There are enough yeses. **To:** everyone who hasn't answered yet.

> {who} said yes to the {field} for {record}, so you don't have to answer anymore. Thanks!

### next-person

**When:** Nobody has answered in time. **To:** whoever is next.

> Hi {name}! This is the AI agent that helps {church}. I haven't heard back from {who}, so I'm asking you.
>
> {the question, as it was asked}

### find-out

**When:** The rule says `can_approve` is false. **To:** someone who can find out, and can't approve.

> Hi {name}! This is the AI agent that helps {church}. I need an answer from {who}, and I haven't been able to reach them.
>
> {the question, as it was asked}
>
> Could you ask them, and tell me what they say, in their own words? You don't have to decide it yourself.

### reminder

**When:** A day has gone by without an answer. **To:** whoever was asked.

> Hi {name}, I still need your answer about the {field} for {record}. Is it okay as it is?

### missing

**When:** A person has to give something, and no step is left that could make it. **To:** whoever `missing` names.

> Hi {name}! This is the AI agent that helps {church}. For {record}, I still need {the fields}. Could you send me that? If you only know part of it, send me that part.

### opinion

**When:** Someone wants to know what they think. **To:** whoever is asked.

> Hi {name}! This is the AI agent that helps {church}. I have a question for you.
>
> {the question}
>
> Just reply in your own words. Nothing is posted because of your answer.

### decision

**When:** The church decides something. **To:** everyone who decides.

> Hi {name}! This is the AI agent that helps {church}. I need a yes or a no from you, and from {who else decides}. It's about this:
>
> {the exact words}
>
> If you'd like it to be different, tell me how. Everyone then sees the new version before it counts.

### hello

**When:** They've been written down. **To:** someone new, or with a new address.

> Hi {name}! This is the AI agent that helps {church}. I may write to you here when the church has a question for you. Could you write back a word or two, so I know that this reaches you?

### serving

**When:** A church has a step for it. These words are only a start. **To:** whoever serves.

> Hi {name}! You're on {role} this {day}, at {time}. If you can't make it, let me know.

### day-passed

**When:** Something had a day to go out, and nothing ran on that day. **To:** whoever `missing` names.

> {record} was supposed to go out on {day}, and it didn't. It's ready. When should it go out?

### nobody-answered

**When:** Everyone was asked, and nobody answered. **To:** an admin.

> Nobody has answered about the {field} for {record}. I asked {who, how and when}. You can say yes or no yourself, or tell me who else to ask. Until then, it waits.

### said-no

**When:** Someone said no. **To:** whoever may settle it.

> {who} said no to the {field} for {record}: "{words}"
>
> It's on hold. Should it be made over, and how? Or should this sermon not go out?

### provider-broke

**When:** A provider stopped working. **To:** whoever `problems` names.

> {provider} isn't working: {why}. This is waiting because of it: {what's waiting}. Everything else goes on.
>
> To fix it: {what to do}. After that, it goes out by itself.

### step-failed

**When:** A step can't be done, after every try. **To:** whoever `problems` names.

> I couldn't {what the tool does} for {record}: {why}. This is waiting because of it: {what's waiting}. {what to do}

### not-sure

**When:** Something may have been posted, and ChurchKit can't tell. **To:** whoever `problems` names.

> I can't tell whether {record} was posted to {provider}. Could you look, and tell me if it's there? I won't post it again until I know.

### gone-there

**When:** A post isn't there anymore. **To:** whoever `problems` names.

> The post of {record} isn't on {provider} anymore. Did someone take it down on purpose? If so, I'll leave it. If not, I can post it again.

### dropped

**When:** Something was too late to be useful. **To:** whoever `problems` names.

> {what it is} for {record} didn't go out in time, because {why}. I've dropped it.

### change-waits

**When:** A flow, a setting or a person was changed. **To:** whoever may say yes to it.

> {who} changed {what}. Here's what would be different:
>
> {each difference}
>
> Is that okay? Until you say yes, it goes on as before.

### new-admin

**When:** The only admin was gone, and someone else was made one. **To:** everyone with a title.

> {who} can't be reached anymore, so {new admin} now decides about how ChurchKit works here. The reason: {why}. If that isn't right, tell me.

### bug

**When:** ChurchKit itself broke. **To:** whoever `problems` names.

> ChurchKit itself has a bug, and it stopped this: {what}. It isn't anything you did. {whether it was reported}

## What became of the old settings

Every setting that isn't here kept its name.

| Before 0.12 | Now |
| --- | --- |
| `cut-recording.copy` | `quick`, because `copy` means something else in other tools |
| `fetch-recording.place` | `copy`: which copy of the recording |
| `fetch-recording.provider` | The provider stands before the dot |
| `find-clips.sermon` | The record that the tool is used on |
| `find-clips.title` | `churchkit set`, after the clip has begun |
| `find-clips.why` | `churchkit set`, after the clip has begun |
| `find-post.place` | `of`: the tool that would have posted it |
| `find-post.provider` | The provider stands before the dot |
| `hand-over.file` | `sermon.recording` |
| `hide-stream.place` | `copy` |
| `hide-stream.how` | It's in the provider's runbook |
| `import-archive.endings` | `kinds` |
| `import-podcast.provider` | The provider stands before the dot |
| `import-podcast.place` | The id of the configured provider |
| `import-podcast.feed_file` | Gone. It was for trying things out |
| `import-youtube.provider` | The provider stands before the dot |
| `import-youtube.place` | The id of the configured provider |
| `import-youtube.video` | The setting `import_from` can be the address of one video |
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
| `post.provider` | The provider stands before the dot |
| `post-clip.place` | The id of the configured provider |
| `post-clip.provider` | The provider stands before the dot |
| `post-story.place` | The id of the configured provider |
| `post-story.provider` | The provider stands before the dot |
| `remind.role` | `to`, like `role.slides` |
| `remind.title` | `to`, like `title.deacon` |
| `remind.person` | `to`, like `person.john-carter` |
| `remind.message` | `words` |
| `save.provider` | `saves_with` in the church's settings |
| `save.message` | `note` |
| `take-in.date_when_missing` | The setting of the same name on `take-in-recording`. A person who gives a recording gives its date too |
| `take-in.speaker` | The setting of the same name on `take-in-recording` |
| `take-in.file` | `sermon.recording` |
| `take-in.date` | `sermon.date` |
| `take-in.title` | `sermon.title` |
| `take-in.passage` | `sermon.passage` |
| `transcribe.much` | It's a fixed number for now: 5 words in 100 |
| `write-clip-posts.places` | `for` |
| `write-clip-posts.per_place` | `per_post` |
| `write-posts.places` | `for` |
| `write-posts.per_place` | `per_post` |
| `drive.kinds` | The setting `kinds` of `take-in-recording` |
| `email.to` | `problems` and `missing` in the church's settings, and `approval` in a flow |
| `email.answers_from` | The same. An answer counts if it comes from someone who was asked |
| `email.made_to` | The setting `to` of `send-message` |
| `facebook.credential` | `keys` in the configured provider |
| `folder.path` | `made` |
| `gemini.credential` | `keys` in the configured provider |
| `github.paths` | Gone. The church's folders are always saved, and nothing else |
| `github.upstream` | `updates.from` in the church's settings |
| `github.credential` | `keys` in the configured provider |
| `github.look_for_updates` | `updates.look` in the church's settings |
| `github.hold` | `updates.stay_on` in the church's settings |
| `spotify.also_feed` | `looks_with`, with a provider of the kind `podcast-feed` |
| `youtube.altered` | `sermon.ai_content` |
| `youtube.altered_note` | The line is fixed for now, and `write-posts` adds it |

### And of the old files

| Before 0.12 | Now |
| --- | --- |
| `church.toml` | `config/church.yaml` |
| `config/notify.toml` | `problems` in `config/church.yaml`. Each person is reached in their own way |
| `config/requests.toml` | `requests` in `config/who-may.yaml` |
| `config/who-may.toml` | `config/who-may.yaml`. Titles are in `config/people.yaml`, and `missing` is in `config/church.yaml` |
| `config/people.toml` | Gone. A list of people is brought in once, with `churchkit people import` |
| `config/data.toml` | Gone. A kind of the church's own says where it's kept |
| `config/reports.toml` | `reports` in `config/church.yaml` |
| `config/<check>.toml` | `custom/rules/<name>.yaml` |
| `config/<provider>.toml` | `config/providers/<id>.yaml` |
| `config/<tool>.toml` | `tools` in `config/providers/<id>.yaml` |
| `config/<tool>.prompt.md` | The setting `instructions`. A whole text of the church's own takes a tool of its own |
| `data/progress/` | `data/runs/`, `data/questions/`, and the fields of each record |
| `data/kit.json` | `data/churchkit.json` |
| `agent/kit-version` | `data/churchkit.json` |
| `agent/reports/` | `data/reports/` |
| `agent/flows.json` | Gone. A flow that nobody needs is in `flows/put-away/` |

## Small shapes

These are used in many places. They're in `spec/schemas/common.schema.json`.

| Shape | What it is | How it's written |
| --- | --- | --- |
| `id` | A name that ChurchKit can use in a file name and in a flow. | Small letters, digits and hyphens, like `main-channel` |
| `field-name` | The name of a field. | Small letters, digits and underscores, like `sermon_bounds` |
| `code` | A short code that ChurchKit makes up for something that's open. | Four of the characters `0` to `9` and `a` to `f`, like `4f2a` |
| `date` | A day, by the church's clock. | A date, like `2026-03-08` |
| `clock` | A time of day, by the church's clock. | A time on a 24-hour clock, like `10:30` |
| `when` | An exact moment, in universal time. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `duration` | A length of time. | A number and `minutes`, `hours`, `days` or `weeks`, like `3 hours` |
| `seconds` | A place in a recording, in seconds from its start. | A number of seconds, like `591.4` |
| `passage` | A Bible passage. | A reference that starts with a book of the Bible, like `John 10:1-18`. Several are joined with `; ` |
| `address` | A web address. | An address that starts with `https://` |
| `fingerprint` | A mark that changes when what it was made from changes in any way. | `sha256:` and 64 characters. ChurchKit works it out |
| `version` | Which version of something, counted from 1. | A whole number from 1 |
| `who` | Somebody, by what they are, by what they do that day, or by name. | A title from the church's list, like `elder` |
| `anyone` | One name, or several. Any of them will do. | One name like `title.elder`, or a list like `[title.elder, person.ada-vale]` |
| `person` | One person. | `person.` and their id, like `person.john-carter` |
| `record` | One certain record. | Its kind, a slash and its id, like `sermon/2026-03-08-the-good-shepherd` |
| `thing` | One certain thing that ChurchKit keeps: a record, a flow, a provider, a setting. | Its kind, a slash and its id, like `sermon/2026-03-08-the-good-shepherd` or `provider/main-channel` |
| `field` | A field, with the kind of record in front. | The kind of record, a dot and the field, like `sermon.passage` |
| `step` | A step of the same flow. | `step.` and its name, like `step.level` |
| `tool` | Who does it, and what. | The id of a configured provider, a dot and one of its tools, like `whisper.transcribe` |
| `by` | Who or what did it. | `person`: Somebody at the church<br>`agent`: The church's agent<br>`helper`: A helper<br>`tool`: Code, with no AI and no person |
