# Cutting a sermon from a service

How the start and stop are said, asked about and cut, and how the cut is made again.

```mermaid
flowchart TD
  A[whole service] --> B[transcript]
  B --> C[start and stop are said]
  C --> D[a person is asked]
  D -- yes --> E[cut]
  D -- other times --> C
  E --> F[times moved along]
  E -- kept in work/ --> A
```

"A person is asked" is there only when the flow has a pause before the cut. The tool cuts without one.

## Where the sermon is

`sermon_bounds` is a start and an end in seconds of the transcript. It comes from the agent, who names two sentences by their times (`read-transcript` with `whole_service`), or from a person with `churchkit set`. A recording that was only measured has 0 and its length, and that does not count as said (`records.bounds_given`).

An agent's answer under five minutes is not taken, and the way to give it by hand is printed (`SHORTEST` in `tools/read-transcript/tool.py`).

<!-- church: data -->
<!-- hidden: ffmpeg -v error -f lavfi -i sine=frequency=200:duration=465 -b:a 32k service.mp3
churchkit start cut --file service.mp3 --date 2026-12-28 --title "The Gate, whole"
churchkit set 2026-12-28 transcript "$(cat $GIVEN/service.json)" -->

```console
$ churchkit set 2026-12-28 sermon_bounds '{"start": 27, "end": 443}'
2026-12-28-the-gate-whole: sermon_bounds set
  the sermon starts at 0:27 (27.0 s). First words kept: "The first thing to see is this. Jesus says that he is", from 0:28 (28.0 s). Last words left out before them: "room. Please open your Bibles to the Gospel of John, chapter ten.", until 0:25 (25.9 s). There is sound at that moment and no pause, though no word is near: music, most often.
  it ends at 7:23 (443.0 s). Last words kept: "full. Let us pray. Father, thank you for the good shepherd. Amen.", until 7:21 (441.9 s). First words left out after them: "Thank you, Sam. We will now sing together.", from 7:28 (448.0 s). There is sound at that moment and no pause, though no word is near: music, most often.
$ churchkit next 2026-12-28
2026-12-28-the-gate-whole  (flow: cut)
  ready   ask-cut: a pause for a person. Does the sermon start and stop at the right words?
            tell them as you ask: the sermon starts at 0:27 (27.0 s). First words kept: "The first thing to see is this. Jesus says that he is", from 0:28 (28.0 s). Last words left out before them: "room. Please open your Bibles to the Gospel of John, chapter ten.", until 0:25 (25.9 s). There is sound at that moment and no pause, though no word is near: music, most often.
            tell them as you ask: it ends at 7:23 (443.0 s). Last words kept: "full. Let us pray. Father, thank you for the good shepherd. Amen.", until 7:21 (441.9 s). First words left out after them: "Thank you, Sam. We will now sing together.", from 7:28 (448.0 s). There is sound at that moment and no pause, though no word is near: music, most often.
            when it has happened: churchkit pass 2026-12-28-the-gate-whole ask-cut --by WHO
  later   cut: Cut the recording to the sermon (code), after ask-cut
  later   level: Level the audio (code), after cut
  later   subtitles: Make subtitles from the transcript (code), after cut
```

The person is to be asked about words, and `edges.lines` gives them: the last left out and the first kept, and the same at the end.

(The recording on this page is a tone, and its transcript was given by hand. So "there is sound at that moment" is true of every moment.)

## The cut

```console
$ churchkit pass 2026-12-28 ask-cut --by "the pastor"
2026-12-28-the-gate-whole ask-cut: passed
$ written
+ data/progress/sermon/2026-12-28-the-gate-whole.json
+ data/sermons/2026-12-28-the-gate-whole.json
+ data/transcripts/2026-12-28-the-gate-whole.json
+ service.mp3
+ work/2026-12-28-the-gate-whole/service.mp3
+ work/_kit/newer.json
  work/_kit/locks/ (lock files)
$ churchkit go 2026-12-28
2026-12-28-the-gate-whole: Cut the recording to the sermon
  cut: cut to 6.9 minutes, starting 0.5 minutes into the recording
  cut: recording: saved
  cut: transcript: saved
  cut: where the sermon is: cleared
2026-12-28-the-gate-whole: Level the audio
2026-12-28-the-gate-whole: Make subtitles from the transcript
  subtitles: subtitles: saved
  level: was -22.9 LUFS, now -15.9 LUFS
  level: loudness: saved
  level: recording: saved

ran 3 steps
$ written
- data/progress/sermon/2026-12-28-the-gate-whole.json
~ data/sermons/2026-12-28-the-gate-whole.json
~ data/transcripts/2026-12-28-the-gate-whole.json
+ work/2026-12-28-the-gate-whole/cut.json
+ work/2026-12-28-the-gate-whole/leveled.mp3
+ work/2026-12-28-the-gate-whole/sermon.mp3
+ work/2026-12-28-the-gate-whole/subtitles.srt
+ work/2026-12-28-the-gate-whole/words.json
+ work/2026-12-28-the-gate-whole/work.json
  work/_kit/locks/ (lock files)
$ grep -A2 segments data/transcripts/2026-12-28-the-gate-whole.json
 "segments": [
  [1.0, 3.82, "The first thing to see is this."],
  [8.0, 11.88, "Jesus says that he is the gate for the sheep."],
```

