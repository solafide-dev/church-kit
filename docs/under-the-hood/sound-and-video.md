# Sound and video

What is made from a recording on this machine, by which program, and what is looked at in it.

| Tool | Makes | With |
| --- | --- | --- |
| `level-audio` | The same recording at an even loudness | ffmpeg, two passes |
| `cut-recording` | The sermon alone | ffmpeg |
| `make-video` | A picture over the sound | ffmpeg |
| `make-subtitles` | A caption file | the transcript alone |
| `grab-frame` | A picture from the video | ffmpeg |

All go through `media.run_ffmpeg`. The order comes from the flow: nothing here says that a recording is levelled before a video is made. Each step's file is in `work/ID/`, and the record's work says which is the recording now:

<!-- church: data -->
<!-- hidden: ffmpeg -v error -f lavfi -i sine=frequency=200:duration=465 -af volume=-20dB -b:a 32k service.mp3
churchkit start cut --file service.mp3 --date 2026-12-28 --title "The Gate, whole"
churchkit set 2026-12-28 transcript "$(cat $GIVEN/service.json)"
churchkit set 2026-12-28 sermon_bounds '{"start": 27, "end": 443}'
churchkit pass 2026-12-28 ask-cut --by "the pastor"
churchkit go 2026-12-28 -->

```console
$ ls work/2026-12-28-the-gate-whole
cut.json
leveled.mp3
sermon.mp3
service.mp3
subtitles.srt
words.json
work.json
$ churchkit show 2026-12-28 | grep -E '^  (recording|loudness|subtitles)'
  recording     {"file": "leveled.mp3", "original": "service.mp3", "kind": "audio", "duration": 416.0, "fingerprint": "sha256:49541442701ac8e3aa38a99f63ff3314b94bbb0ecfe6033e23a817fdf3109eff", "loudness": -15.9, "sermon_bounds": {"start": 0, "end": 416.0}}   [person, take-in, kit 0.12.0]
  subtitles     {"file": "subtitles.srt"}   [tool, make-subtitles, kit 0.12.0]
  loudness      -15.9   [tool, level-audio, kit 0.12.0]
$ head -8 work/2026-12-28-the-gate-whole/subtitles.srt
1
00:00:01,000 --> 00:00:03,820
The first thing to see is this.

2
00:00:08,000 --> 00:00:11,880
Jesus says that he is the gate for the
sheep.
```

(The flow `cut` of this made-up church had been done, with a tone for a recording.)

The recording that came in is `service.mp3`, and is still there. `fingerprint` is that of the file as it came, also on the cut and levelled one, by which the kit knows that it is the same sermon.

## ffmpeg

```mermaid
flowchart TD
  A[run] --> B[writes sermon.part0.mp3]
  B --> C{getting on?}
  C -- no --> K[ended, part removed]
  C -- yes --> D{ended well?}
  D -- yes --> E[takes the real name]
  D -- no --> F[error, real file as it was]
```

So a file with its real name is whole. A run that gets no further for a while (`media.STUCK`) is ended, and says so. When the kit is told to stop, it ends its ffmpeg first (`media.ending_ffmpeg`).

## What is measured and told

`sound.cautions`: a long silence, a recording far too quiet, two channels that cancel each other, one that is empty. They are printed when it is transcribed and said again at each pause that comes before a posting step (`sound.to_tell`). They never stop anything.

A sermon that says of itself in its first or last 90 seconds that it is made by AI, while its record does not say so, is asked about (`sound.says_it_is_made`).

After levelling, the loudness that ffmpeg says it reached is kept. After `make-video`, the length is compared with the sound's, and more than two seconds apart is a failure. Whether the picture is seen or the sound is good is not looked at.

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| No half-written file has a real name. The recording as it came stays as it was. A video is as long as its sound. | To tell the person what was found, to listen before a yes. | What it sounds like. That the recording is the sermon it is taken for, but by its length and fingerprint. |

Belongs with: [Cutting](cutting.md), [Transcribing](transcribing.md), [Clips](clips.md).
