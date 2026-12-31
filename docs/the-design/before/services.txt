# Services, songs, bulletins and slides

> **Carried over.** This is how it is today, with the names of this design. We haven't gone over it for The Design yet. New in it: a service that's read again goes line by line, and what was sung is a field of its own.
>
> **Open:** [What's still missing about services, songs, bulletins and slides?](open-questions.md#services)

## The order of service

A service is a record. Its lines are what happens, in order. [Every field](records.md#order-of-service) is in the details.

**It can come from three places:**

| From | Tool |
| --- | --- |
| The church's planning program, like ChurchTrac | `read-service` |
| A person: a document, a photo, or words in the chat | `write-down-service` |
| An order that the church saved | `begin-service` |

- **A line's label is the church's own words, exactly.** Its kind is only given if it's clear.
- **What isn't there is left out.** The words of a song, a prayer or a creed are never written from memory.
- **Words that are found stand next to the lines, and not in them.** So the order stays as the church wrote it. Words that a line has of its own always win. The one exception is [a translation that may not be used](safe.md#bible-texts-and-songs), like the ESV. Its words are left out, and the reference stays.
- **What's missing is told** to whoever approves the bulletin or the slides: a song with no words, a sermon with no title. It doesn't stop anything.

### Reading it again

Plans change until Sunday. A service that was read from a planning program is read again before the bulletin is made. ChurchKit knows it by its number there, even if its name changed.

**It goes line by line.** ChurchKit keeps a mark of each line as it was there the last time. A line that changed there is taken. A line that a person corrected here stays, and ChurchKit says what's different. If a line is gone there, it's gone here, unless a person corrected it.

To correct one line, someone tells the agent, and it uses `churchkit record set` with the number of the line: `lines.4.title`. A larger change belongs in the planning program.

> **Open:** [When is a service read again?](open-questions.md#read-again)

### A saved order

A church whose services are mostly the same can save one with `churchkit service save-order`, and begin others from it. The lines, who leads them, the times and the place are kept. The sermon, the notes and what was sung aren't.

### What the sermon takes from it

`details-from-service` takes the title, the passage and the preacher from the sermon's line. It waits until there's a service for that day, and takes them again if that line changes. If two services on one day have different sermons, a setting says which one counts. Otherwise, ChurchKit asks.

### Who serves

`service.serving` says who does what on that day, like Mia Lund for the slides. It's read from the planning program, or the agent writes it down with `churchkit service set-serving`. The bulletin can print it.

**A reminder to everyone who serves comes later.** For now, a flow can only tell [a role or a person](people.md#roles) something.

## Bible readings

`add-readings` fills in the words from a translation that's on this computer. The Berean Standard Bible is the one it takes if the church doesn't choose. [Which ones may be used](safe.md#bible-texts-and-songs) is the same everywhere.

A reference can have parts, like `Romans 8:1; 5:8`. If a verse isn't in the translation, it says so. "The whole Bible" and "John 99" aren't taken.

## Songs

A church's library has each song once: its words in parts, and each way of singing it as an order of those parts.

- **Bringing songs in** goes from the planning program or from OpenLP. The agent copies a song the way it's typed there, and corrects nothing.
- **A song is known by where it came from,** and its number there. It isn't known by its title.
- **Two that could be the same are only pointed out.** A person says whether they are, and isn't asked again. If they are, the first one stays and gets what only the other one had. Every service that named the other one names this one from then on. If their words differ, the person says whose count.
- **In a service,** a song is found by its title. If two have the same one, ChurchKit asks.
- **After the service,** `keep-what-was-sung` saves which songs were sung, and how, in `service.sung`. It's in a flow of its own that starts after the service, like on Sunday evening. "When did we last sing Holy, Holy, Holy?" is answered from there.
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

[Every setting of a block](made-files.md#a-block-of-the-bulletin) is in the details. A church can add a block of its own in `custom/blocks/`. It gets the service, and whatever is written under `own` in the list.

**Never printed:** notes for those who lead or prepare, and how anyone is reached.

**It's made again if something on it has changed.** Whatever it shows counts, wherever that's kept: a line of the service, the words of a song in the library, the week's news, the design. That's looked at while its flow is running, and each time it starts. So a church whose plans change late [starts it on Saturday, too](flows.md#other-flows). If something has changed then, there's a new one, and people are asked again. If someone who's asked says that something in it is wrong, the agent corrects what's behind it, like a line of the service, and the bulletin is made again from that.

This week's news is in a file, like `resources/churchkit/news.md`, and not in a setting. A `text` block names it. A change to a setting takes a yes from [someone who may change settings](people.md#permissions), and the news shouldn't.

## The slides

Each slide is a picture, 1920 by 1080. ChurchKit hands them on as a PowerPoint file, a PDF, or all the pictures in one zip file. No font has to be installed where they're shown. The other side of that is that nobody can change a word on them: it's corrected in the service or the song, and the slides are made again in seconds.

- Every verse is there each time it's sung.
- A line of a song is never split, and a single line never stands alone.
- What everyone says looks different from what one person says.
- A long text takes more slides, and not smaller letters.
