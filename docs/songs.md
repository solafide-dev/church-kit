# Songs

> "Our songs are in two places, and the words don't match."

The kit can keep all your church's songs in one library: the lyrics, the order each one is sung in, the keys, who
wrote it, the copyright, and its number in the hymnal. The bulletin and the slides take the lyrics from there, so a typo you fix
once stays fixed. The songs can go back out to OpenLP, too.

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

The rest of this page is for your agent, or for you at a keyboard.

## Bring them in

```sh
cp flows/examples/songs.toml flows/songs.toml
uv run kit flows write
```

**From OpenLP.** In OpenLP: **File**, **Export**, **Song**, choose the songs and a folder. Then:

```sh
uv run kit start songs --folder "C:\Songs"
```

**From a planning system** the kit has a provider for ([ChurchTrac](providers/churchtrac.md)): change the
step in `flows/songs.toml` to `tool = "library-from-planner"`, and run `uv run kit start songs`. Where the way in
is the website, the agent reads each song there, about a page for each, so a large library takes a while.

**One by one.** Give your agent the words, on a page or in a photo, and have it write the song's file
([What a song holds](#what-a-song-holds)), then run `uv run kit check`. It does not write a song's words
from memory.

**Read them again whenever they have changed there.** A song is known again. What is new there is taken; what a
person changed here stays, and you are told where the two differ. Nothing is taken in twice.

## Look

```sh
uv run kit songs                 # all of them
uv run kit songs solid rock      # by title, words, a writer's name, or the hymnal's number
uv run kit show song/the-solid-rock
```

When only one is found, `kit songs` also lists when it was sung.

**What was sung, and when,** comes from the services: the step `sung` in their flow writes it down the day after. For a question about the whole library
("What haven't we sung in a year?"), an agent works through `data/services/` and `data/songs/`. If it comes up often, make it a small
[tool of your own](custom.md#a-tool-that-makes-something) that writes the list.

## Two that may be one

Libraries have doubles: "My Hope Is Built" and "The Solid Rock". The kit does not decide. It asks:

```sh
uv run kit songs --alike
```

lists each pair, how they differ, and a command for each answer:

```sh
uv run kit songs --same the-solid-rock my-hope-is-built     # they are one: the first stays
uv run kit songs --apart the-solid-rock rock-of-ages        # they are two: never asked again
```

When their words are not the same, say whose are used: `--words the-solid-rock`. The song that stays
takes what only the other had, its arrangements among them, and every service that had the other now has
this one, sung as it was. `uv run kit next` says when a pair is waiting.

## In a service

The step `songs` in the flow for [orders of service](orders-of-service.md) finds each song by its title. If two
songs have that title, it asks, and you say which:

```sh
uv run kit songs --for service/2026-12-27 "The Solid Rock" the-solid-rock
```

Add `--arrangement short` for another of its arrangements than the first. When a song is corrected here,
the bulletin and the slides of a service that has not been held are made again.

The day after, the step `sung` writes into the service what was sung: the parts in order, and the key. A song that is
changed later does not change what was sung.

## Put one right

```sh
uv run kit set song/holy-holy-holy tune '{"name": "NICAEA", "meter": "11.12.12.10"}'
uv run kit set song/doxology arrangements '[{"id": "main", "order": ["v1"], "key": "G"}]'
uv run kit note song/the-solid-rock "We sing the second verse softly."
```

`uv run kit show song/...` prints each piece as it is written. What you set is a person's word: reading the songs
in again leaves it.

<a id="to-and-from-openlp"></a>
## To and from OpenLP

```sh
uv run kit songs --openlp "C:\For OpenLP"         # every song
uv run kit songs --openlp "C:\For OpenLP" rock    # only these
```

writes a file for each arrangement. In OpenLP: **File**, **Import**, **Song**, **OpenLyrics**. The command says
what a file cannot hold, or OpenLP does not keep, such as the tune and the key. The song here keeps all of it.

Each file carries the song's id. When you change a song in OpenLP, export it and read it in here, it comes
back to itself, and only what you changed is taken.

To have a song's file made as a step of a flow, use the tool `make-openlp`.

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

- **The words of a song still in copyright.** The library is in the church's private repository. Printing them or
  showing them needs the church's license.
- **Two exports, one inside the other's folder.** Each file is taken for a song of its own. Export into an empty
  folder.
- **"The order is not clear".** A song typed as "V1, C, V1" with two different choruses has an order nobody can
  read. The kit keeps the words, says so, and leaves the order to you.
