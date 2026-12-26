<!-- Written by `uv run kit flows write` from from-drive.toml. Do not edit this page: change the .toml and run that again. -->

# The whole week, from the church's Drive folder

Sunday's recording is dropped into a folder in the church's Google Drive. The newest one is taken in from there; it is levelled, transcribed and read; a card, a video, subtitles and posts are made; the church says yes; it goes up everywhere the church posts and onto the website; and the recording is moved to the done folder.

**What starts it:** Once the recording is in the folder, run `uv run kit start from-drive`. It takes in the newest recording not yet taken in. Then `uv run kit go` does every step code can do, and `uv run kit next` says what is waiting for the agent or for a person.

```mermaid
flowchart TD
  take_in["Take in the newest recording from the church's storage"]:::agent
  level["Level the audio"]:::code
  transcribe["Transcribe with Whisper"]:::code
  read["Read the transcript"]:::agent
  slide["Make the sermon's card"]:::agent
  subtitles["Make subtitles from the transcript"]:::code
  video["Make a video from the audio and the picture"]:::code
  posts["Write the posts"]:::agent
  approve{{"Pause: Someone from the church looks at the title, the summary,..."}}:::person
  youtube["Post the sermon to a place"]:::agent
  spotify["Post the sermon to a place"]:::agent
  facebook["Post the sermon to a place"]:::agent
  publish["Save the church's work to its repository"]:::agent
  file["File the recording in the church's storage"]:::agent
  take_in --> level
  take_in --> transcribe
  transcribe --> read
  read --> slide
  transcribe --> subtitles
  level --> video
  slide --> video
  read --> posts
  slide --> approve
  posts --> approve
  approve --> youtube
  video --> youtube
  subtitles --> youtube
  approve --> spotify
  level --> spotify
  approve --> facebook
  video --> facebook
  subtitles --> facebook
  youtube --> publish
  spotify --> publish
  facebook --> publish
  youtube --> file
  spotify --> file
  facebook --> file
  classDef code fill:#dbeafe,stroke:#2563eb,color:#0f172a
  classDef agent fill:#fef3c7,stroke:#d97706,color:#0f172a
  classDef person fill:#d1fae5,stroke:#059669,color:#0f172a
```

Blue steps are done by code. Yellow steps are done by the agent. Green steps wait for a person.

## The steps

### 1. Take in the newest recording from the church's storage

- **Tool:** `take-from-storage`. Begins a sermon from the newest recording in the folder the church's recordings arrive in, such as a Google Drive folder the person who records drops each week's file into. A recording already taken in is left out, so running it twice begins nothing twice. How the folder is reached is the storage provider's, by the way in the church chose.
- **Who:** the agent does it, following the tool's description.
- **Needs:** nothing.
- **Gives:** recording.
- **Gives when it is there to be found:** date, title, speaker, passage.
- **Set for this step:** `date_when_missing` = `last-sunday`.

### 2. Level the audio

- **Tool:** `level-audio`. Brings the recording's loudness to a steady, standard level, so quiet and loud sermons play alike. Measures first, then corrects in a second pass. A video keeps its picture untouched.
- **Who:** code runs it.
- **Needs:** recording.
- **Gives:** loudness.
- **Changes:** recording.
- **Comes after:** Take in the newest recording from the church's storage.

### 3. Transcribe with Whisper

- **Tool:** `transcribe`. Turns the recording into a transcript of timed sentences, with the Whisper speech-to-text model running on this machine. Uses a graphics card when there is one, and the processor otherwise. It reads the recording in order, each part with the text before it. A very quiet recording is made louder first, in a copy, and a long silence, a recording far too quiet, an empty channel or two channels that cancel each other is said. Where Whisper leaves a stretch of sound without words, often a reading of Scripture, it transcribes that stretch again on its own, and a long one between songs once more for what is said there (docs/fixing-things.md, "Words missing from a transcript").
- **Who:** code runs it.
- **Needs:** recording (and uses, when there: title, speaker, passage).
- **Gives:** transcript.
- **Comes after:** Take in the newest recording from the church's storage.

### 4. Read the transcript

- **Tool:** `read-transcript`. Reads the sermon's transcript and writes a short summary, tags it with topics from the church's list, marks the stretches that teach on a topic, names the passage it is preached from, and tidies the title. For a recording of a whole service it also finds where the sermon starts and stops. Everything comes from the transcript; nothing is guessed.
- **Who:** the agent does it, following the tool's description.
- **Needs:** transcript (and uses, when there: title, speaker, passage, picture).
- **Gives:** summary.
- **Gives when it is there to be found:** topics, sections, passage, topical, title, where the sermon is.
- **Set for this step:** `title_when_missing` = `write`.
- **Comes after:** Transcribe with Whisper.

When nobody gave a title with the recording, the reader writes one here, and the church sees it at the pause before anything goes out. To change it: `uv run kit set SERMON title "..."`.

### 5. Make the sermon's card

