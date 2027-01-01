# Recordings and transcripts

A recording is where most of a sermon comes from: the transcript, the summary, the video, the clips. This page says how one comes in, how ChurchKit knows it again, and what's done with it.

**Decided on this page:**

- Bringing a recording in is called **ingest**. It works one way, wherever the recording comes from, and a skill teaches it.
- `ingest-recording` is a tool like any other. Every provider that has recordings can offer it, and a church can add one.
- If it isn't clear which sermon a recording belongs to, the agent asks.
- The agent brings in a folder one file after the other, and asks if it gets stuck.
- Each copy of a sermon has its own start, end and length. If nothing is cut, the start is 0 and the end is the last second.
- The evened-out sound is a field of its own, `sermon.leveled`. The recording stays as it is.
- The recording, the evened-out sound and the video are deleted 14 days after everything has been posted. After a cancel, an admin is asked first. A church that wants copies sends them somewhere.
- A video made from sound alone shows the Sermon Title Card, or one fixed picture that the church has saved. A film needs neither, and no church has to make videos.
- A church with an unusual setup handles it with flows of its own. ChurchKit isn't built for every rare case.

**These follow from that, or rest on a line that the maintainer was shown and didn't name. They can still be turned down:**

- A date or someone's word says which sermon a recording belongs to. Without either, the agent asks.
- Something that was posted, like an episode, has the day it was posted as its date. If its own name or description says when it was preached, it's that day. Nobody is asked.
- A copy in `sermon.media` has the id of the provider that brought it in or posted it.
- The step that brings in the stream of a whole service leaves out its title, its description and its picture, with `exclude`.

> **Carried over.** The rest comes from how it is today, with the names of this design. We haven't gone over it for The Design yet. These parts of it were changed, so don't take them for how the program works now:
>
> - `find-sermon` is a tool of its own, and corrected words come back after a new transcript.
> - No start or end is refused because the sermon would be too short. Under 5 minutes, the agent says so.
> - A person is asked about a cut only if the step has an `approval` line.
> - If a recording has no date, the agent asks. The day that a file was put there doesn't decide anything.
> - A file that's moved to the folder for finished recordings gets the date in front of its name, also if a person put it there.
> - The agent goes through a folder one file after the other. No program does that by itself.
> - The order of service isn't on the list of where details come from.
> - The agent corrects a misheard name by itself. What a tool noticed stops nothing, and the agent can put the flow on hold.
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

