<!-- Written by `uv run kit flows write` from live-stream.toml. Do not edit this page: change the .toml and run that again. -->

# A clean sermon video out of the live stream

To show or explain this flow to somebody, send them the picture that `uv run kit map examples/live-stream` makes. Never draw or describe it yourself.

The church streams its whole service to YouTube. The sermon is found in the stream, cut out, levelled, and posted as a video of its own with a card and subtitles. The stream is then hidden, and the website plays the sermon.

**What starts it:** After each service, run `uv run kit go --start`. It finds the new stream and does every step that code can do, on a home or office connection. `uv run kit next` then says what is left, and for whom.

```mermaid
flowchart TD
  import["Import from YouTube"]:::code
  fetch["Fetch the recording"]:::code
  transcribe["Transcribe with Whisper"]:::code
  read["Read the transcript"]:::agent
  check_the_cut{{"Pause: Does the sermon start and end in the right place? The wor..."}}:::person
  cut["Cut the recording to the sermon"]:::code
  level["Level the audio"]:::code
  slide["Make the sermon's card"]:::agent
  subtitles["Make subtitles from the transcript"]:::code
  posts["Write the posts"]:::agent
  video["Make a video from the audio and the picture"]:::code
  post["Post the sermon to a place"]:::agent
  hide["Hide the live stream"]:::agent
  publish["Save the church's work to its repository"]:::agent
  import --> fetch
  fetch --> transcribe
  transcribe --> read
  read --> check_the_cut
  check_the_cut --> cut
  cut --> level
  read --> slide
  cut --> subtitles
  read --> posts
  level --> video
  slide --> video
  video --> post
  subtitles --> post
  posts --> post
  post --> hide
  hide --> publish
  classDef code fill:#dbeafe,stroke:#2563eb,color:#0f172a
  classDef agent fill:#fef3c7,stroke:#d97706,color:#0f172a
  classDef person fill:#d1fae5,stroke:#059669,color:#0f172a
```

Blue steps are done by code. Yellow steps are done by the agent. Green steps wait for a person.

## The steps

### 1. Import from YouTube

- **Tool:** `import-youtube`. Reads your church's YouTube playlist or channel and starts a sermon for each video, with its title, date and thumbnail. It finds the passage in the title or description. It skips videos that are private, deleted, upcoming or live now, and checks them again next time. Set the playlist or channel in the `youtube` provider's setting `import_from`. It uses the program yt-dlp, so you don't need an account.
- **Who:** code runs it.
- **Needs:** nothing.
- **Gives:** title, date, media, posts.
- **Gives when it is there to be found:** speaker, passage, description, picture.
- **Set for this step:** `place` = `stream`.

Set `import_from` in config/youtube.toml to the playlist of the church's live streams (or its channel), and set `since` in config/import-youtube.toml to the day to begin from, or every past stream is brought in. The stream is recorded as the place called "stream", so the sermon's own video can be the place called "youtube".

### 2. Fetch the recording

- **Tool:** `fetch-recording`. Downloads a sermon's recording from where it's posted, so other steps can use it. YouTube videos come through the provider `youtube` (with the program yt-dlp, and no account), and podcast episodes come through `podcast`. If the recording is somewhere else, like an audio file on your church's website, it downloads the file directly. It tells you which one it used.
- **Who:** code runs it.
- **Needs:** media.
- **Gives:** recording.
- **Set for this step:** `want` = `video`, `place` = `stream`.
- **Comes after:** Import from YouTube.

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
- **Set for this step:** `whole_service` = `True`.
- **Comes after:** Transcribe with Whisper.

### 5. Pause: Does the sermon start and end in the right place? The wor...

Does the sermon start and end in the right place? The words at each end are below, with what is cut off. If an end is off, where should it be?

- **Who:** a person. Nothing after this step happens until someone records that it is done.
- **Comes after:** Read the transcript.

For the agent: `uv run kit next` has the words at each end, kept and left out, with their times. If an end is off, move it with `uv run kit set SERMON sermon_bounds '{"start": 1680, "end": 4370}'`, and ask again.

### 6. Cut the recording to the sermon

