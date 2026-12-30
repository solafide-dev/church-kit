<!-- Made by spec/make.py. Change what it's made from in spec/, and not this page. -->

# Open questions

What isn't decided yet: 78 questions. Each page of The Design marks the places that depend on one. What's written there is the proposal, so that the whole can be read and compared. It isn't a decision.

When a question is settled, it's taken off this list, and the mark on the page goes.

## The first ones

Other pages depend on these, so they come first.

<a id="which-record"></a>

### Which sermon does a flow work on when the clock starts it?

It's Sunday at three. The flow starts, and there's a file called "Sunday service.mp3" in the folder. ChurchKit has to know whether that belongs to the sermon that got its title on Tuesday, to a new one, or to none.

- **The sermon of that day.** If someone began it earlier in the week, that's the one. If not, it's begun now. The recording is then looked for, and has to fit that day.
- **Whatever the first step finds.** Each new recording begins a sermon, and its date comes from the file's name or from a person. That's how it is today.

**Proposed:** The sermon of that day for a flow that starts by the clock. For flows that watch for something new, like a podcast, `starts` says `finds` and names the tool.

It also has to be said how a flow on Thursday means next Sunday's service, like for a bulletin: `{ at: Thursday 09:00, for: Sunday }`.

On [What a church writes](church-files.md), [Flows](flows.md).

<a id="wait-for-optional"></a>

### Should a step wait for everything this flow is making that it could use?

A YouTube video can go up without subtitles. What's nice to have is defined church by church, with `requires`. If a church forgets that line, the video goes out before the subtitles are done, and nobody notices until someone looks. The same goes for the evened-out sound.

- **Only what's in `requires`.** That's how it's written now. Everything is said out loud, and forgetting a line means it goes out without.
- **Wait for whatever this flow makes, unless the church says not to.** If a flow has a step for subtitles, it's because the church wants them. Then `requires` is only for fields that no step makes, and for steps.

**Proposed:** The second one. It's safe if someone forgets, and most flows wouldn't need `requires` at all. A step that shouldn't wait says so, like `without: [sermon.subtitles]`.

On [Flows](flows.md).

<a id="chat-answers"></a>

### Which command takes an answer that someone gives in the chat?

John gets an email and answers it. That reply belongs to one question. But the owner just writes "Looks good" in the chat, maybe while two questions are open. Nothing says how that finds its question. `flow answer` is for agent tasks.

- **A command of its own:** `churchkit question answer 91c0 --by person.ada-vale --means yes --words "Looks good"`. The agent looks up what's open for that person, and asks if it isn't clear which one they mean.
- **Each question in the chat is an agent task,** and the reply is handed in with `flow answer`.

**Proposed:** The first one. An answer in a chat can come at any time, and nobody should have to have a task for it.

On [Approvals and questions](approvals.md).

<a id="website-who"></a>

### Who publishes the website: the church's computer, or GitHub?

Today, GitHub makes the website by itself whenever something it shows is saved. It isn't a step, it isn't in the outbox or the log, and if it fails, only GitHub knows. In this design, `github-pages.publish-website` is a step like any other.

- **The church's computer.** It's a step with a real result. The computer needs a key for the website's repository, or git that's signed in there.
- **GitHub.** The step saves the work, GitHub does the rest, and ChurchKit looks at the website until the new one is up. No key is needed on the computer. A change that has nothing to do with the step can publish the website, too.

**Proposed:** The church's computer. Both are in the list of providers, so a church could still pick the other one.

On [The website](website.md).

<a id="posts-shape"></a>

### Where are the words and the link of each post kept?

Flows wait for things like "the YouTube link" and "the words for Facebook", so each of those needs an exact name. Today, the words are in one place until they're posted, and the link is in another.

- **One place for each post,** by provider and tool: `sermon.posts.main-channel.post-video` has its title, words, link, and when it went up. The name in a flow is long, and it can't mean anything else.
- **By a name that the flow gives,** like the step's name: `sermon.posts.youtube.link`. It's shorter, but it changes when someone renames a step.

