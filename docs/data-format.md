# The data format

What is in `data/`, for anyone who writes a tool, or feeds the kit from a system of their own. This is
data format 3.

You do not need this to correct a sermon: `uv run kit set` does that
([Fixing things](fixing-things.md)). To see what one sermon holds, `uv run kit show SERMON`.

```
data/
  kit.json                         the format: {"format": 3}
  topics.json                      the church's list of topics
  sermons/<id>.json                a sermon: what lasts
  transcripts/<id>.json            its transcript
  pictures/<id>.jpg                its picture
  services/<id>.json               an order of service
  songs/<id>.json                  a song
  saved-orders/<id>.json           an order that services begin from
  clips/<id>.json                  a clip of a sermon
  people/<id>.json                 a person: their titles, and how they are reached
  agreed/                          how flows, settings, titles and ways were when somebody who may said yes, a file for each; and each word given
  agreed-<provider or tool>.json   the same, of a setting that the website is sent by
  custom-<type>/<id>.json          a record of a type of the church's own
  progress/<type>/<id>.json        the work still being done on one of them
work/
  <id>/                            a sermon's recording, video and subtitles
  <type>/<id>/                     the files made from anything else, such as a bulletin
```

`data/` is saved in the church's repository. `work/` stays on the machine. All of it is UTF-8 JSON, and
`uv run kit check` checks every file and changes nothing. The shape of each piece is a JSON Schema in
`contracts/pieces/`; `uv run kit pieces --schema` prints them.

**Two files for one sermon.** The record holds what lasts: what the sermon is, where its recording
exists, what was posted, who gave each part, and what has happened to it. The work holds what is in
hand: which flow it is on, which steps are done, the working files, the words of posts to come. When
the last flow is finished, the work's file goes, and the record has a line that says so.

## The least a sermon needs

```json
{
 "id": "2026-03-08-the-good-shepherd",
 "type": "sermon",
 "title": "The Good Shepherd",
 "date": "2026-03-08",
 "public": true,
 "media": [
  {"id": "podcast", "at": "podcast", "kind": "audio", "url": "https://example.org/41", "file_url": "https://example.org/41.mp3"}
 ]
}
```

With that it has a page on the website. Prefer the kit's commands to writing a file yourself: they check
the shape and note who gave what. A program that writes files runs `uv run kit check` afterwards.

## A sermon

```json
{
 "id": "2026-03-08-the-good-shepherd",
 "type": "sermon",
 "title": "The Good Shepherd",
 "date": "2026-03-08",
 "speaker": "John Smith",
 "passage": "John 10:1-18",
 "summary": "In this sermon on John 10, John shows ...",
 "topics": ["Who Jesus Is", "Assurance of Salvation"],
 "sections": [
  {"topic": "The Gospel", "start": 1412, "end": 1630, "note": "The shepherd lays down his life"}
 ],
 "picture": {"file": "pictures/2026-03-08-the-good-shepherd.jpg"},
 "public": true,
 "media": [
  {"id": "stream", "at": "youtube", "kind": "video", "url": "https://www.youtube.com/watch?v=zyx987WVU_1", "duration": 5400, "sermon_bounds": {"start": 1680, "end": 4092.5}, "play": false},
  {"id": "youtube", "at": "youtube", "kind": "video", "url": "https://www.youtube.com/watch?v=abc123XYZ_0", "id_there": "abc123XYZ_0", "duration": 2412.5, "sermon_bounds": {"start": 0, "end": 2412.5}}
 ],
 "transcript": {"file": "transcripts/2026-03-08-the-good-shepherd.json", "model": "large-v3-turbo", "duration": 2412.4, "made": "sha256:...", "timed_on": "youtube"},
 "posts": [
  {"at": "youtube", "when": "2026-03-08T18:20:00+00:00", "media": "youtube", "title": "The Good Shepherd | John 10:1-18", "words": "The words under the video."},
  {"at": "facebook", "when": "2026-03-08T18:24:00+00:00", "url": "https://www.facebook.com/100064/posts/122", "title": "The Good Shepherd", "words": "This Sunday ..."}
 ],
 "sources": {
  "summary": {"by": "agent", "tool": "read-transcript", "at": "2026-03-08T17:52:00+00:00", "kit": "0.8.0", "model": "agent"},
  "media.youtube": {"by": "agent", "tool": "post", "at": "2026-03-08T18:20:00+00:00", "kit": "0.8.0"}
 },
 "history": [
  {"at": "2026-03-08T17:40:00+00:00", "kit": "0.8.0", "what": "made", "by": "person", "tool": "take-in"},
  {"at": "2026-03-08T18:25:00+00:00", "kit": "0.8.0", "what": "finished", "flow": "weekly", "approved": [{"step": "approve", "by": "the pastor", "at": "2026-03-08T18:05:00+00:00", "note": "by email"}], "steps": ["take-in", "read", "approve", "youtube", "facebook", "publish"]}
 ]
}
```

