<!-- Written by `uv run kit flows write` from fill-gaps.toml. Do not edit this page: change the .toml and run that again. -->

# Fill the gaps

Sermons that are already in the data, where some lack a transcript, a summary or a picture. Each sermon gets only what it is missing; a step whose piece is already there is skipped.

**What starts it:** Run `uv run kit join fill-gaps --missing transcript summary picture` to put every sermon that lacks one of those on this flow. Then `uv run kit go` does every step code can do, and `uv run kit next` says what is left.

**A sermon joins this flow already having:** title, date, media.

```mermaid
flowchart TD
  fetch["Fetch the recording"]:::code
  transcribe["Transcribe with Whisper"]:::code
  read["Read the transcript"]:::agent
  slide["Make the sermon's card"]:::code
  publish["Save the church's work to its repository"]:::agent
  fetch --> transcribe
  transcribe --> read
  read --> slide
  read --> publish
  slide --> publish
  classDef code fill:#dbeafe,stroke:#2563eb,color:#0f172a
  classDef agent fill:#fef3c7,stroke:#d97706,color:#0f172a
  classDef person fill:#d1fae5,stroke:#059669,color:#0f172a
```

Blue steps are done by code. Yellow steps are done by the agent. Green steps wait for a person.

## The steps

### 1. Fetch the recording

- **Tool:** `fetch-recording`. Downloads a sermon's recording from a place it is already posted into the working folder, so other steps can work on it. A YouTube video is fetched through the provider `youtube` (by the program yt-dlp, with no account), a podcast episode's audio through `podcast`, and any other place through the provider named like it. An address that belongs to no provider, such as an audio file on the church's own site, is downloaded directly. It says which it did.
- **Who:** code runs it.
- **Needs:** media.
- **Gives:** recording.

Skipped for a sermon that already has its transcript: nothing after it needs the recording.

### 2. Transcribe with Whisper

- **Tool:** `transcribe`. Turns the recording into a transcript of timed sentences, with the Whisper speech-to-text model running on this machine. Uses a graphics card when there is one, and the processor otherwise. It reads the recording in order, each part with the text before it. A very quiet recording is made louder first, in a copy, and a long silence, a recording far too quiet, an empty channel or two channels that cancel each other is said. Where Whisper leaves a stretch of sound without words, often a reading of Scripture, it transcribes that stretch again on its own, and a long one between songs once more for what is said there (docs/fixing-things.md, "Words missing from a transcript").
- **Who:** code runs it.
- **Needs:** recording (and uses, when there: title, speaker, passage).
- **Gives:** transcript.
- **Comes after:** Fetch the recording.

### 3. Read the transcript

- **Tool:** `read-transcript`. Reads the sermon's transcript and writes a short summary, tags it with topics from the church's list, marks the stretches that teach on a topic, names the passage it is preached from, and tidies the title. For a recording of a whole service it also finds where the sermon starts and stops. Everything comes from the transcript; nothing is guessed.
- **Who:** the agent does it, following the tool's description.
- **Needs:** transcript (and uses, when there: title, speaker, passage, picture).
- **Gives:** summary.
- **Gives when it is there to be found:** topics, sections, passage, topical, title, where the sermon is.
- **Comes after:** Transcribe with Whisper.

### 4. Make the sermon's card

- **Tool:** `make-card`. Makes the picture that stands for one sermon on the website, on its video and in a post: its title, passage, speaker and date, in the church's look (design/). The church chooses the way in design/design.toml. New each week (the way it comes): the agent makes the card for this sermon from the church's look in words and its collection of approved cards, with a picture it made or found or one of the church's own, the kit checks that every word is there and can be read, and a person says yes to it; it then joins the collection. Designed once: code fills the church's card (design/templates/card.typ) each week, once a person has said yes to the design; when the design cannot be used the kit's plain card is made in its place, and the person who approves is told. `uv run kit design status` says which it is.
- **Who:** code runs it, filling the church's design (design/). When the church has it made new each week instead, the agent does it.
- **Needs:** title (and uses, when there: passage, speaker, date).
- **Gives:** picture.
- **Set for this step:** `way` = `template`.
- **Comes after:** Read the transcript.

### 5. Save the church's work to its repository

- **Tool:** `save`. Sends what has changed in the church's folder (the sermon data, flows, settings, resources, the church's look in design/, the agent's notes and everything in custom/) to the church's repository, as one saved change. The website is made from it afterwards, by GitHub or by the agent. How it gets there is the repository provider's: by `git push`, by a token, or by the agent's own connection.
- **Who:** the agent does it, following the tool's description.
- **Needs:** nothing (and uses, when there: title).
- **Comes after:** Read the transcript, Make the sermon's card.
