# The data format

This page is for programmers. It describes every file in `data/`, in case you're writing a tool or connecting a system of your own. This is
data format 3.

You don't need any of this to correct a sermon. Use `churchkit set` for that
([Fixing things](fixing-things.md)). To see what's saved for one sermon, run `churchkit show SERMON`.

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
  dropped/<day>/                   copies of what a command removed or replaced
```

`data/` is saved in the church's repository. `work/` stays on the computer. The records are UTF-8 JSON.
`churchkit check` checks every file and doesn't change anything. The shape of each piece is a JSON Schema in
`contracts/pieces/`, and `churchkit pieces --schema` prints them all.

**A sermon has two files.** The record has everything that lasts: what the sermon is, where its recording
is, what was posted, where each detail came from, and its history. The progress file has the work that's still going
on: which flows the sermon is on, which steps are done, the working files, and any posts that haven't gone out yet. When
the last flow is finished, ChurchKit deletes the progress file and adds a line to the record's history.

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

That's enough for a page on the website. Use ChurchKit's commands instead of writing files yourself, if you can. They check
the format and record where each detail came from. If your program does write files, run `churchkit check` afterward.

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
| `id` | The name of its files, and the last part of its web address: the date and the title, in lower case with hyphens. It never changes once the sermon is public. If two sermons have the same day and title, the second one ends in `-2`. A sermon with no title yet uses `sermon` instead, and gets its real id when you add the title. |
| `type` | `"sermon"`. |
| `title`, `date`, `speaker` | The title, the day (in the church's time zone), and who preached. |
| `passage` | `"Ephesians 6:10-20"`. Separate several passages with `"; "`, and more verses from the same chapter with a comma: `"Isaiah 54:7-8, 10"`. |
| `topical` | `true` if the sermon draws on several passages instead of being preached from one. |
| `description` | The church's own description, as it was posted. |
| `summary`, `topics`, `sections` | A short summary that comes only from the transcript; the sermon's topics, using names from `data/topics.json`; and which parts of the sermon cover each topic, in seconds. |
| `picture` | `file`, a copy inside `data/` of at most about 400 KB, or `url`, an `https://` address. |
| `ai_content` | `true` if the recording was made or altered with AI, such as a test sermon with an AI voice. YouTube posts then say so. |
| `public` | Whether the website can show it. See [below](#when-it-is-on-the-website). |
| `note` | A note shown under the transcript: "The recording ends early." |
| `transcript` | The name of the transcript file, the `model` that made it, its `duration`, a fingerprint of the words as ChurchKit wrote them (`made`), and `timed_on`, the copy of the recording that its times match. |

### Where the recording exists: `media`

There's one entry for each copy of the recording: a livestream, a podcast episode, a video, or the original in a folder.

| Key | What it holds |
| --- | --- |
| `id` | The name of this copy: `"stream"`, `"youtube"`, `"podcast"`. |
| `at` | Where it is: `"youtube"`, `"spotify"`, `"podcast"`, `"drive"`, or any other name. |
| `kind` | `"audio"` or `"video"`. |
| `url` | The page where a person can open it. |
| `file_url`, `bytes` | The address of the audio file itself, so the website can play it, and its size. |
| `id_there` | That site's own id for it. |
| `duration` | How long the whole file is, in seconds. |
| `sermon_bounds` | Where the sermon starts and ends in this file: `start` and `end`, in seconds. If the file is just the sermon, that's 0 and the last second. |
| `shift` | How many seconds later this copy's times are than the transcript's. It's only there if the two `start` times don't already show that. |
| `play` | `false` if the website shouldn't play it, because it was taken down, made private, or is only for the church. |

ChurchKit works out the sermon's length from these entries, and where to start playing a recording of the whole
service. It doesn't save either one anywhere else.

### The day it goes out: `goes_out`

A date, with or without a time, in the church's time zone: `"2026-12-28"`, `"2026-12-28 18:00"`. The posting steps wait for it. Without one, a sermon or clip doesn't wait.

### Where it goes: `goes_to`

A list of places, `["facebook", "facebook-story"]`, using the names from the posting steps. Without it, the sermon or clip goes everywhere its flow posts.

### What was put out: `posts`

There's one entry for each post. ChurchKit checks this list before it posts anything, so nothing gets
posted twice.

| Key | What it holds |
| --- | --- |
| `at` | The place, using the name in the church's flow. |
| `when` | When it was posted, with the time zone. |
| `media` | The `id` of the copy in the post. If the post only had a link, this is left out. |
| `url`, `id_there` | The post's address and that site's id for it, if they're different from the copy's. |
| `title`, `words` | The title and text of the post. |

### Who gave what: `sources`

There's one entry for each detail. For example, `media.youtube` is one copy of the recording, `media.youtube.sermon_bounds` is where the sermon is
in it, `posts.facebook` is one post, and `posts.facebook.words` is its text.

| Key | What it holds |
| --- | --- |
| `by` | `"person"`, `"agent"` (an agent, or a language model) or `"tool"` (a program). |
| `tool`, `model` | The tool, and the model if one answered. The tool `measure` means ChurchKit only measured the file. `shift` means it worked out the value from another copy. |
| `at`, `kit` | When, and which version of ChurchKit. |
| `was` | The old value, if it's short and a tool replaced another tool's. |

Three rules:

- **If a detail has no entry, a person entered it.** So a file you write by hand doesn't need `sources`.
- **A tool or an agent never replaces what a person entered.** ChurchKit tells you when it keeps a person's version.
- **A tool, an agent or a person can replace what a tool entered.**

There's one exception: a job that's meant to change something. Cutting a recording, for example, adjusts the
times in the transcript. The transcript still counts as the person's.

### What has happened to it: `history`

A list of events, oldest first. ChurchKit only adds to it and never rewrites it.

| `what` | What happened |
| --- | --- |
| `made` | The record was started. |
| `finished` | It finished a flow. This has the `flow`, the `steps` that were done, who `approved` it and when, details about the recording (`recording`), and any text that was never posted (`unsent`). If the pause named people, it also has who was asked and what they answered. |
| `left` | It was taken off a `flow` before it finished, or the flow lost a step while it was on it (`still_on`, and the `note` says which). This has the `steps` that were done, who `approved` them, and what was `asked` and never settled. |
| `changed` | Something changed after that: which `parts`, what it `was` if that's short, and a `note` that says why. |
| `repaired` | Something was repaired, such as a transcript that was made again. |
| `moved` | It was converted to a newer data format. |
| `noted` | Someone added a note (`churchkit note`). |

Normal weekly steps don't add anything here. You'll find those in `sources`.

### When it is on the website

`public` becomes `true` when someone approves the sermon at the pause in its flow, or right away if the flow has no pause. If a
person sets it, it stays that way. `public: false` keeps the sermon off the website, and nobody is asked to work on it. If ChurchKit can't
read the flow's file, it doesn't change `public`.

The website then shows the sermon once it has a title, a date, and either something to play or a transcript to read. The website
can play a copy that has a `file_url` or is a YouTube video, unless it says `play: false`.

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
| `flows` | Each flow it's on, with notes about each step. A step can have: when it was `done`, the `tool` and who did it (`by`), and a `note`; `showed`, a short digest of the details that are visible in what it made; `again`, if it has to be redone; and `not_yet`, the reason a tool gave for waiting. A question has when it was `asked`, what it was about, and a mark for each card it `offered` as a choice. If the pause names people, it also has `asked_of` (who was asked, `at` what time, and which `way`), `answers` (who answered, `by`; what they `said`; and their `words`), `earlier` (the same for an earlier version of the question), and `of` (everyone who counted as "all" when it was asked). `(missing)`, in place of a step, has who was asked for missing details. |
| `finished` | The flows it has finished, if it's still on another one. |
| `files` | The working files, by their names in `work/<id>/` on the computer that made them. For the recording, it also has the length, the loudness, and where the sermon is in it. |
| `words` | The title and text for each place where it hasn't been posted yet. They move to the post when it goes out. |
| `filed`, `cut_again` | That the original recording was moved to the folder for finished ones; and a new start and end that are waiting for approval. |
| `stand_in_id`, `page_stays` | That the id is temporary until there's a title; and that the sermon already had a page, which stays. |

Each fact is only in one of the two files.

A flow for the whole church saves its run in `data/progress/church/<flow>.json`, with `run` (when it
started), `about` (what people were asked), `last` (the run before it), and `kept` (every earlier run that asked people something and got an answer).

## The other types

Orders of service, songs and your own types of records all have `id`, `type`, `sources` and
`history` too, plus their own details: [Orders of service](orders-of-service.md#what-a-service-holds),
[Songs](songs.md#what-a-song-holds), [Clips in detail](clips-in-detail.md#a-clip-is-a-thing-of-its-own), [Keeping track of anything else](data-types.md). A person has `name`, `also_called`,
`titles`, `reach` (a list of ways to reach them, with `by` and `at`), and `at_once`, which is true if they're asked every way at the same time ([People](people.md)). If a record came from another
system, `from` says where, or `copies` for a song. It has the place (`at`), the record's `id` there, and when it was
`fetched`.

If you keep a type on one computer only, it isn't in `data/`. The record is
`work/<type>/<id>/record.json`, with `progress.json` next to it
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

Each segment has a start and an end, in seconds, and the words. The other keys show what the transcriber found.
Their times are in seconds, too:

| Key | What it holds |
| --- | --- |
| `filled` | Each part that had sound but no words after the first pass, and was transcribed again by itself. This includes speech between songs that was found by listening to a long part once more. |
| `refill` | The shortest part it looked for, in seconds. |
| `punctuated` | How many words in a row without a period make ChurchKit read a passage again for its punctuation. It's there even if no passage needed it. |
| `invented` | Everything that was left out, with its times: lines the transcriber probably made up during music or a pause, lines it kept repeating, and words it wrote twice where two parts meet. If something was really said, put it back with `churchkit transcripts SERMON --put-back "LINE"`. |
| `unheard` | Each part that has sound but still no words: the start, the end, and how many seconds have sound. |
| `measured` | The shortest part ChurchKit looked for when it checked an older transcript later. |

## The topic list

`data/topics.json` has groups of topics:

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

`synonyms` help the agent choose a topic, and help people find it when they search. Each topic needs a different
name. If a sermon uses a topic that isn't on this list, the website doesn't show that topic, and
`churchkit check` tells you.
