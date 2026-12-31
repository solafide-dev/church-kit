# Recordings and transcripts

A recording is where most of a sermon comes from: the transcript, the summary, the video, the clips. This page says how one comes in, how ChurchKit knows it again, and what's done with it.

**Decided on this page:**

- Bringing a recording in is called **ingest**. It works one way, wherever the recording comes from, and a skill teaches it.
- `ingest-recording` is a tool like any other. Every provider that has recordings can offer it, and a church can add one.
- If ChurchKit can't tell which sermon a recording belongs to, it asks.
- The evened-out sound is a field of its own, `sermon.leveled`. The recording stays as it is.
- The recording, the evened-out sound and the video are deleted seven days after everything has been posted. A church that wants copies sends them somewhere.
- A church with an unusual setup handles it with flows of its own. ChurchKit isn't built for every rare case.

> **Carried over.** The rest is how it is today, with the names of this design. We haven't gone over it for The Design yet. New in it: `find-sermon` as a tool of its own, and that corrected words come back after a new transcript.
>
> **Open:** [What's still missing about recordings and clips?](open-questions.md#recordings)

## How a recording comes in

There's one tool for it, [`ingest-recording`](tool-list.md#ingest-recording), and each source is a provider that offers it:

| From | Tool |
| --- | --- |
| A folder on this computer, also one that Dropbox keeps up to date | `folder.ingest-recording` |
| A file that someone hands over, in the chat or by email | The same, with the setting `file` |
| Years of old recordings on a hard drive | The same, with the setting `folder` |
| Google Drive | `drive.ingest-recording` |
| The church's YouTube channel | `youtube-public.ingest-recording` |
| The church's podcast | `podcast.ingest-recording` |

If nothing brings it, a person is asked: [with a step that does that](approvals.md#asking-for-something-thats-missing), or when [a step has waited too long](approvals.md#when-a-step-needs-help).

**A provider only does two things:** it says what's there, and it gets one of them. ChurchKit does the rest, and it's the same for all of them. That's why a church can add a source without thinking about sermons, dates or files that came twice. [Here's one for Dropbox](tools.md#a-new-source-for-recordings).

**It goes through a whole folder by itself.** The agent doesn't take one file after the other. It only gets the ones that need an answer.

### Which sermon it goes to

**In a flow, the step takes only the recording of the sermon that the flow is about.** If it sees one that belongs to another sermon, and that one has none yet, it says so, and the agent asks whether to go on with that sermon. If the flow was started with [`--record new`](flows.md#which-record-it-works-on), the step takes one that's new, and begins its sermon. By itself, or in a flow for the church as a whole, the tool takes everything that's new. How ChurchKit decides is always the same:

1. **It's here already:** it's skipped.
2. **It belongs to one sermon that has no recording yet:** it goes there.
3. **It belongs to none:** it begins a new sermon.
4. **ChurchKit can't tell:** it asks, and lists the ones that it could be.

What it goes by, in this order:

- **What someone said** when they handed it over, after [they've confirmed it](approvals.md#what-comes-in-without-being-asked).
- **A date in the name of the file,** or the day that the source gives. That has to be the sermon's day. If the source gives a title, that has to fit too.
- **If there's no date, the day that it was put there.** It goes to the last sermon whose day had come by then. So a file that was put there on Wednesday belongs to last Sunday, even if ChurchKit only sees it a week later.
- **For something that was posted, like an episode,** the source says when it was posted, and not when it was preached. The same title within a week is the same sermon.

It asks if that sermon has a recording already, if there are two on that day, or if the title is a different one.

If two sermons are on one day, neither has a recording, and there's one "Sunday Service.mp3", nothing says whose it is. So it asks.

A church that has two different sermons every Sunday can keep them apart: each has a folder, set up as a provider of its own, and [a flow whose first step looks in that folder](flows.md#a-podcast-end-to-end).

### Where the file is

A recording is only downloaded when a step needs the file. So ChurchKit can know 250 videos and get one at a time. It works on a copy in `work/`. The original isn't changed. `file-recording` moves the original from the folder for new recordings to the one for finished ones. It never copies or deletes it. A church that wants it to stay until the sermon is posted says so with `requires`. If a recording is needed again later, it's looked for in the folder for finished ones.

### Known by what's in it

The same file name can come every week: "Sunday service.mp3". So a recording is known by its **fingerprint**, a mark of everything that's in the file. The same recording never begins a second sermon, and a new one with an old name isn't taken for last week's.

ChurchKit can only make that mark after it has the file. So that it doesn't download the same one again at every check, it also remembers the name, the size and the time of each file that it took.

A sermon that was posted is also known by the id that the website gave it. Before a new sermon begins, ChurchKit looks for one with the same date and title.

### Where the details come from

What someone or something has given first stays. If one step finds several at the same time, the first one on this list counts.

| Detail | Where it can come from |
| --- | --- |
| **Date** | A person. The name of the file. The website it was posted on |
| **Title** | A person. The name of the file. The order of service. The sermon's picture. The website it was posted on. The sermon itself, if the church lets `write-summary` make one up |
| **Passage** | A person. The name of the file. The order of service. The transcript. The website it was posted on |
| **Speaker** | A person. The name of the file. The order of service. The website it was posted on. The church's usual preacher, if the tool has that setting |

- **The name of a file only counts for more than its date** if the church has said how its files are named, with `name_pattern`. Otherwise, a sermon would be called "Sunday service". When old recordings come in, a file whose name doesn't fit the pattern still counts if it begins with a date.
- **A description on YouTube or a podcast** that begins like `John Smith - Matthew 12:15-21` gives the speaker and the passage.
- **A sermon can have no speaker.** Then nothing names anyone: not the picture, the summary, the posts or the website.

If a step could still find a detail, ChurchKit waits for that step before it asks a person.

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
- **A copy is the same one** if it has the same id there, or the same address. So a video that was posted and then found isn't in the list twice.

## Transcribing

A transcriber turns sound into words. It makes mistakes that can be found by a program, so there's more to it than one run:

1. **The sound is measured.** If it's very quiet, the transcriber hears a louder copy. If two channels cancel each other out, it hears one of them. The recording itself isn't changed.
2. **It's heard in order,** each part with the words before it.
3. **Every stretch of 2 seconds or more with sound and no words is heard again.** Whisper often skips a reading from Scripture.
4. **Where two parts met in the middle of a sentence,** those seconds are heard again.
5. **A stretch of 20 seconds that still has no words is heard once more,** with less filtering. Singing is left out.
6. **Lines that were made up over silence, or said over and over, are taken out.** The transcript says which, in `invented`, and `churchkit transcript put-back` brings one back.
7. **Forty words without a period are read again,** only for the punctuation. No word changes.

The transcriber gets no hints, not even the church's name or the title, because a hint makes it skip sentences. A church can try one with `churchkit transcript try` and a `--hint`.

An hour of sound takes Whisper about 40 minutes on a computer with 4 processors, 22 with 12, and a few minutes with a graphics card.

> **Open:** [Which part of transcribing is the provider's, and which is ChurchKit's?](open-questions.md#transcriber-parts)

### What it notices

These are [notes](tools.md#what-a-tool-noticed). They're shown to whoever is asked about something of this sermon, and never stop anything.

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
churchkit transcript correct sermon/2026-03-08 --wrong "Colossus" --right "Colossians"
```

It changes that word wherever it stands, or with `--at` only in the sentence at that second. The same word is corrected in the sermon's clips too, and a clip that has it is made again. The subtitles are made again, and the summary isn't.

**A corrected word stays corrected.** The transcript keeps a list of them, in `corrected`. If the sermon is transcribed again, they're put in again.

> **Open:** [How is one wrong word in a transcript corrected?](open-questions.md#corrections)

### Transcribing again

ChurchKit never does it by itself, not even after an update. When someone asks for it, the agent runs `churchkit tool use whisper.transcribe` for that sermon. The new transcript is compared with the old one, word by word. If little has changed, the summary and the topics stay. If more than 5 words in 100 have changed, or 100 in one place, whatever the agent wrote from it is written again. What a person wrote stays. The 5 is a setting, `much`.

## The sermon in a recording of the whole service

A church that records the whole service has a sermon somewhere in the middle.

```mermaid
flowchart TD
  t["Transcribe the whole recording"]
  f["<b>find-sermon</b> says where the sermon<br>starts and ends"]
  y{"A person sees the words<br>at each end"}
  c["<b>cut-recording</b> cuts it"]
  r["Summary, level, subtitles, video"]

  t --> f
  f --> y
  y -->|yes| c
  y -->|"it starts earlier"| f
  c --> r
```

- **What a person is shown is words, and not times:** the last 12 words that are left out and the first 12 that are kept, and the same at the end. If there's a song or no pause there, it says so.
- **An answer of under 5 minutes isn't taken.** That's more often a reading or a song. A cut to under a minute is refused, no matter who asks for it.
- **After the cut, everything counts from the new start:** the sentences, the sections, and where the sermon is in the longer copies. A sentence that's cut in two is divided by the times of its words, if this computer still has those, and otherwise by its length. ChurchKit says if it was by length. A section stays if more than half of it is inside.
- **It can be cut again.** The sentences that were left out are in `data/versions/`, and the longer recording stays in `work/` until [it's cleaned up](running.md#what-stays-in-work). So a new start or end takes no new transcript, and corrections stay.
- **A sermon that's posted already isn't cut again,** unless someone says so.

Then the church's own video goes up, and `hide-post` can hide the livestream. Some churches keep the whole service up on purpose, so the church is asked once, when that tool is set up.

> **Open:** [Who says yes to a cut, and what do they see?](open-questions.md#cut-yes)

## Sound, subtitles and video

| Tool | What it does, exactly |
| --- | --- |
| `level-audio` | -16 LUFS, a peak of -1.5 dBTP, a range of 11 LU, 160 kbit a second, in two passes. A silent recording is refused |
| `make-subtitles` | An `srt` file, 42 characters on a line at most, and 2 lines at one time. A longer sentence is split, and shares its time by length |
| `make-video` | 1920 by 1080, 30 frames a second, a full frame at least every 10 seconds. If it isn't as long as the sound, by more than 2 seconds, it has failed. An hour of sound takes 10 to 40 minutes |
| `grab-frame` | The picture at 3 seconds |

Each number is a setting. [The list of tools](tool-list.md) has them all.

## Hundreds of old sermons

- **Three first.** Then the church looks at them, and the rest comes in small batches.
- **What a sermon already has isn't made again.** An old sermon with a transcript doesn't need its recording, so nothing is downloaded.
- **`since`** leaves out everything from before a day. It's set before the first run of a flow that posts. Otherwise, every old episode gets a video.
- **This Sunday's sermon goes first,** no matter how many old ones are waiting.
