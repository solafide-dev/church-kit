# Google Gemini

Gemini is Google's AI model. ChurchKit can use it to read transcripts and write your posts when you don't want
[your agent](agent.md) to do that. It's optional, and most churches with an agent don't need it. It helps if you don't use an agent, if you
want everything to run on a schedule, or if long transcripts use up your agent's plan. Gemini gets the same instructions your agent would, and ChurchKit checks its answers the same way.
The free tier is enough for a normal week.

## Which way in to choose

There's only one, **`key`**. ChurchKit sends the job to Gemini with a free
key. It only does this for tools where you set `answered_by` to `gemini`
([Working with an AI agent](../ai-agents.md#with-no-agent-gemini)). If your agent does this work, you don't need a key, and you can skip this page.

## What to have ready

- **Your church's Google account.**
- **A place to keep the key:** `.env` or the computer's environment, as
  `GEMINI_API_KEY`, or your agent's secure storage.

## What to ask your agent to do

> Get a free Gemini key for our church and use it to read our transcripts, the way
> https://solafide.dev/church-kit/providers/gemini/ describes.

For the agent:

1. Signed in to the church's Google account, open https://aistudio.google.com and make
   an API key. The free tier doesn't ask for a credit card. If you're asked for one, stop.
2. Keep it as `GEMINI_API_KEY` in `.env` or the machine's environment. If your secure
   store puts the key on each request itself, keep it there and write its
   name as `credential` in `config/gemini.toml`.
3. Write in `agent/setup.md` how you made it. Never write the key.
4. Run `uv run kit provider gemini --check`, then set `answered_by = "gemini"` in the
   settings of each tool the church agreed should use it, such as
   `config/read-transcript.toml`.

## What only a person can do

Sign in to the Google account, and agree to Google's terms.

## Traps

- **Don't add a credit card.** ChurchKit only uses the free tier.
- **Keep the key out of your church's files.** Anything saved to GitHub stays in the history. `.env` is never saved there, but `config/` is.
- **If Gemini fails,** the step goes to [your agent](agent.md), along with what went wrong. If you don't have an agent, someone has to do it.

## Reference

This part is written from `providers/gemini/provider.toml` by `uv run kit reference`. `uv run kit provider gemini` prints the same, with the way in this church chose and what is still to set up.

The provider is `gemini`. Google's AI model. It's optional. Your agent reads the transcripts and writes the posts unless a tool's `answered_by` names Gemini. Use it if you want these steps to run on a schedule with nobody there, or to save your agent's effort on long transcripts. The free tier is enough for a normal week.

### What it gives

**Answering** (`answering`). Reading a transcript, reading a picture, or writing the posts. Your agent does this, unless a tool's `answered_by` names a model to use instead. Either one gets the same instructions, and the answer is checked the same way.

- **`answering.answer`:** Send a step's instructions and material, and a picture when the step has one, and bring back the model's reply. Hands back: `text` (the model's reply) and `model` (the model that wrote it, saved with the answer).

### Ways in

In the order they are preferred. The church chooses one, as `way` in `config/gemini.toml`, and may list others it has set up and checked as `fallback`.

- **`key`** (a program). ChurchKit sends the job to Gemini with a key. Nobody has to be signed in, and your agent doesn't have to do anything. *Needs:* A free Gemini key, made at aistudio.google.com with a Google account. Save it in .env or the computer's environment as GEMINI_API_KEY. If your agent has its own secure storage, keep it there and use its name instead.
  - Set-up: A Gemini key is available to this machine. Make a free key at aistudio.google.com and put it in .env as GEMINI_API_KEY, or in the machine's environment. On an agent with a secure store of its own, keep it there and write its name as 'credential' in config/gemini.toml. Then run `uv run kit provider gemini --check`.

### Settings

In `config/gemini.toml`, beside `way` and `fallback`:

| Setting | What it is | Unless the church says otherwise |
| --- | --- | --- |
| `model` | Which Gemini model to use. If a tool has its own `model` setting, that one is used instead. | `"gemini-4-hydrogen"` |
| `credential` | If your agent keeps the key in its own secure storage: the name the key has there, such as custom.gemini. Leave it empty to read the key from GEMINI_API_KEY in the computer's environment or .env. | `""` |
