<!-- Made by spec/make.py. Change what it's made from in spec/, and not this page. -->

# Open questions

What isn't decided yet: 40 questions. Each page of The Design marks the places that depend on one. What's written there is the proposal, unless the question says that it isn't on the pages yet. It isn't a decision.

**11 of them have to be talked over.** They have a choice to make, or they would change something that was decided. For the other 29, the maintainer's yes is enough, and nothing of them is built before that. Most of those follow from what was decided, or they're how ChurchKit works today. 20 are new, and say so.

A number in parentheses, like (71), is the decision that a quote comes from. When a question is settled, it's taken off this list, and the mark on the page goes.

**To be talked over:**

1. [Which tools are there, and what are they called?](#tool-names)
2. [Which providers should ChurchKit come with?](#helper-tools)
3. [How does an agent set up a provider, and show that it works?](#test-post)
4. [What exactly does each message say?](#messages)
5. [Which skills are there exactly, and what does each one say?](#skills)
6. [What happens in which order at setup?](#setup-order)
7. [What's still missing about recordings and clips?](#recordings)
8. [What's still missing about services, songs, bulletins and slides?](#services)
9. [What's still missing about the look?](#look)
10. [What's still missing about the website?](#website)
11. [Who publishes the website: the church's computer, or GitHub?](#website-who)

## Flows

<a id="examples"></a>

### Which example flows come along?

There are eleven today, all in the old form. ChurchKit doesn't start a church off with a flow. But an agent that writes the first one looks at the closest example.

**Proposed:** The ones on [the list](lists.md#example-flows), written again in the new form. They're part of ChurchKit's program, and not in the church's `flows/`.

*A yes is enough.* On [Lists](lists.md).

## What ChurchKit keeps

<a id="versions"></a>

### Where are old versions kept, and for how long?

"Show me the card that John approved" only works if that card is still there. Today, each record has its history inside it.

**Decided before:** "A meta field where we store stuff like the kit version that wrote it and the last updated time, and maybe a comment" (136). That stays true: the record has the last state of each field, with a place for a comment, the versions are here, and the log says who changed what and why.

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

**Decided before:** "just like everything else we ship some, and churches can have their own custom ones" (9). That no `custom-` stands in front of a church's own names is the lead's reading of (70).

**Proposed:** `sermon.own.handout`. Unlike a tool, a field has no provider in front of it that keeps the names apart, so `own` does that. A file in `custom/fields/` says what it is. The website and the bulletin can show it.

*A yes is enough. It isn't how it works today.* On [What a church writes](church-files.md), [What ChurchKit keeps](data.md).

<a id="agent-notes"></a>

### What is `agent/` for now that there's a log?

Today, agents write down decisions, problems with their solutions, and how each key was made, in five kinds of files. The log now has the decisions.

**Decided before:** Each version tells the agent what changed and what to do, and no message has to (13). Today, every command also shows it to the agent until it's read.

**Proposed:** Decisions go in the log. How each provider was set up is kept with the provider, and notes about a website are in `resources/`. What the makers change gets lines in the log as `makers`, and it's in `needs_you` until the agent has seen it. Two pages stay: `agent/notes.md`, for what fits nowhere else, like accounts and whose they are, what was offered and turned down, and what to do when something is lost. And `agent/for-the-church.md`, which tells the people at the church how it all works here.

*A yes is enough. It isn't how it works today.* On [The agent](agent.md), [What ChurchKit keeps](data.md).

<a id="saving"></a>

### What stops a save, and what doesn't?

Today, one mistake in any file stops the whole save. Now, ChurchKit counts on a save right after each post.

**Decided before:** "Contact info is a private repo is perfectly fine." "Keys in logs bad. Names and Addresses in logs is fine." (47, and 6 of all projects)

**Proposed:** Only the file with the mistake is held back. A key or a password holds back the file it's in, everywhere. A name, an address, a phone number or a sign-in code doesn't. No recording is ever saved, and nothing over 10 MB. A repository that anyone can read stops everything.

If someone else changed the same line at GitHub, the agent gets a task that shows both. To find out whether the repository is private, ChurchKit looks at it without a key, the way a stranger would.

*A yes is enough. It isn't how it works today.* On [What ChurchKit keeps](data.md), [What it never does, and what stays private](safe.md).

<a id="typed-by-hand"></a>

### Whose word is it if someone changes a record in its file?

Agents and people can open a record's file and type. Today, that counts as a person's word. Then an agent that types a summary into the file has gotten around the elder's yes.

**Proposed:** It's nobody's word. ChurchKit makes it the next version and says that it was changed by hand. If its step has an `approval` line, it needs that yes. A person's word comes in with `churchkit record set`.

*A yes is enough. It isn't how it works today.* On [What ChurchKit keeps](data.md), [Records, field by field](records.md).

## Tools and providers

<a id="tool-names"></a>

### Which tools are there, and what are they called?

[The list](tool-list.md) has every one, with its name, its contract, its settings and what's used if they're left out. That a name means a contract is decided. Which names there are isn't, and a church writes them in its flows.

**Decided before:** Every tool is offered by a provider, and `whisper.transcribe` is how it's written (69, 70).

**Proposed:** The list as it is, gone over once, group by group. Most of the tools are the ones of today. The new ones are marked. A few of today's have another name, like `make-title-card`, which was `make-card`.

What's inside a tool is called a **part**, so that nobody mixes it up with a step of the flow. That word is new, too.

*This one has to be talked over.* On [What tools and providers say about themselves](tool-files.md), [The list of tools](tool-list.md), [Tools and providers](tools.md), [The words](words.md).

<a id="helper-tools"></a>

### Which providers should ChurchKit come with?

[The list](provider-list.md) has the ways that exist today, and four new ones: Cohere, a mail server, reports on GitHub, and a person who posts a clip by hand, like on Instagram. Nobody has built those. For some that exist, instructions are missing, like reading and changing a post on YouTube and Facebook.

**Decided before:** On another transcriber: "it should be an option, and possibly even the default" (41). That the default is settled after it has been used on real sermons is the lead's reading. The maintainer said yes to these words of the lead's about a helper: "an Orca worker, Claude on the command line, a model's API" (64). Only the last one is on the list.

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

**Decided before:** Keys can be in a file on the machine, like `.env`, and never in a log (6 of all projects). "If it can't, just post the token on the chat to be copied."

**Proposed:** In the environment, in `.env`, or in the agent's own safe storage. The agent makes a key in its own browser if it can, and saves it with a command that doesn't print it. A tool's code never sees a key. ChurchKit uses it, only for the addresses that the provider names: it puts a token on a request, signs in to a mail server, or hands a key file to `ssh`. When a key ends on a certain day, ChurchKit writes that down, and the admins hear it two weeks before. If the agent can't keep a key by itself, it can be posted in the chat to be copied. A password never.

*A yes is enough. It isn't how it works today.* On [What a church writes](church-files.md), [Tools and providers](tools.md), [What ChurchKit writes while it works](work-files.md).

<a id="test-post"></a>

### How does an agent set up a provider, and show that it works?

That setting one up ends with steps that show that it works is decided, and so is that a flow gives its first post no special treatment. How each provider describes its own steps isn't.

**Decided before:** "I'm thinking that we don't do special treatment on a flow, but I think a tool that 'configured a provider' should come with verification steps that it is setup. For YouTube this could be a short test video. Same for things like reels that could then be deleted after." It has to be talked over: "Agent driven provider configuration defined by each provider" (143).

**Proposed:** Each provider brings its own steps, and the last ones post something short that's made for it and deleted afterward. To talk over: what each provider has to show, who looks at it, and what happens where nothing can be hidden or deleted.

These send something and have no step yet that shows that it works: `by-hand`, `github-pages`, `github-pages-token`, `github-pages-action`, `church-website-key`, `church-website-hook` and `github-reports`, and `put-file` at `drive-browser` and `drive-agent`. At `youtube-browser` and `facebook-browser`, the last step is a question to the church. Known already: YouTube takes a short test, and throws away a video of more than 15 minutes if the channel isn't verified. So a short test alone doesn't show that a whole sermon can go up.

*This one has to be talked over.* On [Tools and providers](tools.md).

<a id="second-way"></a>

### Can a church have a second way for when the first one fails?

YouTube's page changed, and the agent can't post there anymore. There's another provider that could.

**Decided before:** A provider never tries a second way by itself. "A custom step in a flow could always do fallbacks anyway if a church really needs that" (57). The admins hear when a second way was used, and why.

**Proposed:** The church can also change the provider under the same id. What's waiting then goes out the new way.

*A yes is enough.* On [Tools and providers](tools.md).

<a id="tool-code"></a>

### How is a tool's own code written?

An agent that builds something for a church has to know what its code gets and what it gives back. The page has a first draft.

**Proposed:** One Python function, `run(work)`, in a file with the tool's name, and one file for each part if there are several. ChurchKit's own tools are written the same way.

*A yes is enough. It isn't how it works today.* On [Tools and providers](tools.md).

<a id="runbooks"></a>

### How is a runbook written?

An agent task has exact steps, with whole paths. Nothing says yet how the title and the paths get into them, or what happens if a sermon has no Sermon Title Card.

**Decided before:** "both should exist but with clear instructions on how to interact with both changes when necessary" (10). That there are three ways, a setting, added instructions and a whole text of the church's own, is the lead's reading.

**Proposed:** A page of plain text with names in braces, like `{record.posts.this.title}`. ChurchKit checks that every name exists. A line that needs something this sermon doesn't have is left out. A church's own whole text goes in `custom/runbooks/`, and takes the place of ours.

*A yes is enough. It isn't how it works today.* On [When a tool needs an AI](agent-tasks.md).

<a id="learning"></a>

### Should ChurchKit remember what people say when they approve something?

The pastor asks for a lighter background. This card is made again. Next week's is dark again.

**Proposed:** The agent asks: "Should I remember this for the next ones?" After a yes, it's kept with the tool, in their own words, and goes along with every later task. Today, that exists only for the look.

*A yes is enough. It isn't how it works today.* *The proposal isn't on the pages yet.* On [The church's look](look.md), [Tools and providers](tools.md).

<a id="no-tool-fits"></a>

### What does the agent do if no tool can do what someone asks?

"Put the retreat flyer on Facebook."

**Decided before:** "It should write a tool to do it that is reusable", and not do things "by hand" over and over (11).

**Proposed:** It says so. If an admin says yes, it does it by hand once, and writes it down with `churchkit log add`. If it will come up again, it builds a tool for it.

*A yes is enough.* On [Tools and providers](tools.md).

## People and approvals

<a id="messages"></a>

### What exactly does each message say?

The agent can put each message in its own words. What has to be in it still has to be written, and so do the numbered answers. [The list](lists.md#messages) has a first draft of each one.

**Proposed:** Go through them once, one by one, since every person at a church sees them. Some are new and have no words of the maintainer's, like the one that says that a post is late.

*This one has to be talked over.* On [Approvals and questions](approvals.md), [Lists](lists.md).

<a id="speaker-person"></a>

### Is the speaker a name or a person?

A sermon only has the name "Pastor John", and many preachers are guests that ChurchKit doesn't know. It matters as soon as a flow can ask whoever preaches that day, which comes later.

**Proposed:** A name, and ChurchKit looks for the person it fits when it has to know. A church can write down other names for someone, like "Pastor John".

*A yes is enough. It isn't how it works today.* On [People](people.md), [Records, field by field](records.md).

<a id="changes-waiting"></a>

### What happens to a change that nobody has said yes to?

Someone who may not change flows asks for a change, and nobody who may change them answers. Today, it waits forever, and nobody is told.

**Decided before:** For a skill of the church's own, the lead wrote that "a change takes an admin's yes", and the maintainer said yes to that (108).

**Proposed:** It's asked like every other question. If nobody answers, the admins hear once that it waits, and the agent never drops it. Until the yes, the version that was agreed to is used. Of what's in `custom/`, a skill takes a yes, and so do a rule, because it changes what goes out, and a provider that sends something. Everything else there runs as it is.

*A yes is enough. It isn't how it works today.* On [People](people.md), [What ChurchKit writes while it works](work-files.md).

## Running and sending

<a id="posts-changed-there"></a>

### What if a post is changed or removed on the website?

Someone deletes the video on YouTube by hand. ChurchKit still thinks that it's there.

**Proposed:** ChurchKit notices it the next time it looks, and asks. It doesn't look by itself at old posts.

*A yes is enough.* On [The outbox](outbox.md).

## The agent, setup and updates

<a id="skills"></a>

### Which skills are there exactly, and what does each one say?

The idea is agreed: one skill for each kind of command. [The list](lists.md#skills) has a first draft of which ones there are. Only [the one for flows](agent.md#the-skill-for-flows) is written.

**Decided before:** Skills are cut by what the commands do, and not by kinds of church work (97). A skill holds nothing that a flow would define (97). There's none for the two rules about teaching: those are in the instructions that the agent always has (18).

**Proposed:** The list as it is. The maintainer sees each skill before it's final. They're written once the commands have their names.

*This one has to be talked over.* On [The agent](agent.md), [Lists](lists.md).

<a id="find-skills"></a>

### Where does an agent find the skills?

They're in one shared folder, and some agents look there. Whether that means the folder `.agents/skills` in the church's folder or the one in the agent's home folder isn't the same for each agent, and nobody has tried it with all of them.

**Decided before:** "DOT and Muse both use .agents/skills -- Grok and Claude use .grok/skills and .claude/skills, but those can just be symlinks to the shared" one (130).

**Proposed:** It's tried with each kind of agent. Where the church's folder is enough, nothing more is done. Where it isn't, the agent makes the links in its home folder at setup.

*A yes is enough. It isn't how it works today.* On [The agent](agent.md).

<a id="setup-order"></a>

### What happens in which order at setup?

Some things have to come first. Nobody can approve a setting before there's an admin, no person can be saved before the repository is private, and nothing can be tried before ChurchKit is there.

**Decided before:** "This probably needs more talk, and that can sort of come layer. But I imagine its a discussion about connections, what you want to do, suggested flows, but also we will have some fixed things we must add to the agents soul" (154).

**Proposed:** It's a talk about connections, wishes and suggested flows, plus what every agent has to get. The twelve steps on the page are how it could go. The repository and ChurchKit come first, then what the agent can do. ChurchKit knows how far it is, so it can stop at any point.

*This one has to be talked over.* On [Setting up, and new versions](setup.md), [Tools and providers](tools.md).

<a id="updates"></a>

### How do the churches that use ChurchKit now get to the new design?

Nearly every file gets a new form. Nothing may be posted twice, and nobody should be asked again for a yes that they gave. The updater they have doesn't know the new rules.

**Decided before:** "Churchkit code being in the repo is fine" (20). So an update brings new files into that repository. That it stays in Python is the lead's reading.

**Proposed:** Once, by hand, with the makers of ChurchKit watching, and with the test church first. After that, updates work as the page says: someone who may change settings says yes, no work is running, and ChurchKit's files and the changed data are saved together. An id from before stays the way it is, however long.

*A yes is enough.* On [Setting up, and new versions](setup.md), [What ChurchKit writes while it works](work-files.md).

<a id="reports"></a>

### How are reports sent?

What goes into a report, and that the church is asked once, was settled before. If the agent can't sign in, a person gets a link that opens GitHub with everything filled in: that was settled, too (36). How it's posted otherwise wasn't.

**Decided before:** One question at setup, the church's own account, discussions for what's built and issues for what's broken (36).

**Proposed:** Through the outbox, with a provider of their own that can also find a report and take it down, so that none is ever posted twice.

*A yes is enough.* On [When something breaks](trouble.md), [What ChurchKit writes while it works](work-files.md).

## A church's work

<a id="cut-yes"></a>

### Who says yes to a cut, and what do they see?

It's a yes to a decision, and not to something that people will see. The message has to show words, not times.

**Decided before:** People are only asked if the flow's step has an `approval` line (71).

**Proposed:** A step of its own, `find-sermon`, finds the start and the end, and has the `approval` line. The message shows the words at each end. If it starts too early, only that step is done over, and nobody writes the summary again.

*A yes is enough. It isn't how it works today.* On [Recordings and transcripts](recordings.md).

<a id="corrections"></a>

### How is one wrong word in a transcript corrected?

It's the most common correction, and today it means opening the file by hand.

**Proposed:** `churchkit transcript correct`, with the wrong word and the right one. It's corrected in the sermon's clips, too. A clip that has its yes is held, and someone is asked. What's posted isn't changed by itself. If the sermon is transcribed again, the corrections are put in again.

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

### Which fields does `design.yaml` have, and which commands set them?

It's the one file that a church writes and that has no schema yet. That every file has one is decided (74). What's in this one isn't. And no command sets a color, a font or how a thing is made yet. So "Make our blue darker" would end with the agent typing into the file, and everything that's configured should have a command (113).

**Proposed:** The same as today's `design.toml`. Its schema gets written when the look is gone over, and with it the commands that change it.

*A yes is enough.* On [The church's look](look.md).

<a id="when-shown"></a>

### Which sermons are on the website, and how much of each one?

The website is made from all sermons at once. When this Sunday's is published, everything else that changed goes along. If an old sermon has a new summary that waits for a yes, the page can't show it yet.

**Proposed:** Each sermon has `public`, and the step that publishes sets it when its entry goes out. The page shows the last version of each field that has every yes it needs.

Of a recording of a whole service, the page shows only the sermon. The prayers for people by name before and after it aren't on the page at all.

*A yes is enough. It isn't how it works today.* On [Records, field by field](records.md), [What it never does, and what stays private](safe.md), [The website](website.md).

<a id="gone-for-good"></a>

### How is something taken away for good?

A name that never should have been said, or someone in danger. Hiding the page isn't enough. Old versions, work folders and the history of a repository keep it.

**Proposed:** The agent goes through every place with an admin, does what it can, and says what's left. It can't be one command, because a lot of it is at other companies. Only for this, and for a key or a password that got in, is a line of the log changed: the words are replaced with `[left out]`.

No command does three things that it takes: empty a line of the log, take something out of `data/versions/`, and take a sentence out of a transcript with nothing in its place. `churchkit transcript correct` puts another word there, and keeps the old one in `corrected`. And an agent never changes those files by hand. So how it's done isn't settled.

*A yes is enough. It isn't how it works today.* On [What it never does, and what stays private](safe.md), [What ChurchKit writes while it works](work-files.md).

## Put off for now

These have been talked about, and put off. Until they come up again, it stays as it is today.

<a id="website-who"></a>

### Who publishes the website: the church's computer, or GitHub?

Today, GitHub makes the website by itself whenever something it shows is saved. If that fails, only GitHub knows. If the church's computer did it, it would be a step with a real result. But a church should also be able to edit its website without the agent, and where the sermon website ends and a website made with Rafters begins isn't clear yet. And if the new website has far fewer sermons, GitHub's run holds it, but nothing says yet how ChurchKit hears that and asks, or how GitHub hears of the yes.

**Decided before:** "Shelve this and let's leave it how it is for now but revisit it later." And: "Website edits outside of the bot should be allowed" (148). The first is from (83).

**Proposed:** GitHub goes on doing it, with the provider `github-pages-action`. It's looked at again together with Rafters.

*This one has to be talked over.* On [The list of providers](provider-list.md), [The website](website.md).

<a id="log-of-kept-here"></a>

### What does the log say about records that stay on the church's computer?

A church can keep some records only on its own computer, and the log goes to GitHub.

**Decided before:** "We don't have anything that has this issue currently, so we are designing for a feature that doesn't exist." (47)

**Proposed:** Nothing for now. It's looked at when a church has such records.

*A yes is enough.* On [What ChurchKit keeps](data.md).

<a id="later-wishes"></a>

### What else could a church ask a flow for?

Two things that the old guides promised aren't in The Design: a list of events on the website, and following up on something that a person has to do, like "Ask Ann to call them, and tell me if she hasn't by Thursday."

**Proposed:** Nothing for now. They come up again when a church needs them.

*A yes is enough.* On [Flows](flows.md).

## Parts that nobody has gone over

These pages come from how it is today, and what a decision has changed is in them already. Each one needs a talk of its own. Services, songs, bulletins, slides, the look and the website are in development: they aren't the core, and each one is gone over when its turn comes.

<a id="recordings"></a>

### What's still missing about recordings and clips?

Where details come from, cutting, clips, and hundreds of old sermons.

*This one has to be talked over.* On [Clips](clips.md), [Recordings and transcripts](recordings.md).

<a id="services"></a>

### What's still missing about services, songs, bulletins and slides?

Eight tools and three kinds of records are written down as they are today, and nobody has looked at how they fit with flows that go by data.

[The page on services](services.md#ideas-for-later) lists what's only an idea, each with its tool. That the words of a song, a prayer or a creed are never written from memory is no idea: it [holds](safe.md).

*This one has to be talked over.* On [Smaller files, field by field](made-files.md), [Services, songs, bulletins and slides](services.md).

<a id="look"></a>

### What's still missing about the look?

The design of pictures, slides, bulletins and clips is a large part of ChurchKit, with its own checks and its own approvals.

Also open: whether the voice in the church's posts belongs to its look. "Maybe 'design language' [...] actually goes further to 'the voice' that the agent uses when writing posts and such too. Worth a look" (28). Until then, it's the setting `voice` of the tools that write.

*This one has to be talked over.* On [The church's look](look.md).

<a id="website"></a>

### What's still missing about the website?

Its settings, its search, its look, and the pages inside a church's own website are written down as they are today. None of it has been gone over.

*This one has to be talked over.* On [The website](website.md).
