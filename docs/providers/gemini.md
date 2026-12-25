# Google Gemini

Google's Gemini, a language model a program can ask. It is optional. The kit's thinking
steps (reading a transcript, reading a picture, writing the posts) are answered by
[the church's agent](agent.md) unless the church chooses otherwise, and nothing has to be
set up for that. Gemini is for a church that wants some of those steps answered without
its agent: a church with no agent, a schedule that runs with nobody there, or an agent
that would rather save its effort on long transcripts. It is given the same instructions
and material the agent would be, and the kit checks its answer the same way. Its free
tier is enough for a church's week.

## Which way in to choose

There is one, **`key`**: the kit sends the job to Gemini's own web address with a free
key. A thinking tool uses it only when its `answered_by` is `gemini`
([Working with an AI agent](../ai-agents.md#with-no-agent-gemini)); left as it is,
`answered_by` is `agent`. A church whose agent does the thinking steps itself needs no
key at all, and can skip this page.

## What to have ready

- **A Google account,** the church's own.
- **Where the key will be kept:** `.env` or the machine's environment as
  `GEMINI_API_KEY`, or an agent's secure store.

## What to ask your agent to do

> Make a free Gemini key for our church and have the kit use it for reading the
> transcripts, as the page for the `gemini` provider says
> (https://solafide.dev/church-kit/providers/gemini/).

For the agent:

1. Signed in to the church's Google account, open https://aistudio.google.com and make
   an API key. The free tier needs no card. If you are asked for one, stop: the kit must
   stay free.
2. Keep it as `GEMINI_API_KEY` in `.env` or the machine's environment. On an agent with
   a secure store that puts the key on each request itself, keep it there and write its
   name as `credential` in `config/gemini.toml`.
3. Write in `agent/setup.md` how you made it, never the key.
4. `uv run kit provider gemini --check`, then set `answered_by = "gemini"` in the
   settings of each tool the church agreed should use it, such as
   `config/read-transcript.toml`.

## What only a person can do

Sign in to the Google account, and agree to Google's terms for the key.

## Traps

- **A card asked for.** The kit uses the free tier only. Do not add billing.
- **The key in the repository.** What is saved stays in its history. `.env` is ignored by git; `config/` is not.
- **When Gemini fails,** the step falls back to [the church's agent](agent.md): it
  becomes the agent's job, with what failed at the top. A church with no agent then has a
  step waiting for a person.

## Reference

This part is written from `providers/gemini/provider.toml` by `uv run kit reference`. `uv run kit provider gemini` prints the same, with the way in this church chose and what is still to set up.

The provider is `gemini`. A language model from Google that a program can ask. It is optional: the church's agent answers the thinking steps itself unless a tool's `answered_by` names Gemini. A church chooses it for steps it wants answered without its agent, such as on a schedule with nobody there, or to save its agent's effort on long transcripts. Its free tier is enough for a church's week.

### What it gives

**Answering** (`answering`). Doing a thinking step's job: reading a transcript, reading a picture, writing the posts. The church's agent does it unless a tool's `answered_by` names a model to ask in its place; either way the same instructions and material are given, and the answer is checked the same way.

- **`answering.answer`:** Send a step's instructions and material, and a picture when the step has one, and bring back the model's reply. Hands back: `text` (the model's reply) and `model` (the model that wrote it, saved with the answer).

### Ways in

In the order they are preferred. The church chooses one, as `way` in `config/gemini.toml`, and may list others it has set up and checked as `fallback`.

- **`key`** (a program). The kit sends the job to Gemini's own web address with a key. Nobody needs to be signed in, and nothing is asked of the agent. *Needs:* A free Gemini key, made at aistudio.google.com with a Google account. On a machine of its own it goes in .env or the environment as GEMINI_API_KEY; on an agent that keeps keys in a secure store of its own, it is named there instead.
  - Set-up: A Gemini key is available to this machine. Make a free key at aistudio.google.com and put it in .env as GEMINI_API_KEY, or in the machine's environment. On an agent with a secure store of its own, keep it there and write its name as 'credential' in config/gemini.toml. Then run `uv run kit provider gemini --check`.

### Settings

In `config/gemini.toml`, beside `way` and `fallback`:

| Setting | What it is | Unless the church says otherwise |
| --- | --- | --- |
| `model` | The Gemini model to ask. A thinking tool's own `model` setting, when it has one, is asked instead. | `"gemini-4-hydrogen"` |
| `credential` | On an agent that keeps the key in a secure store of its own: the name the key has there. A store that puts the key on each request itself names it like custom.gemini. Left empty, the key is read from GEMINI_API_KEY in the machine's environment or .env. | `""` |
