# `churchkit transcripts`

Finds transcripts that lack what was said or have lines nobody said, and transcribes a sermon again or takes such lines out.

## When to reach for it

When `churchkit check` names a transcript, when somebody says that words are missing, or when a person has corrected a transcript by hand and that has to be known. To correct one word, edit the file in `data/transcripts/`: no command does that.
For the words at the start and stop of a cut, [edges](edges.md).

Afterwards you know which transcripts are in doubt and why. Without `--fix`, `--again`, `--corrected` or `--put-back` with a line, it may still write: a transcript from before 0.6 is measured, and what was found is put in its file.

## What it reads and writes

| | |
| --- | --- |
| Reads | `data/transcripts/`, the sermons' records, git's log (which kit saved an older transcript, `transcripts.made_in`), the recording in `work/` or a copy fetched from where it is posted |
| Writes | the transcript's file; in the record its fingerprint (`made`), who gave it, and a line of history; `work/_kit/transcripts/` while a fetched recording is used |

## What it does

```mermaid
flowchart TD
  A[each transcript] --> B{a person's?}
  B -- yes --> C[left alone]
  B -- no --> D{how was it made?}
  D -- "0.6.3 or later" --> E[whole]
  D -- "0.6.0 to 0.6.2" --> F[to do again]
  D -- "before 0.6" --> G[measured]
  G -- words lacking --> F
  G -- none --> E
  F -- "--fix" --> H[transcribed]
```

The question "a person's?" is `transcripts.persons`: the record says a person gave it, or its sentences are no longer those of the fingerprint. The next is `transcripts.condition`, which goes by what is noted in the transcript's file.
Beside this, every transcript of the kit's is looked at for long runs without a full stop (`punctuation.harmed`) and for well-known made-up lines (`invented.found`).

<!-- church: data -->

```console
$ churchkit transcripts
2 transcripts are a person's, and left as they are: 2026-12-27-the-gate, 2026-12-20-the-good-shepherd

No transcript is missing words (0 measured now, 0 already known).
```

Both transcripts of this church were given by hand, so both are a person's. The last line says that none is missing words; what it means is that none was looked at.

A transcript of the kit's that was changed in its file is a person's from then on, without any command:

<!-- hidden: sed -i 's/"transcript": {"by": "person", /"transcript": {"by": "tool", "tool": "transcribe", /' data/sermons/2026-12-20-the-good-shepherd.json -->

```console
$ churchkit transcripts 2026-12-20

No transcript is missing words (0 measured now, 1 already known).
$ sed -i 's/lies at the gate/lay at the gate/' data/transcripts/2026-12-20-the-good-shepherd.json
$ churchkit transcripts 2026-12-20
1 transcript is a person's, and left as they are: 2026-12-20-the-good-shepherd

No transcript is missing words (0 measured now, 0 already known).
```

(Before the first of these the record was made to say that the kit's tool wrote the transcript.)

| Option | What it does |
| --- | --- |
| `SERMON ...` | Only these. |
| `--fix` | Transcribes again what was found wanting, and takes made-up lines out. |
| `--again` | Transcribes the named ones again, whatever is known of them. |
| `--replace` | With either: also one that is a person's or may be. With `--fix` a person's transcript is looked at only where the sermon is named, and replaced only when it is found wanting. |
| `--limit N` | Measures at most this many. |
| `--corrected` | The named ones are a person's from now on. |
| `--put-back [LINE]` | Lists the lines that were left out as made up; with a line's words or time, puts it back. |
| `--hint`, `--words` | Transcribes twice, with a hint and without, and compares. Saves nothing. |
| `--note` | Why. Kept in the history. With several sermons only the first one's line has it right: see below. |

## When it refuses

```console
$ churchkit transcripts --again
Name the sermons to transcribe again: churchkit transcripts --again SERMON ...
[exit 1]
$ churchkit transcripts --again 2026-12-20

transcribed 0 again.

1 not transcribed again, so that what a person wrote is not lost:
  2026-12-20-the-good-shepherd: its words were changed by hand since the kit wrote it
Ask the church before replacing one; a person's corrections would have to be made again. To replace them: churchkit transcripts --again --replace 2026-12-20-the-good-shepherd
$ churchkit transcripts --corrected 2026-12-20
2026-12-20-the-good-shepherd: the transcript is a person's now. The kit will not measure it or put another in its place unless asked by name (--fix --replace).
$ churchkit transcripts --put-back 2026-12-20
Name one sermon, then the line: churchkit transcripts SERMON --put-back "LINE" (without LINE, it lists them)
[exit 1]
$ churchkit transcripts --hint 2026-12-20
The church has no hint (`hint` in config/transcribe.toml). Give words to try: --hint --words "WORDS"
[exit 1]
```

The second of them transcribed nothing and still ends with 0. In the fourth the sermon's name was taken for the line to put back: the sermon goes before `--put-back`. The one after it names `--fix --replace` as the way to put another in its place; what does that for a transcript with nothing wanting is `--again --replace`.

It ends with 1 when a sermon's name is lacking where one is needed, or when one that was begun did not finish.

## What it needs, and when it is broken off

`--fix`, `--again` and `--hint` need the extra `transcribe`, ffmpeg, the model (downloaded once), and the recording: here, or a network to fetch it. Measuring needs ffmpeg and the recording. A sermon that was cut from a longer recording and is not on this machine is refused.
It takes many minutes for each hour of sound. No yes is asked for.

Broken off, each sermon is either as it was or done: `runner.accept` writes at the end. A recording that was fetched is cleared away when the command is next run with `--fix`, `--again` or none of the options that end early. Run twice, `--again` does all the work twice.

## What an agent is told to do next

After a transcript is replaced, how much changed is said, and the step that wrote the summary is opened again when that is much (`remade.follow`; [Transcribing](../transcribing.md)). A post that is up and a sermon's subtitles are left, and a guide is named for them.

With several sermons the reason that is kept in the history is wrong for all but the first: the loop that prints what was done (`transcripts._again`) writes over it.

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| A transcript that a person gave or changed is not replaced without `--replace` (`transcripts.may_replace`). One that was changed while it was being measured is left (`transcripts.measure`). | To ask the church before `--replace`. | Whether a transcript is right. What is found is sound without words, known made-up lines and missing full stops, and no word that was misheard. |

Belongs with: [find](find.md), [edges](edges.md), [Transcribing](../transcribing.md).
