<!-- Written by `uv run kit flows write` from service.toml. Do not edit this page: change the .toml and run that again. -->

# An order of service, printed and shown

The order of service is read from the system the church plans its services in. The words of its songs and passages are added, and a bulletin and a presentation are made from it. The church looks at both and says yes.

**What starts it:** When the service is planned, run `uv run kit start service --date 2026-12-27`, with its own date. If the plan changes, run it again: the service is read afresh, and what was made from it is made again. Then `uv run kit go` and `uv run kit next`.

**This flow works on an order of service, and not on a sermon.**

```mermaid
flowchart TD
  read["Take an order of service from the church's planning system"]:::agent
  songs["Add the words of the songs"]:::agent
  passages["Add the words of the passages"]:::code
  bulletin["Make the bulletin"]:::code
  presentation["Make the presentation"]:::code
  approve{{"Pause: Someone from the church looks at the bulletin and the pre..."}}:::person
  read --> songs
  songs --> passages
  passages --> bulletin
  passages --> presentation
  bulletin --> approve
  presentation --> approve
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
- **Gives when it is there to be found:** time, place, season, theme, notes.

For a church with no planning system, use the tool `service-from-a-person` here: the agent writes the order down from what it is given.

### 2. Add the words of the songs

- **Tool:** `songs-from-planner`. Reads the words of each song in the service, with its composers, copyright and CCLI number, from the song library of the system the church plans its services in.
- **Who:** the agent does it, following the tool's description.
- **Needs:** date, name, lines (and uses, when there: time).
- **Gives when it is there to be found:** words of the songs.
- **Comes after:** Take an order of service from the church's planning system.

Leave this step out if the words of the songs are not kept in the planning system.

### 3. Add the words of the passages

- **Tool:** `words-for-service`. Puts the words of each Scripture passage in the order of service, from a free translation the kit carries. Words that are there already are never written over. The sermon's passage is left as a reference.
- **Who:** code runs it.
- **Needs:** lines.
- **Gives when it is there to be found:** words of the passages.
- **Comes after:** Add the words of the songs.

### 4. Make the bulletin

- **Tool:** `make-bulletin`. Makes a PDF to print, flat or folded, from the blocks the church lists: a cover, its own standing words, the order of service, who serves, room for notes. A design sets the look, and either can be the church's own. Notes for those who serve are never printed.
- **Who:** code runs it.
- **Needs:** date, name, lines (and uses, when there: time, also at, place, season, theme, serving, words of the passages, songs from the library, words of the songs).
- **Gives:** bulletin.
- **Comes after:** Add the words of the passages.

### 5. Make the presentation

- **Tool:** `make-presentation`. Makes a PowerPoint file of the service in the church's colours: slides for each verse of a song in the order it is sung, for each passage, and for each response with what everyone says standing out. A line with no words has one slide, with its name. Any program that opens PowerPoint files can show it.
- **Who:** code runs it.
- **Needs:** date, name, lines (and uses, when there: time, also at, season, theme, words of the passages, songs from the library, words of the songs).
- **Gives:** presentation.
- **Comes after:** Add the words of the passages.

### 6. Pause: Someone from the church looks at the bulletin and the pre...

Someone from the church looks at the bulletin and the presentation, and says they are right.

- **Who:** a person. Nothing after this step happens until someone records that it is done.
- **Comes after:** Make the bulletin, Make the presentation.
