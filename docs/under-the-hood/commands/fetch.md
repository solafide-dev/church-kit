# `churchkit fetch`

Installs the Python packages that only some jobs need, before the first of those jobs.

<!-- church: small -->

## When to reach for it

Ahead of time: on a new machine, while there is a network and nobody waits. Seldom else, since a command that needs a part fetches it by itself.
It fetches programs. It does not fetch a recording, a sermon or a newer kit: those are the flow's steps, `churchkit pull` and `churchkit update`.

| | |
| --- | --- |
| **Needs** | uv, and a way to pypi.org and files.pythonhosted.org |
| **Changes** | `.venv/` and `.venv/kit-extras`. Nothing that is saved |
| **Code** | `cli.cmd_fetch`, `start.fetch` |

## The parts

`start.PARTS` has them, and `pyproject.toml` has what each installs.

| Name | For | Known to be here by |
| --- | --- | --- |
| `services` | Cards, slides, bulletins | `typst` |
| `transcribe` | Speech to text | `faster_whisper` |
| `youtube` | Reading YouTube | `yt_dlp` |
| `gpu` | Transcribing on a graphics card | `nvidia.cublas` |

`transcribe` brings `gpu` with it where `nvidia-smi` is on the path. Only the first module of each part is looked for (`start.extras`), so a part of which another package is missing counts as here.

## What happens

```mermaid
flowchart TD
  A[Which parts<br/>are missing?] -->|none| Z[Here, exit 0]
  A -->|some| B{Is uv found?}
  B -->|no| X[Could not be<br/>fetched, exit 1]
  B -->|yes| C[uv sync, with the<br/>parts already here]
  C --> D[Note them in<br/>.venv/kit-extras]
  D --> E{Found now?}
  E -->|no| X
  E -->|yes| Z
```

uv is looked for in three places: the variable `UV`, `.venv/uv-was-here`, the path. The sync is `uv sync --frozen --inexact`: the versions are those of `uv.lock`, and packages that are there stay.
`churchkit` reads `.venv/kit-extras` at its next start and hands the names to `uv run`, which is how a part outlives an update.

## Fetched without being asked

Two ways lead to `start.fetch` without this command, both only where a command was typed (`start.running`) and not where `CI` is set:

- **A module is missing.** `start.main` catches `ModuleNotFoundError`, fetches the part it belongs to, and starts the same command again in a new process.
- **The code asks first,** by `start.need`.

## What it prints

There is no network and no uv in this made-up church, so this is the failure:

```console
$ churchkit fetch youtube
That could not be fetched. Is there a way to the internet from this machine? pypi.org and files.pythonhosted.org are where it comes from.
[exit 1]
```

The message speaks of the network, whatever the reason was. Here it was uv that is not there. Where uv ran and failed, uv's own lines stand above it, on the error stream.

When it works it prints `Here, and kept through every update.`, exit 0, and the same at once where all of it was there. That line is not from a run on this page.

```console
$ churchkit fetch piano
usage: churchkit fetch [-h]
                       {services,transcribe,youtube,gpu} [{services,transcribe,youtube,gpu} ...]
churchkit fetch: error: argument what: invalid choice: 'piano' (choose from 'services', 'transcribe', 'youtube', 'gpu')
[exit 2]
```

## Run twice, or broken off

Safe both ways. A second run finds the parts and does nothing. After one that broke off, uv goes on from its cache. Within one process a lock keeps two fetches apart; between two processes that is uv's to do.

## Exit codes

| Code | When |
| --- | --- |
| 0 | Every part asked for is here |
| 1 | One could not be fetched |
| 2 | No name, or an unknown one |

## Where it leaves the agent

It knows that the parts can be found, and not that they work: no model is loaded, and Whisper's own model is downloaded at the first transcription. What a tool needs beyond Python (ffmpeg, a key) is said by `churchkit tools`.
No next step is named, and none is needed. After a failure it is asked whether there is a network, and nothing more.

## Who makes sure of what

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| The versions are those of `uv.lock` (`start.fetch`, `--frozen`) | To see to a network, by a question in the message | That the disk has room before a large part is fetched |
| What was here stays (`--inexact`) | | That a part works: one module of it is looked for |
| A part is noted for the next start (`start._note_extras`) | | Whether uv, and not the network, was missing |

## Goes with

[skills](skills.md), [How an agent comes to the kit](../how-an-agent-comes-to-the-kit.md).
