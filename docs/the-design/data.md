# What ChurchKit keeps

Everything in ChurchKit happens to data. A flow works on a sermon, a tool reads one field and writes another, and a person says yes to what a step made, in the version that they saw. This page explains how that data is put together. The exact fields are in [Records, field by field](records.md).

**Decided on this page:**

- Tools don't hand anything to each other. One saves a field, and the next one finds it there.
- Every name says first what kind of thing it is: `sermon.passage`, `role.elder`.
- The church has one record of its own, next to its settings. In a flow, both begin with `church.`
- A post is named by its provider and its tool: `sermon.posts.youtube.post-video.link`.
- A yes is kept with the field, for exactly the version that someone saw.
- What a person gave beats what a tool made.
- Every kind of data has a JSON Schema, and everything that's written is checked against it.
- **Agents have commands to see and to change everything that's configured:** each flow, setting, provider and person. A change is checked before it's saved. No agent has to write one into a file.
- The church's repository is private, and its people are kept there too.
- A church can add kinds and fields of its own.
- A sermon needs only an id and a date. It begins with whatever is known first.
- The id of a sermon is a UUID. It isn't made from the date or the title, because both can change.
- If something changes while a flow is running, only what shows it is made again. Each tool says which changes matter to it.

Everything else here is [a proposal](the-whole-picture.md#how-to-read-the-design).

## Records and fields

A **record** is one sermon, one service, one song, one clip or one person. A **field** is one thing on it, like its title or its Sermon Title Card.

```mermaid
flowchart TD
  rec["<b>Record</b><br>sermon/6f1c2a9e-…"]
  t["<b>Field</b><br>sermon.title"]
  p["<b>Field</b><br>sermon.title_card"]
  s["<b>Field</b><br>sermon.summary"]
  f["what it says<br>which version it is<br>who or what made it, and from what<br>who said yes to it"]

  rec --> t
  rec --> p
  rec --> s
  p --> f
```

There are six kinds of record:

| Kind | What it is | Told apart by |
| --- | --- | --- |
| `sermon` | One sermon that was preached, or is going to be | Its date and its title |
| `service` | One service, with its order | Its date and its name |
| `song` | One song in the church's library | Its title, and where it was read from |
| `clip` | One short part of a sermon | Its sermon and its title |
| `person` | Someone at the church | Their name |
| `church` | The church as a whole. There's only one | |

A church can add [kinds of its own](#a-churchs-own-kinds-and-fields).

## Names

Every name says what kind of thing it is, and then which one. So a name in a flow can't be taken for something else.

| Written like this | It means | Example |
| --- | --- | --- |
| kind`.`field | A field, on the record that's being worked on | `sermon.passage` |
| kind`/`id | One certain record | `sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6`, or [something shorter](#the-id-of-a-record) in a command |
| `role.` | Everyone with that role | `role.elder` |
| `person.` | One person | `person.john-carter` |
| `step.` | A step of the same flow | `step.level` |
| provider`.`tool | Who does it, and what | `whisper.transcribe` |

**`church.` stands for two files.** `church.name` is in [the church's settings](church-files.md#the-churchs-settings), which the church writes. `church.sermon_website` is in [its record](records.md#the-church-as-a-record), which ChurchKit writes. A change to the settings takes a yes, and the record changes each time something is made. No field is in both, so a name can only mean one thing.

**A name can go deeper.** If a field has fields of its own, another dot follows: `sermon.posts.main-channel.post-video.link` is the link of the video on the main channel.

**A name can follow a link.** A clip knows its sermon, so `clip.sermon.transcript` is the transcript of the sermon that the clip comes from. A sermon knows its service the same way.

> **Open:** [How does one record point to another?](open-questions.md#links)

### The id of a record

Every sermon, service, song and clip gets a **UUID** when it begins, like `6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6`. So does a record of a church's own kind. It never changes, and it says nothing about the record. A sermon can get another title or be moved to another day, and its files, the log and every link to it still fit.

**What a flow names has a readable id instead:** a person like `person.john-carter`, or a provider like `main-channel`.

Nobody has to type a UUID. In a command, any of these will do:

| Written like this | It means |
| --- | --- |
| `sermon/2026-03-08` | The sermon of that day |
| `sermon/6f1c` | The one whose id begins like that. It takes at least 4 characters |
| `"sermon/The Good Shepherd"` | The one with that title |
| `sermon/latest` | The newest sermon whose day isn't in the future, without an empty one [whose flow was stopped](flows.md#which-record-it-works-on) |
| `sermon/today` | The one whose `date` is today, by the church's time zone |
| `sermon/next-sunday` | The one of the first Sunday after today. It works for every weekday |
| `sermon/last-sunday` | The one of the last Sunday before today. It works for every weekday |
| `new` | Only for `churchkit flow start`: [a sermon that isn't here yet](flows.md#which-record-it-works-on) |

**The shorter forms are for people.** An agent that has looked a record up uses its id, because two sermons can be on one day. It's the same in a skill and in any file: they never name a sermon by its date.

If several fit, ChurchKit lists them and does nothing. Wherever it prints an id, the date and the title are next to it. In a file, it's always the whole id.

**The address of a sermon's page is something else.** That's [`sermon.page`](records.md#sermon). It's made once, from the date and the title, so that people can read it.

An id from before 0.12 stays the way it is. ChurchKit never reads anything out of an id, so the two kinds can be next to each other.

**To look through the records,** there's `churchkit record find`. It takes words and fields, like `churchkit record find sermon --passage Romans`, and prints the id of each one.

## Where each field is kept

Every field has one place. [Records, field by field](records.md) says which one it is for each of them.

| Place | What's there | Example |
| --- | --- | --- |
| In the record | Short things | `sermon.title`, in `data/sermons/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6.json` |
| In a file of its own | Long things and pictures, next to the record | `sermon.transcript`, in `data/transcripts/` |
| Only on this computer | Big files, or things that can be made again | `sermon.video`, in `work/sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6/` |

**What's only on this computer is made when something needs it.** A new computer doesn't download last year's recordings. If a step needs one that isn't there, ChurchKit gets it from where it came from, or from wherever the sermon is posted, with any provider that has `ingest-recording`. It asks nobody.

## What a field remembers

Next to its value, each field keeps where it came from. They're all under [`sources`](records.md#where-a-field-came-from). This is what `sermon.title_card` remembers:

```json as=sermon.sources.title_card
{
  "version": 2,
  "by": "agent",
  "tool": "churchkit.make-title-card",
  "churchkit": "0.12.0",
  "at": "2026-03-08T21:58:40Z",
  "made_from": { "sermon.title": 1, "sermon.passage": 1, "sermon.speaker": 1 },
  "source_files": ["data/versions/sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6/title_card/2/card.typ"],
  "approval": {
    "state": "yes",
    "by": ["person.john-carter"],
    "version": 2,
    "at": "2026-03-08T22:05:12Z",
    "question": "a3e1"
  }
}
```

- **Its version.** It goes up by one each time the field changes.
- **Who or what made it:** a person, the agent, a helper, or a tool. `hand` means that someone changed the file, and ChurchKit doesn't know who.
- **What it was made from.** That's how ChurchKit knows [what's out of date](#whats-out-of-date).
- **What it was drawn from,** if it has a design, and **what people wanted different** since the last yes. [Approvals](approvals.md#when-someone-wants-it-different) shows how that's used.
- **Where its yes stands,** if its step has an `approval` line. That's there from the moment the field is saved, so there's never a time when it looks as if nobody had to be asked. `yes` counts for that version and no other. `asked`, `change` and `canceled` mean that nothing can send it. `canceled` can be there without an `approval` line, too: it's [where a no is kept](approvals.md#where-a-no-is-kept).

The title and the words of each post have a line of their own, like `posts.main-channel.post-video.words`. So one post can have its yes while another one is done over, and saving a link changes neither. Each copy in `sermon.media` has its own line, too.

Old versions of words and pictures are kept in `data/versions/`, so that people can see what was approved. So is what each one was drawn from, because the next version goes on from that. Of a recording or a video, only its fingerprint is kept: a short mark that changes if anything in the file does.

> **Open:** [Where are old versions kept, and for how long?](open-questions.md#versions)

## When a field is there

Steps wait until a field is there, so it has to be clear what that means. **A field is there if all of this is true:**

1. It's filled in, and it fits its schema.
2. If its step has an `approval` line, it has every yes that it needs.
3. It isn't out of date. While it's being made again, the steps that need it wait, and so does whatever has it in the outbox. Nothing goes out half old.
4. If its file is only on this computer, the file is here. For a recording, it's enough that ChurchKit knows where to get it. It's downloaded when a step needs the file.

If a tool looked for something and it wasn't there, the field stays empty and remembers that. It isn't looked for again until what it would be made from changes.

## The rules for every field

1. **What a person gave stays.** No tool replaces it. If a tool finds something different, ChurchKit says so and leaves it. The one exception is a tool that's there to change a field, like `cut-recording`. It can do that with a recording that a person gave, and the recording still counts as theirs.
2. **What a tool only may find fills an empty field.** Three steps could each find the passage. The first one that does fills it in. Another one never replaces that, and ChurchKit points out the difference. Only the tool that filled it in before can change it.
3. **"Not there" is an answer.** If a tool looks for the passage and nobody named one, it says so. Nothing is ever guessed.
4. **Everything that's written is checked.** Each field has a [schema](#the-schemas) that says what can be written in it. A result that doesn't fit isn't saved.
5. **Only ChurchKit writes:** a command, or a worker when it's finished, and only one of them at a time. Tools and agents hand in results, and ChurchKit saves them.
6. **A field is saved before the step that made it is marked as done.** If the computer stops in between, the field is there, and the step isn't done twice.
7. **Once a post is up, only `change-post` changes its words here.** A person picks that, or a flow has it as a step. It brings the new ones along, and they're in the record once the change is up. Otherwise, the record would say something else than the website.

### When a tool finds something that a person already gave

This is how it works today.

| What's there | What the tool brings | What happens |
| --- | --- | --- |
| Nothing | Something | It's saved |
| Made by this tool before | Something new | The new one is saved, as the next version |
| Made by another tool | Something the tool always makes | The flow doesn't start: [two steps can't make the same field](flows.md#checked-before-it-starts) |
| Made by another tool | Something it only may find | What's there stays |
| Given by a person | The same thing | Nothing |
| Given by a person | Something different | The person's stays. The difference is shown the next time someone looks at the record |

To take a person's word off again, there's `churchkit record unset`. After that, the tool's result counts.

## What's out of date

A result is out of date if something it was made from has changed since. The tool's contract says which changes count, in `remade_with`. The list is short on purpose: `write-posts` can use the whole transcript, but one corrected word in it is no reason to write every post again.

A change can come in three ways while a flow is running:

- **Someone tells the agent,** in its chat, by email or over Muse Network. The agent [shows what would change](approvals.md#what-comes-in-without-being-asked), and changes it after the yes.
- **It's in the answer to a question.** Someone is shown the Sermon Title Card and writes "The passage is wrong, it's John 10:1-21." The agent corrects the passage, and the card is made again because it shows the passage.
- **It changed at its source,** like the order of service in the church's planning program, when a flow reads it again.

| What changed | What's made again | What isn't |
| --- | --- | --- |
| The title | The Sermon Title Card and the video with it, the words for posts, the page on the website | The transcript, the summary |
| The passage or the preacher | The Sermon Title Card and the video with it, if the card shows it. The words for posts, the page on the website | The transcript. The summary, but the agent looks whether it names the preacher |
| One word in the transcript | The subtitles, the page on the website | The summary, and where the sermon starts and ends: `find-sermon` isn't done again |
| The recording: a new one | Everything but the Sermon Title Card | The Sermon Title Card |
| The recording: it was cut | The evened-out sound, the video, the subtitles, the page on the website | The transcript and the summary. The times in the transcript are moved |
| The summary | The words for posts, the page on the website | The Sermon Title Card |
| A field of another record that a contract names, like the sermon's title for a clip | The clip, and its words | |

- **If the preacher is corrected, the agent looks at the summary, too,** like with [a misheard name](agent.md#when-something-looks-wrong). Some churches have the preacher named in it, and nobody writes it again for that. If the old name is there, the agent corrects it with `churchkit record set` and `--from agent`. That's part of the change that it shows first. The summary needs its yes again if its step has an `approval` line, and the words for posts are written from the corrected one.
- **What a step changes itself never makes its own work out of date.** `cut-recording` moves the start and the end of the sermon while it's cutting. It isn't done again because of that. If a person moves them later, it is.
- **A post is never sent again by itself.** ChurchKit says that it shows the old version, and how to change it. The website isn't a post: it's [sent again by itself](outbox.md#when-its-late-and-when-its-there-already).
- **What a person gave is never made again.** If it may no longer fit, ChurchKit says so.
- **It only happens while a flow is running, or while something of it is still in the outbox,** or a clip that has its yes [still waits to go out](clips.md#when-the-sermon-changes). [Flows](flows.md#when-a-flow-is-finished) explains what happens after that.

## A church's own kinds and fields

A church can keep track of other things, like retreats or classes. A kind is one file, `custom/kinds/retreat.yaml`:

```yaml as=own-kind
name: retreat
title: Retreat
about: A weekend away.
fields:
  title:
    $ref: sermon.schema.json#/properties/title
    description: What it's called.
  date:
    $ref: common.schema.json#/$defs/date
    description: The first day.
  camp:
    type: string
    maxLength: 200
    description: Where it is.
needs: [title, date]
told_apart_by: [date, title]
```

After that, it works like the others: `works_on: retreat` in a flow, `retreat.camp` as a name, `churchkit record new retreat` as a command, and `change-retreat` as [a permission](people.md#permissions). Approvals and the log work too. A tool that works on any kind of record, like `notify` or `put-file`, works on this one, as long as it has the fields that the tool needs. To post about a retreat, the kind borrows `posts`, `title_card` and `goes_out` from a sermon. The website doesn't show it. If such a record has a date and a flow works on its kind, ChurchKit says when [a task for it is missing on the schedule](agent.md#what-should-be-on-it).

**Where records are kept can be set.** For people, it's `kept` in [`config/people.yaml`](church-files.md#roles), for services and songs `kept` in [the church's settings](church-files.md#the-churchs-settings), and a kind of the church's own says it itself. If such records stay on this computer, like the names of visitors, they're in `private/`, together with their runs, their questions and what they have in the outbox. That folder is never saved to the repository, and never cleaned up, because there's no other copy.

> **Open:** [What does the log say about records that stay on the church's computer?](open-questions.md#log-of-kept-here)

A church can also add **one more field** to a kind that ChurchKit has:

```yaml as=own-field
name: handout
title: Handout
about: The page that people got on Sunday.
kind: sermon
shape:
  $ref: common.schema.json#/$defs/address
  description: Its address.
```

In a flow, it's `sermon.own.handout`. The website and the bulletin can show it.

> **Open:** [What is a field of the church's own called?](open-questions.md#own-kinds)

## Where everything is

A church has one folder. All of this is in it.

| Folder | What's in it | Saved to the church's repository |
| --- | --- | --- |
| `data/` | Records, runs, questions, the outbox, how each provider is doing, the log | Yes |
| `flows/` | The church's flows | Yes |
| `config/` | The church's settings, its roles, and each provider it has set up | Yes |
| `custom/` | What the church has built: kinds, fields, rules, providers, skills | Yes |
| `resources/` | The agent's notes for each provider, and files that a provider's settings point to | Yes |
| `design/` | [The church's look](look.md), with its logo and its fonts | Yes |
| `agent/` | What the agent writes down about this church | Yes |
| `work/` | Recordings, videos, workers' folders, agent tasks | No. It stays on the computer |
| `private/` | Records that the church keeps only here | No, never |
| `.env` | Keys, and nothing else | No, never |
| Files that ChurchKit doesn't know | The church's own, like a workflow in `.github/` | Yes |
| Everything else | ChurchKit itself. [An update](setup.md#new-versions) replaces it | Yes, together with the data, when it's updated |

[All of the files](lists.md#files) are in the lists. One is outside the folder: [which church folders are in use on this computer](work-files.md#this-computer). A copy of a church's folder isn't on that list, and never sends anything.

**The name of a file and the name in it are the same.** `config/providers/main-channel.yaml` has the `id` `main-channel`, and `custom/kinds/retreat.yaml` the `name` `retreat`. If they differ, the file isn't used, and ChurchKit says so.

**The repository has to be private,** because the records say how people are reached. ChurchKit looks before it saves the first person, and each time after that. It opens the repository's address without a key, the way a stranger would. If it sees something, the repository is public. "Not found" means that it's private, but a name with a typo gives the same answer, so it only counts after a save to it has worked. If the repository is public, or ChurchKit can't tell, it doesn't save, and says why.

> **Open:** [What is `agent/` for now that there's a log?](open-questions.md#agent-notes)

### When it's saved to the repository

ChurchKit saves right after each thing that it sends, when a flow is over, when the agent has waited and there's nothing new, and when someone asks. If saving takes the agent, it's one task at the end and not one after each thing. Everything in the table that says yes goes along, and nothing else.

1. **It checks what changed.** If a file has a key or a password in it, it isn't saved, and ChurchKit says which file. The others are saved. Names and addresses keep nothing back, because the repository is private. [What's private](safe.md#what-counts-as-private) has the list.
2. **It leaves out what's too big.** A recording is never saved, and neither is any other file over 10 MB. Once it's in the history of a repository, it's there for good.
3. **It brings in what others saved,** like a person on GitHub. In every file in `data/`, each item of a list has a line of its own, so two changes seldom meet. If the same line was changed in two places, nothing is lost. The agent gets a task that shows both.
4. **It saves, and looks whether everything arrived.** If that doesn't work, it's tried again at [the agent's next look](agent.md#the-schedule), a few times a day, and with the next thing that's saved. If the agent can't put it right, or it hasn't worked for a day, [the admins hear about it](lists.md#trouble).

> **Open:** [What stops a save, and what doesn't?](open-questions.md#saving)

**A recording is only on the computer it's on.** Saving doesn't protect it. If the church doesn't want to lose one, it keeps a copy somewhere else.

## The schemas

What's configured is in YAML, with comments. What ChurchKit writes is in JSON. Every kind of file that ChurchKit reads or writes has a **JSON Schema**, no matter if the file is YAML or JSON. It says which fields there are, what each one is for, and exactly what can be written in it. They're in `spec/schemas/`, and the tables in the section "Every detail" are made from them.

The same schemas check everything that's written: by a tool, by the agent, or by a person who opened a file by hand.

A schema can't know whether `role.eldar` is a role that this church has. So a second check looks up each name and says what doesn't exist.

**Not every mistake holds something back.** A field that doesn't fit its schema isn't saved. A topic that isn't on the list, or a passage from a book that isn't one of the 66, is only pointed out, because it may be right.

**If the data is newer than ChurchKit,** it writes nothing and says to update.

**YAML is read strictly.** `10:30` is a time and not a number, and only `true` and `false` are true and false. The word `yes` is just a word.

## When a file was changed by hand

People and agents can open these files. ChurchKit finds out in two ways:

- **`churchkit check`** reads everything, says what's wrong and in which file, and changes nothing. It also runs before each save.
- **A file that's broken only stops what needs it.** One sermon with a missing comma doesn't stop the others. Until it's fixed, the website shows that sermon's last version that could be read.

**A flow, a setting or a person** that was changed by hand doesn't count until [someone who may](people.md#permissions) has said yes to the change. Until then, [the version that was agreed to](people.md#how-a-change-waits-for-its-yes) is used. Something new isn't used at all until then. In `custom/`, it's the same for a skill, a rule, and a provider that sends something. Everything else there sends nothing, and needs no yes.

**A field of a record** that was changed by hand is the next version of that field, and nobody's word: ChurchKit can't tell who did it. If its step has an `approval` line, it needs that yes. ChurchKit says so the next time anything runs. A person's word comes in with `churchkit record set`.

> **Open:** [Whose word is it if someone changes a record in its file?](open-questions.md#typed-by-hand)

**The log and the approvals** can't be changed by hand. ChurchKit notices, because each line of the log has a mark of the one before it.
