<!-- Written by `uv run kit flows write` from sunday.toml. Do not edit this page: change the .toml and run that again. -->

# Sunday, begun days before

A sermon begins at its date, before it is preached. Each job is done as soon as what it needs is there: the card when the title is known, the transcript and the video when the recording arrives. The church says yes once, and it goes up everywhere the church posts, and onto the website.

**What starts it:** As soon as the church knows of a Sunday, run `uv run kit start sunday --date 2027-01-03`, with whatever else is known. Whenever something new is known or handed over, `uv run kit go` does what can now be done, and `uv run kit next` says what is still to be asked for.

**A person is asked for:** title, passage, speaker.

```mermaid
flowchart TD
  plan["Plan a sermon"]:::person
  slide["Make the sermon's card"]:::agent
  recording["Hand over the recording"]:::person
  level["Level the audio"]:::code
  transcribe["Transcribe with Whisper"]:::code
  read["Read the transcript"]:::agent
  subtitles["Make subtitles from the transcript"]:::code
  video["Make a video from the audio and the picture"]:::code
  posts["Write the posts"]:::agent
  approve{{"Pause: Someone from the church looks at the title, the summary,..."}}:::person
  youtube["Post the sermon to a place"]:::agent
  spotify["Post the sermon to a place"]:::agent
  facebook["Post the sermon to a place"]:::agent
  publish["Save the church's work to its repository"]:::agent
  plan --> slide
  plan --> recording
  recording --> level
  recording --> transcribe
  transcribe --> read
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
  classDef code fill:#dbeafe,stroke:#2563eb,color:#0f172a
  classDef agent fill:#fef3c7,stroke:#d97706,color:#0f172a
  classDef person fill:#d1fae5,stroke:#059669,color:#0f172a
```

Blue steps are done by code. Yellow steps are done by the agent. Green steps wait for a person.

## The steps

### 1. Plan a sermon

- **Tool:** `plan`. Begins a sermon's record before the sermon is preached, from what a person says: the day, and the title, speaker and passage when they are known. Nothing is recorded yet. What is given here is a person's word, and no tool replaces it.
- **Who:** a person hands something over, and the kit files it.
- **Needs:** nothing.
- **Gives:** date.
- **Gives when it is there to be found:** title, speaker, passage.

### 2. Make the sermon's card

- **Tool:** `make-card`. Makes the picture that stands for one sermon on the website, on its video and in a post: its title, passage, speaker and date, in the church's look (design/). The church chooses the way in design/design.toml. New each week (the way it comes): the agent makes the card for this sermon from the church's look in words and its collection of approved cards, with a picture it made or found or one of the church's own, the kit checks that every word is there and can be read, and a person says yes to it; it then joins the collection. Designed once: code fills the church's card (design/templates/card.typ) each week, once a person has said yes to the design; when the design cannot be used the kit's plain card is made in its place, and the person who approves is told. `uv run kit design status` says which it is.
- **Who:** the agent does it, following the tool's description.
- **Needs:** title (and uses, when there: passage, speaker, date).
- **This church also insists on:** passage, speaker.
- **Gives:** picture.
- **Comes after:** Plan a sermon.

A card can be made from a title alone. This church wants the passage and the speaker on every card, so it waits for them. Take a piece out of `needs` if a sermon may go without it.

### 3. Hand over the recording

- **Tool:** `hand-over`. Takes the recording of a sermon that was planned before it was preached, and files it with that sermon. The steps that need a recording wait for this one.
- **Who:** a person hands something over, and the kit files it.
- **Needs:** date.
- **Gives:** recording.
- **Comes after:** Plan a sermon.

### 4. Level the audio

- **Tool:** `level-audio`. Brings the recording's loudness to a steady, standard level, so quiet and loud sermons play alike. Measures first, then corrects in a second pass. A video keeps its picture untouched.
- **Who:** code runs it.
- **Needs:** recording.
- **Gives:** loudness.
- **Changes:** recording.
- **Comes after:** Hand over the recording.

### 5. Transcribe with Whisper

- **Tool:** `transcribe`. Turns the recording into a transcript of timed sentences, with the Whisper speech-to-text model running on this machine. Uses a graphics card when there is one, and the processor otherwise. It reads the recording in order, each part with the text before it. A very quiet recording is made louder first, in a copy, and a long silence, a recording far too quiet, an empty channel or two channels that cancel each other is said. Where Whisper leaves a stretch of sound without words, often a reading of Scripture, it transcribes that stretch again on its own, and a long one between songs once more for what is said there (docs/fixing-things.md, "Words missing from a transcript").
- **Who:** code runs it.
- **Needs:** recording (and uses, when there: title, speaker, passage).
- **Gives:** transcript.
- **Comes after:** Hand over the recording.

