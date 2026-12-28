<!-- Written by `uv run kit flows write` from fill-gaps.toml. Do not edit this page: change the .toml and run that again. -->

# Fill the gaps

To show or explain this flow to somebody, send them the picture that `uv run kit map examples/fill-gaps` makes. Never draw or describe it yourself.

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

- **Tool:** `fetch-recording`. Downloads a sermon's recording from where it's posted, so other steps can use it. YouTube videos come through the provider `youtube` (with the program yt-dlp, and no account), and podcast episodes come through `podcast`. If the recording is somewhere else, like an audio file on your church's website, it downloads the file directly. It tells you which one it used.
- **Who:** code runs it.
- **Needs:** media.
- **Gives:** recording.

Skipped for a sermon that already has its transcript: nothing after it needs the recording.

### 2. Transcribe with Whisper

- **Tool:** `transcribe`. Turns the recording into a transcript, with the time of every sentence. It uses the Whisper speech-to-text model on this computer, with a graphics card if there is one. If the recording is very quiet, it makes a louder copy first. It tells you about long silences, very low volume, an empty channel, or two channels that cancel each other out. If Whisper skips a part, which often happens with a Scripture reading, it goes back and transcribes that part again (docs/fixing-things.md, "Words missing from a transcript").
- **Who:** code runs it.
- **Needs:** recording (and uses, when there: title, speaker, passage).
- **Gives:** transcript.
- **Comes after:** Fetch the recording.

### 3. Read the transcript

- **Tool:** `read-transcript`. Reads the sermon's transcript and writes a short summary. It also picks topics from your church's list, marks which parts of the sermon cover each topic, finds the main passage, and cleans up the title. If the recording is the whole service, it finds where the sermon starts and ends. Everything comes from the transcript. It never guesses.
- **Who:** the agent does it, following the tool's description.
- **Needs:** transcript (and uses, when there: title, speaker, passage, picture).
- **Gives:** summary.
- **Gives when it is there to be found:** topics, sections, passage, topical, title, where the sermon is.
- **Comes after:** Transcribe with Whisper.

### 4. Make the sermon's card

- **Tool:** `make-card`. Makes the sermon's artwork, called its card. The website, the video and your posts all use it. It shows the title, passage, speaker and date in your church's look. Normally, the agent makes a new card each week, based on what you've told it and the cards you've approved before. ChurchKit checks that every word is there and easy to read, and you approve it. You can also approve one design, and ChurchKit fills it in every week by itself. If a week doesn't fit that design, it makes a plain card and tells the person who approves it. `uv run kit design status` shows which way you're using.
- **Who:** code runs it, filling the church's design (design/). When the church has it made new each week instead, the agent does it.
- **Needs:** title (and uses, when there: passage, speaker, date).
- **Gives:** picture.
- **Set for this step:** `way` = `template`.
- **Comes after:** Read the transcript.

### 5. Save the church's work to its repository

- **Tool:** `save`. Saves your church's files to GitHub: sermons, services, songs, flows, settings, designs, your agent's notes, and anything in custom/. If the website needs to change, it's rebuilt afterward. It saves by `git push`, with a token, or through your agent's own connection.
- **Who:** the agent does it, following the tool's description.
- **Needs:** nothing (and uses, when there: title).
- **Comes after:** Read the transcript, Make the sermon's card.
