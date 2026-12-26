<!-- Written by `uv run kit flows write` from podcast-to-video.toml. Do not edit this page: change the .toml and run that again. -->

# A podcast that posts video too

The church already has an audio podcast. Each episode gets a card, becomes a video with subtitles, and is posted to YouTube as well. The podcast carries on as it is.

**What starts it:** Whenever a new episode is out, run `uv run kit go --start`. It finds the episode and does every step that code can do. `uv run kit next` then says what is left, and for whom.

```mermaid
flowchart TD
  import["Import from a podcast feed"]:::code
  fetch["Fetch the recording"]:::code
  transcribe["Transcribe with Whisper"]:::code
  read["Read the transcript"]:::agent
  slide["Make the sermon's card"]:::code
  video["Make a video from the audio and the picture"]:::code
  subtitles["Make subtitles from the transcript"]:::code
  posts["Write the posts"]:::agent
  post["Post the sermon to a place"]:::agent
  publish["Save the church's work to its repository"]:::agent
  import --> fetch
  fetch --> transcribe
  transcribe --> read
  read --> slide
  fetch --> video
  slide --> video
  transcribe --> subtitles
  read --> posts
  video --> post
  subtitles --> post
  posts --> post
  post --> publish
  classDef code fill:#dbeafe,stroke:#2563eb,color:#0f172a
  classDef agent fill:#fef3c7,stroke:#d97706,color:#0f172a
  classDef person fill:#d1fae5,stroke:#059669,color:#0f172a
```

Blue steps are done by code. Yellow steps are done by the agent. Green steps wait for a person.

## The steps

### 1. Import from a podcast feed

- **Tool:** `import-podcast`. Reads the church's podcast feed and begins a record for each episode: its title, date, speaker and passage (read from the episode's description), its picture, and where it plays. It works with any podcast host, because every host publishes a feed. Run again, it adds what is new and fills in what the feed has since gained, such as the audio file of an episode the agent posted to Spotify. The feed's address is the `podcast` provider's setting `feed`, in config/podcast.toml.
- **Who:** code runs it.
- **Needs:** nothing.
- **Gives:** title, date, media, posts.
- **Gives when it is there to be found:** speaker, passage, description, picture.

This brings in every episode in the feed. To make videos only for episodes posted from a certain day on, set `since` in config/import-podcast.toml before the first run.

### 2. Fetch the recording

- **Tool:** `fetch-recording`. Downloads a sermon's recording from a place it is already posted into the working folder, so other steps can work on it. A YouTube video is fetched through the provider `youtube` (by the program yt-dlp, with no account), a podcast episode's audio through `podcast`, and any other place through the provider named like it. An address that belongs to no provider, such as an audio file on the church's own site, is downloaded directly. It says which it did.
- **Who:** code runs it.
- **Needs:** media.
- **Gives:** recording.
- **Comes after:** Import from a podcast feed.

### 3. Transcribe with Whisper

- **Tool:** `transcribe`. Turns the recording into a transcript of timed sentences, with the Whisper speech-to-text model running on this machine. Uses a graphics card when there is one, and the processor otherwise. It reads the recording in order, each part with the text before it. A very quiet recording is made louder first, in a copy, and a long silence, a recording far too quiet, an empty channel or two channels that cancel each other is said. Where Whisper leaves a stretch of sound without words, often a reading of Scripture, it transcribes that stretch again on its own, and a long one between songs once more for what is said there (docs/fixing-things.md, "Words missing from a transcript").
- **Who:** code runs it.
- **Needs:** recording (and uses, when there: title, speaker, passage).
- **Gives:** transcript.
- **Comes after:** Fetch the recording.

### 4. Read the transcript

- **Tool:** `read-transcript`. Reads the sermon's transcript and writes a short summary, tags it with topics from the church's list, marks the stretches that teach on a topic, names the passage it is preached from, and tidies the title. For a recording of a whole service it also finds where the sermon starts and stops. Everything comes from the transcript; nothing is guessed.
- **Who:** the agent does it, following the tool's description.
- **Needs:** transcript (and uses, when there: title, speaker, passage, picture).
- **Gives:** summary.
- **Gives when it is there to be found:** topics, sections, passage, topical, title, where the sermon is.
- **Comes after:** Transcribe with Whisper.

### 5. Make the sermon's card

- **Tool:** `make-card`. Makes the picture that stands for one sermon on the website, on its video and in a post: its title, passage, speaker and date, in the church's look (design/). The church chooses the way in design/design.toml. New each week (the way it comes): the agent makes the card for this sermon from the church's look in words and its collection of approved cards, with a picture it made or found or one of the church's own, the kit checks that every word is there and can be read, and a person says yes to it; it then joins the collection. Designed once: code fills the church's card (design/templates/card.typ) each week, once a person has said yes to the design; when the design cannot be used the kit's plain card is made in its place, and the person who approves is told. `uv run kit design status` says which it is.
- **Who:** code runs it, filling the church's design (design/). When the church has it made new each week instead, the agent does it.
- **Needs:** title (and uses, when there: passage, speaker, date).
- **Gives:** picture.
- **Set for this step:** `way` = `template`.
- **Comes after:** Read the transcript.

The card comes after the reading so that it shows the tidied title and the exact passage.

### 6. Make a video from the audio and the picture

- **Tool:** `make-video`. Makes a video that shows the sermon's picture for the length of its audio, for places that only take video. The audio recording is kept as it is. A recording that is already a video becomes the sermon's video as it stands.
- **Who:** code runs it.
- **Needs:** recording, picture.
- **Gives:** video.
- **Comes after:** Fetch the recording, Make the sermon's card.

### 7. Make subtitles from the transcript

- **Tool:** `make-subtitles`. Writes a subtitle file from the transcript's timed sentences, with long sentences split into captions short enough to read.
- **Who:** code runs it.
- **Needs:** transcript.
- **Gives:** subtitles.
- **Comes after:** Transcribe with Whisper.

### 8. Write the posts

- **Tool:** `write-posts`. Writes the title and the words to post with the sermon in each place the church posts to, from the sermon's summary and details. The words are kept with the sermon, under each place. A sermon with no speaker is posted naming no one.
- **Who:** the agent does it, following the tool's description.
- **Needs:** title (and uses, when there: summary, transcript, speaker, passage, sections).
- **Gives:** wording.
- **Set for this step:** `places` = `['youtube']`.
- **Comes after:** Read the transcript.

### 9. Post the sermon to a place

- **Tool:** `post`. Puts the sermon up in one place with the title and words written for that place, and brings back the link. A flow uses it once for each place: YouTube, Spotify, Facebook, or any other the church has a provider for. How the place is reached is the provider's, by the way in the church chose.
- **Who:** the agent does it, following the tool's description.
- **Needs:** recording, wording (and uses, when there: video, picture, subtitles, title, date, altered or ai-made).
- **Gives:** posts.
- **Set for this step:** `place` = `youtube`.
- **Comes after:** Make a video from the audio and the picture, Make subtitles from the transcript, Write the posts.

### 10. Save the church's work to its repository

- **Tool:** `save`. Sends what has changed in the church's folder (the sermon data, flows, settings, resources, the church's look in design/, the agent's notes and everything in custom/) to the church's repository, as one saved change. The website is made from it afterwards, by GitHub or by the agent. How it gets there is the repository provider's: by `git push`, by a token, or by the agent's own connection.
- **Who:** the agent does it, following the tool's description.
- **Needs:** nothing (and uses, when there: title).
- **Comes after:** Post the sermon to a place.
