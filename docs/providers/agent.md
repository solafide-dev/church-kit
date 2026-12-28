# The church's agent

Your agent reads transcripts, writes summaries and posts, and picks topics for you. ChurchKit uses your own agent for this
unless you choose something else, and there's nothing to set up. Some jobs, like designing the sermon's artwork, always go to your agent.

ChurchKit writes each job to `work/<sermon>/<step>/job.md`, with the instructions, the material and the exact format of the
answer. The agent saves its answer next to it, and ChurchKit checks the answer before it keeps anything. `uv run kit next`
lists the jobs that are waiting. [Working with an AI agent](../ai-agents.md#how-an-agent-does-one-of-the-kits-jobs) shows one from start
to finish.

## Which way in to choose

There's only one, **`itself`**, and you're already using it unless you've changed `answered_by`.

You can have a model like [Google Gemini](gemini.md) do a step instead. That helps if you don't use an agent at all, if you want the work to finish
on a schedule with nobody there, or if long transcripts use up your agent's plan. Set `answered_by = "gemini"` for one
tool at a time ([Settings](../settings.md#who-answers-a-thinking-step)). If the model fails, the step goes back to your agent.

## What to have ready

An agent that can read and write files in your church's folder and run commands there.

Reading the transcript is the biggest job. An hour of preaching is about 15,000 words, and the agent reads it once. Writing the posts and
reading a picture take much less.

## What to ask your agent to do

> Do this week's reading and writing yourself, the way ChurchKit's jobs describe.

For the agent: `uv run kit next` lists what is yours. For each one, `uv run kit do SERMON STEP`
writes the job. Do exactly that job, write the answer and nothing else to the file it
names, and run the same command again. If it says "Refused", read the reasons,
correct the answer and run it again. Leave `answered_by` as it is.

## What only a person can do

Choose the agent and its plan, and pay for it if you pick a paid plan. ChurchKit doesn't need one. Decide whether you'd like a model to do any of the steps
instead.

## Traps

- **A free or small plan can run out.** The agent may slow down, or stop for the day halfway through a long transcript. You won't
  lose anything. The job stays in `uv run kit next` until the agent gets back to it. If this happens every week, have
  [Google Gemini](gemini.md) read the transcripts and let your agent do the shorter jobs.
- **A schedule can't do your agent's jobs.** They wait until the agent runs again. If the work has to finish with nobody there,
  use a model for these steps ([Running it on a schedule](../on-a-schedule.md)).
- **The agent shouldn't change the job.** Each job comes with its own instructions, so summaries and topics stay consistent from
  week to week. To change what you get, change the tool's settings (`uv run kit tool NAME`).
- **`model` is only a label here.** It's saved with each answer, and it doesn't change who does the work.

## Reference

This part is written from `providers/agent/provider.toml` by `uv run kit reference`. `uv run kit provider agent` prints the same, with the way in this church chose and what is still to set up.

The provider is `agent`. The AI agent the church runs the kit with. It answers the thinking steps itself (reading a transcript, reading a picture, writing the posts) unless a tool's `answered_by` names another provider. Every church that has an agent has this, with nothing to set up.

### What it gives

**Answering** (`answering`). Doing a thinking step's job: reading a transcript, reading a picture, writing the posts. The church's agent does it unless a tool's `answered_by` names a model to ask in its place; either way the same instructions and material are given, and the answer is checked the same way. **The kit uses the church's agent for this unless the church chooses another provider; nothing has to be set up for it.**

- **`answering.answer`:** Do a step's job from its instructions and material, and hand back the answer in the shape the job asks for. Hands back: The answer, in `answer.json` or `answer.md` in the step's folder in `work/`, which the kit checks against the task's contract.

### Ways in

In the order they are preferred. The church chooses one, as `way` in `config/agent.toml`, and may list others it has set up and checked as `fallback`.

- **`itself`** (instructions for the agent, in `providers/agent/itself.md`). The kit writes the job to `work/<sermon>/<step>/job.md`, and the agent does it and writes its answer beside it. `uv run kit next` lists the jobs waiting. *Needs:* Nothing to set up: an agent that can read files, run commands and write files in the church's repository.
