# churchkit edges

Hears the few seconds around a sermon's start and stop again, and prints each word with its second.

## When to reach for it

When `next`, `show` or `set ... sermon_bounds` says "It falls inside a sentence, and which of its words are kept is not known, only guessed", or a person says that the cut begins a word too late. It moves nothing: `churchkit set SERMON sermon_bounds` does.

Afterwards you know at which second each word near the two ends begins. Later questions about this cut give the words from what was heard and no longer a guess.

## What it does

`edges.main`:

1. `edges.around` finds what is to be cut and where. With no cut to come it takes the first and last seconds of the recording itself.
2. `edges.hear` cuts out 12 seconds on each side (`edges.AROUND`) and gives them to the transcriber.
3. It prints both rows with the end marked.
4. For a cut to come it puts the words' times in `work/<sermon>/words.json` (or `cut.json`, when a cut is made again), and says what is kept and left out.

The record and the transcript are not changed.

<!-- church: data -->
<!-- hidden: ffmpeg -v error -f lavfi -i sine=frequency=200:duration=465 -b:a 32k service.mp3
churchkit start cut --file service.mp3 --date 2026-12-28 --title "The Gate, whole"
churchkit set 2026-12-28 transcript "$(cat $GIVEN/service.json)" -->

```console
$ churchkit set 2026-12-28 sermon_bounds '{"start": 28, "end": 436}'
2026-12-28-the-gate-whole: sermon_bounds set
  the sermon starts at 0:28 (28.0 s). First words kept: "The first thing to see is this. Jesus says that he is", from 0:28 (28.0 s). Last words left out before them: "room. Please open your Bibles to the Gospel of John, chapter ten.", until 0:25 (25.9 s). There is sound at that moment and no pause, so a word may be cut short.
  it ends at 7:16 (436.0 s). Last words kept: "have it to the full. Let us pray. Father, thank you for", until 7:15 (435.9 s). First words left out after them: "the good shepherd. Amen. Thank you, Sam. We will now sing together.", from 7:15 (435.9 s). It falls inside a sentence, and which of its words are kept is not known, only guessed.
  before you ask, run `churchkit edges 2026-12-28-the-gate-whole`: it hears those few seconds again and says which words they are
```

(The recording is a tone, and its transcript was given by hand. So nothing is known of when each word was said.)

## When it refuses

```console
$ churchkit edges 2026-12-28
The kit's transcriber is not set up on this machine, or its model is not here yet: `churchkit tool transcribe` says what is missing. Listen to the ends of the recording instead.
[exit 1]
$ churchkit edges 2026-12-20
2026-12-20-the-good-shepherd: its recording is not on this machine, so its ends cannot be heard.
[exit 1]
```

The first time there is no model on this machine, and the command does not download one: `edges.hear` gives up where `transcribe` would fetch it. The second sermon has no recording here. Both end with 1, and nothing is changed.

What it prints when it hears, from a run elsewhere, is not on this page, since the machine that holds the pages to the code has no model. The shape is `start: 17.6 John,  18.4 Chapter  18.7 10.  |20.1 start|  20.1 The  20.3 first`.

It has no options. It needs the extra `transcribe` with its model, ffmpeg and the recording; no yes and no network. It takes about as long as loading the model. It can be run any number of times, and leaves nothing half done.

## What an agent is told to do next

The command to move an end, with the seconds there are now. That is enough. That the person has to be asked, or asked again, is said by `churchkit next`.

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| Words at the very edge of what was heard are not taken over (`edges.main` leaves half a second). | To run this before asking about a cut that falls inside a sentence. | Whether the words were heard rightly. |

Belongs with: [transcripts](transcripts.md), [Cutting](../cutting.md).
