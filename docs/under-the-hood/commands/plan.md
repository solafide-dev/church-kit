# `churchkit plan`

Drafts a flow for sermons from what is wanted at the end.

## When to reach for it

When no example in `flows/examples/` is near. It is a first draft and says so. Not to be taken for the tool `plan`, which begins a sermon at its date. Afterwards there is a flow in `flows/`, which runs as soon as something is on it (in a church with people: once it is agreed to).

## What it does

`plan.Planner` begins with the tool of `--from`, and for each thing of `--want` finds the tool that gives it (`plan.Planner.choose`) and walks back through what that one needs. Where several tools could, it takes one, and says which others there are. `plan.Planner.settle` puts the steps in order.

## Files

Read: the contracts, the tools, the providers. Written: `flows/NAME.toml` and its page. With `--print` nothing.

## Options

| | |
| --- | --- |
| `--from TOOL` | How a sermon begins, or `existing` |
| `--want GOAL ...` | Pieces, places, a tool's name, or `website` |
| `--use TOOL ...` | Which to take where there are several |
| `--approve` | A pause before anything is posted or saved. **Without it there is none** |
| `--print` | Print it, and write nothing |

## What it prints

<!-- church: small -->
```console
$ churchkit plan sunday --from take-in --want summary youtube --print
title = "Sunday"
about = "Drafted by `churchkit plan`: it begins with `take-in` and ends with summary and youtube. Say here, in a sentence, what this flow is for."
starts = "When there is a new sermon, run `churchkit start sunday --file ...`. Then `churchkit go` does every step code can do, and `churchkit next` says what is left, and for whom."

[steps.take-in]
tool = "take-in"

[steps.transcribe]
tool = "transcribe"
after = ["take-in"]

[steps.read]
tool = "read-transcript"
after = ["transcribe"]
note = "A recording handed over with no title waits here for one: `churchkit set SERMON title \"...\"`. To have the reader write it instead, add `with = { title_when_missing = \"write\" }` and a pause for the church to see it."

[steps.posts]
tool = "write-posts"
after = ["read"]
with = { places = ["youtube"] }

[steps.youtube]
tool = "post"
after = ["posts"]
with = { place = "youtube" }

  note: youtube takes video. If the church records audio only, add `video` to --want, so a video is made from the audio and the sermon's picture.
$ churchkit plan sunday --from take-in --want summary youtube website --approve
wrote flows/sunday.toml and its page, flows/sunday.md. Read the page, then edit the flow until it is the church's job.
  set-up: step 'transcribe' cannot run yet (transcribe): The Whisper program (faster-whisper) is installed. ChurchKit gets it by itself when it's first needed. To get it ahead of time, run `churchkit fetch transcribe`.
  set-up: step 'transcribe' does this by itself on its first run (transcribe): The Whisper model is on this machine. faster-whisper downloads the model (a CTranslate2 model, about 1.6 GB for the default) by itself the first time this tool runs: let it, and run the step. It comes one file at a time from huggingface.co and one Hugging Face download server (a name ending in hf.co), then loads from disk with no more requests. Do not download the model's files yourself. An agent whose machine asks its person to approve each network request asks them once, before the first run, to always allow huggingface.co and hf.co; a download that stopped carries on from where it stopped when the step is run again.
  set-up: step 'youtube' cannot run yet (post): YouTube is set up. Choose how this church gets in to YouTube for publishing. Write `way = "..."` in config/youtube.toml, one of: built-in, website. `churchkit provider youtube` describes each.
  set-up: step 'publish' cannot run yet (save): GitHub is set up. Choose how this church gets in to GitHub. Write `way = "..."` in config/github.toml, one of: git-push, token, built-in. `churchkit provider github` describes each.
  note: youtube takes video. If the church records audio only, add `video` to --want, so a video is made from the audio and the sermon's picture.
$ sed -n '/approve/,$p' flows/sunday.toml
[steps.approve]
pause = "Can this sermon go out like this? If something isn't right, what should be different?"
after = ["posts"]

[steps.youtube]
tool = "post"
after = ["approve"]
with = { place = "youtube" }

[steps.publish]
tool = "save"
after = ["youtube"]
$ churchkit plan sunday --from take-in --want summary
flows/sunday.toml exists already. Choose another name, or edit that file.
[exit 1]
$ churchkit plan other --from nosuch --want summary
There is no tool named 'nosuch'. `churchkit tools` lists them.
[exit 1]
$ churchkit plan other --from take-in --want happiness 2>&1 | cut -c1-120
'happiness' is not something a flow can end with. It can be a piece of sermon data (ai_content, also_at, also_called, ap
```

The first draft posts to YouTube with nobody asked, and says nothing about it.

## Twice, and broken off

A flow that is there is not written over.

## What comes next

"Read the page, then edit the flow until it is the church's job."

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| Each step gets what it needs from one before it | To read the draft, and to show it to the church | Whether the draft is what the church meant |
| A flow that is there stays | To add a pause | **A draft that posts has no pause unless `--approve` was given** |

Belongs with: [`flows`](flows.md), [`map`](map.md), [The flow file](../the-flow-file.md).