**The agent goes through a folder one file after the other.** It uses the tool once for each file, and asks if it gets stuck. [The skill `ingesting`](lists.md#skills) teaches it. One file from a certain place goes the same way.

### Which sermon it goes to

**In a flow, the step takes only the recording of the sermon that the flow is about.** If it sees one that belongs to another sermon, and that one has none yet, it says so, and the agent asks whether to go on with that sermon. If the flow was started with [`--record new`](flows.md#which-record-it-works-on), the step takes one that's new, and begins its sermon. By itself, or in a flow for the church as a whole, the tool takes the next one that's new, or as many as the setting `limit` says. How ChurchKit decides is always the same:

1. **It's here already:** it's skipped.
2. **It belongs to one sermon that has no recording yet:** it goes there. That's so for an empty one [whose flow was stopped](flows.md#which-record-it-works-on), too.
3. **It belongs to none:** it begins a new sermon.
4. **ChurchKit can't tell:** it asks, and lists the ones that it could be, also an empty one whose flow was stopped.

What it goes by, in this order:

- **What someone said** when they handed it over, after [they've confirmed it](approvals.md#what-comes-in-without-being-asked).
- **A date in the name of the file,** or the day that the source gives. That has to be the sermon's day. If the source gives a title, that has to fit too, unless the step [leaves it out](#the-sermon-in-a-recording-of-the-whole-service).
- **For something that was posted, like an episode,** the day it was posted is the date, in the church's time zone. If its own name or description has the day it was preached, that one counts. Nobody is asked. But if a sermon with the same title is there already, within a week of that day, the agent asks whether it's the same one. Nothing is joined, and nothing is there twice, without someone's word. A church that wants to see the date first puts [an `approval` line](approvals.md#one-line-on-a-step) on the step that brings the episode in.
- **If there's no date, and nobody has said which one it is, the agent asks.** The day that a file was put there doesn't decide it.

It asks if that sermon has a recording already, if there are two on that day, or if the title is a different one.

If two sermons are on one day, neither has a recording, and there's one "Sunday Service.mp3", nothing says whose it is. So it asks.

A church that has two different sermons every Sunday can keep them apart: each has a folder, set up as a provider of its own, and [a flow whose first step looks in that folder](flows.md#a-podcast-end-to-end).

### Where the file is

A recording is only downloaded when a step needs the file. So ChurchKit can know 250 videos and get one at a time. It works on a copy in `work/`. The original isn't changed. `file-recording` moves the original from the folder for new recordings to the one for finished ones. Its name there [begins with the date](outbox.md#what-a-file-is-called). It never copies or deletes it. A church that wants it to stay until the sermon is posted says so with `requires`. If a recording is needed again later, it's looked for in the folder for finished ones.

### Known by what's in it

The same file name can come every week: "Sunday service.mp3". So a recording is known by its **fingerprint**, a mark of everything that's in the file. The same recording never begins a second sermon, and a new one with an old name isn't taken for last week's.

ChurchKit can only make that mark after it has the file. So that it doesn't download the same one again at every check, it also remembers the name, the size and the time of each file that it took.

A sermon that was posted is also known by the id that the website gave it. Before a new sermon begins, ChurchKit looks for one with the same date and title.

### Where the details come from

What someone or something has given first stays. If one step finds several at the same time, the first one on this list counts.

| Detail | Where it can come from |
| --- | --- |
| **Date** | A person. The name of the file. The website it was posted on |
| **Title** | A person. The name of the file. The Sermon Title Card, if someone at the church made it. The website it was posted on. The sermon itself, if the church lets `write-summary` make one up |
| **Passage** | A person. The name of the file. The Sermon Title Card, if someone at the church made it. The transcript. The website it was posted on |
| **Speaker** | A person. The name of the file. The Sermon Title Card, if someone at the church made it. The website it was posted on. The church's usual preacher, if the tool has that setting |

- **The name of a file only counts for more than its date** if the church has said how its files are named, with `name_pattern`. Otherwise, a sermon would be called "Sunday service". When old recordings come in, a file whose name doesn't fit the pattern still counts if it begins with a date.
- **The title and the description of an episode or a video** come from where it was posted, and that takes no setting. `name_pattern` is only for the names of files. The stream of a whole service is the exception: its title is the service's, so [the step leaves it out](#the-sermon-in-a-recording-of-the-whole-service).
- **A description on YouTube or a podcast** that begins like `John Smith - Matthew 12:15-21` gives the speaker and the passage.
- **A sermon can have no speaker.** Then nothing names anyone: not the Sermon Title Card, the summary, the posts or the website.

What the flow needs, like the title, the passage and the preacher, is asked for together, at the start of the flow, by [a step that says who gives them](approvals.md#asking-for-something-thats-missing). If the recording doesn't come, [the agent asks someone for help](approvals.md#when-a-step-needs-help).

## Several copies, one clock

The same sermon can exist in many places: the livestream of the whole service, the video of the sermon, the podcast. `sermon.media` has a line for each copy:

```json as=sermon.media
[
  { "id": "youtube-public", "at": "youtube-public", "kind": "video", "link": "https://www.youtube.com/watch?v=abc123XYZ_0", "id_there": "abc123XYZ_0", "duration": 5402.0, "sermon_bounds": { "start": 1680, "end": 4092.5 }, "play": false },
  { "id": "main-channel", "at": "main-channel", "kind": "video", "link": "https://www.youtube.com/watch?v=def456XYZ_0", "id_there": "def456XYZ_0", "duration": 2412.5, "sermon_bounds": { "start": 0, "end": 2412.5 } }
]
```

- **A copy's id is the id of the provider that brought it in or posted it.** Here, `youtube-public` found the livestream, and `main-channel` posted the sermon. So the id is the same every week, and a flow can name it. A second copy from the same provider has `-2` at the end.
- **Every time is in seconds.** The transcript, the sections, the subtitles and a clip's stretch all count on one copy, which the transcript names in `timed_on`.
- **Each copy says where the sermon is in it,** in its own seconds. That's always there: 0 and the last second if nothing is cut. Until someone knows how long a copy is, it has no end. For any other copy, ChurchKit adds the difference between the two starts. That's how a click on a sentence of the transcript plays the right moment, no matter which copy is playing.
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

These are [notes](tools.md#what-a-tool-noticed). They're shown to whoever is asked about something that was made from the recording or the transcript, and none of them stops anything by itself. The agent gets them, too. It brings up what looks wrong, and can [put the flow on hold](lists.md#on-hold).

| What | When it says so |
| --- | --- |
| A long silence | 30 seconds at the start or the end, 60 in the middle |
| Far too quiet | The loud parts are below -35 dB |
| One channel is empty | It's 40 dB below the other |
| Two channels cancel each other | They lose 20 dB when they're put together |
| The transcript is in bits | 30 sentences in a row are broken |
| The recording says that it was made with AI | In its first or last 90 seconds, and `sermon.ai_content` is empty |

### Correcting a word

No program finds a name that was misheard. A person does, or the agent: "The transcript says Colossus." If the agent finds it, [it corrects it by itself](agent.md#when-something-looks-wrong), with `--from agent`, and tells the admins what it found and did. If a person says so, the agent shows the change first, as always.

```text
churchkit transcript correct sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6 --wrong "Colossus" --right "Colossians"
```

It changes that word wherever it stands, or with `--at` only in the sentence at that second. The same word is corrected in the sermon's clips too, and a clip that has it is made again. If that clip had its yes already, it's held, and [someone is asked](lists.md#clip-changed). One that's posted isn't changed by itself. The subtitles are made again, and the summary isn't. So whoever corrects a name also looks whether it's in the summary, and corrects it there.

**A corrected word stays corrected.** The transcript keeps a list of them, in `corrected`. If the sermon is transcribed again, they're put in again.

> **Open:** [How is one wrong word in a transcript corrected?](open-questions.md#corrections)

### Transcribing again

ChurchKit never does it by itself, not even after an update. When someone asks for it, the agent runs `churchkit tool use whisper.transcribe` for that sermon. The new transcript is compared with the old one, word by word. If little has changed, the summary and the topics stay. If more than 5 words in 100 have changed, or 100 in one place, whatever the agent wrote from it is written again. What a person wrote stays. The 5 is a setting, `much`.

## The sermon in a recording of the whole service

A church that records the whole service has a sermon somewhere in the middle.

**What a livestream says about itself is about the service, and not about the sermon.** Its title is "Sunday Worship, March 8", and its picture is the service's. So the step that brings it in leaves those out, with `exclude`:

```yaml as=flow.steps
- name: stream
  tool: youtube-public.ingest-recording
  settings:
    want: video
  exclude: [sermon.title, sermon.description, sermon.title_card]
```

Nothing is filled in from them, and ChurchKit doesn't ask whether the stream is the right one because its title is another one. The title comes from whoever the flow asks, and the Sermon Title Card from the step that makes it. ChurchKit can't know that by itself: where the sermon is in a copy is only known after `find-sermon`, and the title would be there long before. The stream's date is taken, because it's the sermon's day too.

```mermaid
flowchart TD
  t["Transcribe the whole recording"]
  f["<b>find-sermon</b> says where the sermon<br>starts and ends"]
  a{"Does this step have<br>an approval line?"}
  y{"A person sees the words<br>at each end"}
  c["<b>cut-recording</b> cuts it"]
  r["Summary, level, subtitles, video"]

  t --> f
  f --> a
  a -->|no| c
  a -->|yes| y
  y -->|yes| c
  y -->|"it starts earlier"| f
  c --> r
```

- **A person is asked if the church's flow says so,** with [an `approval` line](approvals.md#one-line-on-a-step) on the step with `find-sermon`. What they're shown is words, and not times: the last 12 words that are left out and the first 12 that are kept, and the same at the end. If there's a song or no pause there, it says so.
- **If the start or the end looks wrong, the agent says so.** Under 5 minutes is more often a reading or a song. No length is refused.
- **After the cut, everything counts from the new start:** the sentences, the sections, and where the sermon is in the longer copies. A sentence that's cut in two is divided by the times of its words, if this computer still has those, and otherwise by its length. ChurchKit says if it was by length. A section stays if more than half of it is inside.
- **It can be cut again.** The sentences that were left out are in `data/versions/`, and the longer recording stays in `work/` until [it's cleaned up](running.md#what-stays-in-work). So a new start or end takes no new transcript, and corrections stay.
- **A sermon that's posted already isn't cut again,** unless someone says so.

Then the church's own video goes up, and `hide-post` can hide the livestream. The step names the copy by [its id](#several-copies-one-clock), and waits until the sermon's own video is there:

```yaml as=flow.steps
- name: hide-stream
  tool: main-channel.hide-post
  settings:
    copy: youtube-public
  requires: [sermon.posts.main-channel.post-video.link]
```

Some churches keep the whole service up on purpose, so the church is asked once, when that tool is set up.

> **Open:** [Who says yes to a cut, and what do they see?](open-questions.md#cut-yes)

## Sound, subtitles and video

| Tool | What it does, exactly |
| --- | --- |
| `level-audio` | -16 LUFS, a peak of -1.5 dBTP, a range of 11 LU, 160 kbit a second, in two passes. A silent recording is refused |
| `make-subtitles` | An `srt` file, 42 characters on a line at most, and 2 lines at one time. A longer sentence is split, and shares its time by length |
| `make-video` | 1920 by 1080, 30 frames a second, a full frame at least every 10 seconds. If it isn't as long as the sound, by more than 2 seconds, it has failed. An hour of sound takes 10 to 40 minutes |
| `grab-frame` | The frame at 3 seconds, saved as the Sermon Title Card |

Each number is a setting. [The list of tools](tool-list.md) has them all.

**A video from sound alone has to show something:** the Sermon Title Card, or one fixed picture that the church has saved, with the setting `picture`. If a flow makes such a video and has neither, ChurchKit says so before it runs. A film needs neither.

## Hundreds of old sermons

- **Three first.** Then the church looks at them, and the rest comes in small batches.
- **Each one goes through a small flow.** The agent writes it, like one that transcribes and summarizes. `churchkit record find sermon --missing summary` lists the sermons that need it, and a short script [starts the flow once for each](flows.md#many-at-once).
- **What a sermon already has isn't made again.** An old sermon with a transcript doesn't need its recording, so nothing is downloaded.
- **`since`** leaves out everything from before a day. It's set before the first run of a flow that posts. Otherwise, every old episode gets a video.
- **Old sermons never hold up this Sunday's,** no matter how many are waiting.
- **Big work can be done on another machine,** like transcribing hundreds of recordings. Someone gets the church's repository there, does the work and saves it, and one message tells the agent that it's there. A guide for that comes later.