**Proposed:** The first one.

On [Records, field by field](records.md).

<a id="church-record"></a>

### Does the church have a record of its own?

A flow works on one record, and a step runs when the data that it needs is there. For a flow about the whole church, like making the website again, there's no sermon that could hold that data.

- **One record for the church,** with fields like `church.website`. Such a flow then works like every other one.
- **No record.** Those flows keep their data with the run.

**Proposed:** One record for the church.

On [Flows](flows.md), [Records, field by field](records.md).

<a id="ids"></a>

### What is a sermon called before it has a title?

A Sunday flow can start with a recording and no title. The files, the log and the outbox all name the sermon by its id. Today, the id changes when the title comes, and everything is renamed. The log can't be renamed, because nothing in it ever changes.

- **The id never changes.** A sermon without a title is `2026-03-08-sermon` forever. The address of its page is a field of its own, made once when it's first shown.
- **Only the date and a number,** like `2026-03-08` or `2026-03-08-2`, for every sermon.

**Proposed:** The first one.

On [What ChurchKit keeps](data.md), [Records, field by field](records.md).

## Flows

<a id="same-field-twice"></a>

### Can two steps make the same field?

Say a flow brings in a podcast episode with its picture, and another step makes the church's own picture. Both make `sermon.picture`.

**Proposed:** No. ChurchKit says so before the flow starts. What a tool that finds sermons brings along is only saved where no step of the flow makes it, so the church's own picture wins.

On [Flows](flows.md).

<a id="changed-fields"></a>

### What if a step changes a field that other steps use?

`cut-recording` cuts the recording down to the sermon, and moves every time in the transcript. If the subtitles are made at the same moment, they're wrong. A step runs when its data is there, and the transcript is there both before and after.

**Proposed:** If a step changes a field, every other step that uses it waits for the change. Only the steps that the changing step itself needs run first. Nobody has to write that down.

On [Flows](flows.md), [What tools and providers say about themselves](tool-files.md).

<a id="leveled"></a>

### Is the evened-out sound a field of its own?

If `level-audio` changes `sermon.recording`, then the transcript was made from an older one, and by the rule for what's out of date, it would be made again every week.

**Proposed:** Yes: `sermon.leveled`. The recording itself never changes, and a step can wait for `sermon.leveled` by name. `make-video` then also works for a sermon that was filmed: it puts the new sound with the film.

On [Recordings and transcripts](recordings.md), [Records, field by field](records.md).

<a id="out-of-date"></a>

### What is made again when something changes?

ChurchKit knows what each result was made from. If it went by that alone, a corrected title would transcribe an hour of sound again, and one corrected word would write every post again.

**Proposed:** Each contract has a short list, `remade_with`, that says which changes count. The transcript goes by the recording alone. The summary does too. The picture goes by the four things that are on it. [The list of tools](tool-list.md) has it for each one.

Today there's also a number, 5 words in 100, for when a transcript that was made again counts as changed. It would stay.

On [What ChurchKit keeps](data.md).

<a id="flow-finished"></a>

### When is a flow finished, and what still happens after that?

If someone corrects the speaker of a sermon from last year, should its picture and its video be made again, and people asked again? And is a flow finished while something is still in the outbox?

**Proposed:** It's finished when every step is done or skipped, and that includes what's in the outbox. After that, nothing happens by itself. ChurchKit says what still shows the old name, and someone can ask for it. A service is the exception: it isn't finished before its day is over.

On [Flows](flows.md).

<a id="flow-changes"></a>

### What does a change to a flow mean for sermons that are on it?

Someone renames a step, or adds one that posts to Facebook, while last Sunday's sermon is still waiting for a yes. Today, a renamed step is a new step, and is done again, even if it's a post.

**Proposed:** Everyone follows the new version, as the table on the page says. A renamed step is the same step if its tool and settings are the same. A new step that sends doesn't reach back to a sermon that has already gone out.

On [Flows](flows.md).

<a id="several-flows"></a>

### How does an older sermon get on a flow, and off it again?