`tools/cut-recording/tool.py` cuts with ffmpeg, moves every time in the transcript and the sections by the start, and hands back the recording with where it was cut. It refuses a sermon of less than 60 seconds. Copies of the recording elsewhere keep what they hold: the kit writes down where the sermon is in each (`copies.cut_to`), so that a page plays the right moment.

What was left out goes to `work/ID/cut.json`: the sentences, the words, the name and size of the longer file.

## Again

```console
$ churchkit set 2026-12-28 sermon_bounds '{"start": 34, "end": 443}'
  the longer recording is still here, so it is cut again from that, and nothing is transcribed or read again. Counted in the longer recording, the sermon was 27 to 443 seconds, and is to be 34 to 443.
  Ask first. Run `churchkit next 2026-12-28-the-gate-whole`: it puts the question, and says all there is to tell them. When they have said yes, churchkit pass 2026-12-28-the-gate-whole ask-cut --by WHO. Then `churchkit go` cuts it.
2026-12-28-the-gate-whole: sermon_bounds set
  the sermon starts at 0:34 (34.0 s). First words kept: "Jesus says that he is the gate for the sheep. A sheepfold", from 0:35 (35.0 s). Last words left out before them: "Gospel of John, chapter ten. The first thing to see is this.", until 0:30 (30.8 s). There is sound at that moment and no pause, though no word is near: music, most often.
  it ends at 7:23 (443.0 s). Last words kept: "full. Let us pray. Father, thank you for the good shepherd. Amen.", until 7:21 (441.9 s). First words left out after them: "Thank you, Sam. We will now sing together.", from 7:28 (448.0 s). There is sound at that moment and no pause, though no word is near: music, most often.
  to be done again: cut, level, subtitles. `churchkit go` does what code can; `churchkit next` says the rest.
  to be asked again, since what was approved has changed: ask-cut. The yes that was given does not count for it.
$ churchkit unset 2026-12-28 sermon_bounds
2026-12-28-the-gate-whole: the new start and stop are taken back, and the sermon stays as it is cut now
```

While the longer recording and `cut.json` are there and nothing else was put in since (`edges.whole`), it is cut again from that, with nothing transcribed. The pause before the cut is opened again, and an old yes does not count. `unset` takes the wish back.

When the longer file is gone:

```console
$ mv work/2026-12-28-the-gate-whole/service.mp3 elsewhere.mp3
$ churchkit set 2026-12-28 sermon_bounds '{"start": 34, "end": 443}'
2026-12-28-the-gate-whole: its recording is already cut (step 'cut'), so a new start and stop would change nothing. Nothing was set.
  The longer recording is gone from work/. If someone has it, the same file, put it back at work/2026-12-28-the-gate-whole/service.mp3: nothing is then transcribed or read again.
  If this only trims it further, counted on the recording as it is now: churchkit set 2026-12-28-the-gate-whole sermon_bounds '{"start": 34, "end": 443}' --further
  To cut it again from the whole recording, which is transcribed and read afresh:
  churchkit unset 2026-12-28-the-gate-whole recording
  churchkit unset 2026-12-28-the-gate-whole transcript
  churchkit set 2026-12-28-the-gate-whole recording PATH     (the whole recording, as it was before the cut)
  churchkit go
  churchkit next 2026-12-28-the-gate-whole     (do the steps that are yours, and `churchkit go` again, until it asks about the cut)
  churchkit set 2026-12-28-the-gate-whole sermon_bounds '{"start": 34, "end": 443}'
[exit 1]
```

A sermon that is posted is not cut again without `--further`.

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| A sentence that an end falls in is divided there, and where that is a guess it is said. An old yes to a cut does not hold for a new one. The recording that came in is not changed. | To put the words to the person, and not the seconds alone; to run `churchkit edges` where it is a guess. | Whether the right part was cut. A flow without a pause before the cut asks nobody. That `work/` is kept: it is on one machine. |

Belongs with: [edges](commands/edges.md), [Transcribing](transcribing.md), [Sound and video](sound-and-video.md).
