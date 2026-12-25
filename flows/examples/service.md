<!-- Written by `uv run kit flows write` from service.toml. Do not edit this page: change the .toml and run that again. -->

# An order of service, printed and shown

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
  approve{{"Pause: Someone from the church looks at the bulletin and the pre..."}}:::person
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

- **Tool:** `service-from-planner`. Reads one service from the system the church plans its services in, such as ChurchTrac. What is kept here is a copy: a change is made there, and the service is read again.
- **Who:** the agent does it, following the tool's description.
- **Needs:** nothing.
- **Gives:** date, name, lines.
- **Gives when it is there to be found:** time, also at, place, season, theme, serving, notes.

For a church with no planning system, use the tool `service-from-a-person` here: the agent writes the order down from what it is given.

### 2. Find the songs in the library

- **Tool:** `songs-from-library`. Says which song of the church's library each song in the order of service is, by its title, so that the bulletin and the presentation have its words, its writers and its place in the hymnal. A title that two songs have is asked about, never guessed.
- **Who:** code runs it.
- **Needs:** date, name, lines (and uses, when there: songs from the library).
- **Gives when it is there to be found:** songs from the library.
- **Comes after:** Take an order of service from the church's planning system.

The church's songs are read into its library by the flow `songs`. A church that keeps no library here can use the tool `songs-from-planner`: the agent reads the words of this service's songs from the planning system each week. With neither, leave this step out.

### 3. Add the words of the passages

- **Tool:** `words-for-service`. Puts the words of each Scripture passage in the order of service, from a free translation the kit carries. Words that are there already are never written over. The sermon's passage is left as a reference.
- **Who:** code runs it.
- **Needs:** lines.
- **Gives when it is there to be found:** words of the passages.
- **Comes after:** Find the songs in the library.

### 4. Make the bulletin

- **Tool:** `make-bulletin`. Makes a PDF to print, flat or folded, from the blocks the church lists: a cover, its own standing words, the order of service, who serves, anything else it keeps, room for notes. Its look is the church's own, in its design folder (docs/design-language.md); this file says what is printed and on what paper. Notes for those who serve are never printed.
- **Who:** code runs it, filling the church's design (design/). When the church has it made new each week instead, the agent does it.
- **Needs:** date, name, lines (and uses, when there: time, also at, place, season, theme, serving, words of the passages, songs from the library, words of the songs).
- **Gives:** bulletin.
- **Comes after:** Add the words of the passages.

### 5. Make the slides

- **Tool:** `make-presentation`. Makes the slides of a service in the church's look (design/): a slide for each verse of a song in the order it is sung, for each passage, and for each response with what everyone says standing out, with no more on a slide than can be read from the back of the room. Every slide is a picture, 16 wide to 9 high and as many pixels high as design/design.toml says ([slides] size: 1080, 1440 or 2160), and they are made in three forms beside each other: a folder of pictures, a PDF, and a PowerPoint file that holds the pictures, so that whatever the church shows them with takes one. The words are not in the slides to be changed: they stay with the order of service and the church's songs, so a word is put right there and the slides are made again in seconds. The church's slides (design/templates/slides.typ) are used once a person has said yes to them; until then, and whenever they cannot be used, the kit's plain slides are made, and the person who approves is told.
- **Who:** code runs it, filling the church's design (design/). When the church has it made new each week instead, the agent does it.
- **Needs:** date, name, lines (and uses, when there: time, also at, season, theme, words of the passages, songs from the library, words of the songs).
- **Gives:** presentation.
- **Comes after:** Add the words of the passages.

### 6. Pause: Someone from the church looks at the bulletin and the pre...

Someone from the church looks at the bulletin and the presentation, and says they are right.

- **Who:** a person. Nothing after this step happens until someone records that it is done.
- **Comes after:** Make the bulletin, Make the slides.

### 7. Keep what was sung

- **Tool:** `keep-what-was-sung`. The day after a service, writes down what was sung at it: each song's parts in order, and its key, as they were planned by then. A song that is changed later does not change what was sung. If something else was sung on the day, say so first, or set it afterwards.
- **Who:** code runs it.
- **Needs:** date, lines (and uses, when there: songs from the library).
- **Changes:** songs from the library.
- **Comes after:** Pause: Someone from the church looks at the bulletin and the pre....

Done the day after the service. Leave it out if the church does not want to know what it sang, and when.
