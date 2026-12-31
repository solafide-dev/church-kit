<!-- Made by spec/make.py. Change what it's made from in spec/, and not this page. -->

# Records, field by field

Every kind of record that ChurchKit keeps, with every field and what can be written in it. [What ChurchKit keeps](data.md) explains how they work together.

A person can give every field, unless it says that only ChurchKit writes it. A field is in the record's own file, unless it says that it's in another one. If its file is only on this computer, the field counts as there only if the file is.

A field with a star has to be there. Where a field is open, it links to the question.

## Sermon

One sermon that a church preached, or is going to preach.

> **Carried over.** This is how it is today, apart from what's named as new. We haven't gone over it for The Design yet. New: `page`, `leveled`, `passed_over`, `posts` from the moment that the words are written, `sources`, in place of the history inside each record.

**Where it is:** `data/sermons/<id>.json`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/sermon.schema.json`

```json
{
  "id": "6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6",
  "type": "sermon",
  "title": "The Good Shepherd",
  "date": "2026-03-08",
  "speaker": "John Carter",
  "passage": "John 10:1-18",
  "summary": "John shows how Jesus knows, leads and lays down his life for his sheep.",
  "topics": ["Who Jesus Is"],
  "sections": [
    {
      "topic": "Who Jesus Is",
      "start": 1412,
      "end": 1630,
      "note": "The shepherd lays down his life"
    }
  ],
  "picture": {"file": "pictures/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6.jpg"},
  "public": true,
  "media": [
    {
      "id": "main-channel",
      "at": "main-channel",
      "kind": "video",
      "link": "https://www.youtube.com/watch?v=abc123XYZ_0",
      "id_there": "abc123XYZ_0",
      "duration": 2412.5,
      "sermon_bounds": {"start": 0, "end": 2412.5}
    }
  ],
  "posts": {
    "main-channel": {
      "post-video": {
        "title": "The Good Shepherd | John 10:1-18",
        "words": "Jesus knows his sheep by name.",
        "link": "https://www.youtube.com/watch?v=abc123XYZ_0",
        "id_there": "abc123XYZ_0",
        "went_out": "2026-03-08T18:22:41Z",
        "media": "main-channel"
      }
    },
    "church-page": {
      "post-message": {
        "words": "This Sunday we heard about the shepherd who knows his sheep by name."
      }
    }
  },
  "sources": {
    "title": {
      "version": 1,
      "by": "person",
      "who": "person.john-carter",
      "at": "2026-03-05T14:02:00Z"
    },
    "picture": {
      "version": 2,
      "by": "agent",
      "tool": "churchkit.make-picture",
      "churchkit": "0.12.0",
      "at": "2026-03-08T17:52:00Z",
      "made_from": {
        "sermon.title": 1,
        "sermon.passage": 1,
        "sermon.speaker": 1,
        "sermon.date": 1
      },
      "approval": {
        "state": "yes",
        "by": ["person.ada-vale"],
        "version": 2,
        "at": "2026-03-08T18:05:12Z",
        "question": "91c0"
      }
    }
  }
}
```

| Field | What it's for | What you can write | If left out |
| --- | --- | --- | --- |
| `id` * | A UUID, made when the record begins. It says nothing about the record, so it never has to change. A record from before 0.12 keeps the id it has. *Only ChurchKit writes it.* | A UUID, like `6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6`. ChurchKit makes it |  |
| `type` * | What kind of record this is. *Only ChurchKit writes it.* | `sermon` |  |
| `title` | The title, as the church words it. | Text, up to 200 characters |  |
| `date` * | The day it was preached, or will be. | A date, like `2026-03-08` |  |
| `speaker` | Who preached, as the church writes the name. [Open](open-questions.md#speaker-person) | Text, up to 120 characters |  |
| `passage` | The passage it's preached from. | A reference that starts with a book of the Bible, like `John 10:1-18`. Several are joined with `; ` |  |
| `topical` | Whether it draws on several passages, instead of being preached from one. | `true` or `false` | `false` |
| `description` | The church's own words about the sermon, as they were posted. | Text, up to 20,000 characters |  |
| `summary` | A short description of what the sermon teaches. It comes only from the transcript. | Text, up to 5,000 characters |  |
| `topics` | What the sermon is about. | A list. Each one: a topic from the church's list, like `Who Jesus Is` |  |
| `sections` | Stretches of the sermon that teach on a topic, with their times. | A list. [Each line has fields of its own](#sermon-sections) |  |
| `picture` | The sermon's picture. It has either `file` or `link`. *It's in a file of its own.* | [Fields of its own](#sermon-picture) |  |
| `ai_content` | Whether the recording itself was made or changed with AI, like a test sermon with an AI voice. Posts then say so. | `true` or `false` | `false` |
| `service` | The order of service of that day, if the church keeps one. [Open](open-questions.md#links) | The id of a record |  |
| `page` | The last part of its web address. It's made from the date and the title when the sermon is first shown, like `2026-03-08-the-good-shepherd`, and never changes after that. A second one with the same address gets `-2`. *Only ChurchKit writes it.* | Small letters, digits and hyphens, like `main-channel` |  |
| `note` | A note to show under the transcript, like "The recording ends early." | Text, up to 500 characters |  |
| `public` | Whether the website may show it. Without it, nobody has said so yet. If a person sets it to `false`, the sermon is hidden: whatever is still on its way is held, and that person is asked. [Open](open-questions.md#when-shown) | `true` or `false` |  |
| `goes_out` | When its posts go out: from this moment on, on that day. The website doesn't wait for it. | An ISO 8601 date and time with its offset, like `2026-03-11T12:00:00-05:00` |  |
| `goes_to` | Where it's posted, if that isn't everywhere the flow says. A step that posts it anywhere else is skipped. [Open](open-questions.md#goes-to) | A list. Each one: the id of a configured provider like `main-channel`, or one of its tools like `church-page.post-story` |  |
| `media` | Everywhere the recording exists: a livestream, an episode, the original in a folder. | A list. [Each line has fields of its own](#sermon-media) |  |
| `transcript` | What was said, with times. The sentences are in [a file of their own](#transcript). *It's in a file of its own.* | [Fields of its own](#sermon-transcript) |  |
| `sermon_bounds` | Where the sermon starts and stops in the recording that the transcript was made from. | [Fields of its own](#sermon-sermon-bounds) |  |
| `posts` | What was written for each post, and where it is once it's up. A name goes by provider, then by tool: `sermon.posts.main-channel.post-video.link`. | A table: the id of the configured provider, like `main-channel`, and then the tool that posts it, like `post-video`, with [fields of its own](records.md#post) |  |
| `recording` | The audio or video file that the work is done with. *Its file is only on this computer.* | [Fields of its own](#sermon-recording) |  |
| `leveled` | The same recording, with the volume evened out. *Its file is only on this computer.* *Only ChurchKit writes it.* | [Fields of its own](#sermon-leveled) |  |
| `loudness` | How loud the recording was when it was measured, in LUFS. *Only ChurchKit writes it.* | A number |  |
| `video` | The video that goes out. `make-video` makes it, from the film or from the sermon's picture, with the evened-out sound. *Its file is only on this computer.* | [Fields of its own](#sermon-video) |  |
| `subtitles` | A file with the subtitles, made from the transcript. *Its file is only on this computer.* | [Fields of its own](#sermon-subtitles) |  |
| `filed` | That the original was moved to the folder for finished recordings. *Only ChurchKit writes it.* | [Fields of its own](#sermon-filed) |  |
| `passed_over` | Parts that were proposed as clips and that nobody wanted, so that they aren't proposed again. *Only ChurchKit writes it.* | A list. [Each line has fields of its own](#sermon-passed-over) |  |
| `sources` | For each field, where it came from. The title and the words of each post have a line of their own, and so has each copy in `media`, by its id. *Only ChurchKit writes it.* [Open](open-questions.md#typed-by-hand) | A table: the field, like `summary`, `posts.main-channel.post-video.words` or `media.stream`, with [fields of its own](records.md#where-a-field-came-from) |  |

<a id="sermon-sections"></a>

### Sermon: `sections`

Stretches of the sermon that teach on a topic, with their times.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `topic` * | The topic. It's one from the church's list. | A topic from the church's list, like `Who Jesus Is` |
| `start` * | Where it starts. | A number of seconds, like `591.4` |
| `end` * | Where it ends. | A number of seconds, like `591.4` |
| `note` | What's said there, in a few words. | Text, up to 300 characters |

<a id="sermon-picture"></a>

### Sermon: `picture`

The sermon's picture. It has either `file` or `link`.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `file` | A copy in `data/pictures/`, made smaller so that it fits in the repository. | Text, up to 300 characters |
| `link` | Where the picture is, if ChurchKit has no copy. | An address that starts with `https://` |
| `from` | Where it's from. | `agent`: The agent made it<br>`church`: It's the church's own<br>`found`: Someone else made it. `license` says why it may be used |
| `license` | For one that was found: whose it is, and why it may be used. | Text, up to 500 characters |

