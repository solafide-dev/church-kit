<!-- Written by `uv run kit flows write` from from-drive.toml. Do not edit this page: change the .toml and run that again. -->

# The whole week, from the church's Drive folder

To show or explain this flow to somebody, send them the picture that `uv run kit map examples/from-drive` makes. Never draw or describe it yourself.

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
  approve{{"Pause: Can this sermon go out with this title, summary, card and..."}}:::person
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

- **Tool:** `take-from-storage`. Starts a sermon from the newest recording in your church's shared folder, like a Google Drive folder. It skips recordings it has already used, so running it twice doesn't start the same sermon twice.
- **Who:** the agent does it, following the tool's description.
- **Needs:** nothing.
- **Gives:** recording.
- **Gives when it is there to be found:** date, title, speaker, passage.
- **Set for this step:** `date_when_missing` = `last-sunday`.

### 2. Level the audio

- **Tool:** `level-audio`. Evens out the volume, so quiet sermons and loud ones play at about the same level. If the recording is a video, the picture doesn't change.
- **Who:** code runs it.
- **Needs:** recording.
- **Gives:** loudness.
- **Changes:** recording.
- **Comes after:** Take in the newest recording from the church's storage.

### 3. Transcribe with Whisper

- **Tool:** `transcribe`. Turns the recording into a transcript, with the time of every sentence. It uses the Whisper speech-to-text model on this computer, with a graphics card if there is one. If the recording is very quiet, it makes a louder copy first. It tells you about long silences, very low volume, an empty channel, or two channels that cancel each other out. If Whisper skips a part, which often happens with a Scripture reading, it goes back and transcribes that part again (docs/fixing-things.md, "Words missing from a transcript").
- **Who:** code runs it.
- **Needs:** recording (and uses, when there: title, speaker, passage).
- **Gives:** transcript.
- **Comes after:** Take in the newest recording from the church's storage.

### 4. Read the transcript

- **Tool:** `read-transcript`. Reads the sermon's transcript and writes a short summary. It also picks topics from your church's list, marks which parts of the sermon cover each topic, finds the main passage, and cleans up the title. If the recording is the whole service, it finds where the sermon starts and ends. Everything comes from the transcript. It never guesses.
- **Who:** the agent does it, following the tool's description.
- **Needs:** transcript (and uses, when there: title, speaker, passage, picture).
- **Gives:** summary.
- **Gives when it is there to be found:** topics, sections, passage, topical, title, where the sermon is.
- **Set for this step:** `title_when_missing` = `write`.
- **Comes after:** Transcribe with Whisper.

When nobody gave a title with the recording, the reader writes one here, and the church sees it at the pause before anything goes out. To change it: `uv run kit set SERMON title "..."`.

### 5. Make the sermon's card

- **Tool:** `make-card`. Makes the sermon's artwork, called its card. The website, the video and your posts all use it. It shows the title, passage, speaker and date in your church's look. Normally, the agent makes a new card each week, based on what you've told it and the cards you've approved before. ChurchKit checks that every word is there and easy to read, and you approve it. You can also approve one design, and ChurchKit fills it in every week by itself. If a week doesn't fit that design, it makes a plain card and tells the person who approves it. `uv run kit design status` shows which way you're using.
- **Who:** the agent does it, following the tool's description.
- **Needs:** title (and uses, when there: passage, speaker, date).
- **Gives:** picture.
- **Comes after:** Read the transcript.

### 6. Make subtitles from the transcript

- **Tool:** `make-subtitles`. Makes captions from the transcript, and splits long sentences so they're easy to read.
- **Who:** code runs it.
- **Needs:** transcript.
- **Gives:** subtitles.
- **Comes after:** Transcribe with Whisper.

### 7. Make a video from the audio and the picture

- **Tool:** `make-video`. Makes a video that shows the sermon's artwork while the audio plays, for places that only accept video. It doesn't change the audio. If your recording is already a video, it uses that.
- **Who:** code runs it.
- **Needs:** recording, picture.
- **Gives:** video.
- **Comes after:** Level the audio, Make the sermon's card.

### 8. Write the posts

- **Tool:** `write-posts`. Writes a title and description for each place you post your sermon, from the summary and the sermon's details. If the sermon has no speaker, the posts don't name anyone.
- **Who:** the agent does it, following the tool's description.
- **Needs:** title (and uses, when there: summary, transcript, speaker, passage, sections).
- **Gives:** wording.
- **Set for this step:** `places` = `['youtube', 'spotify', 'facebook']`.
- **Comes after:** Read the transcript.

### 9. Pause: Can this sermon go out with this title, summary, card and...

Can this sermon go out with this title, summary, card and posts? If something isn't right, what should be different?

- **Who:** a person. Nothing after this step happens until someone records that it is done.
- **Comes after:** Make the sermon's card, Write the posts.

### 10. Post the sermon to a place

- **Tool:** `post`. Posts the sermon in one place, with the title and description written for it, and saves the link. Use one step for each place: YouTube, Spotify, Facebook, or another provider you've added.
- **Who:** the agent does it, following the tool's description.
- **Needs:** recording, wording (and uses, when there: video, picture, subtitles, title, date, altered or ai-made).
- **Gives:** posts.
- **Set for this step:** `place` = `youtube`.
- **Comes after:** Pause: Can this sermon go out with this title, summary, card and..., Make a video from the audio and the picture, Make subtitles from the transcript.

### 11. Post the sermon to a place

- **Tool:** `post`. Posts the sermon in one place, with the title and description written for it, and saves the link. Use one step for each place: YouTube, Spotify, Facebook, or another provider you've added.
- **Who:** the agent does it, following the tool's description.
- **Needs:** recording, wording (and uses, when there: video, picture, subtitles, title, date, altered or ai-made).
- **Gives:** posts.
- **Set for this step:** `place` = `spotify`.
- **Comes after:** Pause: Can this sermon go out with this title, summary, card and..., Level the audio.

### 12. Post the sermon to a place

- **Tool:** `post`. Posts the sermon in one place, with the title and description written for it, and saves the link. Use one step for each place: YouTube, Spotify, Facebook, or another provider you've added.
- **Who:** the agent does it, following the tool's description.
- **Needs:** recording, wording (and uses, when there: video, picture, subtitles, title, date, altered or ai-made).
- **Gives:** posts.
- **Set for this step:** `place` = `facebook`.
- **Comes after:** Pause: Can this sermon go out with this title, summary, card and..., Make a video from the audio and the picture, Make subtitles from the transcript.

### 13. Save the church's work to its repository

- **Tool:** `save`. Saves your church's files to GitHub: sermons, services, songs, flows, settings, designs, your agent's notes, and anything in custom/. If the website needs to change, it's rebuilt afterward. It saves by `git push`, with a token, or through your agent's own connection.
- **Who:** the agent does it, following the tool's description.
- **Needs:** nothing (and uses, when there: title).
- **Comes after:** Post the sermon to a place, Post the sermon to a place, Post the sermon to a place.

### 14. File the recording in the church's storage

- **Tool:** `file-in-storage`. Moves the original recording from the folder it arrived in to the folder for finished recordings, so the first folder only has the ones that still need work. It never copies or deletes a recording.
- **Who:** the agent does it, following the tool's description.
- **Needs:** recording (and uses, when there: title, posts, media).
- **Gives:** filed.
- **Comes after:** Post the sermon to a place, Post the sermon to a place, Post the sermon to a place.

Once the sermon is posted everywhere, so the recording leaves the arrivals folder only when it is out. Saving to the repository does not wait for it: if the recording cannot be moved, it stays where it is, which holds nothing up, and the step is tried again on the next run.
