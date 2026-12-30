# Services, songs, bulletins and slides

> **Carried over.** This is how it is today, with the names of this design. We haven't gone over it for The Design yet.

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
- **Words that are found stand next to the lines, and not in them.** So the order stays as the church wrote it. Words that a line has of its own always win.
- **What's missing is told** to whoever approves the bulletin or the slides: a song with no words, a sermon with no title. It doesn't stop anything.

### Reading it again

Plans change until Sunday. A service that was read from a planning program is read again before the bulletin is made. ChurchKit knows it by its number there, even if its name changed.

What changed there is taken. **What a person corrected here stays,** and ChurchKit says what's different. A larger change belongs in the planning program.

> **Open:** [When is a service read again?](open-questions.md#read-again)

### A saved order

A church whose services are mostly the same can save one with `churchkit service save-order`, and begin others from it. The lines, who leads them, the times and the place are kept. The sermon, the notes and what was sung aren't.

### What the sermon takes from it

`details-from-service` takes the title, the passage and the preacher from the sermon's line. If two services on one day have different sermons, a setting says which one counts. Otherwise, ChurchKit asks.

## Bible readings

`add-readings` fills in the words from a translation that's on this computer. The Berean Standard Bible is the one it takes if the church doesn't choose. [Which ones may be used](safe.md#bible-texts-and-songs) is the same everywhere.

A reference can have parts, like `Romans 8:1; 5:8`. If a verse isn't in the translation, it says so. "The whole Bible" and "John 99" aren't taken.

## Songs

A church's library has each song once: its words in parts, and each way of singing it as an order of those parts.

- **Bringing songs in** goes from the planning program or from OpenLP. The agent copies a song the way it's typed there, and corrects nothing.
- **A song is known by where it came from,** and its number there. It isn't known by its title.
- **Two that could be the same are only pointed out.** A person says whether they are, and isn't asked again.
- **In a service,** a song is found by its title. If two have the same one, ChurchKit asks.
- **After the service,** `keep-what-was-sung` saves which songs were sung, and how. "When did we last sing Holy, Holy, Holy?" is answered from there.
- **Whose it is** is shown once with each song: who wrote it, the copyright line, and the church's CCLI number if it needs one.

## The bulletin

A PDF, made from the service. The church says what's on it with `blocks`, in the order they're printed:

| Block | What it prints |
| --- | --- |
| `cover` | The church's name, the day, the sermon |
| `order` | The order of service |
| `text` | The church's own words, a picture, or a code to scan |
| `serving` | Who serves |
| `notes` | Lines to write on |
| `records` | A list from any kind of record, like the events of the next three weeks |

A church can add a block of its own in `custom/blocks/`.

**Never printed:** notes for those who lead or prepare, and how anyone is reached.

**It's made again until its day is over.** If a line changes on Saturday, there's a new one, and whoever approved the last one is asked again.

This week's announcements are in a file, `resources/churchkit/news.txt`, and not in a setting. A change to a setting takes an admin's yes, and the news shouldn't.

## The slides

Each slide is a picture, 1920 by 1080. ChurchKit hands them on as a PowerPoint file, a PDF, or a folder of pictures. No font has to be installed where they're shown. The other side of that is that nobody can change a word on them: it's corrected in the service or the song, and the slides are made again in seconds.

- Every verse is there each time it's sung.
- A line of a song is never split, and a single line never stands alone.
- What everyone says looks different from what one person says.
- A long text takes more slides, and not smaller letters.

> **Open:** [What's still missing about services, songs, bulletins and slides?](open-questions.md#services)
