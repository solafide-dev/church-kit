<!-- Made by spec/make.py from the files in spec/. Change those, and not this page. -->

# Lists

Everything that has a name: commands, messages, permissions, tools, providers, skills and files.

## Commands

A command is a thing and what to do with it, like `churchkit flow start`. At most one id stands inline, and everything else has a full name.

Every command also takes:

- `--from PERSON`: Who asked for it or said it. It's `agent` for what the agent decided by itself. Without it, that's the agent's main chat, which counts as an admin.
- `--brought-by PERSON`: Who passed it on, if someone else said it.

### Flows

| Command | What it does | Permission |
| --- | --- | --- |
| `flow list` | Lists the church's flows. |  |
| `flow show FLOW` | Shows a flow's steps, what each one waits for, and who has to say yes. Where nobody has to, it says so. |  |
| `flow save FLOW --file PATH` | Adds a flow, or puts a new version in its place, after checking it. | change-flows |
| `flow remove FLOW` | Removes a flow. | change-flows |
| `flow start FLOW --record RECORD` | Starts a flow on a record. | change-flows |
| `flow status [RUN]` | Says where a run stands, what needs the agent now, and which file to watch. Without an id, it's everything that's open: runs, messages and the outbox. |  |
| `flow wait RUN --at-most DURATION` | Answers like `flow status`, as soon as the agent can do something or the run is over, and at the latest after that time. It's for an agent that can't watch a file. |  |
| `flow do RUN --step STEP [--record RECORD]` | Does a step that can be done now. If it's the agent's part, the answer is the task. `--record` says which record, if the step works on several. |  |
| `flow hold RUN --reason WORDS` | Puts a run on hold. Nothing of it goes out until it's released. |  |
| `flow release RUN --reason WORDS` | Ends a hold, so that the run goes on. The agent can do that when what it held the run for is settled. The log says who released it and why. | change-flows, or none if the agent releases what it held itself |
| `flow stop RUN --reason WORDS` | Ends a run for good. | change-flows |
| `task finished TASK` | Hands in the answer to an agent task. If something is missing or has the wrong form, it says what. |  |

### Messages

| Command | What it does | Permission |
| --- | --- | --- |
| `message new --to PERSON --words WORDS` | Makes a message in the agent's own words, for the way that person is reached. |  |
| `message sent MESSAGE` | Says that the agent has sent it. |  |
| `message failed MESSAGE --reason WORDS` | Says that it couldn't be sent. The answer has the next way to reach that person, and the admins hear what broke. |  |
| `message answered MESSAGE --means MEANING --words WORDS [--chose NUMBER] [--field FIELD --value VALUE]` | Hands in what someone answered: `yes`, `change`, `cancel` or `given`, with their exact words. `--chose` is the number of the choice that they picked. `--field` and `--value` can be there several times, for what they gave. |  |

### Records

| Command | What it does | Permission |
| --- | --- | --- |
| `record new KIND [--field FIELD --value VALUE]` | Begins a record. |  |
| `record find KIND [--field FIELD --value VALUE] [--missing FIELD]` | Finds records by what they have, or by what they lack. |  |
| `record show RECORD` | Shows a record, and for each field who gave it and who said yes to it. |  |
| `record set RECORD --field FIELD [--value VALUE] [--file PATH]` | Saves something that a person gave or put right. It answers with what will be made again, and with every post that still shows the old version. If it's a date, the answer also lists the one-time tasks on the schedule, and the agent decides whether one of them has to move. | change-people, for a person |
| `record feedback RECORD --field FIELD --words WORDS` | Keeps what someone wants different, for the next version. |  |
| `record approve RECORD --field FIELD --words WORDS [--override]` | Saves the yes of someone who may approve it and has seen it, but wasn't asked. With `--override`, an admin goes over someone's no. |  |
| `record remove RECORD` | Deletes a record. | admin |

### Tools and providers

| Command | What it does | Permission |
| --- | --- | --- |
| `tool list` | Lists the tools that this church can use. |  |
| `tool show TOOL` | Shows a tool: what it needs and makes, its settings, and what the agent is asked. |  |
| `tool use TOOL [--record RECORD] [--settings JSON]` | Uses one tool outside a flow. | post, if it sends something |
| `provider list` | Lists the providers that are set up, and the others with what each one costs. |  |
| `provider add ID --provider PROVIDER` | Sets one up, step by step, and proves that it works. | change-settings |
| `provider check [ID]` | Says whether it's still connected. |  |
| `provider remove ID` | Removes one. | change-settings |

### The outbox

