<!-- Written by `uv run kit flows write` from songs.toml. Do not edit this page: change the .toml and run that again. -->

# The church's songs, in a library here

The songs are read in from where the church keeps them: files from OpenLP, or the song library of its planning system. A song read again is found again, and only what is new there is taken. Two that may be the same song are asked about.

**What starts it:** Export the songs from OpenLP (File, Export, Song), then run `uv run kit start songs --folder FOLDER`. Run it again whenever they have changed there.

**This flow works on a song, and not on a sermon.**

```mermaid
flowchart TD
  read["Take in songs from OpenLP"]:::code
  classDef code fill:#dbeafe,stroke:#2563eb,color:#0f172a
  classDef agent fill:#fef3c7,stroke:#d97706,color:#0f172a
  classDef person fill:#d1fae5,stroke:#059669,color:#0f172a
```

Blue steps are done by code. Yellow steps are done by the agent. Green steps wait for a person.

## The steps

### 1. Take in songs from OpenLP

- **Tool:** `library-from-openlp`. Reads songs from files that OpenLP exported (OpenLyrics), into the church's library: the words in their parts, the order, the chords, the authors, the hymnals. Read again, it finds the same songs and takes only what is new. A song that was made here and sent to OpenLP comes back to itself.
- **Who:** code runs it.
- **Needs:** nothing.
- **Gives:** title.
- **Gives when it is there to be found:** other titles, authors, performers, copyright, ccli number, in hymnals, tune, themes, scripture, language, parts, arrangements, links, files, notes.

For songs kept in ChurchTrac or another planning system the kit has a provider for, use the tool `library-from-planner` here. A church that keeps songs in both can have a flow for each.
