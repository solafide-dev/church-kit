<!-- Written by `uv run kit flows write` from live-stream.toml. Do not edit this page: change the .toml and run that again. -->

# A clean sermon video out of the live stream

The church streams its whole service to YouTube. The sermon is found in the stream, cut out, levelled, and posted as a video of its own with a card and subtitles. The stream is then hidden, and the website plays the sermon.

**What starts it:** After each service, run `uv run kit go --start`. It finds the new stream and does every step that code can do, on a home or office connection. `uv run kit next` then says what is left, and for whom.

```mermaid
flowchart TD
  import["Import from YouTube"]:::code
  fetch["Fetch the recording"]:::code
  transcribe["Transcribe with Whisper"]:::code
  read["Read the transcript"]:::agent
  check_the_cut{{"Pause: Someone is given the words at each end of the sermon, kep..."}}:::person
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

- **Tool:** `import-youtube`. Reads the church's YouTube playlist or channel and begins a record for each video: its title, date, the passage named in its title or description, its thumbnail, and where it plays. Private, deleted, upcoming and live videos are left for a later run. What it reads from is the `youtube` provider's setting `import_from`; reading YouTube is the provider's, by the program yt-dlp, with no account.
- **Who:** code runs it.
- **Needs:** nothing.
- **Gives:** title, date, media, posts.
- **Gives when it is there to be found:** speaker, passage, description, picture.
- **Set for this step:** `place` = `stream`.

Set `import_from` in config/youtube.toml to the playlist of the church's live streams (or its channel), and set `since` in config/import-youtube.toml to the day to begin from, or every past stream is brought in. The stream is recorded as the place called "stream", so the sermon's own video can be the place called "youtube".

### 2. Fetch the recording

- **Tool:** `fetch-recording`. Downloads a sermon's recording from a place it is already posted into the working folder, so other steps can work on it. A YouTube video is fetched through the provider `youtube` (by the program yt-dlp, with no account), a podcast episode's audio through `podcast`, and any other place through the provider named like it. An address that belongs to no provider, such as an audio file on the church's own site, is downloaded directly. It says which it did.
- **Who:** code runs it.
- **Needs:** media.
- **Gives:** recording.
- **Set for this step:** `want` = `video`, `place` = `stream`.
- **Comes after:** Import from YouTube.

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
- **Set for this step:** `whole_service` = `True`.
- **Comes after:** Transcribe with Whisper.

### 5. Pause: Someone is given the words at each end of the sermon, kep...

Someone is given the words at each end of the sermon, kept and left out, with their times (`uv run kit next` has them), and says whether they are right. If an end is off, move it with `uv run kit set SERMON sermon_bounds '{"start": 1680, "end": 4370}'`.

- **Who:** a person. Nothing after this step happens until someone records that it is done.
- **Comes after:** Read the transcript.

### 6. Cut the recording to the sermon

- **Tool:** `cut-recording`. Trims a recording of a whole service down to the sermon, using the start and stop that were found in the transcript. The transcript and the topic sections are moved to match, so nothing has to be transcribed again, and each place that still holds the whole service is given the offset that keeps the website's times right there.
- **Who:** code runs it.
- **Needs:** recording, where the sermon is (and uses, when there: transcript, sections).
- **Changes:** recording, transcript, where the sermon is, sections.
- **Comes after:** Pause: Someone is given the words at each end of the sermon, kep....

### 7. Level the audio

- **Tool:** `level-audio`. Brings the recording's loudness to a steady, standard level, so quiet and loud sermons play alike. Measures first, then corrects in a second pass. A video keeps its picture untouched.
- **Who:** code runs it.
- **Needs:** recording.
- **Gives:** loudness.
- **Changes:** recording.
- **Comes after:** Cut the recording to the sermon.

### 8. Make the sermon's card

- **Tool:** `make-card`. Makes the picture that stands for one sermon on the website, on its video and in a post: its title, passage, speaker and date, in the church's look (design/). The church chooses the way in design/design.toml. New each week (the way it comes): the agent makes the card for this sermon from the church's look in words and its collection of approved cards, with a picture it made or found or one of the church's own, the kit checks that every word is there and can be read, and a person says yes to it; it then joins the collection. Designed once: code fills the church's card (design/templates/card.typ) each week, once a person has said yes to the design; when the design cannot be used the kit's plain card is made in its place, and the person who approves is told. `uv run kit design status` says which it is.
- **Who:** the agent does it, following the tool's description.
- **Needs:** title (and uses, when there: passage, speaker, date).
- **Gives:** picture.
- **Comes after:** Read the transcript.

### 9. Make subtitles from the transcript

- **Tool:** `make-subtitles`. Writes a subtitle file from the transcript's timed sentences, with long sentences split into captions short enough to read.
- **Who:** code runs it.
- **Needs:** transcript.
- **Gives:** subtitles.
- **Comes after:** Cut the recording to the sermon.

### 10. Write the posts

- **Tool:** `write-posts`. Writes the title and the words to post with the sermon in each place the church posts to, from the sermon's summary and details. The words are kept with the sermon, under each place. A sermon with no speaker is posted naming no one.
- **Who:** the agent does it, following the tool's description.
- **Needs:** title (and uses, when there: summary, transcript, speaker, passage, sections).
- **Gives:** wording.
- **Set for this step:** `places` = `['youtube']`.
- **Comes after:** Read the transcript.

### 11. Make a video from the audio and the picture

- **Tool:** `make-video`. Makes a video that shows the sermon's picture for the length of its audio, for places that only take video. The audio recording is kept as it is. A recording that is already a video becomes the sermon's video as it stands.
- **Who:** code runs it.
- **Needs:** recording, picture.
- **Gives:** video.
- **Comes after:** Level the audio, Make the sermon's card.

The recording is a video already, so this only marks it as the sermon's video. It is here so the same flow works on a week when only audio was captured.

### 12. Post the sermon to a place

- **Tool:** `post`. Puts the sermon up in one place with the title and words written for that place, and brings back the link. A flow uses it once for each place: YouTube, Spotify, Facebook, or any other the church has a provider for. How the place is reached is the provider's, by the way in the church chose.
- **Who:** the agent does it, following the tool's description.
- **Needs:** recording, wording (and uses, when there: video, picture, subtitles, title, date, altered or ai-made).
- **Gives:** posts.
- **Set for this step:** `place` = `youtube`.
- **Comes after:** Make a video from the audio and the picture, Make subtitles from the transcript, Write the posts.

### 13. Hide the live stream

- **Tool:** `hide-stream`. Once the sermon is up by itself, the agent hides the live stream it was cut from, in the way this church has chosen, so people find the sermon and not the whole service. The record then notes that the stream is hidden, and the website stops playing from it.
- **Who:** the agent does it, following the tool's description.
- **Needs:** media.
- **Changes:** media.
- **Comes after:** Post the sermon to a place.

### 14. Save the church's work to its repository

- **Tool:** `save`. Sends what has changed in the church's folder (the sermon data, flows, settings, resources, the church's look in design/, the agent's notes and everything in custom/) to the church's repository, as one saved change. The website is made from it afterwards, by GitHub or by the agent. How it gets there is the repository provider's: by `git push`, by a token, or by the agent's own connection.
- **Who:** the agent does it, following the tool's description.
- **Needs:** nothing (and uses, when there: title).
- **Comes after:** Hide the live stream.
