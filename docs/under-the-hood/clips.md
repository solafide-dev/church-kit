# Clips

A short piece of a sermon as a record of its own: how it is found, how its words get their times, and what happens when the sermon changes under it.

```mermaid
flowchart TD
  A[sermon with transcript] --> B[a piece is chosen]
  B --> C[its words are timed]
  C --> D[put in lines]
  D --> E[drawn as a video]
  E --> F[words of the post]
  F --> G[a person says yes]
  G --> H[posted]
```

These are tools, in an order a flow gives them. The kit begins none by itself.

## The record

<!-- church: data -->

```console
$ head -12 data/clips/2026-12-20-the-good-shepherd-he-lies-at-the-gate.json
{
 "id": "2026-12-20-the-good-shepherd-he-lies-at-the-gate",
 "type": "clip",
 "sermon": "2026-12-20-the-good-shepherd",
 "title": "He lies at the gate",
 "stretch": {
  "start": 49.0,
  "end": 81.33,
  "said": "There are other voices that call to us. They promise much and they give very little. But the sheep know the voice of the shepherd. He calls each of them by name and leads them out. When you are afraid, remember who lies at the gate."
 },
 "sources": {
  "sermon": {"by": "person", "tool": "find-clips", "at": "2026-12-22T15:00:00+00:00", "kit": "0.12.0"},
```

The stretch is in seconds of the sermon's transcript. `said` holds the words that were there when it was chosen, and is what everything after is compared with.

## Choosing

By a person, with `--start` and `--end`, or by the agent, from a job (`find-clips`):

```console
$ churchkit start clips --sermon 2026-12-20 --start 0:07 --end 0:47 --title "One opening"
  the words there: The first thing to see is ... sheep unless it went past him.
find-clips: 1 new, 0 updated
  clip/2026-12-20-the-good-shepherd-one-opening
$ churchkit start clips --sermon 2026-12-20 --start 0:49 --end 1:20
That piece is a clip already: clip/2026-12-20-the-good-shepherd-he-lies-at-the-gate. To move its ends: churchkit set clip/2026-12-20-the-good-shepherd-he-lies-at-the-gate stretch 49.0-81.33
[exit 1]
$ churchkit start clips --sermon 2026-12-20
This one is the agent's.
What to do is written in /home/you/church/work/_kit/find/job.md
[exit 1]
$ sed -n '/## What to hand back/,/^- .misheard/p' work/_kit/find/job.md
## What to hand back

A JSON list, the best first, and `[]` when there is none. Each is an object with all of these keys:

- `title`: a short name for the piece, three to six words, by which it is known here and in its post. Not a sentence of his in other words.
- `stretch`: `{"start": 447.0, "end": 481.9}`, in seconds as they stand in the transcript below. Begin where its first sentence begins, and end where its last ends. The kit finds the exact breath afterwards.
- `why`: why it is good by itself, in a sentence or two.
- `misheard`: a list of what could be taken wrongly, one line each. `[]` when you looked and found nothing.
```

An end within a second and a half of a sentence's is moved to it (`clips.to_sentences`). A piece that is a clip already is refused. An agent's piece has to have the length in the settings, words in it, and an answer to what could be misheard, which may be an empty list; a person's piece has none of this asked.

## The words' times

`time-words` cuts the sound out, hears it once more with the transcriber, and moves both ends to a quiet moment. It stops when what it hears is not what the transcript has. The agent then puts the words in lines, and `clip_words.timed` refuses a word that nobody said or that is left out.

These two and the drawing were read in the code and not run for this page: they need the transcriber's model.

## When the sermon changes

`clips.under` compares, each time the clip is looked at:

| State | When | What follows |
| --- | --- | --- |
| same | The words are where they were | nothing |
| moved | The same words, once, at another time | `time-words` moves it; not posted until then |
| changed | Other words there | not posted; a person looks |
| gone | No sermon, or no transcript here | without a sermon nothing more is done with it |

```console
$ sed -i 's/They promise much/They offer much/' data/transcripts/2026-12-20-the-good-shepherd.json
$ churchkit clips
2026-12-20-the-good-shepherd: The Good Shepherd
  clip/2026-12-20-the-good-shepherd-one-opening: "One opening", 0:07 to 0:46 (40 s)
    The first thing to see is this. Jesus ... reach the sheep unless it went past him.
  clip/2026-12-20-the-good-shepherd-he-lies-at-the-gate: "He lies at the gate", 0:49 to 1:21 (32 s)
    There are other voices that call to us. ... are afraid, remember who lies at the gate.
    the sermon's transcript has other words there now: "There are other voices that call ... remember who lies at the gate.". If the clip is somewhere else now: churchkit set clip/2026-12-20-the-good-shepherd-he-lies-at-the-gate stretch START-END
$ churchkit set 2026-12-20 public false
2026-12-20-the-good-shepherd: public = false
  its page comes off the website, because it is hidden
$ churchkit next clip/2026-12-20-the-good-shepherd-he
clip/2026-12-20-the-good-shepherd-he-lies-at-the-gate  (flow: clips)
  blocked times: Time a clip's words: a person has said that its sermon, 2026-12-20-the-good-shepherd, is not to be shown.
```

A clip of a sermon that was taken down is stopped (`clips.stopped`). **One that is posted already stays up:** `churchkit check` says to take it down by hand.

## Never twice

Before posting, `clips.may_post` stops when the clip is at that place already, when another clip that is the same piece is, or when the words changed. The same piece: the same words, or more than 85 percent of the same time (`clips.the_same`).

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| No clip goes out with other words under it than it was chosen with, nor the same piece twice to one place. Its words are those that were said. | To choose a piece that is whole; to look for what could be misheard. | Whether a piece is fair to the sermon it is from. "Found nothing" to the question of what could be misheard is taken as it is. |

Belongs with: [clips](commands/clips.md), [Cutting](cutting.md), [Cards and designs](designs.md).
