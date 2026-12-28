<!-- Written by `uv run kit flows write` from website.toml. Do not edit this page: change the .toml and run that again. -->

# Website from what is already posted

To show or explain this flow to somebody, send them the picture that `uv run kit map examples/website` makes. Never draw or describe it yourself.

The church already posts each sermon to a podcast (or to YouTube). Every sermon there gets a transcript, a summary and topics, and a page on the website. Nothing about how the church posts has to change.

**What starts it:** Whenever a new sermon has been posted, run `uv run kit go --start`. It finds new sermons and does every step that code can do. `uv run kit next` then says what is left, and for whom.

```mermaid
flowchart TD
  import["Import from a podcast feed"]:::code
  fetch["Fetch the recording"]:::code
  transcribe["Transcribe with Whisper"]:::code
  read["Read the transcript"]:::agent
  publish["Save the church's work to its repository"]:::agent
  import --> fetch
  fetch --> transcribe
  transcribe --> read
  read --> publish
  classDef code fill:#dbeafe,stroke:#2563eb,color:#0f172a
  classDef agent fill:#fef3c7,stroke:#d97706,color:#0f172a
  classDef person fill:#d1fae5,stroke:#059669,color:#0f172a
```

Blue steps are done by code. Yellow steps are done by the agent. Green steps wait for a person.

## The steps

### 1. Import from a podcast feed

- **Tool:** `import-podcast`. Reads your church's podcast feed and starts a sermon for each episode, with its title, date, picture and audio. It finds the speaker and passage in the episode's description. It works with any podcast service. When you run it again, it adds new episodes and fills in anything the feed didn't have before. The feed's address is the `podcast` provider's setting `feed`, in config/podcast.toml.
- **Who:** code runs it.
- **Needs:** nothing.
- **Gives:** title, date, media, posts.
- **Gives when it is there to be found:** speaker, passage, description, picture.

For a church that posts to YouTube, name the tool `import-youtube` here instead.

### 2. Fetch the recording

- **Tool:** `fetch-recording`. Downloads a sermon's recording from where it's posted, so other steps can use it. YouTube videos come through the provider `youtube` (with the program yt-dlp, and no account), and podcast episodes come through `podcast`. If the recording is somewhere else, like an audio file on your church's website, it downloads the file directly. It tells you which one it used.
- **Who:** code runs it.
- **Needs:** media.
- **Gives:** recording.
- **Comes after:** Import from a podcast feed.

### 3. Transcribe with Whisper

- **Tool:** `transcribe`. Turns the recording into a transcript, with the time of every sentence. It uses the Whisper speech-to-text model on this computer, with a graphics card if there is one. If the recording is very quiet, it makes a louder copy first. It tells you about long silences, very low volume, an empty channel, or two channels that cancel each other out. If Whisper skips a part, which often happens with a Scripture reading, it goes back and transcribes that part again (docs/fixing-things.md, "Words missing from a transcript").
- **Who:** code runs it.
- **Needs:** recording (and uses, when there: title, speaker, passage).
- **Gives:** transcript.
- **Comes after:** Fetch the recording.

### 4. Read the transcript

- **Tool:** `read-transcript`. Reads the sermon's transcript and writes a short summary. It also picks topics from your church's list, marks which parts of the sermon cover each topic, finds the main passage, and cleans up the title. If the recording is the whole service, it finds where the sermon starts and ends. Everything comes from the transcript. It never guesses.
- **Who:** the agent does it, following the tool's description.
- **Needs:** transcript (and uses, when there: title, speaker, passage, picture).
- **Gives:** summary.
- **Gives when it is there to be found:** topics, sections, passage, topical, title, where the sermon is.
- **Comes after:** Transcribe with Whisper.

### 5. Save the church's work to its repository

- **Tool:** `save`. Saves your church's files to GitHub: sermons, services, songs, flows, settings, designs, your agent's notes, and anything in custom/. If the website needs to change, it's rebuilt afterward. It saves by `git push`, with a token, or through your agent's own connection.
- **Who:** the agent does it, following the tool's description.
- **Needs:** nothing (and uses, when there: title).
- **Comes after:** Read the transcript.

Leave this step out if someone commits and pushes the church's folder by hand.