| Command | What it does | Permission |
| --- | --- | --- |
| `outbox send [ENTRY]` | Sends what can go out now. With an id, it's that one, also if it was held or unsure. After that, it isn't held again for the same reason. | post, for one that's held or unsure |
| `outbox cancel ENTRY --reason WORDS` | Cancels one, so that it's never sent. | post |
| `outbox send-from-here` | Says that this folder is the real one and not a copy. | admin |

### Settings, the schedule and the rest

| Command | What it does | Permission |
| --- | --- | --- |
| `setting list` | Lists every setting of the church and its providers, what it is and what it could be. |  |
| `setting set SETTING --value VALUE` | Changes one, like `church.time_zone` or `youtube.channel`. | change-settings |
| `schedule show` | Lists what should be on the agent's schedule, and what should have started and didn't. |  |
| `schedule set NAME [--cron CRON] [--at WHEN] --prompt WORDS` | Adds a task or changes it. The agent does the same on its own schedule. | change-flows |
| `schedule remove NAME` | Removes a task. | change-flows |
| `schedule started NAME` | Says that a task has started. That's how one that didn't is noticed. |  |
| `log show [--about THING]` | Shows what happened, all of it or about one thing. |  |
| `draw WHAT` | Makes a picture to show someone: `flow/NAME`, `run/ID`, `people`, or `asked` for who's asked what. |  |
| `check` | Reads every file and says what doesn't fit its schema. |  |
| `skills link` | Links the skills to where this agent looks, and checks that `AGENTS.md` is there. |  |

## Messages

The agent can put these in its own words. Everything to approve has to be in them, and what a person said stays exact.

### yes

**When:** A step has made something, and has an `approval` line. If the step works on several records, there's one message for each record. **To:** Each person that the step names.

```text
Hi {name}, this is the church's AI agent. Is this okay for {what it's for}?

{everything that the step made}

Reply with a number, or in your own words:
{if there are several to choose from, each has a number, and picking one is the yes to that one:}
1 - {the first one}
2 - {the second one}
3 - None of these. Tell me what should be different
4 - No, and {what a cancel would stop}
{if there's only one:}
1 - Yes
2 - No, change it. Tell me what should be different
3 - No, and {what a cancel would stop}
```

### missing

**When:** A step asks someone for something, and it isn't there yet. **To:** Whoever the step names.

```text
Hi {name}, this is the church's AI agent. For {what it's for}, I still need {everything that's missing}. Can you send me that?
```

### trouble

**When:** Something broke, or a step has waited longer than its `help_after`, or longer than the agent thinks is right. **To:** The admins.

```text
Hi {name}, this is the church's AI agent. {What it's for} is stuck.

What's wrong: {what broke, or who didn't answer}
What's waiting: {what can't go on}
What you can do: {what would help}

How do we proceed?
```

### changed

**When:** Someone wanted something different, or something they said yes to has changed. **To:** Everyone else who was asked about it.

```text
Hi {name}, {who} asked for a change to {what}: "{their words}" I'll send you the new version.
```

### decide

**When:** Something looks off, is too late, may be out already, or is an only copy that's due to be deleted. **To:** Whoever approves it, or else the admins.

```text
Hi {name}, this is the church's AI agent. {What looks off, and what I don't know.} I haven't done anything yet.

Reply with a number, or in your own words:
1 - {one thing I could do}
2 - {another thing I could do}
```

### tell

**When:** A step tells someone something. If a post is late, there's a second one when it's up. **To:** Whoever the step names.

```text
{what is true at this moment}
```

## Permissions

An admin has all of them. What's given to nobody else is the admins' alone.

| Permission | What it allows |
| --- | --- |
| `change-flows` | Changing flows and the schedule, starting and stopping a flow, and releasing one that's held. |
| `change-people` | Changing people, their roles and what they may do. |
| `change-settings` | Changing settings and providers. |
| `update` | Getting a new version of ChurchKit. |
| `post` | Posting something outside a flow, and deciding about something in the outbox. |
| `add-sending-tools` | Adding a tool of the church's own that sends something. |

## Tools

Every tool in which the agent has a part also takes `instructions`: words of the church's own that are added to its task. A setting with a star has to be given. In a field's name, `this` stands for the step's own tool, and `for` for each tool in the setting `for`.