- **Tool:** `make-card`. Makes the picture that stands for one sermon on the website, on its video and in a post: its title, passage, speaker and date, in the church's look (design/). The church chooses the way in design/design.toml. New each week (the way it comes): the agent makes the card for this sermon from the church's look in words and its collection of approved cards, with a picture it made or found or one of the church's own, the kit checks that every word is there and can be read, and a person says yes to it; it then joins the collection. Designed once: code fills the church's card (design/templates/card.typ) each week, once a person has said yes to the design; when the design cannot be used the kit's plain card is made in its place, and the person who approves is told. `uv run kit design status` says which it is.
- **Who:** the agent does it, following the tool's description.
- **Needs:** title (and uses, when there: passage, speaker, date).
- **Gives:** picture.
- **Comes after:** Read the transcript.

### 6. Make subtitles from the transcript

- **Tool:** `make-subtitles`. Writes a subtitle file from the transcript's timed sentences, with long sentences split into captions short enough to read.
- **Who:** code runs it.
- **Needs:** transcript.
- **Gives:** subtitles.
- **Comes after:** Transcribe with Whisper.

### 7. Make a video from the audio and the picture

- **Tool:** `make-video`. Makes a video that shows the sermon's picture for the length of its audio, for places that only take video. The audio recording is kept as it is. A recording that is already a video becomes the sermon's video as it stands.
- **Who:** code runs it.
- **Needs:** recording, picture.
- **Gives:** video.
- **Comes after:** Level the audio, Make the sermon's card.

### 8. Write the posts

- **Tool:** `write-posts`. Writes the title and the words to post with the sermon in each place the church posts to, from the sermon's summary and details. The words are kept with the sermon, under each place. A sermon with no speaker is posted naming no one.
- **Who:** the agent does it, following the tool's description.
- **Needs:** title (and uses, when there: summary, transcript, speaker, passage, sections).
- **Gives:** wording.
- **Set for this step:** `places` = `['youtube', 'spotify', 'facebook']`.
- **Comes after:** Read the transcript.

### 9. Pause: Someone from the church looks at the title, the summary,...

Someone from the church looks at the title, the summary, the card and the posts, and says they can go out.

- **Who:** a person. Nothing after this step happens until someone records that it is done.
- **Comes after:** Make the sermon's card, Write the posts.

### 10. Post the sermon to a place

- **Tool:** `post`. Puts the sermon up in one place with the title and words written for that place, and brings back the link. A flow uses it once for each place: YouTube, Spotify, Facebook, or any other the church has a provider for. How the place is reached is the provider's, by the way in the church chose.
- **Who:** the agent does it, following the tool's description.
- **Needs:** recording, wording (and uses, when there: video, picture, subtitles, title, date, altered or ai-made).
- **Gives:** posts.
- **Set for this step:** `place` = `youtube`.
- **Comes after:** Pause: Someone from the church looks at the title, the summary,..., Make a video from the audio and the picture, Make subtitles from the transcript.

### 11. Post the sermon to a place

- **Tool:** `post`. Puts the sermon up in one place with the title and words written for that place, and brings back the link. A flow uses it once for each place: YouTube, Spotify, Facebook, or any other the church has a provider for. How the place is reached is the provider's, by the way in the church chose.
- **Who:** the agent does it, following the tool's description.
- **Needs:** recording, wording (and uses, when there: video, picture, subtitles, title, date, altered or ai-made).
- **Gives:** posts.
- **Set for this step:** `place` = `spotify`.
- **Comes after:** Pause: Someone from the church looks at the title, the summary,..., Level the audio.

### 12. Post the sermon to a place

- **Tool:** `post`. Puts the sermon up in one place with the title and words written for that place, and brings back the link. A flow uses it once for each place: YouTube, Spotify, Facebook, or any other the church has a provider for. How the place is reached is the provider's, by the way in the church chose.
- **Who:** the agent does it, following the tool's description.
- **Needs:** recording, wording (and uses, when there: video, picture, subtitles, title, date, altered or ai-made).
- **Gives:** posts.
- **Set for this step:** `place` = `facebook`.
- **Comes after:** Pause: Someone from the church looks at the title, the summary,..., Make a video from the audio and the picture, Make subtitles from the transcript.

### 13. Save the church's work to its repository

- **Tool:** `save`. Sends what has changed in the church's folder (the sermon data, flows, settings, resources, the church's look in design/, the agent's notes and everything in custom/) to the church's repository, as one saved change. The website is made from it afterwards, by GitHub or by the agent. How it gets there is the repository provider's: by `git push`, by a token, or by the agent's own connection.
- **Who:** the agent does it, following the tool's description.
- **Needs:** nothing (and uses, when there: title).
- **Comes after:** Post the sermon to a place, Post the sermon to a place, Post the sermon to a place.

### 14. File the recording in the church's storage

- **Tool:** `file-in-storage`. Moves the sermon's original recording out of the folder it arrived in, into the folder for recordings that are done, so the arrivals folder holds only what is still to do. It is moved, never copied or deleted. How the folder is reached is the storage provider's, by the way in the church chose.
- **Who:** the agent does it, following the tool's description.
- **Needs:** recording (and uses, when there: title, posts, media).
- **Gives:** filed.
- **Comes after:** Post the sermon to a place, Post the sermon to a place, Post the sermon to a place.

Once the sermon is posted everywhere, so the recording leaves the arrivals folder only when it is out. Saving to the repository does not wait for it: if the recording cannot be moved, it stays where it is, which holds nothing up, and the step is tried again on the next run.
