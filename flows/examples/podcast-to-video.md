<!-- Written by `uv run kit flows write` from podcast-to-video.toml. Do not edit this page: change the .toml and run that again. -->

# A podcast that posts video too

To show or explain this flow to somebody, send them the picture that `uv run kit map examples/podcast-to-video` makes. Never draw or describe it yourself.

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

- **Tool:** `import-podcast`. Reads your church's podcast feed and starts a sermon for each episode, with its title, date, picture and audio. It finds the speaker and passage in the episode's description. It works with any podcast service. When you run it again, it adds new episodes and fills in anything the feed didn't have before. The feed's address is the `podcast` provider's setting `feed`, in config/podcast.toml.
- **Who:** code runs it.
- **Needs:** nothing.
- **Gives:** title, date, media, posts.
- **Gives when it is there to be found:** speaker, passage, description, picture.

This brings in every episode in the feed. To make videos only for episodes posted from a certain day on, set `since` in config/import-podcast.toml before the first run.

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

### 5. Make the sermon's card

- **Tool:** `make-card`. Makes the sermon's artwork, called its card. The website, the video and your posts all use it. It shows the title, passage, speaker and date in your church's look. Normally, the agent makes a new card each week, based on what you've told it and the cards you've approved before. ChurchKit checks that every word is there and easy to read, and you approve it. You can also approve one design, and ChurchKit fills it in every week by itself. If a week doesn't fit that design, it makes a plain card and tells the person who approves it. `uv run kit design status` shows which way you're using.
- **Who:** code runs it, filling the church's design (design/). When the church has it made new each week instead, the agent does it.
- **Needs:** title (and uses, when there: passage, speaker, date).
- **Gives:** picture.
- **Set for this step:** `way` = `template`.
- **Comes after:** Read the transcript.

The card comes after the reading so that it shows the tidied title and the exact passage.

### 6. Make a video from the audio and the picture

- **Tool:** `make-video`. Makes a video that shows the sermon's artwork while the audio plays, for places that only accept video. It doesn't change the audio. If your recording is already a video, it uses that.
- **Who:** code runs it.
- **Needs:** recording, picture.
- **Gives:** video.
- **Comes after:** Fetch the recording, Make the sermon's card.

### 7. Make subtitles from the transcript

- **Tool:** `make-subtitles`. Makes captions from the transcript, and splits long sentences so they're easy to read.
- **Who:** code runs it.
- **Needs:** transcript.
- **Gives:** subtitles.
- **Comes after:** Transcribe with Whisper.

### 8. Write the posts

- **Tool:** `write-posts`. Writes a title and description for each place you post your sermon, from the summary and the sermon's details. If the sermon has no speaker, the posts don't name anyone.
- **Who:** the agent does it, following the tool's description.
- **Needs:** title (and uses, when there: summary, transcript, speaker, passage, sections).
- **Gives:** wording.
- **Set for this step:** `places` = `['youtube']`.
- **Comes after:** Read the transcript.

### 9. Post the sermon to a place

- **Tool:** `post`. Posts the sermon in one place, with the title and description written for it, and saves the link. Use one step for each place: YouTube, Spotify, Facebook, or another provider you've added.
- **Who:** the agent does it, following the tool's description.
- **Needs:** recording, wording (and uses, when there: video, picture, subtitles, title, date, altered or ai-made).
- **Gives:** posts.
- **Set for this step:** `place` = `youtube`.
- **Comes after:** Make a video from the audio and the picture, Make subtitles from the transcript, Write the posts.

### 10. Save the church's work to its repository

- **Tool:** `save`. Saves your church's files to GitHub: sermons, services, songs, flows, settings, designs, your agent's notes, and anything in custom/. If the website needs to change, it's rebuilt afterward. It saves by `git push`, with a token, or through your agent's own connection.
- **Who:** the agent does it, following the tool's description.
- **Needs:** nothing (and uses, when there: title).
- **Comes after:** Post the sermon to a place.