| Tool | What it does | Needs | Makes | Settings |
| --- | --- | --- | --- | --- |
| `ingest-recording` | Brings in a recording from one source. With a record, it looks for that one's. Without, it begins a record for each new one it finds. |  | `sermon.recording`, and if it can `sermon.title`, `sermon.passage`, `sermon.preacher`, `sermon.media` | `since`: Leaves out what was put there before this day. Without it, the first run without a record brings in everything that was ever there. |
| `transcribe` | Writes down what was said. | `sermon.recording` | `sermon.transcript` |  |
| `level-audio` | Evens out the sound, and keeps the original. | `sermon.recording` | `sermon.leveled` |  |
| `cut-recording` | Cuts the sermon out of a longer recording, and moves the times in the transcript with it. The longer one is kept. | `sermon.recording`, `sermon.bounds`, `sermon.transcript` | `sermon.cut`, `sermon.cut_transcript` |  |
| `make-subtitles` | Makes subtitles from the transcript. | `sermon.transcript` | `sermon.subtitles` |  |
| `write-summary` | Writes a summary from the transcript. It fills in the passage if nobody gave one and the sermon has one. | `sermon.transcript` | `sermon.summary`, and if it can `sermon.passage`, and `sermon.title` with `title_when_missing: write`, and `sermon.bounds` with `whole_service: True` | `title_when_missing`: What it does if nobody gave a title. `leave`: nothing, so someone has to give one. `write`: it writes one, with the preacher's own words where it can. `whole_service`: Whether the recording is a whole service. If so, it also finds where the sermon begins and ends. |
| `make-title-card` | Makes the Sermon Title Card, in the church's own design. If that design always shows more than the title, the step says so with `requires`. | `sermon.title` | `sermon.title_card` |  |
| `make-video` | Makes the video that goes out. If the recording is a film, it's that film. If it's only sound, it's the sound with the title card, and it can't be made without one. | `sermon.recording`, and in some cases `sermon.title_card` | `sermon.video` |  |
| `write-posts` | Writes the words for each post, all in one go. It says nothing that the preacher didn't say. | `sermon.title` | `sermon.posts.for.words`, and if it can `sermon.posts.for.title` | `for` *: Which posts to write for, each by the tool that posts it. |
| `post-video` | Posts a video. A title is enough. If the post has no words of its own, it uses the summary. If its day has passed: `send`. If it's there already: `leave`. | `sermon.video`, `sermon.title` | if it can `sermon.posts.this.link` |  |
| `post-audio` | Posts the sound as an episode of a podcast. If its day has passed: `send`. If it's there already: `leave`. | `sermon.recording`, `sermon.title`, `sermon.posts.this.words` | if it can `sermon.posts.this.link` |  |
| `change-video` | Changes the title, the words or the subtitles of a video that's up. If its day has passed: `send`. If it's there already: `replace`. | `sermon.title` |  |  |
| `publish-website` | Puts the sermon website online, with whatever is there. A sermon is on it once it has a title, and a transcript or a place where it can be played. If its day has passed: `send`. If it's there already: `replace`. | `sermon.title`, and in some cases `sermon.transcript` |  |  |
| `put-file` | Puts a file into a folder. Its name begins with the date. If its day has passed: `send`. If it's there already: `leave`. | what `field` names |  | `field` *: Which file, by its field. |
| `send-message` | Sends one message to one person, and says what came back if it can read that. If its day has passed: `ask`. If it's there already: `leave`. |  |  |  |
| `ask` | Asks someone for everything that's missing, in one message. If it's all there already, nobody is asked. |  | what `fields` names | `who` *: Who is asked. `fields` *: What is needed. |
| `ask-agent` | Gives the agent a task in the church's own words. The answer goes on the record. | what `reads` names | what `fields` names | `instructions` *: What the agent should do. `reads` *: What it's given to work from. `fields` *: What it fills in. |
| `notify` | Tells someone something. It never waits for a post to be up. If its words have the link of a post that is late, the message says that it's late, and a second one goes out when it's up. If its day has passed: `ask`. If it's there already: `leave`. | what `words` names |  | `who` *: Who is told. `words` *: What the message says. A field in braces is filled in, like `{sermon.title}`. |
| `read-service` | Reads an order of service from the church's planning program. In development. |  | `service.name`, `service.lines` |  |
| `find-songs` | Finds each song of the service in the church's library. In development. | `service.lines` | if it can `service.songs` |  |
| `add-readings` | Fills in the words of each Bible reading, from a free translation. In development. | `service.lines` | if it can `service.passage_words` |  |
| `make-bulletin` | Makes the printed bulletin as a PDF. In development. | `service.date`, `service.name`, `service.lines` | `service.bulletin` |  |
| `make-slides` | Makes the slides: words of songs, readings, and what everyone says. In development. | `service.date`, `service.name`, `service.lines` | `service.slides` |  |

## Providers

