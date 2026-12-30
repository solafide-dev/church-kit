<!-- Made by spec/make.py. Change what it's made from in spec/, and not this page. -->

# Open questions

What isn't decided yet: 97 questions. Each page of The Design marks the places that depend on one. What's written there is the proposal, unless the question says that it isn't on the pages yet. It isn't a decision.

**27 of them have to be talked over.** They have a choice to make, or they would change something that was decided. For the other 70, a yes is enough. Most of those follow from what was decided, or they're how ChurchKit works today. 43 are new, and say so.

A number in parentheses, like (71), is the decision that a quote comes from. When a question is settled, it's taken off this list, and the mark on the page goes.

**To be talked over:**

1. [Which sermon does a flow work on when the clock starts it?](#which-record)
2. [Should a step wait for what it could use, if this flow is making it?](#wait-for-optional)
3. [Which command takes an answer that someone gives in the chat?](#chat-answers)
4. [Who publishes the website: the church's computer, or GitHub?](#website-who)
5. [Where are the words and the link of each post kept?](#posts-shape)
6. [Does the church have a record of its own?](#church-record)
7. [What is a sermon called before it has a title?](#ids)
8. [What still happens after a flow is finished?](#flow-finished)
9. [What should a flow be able to say that it can't yet?](#flow-cant-say)
10. [Which tools are there, and what are they called?](#tool-names)
11. [Which providers should ChurchKit come with?](#helper-tools)
12. [How does a church write down its providers: one list, or a file for each?](#provider-files)
13. [What is looked at before a flow starts?](#preflight)
14. [What does an `approval` line mean on a step that sends?](#approval-on-send)
15. [What does a yes cover if a step made several things?](#yes-covers)
16. [What happens after a no?](#settling)
17. [What exactly does each message say?](#messages)
18. [Where are people kept, and what about a list that the church keeps somewhere else?](#people-kept)
19. [What can keep something from going out, besides a missing yes?](#other-stops)
20. [What are the commands called?](#commands)
21. [Which form does a line of the log have?](#log-shape)
22. [Which skills are there, and what are they cut by?](#skills)
23. [How does the flag about the creeds fit with a log of everything?](#creeds)
24. [What's still missing about recordings and clips?](#recordings)
25. [What's still missing about services, songs, bulletins and slides?](#services)
26. [What's still missing about the look?](#look)
27. [What's still missing about the website?](#website)

## The first ones

Other pages depend on these, so they come first.

<a id="which-record"></a>

### Which sermon does a flow work on when the clock starts it?

It's Sunday at three. The flow starts, and there's a file called "Sunday service.mp3" in the folder. ChurchKit has to know whether that belongs to the sermon that got its title on Tuesday, to a new one, or to none.

- **The sermon of that day.** If someone began it earlier in the week, that's the one. If not, it's begun now. The recording is then looked for, and has to fit that day.
- **Whatever the first step finds.** Each new recording begins a sermon, and its date comes from the file's name or from a person. That's how it is today.

**Proposed:** The sermon of that day. If there are two that day, the flow runs for each of them. If there's none, one begins with only its date. It's the same for a service. `{ at: Thursday 09:00, for: Sunday }` means next Sunday's. A flow that watches for something new, like a podcast, says `finds` and names the tool.

It also has to be said which file fits. Proposed: if there's a date in its name, that has to be the day. If there's none, it's the day that it was put there. If two files fit, or one file fits two sermons, ChurchKit asks. An import looks for a sermon with the same date and title first, so that one that's here already doesn't get a second record.

*This one has to be talked over.* On [What a church writes](church-files.md), [Flows](flows.md).

<a id="wait-for-optional"></a>

### Should a step wait for what it could use, if this flow is making it?

A YouTube video can go up without subtitles. If a church forgets to write `requires: [sermon.subtitles]`, the video goes out before the subtitles are done, and nobody notices until someone looks. The same goes for the evened-out sound.

**Decided before:** Of what's only nice to have: "that has to be defined church by church" (68). The pages have it that way now.

- **Only what's in `requires`.** Everything is said out loud. A forgotten line means that it goes out without.
- **Whatever this flow makes, unless the church says not to.** If a flow has a step for subtitles, it's because the church wants them. A step that shouldn't wait says so, like `without: [sermon.subtitles]`. This changes what was decided.

**Proposed:** The second one, because it's safe if someone forgets. It only counts what a step always makes. What a step may find, like a passage, is waited for only with `requires`, or some flows would wait for themselves. And it leaves out whatever only comes back from the outbox: if YouTube is down for three weeks, the website can't wait three weeks for the video's link.

*This one has to be talked over.* *The proposal isn't on the pages yet.* On [Flows](flows.md), [What tools and providers say about themselves](tool-files.md).

<a id="chat-answers"></a>

### Which command takes an answer that someone gives in the chat?

John gets an email and answers it. That reply belongs to one question. But the owner just writes "Looks good" in the chat, maybe while two questions are open. Nothing says how that finds its question. `flow answer` is for agent tasks.

- **A command of its own:** `churchkit question answer 91c0 --by person.ada-vale --means yes --words "Looks good"`. The agent looks up what's open for that person, and asks if it isn't clear which one they mean.
- **Each question in the chat is an agent task,** and the reply is handed in with `flow answer`.

**Proposed:** The first one. An answer in a chat can come at any time, and nobody should have to have a task for it.

In the chat, `--by` can only be the owner. If the owner writes "John says it's fine", that's the owner's word, and not John's yes.

*This one has to be talked over.* On [Approvals and questions](approvals.md).

<a id="website-who"></a>

### Who publishes the website: the church's computer, or GitHub?

Today, GitHub makes the website by itself whenever something it shows is saved. It isn't a step, it isn't in the outbox or the log, and if it fails, only GitHub knows. In this design, `github-pages.publish-website` is a step like any other.

- **The church's computer.** It's a step with a real result. The computer needs a key for the website's repository, or git that's signed in there.
- **GitHub.** The step saves the work, GitHub does the rest, and ChurchKit looks at the website until the new one is up. No key is needed on the computer. A change that has nothing to do with the step can publish the website, too.

**Proposed:** The church's computer. Both are in the list of providers, so a church could still pick the other one.

*This one has to be talked over.* On [The website](website.md).

<a id="posts-shape"></a>

### Where are the words and the link of each post kept?

Flows wait for things like "the YouTube link" and "the words for Facebook", so each of those needs an exact name. Today, the words are in one place until they're posted, and the link is in another.

**Decided before:** "posts (what was put out)" are a list of their own, next to `media` (22). The first choice changes that a little: the words are there before the post is out.

- **One place for each post,** by provider and tool: `sermon.posts.main-channel.post-video` has its title, words, link, and when it went up. The name in a flow is long, and it can't mean anything else.
- **By a name that the flow gives,** like the step's name: `sermon.posts.youtube.link`. It's shorter, but it changes when someone renames a step.

**Proposed:** The first one.

Each post's title and words then have a version and a yes of their own. Once a post is up, only `change-post` changes its words. It brings the new ones along, and they're in the record once the change is up.

*This one has to be talked over.* On [What ChurchKit keeps](data.md), [Records, field by field](records.md).

<a id="church-record"></a>

### Does the church have a record of its own?

A flow works on one record, and a step runs when the data that it needs is there. For a flow about the whole church, like making the website again, there's no sermon that could hold that data.

- **One record for the church,** with fields like `church.website`. Such a flow then works like every other one.
- **No record.** Those flows keep their data with the run.

**Proposed:** One record for the church. Such a flow isn't done once and for all, though: each start is a new run, and what it made the last time doesn't count as done.

*This one has to be talked over.* On [Flows](flows.md), [Records, field by field](records.md).

<a id="ids"></a>

### What is a sermon called before it has a title?

A Sunday flow can start with a recording and no title. The files, the log and the outbox all name the sermon by its id. Today, the id changes when the title comes, and everything is renamed. The log can't be renamed, because nothing in it ever changes.

- **The id never changes.** A sermon without a title is `2026-03-08-sermon` forever. The address of its page is a field of its own, made once when it's first shown.
- **Only the date and a number,** like `2026-03-08` or `2026-03-08-2`, for every sermon.

**Proposed:** The first one.

How a title becomes an id, proposed: small letters, marks taken off (`señor` is `senor`), a hyphen for everything else, and 60 characters at most. If no letter is left, like in a Korean title, it's `2026-03-08-sermon`, too.

*This one has to be talked over.* On [What ChurchKit keeps](data.md), [Records, field by field](records.md).

## Flows

<a id="flow-finished"></a>

### What still happens after a flow is finished?

Someone corrects the speaker of a sermon from last year. Should its picture and its video be made again, and people asked again?

**Decided before:** "The flow can finish while an entry is open, and says so" (53). So it's finished when every step is done, skipped or in the outbox.

**Proposed:** As long as something of it is still in the outbox, everything goes on as before: what changes is made again, and asked about again. After that, nothing happens by itself. ChurchKit says what still shows the old name, and someone can ask for it. The website is the exception: it always shows the last version, so it's published again right away. And a service isn't finished before its day is over. When it is, whatever still waits for a yes is closed.

*This one has to be talked over.* On [Flows](flows.md).

<a id="flow-cant-say"></a>

### What should a flow be able to say that it can't yet?

Churches were told that they can ask for these, and nothing in The Design does them.

- **Clips on Monday, Wednesday and Friday.** Right now, a person gives each clip its day.
- **Something four weeks before a date,** like a reminder before a retreat. `starts` only knows days of the week.
- **"Remind everyone who serves on Sunday",** without naming each role.
- **Something that a person has to do:** "Ask Ann to call them. If she hasn't by Thursday, let me know."
- **Events on the website.** The bulletin can print a list of them, and the website doesn't show any.

**Proposed:** The first three now: a setting `days` for `find-clips`, `{ before: 4 weeks, of: retreat.date }` under `starts`, and `role.everyone`. The other two later, if a church needs them.

*This one has to be talked over.* *The proposal isn't on the pages yet.* On [Flows](flows.md).

<a id="requires"></a>

### What can `requires` say?

A church can already write down a field or a step there. Nobody has said yes yet to how it's written, or to what it can't do.

**Decided before:** The church says itself what it wants to wait for (68).

**Proposed:** One plain list of fields and steps, like `[sermon.subtitles, step.level]`. It can only add to what a tool needs, and never take away.

*A yes is enough.* On [What a church writes](church-files.md), [Flows](flows.md).

<a id="same-field-twice"></a>

### Can two steps make the same field?

Say a flow brings in a podcast episode with its picture, and another step makes the church's own picture. Both make `sermon.picture`. And in an ordinary Sunday flow, three steps could each find the passage.

**Proposed:** Not if both always make it: ChurchKit says so before the flow starts. What a tool only may give, like a passage that it found, can come from several. It fills a field that's empty, and never replaces what someone else gave. If a tool finds something else than what's there, ChurchKit points it out.

*A yes is enough. It isn't how it works today.* On [Flows](flows.md).

<a id="changed-fields"></a>

### What if a step changes a field that other steps use?

`cut-recording` cuts the recording down to the sermon, and moves every time in the transcript. If the subtitles are made at the same moment, they're wrong. A step runs when its data is there, and the transcript is there both before and after.

**Proposed:** Every other step that needs or uses the field waits for the change, except the ones that the changing step itself needs. A tool that only adds a line to a list, like one more copy of the recording, holds up nobody. What a step changes itself never makes its own work out of date, and a yes that the field had stays.

*A yes is enough. It isn't how it works today.* On [Flows](flows.md), [What tools and providers say about themselves](tool-files.md).

<a id="leveled"></a>

### Is the evened-out sound a field of its own?

If `level-audio` changed `sermon.recording`, then the transcript would be made from an older one.

**Proposed:** Yes: `sermon.leveled`. The recording stays as it is, and a step can wait for `sermon.leveled` by name. `make-video` then also works for a sermon that was filmed: it puts the new sound with the film.

*A yes is enough. It isn't how it works today.* On [Recordings and transcripts](recordings.md), [Records, field by field](records.md).

<a id="out-of-date"></a>

### What is made again when something changes?

ChurchKit knows what each result was made from. If it went by that alone, a corrected title would transcribe an hour of sound again, and one corrected word would write every post again.

**Proposed:** Each contract has a short list, `remade_with`, that says which changes count. The transcript and the summary go by the recording as it arrived. The picture goes by the four things that are on it. The website goes by everything it shows, except the church's look: a new look goes online with a flow of its own, after someone has seen it. [The list of tools](tool-list.md) has it for each one.

The number from today stays as a setting: if a sermon is transcribed again, 5 different words in 100 make what was written from it out of date.

*A yes is enough.* On [What ChurchKit keeps](data.md), [What tools and providers say about themselves](tool-files.md), [The list of tools](tool-list.md).

<a id="flow-changes"></a>

### What does a change to a flow mean for sermons that are on it?

Someone renames a step, or adds one that posts to Facebook, while last Sunday's sermon is still waiting for a yes. Today, a renamed step is a new step, and is done again, even if it's a post.

**Proposed:** Everyone follows the new version, as the table on the page says. A renamed step is the same step if its tool and settings are the same. A new step that sends doesn't reach back to a sermon that has already gone out.

*A yes is enough. It isn't how it works today.* On [Flows](flows.md).

<a id="several-flows"></a>

### How does an older sermon get on a flow, and off it again?

200 old sermons have no summary. And some sermon will never be finished, because its recording is lost.

**Proposed:** `churchkit flow start sunday --missing sermon.summary` puts them on it, and `churchkit flow stop` takes one off, together with what it still has in the outbox. A sermon can be on two flows, and nothing is made twice. A summary that's there but has no yes isn't made again. People are asked about it.

*A yes is enough.* On [Flows](flows.md).

<a id="goes-out"></a>

### What happens if the day to go out has passed?

A clip should go out on Wednesday at noon, and the computer was off until Friday. The outbox says that a post is sent even if it's late.

**Decided before:** Each tool says what to do when it's late, and a church can change that (53).

**Proposed:** Something that was given a day isn't sent late by itself, no matter if the computer was off or the website was down. ChurchKit asks for a new day. A computer that slept for a week shouldn't post seven things at once when it wakes up. Without a day, being late is fine.

*A yes is enough. It isn't how it works today.* On [Flows](flows.md).

<a id="goes-to"></a>

### Can one sermon go to fewer places than its flow says?

"Don't put this one on Facebook." The family asked, or the picture doesn't fit there.

**Proposed:** `sermon.goes_to` lists where it's posted, by provider or by tool, like `church-page.post-story`. The other steps that post are skipped for that sermon, and what's waiting in the outbox for another place is dropped. It's only about posts. The website has `public`.

*A yes is enough.* On [Flows](flows.md), [Records, field by field](records.md).

<a id="own-rules"></a>

### What can a church's own rule say?

If a sermon breaks a rule, only that sermon waits. Today, a rule can also only warn, leave old sermons alone, or notice what didn't happen, like a sermon that's on YouTube and not in the podcast.

**Proposed:** All of that stays: what has to be there, what it has to look like, since when, and whether it holds the sermon or only tells the admin. With `within: 7 days`, it's about something that should have happened by then. If none of that can say it, a few lines of code can.

A rule that holds something back is a second hard stop. [That's a question of its own](open-questions.md#other-stops).

*A yes is enough.* On [What a church writes](church-files.md), [Flows](flows.md).

<a id="many-at-once"></a>

### What keeps 200 old sermons from asking an elder 200 questions?

A flow with an approval that brings in an archive would send one message for each sermon.

**Proposed:** A flow works on five records at one time, unless it says otherwise with `records_at_once`. The next one begins when one is finished. This Sunday's always goes first.

*A yes is enough. It isn't how it works today.* On [What a church writes](church-files.md), [Flows](flows.md), [Running](running.md).

<a id="ask-when"></a>

### When does ChurchKit ask for something that's missing, and whom?

The passage is missing. The transcript may name it, but that's done only after an hour. If ChurchKit asks right away, someone answers for nothing. If it waits, the picture waits too.

**Proposed:** It asks as soon as no step is left that could give it. With the settings that come with it, no step makes up a title, so that's asked for right away. One message asks one person for everything that's missing at that time, and what they don't give is asked of the next one.

`missing` in the church's settings is one line for everything. Asking someone else for the recording than for the title could come later.

*A yes is enough. It isn't how it works today.* On [Approvals and questions](approvals.md), [What a church writes](church-files.md), [Recordings and transcripts](recordings.md).

<a id="examples"></a>

### Which example flows come along?

There are eleven today, all in the old form. ChurchKit doesn't start a church off with a flow. But an agent that writes the first one looks at the closest example.

**Proposed:** The ones on [the list](lists.md#example-flows), written again in the new form. They're part of ChurchKit's program, and not in the church's `flows/`.

*A yes is enough.* On [Lists](lists.md).

## What ChurchKit keeps

<a id="file-format"></a>

### Which files are YAML, and which are JSON?

TOML turned out to be odd for a flow. Every page now shows YAML for what a church writes, and JSON for what ChurchKit writes. Settings and providers are TOML today, and nobody has said yes to changing those.

**Decided before:** "`church.toml` stays the church's own" (4). It still is. It would only have another form and another place, `config/church.yaml`.

**Proposed:** YAML for everything that people and agents write: flows, settings, providers, rules. JSON for everything that ChurchKit writes. YAML is read strictly, so that `10:30` stays a time.

*A yes is enough. It isn't how it works today.* On [What a church writes](church-files.md), [What ChurchKit keeps](data.md), [Flows](flows.md).

<a id="versions"></a>

### Where are old versions kept, and for how long?

"Show me the picture that John approved" only works if that picture is still there. Today, each record has its history inside it.

**Decided before:** "Every record keeps a history, and every part says which kit wrote it" (22). That stays true: the versions are here, and the log says who changed what and why.

**Proposed:** In `data/versions/`, for words and pictures, for as long as the record is there. A transcript or an order of service keeps only what changed. Of a recording or a video, only the fingerprint is kept.

*A yes is enough. It isn't how it works today.* On [What ChurchKit keeps](data.md), [Records, field by field](records.md).

<a id="links"></a>

### How does one record point to another?

A clip belongs to a sermon, a sermon to a service, a service has songs in it. Today, some of these are ids, and some are found by the date.

**Proposed:** Always by id: `clip.sermon`, `sermon.service`, and the song of each line in `service.songs`. ChurchKit fills in the service when there's one on that day, and asks if there are two. A name can go on from there: `clip.sermon.title`.

*A yes is enough. It isn't how it works today.* On [What ChurchKit keeps](data.md), [Records, field by field](records.md).

<a id="own-kinds"></a>

### What is a field of the church's own called?

A church wants a link to the handout on every sermon. Its name could meet one that ChurchKit adds later.

**Decided before:** "A church makes its own pieces, tasks, tools" and checks (9), and the `custom-` in front of a church's own names "is not needed" (70).

**Proposed:** `sermon.own.handout`. Unlike a tool, a field has no provider in front of it that keeps the names apart, so `own` does that. A file in `custom/fields/` says what it is. The website and the bulletin can show it.

*A yes is enough. It isn't how it works today.* On [What a church writes](church-files.md), [What ChurchKit keeps](data.md).

<a id="agent-notes"></a>

### What is `agent/` for now that there's a log?

Today, agents write down decisions, problems with their solutions, and how each key was made, in five kinds of files. The log now has the decisions.

**Decided before:** "A change we make in a church's repository is written in that church's `agent/decisions.md`" (12). Today, every command also shows it to the agent until it's read.

**Proposed:** Decisions go in the log. How each provider was set up is kept with the provider, and notes about a website are in `resources/`. What the makers change gets lines in the log as `makers`, and the next command shows them. Two pages stay: `agent/notes.md`, for what fits nowhere else, like accounts and whose they are, what was offered and turned down, and what to do when something is lost. And `agent/for-the-church.md`, which tells the people at the church how it all works here.

*A yes is enough. It isn't how it works today.* On [The agent](agent.md), [What ChurchKit keeps](data.md).

<a id="saving"></a>

### What stops a save, and what doesn't?

Today, one mistake in any file stops the whole save. Now, ChurchKit counts on a save right after each post, so that another computer doesn't post it again.

**Proposed:** Only the file with the mistake is held back. A key or a password holds back the file it's in, everywhere. An address or a phone number holds back a file too, but not what people will read anyway, like a sermon or this week's news: there, it's only pointed out. The church's own address and number don't count. No recording is ever saved, and nothing over 10 MB. A repository that anyone can read stops everything.

If both computers changed the same line, the agent gets a task that shows both. To find out whether the repository is private, ChurchKit looks at it without a key, the way a stranger would.

*A yes is enough. It isn't how it works today.* On [What ChurchKit keeps](data.md), [What it never does, and what stays private](safe.md).

<a id="search"></a>

### How does someone look through the records?

"When did we last preach on Romans?" "Which songs haven't we sung in a year?" Today, no command searches titles or transcripts.

**Proposed:** `churchkit find` takes words and fields: `churchkit find sermon --passage Romans`, `churchkit find song --not-sung-since 2025-12-01`.

*A yes is enough. It isn't how it works today.* On [What ChurchKit keeps](data.md).

<a id="typed-by-hand"></a>

### Whose word is it if someone changes a record in its file?

Agents and people can open a record's file and type. Today, that counts as a person's word. Then an agent that types a summary into the file has gotten around the elder's yes.

**Proposed:** It's nobody's word. ChurchKit makes it the next version and says that it was changed by hand. If its step has an `approval` line, it needs that yes. A person's word comes in with `churchkit set`.

*A yes is enough. It isn't how it works today.* On [What ChurchKit keeps](data.md), [Records, field by field](records.md).

## Tools and providers

<a id="tool-names"></a>

### Which tools are there, and what are they called?

[The list](tool-list.md) has every one, with its name, its contract, its settings and what's used if they're left out. That a name means a contract is decided. Which names there are isn't, and a church writes them in its flows.

**Decided before:** Every tool is offered by a provider, and `whisper.transcribe` is how it's written (69, 70).

**Proposed:** The list as it is, gone over once, group by group. Most of the tools are the ones of today. The new ones are marked. A few of today's have another name, like `make-picture`, which was `make-card`.

What's inside a tool is called a **part**, so that nobody mixes it up with a step of the flow. That word is new, too.

*This one has to be talked over.* On [What tools and providers say about themselves](tool-files.md), [The list of tools](tool-list.md), [Tools and providers](tools.md), [The words](words.md).

<a id="helper-tools"></a>

### Which providers should ChurchKit come with?

[The list](provider-list.md) has the ways that exist today, and four new ones: Cohere, a mail server, reports on GitHub, and a person who posts by hand. Nobody has built those. For some that exist, instructions are missing, like reading and changing a post on YouTube and Facebook.

**Decided before:** Cohere "is added as a second transcriber", and whether it becomes the default "is settled after it has been used on real sermons" (41). A helper can be "an Orca worker, an AI on the command line, a model's API" (64). Only the last one is on the list.

**Proposed:** What exists today first, with what's missing from its instructions, and Cohere. Then a helper on the command line, like Claude Code or Codex. The others when a church needs them.

*This one has to be talked over.* On [When a tool needs an AI](agent-tasks.md), [The list of providers](provider-list.md).

<a id="provider-files"></a>

### How does a church write down its providers: one list, or a file for each?

A church has five or ten of them, and an agent changes one at a time.

**Decided before:** "I'd almost rather providers that are enabled just live in a list that contains config" (69).

- **One list,** `config/providers.yaml`. Everything is in one place, the way it was said.
- **A file for each,** like `config/providers/main-channel.yaml`. A yes then covers one provider, a mistake in one doesn't stop the others, and two people don't change the same file.

**Proposed:** A file for each. The pages have it that way, and it isn't what was said, so it needs a yes.

Where a setting can be: with the step, with a tool of that provider, with one computer, or with the provider. The closest one to the step wins, and ChurchKit's own default comes last.

*This one has to be talked over.* On [What a church writes](church-files.md), [Tools and providers](tools.md).

<a id="preflight"></a>

### What is looked at before a flow starts?

If the agent has to look, that's one task in a browser for each provider, before every flow.

**Decided before:** "Each tool and provider brings its own look, for the settings it is used with. The flow runs them all before its first step" (52).

**Proposed:** Every provider of the flow, and every tool that has a look of its own, with the settings of its steps. So a playlist that was renamed shows up before the work begins. One change: a look that the agent has to do can be left out if that provider worked in the past seven days.

*This one has to be talked over.* On [Flows](flows.md), [When something breaks](trouble.md).

<a id="look-with"></a>

### Can one provider post and another one look?

The agent posts in a browser, and YouTube's public pages show whether it's there. Those are two providers for one channel. But public pages don't show a draft, or a video that only people with the link can see.

**Proposed:** Yes, with `looks_with`, for looking afterward. Before something is sent, and after a sending that broke off, the provider that posts looks itself, because only it can see everything. For a podcast, `looks_with` also finds the address of the sound file, which the website needs.

*A yes is enough. It isn't how it works today.* On [What a church writes](church-files.md), [Tools and providers](tools.md).

<a id="keys"></a>

### Where are keys kept, how do they get there, and who notices when one ends?

A key can end after a year. Today, the first sign is a step that fails on a Sunday. A church with two Facebook pages can only keep one key. And the agent's computer is often one that nobody at the church can reach.

**Proposed:** In the environment, in `.env`, or in the agent's own safe storage. The agent makes a key in its own browser if it can, and saves it with a command that doesn't print it. A tool's code never sees a key. ChurchKit uses it, only for the addresses that the provider names: it puts a token on a request, signs in to a mail server, or hands a key file to `ssh`. When a key ends on a certain day, ChurchKit writes that down and tells the admin two weeks before.

*A yes is enough. It isn't how it works today.* On [What a church writes](church-files.md), [Tools and providers](tools.md), [What ChurchKit writes while it works](work-files.md).

<a id="test-post"></a>

### What does a test have to show, and what waits for it?

A provider that can read a website may still not be able to post there. YouTube takes a short test, and throws away a whole sermon if the channel isn't verified.

**Proposed:** The first thing that a tool posts is its test: a real sermon, hidden if the website can do that. The admin hears when one is ready, says that it may go, looks at it, and then it's made public or taken down. Until then, the others wait in the outbox. A tool with no test on the provider's list doesn't wait. A new way under the same id needs a new test. On Facebook, a test can't be hidden, so it has to be a sermon that the church is glad to have there.

*A yes is enough. It isn't how it works today.* On [Tools and providers](tools.md).

<a id="second-way"></a>

### Can a church have a second way for when the first one fails?

YouTube's page changed, and the agent can't post there anymore. There's another provider that could.

**Decided before:** A provider never tries a second way by itself. "A custom step in a flow could always do fallbacks anyway if a church really needs that" (57). The admin hears "when a fallback was used and why" (50).

**Proposed:** As decided. The church can also change the provider under the same id. What's waiting then goes out the new way.

*A yes is enough.* On [Tools and providers](tools.md).

<a id="tool-code"></a>

### How is a tool's own code written?

An agent that builds something for a church has to know what its code gets and what it gives back. The page has a first draft.

**Proposed:** One Python function, `run(work)`, in a file with the tool's name, and one file for each part if there are several. ChurchKit's own tools are written the same way.

*A yes is enough. It isn't how it works today.* On [Tools and providers](tools.md).

<a id="runbooks"></a>

### How is a runbook written?

An agent task has exact steps, with whole paths. Nothing says yet how the title and the paths get into them, or what happens if a sermon has no picture.

**Decided before:** What an AI is asked is shaped three ways, all kept: a setting, added instructions, and "a whole prompt of the church's own" (10).

**Proposed:** A page of plain text with names in braces, like `{record.posts.this.title}`. ChurchKit checks that every name exists. A line that needs something this sermon doesn't have is left out. A church's own whole text goes in `custom/runbooks/`, and takes the place of ours.

*A yes is enough. It isn't how it works today.* On [When a tool needs an AI](agent-tasks.md).

<a id="learning"></a>

### Should ChurchKit remember what people say when they approve something?

The pastor asks for a lighter background. This picture is made again. Next week's is dark again.

**Proposed:** The agent asks: "Should I remember this for the next ones?" After a yes, it's kept with the tool, in their own words, and goes along with every later task. Today, that exists only for the look.

*A yes is enough. It isn't how it works today.* *The proposal isn't on the pages yet.* On [The church's look](look.md), [Tools and providers](tools.md).

<a id="record-prefix"></a>

### Does a contract say `record.title` or `sermon.title`?

Every name says what it belongs to. But a few tools work on several kinds, like sending a file.

**Proposed:** `record.title` in contracts, for whatever the step works on, and `sermon.title` in flows, where it's always clear.

*A yes is enough. It isn't how it works today.* On [What tools and providers say about themselves](tool-files.md), [Tools and providers](tools.md).

<a id="no-tool-fits"></a>

### What does the agent do if no tool can do what someone asks?

"Put the retreat flyer on Facebook."

**Decided before:** "It should write a tool to do it that is reusable", and not do things "by hand" over and over (11).

**Proposed:** It says so. If the owner says yes, it does it by hand once and writes it down with `churchkit note`. If it will come up again, it builds a tool for it.

*A yes is enough.* On [Tools and providers](tools.md).

## People and approvals

<a id="approval-on-send"></a>

### What does an `approval` line mean on a step that sends?

A step with an approval isn't done until someone says yes to what it made. A step that posts makes nothing. It sends what other steps made.

**Decided before:** "There is no approval step, no message that gathers everything" (71).

- **The yes comes before it's sent, and covers everything that goes out:** the title, the words, the picture and the video. It's for a church where someone wants one last look. That is a message that gathers everything, for one step.
- **It isn't allowed there.** Each thing has its own approval where it's made.

**Proposed:** The first one, because some churches will ask for it. The yes is kept with the entry in the outbox, for exactly the versions that it sends.

A sermon's video is too big for most mailboxes. Proposed: over 20 MB, its first minute and three pictures from it go along, and the message says so.

*This one has to be talked over.* On [Approvals and questions](approvals.md).

<a id="yes-covers"></a>

### What does a yes cover if a step made several things?

`write-summary` writes the summary, and while it's reading, it also picks topics and may find the passage. An elder is asked: "Is this summary okay?" Meanwhile, the picture needs the passage.

**Decided before:** The step "is not done until somebody has said yes to what it made" (71).

- **Everything that the step made.** All of it is in the message. The picture waits until an elder has answered.
- **Only what the tool always makes,** which is the summary. The passage is used right away, and the elder sees it with the summary. It's faster, and a passage that nobody has seen can end up on the picture. But the picture has a yes of its own.

**Proposed:** The first one, because it's what was decided. A church that doesn't want the wait gives the passage itself, or takes it from the order of service. What a person gives doesn't need the yes of a step that only might have found it.

*This one has to be talked over.* On [Approvals and questions](approvals.md).

<a id="settling"></a>

### What happens after a no?

"The step waits" isn't an end. Someone has to change it, drop it, or decide.

**Decided before:** Something that has "a no" "is sent by nothing" (71).

**Proposed:** The same goes for someone who wants a change after others have said yes: it isn't sent before it was made over. After a no, whoever may settle it hears about it right away, with the words of the no. They can ask for a change, or take the sermon off the flow. They can also decide that it goes out anyway, and the log says that they did. That last one means that an admin can overrule an elder. It's that way today.

*This one has to be talked over.* On [Approvals and questions](approvals.md).

<a id="messages"></a>

### What exactly does each message say?

The agent sends messages exactly as they're written. So every one has to be written. [The list](lists.md#messages) has a first draft of each one.

**Proposed:** Go through them once, one by one, since every person at a church sees them.

*This one has to be talked over.* On [Approvals and questions](approvals.md), [Lists](lists.md).

<a id="person-known"></a>

### What does ChurchKit know about a person, and how does it know that they can be reached?

Most of the page about people is how it is today, and nobody has gone over it for The Design.

**Decided before:** People are kept in the church's private repository, and who approves goes by title (37).

**Proposed:** What it knows today: names, titles, the ways to reach them in order, and a short hello by each new way. Only people who are asked for something get a hello, and never a whole directory.

*A yes is enough.* On [People](people.md), [Records, field by field](records.md).

<a id="who-asked"></a>

### How does a church say who's asked, and when it's enough?

One word is enough most of the time: `approval: title.elder`. The long form is how it is today.

**Decided before:** "One line, `approval`, that says who" (71).

**Proposed:** The long form stays, for a church that needs it: one of several, two, all, one of each, or one after another. Each person counts once, and one no holds it. If there are fewer people than yeses, ChurchKit says so when the flow is checked.

*A yes is enough.* On [Approvals and questions](approvals.md), [What a church writes](church-files.md).

<a id="titles-list"></a>

### Is there a list of titles, or can any word be one?

With `approval: title.eldar`, nobody would ever be asked. ChurchKit can only catch that if it knows which titles there are. With `role.slids`, it's the same.

**Proposed:** A list of titles in `config/people.yaml`. Each church writes its own. Roles have no list, because they're whatever the order of service says: "Slide operator" is `role.slide-operator`. If nobody had that role in the last eight weeks, ChurchKit points it out.

*A yes is enough. It isn't how it works today.* On [What a church writes](church-files.md), [People](people.md).

<a id="speaker-person"></a>

### Is the speaker a name or a person?

`role.preacher` has to become someone who can be asked. A sermon only has the name "Pastor John". Many preachers are guests that ChurchKit doesn't know.

**Proposed:** A name, and ChurchKit looks for the person it fits. If nobody fits, that person isn't asked, and the next one is. A church can write down other names for someone, like "Pastor John".

*A yes is enough. It isn't how it works today.* On [People](people.md), [Records, field by field](records.md).

<a id="people-kept"></a>

### Where are people kept, and what about a list that the church keeps somewhere else?

A church can have a list of its whole congregation in another program. Today, ChurchKit can bring that list in, or look someone up in it and keep nothing. It can also keep people on one computer only.

**Decided before:** Contact details are "kept in the church's private repository", with the rest of the person (37). About a list, brought in or only looked into, the maintainer said on December 27: "We can support both."

**Proposed:** Both stay: `churchkit people import` brings a list in, and `churchkit people find` looks into the one that `look_up_in` names, and keeps nothing. Keeping people on one computer only goes away: the repository is private, or no person is saved.

*This one has to be talked over.* On [What a church writes](church-files.md), [People](people.md).

<a id="admin-yes"></a>

### Can an admin always say yes?

If a church wants two elders to approve, can an admin say yes instead of both?

**Decided before:** "The owner in the chat may approve every piece unless the church says otherwise" (44).

**Proposed:** Yes, the same for every admin, unless the step says `only: true`. Otherwise, one sick elder holds up a sermon.

*A yes is enough.* On [Approvals and questions](approvals.md), [What a church writes](church-files.md).

<a id="who-may"></a>

### What takes a yes besides the steps of a flow?

The pages said "an admin, unless the church says otherwise", and never where a church says that. It also isn't said who can correct a sermon, or whether a church can change this list itself.

**Proposed:** One file, `config/who-may.yaml`, with eight lines. What isn't in it is an admin's, except for corrections: those can come from the owner, and from everyone who has a title. Whoever may correct something may also correct it on the website.

*A yes is enough. It isn't how it works today.* On [What a church writes](church-files.md), [People](people.md).

<a id="changes-waiting"></a>

### What happens to a change that nobody has said yes to?

Someone changes a flow, and the admin never answers. Today, it waits forever, and nobody is told. It also isn't clear whether a change in `custom/`, which is code, takes a yes. Today, it doesn't.

**Proposed:** It's asked like every other question, and the admin is reminded. Until the yes, the version that was agreed to is used. A change in `custom/` takes a yes, too, because that code can send things. ChurchKit keeps a copy of the version that was agreed to, and uses that one until then.

*A yes is enough. It isn't how it works today.* On [People](people.md), [What ChurchKit writes while it works](work-files.md).

<a id="no-admin"></a>

### What if a church has no admin, or the only one is gone?

Nearly every rule ends with "the admin hears". Today, a church can say that it doesn't want to write anyone down.

**Proposed:** There's always one. Whoever sets it up is the first. If the only admin is gone, the agent can make someone else one, and everyone with a title hears about it.

*A yes is enough. It isn't how it works today.* On [People](people.md).

<a id="requests"></a>

### Who can ask the agent for what?

Anyone can write to the agent's mailbox.

**Proposed:** The owner can ask for anything. Others can ask for what's on the church's list. Nobody can ask by message for a change in who may ask, for something private, for money to be spent, or for something to be deleted. What someone asked for and didn't get is in the log.

*A yes is enough.* On [People](people.md).

<a id="decisions"></a>

### How does a church decide something with ChurchKit?

Say every elder has to agree to a change in what the church believes. The pages said that a question is never a yes to anything, and in the next line that it works for a decision.

**Proposed:** Two kinds of question. One asks what someone thinks. The other asks for a yes to exact words, and `decides` says whose yes it takes. After it's decided, the agent does nothing by itself. It tells the owner how it came out.

*A yes is enough. It isn't how it works today.* On [Approvals and questions](approvals.md).

<a id="question-file"></a>

### What is kept of a question?

Reminders, the next person, and a restart all read this file. It has a first draft of its fields.

**Proposed:** A file for each question, until everything it's about has gone out, even if the flow is finished before that. So a no that comes after someone else's yes still holds it. The words of each answer are in it, without addresses and phone numbers.

*A yes is enough. It isn't how it works today.* On [Approvals and questions](approvals.md), [What ChurchKit writes while it works](work-files.md).

<a id="reads-reply"></a>

### Who reads a reply and says that it's a yes?

"Sure, if you fix the name" isn't a yes. A program can bring in the mail, but it takes an AI to understand it.

**Decided before:** "Suggested and not decided": a church that connects a mailbox lets code send and read the mail (46).

**Proposed:** The agent, and never a helper. The person's own words go into the log, so anyone can check. What counts is what the person wrote. If their own AI says "Approved" for them, they're asked once more.

*A yes is enough.* On [Approvals and questions](approvals.md).

## Running and sending

<a id="other-stops"></a>

### What can keep something from going out, besides a missing yes?

It was decided that there's one hard stop. While the pages were written, six more came up. Each one makes sense by itself, and together they change what was said.

**Decided before:** "In code, and the only hard stop: a piece that was put to somebody and has no yes yet, or a no, is sent by nothing" (71).

- **A sermon that someone hid.** Nothing more of it goes out.
- **The first post of a new provider.** The others wait until the church has seen it. [More](open-questions.md#test-post)
- **A clip whose sermon is waiting for a yes.** [More](open-questions.md#clip-waits)
- **A clip whose words changed in the transcript** after its yes, and nobody knows why.
- **A website with far fewer sermons** than the one that's up.
- **A rule of the church's own,** like "no sermon without a passage". [More](open-questions.md#own-rules)

**Proposed:** All six. Five of them protect a church from something that it wouldn't expect. The last one only exists if a church writes it. None of them stops something from being taken down.

*This one has to be talked over.* On [Approvals and questions](approvals.md), [The outbox](outbox.md).

<a id="commands"></a>

### What are the commands called?

There are more than 50 today, and many have names from before this design. [The list](lists.md#commands) has every one of them, with its new name or the reason that it's gone. Most of them would get another name.

**Decided before:** "The commands stay, for work asked for in talk" (42), and "`do`, `pass` and the others stay" (51). For flows, it's `churchkit flow start`, `continue` and `answer` (66).

- **A thing and what to do with it,** for all of them: `churchkit outbox send`, `churchkit people add`. For the most common ones, only the verb: `churchkit set`, `churchkit show`.
- **Keep the old names,** and only add the new ones.

**Proposed:** The first one. Every church's agent has to learn the new flows anyway, and one way of naming is easier to learn than two.

*This one has to be talked over.* On [Lists](lists.md), [Running](running.md).

<a id="log-shape"></a>

### Which form does a line of the log have?

Everyone who wants to know who did what reads these lines.

**Decided before:** The maintainer's own idea was ""main-data-type": "sermon", "data-ref": "2027-01-03-saved-by-grace" or something", and "make sure that logs rotate out somehow".

- **Two fields,** `main-data-type` and `data-ref`, as it was said.
- **One field,** `about`, like `sermon/2026-03-08-the-good-shepherd`. Since then, every other name has gotten this form.

**Proposed:** One field. The rest, too: a folder for each month, a file in it for each computer, and in each line a mark of the one before it, so that an edit shows.

*This one has to be talked over.* On [The log](log.md), [What ChurchKit writes while it works](work-files.md).

<a id="background"></a>

### Is work in the background right, the way the page has it?

What was agreed is that code works in the background, in one standard way, with a log and a status on disk, and that nothing is concluded from a file that just happens to be there. The rest was written down afterward.

**Decided before:** The details are "drafted by the agent, for the maintainer to read" and "not yet agreed" (65).

**Proposed:** As on the page: a folder for each worker with what to do, status, log and result, a lock that shows whether it's still running, every part that's code in a worker, and one heavy one at a time.

*A yes is enough.* On [Running](running.md), [What ChurchKit writes while it works](work-files.md).

<a id="states"></a>

### Which states and endings are there?

A step, a worker, an agent task, an outbox entry, a question and a provider each have a few words that say where they stand.

**Proposed:** The ones in the tables on the pages. A tool can end in ten ways. Two are new: `asks`, for when a person has to choose, and `computer`, for a full disk or a missing program. An outbox entry has a new end, too: `unchecked`, when they took it and nobody can look.

*A yes is enough. It isn't how it works today.* On [Flows](flows.md), [Tools and providers](tools.md).

<a id="cant-look"></a>

### What if it isn't right, or nobody can look?

After every step, ChurchKit looks whether it's really so.

**Decided before:** A look has "three ends: right, wrong, could not look" (50). What follows was left open.

**Proposed:** If it's wrong, it's corrected once. If it's still wrong, or can't be corrected there, the admin hears what's wrong. If nobody can look, the step is done and its entry is closed as `unchecked`. It says that nobody could look.

*A yes is enough. It isn't how it works today.* On [When a tool needs an AI](agent-tasks.md).

<a id="same-post"></a>

### How does ChurchKit know that a post is this sermon's?

A wrong match means that a sermon is never posted. A missed one means that it's there twice.

**Proposed:** By its id there, if it has one. Otherwise by the same title, or by exactly the same words if it has no title, within a week of the sermon's date or since it went into the outbox. Hidden ones count, and a draft is finished instead of uploaded again. What ChurchKit knows as something else, like the livestream or a clip, doesn't count. If two fit, it asks. If the look didn't reach back to that date, nobody knows, and the admin is asked.

*A yes is enough.* On [The outbox](outbox.md).

<a id="shows-late"></a>

### When does "it isn't there" count?

Facebook can take an hour to show a post that it took. If ChurchKit looks after one minute, sees nothing and sends it again, the sermon is there twice.

**Proposed:** Each provider says how long it can take: ten minutes for most, an hour for Facebook. Until then, nothing is sent again.

*A yes is enough. It isn't how it works today.* On [The outbox](outbox.md), [What tools and providers say about themselves](tool-files.md), [What ChurchKit writes while it works](work-files.md).

<a id="posts-changed-there"></a>

### What if a post is changed or removed on the website?

Someone deletes the video on YouTube by hand. ChurchKit still thinks that it's there.

**Proposed:** ChurchKit notices it the next time it looks, and asks. It doesn't look by itself at old posts.

*A yes is enough.* On [The outbox](outbox.md).

<a id="trouble-who"></a>

### Who hears what when something breaks?

Too many messages, and nobody reads them. Too few, and a sermon is missing for a week.

**Proposed:** The table on the page: whoever `problems` names in the church's settings, one message for each problem and not for each sermon.

*A yes is enough.* On [When something breaks](trouble.md).

<a id="one-computer"></a>

### Does only one computer send?

It's written that way so that two computers never post the same sermon. It also means that what another computer made has to get to the one that sends, and videos aren't in the repository.

**Proposed:** Yes. If a file is only on another computer, the one that sends makes it again from the same versions, and the yes still counts. The design of an approved clip is saved, so that it can be drawn again. Which computer this is stands outside the church's folder, so a copy of the folder never sends anything. If a file can't be made again, ChurchKit says so.

*A yes is enough. It isn't how it works today.* On [The outbox](outbox.md), [What ChurchKit writes while it works](work-files.md).

<a id="numbers"></a>

### How long, and how often?

Most numbers on these pages are a first guess.

**Decided before:** Three answers that don't fit, and then a task has failed (61).

**Proposed:** Three tries for a worker, too. An hour for an agent task. A regular check every 3 hours, and every hour for questions. One reminder, after a day. A flow or a schedule that's more than 20 hours late. An admin hears after 3 days without an answer, and then once a week. No messages between 8 in the evening and 8 in the morning. Work folders stay for 30 days.

*A yes is enough.* On [Approvals and questions](approvals.md), [What a church writes](church-files.md), [Running](running.md), [What ChurchKit writes while it works](work-files.md).

<a id="task-time"></a>

### How long does an agent have for a task?

ChurchKit can't see that an agent has disappeared. Too short, and two agents post the same video. Too long, and Sunday's sermon waits until Monday.

**Proposed:** An hour, unless the tool says something else. For something that sends, ChurchKit always looks first.

*A yes is enough. It isn't how it works today.* On [When a tool needs an AI](agent-tasks.md), [What tools and providers say about themselves](tool-files.md), [What ChurchKit writes while it works](work-files.md).

<a id="work-cleanup"></a>

### When does ChurchKit clean up?

Today, nothing is ever removed. A few hundred sermons are many gigabytes.

**Proposed:** What can be made again goes 30 days after the flow is finished. A recording goes only if it's also somewhere else, and ChurchKit has seen it there.

*A yes is enough. It isn't how it works today.* On [Running](running.md).

<a id="run-file"></a>

### Is there a file for each run?

Something has to know that a step failed, or that a reminder was sent, because those leave no data on the sermon.

**Decided before:** "A sermon's file holds the sermon. The work on it is in a file of its own" (22).

**Proposed:** One file for each flow and record, in `data/runs/`. It says what was done, and never what's ready. That's worked out each time.

*A yes is enough.* On [Flows](flows.md), [Running](running.md), [What ChurchKit writes while it works](work-files.md).

## The agent, setup and updates

<a id="skills"></a>

### Which skills are there, and what are they cut by?

A skill teaches the agent something that it needs again and again. There are 20 today.

**Decided before:** The 20 were "cut by kinds of church work, with no concept behind them". "The 20 are thrown away, not mended", and nothing new is written before the maintainer has agreed to the concept (33).

- **By what the commands do:** running flows, writing them, correcting something, finding something, the outbox, questions, people, providers. They stay true if a church throws out all of its flows. What there is to know about a clip or a bulletin is in the tool itself, and `churchkit tool show` prints it.
- **By kinds of church work,** like clips, services and the website, as it is today.

**Proposed:** The first one. [The list](lists.md#skills) has it that way. They're written once the commands are settled, and not before the maintainer has agreed to the cut.

*This one has to be talked over.* On [The agent](agent.md), [Lists](lists.md).

<a id="find-churchkit"></a>

### How does an agent find ChurchKit, its skills and its command?

Each agent looks for skills in a folder of its own, and has a page of its own for instructions. Without them, it doesn't know that ChurchKit is there.

**Proposed:** `churchkit setup skills` can run at any time. It puts a link to each skill where this kind of agent looks, a line in the agent's own instructions, and the command `churchkit` where the computer finds it. `churchkit check` says if one of the three is missing.

*A yes is enough.* On [The agent](agent.md).

<a id="schedule-list"></a>

### What has to be on the schedule, and what can a church change?

Some work goes on with nobody there, like reading replies and trying again.

**Decided before:** The outbox, open agent tasks and unanswered questions are on it, and each one starts a skill (62). A weekly look at the providers is new.

**Proposed:** Those four. A church can change how often each one runs. It can't leave one out, because something would stop, and nobody would notice.

*A yes is enough.* On [The agent](agent.md), [What a church writes](church-files.md), [Lists](lists.md), [What ChurchKit writes while it works](work-files.md).

<a id="agent-can"></a>

### What does ChurchKit have to know about an agent?

A provider says what it needs, and the agent says what it has. Only then can ChurchKit show a church what works for it.

**Proposed:** What its browser can do, whether it can start on a schedule and go on by itself, whether it has safe storage for keys, and which services it's connected to. Each one is tried at setup, and not only claimed. A connection that asks someone to press a button each time is offered with that said, and a flow that starts by itself can't count on it.

*A yes is enough. It isn't how it works today.* On [The agent](agent.md), [What a church writes](church-files.md), [What tools and providers say about themselves](tool-files.md), [Tools and providers](tools.md).

<a id="agent-fixes"></a>

### What may an agent fix by itself?

A website moved a button, and the instructions are wrong. The agent can see what's right. But it shouldn't change what ChurchKit does.

**Decided before:** This "belongs in the spec" (60).

**Proposed:** The two lists on the page: it can sign in again, correct its notes, do a step over, and correct the church's own tools, which takes a yes. It can't change ChurchKit's own files, skip a check, or post in another way without ChurchKit.

*A yes is enough.* On [When something breaks](trouble.md).

<a id="setup-order"></a>

### What happens in which order at setup?

Some things have to come first. Nobody can approve a setting before there's an admin, no person can be saved before the repository is private, and nothing can be tried before ChurchKit is there.

**Proposed:** The twelve steps on the page. The repository and ChurchKit come first, then what the agent can do. The church's list of topics begins with ChurchKit's own. ChurchKit knows how far it is, so it can stop at any point.

*A yes is enough.* On [Setting up, and new versions](setup.md).

<a id="updates"></a>

### How do the churches that use ChurchKit now get to the new design?

Nearly every file gets a new form. Nothing may be posted twice, and nobody should be asked again for a yes that they gave. The updater they have doesn't know the new rules.

**Decided before:** "ChurchKit stays in Python, inside the church's repository" (20). So an update brings new files into that repository.

**Proposed:** Once, by hand, with the makers of ChurchKit watching, and with the test church first. After that, updates work as the page says: an admin says yes, no work is running, and ChurchKit's files and the changed data are saved together. An id from before stays the way it is, however long.

*A yes is enough.* On [Setting up, and new versions](setup.md), [What ChurchKit writes while it works](work-files.md).

<a id="reports"></a>

### How are reports sent?

What goes into a report, and that the church is asked once, was settled before. How it's posted wasn't.

**Decided before:** One question at setup, the church's own account, discussions for what's built and issues for what's broken (36).

**Proposed:** Through the outbox, with a provider of their own that can also find a report and take it down, so that none is ever posted twice. If the agent can't sign in, a person gets a link that opens GitHub with everything filled in.

*A yes is enough.* On [When something breaks](trouble.md), [What ChurchKit writes while it works](work-files.md).

<a id="creeds"></a>

### How does the flag about the creeds fit with a log of everything?

Everything else in ChurchKit is written down. And a helper that reads the transcript never talks to people.

**Decided before:** The rule itself, word for word: one person is told, and it isn't written down (18).

**Proposed:** The words on the page are the approved ones, and two spots need the maintainer's yes. The first rule names `config/requests.toml`, and that's now `requests` in `config/who-may.yaml`. The last point of the second rule was approved as "Keep it private. Never write a flag in the repository, which is public". The repository has been private since 0.8, and since then `AGENTS.md` has said "Keep it between you. Never write a flag in the repository". Nobody asked about that change. About the flag itself: it stays the one thing that isn't written down. The agent tells the owner in its own chat, with no command. Only the agent does it, a helper isn't asked to, and it doesn't belong in `noticed`.

*This one has to be talked over.* On [What it never does, and what stays private](safe.md).

## A church's work

<a id="cut-yes"></a>

### Who says yes to a cut, and what do they see?

It's a yes to a decision, and not to something that people will see. The message has to show words, not times.

**Proposed:** A step of its own, `find-sermon`, finds the start and the end, and has the `approval` line. The message shows the words at each end. If it starts too early, only that step is done over, and nobody writes the summary again.

*A yes is enough. It isn't how it works today.* On [Recordings and transcripts](recordings.md).

<a id="corrections"></a>

### How is one wrong word in a transcript corrected?

It's the most common correction, and today it means opening the file by hand.

**Proposed:** `churchkit transcript correct`, with the wrong word and the right one. It's corrected in the sermon's clips, too. If the sermon is transcribed again, the corrections are put in again.

*A yes is enough. It isn't how it works today.* On [Recordings and transcripts](recordings.md).

<a id="transcriber-parts"></a>

### Which part of transcribing is the provider's, and which is ChurchKit's?

Most of what makes a transcript good isn't Whisper. It's what's done about Whisper's mistakes. Cohere will be the second transcriber, and it makes other ones.

**Proposed:** A provider only listens: a recording and a stretch of it go in, and each word comes back with its start and its end. ChurchKit does the seven steps around it, for every transcriber.

*A yes is enough. It isn't how it works today.* On [Recordings and transcripts](recordings.md).

<a id="clip-waits"></a>

### Does a clip wait for its sermon?

A clip can have its own yes while the pastor still says no to the sermon. Today, a church can also allow it with `ahead`, for a clip that invites people to come on Sunday.

**Proposed:** Yes. A clip goes out only if nothing of its sermon is waiting for a yes or has a no. A flow for clips that go out before Sunday says `ahead: true`.

*A yes is enough.* On [What a church writes](church-files.md), [Clips](clips.md).

<a id="read-again"></a>

### When is a service read again?

A step whose data is there is done. So a service that was read on Thursday would never be read again, even if it changed on Friday. With a program that only the agent can open, each look is a task in a browser.

**Proposed:** Before the bulletin and the slides are made, and once a day until its day. If code can do it, at each regular check. Only a line that changed there is taken, and a line that a person corrected here stays.

*A yes is enough. It isn't how it works today.* On [Records, field by field](records.md), [Services, songs, bulletins and slides](services.md).

<a id="look-file"></a>

### Which fields does `design.yaml` have?

It's the one file that a church writes and that has no schema yet. Its guide was taken out with the others.

**Proposed:** The same as today's `design.toml`. Its schema gets written when the look is gone over.

*A yes is enough.* On [The church's look](look.md).

<a id="when-shown"></a>

### Which sermons are on the website, and how much of each one?

The website is made from all sermons at once. When this Sunday's is published, everything else that changed goes along. If an old sermon has a new summary that waits for a yes, the page can't show it yet.

**Proposed:** Each sermon has `public`, and the step that publishes sets it. The page shows the last version of each field that has every yes it needs.

The transcript of a whole service has prayers for people by name in it. Today, that part is folded away, and still on the page. It would be better to leave it out completely.

*A yes is enough. It isn't how it works today.* On [Records, field by field](records.md), [What it never does, and what stays private](safe.md), [The website](website.md).

<a id="ai-line"></a>

### Who adds the line about AI?

YouTube asks whether a recording was made with AI, and today a line is added while posting. But the words that go out have to be the words that someone approved.

**Proposed:** `write-posts` and `write-clip-posts` add it, so it's there when people see the words. It's a setting, `ai_note`. A clip like that isn't posted as a story, because a story has no words.

*A yes is enough. It isn't how it works today.* On [What it never does, and what stays private](safe.md).

<a id="gone-for-good"></a>

### How is something taken away for good?

A name that never should have been said, or someone in danger. Hiding the page isn't enough. Old versions, work folders and the history of a repository keep it.

**Proposed:** The agent goes through every place with the owner, does what it can, and says what's left. It can't be one command, because a lot of it is at other companies. It's the only time that a line of the log is changed: the words are replaced with `[left out]`.

*A yes is enough. It isn't how it works today.* On [What it never does, and what stays private](safe.md).

## Parts that nobody has gone over

These pages say how it is today. Each one needs a talk of its own.

<a id="recordings"></a>

### What's still missing about recordings and clips?

Where details come from, cutting, clips, and hundreds of old sermons.

*This one has to be talked over.* On [Clips](clips.md), [Recordings and transcripts](recordings.md).

<a id="services"></a>

### What's still missing about services, songs, bulletins and slides?

Twelve tools and three kinds of records are written down as they are today, and nobody has looked at how they fit with flows that go by data.

*This one has to be talked over.* On [Smaller files, field by field](made-files.md), [Services, songs, bulletins and slides](services.md).

<a id="look"></a>

### What's still missing about the look?

The design of pictures, slides, bulletins and clips is a large part of ChurchKit, with its own checks and its own approvals.

*This one has to be talked over.* On [The church's look](look.md).

<a id="website"></a>

### What's still missing about the website?

Its settings, its search, its look, and the pages inside a church's own website are written down as they are today. None of it has been gone over.

*This one has to be talked over.* On [The website](website.md).
