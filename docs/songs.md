# Songs

> "Our songs are in two places, and the words don't match."

ChurchKit keeps all your songs in one library, with the lyrics, keys, verse order, copyright and hymnal numbers. Your bulletins and
slides use the same lyrics, so when you fix a typo, it stays fixed. You can send your songs back to OpenLP, too.

## What to say to your agent

> Bring our songs into ChurchKit. They're in OpenLP, and some are in ChurchTrac. When two look like the same song, show me both
> and ask.

Once they're in:

> When did we last sing The Solid Rock?

> What are ten songs we haven't sung in a long time?

> There's a typo in the second verse of Holy, Holy, Holy. It should say "casting."

> We sing the short version on communion Sundays: verse 1, the chorus, and verse 4.

> Send our songs to OpenLP again.

**When two songs might be the same one,** the agent shows you how they differ, and you decide. If the lyrics are different, you say which
ones are right. Your agent never types in a song's lyrics from memory. They come from you, or from where you already have them.

**Songs still under copyright** can be in your library, which is private. To print the lyrics or show them, your church needs its license,
as it always has.

---

The rest of this page is for your agent, or for you at a command line.

## Bring them in

```sh
cp flows/examples/songs.toml flows/songs.toml
churchkit flows write
```

**From OpenLP.** In OpenLP: **File**, **Export**, **Song**, choose the songs and a folder. Then:

```sh
churchkit start songs --folder "C:\Songs"
```

**From your planning software,** if ChurchKit has a provider for it ([ChurchTrac](providers/churchtrac.md)): change the
step in `flows/songs.toml` to `tool = "library-from-planner"`, and run `churchkit start songs`. If the agent has to use the
website, it reads one song at a time, about a page each, so a large library takes a while.

**One at a time.** Give your agent the lyrics, typed or in a photo, and have it write the song's file
([What a song holds](#what-a-song-holds)). Then run `churchkit check`.

**You can bring them in again any time.** ChurchKit recognizes the songs it already has and only adds what's new. If you've
changed a song in ChurchKit, your version stays, and you're told where the two differ.

## Look

```sh
churchkit songs                 # all of them
churchkit songs solid rock      # by title, words, a writer's name, or the hymnal's number
churchkit show song/the-solid-rock
```

If only one song matches, `churchkit songs` also shows when you sang it.

ChurchKit knows this from your services. The step `sung` in the service flow saves what you sang the day after. For a bigger question, like
"What haven't we sung in a year?", your agent looks through `data/services/` and `data/songs/`. If you ask that often, have it build a small
[tool](custom.md#a-tool-that-makes-something) that makes the list.

## Two that may be one

Most song libraries have duplicates, like "My Hope Is Built" and "The Solid Rock." ChurchKit finds them and lets you decide:

```sh
churchkit songs --alike
```

This lists each pair, how they differ, and a command for each answer:

```sh
churchkit songs --same the-solid-rock my-hope-is-built     # they are one: the first stays
churchkit songs --apart the-solid-rock rock-of-ages        # they are two: never asked again
```

If the lyrics are different, even only in capitals or punctuation, say which ones to keep: `--words the-solid-rock`. The song you keep
gets anything only the other one had, including its arrangements if the lyrics match. Every service that used the other song now uses
this one. The other song's file goes,
and so do the lyrics you didn't choose. A copy is kept in `work/dropped/` on this computer. `churchkit next` tells you when a pair is waiting for you.

## In a service

The step `songs` in the flow for [orders of service](orders-of-service.md) finds each song by its title. If two
songs have the same title, it asks you which one:

```sh
churchkit songs --for service/2026-12-27 "The Solid Rock" the-solid-rock
```

To use a different arrangement than the first one, add `--arrangement short`. If you correct a song,
ChurchKit makes the bulletin and slides again for any service that hasn't happened yet.

The day after the service, the step `sung` saves what you sang, with the verse order and the key. If you change a song
later, that record stays the same.

## Put one right

```sh
churchkit set song/holy-holy-holy tune '{"name": "NICAEA", "meter": "11.12.12.10"}'
churchkit set song/doxology arrangements '[{"id": "main", "order": ["v1"], "key": "G"}]'
churchkit note song/the-solid-rock "We sing the second verse softly."
```

`churchkit show song/...` shows each detail the way it's written. Your corrections stay, even if you bring the songs
in again.

<a id="to-and-from-openlp"></a>
## To and from OpenLP

```sh
churchkit songs --openlp "C:\For OpenLP"         # every song
churchkit songs --openlp "C:\For OpenLP" rock    # only these
```

This makes a file for each arrangement. In OpenLP, choose **File**, **Import**, **Song**, **OpenLyrics**. The command tells you
about anything OpenLP doesn't keep, like the tune and the key. ChurchKit still has all of it.

If you change a song in OpenLP, export it and bring it back in. ChurchKit recognizes the song and only takes
what you changed.

To make a song's file as part of a flow, use the tool `make-openlp`.

## What a song holds

Only the title is required.

| Piece | What it holds |
| --- | --- |
| `title`, `other_titles` | What the church calls it, and its other names. |
| `parts` | The words, each part written once: its `id` ("v1", "c"), its `kind` (`verse`, `chorus`, `pre-chorus`, `bridge`, `tag`, `ending`, `other`), its `lines`, where a slide may end (`breaks`), and the lines with `chords`. |
| `arrangements` | The ways it is sung: the `order` of the parts, and a `name`, `key`, `tempo`, `meter` and `notes`. With none, the parts are sung once each, as written. |
| `authors` | Who wrote it, each with a `role`: `words`, `music`, `translation`, `arrangement` or `unknown`. |
| `copyright`, `ccli` | Whose it is, or "Public domain"; and its own number at CCLI. |
| `hymnals`, `tune` | Its number in each book, and the tune's name and meter. |
| `themes`, `scripture`, `language` | What it is about, the passages it is drawn from, and its language. |
| `performers`, `links`, `files` | Who recorded it, a recording to learn it from, a chord chart. |
| `notes` | For those who lead it. Never printed or shown. |
| `copies` | Where it was read from. The kit writes this. |

A small one, `data/songs/doxology.json`:

```json
{
 "id": "doxology",
 "type": "song",
 "title": "Doxology",
 "authors": [{"name": "Thomas Ken", "role": "words"}],
 "copyright": "Public domain",
 "parts": [
  {"id": "v1", "kind": "verse", "number": 1, "lines": ["Praise God, from whom all blessings flow;", "Praise Him, all creatures here below;", "Praise Him above, ye heavenly host;", "Praise Father, Son, and Holy Ghost."]}
 ]
}
```

## Traps

- **Songs under copyright.** You can keep them in your library, because it's private. You need your church's license to print the
  lyrics or show them.
- **Two exports, one inside the other's folder.** Each file is taken for a song of its own. Export into an empty
  folder.
- **"The order is not clear".** A song typed as "V1, C, V1" with two different choruses has an order nobody can
  read. The kit keeps the words, says so, and leaves the order to you.