| Provider | Its tools | What it costs and takes |
| --- | --- | --- |
| `churchkit` | `cut-recording`, `level-audio`, `make-subtitles`, `write-summary`, `make-title-card`, `make-video`, `write-posts`, `find-songs`, `add-readings`, `make-bulletin`, `make-slides`, `ask`, `ask-agent`, `notify` | Free. It's ChurchKit itself. |
| `whisper` | `transcribe` | Free. It runs on the church's own computer. |
| `cohere` | `transcribe` | Free. It runs on the church's own computer. |
| `folder` | `ingest-recording`, `put-file` | Free. It takes a folder that this computer can reach. |
| `drive-script` | `ingest-recording` | Free. It takes a small script in the church's own Google account. |
| `podcast-feed` | `ingest-recording` | Free. It takes the address of the podcast's feed. |
| `youtube-browser` | `post-video`, `change-video` | Free. It takes a browser that stays signed in to the church's channel. |
| `spotify-browser` | `post-audio` | Free. It takes a browser that stays signed in to the church's Spotify account. |
| `facebook-token` | `post-video` | Free. It takes a key for the church's page, and setting that up takes about an hour. |
| `github-pages` | `publish-website` | Free. It takes a GitHub account that belongs to the church. |
| `gmail` | `send-message` | Free. It takes a Gmail account that belongs to the church. It can read replies. |
| `muse-network` | `send-message` | Free. It only works if the agent is Muse. It can read replies. |
| `chat` | `send-message` | Free. It's the agent's own chat. It can read replies. |
| `churchtrac-browser` | `read-service` | It takes a ChurchTrac account, and a browser that stays signed in to it. In development. |

## Skills

There's one for each kind of command. None says anything that a flow decides.

| Skill | When | The commands it teaches |
| --- | --- | --- |
| `running-flows` | A flow has to run, or one is still open | `flow start`, `flow status`, `flow wait`, `flow do`, `flow hold`, `flow release`, `flow stop`, `task finished`, `tool use` |
| `writing-flows` | Someone wants something done regularly, or done differently | `flow list`, `flow show`, `flow save`, `flow remove`, `tool list`, `tool show`, `draw` |
| `correcting` | Someone says that something is wrong, or wants it different | `record new`, `record set`, `record feedback`, `record remove` |
| `finding` | Someone asks what there is, or who did what | `record find`, `record show`, `log show` |
| `recordings` | Someone hands over a recording, or old ones should come in | `tool use`, `record find`, `record new` |
| `outbox` | Something hasn't gone out, or shouldn't | `outbox send`, `outbox cancel`, `outbox send-from-here` |
| `questions` | Someone has to be asked or told something, or an answer has come in | `message new`, `message sent`, `message failed`, `message answered`, `record approve` |
| `people` | Someone is new, has left, or may do something else now | `record find`, `record set`, `setting set`, `draw` |
| `providers` | Something has to be connected, or isn't anymore | `provider list`, `provider add`, `provider check`, `provider remove`, `setting list`, `setting set` |
| `scheduling` | Something has to happen at a time | `schedule show`, `schedule set`, `schedule remove`, `schedule started` |
| `setup` | ChurchKit is new here, or the agent is | `skills link`, `provider add`, `setting set`, `schedule show`, `check` |
| `updates` | There's a new version | `skills link`, `schedule show`, `check` |
| `trouble` | Something in ChurchKit itself is broken or missing | `check`, `log show`, `flow status` |

## What every agent has on its schedule

| Task | What the agent is told | What it's for |
| --- | --- | --- |
| `look-after` | Run churchkit flow status and churchkit outbox send, look for answers to what was asked, and do what you can. If something has waited too long, tell the admins once. | Finds whatever is still open. A church says at which times, a few times a day. If nothing is waiting, the agent takes it off, and puts it back when something is. |
| `compare-schedule` | Run churchkit schedule show, and make your own schedule match it. | Once a week, and also at setup and after an update. |

## Files

| Where | What's there | In the church's repository |
| --- | --- | --- |
| `flows/` | The church's flows. | yes |
| `config/` | Its settings, its providers and the schedule. | yes |
| `custom/` | What it made itself: providers and their tools, kinds of record, fields, skills. An update never touches it. A kind or a field is a JSON Schema in `custom/kinds/`. | yes |
| `data/` | Records, runs, messages, the outbox and the log. | yes |
| `notes/<provider>.md` | What the agent wrote down about a website, handed to it the next time. | yes |
| `work/` | Big files, agent tasks, and the log and status of everything in the background. | no |
| `.env` | Keys. | no |
| `providers/, .agents/skills/ and the code` | ChurchKit itself. The agent never changes it. | yes |
| `~/.churchkit/sends-from` | Which folder is the real one. It's outside the folder, so a copy doesn't have it. | no |
