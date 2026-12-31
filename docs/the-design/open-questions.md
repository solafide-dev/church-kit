<!-- Made by spec/make.py. Change what it's made from in spec/, and not this page. -->

# Open questions

What isn't decided yet: 78 questions. Each page of The Design marks the places that depend on one. What's written there is the proposal, unless the question says that it isn't on the pages yet. It isn't a decision.

**16 of them have to be talked over.** They have a choice to make, or they would change something that was decided. For the other 62, a yes is enough. Most of those follow from what was decided, or they're how ChurchKit works today. 40 are new, and say so.

A number in parentheses, like (71), is the decision that a quote comes from. When a question is settled, it's taken off this list, and the mark on the page goes.

**To be talked over:**

1. [How do a sermon's clips get made, approved, and sent out on their days?](#new-ones)
2. [Do `retry_every`, `ask_after` and `give_up_after` stay fields of a flow?](#waiting-fields)
3. [Is a flow finished if someone can't be told yet?](#told-later)
4. [Which tools are there, and what are they called?](#tool-names)
5. [Which providers should ChurchKit come with?](#helper-tools)
6. [How does an agent set up a provider, and show that it works?](#test-post)
7. [What exactly does each message say?](#messages)
8. [What are the commands called?](#commands)
9. [Which skills are there exactly, and what does each one say?](#skills)
10. [What has to be on the schedule: one look a day, or a check for each thing?](#schedule-list)
11. [What does a task on the schedule say?](#schedule-task)
12. [What's still missing about recordings and clips?](#recordings)
13. [What's still missing about services, songs, bulletins and slides?](#services)
14. [What's still missing about the look?](#look)
15. [What's still missing about the website?](#website)
16. [Who publishes the website: the church's computer, or GitHub?](#website-who)

## The first ones

Other pages depend on these, so they come first.

## Flows

<a id="changed-fields"></a>

### What if a step changes a field that other steps use?

`cut-recording` cuts the recording down to the sermon, and moves every time in the transcript. If the subtitles are made at the same moment, they're wrong. A step runs when its data is there, and the transcript is there both before and after.

**Proposed:** Every other step that needs or uses the field waits for the change, except the ones that the changing step itself needs. A tool that only adds a line to a list, like one more copy of the recording, holds up nobody. What a step changes itself never makes its own work out of date, and a yes that the field had stays.

*A yes is enough. It isn't how it works today.* On [Flows](flows.md), [What tools and providers say about themselves](tool-files.md).

<a id="new-ones"></a>

### How do a sermon's clips get made, approved, and sent out on their days?

Three clips are chosen from Sunday's sermon. Each one is approved or changed by itself, and they go out on Monday, Wednesday and Friday. The pages have a flow of its own for each clip, and nothing says who starts it.

**Decided before:** "ChurchKit doesn't 'start flows' autonomously" (87), and a flow doesn't say when it runs (105).

**Proposed:** The sermon's own flow makes all of its clips, and each one has a yes of its own. Sending them out is a task on the agent's schedule, on Monday, Wednesday and Friday: post the next clip that has its yes and isn't out yet. Then no clip has to have a day, and one that isn't approved in time is simply not the next one. Another task can pick an older sermon and make clips of that one.

Two things are missing for that: how a step like `make-clip` works on all the clips of a sermon, and how `churchkit find clip` asks for the ones that are approved and not posted yet.

*This one has to be talked over.* *The proposal isn't on the pages yet.* On [Flows](flows.md), [The outbox](outbox.md).

<a id="waiting-fields"></a>

### Do `retry_every`, `ask_after` and `give_up_after` stay fields of a flow?

The agent drives the flow now. So a flow could also say it in a sentence, like "If there's no recording after two hours, ask Ada Vale." An agent understands that.

**Decided before:** The three came with (78) and (79), before it was said that "the agent its self must remain the motor" (110).

**Proposed:** They stay fields. Code can only look again by itself if it knows how often, and ChurchKit can only tell the agent when to come back if it knows the times. The agent would have to work a sentence out again each time.

*This one has to be talked over.* On [What a church writes](church-files.md), [Flows](flows.md).

<a id="told-later"></a>

### Is a flow finished if someone can't be told yet?

The last step tells Ada Vale that the video is up. YouTube has been signed out for a month, so it isn't up.

**Decided before:** What has to happen is a step, and "the flow is not finished before it is done" (111). But what needs the link of a post waits in the outbox, so that no flow stays open for it (78).

**Proposed:** The message waits in the outbox right behind the video, and goes out when the video is up. The flow is finished then, and says that both are still on their way. In every other case, a flow isn't finished before everyone has been told.

*This one has to be talked over.* On [Approvals and questions](approvals.md).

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

*A yes is enough.* On [What a church writes](church-files.md), [Flows](flows.md).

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

**Proposed:** Decisions go in the log. How each provider was set up is kept with the provider, and notes about a website are in `resources/`. What the makers change gets lines in the log as `makers`, and it's in `do_now` until the agent has seen it. Two pages stay: `agent/notes.md`, for what fits nowhere else, like accounts and whose they are, what was offered and turned down, and what to do when something is lost. And `agent/for-the-church.md`, which tells the people at the church how it all works here.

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

The providers for a new session of Muse and of GrokBot are still to be designed. Until then, The Design presumes that such a session can do what the agent can: the same sign-ins, the same browser and the same connections.

*This one has to be talked over.* On [When a tool needs an AI](agent-tasks.md), [The list of providers](provider-list.md).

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

### How does an agent set up a provider, and show that it works?

Setting up YouTube means signing in, picking the channel, and finding out whether posting really works. The pages have the first real sermon as a test, and the others wait behind it. That puts the special treatment in the flow.

**Decided before:** "We don't do special treatment on a flow, but I think a tool that 'configured a provider' should come with verification steps that it is setup. For YouTube this could be a short test video. Same for things like reels that could then be deleted after." It has to be talked over: "Agent driven provider configuration defined by each provider" (95).

**Proposed:** Each provider brings its own steps for setting it up, and the last ones show that it works, with something short that's deleted afterward. A flow then uses it like any other. To talk over: what each provider has to show, who looks at the test, and what happens where nothing can be hidden or deleted.

Known already: YouTube takes a short test, and throws away a video of more than 15 minutes if the channel isn't verified. So a short test alone doesn't show that a whole sermon can go up.

*This one has to be talked over.* *The proposal isn't on the pages yet.* On [Tools and providers](tools.md).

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

It always has the same form, like `approval: {who: [title.elder]}`. What it can say beyond that is how it is today.

**Decided before:** "One line, `approval`, that says who" (71).

**Proposed:** The long form stays, for a church that needs it: one of several, two, all, one of each, or one after another. Each person counts once, and one no holds it. If there are fewer people than yeses, ChurchKit says so when the flow is checked.

*A yes is enough.* On [Approvals and questions](approvals.md), [What a church writes](church-files.md).

<a id="titles-list"></a>

### Is there a list of titles, or can any word be one?

With `approval: {who: [title.eldar]}`, nobody would ever be asked. ChurchKit can only catch that if it knows which titles there are. With `role.slids`, it's the same.

**Proposed:** A list of titles in `config/people.yaml`. Each church writes its own. Roles have no list, because they're whatever the order of service says: "Slide operator" is `role.slide-operator`. If nobody had that role in the last eight weeks, ChurchKit points it out.

*A yes is enough. It isn't how it works today.* On [What a church writes](church-files.md), [People](people.md).

<a id="speaker-person"></a>

### Is the speaker a name or a person?

`role.preacher` has to become someone who can be asked. A sermon only has the name "Pastor John". Many preachers are guests that ChurchKit doesn't know.

**Proposed:** A name, and ChurchKit looks for the person it fits. If nobody fits, that person isn't asked, and the next one is. A church can write down other names for someone, like "Pastor John".

*A yes is enough. It isn't how it works today.* On [People](people.md), [Records, field by field](records.md).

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

<a id="exact-words"></a>

### Is it a yes if someone gives the exact words?

John is shown the text for Facebook and writes "It's Shepherd, not Shephard. The rest is good." Today, that's a wish for a change: the text is written again, and John is asked again about one letter.

**Decided before:** Whoever may approve something approves it by giving it, if it's "the words that were given" (44). A yes counts only for the version that someone saw (45).

**Proposed:** Yes. The agent puts exactly those words in and changes nothing else. John has seen the rest and has said what the new version is. If the agent has to choose any word by itself, it's a change like any other, and John sees the new one.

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

**Proposed:** The agent, in whichever chat of its own the answer came in, and never an outside helper. The person's own words go into the log, so anyone can check. What counts is what the person wrote. If their own AI says "Approved" for them, they're asked once more.

*A yes is enough.* On [Approvals and questions](approvals.md).

## Running and sending

<a id="commands"></a>

### What are the commands called?

There are more than 50 today, and many have names from before this design. [The list](lists.md#commands) has every one of them, with its new name or the reason that it's gone. Most of them would get another name.

**Decided before:** "The commands stay, for work asked for in talk" (42), and "`do`, `pass` and the others stay" (51). For flows, it was `churchkit flow start`, `continue` and `answer` (66). `flow continue` is gone since the agent drives, and isn't there to push "a giant button" (110).

- **A thing and what to do with it,** for all of them: `churchkit outbox send`, `churchkit people add`. For the most common ones, only the verb: `churchkit set`, `churchkit show`.
- **Keep the old names,** and only add the new ones.

**Proposed:** The first one. Every church's agent has to learn the new flows anyway, and one way of naming is easier to learn than two. Under `flow`, it's always the flow, then the record, then the step. New are `flow do`, `flow wait`, `question ask`, `question sent`, `outbox sent` and `schedule started`. The agent seldom has to know one by heart, because each answer has the exact command.

*This one has to be talked over.* On [Lists](lists.md), [Running](running.md), [What ChurchKit writes while it works](work-files.md).

<a id="background"></a>

### Is work in the background right, the way the page has it?

What was agreed is that code works in the background, in one standard way, with a log and a status on disk, and that nothing is concluded from a file that just happens to be there. The rest was written down afterward.

**Decided before:** The details are "drafted by the agent, for the maintainer to read" and "not yet agreed" (65). What an agent has to do is never begun in the background, "or else an AI question coming in would not get flagged to it" (78).

**Proposed:** As on the page: a folder for each worker with what to do, status, log and result, a lock that shows whether it's still running, every part that's code in a worker, and one heavy one at a time. When a worker is finished, it saves its own result and starts the next step that's code. Whatever is for the agent or a person waits in `do_now`.

*A yes is enough.* On [Running](running.md), [What ChurchKit writes while it works](work-files.md).

<a id="come-back"></a>

### When does the agent look again if nobody has answered yet?

On a plain agent, nothing tells anyone that John has answered. The reply is in the agent's own mailbox, and someone has to look there. Each look costs a part of what the church pays for its AI.

**Proposed:** After 15 minutes, then after 30, then after an hour, and so on, up to once a day. Never at night, and never later than something that's due, like a reminder. If someone tells the agent that they've answered, it looks right away.

*A yes is enough. It isn't how it works today.* On [Running](running.md), [What ChurchKit writes while it works](work-files.md).

<a id="long-gap"></a>

### What happens when nothing has run for a long time?

The agent was gone for two months. When it's back, eight Sundays were missed, videos are waiting in the outbox, and people have questions in their mailbox that nobody remembers.

**Decided before:** When something looks off, ChurchKit holds it and asks (95).

**Proposed:** If nothing has run for more than 7 days, ChurchKit sends nothing and asks nobody at first. The owner gets one list: what's waiting to go out, what has ended, and what was missed. What they pick goes on, and the rest is dropped. A flow that was missed is never made up by itself, no matter how long it was.

*A yes is enough. It isn't how it works today.* On [The agent](agent.md).

<a id="states"></a>

### Which states and endings are there?

A flow, a step, a worker, an agent task, an outbox entry, a question and a provider each have a few words that say where they stand.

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

<a id="still-broken"></a>

### Does the admin hear again about something that stays broken?

YouTube has been signed out for a month. The admin was told on the first day, and has forgotten about it. Every Sunday, one more video waits.

**Proposed:** Once a week, with the list of what's waiting by now, and never more often. Right now, the pages say that they hear about it once.

*A yes is enough. It isn't how it works today.* *The proposal isn't on the pages yet.* On [When something breaks](trouble.md).

<a id="one-computer"></a>

### Does only one computer send?

It's written that way so that two computers never post the same sermon. It also means that what another computer made has to get to the one that sends, and videos aren't in the repository.

**Proposed:** Yes. If a file is only on another computer, the one that sends makes it again from the same versions, and the yes still counts. The design of an approved clip is saved, so that it can be drawn again. Which computer this is stands outside the church's folder, so a copy of the folder never sends anything. If a file can't be made again, ChurchKit says so.

*A yes is enough. It isn't how it works today.* On [The outbox](outbox.md), [What ChurchKit writes while it works](work-files.md).

<a id="numbers"></a>

### How long, and how often?

Most numbers on these pages are a first guess.

**Decided before:** Three answers that don't fit, and then a task has failed (61).

**Proposed:** Three tries for a worker, too: the second one right away, and the third one after an hour. An hour for an agent task. One reminder, after a day. A task on the schedule that's more than 20 hours late. An admin hears after 3 days without an answer, and then once a week. No messages between 8 in the evening and 8 in the morning. Work folders stay for 30 days.

*A yes is enough.* On [Approvals and questions](approvals.md), [What a church writes](church-files.md), [Running](running.md), [What ChurchKit writes while it works](work-files.md).

<a id="task-time"></a>

### How long does an agent have for a task?

ChurchKit can't see that an agent has disappeared. Too short, and two of its chats post the same video. Too long, and Sunday's sermon waits until Monday.

**Proposed:** An hour, unless the tool says something else. A task that sends nothing can be picked up again right away. For one that sends, ChurchKit waits until the hour is over, and always looks first whether it's there.

*A yes is enough. It isn't how it works today.* On [When a tool needs an AI](agent-tasks.md), [What tools and providers say about themselves](tool-files.md), [What ChurchKit writes while it works](work-files.md).

<a id="run-file"></a>

### Is there a file for each run?

Something has to know that a step failed, or that a reminder was sent, because those leave no data on the sermon.

**Decided before:** "A sermon's file holds the sermon. The work on it is in a file of its own" (22).

**Proposed:** One file for each flow and record, in `data/runs/`. It says what was done, and never what's ready. That's worked out each time.

*A yes is enough.* On [Flows](flows.md), [Running](running.md), [What ChurchKit writes while it works](work-files.md).

## The agent, setup and updates

<a id="skills"></a>

### Which skills are there exactly, and what does each one say?

The idea is agreed: one skill for each kind of command. [The list](lists.md#skills) has a first draft of which ones there are. Only [the one for flows](agent.md#the-skill-for-flows) is written.

**Decided before:** Skills are cut by what the commands do, and not by kinds of church work (97). A skill holds nothing that a flow would define (33).

**Proposed:** The list as it is. The maintainer sees each skill before it's final. They're written once the commands have their names.

*This one has to be talked over.* On [The agent](agent.md), [Lists](lists.md).

<a id="find-churchkit"></a>

### How does an agent find ChurchKit, its skills and its command?

Each agent looks for skills in a folder of its own, and has a page of its own for instructions. Without them, it doesn't know that ChurchKit is there.

**Proposed:** `churchkit setup skills` can run at any time. It puts a link to each skill where this kind of agent looks, a line in the agent's own instructions, and the command `churchkit` where the computer finds it. `churchkit check` says if one of the three is missing.

*A yes is enough.* On [The agent](agent.md).

<a id="schedule-list"></a>

### What has to be on the schedule: one look a day, or a check for each thing?

Something has to look after what got stuck when nobody is there. With a check for each thing every few hours, the agent is woken about 40 times a day, and most of the time, there's nothing to do. Each time costs a part of what the church pays for its AI.

**Decided before:** The outbox, open agent tasks and unanswered questions have to be on it (62). The agent's schedule empties the outbox, with a check that looks only at that (81).

**Proposed:** One look each morning at everything that's open, the outbox too. It's only the safety net: whoever has a flow stays with it, and sets a reminder when it stops. So the outbox has no round of its own. A church can change the time. It can't leave it out, because something would stop, and nobody would notice.

What it costs: something that a person sends without being asked is noticed up to a day later, unless the agent's own app tells it. And what only the agent can send, and couldn't, is tried again the next morning.

*This one has to be talked over.* On [The agent](agent.md), [What a church writes](church-files.md), [Lists](lists.md), [The outbox](outbox.md), [What ChurchKit writes while it works](work-files.md).

<a id="schedule-task"></a>

### What does a task on the schedule say?

It said which command to run and which skill to open. That made it one more button to push.

**Decided before:** The agent does the scheduling, and ChurchKit keeps a list of what should be there (88). The agent "must remain the motor" (110).

**Proposed:** A name, a time and a prompt. The prompt says in words what the agent is responsible for, and names the skill. ChurchKit can't look into the agent's schedule. So that it notices a task that didn't start, `churchkit schedule show` puts one sentence at the front of each prompt: "First run `churchkit schedule started sunday`."

*This one has to be talked over.* On [The agent](agent.md), [What a church writes](church-files.md).

<a id="agent-can"></a>

### What does ChurchKit have to know about an agent?

A provider says what it needs, and the agent says what it has. Only then can ChurchKit show a church what works for it.

**Proposed:** What its browser can do, whether it can start on a schedule and go on by itself, whether a program goes on after the command that started it has ended, whether it has safe storage for keys, and which services it's connected to. Each one is tried at setup, and not only claimed. A connection that asks someone to press a button each time is offered with that said, and a flow that starts by itself can't count on it.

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

<a id="read-again"></a>

### When is a service read again?

A step whose data is there is done. So a service that was read on Thursday would never be read again, even if it changed on Friday. With a program that only the agent can open, each look is a task in a browser.

**Proposed:** Each time its flow starts, before the bulletin and the slides are made. A church whose plans change late starts that flow twice, like on Thursday and on Saturday evening. Only a line that changed there is taken, and a line that a person corrected here stays.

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

## Put off for now

These have been talked about, and put off. Until they come up again, it stays as it is today.

<a id="website-who"></a>

### Who publishes the website: the church's computer, or GitHub?

Today, GitHub makes the website by itself whenever something it shows is saved. If that fails, only GitHub knows. If the church's computer did it, it would be a step with a real result. But a church should also be able to edit its website without the agent, and where the sermon website ends and a website made with Rafters begins isn't clear yet.

**Decided before:** "Shelve this and let's leave it how it is for now but revisit it later." And: "Website edits outside of the bot should be allowed" (83).

**Proposed:** GitHub goes on doing it, with the provider `github-pages-action`. It's looked at again together with Rafters.

*This one has to be talked over.* On [The website](website.md).

<a id="later-wishes"></a>

### What else could a church ask a flow for?

Two things that the old guides promised aren't in The Design: a list of events on the website, and following up on something that a person has to do, like "Ask Ann to call them, and tell me if she hasn't by Thursday."

**Proposed:** Nothing for now. They come up again when a church needs them.

*A yes is enough.* On [Flows](flows.md).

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
