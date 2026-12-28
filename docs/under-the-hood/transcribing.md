# Transcribing

How a recording becomes timed sentences, what is done about what the program hears wrongly, and what happens when it is done again.

The program that hears is Whisper, on this machine (`tools/transcribe/`). What is done with what it says is in `kit/hearing.py`, apart from it.

```mermaid
flowchart TD
  A[recording] --> B[measure its sound]
  B --> C[louder copy if needed]
  C --> D[hear it in order]
  D --> E[hear the gaps again]
  E --> F[hear guessed words again]
  F --> G[mend full stops]
  G --> H[sentences with times]
```

| Step | Function | What it is for |
| --- | --- | --- |
| Measure | `sound.keep` | Silence, loudness, an empty channel. Told at the pause before posting |
| Louder copy | `sound.for_hearing` | Only when its loud parts are below -30 dB. The recording itself stays |
| In order | `hearing.in_order` | Gets out of a loop, where one phrase is written again and again |
| Gaps | `hearing.fill` | Two seconds or more of sound with no words are heard by themselves |
| Guesses | `hearing.put_right` | Words that were given no time are heard with what is around them |
| Between songs | `hearing.between_songs` | Speech is kept and singing left out, by how fast the words come |
| Full stops | `hearing.punctuate` | Read again for the punctuation alone. No word is changed by it |

A line the program itself was unsure of is left out and kept beside the text (`invented`), with its time. `churchkit transcripts SERMON --put-back` lists them.

## The file

<!-- church: data -->

```console
$ head -14 data/transcripts/2026-12-20-the-good-shepherd.json
{
 "model": "large-v3-turbo",
 "duration": 178.0,
 "filled": [],
 "refill": 2.0,
 "unheard": [],
 "punctuated": 40,
 "invented": [],
 "segments": [
  [0.0, 4.92, "Please open your Bibles to the Gospel of John, chapter ten."],
  [7.0, 9.82, "The first thing to see is this."],
  [14.0, 17.88, "Jesus says that he is the gate for the sheep."],
  [21.0, 26.3, "A sheepfold in those days was a wall of stones with one opening."],
  [28.0, 32.02, "The shepherd lay down in that opening at night."],
```

One sentence to a line: start, end, text. (This one was given by hand.)

| Key | What it says |
| --- | --- |
| `filled` | Stretches that had no words at first and were heard again |
| `unheard` | Sound that still has none |
| `invented` | Lines left out |
| `refill`, `punctuated`, `measured` | What this transcript was looked at for, so that an older one can be told |

When each word was said is in `work/ID/words.json`, on that machine only, and is what lets a cut fall between two words.

## When there is no speech, no model, no program

`transcribe` stops with "No speech was found in the recording" when nothing came out. The programs it needs are fetched when the kit was started by `churchkit` (`start.need`), and the model is downloaded in the first run. In "auto", a graphics card that cannot be used is said and passed over for the processor.

A run says how long it may take and then little (`runner.say_how_long`). Stopped in the middle, nothing is saved, and the step is still to do: there is no part of a transcript to go on from.

## Done again

A new transcript in place of an old one is compared with it, word by word without punctuation (`remade.changed`).

```mermaid
flowchart TD
  A[a new transcript] --> B{another recording?}
  B -- yes --> R[read it all again]
  B -- no --> C{much changed?}
  C -- no --> S[summary stays]
  C -- yes --> D{who wrote it?}
  D -- the agent --> W[open that step]
  D -- a person --> S
```

"Much" is more than 5 words in 100 (`much` in the settings), or 100 words in one place (`remade.PASSAGE`).

This comes only where the kit itself puts a new transcript in. When a person corrects the file by hand, nothing opens the summary:

<!-- hidden: churchkit do 2026-12-27 read
printf 'Sam teaches that the shepherd is the gate.\n' > work/2026-12-27-the-gate/read/answer.md
churchkit do 2026-12-27 read
churchkit go 2026-12-27 -->

```console
$ sed -i 's/gate for the sheep/door for the sheep/' data/transcripts/2026-12-27-the-gate.json
$ churchkit next 2026-12-27
2026-12-27-the-gate  (flow: lesson)
  ready   subtitles: Make subtitles from the transcript (code), again: the transcript changed since this was done
            churchkit do 2026-12-27-the-gate subtitles
  later   approve: Pause: Can this sermon be shown with this title and summary? (a person), after subtitles
```

(The transcript had been read and the subtitles made before.)

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| A stretch with sound and no words is heard again, and what is left is named. A transcript a person gave or changed is not replaced by a step. | To leave the command alone while it runs; to listen where it says so. | Words that were misheard: names above all. A sentence that reads well is never doubted. |

What was run for this page: one transcription of four minutes of a computer's voice, with the model `small`, on a processor. It heard "good shepherd" as "God Shepherd" and said nothing of it. How well it does on a real recording is not established here.

Belongs with: [transcripts](commands/transcripts.md), [Cutting](cutting.md), [Sound and video](sound-and-video.md).
