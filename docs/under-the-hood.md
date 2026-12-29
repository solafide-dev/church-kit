# Under the hood

What ChurchKit does, by its code: every concept, every command and every provider. These pages are for a technical reader who wants to know what
happens, and not how to use it. For that, begin with [How it fits together](how-it-works.md).

- **What a command prints on these pages was printed by that command,** in a made-up church, and a test runs it again. The folder is shown as
  `/home/you/church`, and `./churchkit` as `churchkit`.
- **The names of files, functions and options** are held to the code by the same test.
- **Each page has a table with three columns.** What the code makes sure of happens whatever an agent does. What the kit only asks of the agent is a sentence in a
  job, a message or a guide: an agent can ignore it. What nobody checks is just that.

## Concepts

- [A step's states and order](under-the-hood/a-steps-states.md): How the kit decides, for one record and one flow, what state each step is in. `flows.state` does it, and every command that shows or does something asks it.
- [A job for the agent, and how its answer is checked](under-the-hood/agent-jobs.md): What the kit writes when a step is the agent's, what it does with the answer, and what of the answer it never looks at.
- [Asking several ways](under-the-hood/asking-several-ways.md): One question to one person by email, chat or another way: one after the other, or all at the same time.
- [The checks](under-the-hood/checks.md): What is held to a rule, when, and what a broken rule stops.
- [Clips](under-the-hood/clips.md): A short piece of a sermon as a record of its own: how it is found, how its words get their times, and what happens when the sermon changes under it.
- [Pieces, tasks and tools as contracts](under-the-hood/contracts.md): The files that say what a sermon can have, which jobs there are, and who does each: what the code reads from them and holds everything to.
- [Cutting a sermon from a service](under-the-hood/cutting.md): How the start and stop are said, asked about and cut, and how the cut is made again.
- [A day for a post](under-the-hood/days.md): `goes_out` on a sermon or a clip holds its posts until a day, or an hour of it. `goes_to` says to which places it goes.
- [Cards and designs](under-the-hood/designs.md): How something in the church's look is made: by code from one approved design, or by the agent each week, and what each yes is a yes to.
- [What is done again when something changes](under-the-hood/done-again.md): When a title is corrected, whatever shows the old one is made again, and a yes to it stops counting. This page says exactly when, and when not.
- [What every command does](under-the-hood/every-command.md): What happens around each `churchkit` command, before and after its own work: the notices, the exit codes, and what goes to which stream.
- [Faults and reports](under-the-hood/faults-and-reports.md): What happens when the kit itself falls over, how that and other news reaches its makers, and how an answer comes back.
- [Work for the church as a whole](under-the-hood/for-the-church-as-a-whole.md): A flow that is about no record: a reminder, a check of something, a decision several people make together.
- [History and who gave what](under-the-hood/history-and-sources.md): How the kit knows whether a person, the agent or a tool gave each part of a record, and what follows from it.
- [How an agent comes to the kit](under-the-hood/how-an-agent-comes-to-the-kit.md): How a program that knows nothing of the kit finds its command, its instructions and its notices, and where it can miss each of them.
- [How work moves](under-the-hood/how-work-moves.md): What starts ChurchKit, what it does from `churchkit start` to a finished flow, where it stops, and who has to go on from there.
- [Keys and sign-ins](under-the-hood/keys-and-sign-ins.md): Where the kit looks for a key, how it is put on a request, and what keeps it out of the repository and out of a message.
- [Looking after flows](under-the-hood/looking-after-flows.md): What happens to records that are under way when a flow is changed, how a flow is found to be left over, and what putting it away does.
- [Make and send](under-the-hood/make-and-send.md): Two verbs that are kept apart: making reads the church's data and leaves files on this machine; sending takes them somewhere. Saving and posting are neither.
- [No answer](under-the-hood/no-answer.md): What comes when somebody who was asked says nothing: others, another way, and at last an admin. Never a yes.
- [A church's own types, tools and checks](under-the-hood/own-types-and-tools.md): What a church can add in `custom/`, and how the kit takes it in.
- [The owner and the admins](under-the-hood/owner-and-admins.md): The owner is whoever writes in the agent's own chat. An admin is somebody with a title. The kit keeps the two apart.
- [People, titles and roles](under-the-hood/people-titles-and-roles.md): Who somebody is, what they are in the church, and what they do on one day: three things, kept in three places.
- [Posting, and never twice](under-the-hood/posting.md): How a sermon or a clip gets to a place such as YouTube, what keeps it from going there twice, and where nothing does.
- [What is private and what is public](under-the-hood/private-and-public.md): Where each kind of thing is kept, who can read it there, and which looks are made before something leaves the machine.
- [Providers, ways in, and falling back](under-the-hood/providers.md): How the kit reaches an outside system, how a church chooses the way, and what happens when that way fails.
- [Records and files](under-the-hood/records-and-files.md): Where the kit keeps what it knows of a sermon, a song or a service, and which fact is in which file.
- [Reminders and schedules](under-the-hood/reminders-and-schedules.md): What the kit can do at a set time, which is nothing, and what the agent's own schedule has to do.
- [Saving, and GitHub's own runs](under-the-hood/saving.md): How the church's folder and its private repository are kept level, by three ways in, and what GitHub does by itself afterwards.
- [Songs, services and what is made of them](under-the-hood/songs-and-services.md): How an order of service is kept, where the words of its songs and readings come from, and what is made again when one changes.
- [Sound and video](under-the-hood/sound-and-video.md): What is made from a recording on this machine, by which program, and what is looked at in it.
- [Taking in a version](under-the-hood/taking-in-a-version.md): From a release of the kit to a church whose work follows it: which steps are code, which are the agent's, and what is recorded.
- [The flow file](under-the-hood/the-flow-file.md): A flow is one file, `flows/NAME.toml`. This page has every key it may hold, how the order is worked out, and what is refused.
- [The life of a question](under-the-hood/the-life-of-a-question.md): From the pause in a flow to the answer that passes it, or holds it.
- [Transcribing](under-the-hood/transcribing.md): How a recording becomes timed sentences, what is done about what the program hears wrongly, and what happens when it is done again.
- [Two at once, and one that dies](under-the-hood/two-at-once-and-dying.md): What happens when two commands run at the same time, on one machine or on two, and when one ends in the middle.
- [The sermon website, from the data to online](under-the-hood/website.md): What is on it, who makes it, how it gets to GitHub Pages, and how the kit finds out whether a page is live.
- [What a report leaves out](under-the-hood/what-a-report-leaves-out.md): How a text that anybody will read is searched for what is the church's: what is taken out, what stops it, what is asked, and what is missed.
- [What an agent writes down](under-the-hood/what-an-agent-writes-down.md): The files in which an agent leaves what the next one needs, and which of them any code reads.
- [What an update replaces](under-the-hood/what-an-update-replaces.md): Whose each file in a church's folder is, by the code that decides it, and what happens to a file that both have changed.
- [What the agent checks itself](under-the-hood/what-the-agent-checks-itself.md): A pause with `who = "agent"` asks nobody: the agent looks for itself, and says what it saw.
- [What was agreed to, and a change that waits](under-the-hood/what-was-agreed-to.md): From the first admin on, the kit works by the flows, settings and people that somebody said yes to, and not by what the files say now.
- [Who may ask for what](under-the-hood/who-may-ask-for-what.md): What the agent does with a request from somebody who is not the owner. The kit holds the rules, and the agent keeps them.

## Commands

- [`churchkit agree`](under-the-hood/commands/agree.md): What was changed that takes an admin's yes, and the yes or the no itself.
- [`churchkit answer`](under-the-hood/commands/answer.md): Writes down what somebody said at a pause, in their words, and passes the pause when that is enough.
- [`churchkit ask`](under-the-hood/commands/ask.md): Writes the agent the job of asking: whom, where they are reached, by which way, and the message.
- [`churchkit asked`](under-the-hood/commands/asked.md): Writes down that somebody was asked, or could not be reached, or was told that a question is stuck.
- [`churchkit build`](under-the-hood/commands/build.md): The name that `churchkit make website` had before version 0.8. It still works, and says so.
- [`churchkit check`](under-the-hood/commands/check.md): Looks through everything the church keeps, says what is wrong, and changes nothing.
- [`churchkit checks`](under-the-hood/commands/checks.md): Lists the rules that sermons are held to beside what the kit always checks, and whether each is on. It does not run them.
- [`churchkit clips`](under-the-hood/commands/clips.md): Lists the clips of one sermon, or all: where each is in it, where it was posted, and whether the sermon changed under it.
- [`churchkit design`](under-the-hood/commands/design.md): Begins, shows and records the church's yes to how the card, the slides, the bulletin and the clips look.
- [`churchkit do`](under-the-hood/commands/do.md): Does one step of one record: runs the program, writes the agent its job, or takes in the agent's answer or a person's file.
- [`churchkit edges`](under-the-hood/commands/edges.md): Hears the few seconds around a sermon's start and stop again, and prints each word with its second.
- [`churchkit fetch`](under-the-hood/commands/fetch.md): Installs the Python packages that only some jobs need, before the first of those jobs.
- [`churchkit find`](under-the-hood/commands/find.md): Lists the records of which one part was made by an older kit, by one tool, or by a person, an agent or a tool.
- [`churchkit flows`](under-the-hood/commands/flows.md): Lists the church's flows and whether each can run, writes their pages, and keeps, puts away or takes back one.
- [`churchkit go`](under-the-hood/commands/go.md): Does every step that is ready and that a program can do, on every record of every flow, until nothing is left for a program.
- [`churchkit join`](under-the-hood/commands/join.md): Puts records that are there already on a flow, beside any they are on.
- [`churchkit leave`](under-the-hood/commands/leave.md): Takes a record off a flow that it has not finished.
- [`churchkit make`](under-the-hood/commands/make.md): Makes something from the church's data on this machine: the whole website, or one thing of one sermon or service. It sends nothing.
- [`churchkit map`](under-the-hood/commands/map.md): Draws a picture: of all flows, of one, of where a record is in it, of a change to one, or of who is asked what.
- [`churchkit may`](under-the-hood/commands/may.md): Whether somebody may do a thing, by the church's table; with nobody named, who may.
- [`churchkit migrate`](under-the-hood/commands/migrate.md): Moves a church's files from the layout of an older kit to that of this one.
- [`churchkit next`](under-the-hood/commands/next.md): Says for each record on a flow what is ready, what waits and for what, with the command for each step that is ready.
- [`churchkit note`](under-the-hood/commands/note.md): Adds a remark to a record's history.
- [`churchkit pass`](under-the-hood/commands/pass.md): Writes down that a pause has happened: that somebody said yes, or that the agent looked and it is so.
- [`churchkit people`](under-the-hood/commands/people.md): Who is written down, what they are, how each is reached, and the first admin.
- [`churchkit pieces`](under-the-hood/commands/pieces.md): Lists every piece of data the kit knows, with what each one is; with `--schema`, its exact shape too.
- [`churchkit place`](under-the-hood/commands/place.md): Lists everything in the church's files that names a place it posts to.
- [`churchkit plan`](under-the-hood/commands/plan.md): Drafts a flow for sermons from what is wanted at the end.
- [`churchkit provider`](under-the-hood/commands/provider.md): Says everything about one outside system: what it offers, each way in with its set-up, and the settings in force. With `--check` it tries the way in.
- [`churchkit providers`](under-the-hood/commands/providers.md): Lists every outside system the kit knows, the way in that is in force for each, and which of the church's work goes through it. It asks nobody outside.
- [`churchkit pull`](under-the-hood/commands/pull.md): Brings in what somebody else, or another machine, saved to the church's repository, and keeps what was changed here and not saved.
- [`churchkit reference`](under-the-hood/commands/reference.md): Writes the guides that are read straight off the kit's own files, so that they say what those files say.
- [`churchkit remind`](under-the-hood/commands/remind.md): Writes a flow that reminds somebody each week, and says what the agent has to put on its own schedule.
- [`churchkit report`](under-the-hood/commands/report.md): Writes a report to the people who make ChurchKit, takes the church out of it, and tells the agent how to post it; the command itself posts nothing.
- [`churchkit requests`](under-the-hood/commands/requests.md): What the church's people may ask the agent for, and what the agent then does.
- [`churchkit run`](under-the-hood/commands/run.md): Begins a run of a flow that is about no record: a reminder, a check of something, a question to several people.
- [`churchkit save-order`](under-the-hood/commands/save-order.md): Keeps the order of one service under a name, for others to begin from.
- [`churchkit save`](under-the-hood/commands/save.md): Sends what changed in the church's folder to its private repository, as one saved change, outside any flow.
- [`churchkit send`](under-the-hood/commands/send.md): Puts something that was made where it is needed, now and outside any flow: the website in its public repository, or a file in a folder, in Drive or in an email.
- [`churchkit serving`](under-the-hood/commands/serving.md): Who does what at a service on one day: written down, or seen.
- [`churchkit set`](under-the-hood/commands/set.md): Writes a person's word for one piece of a record: a title, a passage, a day to go out.
- [`churchkit setup`](under-the-hood/commands/setup.md): `churchkit setup website` gives the sermon website a public repository of its own, a key for it, GitHub Pages and its address. Without `--yes` it only says what it would do.
- [`churchkit show`](under-the-hood/commands/show.md): Prints everything a record holds, who gave each part, where its steps stand, and its history.
- [`churchkit skills`](under-the-hood/commands/skills.md): Shows the skills in the church's folder, and links them where the agent's product looks for skills of its own.
- [`churchkit songs`](under-the-hood/commands/songs.md): The church's library of songs: lists it, finds a song, says which two may be one, and writes down what a person answers.
- [`churchkit start`](under-the-hood/commands/start.md): Begins a record on a flow: a sermon, or whatever the flow is for.
- [`churchkit tasks`](under-the-hood/commands/tasks.md): Lists every job the kit knows and the tools that do it, or says of one job what it needs and what it hands back.
- [`churchkit tell`](under-the-hood/commands/tell.md): Writes the agent the job of telling something: to the church in the way it chose, or to one person.
- [`churchkit tool`](under-the-hood/commands/tool.md): Says everything about one tool: its settings in force and where each comes from, its set-up, and what an agent is asked.
- [`churchkit tools`](under-the-hood/commands/tools.md): Lists every tool, the kit's and the church's, with who does its work and whether its set-up is done.
- [`churchkit transcripts`](under-the-hood/commands/transcripts.md): Finds transcripts that lack what was said or have lines nobody said, and transcribes a sermon again or takes such lines out.
- [`churchkit unset`](under-the-hood/commands/unset.md): Takes a piece off a record, with the note of who gave it, so that a tool can give it again.
- [`churchkit update`](under-the-hood/commands/update.md): Lays a newer version of the kit over the church's folder, as one commit here, and sends nothing.
- [`churchkit use`](under-the-hood/commands/use.md): Runs one tool on one record, outside any flow.
- [`churchkit version`](under-the-hood/commands/version.md): Says which kit is here, what the church has not taken in yet, and which decisions nobody has marked as read; `--read` records that all of it is done.
- [`churchkit who`](under-the-hood/commands/who.md): Who has to say yes before something goes on, in sentences that can be sent.

## Providers

- [The provider agent](under-the-hood/providers/agent.md): The church's own agent as the one who answers thinking steps: the default for the service `answering`.
- [The provider chat](under-the-hood/providers/chat.md): The conversation between the agent and the church's owner: how the church is told and asked when it chose nothing else.
- [The provider church-website](under-the-hood/providers/church-website.md): Has the church's main website built again when the sermon pages inside it are new. It changes no page there.
- [The provider churchtrac](under-the-hood/providers/churchtrac.md): Reads an order of service and songs from ChurchTrac, in the agent's browser. There is no program: ChurchTrac offers none a way in.
- [The provider drive](under-the-hood/providers/drive.md): Takes the newest recording from a folder in Google Drive, moves it when the sermon is done, and takes files that were made.
- [The provider email](under-the-hood/providers/email.md): Telling, asking and sending files by the agent's own mailbox. The kit sends no email and reads none.
- [The provider facebook](under-the-hood/providers/facebook.md): Puts a sermon's video, a clip or a story on the church's Page: by a program with a token, or by the agent.
- [The provider folder](under-the-hood/providers/folder.md): Copies what was made into a folder that this machine can open: a disk, the church's network, or one that a program keeps level with a drive.
- [The provider gemini](under-the-hood/providers/gemini.md): Google's model, asked by the kit in the agent's place for a thinking step.
- [The provider github-pages](under-the-hood/providers/github-pages.md): Puts the finished website in the public repository that GitHub serves it from.
- [The provider github](under-the-hood/providers/github.md): The church's private repository: sending what changed, and bringing in what others saved.
- [The provider muse-network](under-the-hood/providers/muse-network.md): Tells and asks one person through their own Muse, where the church's agent is Muse too.
- [The provider podcast](under-the-hood/providers/podcast.md): Reads a podcast's public feed: the list of episodes, and an episode's sound. It cannot post.
- [The provider spotify](under-the-hood/providers/spotify.md): Posts a sermon as an episode at Spotify for Creators, in the agent's browser. There is no other way in.
- [The provider youtube](under-the-hood/providers/youtube.md): Posts sermons and clips by the agent, and reads a channel or a playlist by a program.