### 6. Read the transcript

- **Tool:** `read-transcript`. Reads the sermon's transcript and writes a short summary, tags it with topics from the church's list, marks the stretches that teach on a topic, names the passage it is preached from, and tidies the title. For a recording of a whole service it also finds where the sermon starts and stops. Everything comes from the transcript; nothing is guessed.
- **Who:** the agent does it, following the tool's description.
- **Needs:** transcript (and uses, when there: title, speaker, passage, picture).
- **Gives:** summary.
- **Gives when it is there to be found:** topics, sections, passage, topical, title, where the sermon is.
- **Comes after:** Transcribe with Whisper.

### 7. Make subtitles from the transcript

- **Tool:** `make-subtitles`. Writes a subtitle file from the transcript's timed sentences, with long sentences split into captions short enough to read.
- **Who:** code runs it.
- **Needs:** transcript.
- **Gives:** subtitles.
- **Comes after:** Transcribe with Whisper.

### 8. Make a video from the audio and the picture

- **Tool:** `make-video`. Makes a video that shows the sermon's picture for the length of its audio, for places that only take video. The audio recording is kept as it is. A recording that is already a video becomes the sermon's video as it stands.
- **Who:** code runs it.
- **Needs:** recording, picture.
- **Gives:** video.
- **Comes after:** Level the audio, Make the sermon's card.

The levelling changes the recording, so the video is told to come after it. It waits for the card by itself, because it needs a picture.

### 9. Write the posts

- **Tool:** `write-posts`. Writes the title and the words to post with the sermon in each place the church posts to, from the sermon's summary and details. The words are kept with the sermon, under each place. A sermon with no speaker is posted naming no one.
- **Who:** the agent does it, following the tool's description.
- **Needs:** title (and uses, when there: summary, transcript, speaker, passage, sections).
- **Gives:** wording.
- **Set for this step:** `places` = `['youtube', 'spotify', 'facebook']`.
- **Comes after:** Read the transcript.

### 10. Pause: Someone from the church looks at the title, the summary,...

Someone from the church looks at the title, the summary, the card and the posts, and says they can go out.

- **Who:** a person. Nothing after this step happens until someone records that it is done.
- **Comes after:** Make the sermon's card, Write the posts.

### 11. Post the sermon to a place

- **Tool:** `post`. Puts the sermon up in one place with the title and words written for that place, and brings back the link. A flow uses it once for each place: YouTube, Spotify, Facebook, or any other the church has a provider for. How the place is reached is the provider's, by the way in the church chose.
- **Who:** the agent does it, following the tool's description.
- **Needs:** recording, wording (and uses, when there: video, picture, subtitles, title, date, altered or ai-made).
- **Gives:** posts.
- **Set for this step:** `place` = `youtube`.
- **Comes after:** Pause: Someone from the church looks at the title, the summary,..., Make a video from the audio and the picture, Make subtitles from the transcript.

### 12. Post the sermon to a place

- **Tool:** `post`. Puts the sermon up in one place with the title and words written for that place, and brings back the link. A flow uses it once for each place: YouTube, Spotify, Facebook, or any other the church has a provider for. How the place is reached is the provider's, by the way in the church chose.
- **Who:** the agent does it, following the tool's description.
- **Needs:** recording, wording (and uses, when there: video, picture, subtitles, title, date, altered or ai-made).
- **Gives:** posts.
- **Set for this step:** `place` = `spotify`.
- **Comes after:** Pause: Someone from the church looks at the title, the summary,..., Level the audio.

### 13. Post the sermon to a place

- **Tool:** `post`. Puts the sermon up in one place with the title and words written for that place, and brings back the link. A flow uses it once for each place: YouTube, Spotify, Facebook, or any other the church has a provider for. How the place is reached is the provider's, by the way in the church chose.
- **Who:** the agent does it, following the tool's description.
- **Needs:** recording, wording (and uses, when there: video, picture, subtitles, title, date, altered or ai-made).
- **Gives:** posts.
- **Set for this step:** `place` = `facebook`.
- **Comes after:** Pause: Someone from the church looks at the title, the summary,..., Make a video from the audio and the picture, Make subtitles from the transcript.

### 14. Save the church's work to its repository

- **Tool:** `save`. Sends what has changed in the church's folder (the sermon data, flows, settings, resources, the church's look in design/, the agent's notes and everything in custom/) to the church's repository, as one saved change. The website is made from it afterwards, by GitHub or by the agent. How it gets there is the repository provider's: by `git push`, by a token, or by the agent's own connection.
- **Who:** the agent does it, following the tool's description.
- **Needs:** nothing (and uses, when there: title).
- **Comes after:** Post the sermon to a place, Post the sermon to a place, Post the sermon to a place.