<a id="sermon-media"></a>

### Sermon: `media`

Everywhere the recording exists: a livestream, an episode, the original in a folder.

| Field | What it's for | What you can write | If left out |
| --- | --- | --- | --- |
| `id` | What this copy is called in the record, like `stream` or `episode`. ChurchKit makes one up if it's left out. | Small letters, digits and hyphens, like `main-channel` |  |
| `at` * | Where it is: the id of a configured provider, or any other name. | Text, up to 80 characters |  |
| `kind` | Whether it's sound or a video. | One of `audio`, `video` |  |
| `link` | Its page: where a person opens it. | An address that starts with `https://` |  |
| `file_link` | The address of the sound file itself, which the website can play. | An address that starts with `https://` |  |
| `bytes` | How big the file at `file_link` is, in bytes. | A whole number, 0 or more |  |
| `id_there` | The id that the website gave it. | Text |  |
| `duration` | How long the whole file is. | A number of seconds, like `591.4` |  |
| `sermon_bounds` | Where the sermon is in this copy, in its own seconds. | [Fields of its own](#sermon-media-sermon-bounds) |  |
| `shift` | Seconds to add to the transcript's times for this copy, if the two starts don't already say it. ChurchKit works it out. | A number |  |
| `play` | Whether the website may play this copy. | `true` or `false` | `true` |

<a id="sermon-media-sermon-bounds"></a>

#### Sermon: media: `sermon_bounds`

Where the sermon is in this copy, in its own seconds.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `start` * | Where it starts. | A number of seconds, like `591.4` |
| `end` * | Where it ends. | A number of seconds, like `591.4` |

<a id="sermon-transcript"></a>

### Sermon: `transcript`

What was said, with times. The sentences are in [a file of their own](#transcript).

| Field | What it's for | What you can write |
| --- | --- | --- |
| `file` * | The name of the file, in `data/transcripts/`. | Text, up to 300 characters |
| `model` | The model that made it. | Text, up to 80 characters |
| `duration` | How long the recording it was made from is. | A number of seconds, like `591.4` |
| `timed_on` | Which copy in `media` its times count on. Without it, it's the recording that the work is done with. | Small letters, digits and hyphens, like `main-channel` |

<a id="sermon-sermon-bounds"></a>

### Sermon: `sermon_bounds`

Where the sermon starts and stops in the recording that the transcript was made from.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `start` * | Where it starts. | A number of seconds, like `591.4` |
| `end` * | Where it ends. | A number of seconds, like `591.4` |

<a id="sermon-recording"></a>

### Sermon: `recording`

The audio or video file that the work is done with.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `file` | The name of the file, in the sermon's folder in `work/`. Left out until a step has needed the file. | Text, up to 300 characters |
| `original` | The name it arrived with. | Text, up to 300 characters |
| `kind` * | Whether it's sound or a video. | One of `audio`, `video` |
| `duration` | How long it is. | A number of seconds, like `591.4` |
| `fingerprint` | A mark of the file as it arrived. It tells two recordings with the same name apart. | `sha256:` and 64 characters. ChurchKit works it out |
| `copy_of` | Which copy in `media` it was fetched from, if it was. | Small letters, digits and hyphens, like `main-channel` |
| `cut` | If it was cut down to the sermon: which part of the longer one it is. | [Fields of its own](#sermon-recording-cut) |
| `got_from` | Where ChurchKit can get the file, now or again. | [Fields of its own](#sermon-recording-got-from) |
| `bytes` | How big the original is, in bytes. With its name and its time, that's how ChurchKit knows a file in the folder without getting it again. | A whole number, 1 or more |
| `changed` | When the original was last changed, as the folder says. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |

<a id="sermon-recording-cut"></a>

#### Sermon: recording: `cut`

If it was cut down to the sermon: which part of the longer one it is.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `start` * | Where it starts in the longer one. | A number of seconds, like `591.4` |
| `end` * | Where it ends in the longer one. | A number of seconds, like `591.4` |

<a id="sermon-recording-got-from"></a>

#### Sermon: recording: `got_from`

Where ChurchKit can get the file, now or again.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `at` * | The configured provider. | The id of a configured provider, like `main-channel` |
| `id_there` * | Its id there. | Text, up to 300 characters |

<a id="sermon-leveled"></a>

### Sermon: `leveled`

The same recording, with the volume evened out.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `file` * | The name of the file, in the record's own folder in `work/`. | Text, up to 300 characters |
| `loudness` | How loud it is now, in LUFS. | A number |

<a id="sermon-video"></a>

### Sermon: `video`

The video that goes out. `make-video` makes it, from the film or from the sermon's picture, with the evened-out sound.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `file` * | The name of the file, in the record's own folder in `work/`. | Text, up to 300 characters |

<a id="sermon-subtitles"></a>

### Sermon: `subtitles`

A file with the subtitles, made from the transcript.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `file` * | The name of the file, in the record's own folder in `work/`. | Text, up to 300 characters |

<a id="sermon-filed"></a>

### Sermon: `filed`

That the original was moved to the folder for finished recordings.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `at` * | When. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |

<a id="sermon-passed-over"></a>

### Sermon: `passed_over`

One part.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `start` * | Where it starts. | A number of seconds, like `591.4` |
| `end` * | Where it ends. | A number of seconds, like `591.4` |

**What else is checked:**

- No two sermons have the same recording, or the same id at the same provider.
- A start comes before its end.
- `posts.….media` and the transcript's `timed_on` name a copy that's there.
- Only pointed out: a topic that isn't on the church's list, a passage from a book that isn't one of the 66, and two copies that differ in length by more than 2 seconds.

## Transcript

What was said in one sermon, sentence by sentence. It's a file of its own, because it's long.

> **Carried over.** This is how it is today, apart from what's named as new. We haven't gone over it for The Design yet.

**Where it is:** `data/transcripts/<id>.json`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/transcript.schema.json`

```json
{
  "model": "large-v3-turbo",
  "duration": 2412.4,
  "segments": [
    [6.77, 10.63, "Good morning. Please turn with me to John chapter ten."],
    [
      11.96,
      18.22,
      "This morning we come to one of the best known pictures in all of Scripture."
    ]
  ],
  "filled": [[812.4, 846.9]],
  "refill": 2.0,
  "punctuated": 40
}
```

| Field | What it's for | What you can write |
| --- | --- | --- |
| `model` * | The model that made it. | Text, up to 80 characters |
| `duration` * | How long the recording it was made from is. | A number of seconds, like `591.4` |
| `segments` * | The sentences, in order. | A list. Each sentence is `[start, end, "words"]`, with the times in seconds, like `[6.77, 10.63, "Good morning."]` |
| `filled` | Parts that had sound and no words after the first pass, and were heard again. | A list. Each one is `[start, end]`, in seconds |
| `refill` | The shortest part like that that was looked for, in seconds. | A number over 0 |
| `punctuated` | After how many words without a period a passage is heard again for its punctuation. It's there even if no passage needed it. | A whole number over 0 |
| `invented` | Lines that were left out, because the transcriber made them up over music or silence, or said them over and over. | A list. Each one is `[start, end, "words"]` |
| `corrected` | Words that a person corrected. If the sermon is transcribed again, they're put in again. | A list. [Each line has fields of its own](#transcript-corrected) |
| `unheard` | Parts that have sound and still no words. | A list. Each one is `[start, end, how many seconds have sound]` |
| `measured` | The shortest part that was looked for when an older transcript was checked later, in seconds. | A number over 0 |

<a id="transcript-corrected"></a>

### Transcript: `corrected`

One correction.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `from` * | What the transcriber wrote. | Text, up to 200 characters |
| `to` * | What was said. | Text, up to 200 characters |
| `at` | Where, if it was only corrected in one place. | A number of seconds, like `591.4` |

**What else is checked:**

- Each sentence starts after the one before it, and ends before the recording does.
- One sentence is on each line, so that a small change is a small change in the repository.

## Post

One post of a sermon or a clip, from the moment its words are written until it's up.

> **Proposed.** This is a first draft that nobody has agreed to yet.

**Where it is:** in a sermon or a clip, under `posts`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/post.schema.json`

```json
{
  "title": "The Good Shepherd | John 10:1-18",
  "words": "Jesus knows his sheep by name.",
  "link": "https://www.youtube.com/watch?v=abc123XYZ_0",
  "id_there": "abc123XYZ_0",
  "went_out": "2026-03-08T22:22:41Z",
  "media": "main-channel"
}
```

| Field | What it's for | What you can write |
| --- | --- | --- |
| `title` | The title it goes out with. | Text, up to 300 characters |
| `words` | The words it goes out with. | Text, up to 20,000 characters |
| `link` | Its address, once it's up. | An address that starts with `https://` |
| `id_there` | The id that the website gave it. | Text, up to 200 characters |
| `went_out` | When it went up. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `media` | Which copy in `media` it carries, if it carries the recording. | Small letters, digits and hyphens, like `main-channel` |

## Clip

One short part of a sermon, made to go out by itself.

> **Carried over.** This is how it is today, apart from what's named as new. We haven't gone over it for The Design yet. New: `posts` from the moment that the words are written, the id is a UUID, `ahead` on each clip.

**Where it is:** `data/clips/<id>.json`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/clip.schema.json`

```json
{
  "id": "b3d90f52-7a1e-4e68-8c04-5d2f6a9b1e77",
  "type": "clip",
  "sermon": "6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6",
  "title": "He knows your name",
  "stretch": {
    "start": 1412,
    "end": 1455.5,
    "said": "The shepherd calls his own sheep by name."
  },
  "why": "It stands on its own, and it says what the whole sermon says.",
  "goes_out": "2026-03-11T12:00:00-05:00"
}
```

| Field | What it's for | What you can write | If left out |
| --- | --- | --- | --- |
| `id` * | A UUID, made when the record begins. It says nothing about the record, so it never has to change. A record from before 0.12 keeps the id it has. *Only ChurchKit writes it.* | A UUID, like `6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6`. ChurchKit makes it |  |
| `type` * | What kind of record this is. *Only ChurchKit writes it.* | `clip` |  |
| `sermon` * | The id of the sermon it comes from. | The id of a record |  |
| `title` * | Its own title. | Text, up to 200 characters |  |
| `stretch` * | Which part of the sermon it is, in seconds of the sermon's transcript. It's one stretch, never two joined together. | [Fields of its own](#clip-stretch) |  |
| `why` | Why this part was chosen, for the person who approves it. | Text, up to 2,000 characters |  |
| `misheard` | What someone who didn't hear the sermon could take the wrong way. | A list. Each one: text, up to 1,000 characters |  |
| `timed_words` | The words as they appear on the screen. It's a list of phrases. Each phrase is a list of lines, and each line is a list of words, with each word as start, end and text. | A list of phrases. A phrase is a list of lines, and a line is a list of words. Each word is `[start, end, "word"]`, in seconds from the start of the clip |  |
| `preacher` | For a clip from video: where the preacher is in each shot, so that the frame can follow. | A list. [Each line has fields of its own](#clip-preacher) |  |
| `notes` | Notes about it. They're never shown. | Text, up to 5,000 characters |  |
| `goes_out` | When its posts go out: from this moment on, on that day. Without it, the next task on the schedule that posts a clip can take it. | An ISO 8601 date and time with its offset, like `2026-03-11T12:00:00-05:00` |  |
| `ahead` | Whether it can go out before its sermon has its yeses, like a clip that invites people for Sunday. ChurchKit writes it when the clip is begun, if the flow says `ahead: true`. A person can change it. An agent can't by itself. | `true` or `false` | `false` |
| `goes_to` | Where it's posted, if that isn't everywhere the flow says. A step that posts it anywhere else is skipped. [Open](open-questions.md#goes-to) | A list. Each one: the id of a configured provider like `main-channel`, or one of its tools like `church-page.post-story` |  |
| `posts` | What was written for each post, and where it is once it's up. A name goes by provider, then by tool: `clip.posts.main-channel.post-short.link`. | A table: the id of the configured provider, like `main-channel`, and then the tool that posts it, like `post-video`, with [fields of its own](records.md#post) |  |
| `sound` | Its sound: that part of the recording, at a set volume. *Its file is only on this computer.* *Only ChurchKit writes it.* | [Fields of its own](#clip-sound) |  |
| `heard` | What the transcriber hears when it listens to the clip by itself, word by word. *Its file is only on this computer.* *Only ChurchKit writes it.* | [Fields of its own](#clip-heard) |  |
| `video` | The finished clip, upright. *Its file is only on this computer.* | [Fields of its own](#clip-video) |  |
| `cover` | The picture that's shown before it plays, upright. *Its file is only on this computer.* | [Fields of its own](#clip-cover) |  |
| `sources` | For each field, where it came from. The title and the words of each post have a line of their own, and so has each copy in `media`, by its id. *Only ChurchKit writes it.* [Open](open-questions.md#typed-by-hand) | A table: the field, like `summary`, `posts.main-channel.post-video.words` or `media.stream`, with [fields of its own](records.md#where-a-field-came-from) |  |

<a id="clip-stretch"></a>

### Clip: `stretch`

Which part of the sermon it is, in seconds of the sermon's transcript. It's one stretch, never two joined together.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `start` * | Where it starts. | A number of seconds, like `591.4` |
| `end` * | Where it ends. | A number of seconds, like `591.4` |
| `said` | What the transcript says there. That's how ChurchKit notices if the transcript changes under it. | Text, up to 20,000 characters |
| `of` | A mark of the sermon's recording at the time. | `sha256:` and 64 characters. ChurchKit works it out |

<a id="clip-preacher"></a>

### Clip: `preacher`

For a clip from video: where the preacher is in each shot, so that the frame can follow.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `start` * | Where the shot starts, in seconds of the clip. | A number, 0 or more |
| `end` * | Where it ends. | A number, 0 or more |
| `x` | How far across the picture the preacher is, from 0 to 1. | A number from 0 to 1 |
| `y` | How far down, from 0 to 1. | A number from 0 to 1 |
| `closer` | How far to zoom in, if this shot is different. | A number from 1 to 4 |

<a id="clip-sound"></a>

### Clip: `sound`

Its sound: that part of the recording, at a set volume.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `file` * | The name of the file, in the record's own folder in `work/`. | Text, up to 300 characters |

<a id="clip-heard"></a>

### Clip: `heard`

What the transcriber hears when it listens to the clip by itself, word by word.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `file` * | The name of the file, in the record's own folder in `work/`. | Text, up to 300 characters |

<a id="clip-video"></a>

### Clip: `video`

The finished clip, upright.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `file` * | The name of the file, in the record's own folder in `work/`. | Text, up to 300 characters |

<a id="clip-cover"></a>

### Clip: `cover`

The picture that's shown before it plays, upright.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `file` * | The name of the file, in the record's own folder in `work/`. | Text, up to 300 characters |

## Order of service

One service of the church, in order: what's sung, read, prayed and said, and who leads it.

> **Carried over.** This is how it is today, apart from what's named as new. We haven't gone over it for The Design yet. New: `sung`, a field of its own, `from.seen`, a mark for each line, a service can begin with only its date.

**Where it is:** `data/services/<id>.json`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/service.schema.json`

```json
{
  "id": "41c7e8a0-2f5d-4b96-a3e1-97d06cb8f214",
  "type": "service",
  "date": "2026-03-08",
  "name": "Morning worship",
  "time": "10:30",
  "serving": [{"does": "slides", "names": ["Mia Lund"]}],
  "lines": [
    {
      "label": "Call to worship",
      "kind": "response",
      "posture": "stand",
      "words": [
        {"who": "leader", "text": "Our help is in the name of the LORD,"},
        {"who": "all", "text": "who made heaven and earth."}
      ]
    },
    {"label": "Holy, Holy, Holy", "kind": "song"},
    {
      "label": "Reading",
      "kind": "scripture",
      "passage": "Psalm 23",
      "version": "BSB",
      "led_by": "Mia Lund"
    },
    {
      "label": "Sermon",
      "kind": "sermon",
      "title": "The Good Shepherd",
      "passage": "John 10:1-18",
      "led_by": "John Carter"
    }
  ],
  "songs": {
    "Holy, Holy, Holy": {
      "song": "d85a13f7-96c2-4e0b-b7a4-21f3e6c09d58",
      "arrangement": "sunday",
      "key": "D"
    }
  }
}
```

| Field | What it's for | What you can write |
| --- | --- | --- |
| `id` * | A UUID, made when the record begins. It says nothing about the record, so it never has to change. A record from before 0.12 keeps the id it has. *Only ChurchKit writes it.* | A UUID, like `6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6`. ChurchKit makes it |
| `type` * | What kind of record this is. *Only ChurchKit writes it.* | `service` |
| `date` * | The day. | A date, like `2026-03-08` |
| `name` | What it's called, like "Morning worship". | Text, up to 200 characters |
| `time` | When it begins. | A time on a 24-hour clock, like `10:30` |
| `also_at` | Other times that day with the same order. | A list. Each one: a time on a 24-hour clock, like `10:30` |
| `place` | Where it's held, if that's worth saying. | Text, up to 200 characters |
| `season` | The day or season of the church year, in the church's own words, like "Second Sunday of Advent". | Text, up to 120 characters |
| `theme` | What the service is about, in the church's own words. | Text, up to 200 characters |
| `notes` | Notes for those who prepare it. They're never printed or shown. | Text, up to 4,000 characters |
| `from` | Where it was read from, if it came from a planning program. *Only ChurchKit writes it.* [Open](open-questions.md#read-again) | [Fields of its own](#order-of-service-from) |
| `serving` | Who serves, by what they do. | A list. [Each line has fields of its own](#order-of-service-serving) |
| `lines` | What happens in the service, in order. | A list. [Each line has fields of its own](records.md#a-line-of-a-service) |
| `passage_words` | The words of the readings, by passage. | A table: the passage, with [fields of its own](#order-of-service-passage-words) |
| `songs` | Which song in the church's library each song in the service is, by the song's title, and how it's sung that day. | A table: the song's title, with [fields of its own](#order-of-service-songs) |
| `song_words` | The words of the service's songs, and whose they are, by the song's title. | A table: the song's title, with [fields of its own](#order-of-service-song-words) |
| `sung` | What was really sung, once the day is over, by the song's title. When a song was last sung is read from here. | A table: the song's title, with [fields of its own](#order-of-service-sung) |
| `bulletin` | The printed order of service, as a PDF. *Its file is only on this computer.* | [Fields of its own](#order-of-service-bulletin) |
| `presentation` | The slides, in the form that the setting `hand_on` says. *Its file is only on this computer.* | [Fields of its own](#order-of-service-presentation) |
| `sources` | For each field, where it came from. The title and the words of each post have a line of their own, and so has each copy in `media`, by its id. *Only ChurchKit writes it.* [Open](open-questions.md#typed-by-hand) | A table: the field, like `summary`, `posts.main-channel.post-video.words` or `media.stream`, with [fields of its own](records.md#where-a-field-came-from) |

<a id="order-of-service-from"></a>

### Order of service: `from`

Where it was read from, if it came from a planning program.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `at` * | The configured provider. | The id of a configured provider, like `main-channel` |
| `id_there` | Its id there. | Text, up to 200 characters |
| `fetched` * | When it was last read. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `seen` | A mark of each line as it was there the last time, in order. That's how ChurchKit takes only what changed there, and keeps what a person corrected here. | A list. Each one: text, up to 80 characters |

<a id="order-of-service-serving"></a>

### Order of service: `serving`

One thing that someone does.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `does` * | What they do, in the church's words, like "slides". | Text, up to 120 characters |
| `names` * | Who does it, as the church writes the names. [Open](open-questions.md#speaker-person) | A list. Each one: text, up to 200 characters |

<a id="order-of-service-passage-words"></a>

### Order of service: `passage_words`

One passage.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `version` * | The translation the passage's words are from, such as "BSB". | Text, up to 40 characters |
| `words` * | The words said, in order, in parts: a new part each time the voice changes. Sung words go under song. | A list. [Each line has fields of its own](#order-of-service-passage-words-words) |

<a id="order-of-service-passage-words-words"></a>

#### Order of service: passage_words: `words`

The words said, in order, in parts: a new part each time the voice changes. Sung words go under song.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `who` | Who says it: "leader", "all" (everyone together), or any other name, such as "women" or "reader 2". Left out when one person reads the whole. | Text, up to 120 characters |
| `verse` | For Scripture, the verse this part is: "3", or "2:1" where a new chapter begins. | Text |
| `text` * | The words, with a line break wherever the church breaks the line. | Text, up to 20,000 characters |

<a id="order-of-service-songs"></a>

### Order of service: `songs`

One song.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `song` * | The song's id in the church's library. | The id of a record |
| `arrangement` | Which of the song's arrangements is sung. Its first, when left out. | Small letters, digits and hyphens, like `main-channel` |
| `key` | The key it is sung in on the day, where that is not the arrangement's. | Text, up to 20 characters |
| `chosen` | Whether a person said which song it is, so that no tool says otherwise. | `true` or `false` |

<a id="order-of-service-song-words"></a>

### Order of service: `song_words`

What is known about a song beyond its title.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `key` | The key it is sung in, such as "G" or "Bb". | Text, up to 20 characters |
| `tempo` | Beats a minute. | A number over 0 |
| `verses` | The words, in headed parts, each written once. | A list. [Each line has fields of its own](#order-of-service-song-words-verses) |
| `order` | The order the parts are sung in, by their headings, with one named again each time it comes back. Left out when they are sung once each, as written. | A list. Each one: text |
| `composers` | Who wrote the words and the music. | Text, up to 300 characters |
| `copyright` | The copyright line as its owner words it, or "Public domain". | Text, up to 400 characters |
| `ccli` | The song's own CCLI number. The church's license number is a setting. | Text |

<a id="order-of-service-song-words-verses"></a>

#### Order of service: song_words: `verses`

The words, in headed parts, each written once.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `name` * | The part's heading: "Verse 1", "Chorus", "Tag". | Text, up to 60 characters |
| `text` * | The words, one sung line to a line. | Text, up to 5,000 characters |

<a id="order-of-service-sung"></a>

### Order of service: `sung`

How one song was sung.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `order` | The parts that were sung, in order, by their ids. | A list. Each one: small letters, digits and hyphens, like `main-channel` |
| `key` | The key. | Text, up to 20 characters |
| `arrangement` | The arrangement, by its id. | Small letters, digits and hyphens, like `main-channel` |

<a id="order-of-service-bulletin"></a>

### Order of service: `bulletin`

The printed order of service, as a PDF.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `file` * | The name of the file, in the record's own folder in `work/`. | Text, up to 300 characters |

<a id="order-of-service-presentation"></a>

### Order of service: `presentation`

The slides, in the form that the setting `hand_on` says.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `file` * | The name of the file, in the record's own folder in `work/`. | Text, up to 300 characters |

**What else is checked:**

- Two services on one day are told apart by their names.
- No words in it are from the ESV.

## A line of a service

One thing that happens in a service. What isn't known is left out.

> **Carried over.** This is how it is today, apart from what's named as new. We haven't gone over it for The Design yet.

**Where it is:** in a service or a saved order, under `lines`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/line.schema.json`

```json
{
  "label": "Reading",
  "kind": "scripture",
  "passage": "Psalm 23",
  "version": "BSB",
  "led_by": "Mia Lund",
  "posture": "stand"
}
```

| Field | What it's for | What you can write |
| --- | --- | --- |
| `label` * | What the church calls this line, in its own words: "Scripture/Prayer". For a song with no other name, the song's title. | Text, up to 200 characters |
| `kind` | What sort of line it is, only when that is clear. A section is a heading over the lines after it, up to the next section; a line that may be a heading or an item of its own has no kind. | One of `section`, `song`, `scripture`, `prayer`, `reading`, `creed`, `confession`, `response`, `sermon`, `offering`, `communion`, `baptism`, `announcement`, `music`, `other` |
| `title` | The song's, the reading's or the sermon's title. | Text, up to 200 characters |
| `passage` | The Scripture passage, as a reference such as "Psalm 100". Several are joined with "; ". | A reference that starts with a book of the Bible, like `John 10:1-18`. Several are joined with `; ` |
| `version` | The translation the passage's words are from, such as "BSB". | Text, up to 40 characters |
| `led_by` | Who leads it, as the church writes it: a name, several, or "Congregational". On the sermon's line, the preacher. | Text, up to 200 characters |
| `minutes` | How long it is planned to take, in minutes. | A number over 0 |
| `posture` | What the people are asked to do. | One of `stand`, `sit`, `kneel` |
| `direction` | A direction that is printed with the line, such as "All bow". | Text, up to 300 characters |
| `when` | For what comes before the service begins or after it ends. Left out for what is in it. | One of `before`, `after` |
| `notes` | Notes for those who lead and serve. Never printed or shown. | Text, up to 2,000 characters |
| `words` | The words said, in order, in parts: a new part each time the voice changes. Sung words go under song. | A list. [Each line has fields of its own](#a-line-of-a-service-words) |
| `after` | What is said after the passage is read, in the same parts as `words`: "The word of the Lord." "Thanks be to God." | A list. [Each line has fields of its own](#a-line-of-a-service-after) |
| `song` | Which song it is, and what's known about it beyond its title. | [Fields of its own](#a-line-of-a-service-song) |
| `arrangement` | Which of the song's arrangements is sung. | Small letters, digits and hyphens, like `main-channel` |
| `key` | The key it is sung in on the day, where that is not the arrangement's. | Text, up to 20 characters |
| `hymnals` | Where it is in the hymnals the people hold. Printed. | A list. [Each line has fields of its own](#a-line-of-a-service-hymnals) |
| `tune` | For a song: the tune it's sung to. | [Fields of its own](#a-line-of-a-service-tune) |
| `sermon` | On the sermon's line: the id of the sermon preached there. | Text |

<a id="a-line-of-a-service-words"></a>

### A line of a service: `words`

The words said, in order, in parts: a new part each time the voice changes. Sung words go under song.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `who` | Who says it: "leader", "all" (everyone together), or any other name, such as "women" or "reader 2". Left out when one person reads the whole. | Text, up to 120 characters |
| `verse` | For Scripture, the verse this part is: "3", or "2:1" where a new chapter begins. | Text |
| `text` | The words, with a line break wherever the church breaks the line. | Text, up to 20,000 characters |
| `direction` | In place of words: what the people are asked to do at this point, such as "All bow". | Text, up to 300 characters |

<a id="a-line-of-a-service-after"></a>

### A line of a service: `after`

What is said after the passage is read, in the same parts as `words`: "The word of the Lord." "Thanks be to God."

| Field | What it's for | What you can write |
| --- | --- | --- |
| `who` | Who says it: "leader", "all" (everyone together), or any other name, such as "women" or "reader 2". Left out when one person reads the whole. | Text, up to 120 characters |
| `verse` | For Scripture, the verse this part is: "3", or "2:1" where a new chapter begins. | Text |
| `text` | The words. | Text, up to 20,000 characters |
| `direction` | In place of words: what the people are asked to do at this point, such as "All bow". | Text, up to 300 characters |

<a id="a-line-of-a-service-song"></a>

### A line of a service: `song`

Which song it is, and what's known about it beyond its title.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `id` | The song's id in the church's library, if it's there. | Small letters, digits and hyphens, like `main-channel` |
| `key` | The key it is sung in, such as "G" or "Bb". | Text, up to 20 characters |
| `tempo` | Beats a minute. | A number over 0 |
| `verses` | The words, in headed parts, each written once. | A list. [Each line has fields of its own](#a-line-of-a-service-song-verses) |
| `order` | The order the parts are sung in, by their headings, with one named again each time it comes back. Left out when they are sung once each, as written. | A list. Each one: text |
| `composers` | Who wrote the words and the music. | Text, up to 300 characters |
| `copyright` | The copyright line as its owner words it, or "Public domain". | Text, up to 400 characters |
| `ccli` | The song's own CCLI number. The church's license number is a setting. | Text |

<a id="a-line-of-a-service-song-verses"></a>

#### A line of a service: song: `verses`

The words, in headed parts, each written once.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `name` * | The part's heading: "Verse 1", "Chorus", "Tag". | Text, up to 60 characters |
| `text` * | The words, one sung line to a line. | Text, up to 5,000 characters |

<a id="a-line-of-a-service-hymnals"></a>

### A line of a service: `hymnals`

Where it is in the hymnals the people hold. Printed.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `book` * | The hymnal, such as "Trinity Hymnal". | Text, up to 120 characters |
| `number` * | Its number there, as it is printed. | Text, up to 20 characters |

<a id="a-line-of-a-service-tune"></a>

### A line of a service: `tune`

For a song: the tune it's sung to.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `name` | The tune, such as "NICAEA". | Text, up to 80 characters |
| `meter` | Its meter, such as "11.12.12.10". | Text, up to 60 characters |

## Saved order

An order of service that others are begun from: what's the same every week.

> **Carried over.** This is how it is today, apart from what's named as new. We haven't gone over it for The Design yet.

**Where it is:** `data/saved-orders/<id>.json`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/saved-order.schema.json`

```json
{
  "id": "communion-sunday",
  "type": "saved-order",
  "name": "Communion Sunday",
  "time": "10:30",
  "lines": [
    {"label": "Call to worship", "kind": "response"},
    {"label": "Communion", "kind": "communion"}
  ]
}
```

| Field | What it's for | What you can write |
| --- | --- | --- |
| `id` * | The name, like `communion-sunday`. *Only ChurchKit writes it.* | Small letters, digits and hyphens, like `main-channel` |
| `type` * | What kind of record this is. *Only ChurchKit writes it.* | `saved-order` |
| `name` * | What it's called, like "Morning worship". | Text, up to 200 characters |
| `time` | When it begins. | A time on a 24-hour clock, like `10:30` |
| `also_at` | Other times that day with the same order. | A list. Each one: a time on a 24-hour clock, like `10:30` |
| `place` | Where it's held, if that's worth saying. | Text, up to 200 characters |
| `lines` | What happens in the service, in order. | A list. [Each line has fields of its own](records.md#a-line-of-a-service) |
| `sources` | For each field, where it came from. The title and the words of each post have a line of their own, and so has each copy in `media`, by its id. *Only ChurchKit writes it.* [Open](open-questions.md#typed-by-hand) | A table: the field, like `summary`, `posts.main-channel.post-video.words` or `media.stream`, with [fields of its own](records.md#where-a-field-came-from) |

## Song

One song in the church's library: who wrote it, its words, and the ways it's sung.

> **Carried over.** This is how it is today, apart from what's named as new. We haven't gone over it for The Design yet.

**Where it is:** `data/songs/<id>.json`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/song.schema.json`

```json
{
  "id": "d85a13f7-96c2-4e0b-b7a4-21f3e6c09d58",
  "type": "song",
  "title": "Holy, Holy, Holy",
  "authors": [
    {"name": "Reginald Heber", "role": "words"},
    {"name": "John B. Dykes", "role": "music"}
  ],
  "copyright": "Public domain",
  "tune": {"name": "NICAEA", "meter": "11.12.12.10"},
  "parts": [
    {
      "id": "v1",
      "kind": "verse",
      "number": 1,
      "lines": [
        "Holy, holy, holy! Lord God Almighty!",
        "Early in the morning our song shall rise to Thee;"
      ]
    }
  ],
  "arrangements": [{"id": "sunday", "order": ["v1"], "key": "D"}]
}
```

| Field | What it's for | What you can write |
| --- | --- | --- |
| `id` * | A UUID, made when the record begins. It says nothing about the record, so it never has to change. A record from before 0.12 keeps the id it has. *Only ChurchKit writes it.* | A UUID, like `6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6`. ChurchKit makes it |
| `type` * | What kind of record this is. *Only ChurchKit writes it.* | `song` |
| `title` * | The title. | Text, up to 200 characters |
| `other_titles` | Other names it goes by. | A list. Each one: text, up to 200 characters |
| `authors` | Who wrote it, and what each one did. | A list. [Each line has fields of its own](#song-authors) |
| `performers` | Who recorded or performs it. That isn't always who wrote it. | A list. Each one: text, up to 200 characters |
| `copyright` | The copyright line as its owner words it, or "Public domain". | Text, up to 400 characters |
| `ccli` | The song's own CCLI number. The church's license number is a setting. | Digits, in quotes, like `"1156"` |
| `hymnals` | The hymnals it's in. | A list. [Each line has fields of its own](#song-hymnals) |
| `tune` | The tune it's sung to. | [Fields of its own](#song-tune) |
| `themes` | What it's about. | A list. Each one: text, up to 80 characters |
| `scripture` | Passages it's drawn from. | A list. Each one: a reference that starts with a book of the Bible, like `John 10:1-18`. Several are joined with `; ` |
| `language` | The language it's in. | A language code, like `en` or `pt-BR` |
| `parts` | The words, in parts. Each part is written once. | A list. [Each line has fields of its own](#song-parts) |
| `arrangements` | The ways the church sings it. If there are none, the parts are sung once each, in the order they're written. | A list. [Each line has fields of its own](#song-arrangements) |
| `links` | Web addresses that go with it, like a recording to learn it from. | A list. [Each line has fields of its own](#song-links) |
| `files` | Files that go with it where it came from, like a chord chart. ChurchKit keeps their names, not the files. | A list. [Each line has fields of its own](#song-files) |
| `notes` | Notes for those who lead it. They're never printed or shown. | Text, up to 5,000 characters |
| `copies` | Where it was read from, so that reading again finds the same song. | A list. [Each line has fields of its own](#song-copies) |
| `apart` | Songs that look like this one, but that a person said are different. | A list. Each one: small letters, digits and hyphens, like `main-channel` |
| `openlp` | The song as a file that OpenLP can read. *Its file is only on this computer.* | [Fields of its own](#song-openlp) |
| `sources` | For each field, where it came from. The title and the words of each post have a line of their own, and so has each copy in `media`, by its id. *Only ChurchKit writes it.* [Open](open-questions.md#typed-by-hand) | A table: the field, like `summary`, `posts.main-channel.post-video.words` or `media.stream`, with [fields of its own](records.md#where-a-field-came-from) |

<a id="song-authors"></a>

### Song: `authors`

Who wrote it, and what each one did.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `name` * | Their name. | Text, up to 200 characters |
| `role` | What they did. `unknown` if the source doesn't say. | One of `words`, `music`, `translation`, `arrangement`, `unknown` |

<a id="song-hymnals"></a>

### Song: `hymnals`

The hymnals it's in.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `book` * | The hymnal. | Text, up to 120 characters |
| `number` * | Its number there. | Text, up to 20 characters |

<a id="song-tune"></a>

### Song: `tune`

The tune it's sung to.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `name` | The tune, such as "NICAEA". | Text, up to 80 characters |
| `meter` | Its meter, such as "11.12.12.10". | Text, up to 60 characters |

<a id="song-parts"></a>

### Song: `parts`

The words, in parts. Each part is written once.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `id` * | What an order calls it: "v1", "c". | Small letters, digits and hyphens, like `main-channel` |
| `kind` | What kind of part it is. | One of `verse`, `chorus`, `pre-chorus`, `bridge`, `tag`, `ending`, `other` |
| `number` | Which one, like 2 for the second verse. | A whole number, 1 or more |
| `label` | Its heading as the church writes it, where that is not its kind and number. | Text, up to 60 characters |
| `lines` * | The words, one sung line to a line. | A list. Each one: text |
| `breaks` | Where a slide may end inside the part: after this many lines. | A list. Each one: a whole number, 1 or more |
| `chords` | The same lines with their chords in them, in ChordPro. Never printed as words. | A list. Each one: text |

<a id="song-arrangements"></a>

### Song: `arrangements`

The ways the church sings it. If there are none, the parts are sung once each, in the order they're written.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `id` * | What a service calls it: "sunday", "short". | Small letters, digits and hyphens, like `main-channel` |
| `name` | Its name, like "Short version". | Text, up to 120 characters |
| `order` | The parts, in the order they're sung, by their ids. | A list. Each one: small letters, digits and hyphens, like `main-channel` |
| `key` | Such as "G" or "Bb". | Text, up to 20 characters |
| `tempo` | Beats a minute. | A number over 0 |
| `meter` | Such as "4/4". | Text, up to 20 characters |
| `notes` | For those who lead it. Never printed or shown. | Text, up to 2,000 characters |
| `pace` | How fast it is, if nobody has counted the beats. | `slow`: Slow<br>`medium`: In between<br>`fast`: Fast |

<a id="song-links"></a>

### Song: `links`

Web addresses that go with it, like a recording to learn it from.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `link` * | The address. | An address that starts with `https://` |
| `title` | What it is. | Text, up to 200 characters |

<a id="song-files"></a>

### Song: `files`

Files that go with it where it came from, like a chord chart. ChurchKit keeps their names, not the files.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `name` * | The file's name. | Text, up to 300 characters |
| `at` | Where it is: a configured provider, or any other name. | Text, up to 80 characters |
| `id_there` | Its id there. | Text |
| `link` | Its address. | Text |

<a id="song-copies"></a>

### Song: `copies`

Where it was read from, so that reading again finds the same song.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `at` * | Where: a configured provider, or any other name. | Text, up to 80 characters |
| `id_there` * | Its id there. | Text |
| `fetched` | When it was last read. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `seen` | A mark of what each field was there when it was last read, so that only what has changed there is taken again. | A table: a name, and then text |

<a id="song-openlp"></a>

### Song: `openlp`

The song as a file that OpenLP can read.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `file` * | The name of the file, in the record's own folder in `work/`. | Text, up to 300 characters |

**What else is checked:**

- A song that was read from somewhere is found again by its id there, even if its title changed. No two songs have the same id at the same place.
- The parts and the arrangements each have their id once, and an order names only parts that are there.
- `chords` has as many lines as `lines`.

## Person

Someone at the church: what they're called, their roles, what they may do, and how they're reached.

> **Partly decided.** [This page](people.md) says which parts are.

**Where it is:** `data/people/<id>.json`, or `private/people/<id>.json`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/person.schema.json`

```json
{
  "id": "john-carter",
  "type": "person",
  "name": "John Carter",
  "also_called": ["Pastor John"],
  "roles": ["pastor", "elder"],
  "reach": [
    {
      "by": "muse-network",
      "at": "John Carter",
      "answered": "2026-01-14T16:02:11Z"
    },
    {"by": "gmail", "at": "john@example.org"}
  ]
}
```

| Field | What it's for | What you can write | If left out |
| --- | --- | --- | --- |
| `id` * | The name, like `john-carter`. It never changes, even if the name does. A second person with the same name gets `-2`. | Small letters, digits and hyphens, like `main-channel` |  |
| `type` * | What kind of record this is. | `person` |  |
| `name` * | Their name, as it appears next to anything they approve. | Text, up to 200 characters |  |
| `also_called` | Other names the church uses, so that "Pastor John" on a sermon is known to be this person. [Open](open-questions.md#speaker-person) | A list. Each one: text, up to 200 characters |  |
| `roles` | Their roles at the church. Someone can have several. | A list. Each one: a role from the church's list, like `elder` |  |
| `may` | Permissions that this person has besides the ones that come with their roles. | A list. Each one: a [permission](people.md#permissions), like `run-flow`, or `change-` and a kind of record, like `change-sermon` |  |
| `reach` | How to reach them. The first way in the list is tried first. | A list. [Each line has fields of its own](#person-reach) |  |
| `every_way` | Whether to ask by every way at the same time. It's still one question. When it's settled, the other ways are told. | `true` or `false` | `false` |
| `owner` | Whether this is the person who writes in the agent's own chat. Exactly one person is. | `true` or `false` | `false` |

<a id="person-reach"></a>

### Person: `reach`

One way.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `by` * | Which configured provider carries the message, like `gmail` or `muse-network`. It has to have the tool `send-message`. | The id of a configured provider, like `main-channel` |
| `at` | Their address or name there. The provider says what it has to look like. Left out for the agent's own chat. | Text, up to 300 characters |
| `answered` | When an answer first came back this way. Until then, ChurchKit says that it hasn't been tried. It's taken off when the church changes its agent or its mailbox. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |

**What else is checked:**

- In the repository, they're only saved if it's private.
- A way is listed once. For a second address, use the one they read.
- There's always at least one person with the role `admin`, and exactly one `owner`.
- Every role is on the church's list, and a permission like `change-retreat` is for a kind of record that's there.

## The church as a record

The one record for what ChurchKit makes for the church as a whole. What the church tells ChurchKit is in its settings. A flow that works on the church keeps its data here.

> **Proposed.** This is a first draft that nobody has agreed to yet.

**Where it is:** `data/church.json`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/church.schema.json`

```json
{
  "id": "church",
  "type": "church",
  "sermon_website": {
    "folder": "work/church/church/website",
    "made": "2026-03-08T22:41:00Z",
    "sermons": 212,
    "print": "sha256:b7b7b7b7b7b7b7b7b7b7b7b7b7b7b7b7b7b7b7b7b7b7b7b7b7b7b7b7b7b7b7b7",
    "link": "https://sermons.example.org",
    "went_out": "2026-03-08T22:44:10Z"
  }
}
```

| Field | What it's for | What you can write |
| --- | --- | --- |
| `id` * | Always `church`. *Only ChurchKit writes it.* | Small letters, digits and hyphens, like `main-channel` |
| `type` * | What kind of record this is. *Only ChurchKit writes it.* | `church` |
| `sermon_website` | The sermon website that was made last. *Only ChurchKit writes it.* | [Fields of its own](#the-church-as-a-record-sermon-website) |
| `sources` | For each field, where it came from. The title and the words of each post have a line of their own, and so has each copy in `media`, by its id. *Only ChurchKit writes it.* [Open](open-questions.md#typed-by-hand) | A table: the field, like `summary`, `posts.main-channel.post-video.words` or `media.stream`, with [fields of its own](records.md#where-a-field-came-from) |

<a id="the-church-as-a-record-sermon-website"></a>

### The church as a record: `sermon_website`

The sermon website that was made last.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `folder` * | Where the finished website is, in `work/`. | Text, up to 300 characters |
| `made` * | When it was made. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `sermons` * | How many sermons are on it. | A whole number, 0 or more |
| `print` * | A mark of everything that's on it. | `sha256:` and 64 characters. ChurchKit works it out |
| `link` | Its address. | An address that starts with `https://` |
| `went_out` | When it was last put online. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |

## Where a field came from

What each field remembers next to its value: which version it is, who or what made it, from what, and who said yes.

> **Partly decided.** [This page](data.md#what-a-field-remembers) says which parts are. Open: [Where are old versions kept, and for how long?](open-questions.md#versions), [Whose word is it if someone changes a record in its file?](open-questions.md#typed-by-hand)

**Where it is:** in each record, under `sources`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/source.schema.json`

```json
{
  "version": 2,
  "by": "agent",
  "tool": "churchkit.make-picture",
  "churchkit": "0.12.0",
  "at": "2026-03-08T17:52:00Z",
  "made_from": {
    "sermon.title": 1,
    "sermon.passage": 1,
    "sermon.speaker": 1,
    "sermon.date": 1
  },
  "source_files": [
    "data/versions/sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6/picture/2/card.typ"
  ],
  "approval": {
    "state": "yes",
    "by": ["person.ada-vale"],
    "version": 2,
    "at": "2026-03-08T18:05:12Z",
    "question": "91c0"
  }
}
```

| Field | What it's for | What you can write | If left out |
| --- | --- | --- | --- |
| `version` * | Which version of the field this is. It goes up by one each time the field changes. | A whole number from 1 |  |
| `print` | A mark of exactly what this version says. | `sha256:` and 64 characters. ChurchKit works it out |  |
| `by` * | Who or what did it. | `person`: Somebody at the church<br>`agent`: The church's agent<br>`helper`: A helper<br>`tool`: Code, with no AI and no person<br>`hand`: Someone changed the file, and ChurchKit doesn't know who |  |
| `who` | The person, if a person gave it. | `person.` and their id, like `person.john-carter` |  |
| `tool` | The tool that made it, if one did. | The id of a configured provider, a dot and one of its tools, like `whisper.transcribe` |  |
| `model` | The AI model, if one was used. | Text, up to 80 characters |  |
| `churchkit` | The version of ChurchKit that saved it. After an update, that's how to find what an older one made. | Text, up to 20 characters |  |
| `at` * | When. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |  |
| `found` | Whether there was anything to find. `false` means that a tool looked and it wasn't there, like a passage nobody named. The field is empty then, and nobody looks again until what it was made from changes. | `true` or `false` | `true` |
| `made_from` | What it was made from. Everything in the contract's `remade_with` is always here. If one of these is something else now, this version is out of date. | A table: the field, like `sermon.transcript`, or a word like `look`, and then the version. For another record, or for something inside a field, it's a mark of what it said |  |
| `source_files` | If it was drawn from a design: the files of that design. They're kept in `data/versions/`, so that the next version can go on from them. | A list. Each one: text, up to 500 characters |  |
| `wanted` | What people wanted different since the last version that had its yes, the oldest first. When a new version has its yes, this is empty again, and the log keeps it. | A list. [Each line has fields of its own](#where-a-field-came-from-wanted) |  |
| `approval` | Where its yes stands. If the step has an `approval` line, it's here from the moment that the field is saved. If it isn't here, nobody has to say yes to it. | [Fields of its own](#where-a-field-came-from-approval) |  |

<a id="where-a-field-came-from-wanted"></a>

### Where a field came from: `wanted`

What one person wanted.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `person` * | Who. | `person.` and their id, like `person.john-carter` |
| `words` * | What they said, word for word. If they only picked an answer, it's the words of that answer. | Text, up to 5,000 characters |
| `version` * | The version that they were looking at. | A whole number from 1 |

<a id="where-a-field-came-from-approval"></a>

### Where a field came from: `approval`

Where its yes stands. If the step has an `approval` line, it's here from the moment that the field is saved. If it isn't here, nobody has to say yes to it.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `state` * | Where it stands. | `asked`: It needs a yes, and people are being asked<br>`yes`: It has every yes it needs<br>`change`: Someone wants it to be different<br>`canceled`: Someone doesn't want it at all. A later yes, or a wish for something different, takes it up again |
| `by` | Everyone whose yes counts for it. | A list. Each one: `person.` and their id, like `person.john-carter` |
| `version` * | The version that they were shown. | A whole number from 1 |
| `at` * | When this last changed. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `question` | The question. The log has everyone's words. | Four of the characters `0` to `9` and `a` to `f`, like `4f2a` |

**What else is checked:**

- If someone said more after the yes, `wanted` begins again with what they said.

## The church's topics

The topics that sermons are sorted by, in groups. A sermon can only have topics from this list.

> **Carried over.** This is how it is today, apart from what's named as new. We haven't gone over it for The Design yet.

**Where it is:** `data/topics.json`. **Who writes it:** The church, and ChurchKit if the church lets it add one. **Its schema:** `spec/schemas/topics.schema.json`

```json
[
  {
    "group": "Knowing God",
    "topics": [
      {
        "name": "God's Sovereignty",
        "about": "God's rule over all things, and his plan that cannot fail.",
        "synonyms": ["sovereign", "providence"]
      }
    ]
  }
]
```

| Field | What it's for | What you can write |
| --- | --- | --- |
| `group` * | The name of the group. | Text, up to 80 characters |
| `topics` * | Its topics. | A list. [Each line has fields of its own](#the-churchs-topics-topics) |

<a id="the-churchs-topics-topics"></a>

### The church's topics: `topics`

One topic.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `name` * | Its name. | Text, up to 80 characters |
| `about` | What it means, in a sentence. The website shows it. | Text, up to 300 characters |
| `synonyms` | Other words for it. They help the agent choose, and people search. | A list. Each one: text, up to 60 characters |

**What else is checked:**

- No topic is on the list twice.
