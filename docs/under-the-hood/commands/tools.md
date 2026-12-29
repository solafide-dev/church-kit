# `churchkit tools`

Lists every tool, the kit's and the church's, with who does its work and whether its set-up is done.

## When to reach for it

When a flow is planned, or to see at a glance what is not set up. For why a tool needs set-up, and its settings, [tool](tool.md). For outside systems, `churchkit providers`.

Afterwards you know the names, and which to look at. "needs set-up" is not a list of what to do.

## What it does

`cmd_tools` in `kit/cli.py` goes over `tools.every` (`tools/`, then `custom/tools/` with `custom-` in front) and asks `tools.ready` of each. That reads `config/<tool>.toml` and the provider's settings, and writes nothing.

<!-- church: data -->

```console
$ churchkit tools | grep -E '^(make-card|make-subtitles|plan|post|read-transcript|custom)'
make-card                agent    set up        Make the sermon's card
make-subtitles           program  set up        Make subtitles from the transcript
plan                     person   set up        Plan a sermon
post                     provider needs set-up  Post the sermon to a place
post-clip                provider needs set-up  Post a clip to a place
post-story               provider needs set-up  Post a clip as a story
read-transcript          agent    set up        Read the transcript
custom-write-questions   agent    set up        Write the questions
```

| Second column | Who does the work |
| --- | --- |
| `program` | Code. `churchkit go` does it. |
| `agent` | The agent, from a written job ([A job for the agent](../agent-jobs.md)). |
| `person` | Somebody hands something over with the command. |
| `provider` | Either: it goes by the way in the church chose (`tools.does`). |

It is the kind the tool was written with. `make-card` is `agent` here also in a church where code fills an approved design (`tools.by_design`).

| Third column | What it means |
| --- | --- |
| `set up` | Every item of `tools.setup_state` is done, or is something the tool does by itself on its first run. So `transcribe` is "set up" before its model has been downloaded. |
| `needs set-up` | At least one item is missing, **or is waiting for a person to confirm it**. A tool in the second case does run. |
| `has problems` | Its `tool.toml` is wrong. It does not run. [tool](tool.md) and [check](check.md) say why. |

```console
$ mkdir custom/tools/half && echo 'title = "Half a tool"' > custom/tools/half/tool.toml
$ churchkit tools | grep half
custom-half                       has problems  Half a tool
$ churchkit check | grep half
error: custom/tools/half/tool.toml: missing 'task'.
error: custom/tools/half/tool.toml: missing 'kind'.
error: custom/tools/half/tool.toml: missing 'about'.
```

It has no options, needs no yes and no network, always ends with 0 (also with problems), and can be run any number of times. It says nothing of what comes next.

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| The list is read off the folders, so nothing in it is out of date. | Nothing. | Whether a key that is there still works: `churchkit provider NAME --check` tries it. |

Belongs with: [tool](tool.md), [tasks](tasks.md), [Contracts](../contracts.md).
