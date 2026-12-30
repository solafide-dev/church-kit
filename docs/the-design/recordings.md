# Recordings and transcripts

A recording is where most of a sermon comes from: the transcript, the summary, the video, the clips. This page says how one comes in, how ChurchKit knows it again, and what's done with it.

> **Carried over.** This is how it is today, with the names of this design. We haven't gone over it for The Design yet, except where it says so.
>
> **Open:** [What's still missing about recordings and clips?](open-questions.md#recordings)

## How a recording comes in

| From | How | Tool |
| --- | --- | --- |
| A folder where someone puts it each week | ChurchKit looks there | `take-in-recording` |
| A person, in the chat | The agent gives it to the sermon | None. It's a field like any other |
| Where the church has already posted it | ChurchKit finds the sermons there, and downloads one when it's needed | `import-sermons`, `get-recording` |
| A hard drive with years of recordings | ChurchKit reads the names of the files | `import-recordings` |

ChurchKit works on a copy in `work/`. The original isn't changed. After the sermon is posted, `file-recording` moves the original from the folder for new recordings to the one for finished ones. It never copies or deletes it.

### Known by what's in it

The same file name can come every week: "Sunday service.mp3". So a recording is known by its **fingerprint**, a mark of everything that's in the file. The same recording never begins a second sermon, and a new one with an old name isn't taken for last week's.

A sermon that was posted is also known by the id that the website gave it.

### Where the details come from

| Detail | Where it can come from, in this order |
| --- | --- |
| **Date** | A person. The name of the file. The website it was posted on |
| **Title** | A person. The name of the file. The order of service. The sermon's picture. The website it was posted on. The sermon itself, if the church lets `write-summary` make one up |
| **Passage** | A person. The name of the file. The order of service. The transcript. The website it was posted on |
| **Speaker** | A person. The name of the file. The order of service. The website it was posted on. The church's usual preacher, if the tool has that setting |

**A sermon can have no speaker.** Then nothing names anyone: not the picture, the summary, the posts or the website.

If a step could still find a detail, ChurchKit waits for that step before it asks a person.

> **Open:** [When does ChurchKit ask for something that a step might still find?](open-questions.md#ask-when)

## Several copies, one clock

The same sermon can exist in many places: the livestream of the whole service, the video of the sermon, the podcast. `sermon.media` has a line for each copy:

```json as=sermon.media
[
  { "id": "stream", "at": "main-channel", "kind": "video", "link": "https://www.youtube.com/watch?v=abc123XYZ_0", "id_there": "abc123XYZ_0", "duration": 5402.0, "sermon_bounds": { "start": 1680, "end": 4092.5 }, "play": false },
  { "id": "video", "at": "main-channel", "kind": "video", "link": "https://www.youtube.com/watch?v=def456XYZ_0", "id_there": "def456XYZ_0", "duration": 2412.5, "sermon_bounds": { "start": 0, "end": 2412.5 } }
]
```

- **Every time is in seconds.** The transcript, the sections, the subtitles and a clip's stretch all count on one copy, which the transcript names in `timed_on`.
- **Each copy says where the sermon is in it,** in its own seconds. For any other copy, ChurchKit adds the difference between the two starts. That's how a click on a sentence of the transcript plays the right moment, no matter which copy is playing.
- **`play: false`** keeps the website from playing a copy.

## Transcribing

A transcriber turns sound into words. It makes mistakes that can be found by a program, so there's more to it than one run:

1. **The sound is measured.** If it's very quiet, the transcriber hears a louder copy. If two channels cancel each other out, it hears one of them. The recording itself isn't changed.
2. **It's heard in order,** each part with the words before it.
3. **Every stretch of 2 seconds or more with sound and no words is heard again.** Whisper often skips a reading from Scripture.
4. **Where two parts met in the middle of a sentence,** those seconds are heard again.
5. **A stretch of 20 seconds that still has no words is heard once more,** with less filtering. Singing is left out.
6. **Lines that were made up over silence, or said over and over, are taken out.** The transcript says which, in `invented`, and they can be put back.
7. **Forty words without a period are read again,** only for the punctuation. No word changes.

The transcriber gets no hints, not even the church's name, because a hint makes it skip sentences. A church can try one with `churchkit transcript try --hint`.

An hour of sound takes about 40 minutes on a computer with 4 processors, 22 with 12, and a few minutes with a graphics card.

> **Open:** [Which part of transcribing is the provider's, and which is ChurchKit's?](open-questions.md#transcriber-parts)

### What it notices

These are told to whoever says yes to something of this sermon. They never stop anything.

| What | When it says so |
| --- | --- |
| A long silence | 30 seconds at the start or the end, 60 in the middle |
| Far too quiet | The loud parts are below -35 dB |
| One channel is empty | It's 40 dB below the other |
| Two channels cancel each other | They lose 20 dB when they're put together |
| The transcript is in bits | 30 sentences in a row are broken |
| The recording says that it was made with AI | In its first or last 90 seconds, and `sermon.ai_content` is empty |

### Correcting a word

No program finds a name that was misheard. A person does: "The transcript says Colossus."

```text
churchkit transcript correct sermon/2026-03-08-the-good-shepherd --from "Colossus" --to "Colossians"
```

It changes that word wherever it stands, or only at a time that's given. From then on, the transcript is a person's. Nothing replaces it. The subtitles are made again, and the summary isn't.

> **Open:** [How is one wrong word in a transcript corrected?](open-questions.md#corrections)

### Transcribing again

ChurchKit never does it by itself, not even after an update. When someone asks for it, the new transcript is compared with the old one, word by word. If little has changed, the summary and the topics stay. If more than 5 words in 100 have changed, or 100 in one place, whatever the agent wrote from it is written again. What a person wrote stays.

## The sermon in a recording of the whole service

A church that records the whole service has a sermon somewhere in the middle.

```mermaid
flowchart TD
  t["Transcribe the whole recording"]
  f["<b>write-summary</b> says where the sermon<br>starts and ends"]
  y{"A person sees the words<br>at each end"}
  c["<b>cut-recording</b> cuts it"]
  r["Level, subtitles, video"]

  t --> f
  f --> y
  y -->|yes| c
  y -->|"it starts earlier"| f
  c --> r
```

- **What a person is shown is words, and not times:** the last 12 words that are left out and the first 12 that are kept, and the same at the end. If there's a song or no pause there, it says so.
- **An answer of under 5 minutes isn't taken.** That's more often a reading or a song.
- **After the cut, everything counts from the new start:** the sentences, the sections, and where the sermon is in the longer copies.
- **It can be cut again.** What was left out is kept, so a new start or end takes no new transcript, and corrections stay.
- **A sermon that's posted already isn't cut again,** unless someone says so.

Then the church's own video goes up, and `hide-post` can hide the livestream. Some churches keep the whole service up on purpose, so the church is asked once.

> **Open:** [Who says yes to a cut, and what do they see?](open-questions.md#cut-yes)

## Sound, subtitles and video

| Tool | What it does, exactly |
| --- | --- |
| `level-audio` | -16 LUFS, a peak of -1.5 dBTP, a range of 11 LU, 160 kbit a second, in two passes. A silent recording is refused |
| `make-subtitles` | An `srt` file, 42 characters on a line at most, and 2 lines at one time. A longer sentence is split, and shares its time by length |
| `make-video` | 1920 by 1080, 30 frames a second, a full frame at least every 10 seconds. If it isn't as long as the sound, by more than 2 seconds, it has failed. An hour of sound takes 10 to 40 minutes |
| `grab-frame` | The picture at 3 seconds |

Each number is a setting. [The list of tools](tool-list.md) has them all.

> **Open:** [Is the evened-out sound a field of its own?](open-questions.md#leveled)

## Hundreds of old sermons

- **Three first.** Then the church looks at them, and the rest comes in small batches.
- **What a sermon already has isn't made again.** An old sermon with a transcript doesn't need its recording, so nothing is downloaded.
- **`since`** leaves out everything from before a day. It's set before the first run of a flow that posts. Otherwise, every old episode gets a video.
- **This Sunday's sermon goes first,** no matter how many old ones are waiting.
