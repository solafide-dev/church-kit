# What ChurchKit keeps

Everything in ChurchKit happens to data. A flow works on a sermon, a tool reads one field and writes another, and a person says yes to one version of one field. This page explains how that data is put together. The exact fields are in [Records, field by field](records.md).

## Records and fields

A **record** is one sermon, one service, one song, one clip or one person. A **field** is one thing on it, like its title or its picture.

```mermaid
flowchart TD
  rec["<b>Record</b><br>sermon/2026-03-08-the-good-shepherd"]
  t["<b>Field</b><br>sermon.title"]
  p["<b>Field</b><br>sermon.picture"]
  s["<b>Field</b><br>sermon.summary"]
  f["what it says<br>which version it is<br>who or what made it, and from what<br>who said yes to it"]

  rec --> t
  rec --> p
  rec --> s
  p --> f
```

There are seven kinds of record:

| Kind | What it is | Told apart by |
| --- | --- | --- |
| `sermon` | One sermon that was preached, or is going to be | Its date and its title |
| `service` | One service, with its order | Its date and its name |
| `saved-order` | An order of service that others are begun from | Its name |
| `song` | One song in the church's library | Its title, and where it was read from |
| `clip` | One short part of a sermon | Its sermon and a number |
| `person` | Someone at the church | Their name |
| `church` | The church as a whole. There's only one | |