200 old sermons have no summary. And some sermon will never be finished, because its recording is lost. Nothing on the pages said how either of those works.

**Proposed:** `churchkit flow start sunday --missing sermon.summary` puts them on it, and `churchkit flow stop` takes one off. A sermon can be on two flows, and nothing is made twice.

On [Flows](flows.md).

<a id="goes-out"></a>

### What happens if the day to go out has passed?

A clip should go out on Wednesday at noon, and the computer was off until Friday. The outbox says that a post is sent even if it's late.

**Proposed:** Something with a day isn't sent late by itself. ChurchKit asks for a new day. A computer that slept for a week shouldn't post seven things at once when it wakes up. Without a day, being late is fine.

On [Flows](flows.md).

<a id="goes-to"></a>

### Can one sermon go to fewer places than its flow says?

"Don't put this one on Facebook." The family asked, or the picture doesn't fit there.

**Proposed:** `sermon.goes_to` lists where it goes. The other steps that send are skipped for that sermon.

On [Records, field by field](records.md).

<a id="own-rules"></a>

### What can a church's own rule say?

If a sermon breaks a rule, only that sermon waits. Today, a rule can also only warn, leave old sermons alone, or notice what didn't happen, like a sermon that's on YouTube and not in the podcast.

**Proposed:** What has to be there, what it has to look like, and whether it holds the sermon or only tells the admin. A rule about what didn't happen is a check on the schedule. It can come later, if a church needs it.

On [What a church writes](church-files.md), [Flows](flows.md).

<a id="many-at-once"></a>

### What keeps 200 old sermons from asking an elder 200 questions?

A flow with an approval that brings in an archive would send one message for each sermon.

**Proposed:** A flow works on five records at one time, unless it says otherwise with `at_once`. The next one begins when one is finished. This Sunday's always goes first.

On [Running](running.md).

<a id="ask-when"></a>

### When does ChurchKit ask for something that a step might still find?

The passage is missing. The transcript may name it, but that's done only after an hour. If ChurchKit asks right away, someone answers for nothing. If it waits, the picture waits too.

**Proposed:** It waits until no step is left that could find it. If a church wants to be asked earlier, it says so.

On [Recordings and transcripts](recordings.md).

## What ChurchKit keeps

<a id="file-format"></a>

### Which files are YAML, and which are JSON?

TOML turned out to be odd for a flow. Every page now shows YAML for what a church writes, and JSON for what ChurchKit writes. Nobody has said yes to that yet. Settings and providers are TOML today.

**Proposed:** YAML for everything that people and agents write: flows, settings, providers, rules. JSON for everything that ChurchKit writes. YAML is read strictly, so that `10:30` stays a time.

On [What a church writes](church-files.md), [What ChurchKit keeps](data.md), [Flows](flows.md).

<a id="versions"></a>

### Where are old versions kept, and for how long?

"Show me the picture that John approved" only works if that picture is still there. The pages promise it, and nothing says where it is.

**Proposed:** In `data/versions/`, for words and pictures, for as long as the record is there. A transcript or an order of service keeps only what changed. Of a recording or a video, only the fingerprint is kept.

On [What ChurchKit keeps](data.md), [Records, field by field](records.md).

<a id="links"></a>

### How does one record point to another?

A clip belongs to a sermon, a sermon to a service, a service has songs in it. Today, some of these are ids, and some are found by the date.

**Proposed:** Always by id: `clip.sermon`, `sermon.service`. ChurchKit fills in the second one when there's one service on that day, and asks if there are two.

On [What ChurchKit keeps](data.md), [Records, field by field](records.md).

<a id="own-kinds"></a>

### Can a church add its own fields to a sermon?

A church can have its own kinds of records. But what about questions for small groups, on every sermon? The name could meet one that ChurchKit adds later.

**Proposed:** Yes, under a name that can't clash: `sermon.own.questions`. The website can show it. If an update brings a field that does the same, ChurchKit says so.

On [What a church writes](church-files.md), [What ChurchKit keeps](data.md).

