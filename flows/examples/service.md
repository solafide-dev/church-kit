<!-- Written by `uv run kit flows write` from service.toml. Do not edit this page: change the .toml and run that again. -->

# An order of service, printed and shown

To show or explain this flow to somebody, send them the picture that `uv run kit map examples/service` makes. Never draw or describe it yourself.

The order of service is read from the system the church plans its services in. The words of its songs, from the church's library, and of its passages are added, and a bulletin and a presentation are made from it. The church looks at both and says yes.

**What starts it:** When the service is planned, run `uv run kit start service --date 2026-12-27`, with its own date. If the plan changes, run it again: the service is read afresh, and what was made from it is made again. Then `uv run kit go` and `uv run kit next`.

**This flow works on an order of service, and not on a sermon.**

```mermaid
flowchart TD
  read["Take an order of service from the church's planning system"]:::agent
  songs["Find the songs in the library"]:::code
  passages["Add the words of the passages"]:::code
  bulletin["Make the bulletin"]:::code
  presentation["Make the slides"]:::code
  approve{{"Pause: Are the bulletin and the slides right? If something isn't..."}}:::person
  sung["Keep what was sung"]:::code
  read --> songs
  songs --> passages
  passages --> bulletin
  passages --> presentation
  bulletin --> approve
  presentation --> approve
  approve --> sung
  classDef code fill:#dbeafe,stroke:#2563eb,color:#0f172a
  classDef agent fill:#fef3c7,stroke:#d97706,color:#0f172a
  classDef person fill:#d1fae5,stroke:#059669,color:#0f172a
```

Blue steps are done by code. Yellow steps are done by the agent. Green steps wait for a person.

## The steps

### 1. Take an order of service from the church's planning system

- **Tool:** `service-from-planner`. Reads one service from your planning software, like ChurchTrac. ChurchKit keeps a copy. When something changes, change it in your planning software and have ChurchKit read it again.
- **Who:** the agent does it, following the tool's description.
- **Needs:** nothing.
- **Gives:** date, name, lines.
- **Gives when it is there to be found:** time, also at, place, season, theme, serving, notes.

For a church with no planning system, use the tool `service-from-a-person` here: the agent writes the order down from what it is given.

### 2. Find the songs in the library

- **Tool:** `songs-from-library`. Matches each song in the order of service to a song in your library by its title, so the bulletin and the slides have the lyrics, the authors and the hymnal number. If two songs have the same title, it asks you which one.
- **Who:** code runs it.
- **Needs:** date, name, lines (and uses, when there: songs from the library).
- **Gives when it is there to be found:** songs from the library.
- **Comes after:** Take an order of service from the church's planning system.

The church's songs are read into its library by the flow `songs`. A church that keeps no library here can use the tool `songs-from-planner`: the agent reads the words of this service's songs from the planning system each week. With neither, leave this step out.

### 3. Add the words of the passages

- **Tool:** `words-for-service`. Fills in the text of each Scripture reading in the order of service, from a free translation. It doesn't replace anything that's already there. For the sermon's passage, it leaves just the reference.
- **Who:** code runs it.
- **Needs:** lines.
- **Gives when it is there to be found:** words of the passages.
- **Comes after:** Find the songs in the library.

### 4. Make the bulletin

- **Tool:** `make-bulletin`. Makes a bulletin you can print, as a PDF, flat or folded. You choose what goes in it: a cover, the order of service, announcements, events, who's serving, room for notes, and more. The colors, fonts and layout come from your church's design (docs/design-language.md). It never prints notes meant for the people who serve.
- **Who:** code runs it, filling the church's design (design/). When the church has it made new each week instead, the agent does it.
- **Needs:** date, name, lines (and uses, when there: time, also at, place, season, theme, serving, words of the passages, songs from the library, words of the songs).
- **Gives:** bulletin.
- **Comes after:** Add the words of the passages.

### 5. Make the slides

- **Tool:** `make-presentation`. Makes the slides for a service in your church's look, with song lyrics in the order you sing them, Scripture readings, and responsive readings with the people's part easy to see. It never puts more on a slide than people can read from the back of the room. You get the slides three ways: a folder of pictures, a PDF and a PowerPoint file. Each slide is a picture (16:9; 1080, 1440 or 2160 pixels high, set in design/design.toml under [slides] size), so you can't edit the words on it. Fix a word in the order of service or the song, and ChurchKit makes the slides again in seconds. It uses your design once you've approved it. Until then, or if it can't use your design, it makes plain slides and tells the person who approves them.
- **Who:** code runs it, filling the church's design (design/). When the church has it made new each week instead, the agent does it.
- **Needs:** date, name, lines (and uses, when there: time, also at, season, theme, words of the passages, songs from the library, words of the songs).
- **Gives:** presentation.
- **Comes after:** Add the words of the passages.

### 6. Pause: Are the bulletin and the slides right? If something isn't...

Are the bulletin and the slides right? If something isn't right, what should be different?

- **Who:** a person. Nothing after this step happens until someone records that it is done.
- **Comes after:** Make the bulletin, Make the slides.

### 7. Keep what was sung

- **Tool:** `keep-what-was-sung`. The day after a service, saves what you sang: each song, its key, and the order of its verses, as they were planned. If you change the song later, this record stays the same. If you sang something different that day, update the service first, or correct it afterward.
- **Who:** code runs it.
- **Needs:** date, lines (and uses, when there: songs from the library).
- **Changes:** songs from the library.
- **Comes after:** Pause: Are the bulletin and the slides right? If something isn't....

Done the day after the service. Leave it out if the church does not want to know what it sang, and when.
