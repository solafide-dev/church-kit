# `churchkit clips`

Lists the clips of one sermon, or all: where each is in it, where it was posted, and whether the sermon changed under it.

## When to reach for it

To see what clips there are, to find a clip's id, or after a sermon was corrected or cut again. To begin a clip, `churchkit start` on a flow whose first tool is `find-clips`; for one clip whole, `churchkit show clip/ID`.

Afterwards you know each clip's id and state. You do not learn which step it is at: `churchkit next` says that.

## What it does

`cmd_clips` in `kit/cli.py` reads `data/clips/` and, for each, its sermon and transcript, and prints `clips.line`. It writes nothing.

<!-- church: data -->

```console
$ churchkit clips
2026-12-20-the-good-shepherd: The Good Shepherd
  clip/2026-12-20-the-good-shepherd-he-lies-at-the-gate: "He lies at the gate", 0:49 to 1:21 (32 s)
    There are other voices that call to us. ... are afraid, remember who lies at the gate.
$ sed -i 's/They promise much/They offer much/' data/transcripts/2026-12-20-the-good-shepherd.json
$ churchkit clips 2026-12-20
2026-12-20-the-good-shepherd: The Good Shepherd
  clip/2026-12-20-the-good-shepherd-he-lies-at-the-gate: "He lies at the gate", 0:49 to 1:21 (32 s)
    There are other voices that call to us. ... are afraid, remember who lies at the gate.
    the sermon's transcript has other words there now: "There are other voices that call ... remember who lies at the gate.". If the clip is somewhere else now: churchkit set clip/2026-12-20-the-good-shepherd-he-lies-at-the-gate stretch START-END
$ churchkit clips 2026-12-27
No clips of 2026-12-27-the-gate yet.
```

The last lines of a clip are what `clips.told` finds: the words are elsewhere now, are others now, or the sermon is gone or hidden. "The same piece" is `clips.twin`.

What the first run says when nothing is known is nothing: where a sermon has no transcript here, a clip counts as unchanged.

## When it refuses

```console
$ churchkit clips service/2027
service/2027-01-03-morning-worship is not a sermon. `churchkit show service/2027-01-03-morning-worship` has what it holds.
[exit 1]
$ churchkit clips 2030
No sermon's id contains '2030'.
[exit 1]
```

No clips is no failure. It has no options, needs no yes, extra or network, and can be run any number of times.

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| A clip under which the words changed is not posted (`clips.may_go`), whether anybody ran this or not. | To run the command that is printed, when the clip is somewhere else now. | Whether a clip makes sense by itself. |

Belongs with: [Clips](../clips.md), [edges](edges.md).
