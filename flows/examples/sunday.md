<!-- Written by `uv run kit flows write` from sunday.toml. Do not edit this page: change the .toml and run that again. -->

# Sunday, begun days before

To show or explain this flow to somebody, send them the picture that `uv run kit map examples/sunday` makes. Never draw or describe it yourself.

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
  approve{{"Pause: Can this sermon go out with this title, summary, card and..."}}:::person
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

- **Tool:** `plan`. Starts a sermon before it's preached. You only need the date. Add the title, speaker and passage if you know them. ChurchKit never replaces what you enter here.
- **Who:** a person hands something over, and the kit files it.
- **Needs:** nothing.
- **Gives:** date.
- **Gives when it is there to be found:** title, speaker, passage.

### 2. Make the sermon's card

- **Tool:** `make-card`. Makes the sermon's artwork, called its card. The website, the video and your posts all use it. It shows the title, passage, speaker and date in your church's look. Normally, the agent makes a new card each week, based on what you've told it and the cards you've approved before. ChurchKit checks that every word is there and easy to read, and you approve it. You can also approve one design, and ChurchKit fills it in every week by itself. If a week doesn't fit that design, it makes a plain card and tells the person who approves it. `uv run kit design status` shows which way you're using.
- **Who:** the agent does it, following the tool's description.
- **Needs:** title (and uses, when there: passage, speaker, date).
- **This church also insists on:** passage, speaker.
- **Gives:** picture.
- **Comes after:** Plan a sermon.

A card can be made from a title alone. This church wants the passage and the speaker on every card, so it waits for them. Take a piece out of `needs` if a sermon may go without it.

### 3. Hand over the recording

- **Tool:** `hand-over`. Adds the recording to a sermon that you started planning before it was preached. Any step that needs the recording waits for this one.
- **Who:** a person hands something over, and the kit files it.
- **Needs:** date.
- **Gives:** recording.
- **Comes after:** Plan a sermon.

### 4. Level the audio

- **Tool:** `level-audio`. Evens out the volume, so quiet sermons and loud ones play at about the same level. If the recording is a video, the picture doesn't change.
- **Who:** code runs it.
- **Needs:** recording.
- **Gives:** loudness.
- **Changes:** recording.
- **Comes after:** Hand over the recording.

### 5. Transcribe with Whisper

- **Tool:** `transcribe`. Turns the recording into a transcript, with the time of every sentence. It uses the Whisper speech-to-text model on this computer, with a graphics card if there is one. If the recording is very quiet, it makes a louder copy first. It tells you about long silences, very low volume, an empty channel, or two channels that cancel each other out. If Whisper skips a part, which often happens with a Scripture reading, it goes back and transcribes that part again (docs/fixing-things.md, "Words missing from a transcript").
- **Who:** code runs it.
- **Needs:** recording (and uses, when there: title, speaker, passage).
- **Gives:** transcript.
- **Comes after:** Hand over the recording.

### 6. Read the transcript

- **Tool:** `read-transcript`. Reads the sermon's transcript and writes a short summary. It also picks topics from your church's list, marks which parts of the sermon cover each topic, finds the main passage, and cleans up the title. If the recording is the whole service, it finds where the sermon starts and ends. Everything comes from the transcript. It never guesses.
- **Who:** the agent does it, following the tool's description.
- **Needs:** transcript (and uses, when there: title, speaker, passage, picture).
- **Gives:** summary.
- **Gives when it is there to be found:** topics, sections, passage, topical, title, where the sermon is.
- **Comes after:** Transcribe with Whisper.

### 7. Make subtitles from the transcript

- **Tool:** `make-subtitles`. Makes captions from the transcript, and splits long sentences so they're easy to read.
- **Who:** code runs it.
- **Needs:** transcript.
- **Gives:** subtitles.
- **Comes after:** Transcribe with Whisper.

### 8. Make a video from the audio and the picture

- **Tool:** `make-video`. Makes a video that shows the sermon's artwork while the audio plays, for places that only accept video. It doesn't change the audio. If your recording is already a video, it uses that.
- **Who:** code runs it.
- **Needs:** recording, picture.
- **Gives:** video.
- **Comes after:** Level the audio, Make the sermon's card.

The levelling changes the recording, so the video is told to come after it. It waits for the card by itself, because it needs a picture.

### 9. Write the posts

- **Tool:** `write-posts`. Writes a title and description for each place you post your sermon, from the summary and the sermon's details. If the sermon has no speaker, the posts don't name anyone.
- **Who:** the agent does it, following the tool's description.
- **Needs:** title (and uses, when there: summary, transcript, speaker, passage, sections).
- **Gives:** wording.
- **Set for this step:** `places` = `['youtube', 'spotify', 'facebook']`.
- **Comes after:** Read the transcript.

### 10. Pause: Can this sermon go out with this title, summary, card and...

Can this sermon go out with this title, summary, card and posts? If something isn't right, what should be different?

- **Who:** a person. Nothing after this step happens until someone records that it is done.
- **Comes after:** Make the sermon's card, Write the posts.

### 11. Post the sermon to a place

- **Tool:** `post`. Posts the sermon in one place, with the title and description written for it, and saves the link. Use one step for each place: YouTube, Spotify, Facebook, or another provider you've added.
- **Who:** the agent does it, following the tool's description.
- **Needs:** recording, wording (and uses, when there: video, picture, subtitles, title, date, altered or ai-made).
- **Gives:** posts.
- **Set for this step:** `place` = `youtube`.
- **Comes after:** Pause: Can this sermon go out with this title, summary, card and..., Make a video from the audio and the picture, Make subtitles from the transcript.

### 12. Post the sermon to a place

- **Tool:** `post`. Posts the sermon in one place, with the title and description written for it, and saves the link. Use one step for each place: YouTube, Spotify, Facebook, or another provider you've added.
- **Who:** the agent does it, following the tool's description.
- **Needs:** recording, wording (and uses, when there: video, picture, subtitles, title, date, altered or ai-made).
- **Gives:** posts.
- **Set for this step:** `place` = `spotify`.
- **Comes after:** Pause: Can this sermon go out with this title, summary, card and..., Level the audio.

### 13. Post the sermon to a place

- **Tool:** `post`. Posts the sermon in one place, with the title and description written for it, and saves the link. Use one step for each place: YouTube, Spotify, Facebook, or another provider you've added.
- **Who:** the agent does it, following the tool's description.
- **Needs:** recording, wording (and uses, when there: video, picture, subtitles, title, date, altered or ai-made).
- **Gives:** posts.
- **Set for this step:** `place` = `facebook`.
- **Comes after:** Pause: Can this sermon go out with this title, summary, card and..., Make a video from the audio and the picture, Make subtitles from the transcript.

### 14. Save the church's work to its repository

- **Tool:** `save`. Saves your church's files to GitHub: sermons, services, songs, flows, settings, designs, your agent's notes, and anything in custom/. If the website needs to change, it's rebuilt afterward. It saves by `git push`, with a token, or through your agent's own connection.
- **Who:** the agent does it, following the tool's description.
- **Needs:** nothing (and uses, when there: title).
- **Comes after:** Post the sermon to a place, Post the sermon to a place, Post the sermon to a place.