- **Tool:** `cut-recording`. Trims a recording of the whole service down to the sermon, using the start and end found in the transcript. It adjusts the times in the transcript and the topic sections to match, so nothing has to be transcribed again. If the whole service is also posted somewhere, it saves where the sermon starts there, so the website still jumps to the right place.
- **Who:** code runs it.
- **Needs:** recording, where the sermon is (and uses, when there: transcript, sections).
- **Changes:** recording, transcript, where the sermon is, sections.
- **Comes after:** Pause: Does the sermon start and end in the right place? The wor....

### 7. Level the audio

- **Tool:** `level-audio`. Evens out the volume, so quiet sermons and loud ones play at about the same level. If the recording is a video, the picture doesn't change.
- **Who:** code runs it.
- **Needs:** recording.
- **Gives:** loudness.
- **Changes:** recording.
- **Comes after:** Cut the recording to the sermon.

### 8. Make the sermon's card

- **Tool:** `make-card`. Makes the sermon's artwork, called its card. The website, the video and your posts all use it. It shows the title, passage, speaker and date in your church's look. Normally, the agent makes a new card each week, based on what you've told it and the cards you've approved before. ChurchKit checks that every word is there and easy to read, and you approve it. You can also approve one design, and ChurchKit fills it in every week by itself. If a week doesn't fit that design, it makes a plain card and tells the person who approves it. `uv run kit design status` shows which way you're using.
- **Who:** the agent does it, following the tool's description.
- **Needs:** title (and uses, when there: passage, speaker, date).
- **Gives:** picture.
- **Comes after:** Read the transcript.

### 9. Make subtitles from the transcript

- **Tool:** `make-subtitles`. Makes captions from the transcript, and splits long sentences so they're easy to read.
- **Who:** code runs it.
- **Needs:** transcript.
- **Gives:** subtitles.
- **Comes after:** Cut the recording to the sermon.

### 10. Write the posts

- **Tool:** `write-posts`. Writes a title and description for each place you post your sermon, from the summary and the sermon's details. If the sermon has no speaker, the posts don't name anyone.
- **Who:** the agent does it, following the tool's description.
- **Needs:** title (and uses, when there: summary, transcript, speaker, passage, sections).
- **Gives:** wording.
- **Set for this step:** `places` = `['youtube']`.
- **Comes after:** Read the transcript.

### 11. Make a video from the audio and the picture

- **Tool:** `make-video`. Makes a video that shows the sermon's artwork while the audio plays, for places that only accept video. It doesn't change the audio. If your recording is already a video, it uses that.
- **Who:** code runs it.
- **Needs:** recording, picture.
- **Gives:** video.
- **Comes after:** Level the audio, Make the sermon's card.

The recording is a video already, so this only marks it as the sermon's video. It is here so the same flow works on a week when only audio was captured.

### 12. Post the sermon to a place

- **Tool:** `post`. Posts the sermon in one place, with the title and description written for it, and saves the link. Use one step for each place: YouTube, Spotify, Facebook, or another provider you've added.
- **Who:** the agent does it, following the tool's description.
- **Needs:** recording, wording (and uses, when there: video, picture, subtitles, title, date, altered or ai-made).
- **Gives:** posts.
- **Set for this step:** `place` = `youtube`.
- **Comes after:** Make a video from the audio and the picture, Make subtitles from the transcript, Write the posts.

### 13. Hide the live stream

- **Tool:** `hide-stream`. After the sermon is posted by itself, the agent hides the livestream it came from, so people find the sermon instead of the whole service. ChurchKit saves that the livestream is hidden, and the website stops playing from it.
- **Who:** the agent does it, following the tool's description.
- **Needs:** media.
- **Changes:** media.
- **Comes after:** Post the sermon to a place.

### 14. Save the church's work to its repository

- **Tool:** `save`. Saves your church's files to GitHub: sermons, services, songs, flows, settings, designs, your agent's notes, and anything in custom/. If the website needs to change, it's rebuilt afterward. It saves by `git push`, with a token, or through your agent's own connection.
- **Who:** the agent does it, following the tool's description.
- **Needs:** nothing (and uses, when there: title).
- **Comes after:** Hide the live stream.