A church can add [kinds of its own](#a-churchs-own-kinds-of-records).

## Names

Every name says what kind of thing it is, and then which one. So a name in a flow can't be taken for something else.

| Written like this | It means | Example |
| --- | --- | --- |
| kind`.`field | A field, on the record that's being worked on | `sermon.passage` |
| kind`/`id | One certain record | `sermon/2026-03-08-the-good-shepherd` |
| `title.` | Everyone with that title | `title.elder` |
| `role.` | Whoever does that on the day | `role.preacher` |
| `person.` | One person | `person.john-carter` |
| `step.` | A step of the same flow | `step.level` |
| provider`.`tool | Who does it, and what | `whisper.transcribe` |

**A name can go deeper.** If a field has fields of its own, another dot follows: `sermon.posts.main-channel.post-video.link` is the link of the video on the main channel.

**A name can follow a link.** A clip knows its sermon, so `clip.sermon.transcript` is the transcript of the sermon that the clip comes from. A sermon knows its service the same way.

> **Open:** [How does one record point to another?](open-questions.md#links)

### The id of a record

An id is made when a record begins: `2026-03-08-the-good-shepherd`. **It never changes after that,** even if the title does, because files, the log and links are named after it. If a sermon begins without a title, its id is `2026-03-08-sermon`.

> **Open:** [What is a sermon called before it has a title?](open-questions.md#ids)

In a command, part of an id is enough if only one record has it, and `latest` is the newest one. If several fit, ChurchKit lists them and does nothing.

> **Open:** [How does someone look through the records?](open-questions.md#search)

## Where each field is kept

Every field has one place. [Records, field by field](records.md) says which one it is for each of them.

| Place | What's there | Example |
| --- | --- | --- |
| In the record | Short things | `sermon.title`, in `data/sermons/2026-03-08-the-good-shepherd.json` |
| In a file of its own | Long things and pictures, next to the record | `sermon.transcript`, in `data/transcripts/` |
| Only on this computer | Big files, or things that can be made again | `sermon.video`, in `work/sermon/2026-03-08-the-good-shepherd/` |

Tools don't hand anything to each other. One saves the transcript with the sermon, and the next one finds it there.

**What's only on this computer is made when something needs it.** A new computer doesn't download last year's recordings. If a step needs one that isn't there, the step that gets it runs again.

## What a field remembers

Next to its value, each field keeps where it came from:

```json as=sermon.sources.summary
{
  "version": 2,
  "by": "agent",
  "tool": "churchkit.write-summary",
  "churchkit": "0.12.0",
  "at": "2026-03-08T17:52:00Z",
  "made_from": { "sermon.transcript": 1 },
  "approval": { "by": ["person.ada-vale"], "version": 2, "at": "2026-03-08T18:05:12Z", "question": "91c0" }
}
```

- **Its version.** It goes up by one each time the field changes.
- **Who or what made it:** a person, the agent, a helper, or a tool.
- **What it was made from,** and which version of each. That's how ChurchKit knows [what's out of date](#whats-out-of-date).
- **Its yes,** if anyone was asked. It counts for that version and no other.

Old versions of words and pictures are kept, so that people can see what was approved. Of a recording or a video, only its fingerprint is kept: a short mark that changes if anything in the file does.

> **Open:** [Where are old versions kept, and for how long?](open-questions.md#versions)

## The rules for every field

1. **What a person gave stays.** No tool replaces it. If a tool finds something different, ChurchKit says so and leaves it. The one exception is a tool that's there to change a field, like `cut-recording`. It can do that with a recording that a person gave, and the recording still counts as theirs.
2. **"Not there" is an answer.** If a tool looks for the passage and nobody named one, it says so. The field stays empty, and nobody looks again until the transcript changes. Nothing is ever guessed.
3. **Everything that's written is checked.** Each field has a [schema](#the-schemas) that says what can be written in it. A result that doesn't fit isn't saved.
4. **Only one thing writes:** the ChurchKit command that's running. Tools and agents hand in results, and the command saves them.
5. **A field is saved before the step that made it is marked as done.** If the computer stops in between, the field is there, and the step isn't done twice.

### When a tool finds something that a person already gave

| What's there | What the tool brings | What happens |
| --- | --- | --- |
| Nothing | Something | It's saved |
| Made by a tool, the agent or a helper | Something new | The new one is saved, as the next version |
| Given by a person | The same thing | Nothing |
| Given by a person | Something different | The person's stays. The difference is shown the next time someone looks at the record |

To take a person's word off again, there's `churchkit unset`. After that, the tool's result counts.

## What's out of date

A result is out of date if something it was made from has changed since. The tool's contract says which changes count, in `remade_with`. The list is short on purpose: the transcriber gets the title as a hint, but a corrected title is no reason to transcribe an hour of sound again.

| What changed | What's made again | What isn't |
| --- | --- | --- |
| The title | The picture, the words for posts, the video | The transcript, the summary |
| One word in the transcript | The subtitles | The summary |
| The recording | Everything | |
| The summary | The words for posts, the page on the website | The picture |

- **A post is never sent again by itself.** ChurchKit says that it shows the old version, and how to change it.
- **What a person gave is never made again.** If it may no longer fit, ChurchKit says so.
- **It only happens while a flow is running.** [Flows](flows.md#when-a-flow-is-finished) explains what happens after that.

> **Open:** [What is made again when something changes?](open-questions.md#out-of-date)

## A church's own kinds of records

A church can keep track of other things, like retreats or classes. A kind is one file:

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

After that, it works like the others: `works_on: retreat` in a flow, `retreat.camp` as a name, `churchkit new retreat` as a command. Approvals and the log work too. The website doesn't show it.

> **Open:** [Can a church add its own fields to a sermon?](open-questions.md#own-kinds)

## Where everything is

A church has one folder. All of this is in it.

| Folder | What's in it | Saved to the church's repository |
| --- | --- | --- |
| `data/` | Records, runs, questions, the outbox, how each provider is doing, the log | Yes |
| `flows/` | The church's flows | Yes |
| `config/` | The church's settings, its titles, and each provider it has set up | Yes |
| `custom/` | What the church has built: kinds, rules, providers, skills | Yes |
| `resources/` | The agent's notes for each provider, and files that a provider keeps | Yes |
| `design/`, `branding/` | [The church's look](look.md), and its logo and fonts | Yes |
| `agent/` | What the agent writes down about this church | Yes |
| `work/` | Recordings, videos, workers' folders, agent tasks | No. It stays on the computer |
| `.env` | Keys, and nothing else | No, never |
| Everything else | ChurchKit itself. An update replaces it | It's there, but it isn't the church's |

[All of the files](lists.md#files) are in the lists.

**The repository has to be private,** because the records say how people are reached. ChurchKit asks GitHub before it saves the first person, and each time after that. If the repository is public, or ChurchKit can't tell, it doesn't save, and says why.

> **Open:** [What is `agent/` for now that there's a log?](open-questions.md#agent-notes)

### When it's saved to the repository

ChurchKit saves right after each thing that it sends, whenever a flow stops, and when someone asks. Everything in the table that says yes goes along, and nothing else.

1. **It checks what changed.** If a file has a key, a password, an email address or a phone number where none belongs, it isn't saved, and ChurchKit says which file. [What's private](safe.md#what-counts-as-private) has the list.
2. **It brings in what others saved.** If the same line was changed in two places, nothing is lost. The agent gets a task that shows both.
3. **It saves.** If that doesn't work, it's tried again at the next regular check. If it hasn't worked for a day, the admin hears about it.

> **Open:** [What stops a save, and what doesn't?](open-questions.md#saving)

**A recording is only on the computer it's on.** Saving doesn't protect it. If the church doesn't want to lose one, it keeps a copy somewhere else.

## The schemas

Every kind of file that ChurchKit reads or writes has a **JSON Schema**, no matter if the file is YAML or JSON. It says which fields there are, what each one is for, and exactly what can be written in it. They're in `spec/schemas/`, and the tables in the section "Every detail" are made from them.

The same schemas check everything that's written: by a tool, by the agent, or by a person who opened a file by hand.

A schema can't know whether `title.eldar` is anybody's title. So a second check looks up each name and says what doesn't exist.

**YAML is read strictly.** `10:30` is a time and not a number, and only `true` and `false` are true and false. The word `yes` is just a word.

> **Open:** [Which files are YAML, and which are JSON?](open-questions.md#file-format)

## When a file was changed by hand

People and agents can open these files. ChurchKit finds out in two ways:

- **`churchkit check`** reads everything, says what's wrong and in which file, and changes nothing. It also runs before each save.
- **A file that's broken only stops what needs it.** One sermon with a missing comma doesn't stop the others.

A flow, a setting or a person that was changed by hand doesn't count until [someone who may](people.md#who-may-do-what) has said yes to the change. Until then, the old version is used. The log and the approvals can't be changed by hand. ChurchKit notices, because each line of the log has a mark of the one before it.