<a id="agent-notes"></a>

### What is `agent/` for now that there's a log?

Today, agents write down decisions, problems with their solutions, and how each key was made, in five kinds of files. The log now has the decisions.

**Proposed:** Decisions go in the log. How each provider was set up is saved with the provider. Notes about a website are in `resources/`. What's left is one page for things that fit nowhere else, and it could go too.

On [The agent](agent.md), [What ChurchKit keeps](data.md).

<a id="saving"></a>

### What stops a save, and what doesn't?

Today, one mistake in any file stops the whole save. Now, ChurchKit counts on a save right after each post, so that another computer doesn't post it again.

**Proposed:** Only the file with the mistake is held back. A key or a password holds back the file it's in. A repository that anyone can read stops everything.

If both computers changed the same line, the agent gets a task that shows both.

On [What ChurchKit keeps](data.md), [What it never does, and what stays private](safe.md).

<a id="search"></a>

### How does someone look through the records?

"When did we last preach on Romans?" "Which songs haven't we sung in a year?" Today, no command searches titles or transcripts.

**Proposed:** `churchkit find` takes words and fields: `churchkit find sermon --passage Romans`, `churchkit find song --not-sung-since 2025-12-01`.

On [What ChurchKit keeps](data.md).

## Tools and providers

<a id="look-with"></a>

### Can one provider post and another one look?

The agent posts in a browser, and YouTube's public pages show whether it's there. Those are two providers for one channel.

**Proposed:** Yes, with `looks_with`. It names another configured provider. For a podcast, that also brings back the address of the sound file, which the website needs.

On [What a church writes](church-files.md), [Tools and providers](tools.md).

<a id="keys"></a>

### Where are keys kept, and who notices when one ends?

A key can end after a year. Today, the first sign is a step that fails on a Sunday. And a church with two Facebook pages can only keep one key.

**Proposed:** In the environment, in `.env`, or in the agent's own safe storage. Each configured provider can name its own. When a key has a day that it ends, ChurchKit writes that down at setup, and tells the admin two weeks before.

On [What a church writes](church-files.md), [Tools and providers](tools.md).

<a id="test-post"></a>

### What does a test have to show, and what waits for it?

A provider that can read a website may still not be able to post there. YouTube takes a short test, and throws away a whole sermon if the channel isn't verified.

**Proposed:** One test for each tool that sends, with a whole sermon, seen by someone at the church. Until then, nothing goes out by itself. A new way under the same id needs a new test. On Facebook, a test can't be hidden, so it has to be a sermon that the church is glad to have there.

On [Tools and providers](tools.md).

<a id="tool-code"></a>

### How is a tool's own code written?

An agent that builds something for a church has to know what its code gets and what it gives back. The page has a first draft.

**Proposed:** One Python function, `run(job)`, in a file with the tool's name. ChurchKit's own tools are written the same way.

On [Tools and providers](tools.md).

<a id="runbooks"></a>

### How is a runbook written?

An agent task has exact steps, with whole paths. Nothing says yet how the title and the paths get into them, or what happens if a sermon has no picture.

**Proposed:** A page of plain text with names in braces, like `{record.posts.this.title}`. ChurchKit checks that every name exists. A line that needs something this sermon doesn't have is left out.

On [When a tool needs an AI](agent-tasks.md).

<a id="learning"></a>

### Should ChurchKit remember what people say when they approve something?

The pastor asks for a lighter background. This picture is made again. Next week's is dark again.

**Proposed:** The agent asks: "Should I remember this for the next ones?" After a yes, it's kept with the tool, in their own words, and goes along with every later task. Today, that exists only for the look.