### What it is

| Key | What it holds |
| --- | --- |
| `id` | The name of its files, and the last part of its page's address: the date and the title, in lower case with hyphens. Once the sermon is public it never changes. A second one of the same day and title has `-2`. A sermon with no title yet has `sermon` in its place, and takes its real id when the title comes. |
| `type` | `"sermon"`. |
| `title`, `date`, `speaker` | The title as the church words it; the day, in the church's time zone; who preached. |
| `passage` | `"Ephesians 6:10-20"`. Several are joined with `"; "`, and more verses of one chapter with a comma: `"Isaiah 54:7-8, 10"`. |
| `topical` | `true` when it draws on several passages and is not preached from one. |
| `description` | The church's own words about it, as they were posted. |
| `summary`, `topics`, `sections` | A short write-up from the transcript alone; what it is about, by names from `data/topics.json`; and the stretches that teach on a topic, in seconds. |
| `picture` | `file`, a copy inside `data/` of at most about 400 KB, or `url`, an `https://` address. |
| `ai_content` | `true` when the recording is AI-generated or altered, such as a test sermon read by a made-up voice. A post to YouTube then says so. |
| `public` | Whether the website may show it. [Below](#when-it-is-on-the-website). |
| `note` | A line shown under the transcript: "The recording ends early." |
| `transcript` | Which file it is, the `model` that made it, its `duration`, a fingerprint of its words as the kit wrote them (`made`), and `timed_on`: the copy its times are counted on. |

### Where the recording exists: `media`

One entry for each copy, wherever it is: a live stream, an episode, a video, the original in a folder.

| Key | What it holds |
| --- | --- |
| `id` | What this copy is called here: `"stream"`, `"youtube"`, `"podcast"`. |
| `at` | Where it is: `"youtube"`, `"spotify"`, `"podcast"`, `"drive"`, or any other name. |
| `kind` | `"audio"` or `"video"`. |
| `url` | Its page, for a person to open. |
| `file_url`, `bytes` | The address of the sound file itself, which the website can play, and its size. |
| `id_there` | The place's own id for it. |
| `duration` | How long the whole file is, in seconds. |
| `sermon_bounds` | Where the sermon is in it: `start` and `end`, in seconds of that file. A file that is the sermon alone has 0 and its last second. |
| `shift` | Only where the two starts do not say it: how many seconds later than the transcript's this copy's times are. |
| `play` | `false` when the website should not play it: it was taken down, made private, or is kept for the church alone. |

So how long the sermon is, and how to play a copy that holds a whole service from the right moment, are
worked out from the copies and written nowhere else.

### The day it goes out: `goes_out`

A date, with an hour behind it or without, by the church's clock: `"2026-12-28"`, `"2026-12-28 18:00"`. The steps that post it wait for that day. A sermon or a clip without one waits for nothing.

### Where it goes: `goes_to`

A list of places, `["facebook", "facebook-story"]`, by the names of the steps that post. Left out, it goes wherever its flow takes it.

### What was put out: `posts`

One entry for each post. Whether a sermon is posted to a place is read here, so that nothing is
posted twice.

| Key | What it holds |
| --- | --- |
| `at` | The place, by the name the church's flow gives it. |
| `when` | When it went out, with its zone. |
| `media` | The `id` of the copy it carried. A post that only had a link has none. |
| `url`, `id_there` | Its address and the place's id for it, where they are not those of the copy. |
| `title`, `words` | What it went out with. |

### Who gave what: `sources`

One entry for each part. `media.youtube` is one copy, `media.youtube.sermon_bounds` where the sermon is
in it, `posts.facebook` one post, and `posts.facebook.words` its words.

| Key | What it holds |
| --- | --- |
| `by` | `"person"`, `"agent"` (an agent, or a language model) or `"tool"` (a program). |
| `tool`, `model` | The tool, and the model where one answered. The tool `measure` only measured the file, and `shift` worked the value out from another copy. |
| `at`, `kit` | When, and by which version of the kit. |
| `was` | A short value that was there before, when a tool replaced another tool's. |

Three rules:

- **A part with no entry is a person's word.** So a file written by hand needs no `sources`.
- **A person's word is not replaced** by a tool or an agent. The kit says that it was kept.
- **A tool's part may be replaced** by another tool, an agent or a person.

The one exception is a job whose whole purpose is to change a thing: cutting a recording moves the
transcript's times. The part stays the person's.

### What has happened to it: `history`

Lines, oldest first, never rewritten.

| `what` | When there is a line |
| --- | --- |
| `made` | The record was begun. |
| `finished` | It finished a flow: `flow`, the `steps` that were done, who `approved` it and when, with whom was asked and what they answered where the pause said whom, what the recording was (`recording`), and words that were never posted (`unsent`). |
| `changed` | Something was changed after that: `parts`, what it `was` if that is short, and a `note` that says why. |
| `repaired` | A repair, such as a transcript made again. |
| `moved` | It was moved to a newer data format. |
| `noted` | Somebody added a note (`uv run kit note`). |

The ordinary steps of a week make no lines: `sources` has them.

### When it is on the website

`public` is `true` once somebody has said yes at the pause in its flow, or when its flow has no pause. What a
person sets stands: `public: false` keeps it off, and nobody is asked to work on it. While its flow
cannot be read, `public` is left as it was.

A sermon is then shown once it has a title, a date, and something to play or a transcript to read. A
copy can be played when it has a `file_url` or is a video on YouTube, and does not say `play: false`.

## The work on it

`data/progress/sermon/<id>.json`:

```json
{
 "for": "sermon/2026-03-15-the-true-vine",
 "files": {
  "recording": {"file": "leveled.mp3", "original": "Sunday morning.wav", "kind": "audio", "duration": 2412.5, "loudness": -16.1, "sermon_bounds": {"start": 0, "end": 2412.5}},
  "video": {"file": "video.mp4"}
 },
 "words": {
  "facebook": {"title": "The True Vine", "words": "This Sunday ..."}
 },
 "flows": {
  "weekly": {
   "transcribe": {"done": "2026-03-15T17:50:00+00:00", "tool": "transcribe", "by": "tool"},
   "approve": {"waits_for": "a person", "asked": "2026-03-15T18:10:00+00:00", "asked_about": {"title": "9b1c..."}}
  }
 },
 "sources": {
  "recording": {"by": "tool", "tool": "level-audio", "at": "2026-03-15T17:44:00+00:00", "kit": "0.8.0"}
 }
}
```

| Key | What it holds |
| --- | --- |
| `flows` | Each flow it is on, with what is noted of each step: `done`, the `tool` and who (`by`), a `note`; `showed`, a short digest of what could be seen in what it made; `again`, when it is to be done over; for a question, when it was `asked`, about what, and the mark of each card it `offered` to choose from; and why a tool said `not_yet`. For a question that says whom it asks: `asked_of` (whom, `at` what time and by which `way`), `answers` (`by` whom, what they `said`, and their `words`), `earlier` (the same of a question that was put before), and `of`, who "all" were when it was put. `(missing)` in place of a step holds whom it was asked for what is missing. |
| `finished` | The flows it has finished, where another is still going on. |
| `files` | The working files: their names in `work/<id>/` on the machine that made them, and of the recording its length, loudness and where the sermon is in it. |
| `words` | The title and words written for each place and not posted yet. They move to the post when it goes out. |
| `filed`, `cut_again` | That the original was moved to its folder for the ones that are done; and a new start and end that wait for a yes. |
| `stand_in_id`, `page_stays` | That the id is a stand-in until there is a title; and that its page was there before, and stays. |

A fact is in one of the two files only.

A run of a flow for the church as a whole is `data/progress/church/<flow>.json`, with `run` (when it
began), `about` (what was put to people in it), `last` (the run before it), and `kept` (every run before it that put something to people and had an answer).

## The other types

An order of service, a song and a record of the church's own have the same `id`, `type`, `sources` and
`history`, and their own pieces between them: [Orders of service](orders-of-service.md#what-a-service-holds),
[Songs](songs.md#what-a-song-holds), [Clips in detail](clips-in-detail.md#a-clip-is-a-thing-of-its-own), [Keeping track of anything else](data-types.md). A person has `name`, `also_called`,
`titles`, `reach`, a list of ways with `by` and `at`, and `at_once`, true for somebody who is asked by all of them at the same time ([People](people.md)). One read from an outside system also
says so: `from`, or for a song `copies`, with where it is (`at`), its `id` there and when it was
`fetched`.

A type that the church keeps on one machine is not in `data/`: its record is
`work/<type>/<id>/record.json`, with `progress.json` beside it
([Settings](settings.md#where-each-kind-of-thing-is-kept)).

## A transcript

`data/transcripts/<id>.json`, with one sentence on a line:

```json
{
 "model": "large-v3-turbo",
 "duration": 2412.4,
 "segments": [
  [6.77, 10.63, "Good morning. Please turn with me to John chapter ten."],
  [11.96, 18.22, "This morning we come to one of the best known pictures in all of Scripture."]
 ]
}
```

Each segment is its start and end in seconds and its words. More keys say what the transcriber measured,
in the same seconds:

| Key | What it holds |
| --- | --- |
| `filled` | Each stretch that still had sound and no words when the whole had been transcribed in order, and was transcribed again by itself. What was said between songs, and found by hearing a long stretch once more, is here too. |
| `refill` | The shortest such stretch it looked for, in seconds. |
| `punctuated` | How many words without a full stop make a passage that is read again for its punctuation. It is there whether or not one was found. |
| `invented` | Each thing left out, with its times: a line the transcriber most likely made up in music or a pause, one it said again and again, and words it said twice where two parts meet. One that was really said is put back with `uv run kit transcripts SERMON --put-back "LINE"`. |
| `unheard` | Each stretch that has sound and still no words: start, end, and how many seconds of it have sound. |
| `measured` | The shortest stretch looked for when an older transcript was measured afterwards. |

## The topic list

`data/topics.json`: groups, each with its topics.

```json
[
 {
  "group": "Knowing God",
  "topics": [
   {
    "name": "God's Sovereignty",
    "about": "God's rule over all things, and his plan that cannot fail.",
    "synonyms": ["sovereign", "providence", "God's will", "election"]
   }
  ]
 }
]
```

`synonyms` help the reader choose a topic, and help people find it in search. No two topics share a
name. A name that a sermon has and this list does not is left off the website, and
`uv run kit check` says so.
