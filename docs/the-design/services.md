# Services, songs, bulletins and slides

> **In development.** This isn't the core. It's gone over when its turn comes, and until then, this page says what it's for. It comes from how it is today. These parts of it are new or were changed, so don't take them for how the program works now: a service that's read again goes line by line, the agent asks which Bible to use if nobody has said, and nothing is set here about the form of the slides. What's only an idea is in [a list at the end](#ideas-for-later), also where today's program does it already.
>
> **Open:** [What's still missing about services, songs, bulletins and slides?](open-questions.md#services)

## The order of service

A service is a record. Its lines are what happens, in order. [Every field](records.md#order-of-service) is in the details.

**It comes from the church's planning program,** like ChurchTrac, with the tool `read-service`.

- **A service can be without a sermon.**
- **A sermon and a service belong together by their day.**
- **A line's label is the church's own words, exactly.** Its kind is only given if it's clear.
- **What isn't there is left out.** The words of a song, a prayer or a creed are never written from memory.
- **Words that are found stand next to the lines, and not in them.** So the order stays as the church wrote it. Words that a line has of its own always win. The one exception is [a protected translation](safe.md#bible-texts-and-songs) that the church has no right to use. Its words are left out, and the reference stays.
- **What's missing is told** to whoever approves the bulletin or the slides: a song with no words, a sermon with no title. It doesn't stop anything.

### Reading it again

Plans change until Sunday. A service that was read from a planning program is read again before the bulletin is made. ChurchKit knows it by its number there, even if its name changed.

**It goes line by line.** ChurchKit keeps a mark of each line as it was there the last time. A line that changed there is taken. A line that a person corrected here stays, and ChurchKit says what's different. If a line is gone there, it's gone here, unless a person corrected it.

To correct one line, someone tells the agent, and it uses `churchkit record set` with the number of the line: `lines.4.title`. A larger change belongs in the planning program.

> **Open:** [When is a service read again?](open-questions.md#read-again)

### Who serves

`service.serving` says who does what on that day, like Mia Lund for the slides. It's read from the planning program, or the agent writes it down with `churchkit service set-serving`. The bulletin can print it.

**Reminding everyone who serves is up to the church's own flow or its agent.** It's no feature of ChurchKit. A flow can tell [a role or a person](people.md#roles) something.

## Bible readings

`add-readings` fills in the words from a translation that's on this computer. The church says which one. If nobody has said, the agent asks. [Which ones may be used](safe.md#bible-texts-and-songs) is the same everywhere.

A reference can have parts, like `Romans 8:1; 5:8`. If a verse isn't in the translation, it says so. "The whole Bible" and "John 99" aren't taken.

## Songs

A church's library has each song once: its words in parts, and each way of singing it as an order of those parts.

- **Bringing songs in** goes from the planning program or from OpenLP. The agent copies a song the way it's typed there, and corrects nothing.
- **Two that could be the same are only pointed out.** A person says whether they are, and isn't asked again. If they are, the first one stays and gets what only the other one had. Every service that named the other one names this one from then on. If their words differ, the person says whose count.
- **In a service,** a song is found by its title. If two have the same one, ChurchKit asks.
- **Whose it is** is shown once with each song: who wrote it, the copyright line, and the church's CCLI number if the song has one of its own.

## The bulletin

A PDF, made from the service. The church says what's on it with `blocks`, in the order they're printed:

| Block | What it prints |
| --- | --- |
| `cover` | The logo, the church's name, the service, its date, its season and its theme |
| `order` | The order of service |
| `text` | The church's own words, a picture, or a code to scan |
| `serving` | Who serves |
| `notes` | Lines to write on |
| `field` | One field of the service or its sermon |
| `records` | A list from any kind of record, like the retreats of the next three weeks |

[Every setting of a block](made-files.md#a-block-of-the-bulletin) is in the details. A church can add a block of its own in `custom/blocks/`. It gets the service, and whatever is written under `own` in the list. A schema next to it says what can be written there.

**Never printed:** how anyone is reached.

**It's made again if something on it has changed.** Whatever it shows counts, wherever that's kept: a line of the service, the words of a song in the library, the week's news, the design. That's looked at while its flow is running, and each time it starts. So a church whose plans change late [starts it on Saturday, too](flows.md#other-flows). If something has changed then, there's a new one, and people are asked again. If someone who's asked says that something in it is wrong, the agent corrects what's behind it, like a line of the service, and the bulletin is made again from that.

**Five designs come with ChurchKit:** Classic, Modern, Magazine, a half sheet with a side panel, and a three-fold. They're starting points. The agent can change one or make the church's own, and a church that likes one can stop there.

This week's news is in a file, like `resources/churchkit/news.md`, and not in a setting. A `text` block names it. A change to a setting takes a yes from [someone who may change settings](people.md#permissions), and the news shouldn't.

## The slides

The slides are made from the order of service, with the tool `make-slides`, in whatever form that tool gives. Most churches show them with software made for churches. Nothing is set here about their form, their size or what's on each one before a tool for such a program is built.

If a word on them is wrong, it's corrected in the service or the song, and the slides are made again.

## Ideas for later

None of these is a rule, and nothing is built from this list. Each one comes up again when its part is gone over.

| Idea | The tool it was for |
| --- | --- |
| An order of service that's written down from a document, a photo or words in the chat | `write-down-service` |
| A saved order that others begin from, and a command that saves one | `begin-service` |
| Which service to read, by its day or its name | `read-service` |
| The sermon's title, passage and preacher, taken from the service of that day, and a question if two services don't agree | `details-from-service` |
| What was really sung, and a way to look for songs that haven't been sung for a while | `keep-what-was-sung` |
| A song that's here already is known again, and only certain songs are brought in, by title | `import-songs` |
| The bulletin's paper, hymn numbers and which hymnal, readings in full or only the reference, who leads, and when people stand, sit or kneel | `make-bulletin` |
| Notes for those who lead are never printed | `make-bulletin` |
| Which arrangement of a song goes into the file for OpenLP | `make-openlp` |