On [The church's look](look.md), [Tools and providers](tools.md).

<a id="record-prefix"></a>

### Does a contract say `record.title` or `sermon.title`?

Every name says what it belongs to. But a few tools work on several kinds, like sending a file.

**Proposed:** `record.title` in contracts, for whatever the step works on, and `sermon.title` in flows, where it's always clear.

On [What tools and providers say about themselves](tool-files.md), [Tools and providers](tools.md).

<a id="helper-tools"></a>

### Which other providers should ChurchKit come with?

The list has 30 now. It's made from the 26 ways that exist today. New on it are Gmail, a mail server and OpenLP, and nobody has built those as they stand here. `facebook-browser` promises messages, reading, changing and hiding, and today's instructions only have posting and finding.

**Proposed:** Those that exist today first. The new ones when a church needs them.

On [The list of providers](provider-list.md).

## People and approvals

<a id="titles-list"></a>

### Is there a list of titles, or can any word be one?

With `approval: title.eldar`, nobody would ever be asked. ChurchKit can only catch that if it knows which titles there are.

**Proposed:** A list in `config/people.yaml`. Each church writes its own.

On [What a church writes](church-files.md), [People](people.md).

<a id="speaker-person"></a>

### Is the speaker a name or a person?

`role.preacher` has to become someone who can be asked. A sermon only has the name "Pastor John". Many preachers are guests that ChurchKit doesn't know.

**Proposed:** A name, and ChurchKit looks for the person it fits. If nobody fits, that person isn't asked, and the next one is. A church can write down other names for someone, like "Pastor John".

On [People](people.md), [Records, field by field](records.md).

<a id="people-kept"></a>

### Where are people kept, and can a church's own list be used?

People are saved in the private repository. Today, a church can also keep them on one computer only, or have ChurchKit look someone up in a list.

**Proposed:** In the repository, and nowhere else. If it isn't private, no person is saved. Bringing in a list as a file stays.

On [People](people.md).

<a id="admin-yes"></a>

### Can an admin always say yes?

If a church wants two elders to approve, can an admin say yes instead of both?

**Proposed:** Yes, unless the step says `only: true`. Otherwise, one sick elder holds up a sermon.

On [Approvals and questions](approvals.md), [What a church writes](church-files.md).

<a id="who-may"></a>

### What takes a yes besides the steps of a flow?

The pages said "an admin, unless the church says otherwise", and never where a church says that. It also isn't said who can correct a sermon, or whether a church can change this list itself.

**Proposed:** One file, `config/who-may.yaml`, with eight lines. What isn't in it is an admin's.

On [What a church writes](church-files.md), [People](people.md).

<a id="changes-waiting"></a>

### What happens to a change that nobody has said yes to?

Someone changes a flow, and the admin never answers. Today, it waits forever, and nobody is told. It also isn't clear whether a change in `custom/`, which is code, takes a yes.

**Proposed:** It's asked like every other question, and an admin is reminded. A change in `custom/` takes a yes, too, because that code can send things.

On [People](people.md).

<a id="no-admin"></a>

### What if a church has no admin, or the only one is gone?

Nearly every rule ends with "the admin hears". Today, a church can say that it doesn't want to write anyone down.

**Proposed:** There's always one. Whoever sets it up is the first. If the only admin is gone, the agent can make someone else one, and everyone with a title hears about it.

On [People](people.md).

<a id="settling"></a>

### What happens after a no?

"The step waits" isn't an end. Someone has to change it, drop it, or decide.

**Proposed:** Whoever may settle it hears about it right away, with the words of the no. They can ask for a change, take the sermon off the flow, or decide that it goes out.

On [Approvals and questions](approvals.md).

<a id="trusted"></a>

### What does it mean that a church trusts a source?

The title comes from the planning program, where the pastor typed it. Should an elder still be asked?

**Proposed:** No. The church lists such providers under `trusted`, and what comes from there counts as approved.

On [Approvals and questions](approvals.md), [What a church writes](church-files.md).

<a id="requests"></a>

### Who can ask the agent for what?

Anyone can write to the agent's mailbox.

**Proposed:** The owner can ask for anything. Others can ask for what's on the church's list. Nobody can ask by message for a change in who may ask, for something private, for money to be spent, or for something to be deleted.

On [People](people.md).

<a id="decisions"></a>

### How does a church decide something with ChurchKit?

Say every elder has to agree to a change in what the church believes. The pages said that a question is never a yes to anything, and in the next line that it works for a decision.

**Proposed:** Two kinds of question. One asks what someone thinks. The other asks for a yes to exact words, and says who decides.

On [Approvals and questions](approvals.md).

<a id="messages"></a>

### What exactly does each message say?

The agent sends messages exactly as they're written. So every one has to be written. [The list](lists.md#messages) has a first draft.

**Proposed:** Go through them once, one by one, since every person at a church sees them.

On [Approvals and questions](approvals.md), [Lists](lists.md).

<a id="question-file"></a>

### What is kept of a question?

Reminders, the next person, and a restart all read this file. It has a first draft of its fields.

**Proposed:** A file for each question while it's open. After that, the yes is with the field, and the log has the rest.

On [Approvals and questions](approvals.md), [What ChurchKit writes while it works](work-files.md).

## Running and sending

<a id="shows-late"></a>

### When does "it isn't there" count?

Facebook can take an hour to show a post that it took. If ChurchKit looks after one minute, sees nothing and sends it again, the sermon is there twice.

**Proposed:** Each provider says how long it can take: ten minutes for most, an hour for Facebook. Until then, nothing is sent again.

On [The outbox](outbox.md), [What tools and providers say about themselves](tool-files.md), [What ChurchKit writes while it works](work-files.md).

<a id="posts-changed-there"></a>

### What if a post is changed or removed on the website?

Someone deletes the video on YouTube by hand. ChurchKit still thinks that it's there.

**Proposed:** ChurchKit notices it the next time it looks, and asks. It doesn't look by itself at old posts.

On [The outbox](outbox.md).

<a id="one-computer"></a>

### Does only one computer send?

It's written that way so that two computers never post the same sermon. It also means that what another computer made has to get to the one that sends, and videos aren't in the repository.

**Proposed:** Yes. If a file is only on another computer, the one that sends makes it again, or says that it can't.

On [The outbox](outbox.md), [What ChurchKit writes while it works](work-files.md).

<a id="numbers"></a>

### How many tries, how long, how often?

Every number on these pages is a first guess.

**Proposed:** Three tries. Three answers that don't fit. An hour for an agent task. A regular check every 3 hours, and every hour for questions. An admin hears after 3 days without an answer. One reminder, after a day. A provider that the agent has to check is checked again after 7 days. Work folders stay for 30 days.

On [The agent](agent.md), [Approvals and questions](approvals.md), [Running](running.md), [Tools and providers](tools.md), [What ChurchKit writes while it works](work-files.md).

<a id="task-time"></a>

### How long does an agent have for a task?

ChurchKit can't see that an agent has disappeared. Too short, and two agents post the same video. Too long, and Sunday's sermon waits until Monday.

**Proposed:** An hour, unless the tool says something else. For something that sends, ChurchKit always looks first.

On [When a tool needs an AI](agent-tasks.md), [What tools and providers say about themselves](tool-files.md).

<a id="work-cleanup"></a>

### When does ChurchKit clean up?

Today, nothing is ever removed. A few hundred sermons are many gigabytes.

**Proposed:** What can be made again goes 30 days after the flow is finished. A recording goes only if it's also somewhere else, and ChurchKit has seen it there.

On [Running](running.md).

<a id="run-file"></a>

### Is there a file for each run?

Something has to know that a step failed, or that a reminder was sent, because those leave no data on the sermon.

**Proposed:** One file for each flow and record, in `data/runs/`. It says what was done, and never what's ready. That's worked out each time.

On [Running](running.md), [What ChurchKit writes while it works](work-files.md).

<a id="log-shape"></a>

### Which form does a line of the log have?

The first idea was two fields, `main-data-type` and `data-ref`. Since then, every name says its own kind, like `sermon/2026-03-08-the-good-shepherd`.

**Proposed:** One field, `about`, in that form. It's shorter, and it reads like every other name.

On [The log](log.md), [What ChurchKit writes while it works](work-files.md).

<a id="commands"></a>

### Which commands are there, and what does each one print?

The other commands stay. There are more than 40 today, and many have names from before this design. [The list](lists.md#commands) has every one of them, with its new name or the reason that it's gone.

**Proposed:** A thing and what to do with it: `churchkit flow start`, `churchkit outbox send`, `churchkit people add`. For the most common ones, only the verb: `churchkit set`, `churchkit show`.

On [Lists](lists.md), [Running](running.md).

## The agent, setup and updates

<a id="agent-can"></a>

### What does ChurchKit have to know about an agent?

A provider says what it needs, and the agent says what it has. Only then can ChurchKit show a church what works for it. Some agents also need someone to press "approve" each time, and nothing that runs at night works with those.

**Proposed:** Three things about its browser, and which services it's connected to, and whether each connection asks each time. Each one is tried at setup, and not only claimed.

On [The agent](agent.md), [What a church writes](church-files.md), [What tools and providers say about themselves](tool-files.md), [Tools and providers](tools.md).

<a id="without-agent"></a>

### Can a church use ChurchKit without an agent?

Today, the guides say yes: a person types the commands, or a timer on a computer does. The pages say that ChurchKit needs an agent.

**Proposed:** The commands work for a person, but we don't promise it, and don't write guides for it before 1.0.

On [The agent](agent.md).

<a id="skills"></a>

### Which skills are there, and what's in each one?

There are 20 today. 15 of them say little more than "read this guide", and those guides are going away.

**Proposed:** Each skill says everything itself: when to use it, which commands, and what to ask a person. [The list](lists.md#skills) has them. They're written once the commands are settled.

On [The agent](agent.md), [Lists](lists.md).

<a id="where-installed"></a>

### Is ChurchKit in the church's own repository, or next to it?

Today, a church's repository has ChurchKit's own program in it. That's why updates are complicated: two sets of files, side by side, and either one can be changed.

- **In it,** as it is now. A church has everything in one place, and can see and change it.
- **Next to it,** installed like any other program. The church's repository has only the church's files. An update is one command, and nothing can be mixed up.

**Proposed:** Next to it, if GitHub doesn't make the website (see [who publishes it](open-questions.md#website-who)). It's a big change, so the pages still say how it is now.

On [Setting up, and new versions](setup.md).

<a id="setup-order"></a>

### What happens in which order at setup?

Some things have to come first. Nobody can approve a setting before there's an admin, and no person can be saved before the repository is private.

**Proposed:** The twelve steps on the page. ChurchKit knows how far it is, so it can stop at any point.

On [Setting up, and new versions](setup.md).

<a id="updates"></a>

### How do the churches that use ChurchKit now get to the new design?

Nearly every file gets a new form. Nothing may be posted twice, and nobody should be asked again for a yes that they gave. The updater they have doesn't know the new rules.

**Proposed:** Once, by hand, with the makers of ChurchKit watching, and with the test church first. After that, updates work as the page says.

On [Setting up, and new versions](setup.md), [What ChurchKit writes while it works](work-files.md).

<a id="reports"></a>

### How do reports work?

What's on the page is how it is today. Now, the outbox could send reports, with an agent task for the browser.

**Proposed:** They go through the outbox, so that a report is never posted twice.

On [When something breaks](trouble.md), [What ChurchKit writes while it works](work-files.md).

<a id="creeds"></a>

### How does the flag about the creeds fit with a log of everything?

If the agent thinks that a sermon departs from the creeds, it tells one person, and writes it down nowhere. Everything else in ChurchKit is written down. And a helper that reads the transcript never talks to people.

**Proposed:** It stays the one thing that isn't written down. Only the agent does it, and a helper doesn't look for it.

On [What it never does, and what stays private](safe.md).

## A church's work

<a id="cut-yes"></a>

### Who says yes to a cut, and what do they see?

It's a yes to a decision, and not to something that people will see. A step with an `approval` line can do it, but the message has to show words, not times.

**Proposed:** The step `summary` or a step of its own finds the start and the end, and has the `approval` line. The message shows the words at each end.

On [Recordings and transcripts](recordings.md).

<a id="corrections"></a>

### How is one wrong word in a transcript corrected?

It's the most common correction, and today it means opening the file by hand. Now, no agent may change a record by editing its file.

**Proposed:** `churchkit transcript correct`, with the wrong word and the right one.

On [Recordings and transcripts](recordings.md).

<a id="transcriber-parts"></a>

### Which part of transcribing is the provider's, and which is ChurchKit's?

Most of what makes a transcript good isn't Whisper. It's what's done about Whisper's mistakes. If another transcriber takes its place, that shouldn't be lost.

**Proposed:** The provider only listens. ChurchKit does the seven steps around it, for every transcriber.

On [Recordings and transcripts](recordings.md).

<a id="clip-waits"></a>

### Does a clip wait for its sermon?

A clip can have its own yes while the pastor still says no to the sermon.

**Proposed:** Yes. A clip goes out only after its sermon has every yes that it needs.

On [Clips](clips.md).

<a id="read-again"></a>

### When is a service read again?

A step whose data is there is done. So a service that was read on Thursday would never be read again, even if it changed on Friday.

**Proposed:** Before the bulletin and the slides are made, and at each regular check until its day. Reading it costs little.

On [Services, songs, bulletins and slides](services.md).

<a id="look-file"></a>

### Which fields does `design.yaml` have?

It's the one file that a church writes and that has no schema yet.

**Proposed:** The same as today's `design.toml`. Its schema gets written when the look is reviewed.

On [The church's look](look.md).

<a id="design-yes"></a>

### Can one yes hold for every week?

A yes covers the version that someone saw. But a church where nobody has time each week approves one design, and code fills it in. Then nobody sees next week's picture.

**Proposed:** Yes, for a design. It's a yes to the design, and not to a picture. The step then has no `approval` line, and `flow show` says "one design, approved by John Carter".

On [The church's look](look.md).

<a id="when-shown"></a>

### Which sermons are on the website, and how much of each one?

The website is made from all sermons at once. When this Sunday's is published, everything else that changed goes along. If an old sermon has a new summary that waits for a yes, the page can't show it yet.

**Proposed:** Each sermon has `public`, and the step that publishes sets it. The page shows the last version of each field that has every yes it needs.

The transcript of a whole service has prayers for people by name in it. Today, that part is folded away, and still on the page. It would be better to leave it out completely.

On [Records, field by field](records.md), [What it never does, and what stays private](safe.md), [The website](website.md).

<a id="ai-line"></a>

### Who adds the line about AI?

YouTube asks whether a recording was made with AI, and today a line is added while posting. But the words that go out have to be the words that someone approved.

**Proposed:** `write-posts` adds it, so it's there when people see the words.

On [What it never does, and what stays private](safe.md).

<a id="gone-for-good"></a>

### How is something taken away for good?

A name that never should have been said, or someone in danger. Hiding the page isn't enough, and the history of a repository keeps everything.

**Proposed:** A skill that goes through every place, does what it can, and says what's left. It can't be one command, because a lot of it is at other companies.

On [What it never does, and what stays private](safe.md).

## Parts that nobody has gone over

These pages say how it is today. Each one needs a talk of its own.

<a id="website"></a>

### What's still missing about the website?

Its settings, its search, its look, and the pages inside a church's own website are written down as they are today. None of it has been reviewed.

On [The website](website.md).

<a id="services"></a>

### What's still missing about services, songs, bulletins and slides?

Eleven tools and three kinds of records are written down as they are today, and nobody has looked at how they fit with flows that go by data.

On [Services, songs, bulletins and slides](services.md).

<a id="look"></a>

### What's still missing about the look?

The design of pictures, slides, bulletins and clips is a large part of ChurchKit, with its own checks and its own approvals.

On [The church's look](look.md).

<a id="recordings"></a>

### What's still missing about recordings and clips?

Where details come from, cutting, clips, and hundreds of old sermons.

On [Clips](clips.md), [Recordings and transcripts](recordings.md).
