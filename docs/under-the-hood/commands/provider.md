# `churchkit provider`

Says everything about one outside system: what it offers, each way in with its set-up, and the settings in force. With `--check` it tries the way in.

<!-- church: outside, git -->
```console
$ churchkit provider custom-hall
The Hall (custom-hall)
A made-up place, for the pages of docs/under-the-hood. What is posted there is a line in work/hall/wall.txt.
In: custom/providers/hall/

Offers:
  posting: Posting a sermon where people watch or listen.
      posting.post: Put the sermon up.

Ways in, in the order they are preferred:
  wire (a program)  <- THE WAY THIS CHURCH USES
      A program posts it.
      [done] A sermon was posted once as a trial, and the church has seen it
  by-hand (instructions for the agent, custom/providers/hall/by-hand.md)  <- a fallback
      The agent pins it up.
      [done] The agent has pinned one up as a trial

The agent's own notes on The Hall: resources/custom-hall/notes.md (none written yet)
`churchkit provider custom-hall --check` tries the way chosen, and each fallback. It changes nothing.
```

| Option | What it does |
| --- | --- |
| `NAME` | the name in the first column of [churchkit providers](providers.md). A church's own has `custom-` in front |
| `--check` | runs the check of the way in force for each service, and of each fallback that counts |

## What it reads and writes

Without `--check` it reads the provider's `provider.toml`, `config/NAME.toml` and whether `resources/NAME/notes.md` is there. It writes nothing and asks nobody. With `--check` it runs the function
`WAY_check` in the provider's `provider.py`. What that does is the provider's own affair, and stands on [its page](../providers.md). Only the check of
[a folder](../providers/folder.md) writes anything: an empty file, which it takes away again.

## Step by step

1. `providers.get` finds it, or ends with exit 1.
2. In a church with an admin, `agreed.waits` looks whether `config/NAME.toml` was changed and not agreed to. Then the first line says so, and all the rest is **what was agreed to last**, not what the file says.
3. For each service `providers.chosen` gives the way, and `providers.fallbacks` the others that count: listed in `fallback`, and with every set-up item done or confirmed.
4. It prints the set-up of every way: `done`, `TO DO` (the machine can see that it is missing) or `TO CONFIRM` (only a person can say).

With `--check`, `providers.check` runs for each way in turn. Whatever a check raises is caught and printed as `FAILED`, and the next one is still tried.

```console
$ churchkit provider custom-hall --check
wire (the way chosen):
  the Hall answers
by-hand (a fallback):
  'by-hand' is instructions for the agent, so there is no program to check it. The agent checks it by doing what its instructions say under "Check".
$ churchkit provider spotify --check
website (the way chosen):
  'website' is instructions for the agent, so there is no program to check it. The agent checks it by doing what its instructions say under "Check".
$ churchkit provider facebook --check
No way in to Facebook is chosen yet. Write `way = "..."` in config/facebook.toml.
[exit 1]
$ churchkit provider mars
providers: there is no provider named 'mars'. `churchkit providers` lists them.
[exit 1]
```

**A way that is the agent's cannot fail here.** There is no program to run, so the answer is a sentence, and exit 0. An agent that reads only the exit code learns nothing about such a way.

## A way that is spelled wrong

The plain command names the mistake, and `churchkit check` does too. `--check` does not. Where a fallback is listed, it tries that one alone and ends with 0, as if all were well. Where none is, it says that no way is chosen, though one is written.

```console
$ sed -i 's/"wire"/"wier"/' config/custom-hall.toml
$ churchkit provider custom-hall | grep PROBLEM
PROBLEM: config/custom-hall.toml: 'way' is 'wier'. The Hall's ways in: wire, by-hand.
$ churchkit provider custom-hall --check
by-hand (a fallback):
  'by-hand' is instructions for the agent, so there is no program to check it. The agent checks it by doing what its instructions say under "Check".
$ sed -i '/fallback/d' config/custom-hall.toml
$ churchkit provider custom-hall --check
No way in to The Hall is chosen yet. Write `way = "..."` in config/custom-hall.toml.
[exit 1]
```

## One confirmation, several ways

What a person confirms is kept by a name under `[setup]`, and not by the way. Facebook's three ways all ask for `trial_post`. So one line confirms the trial of every one of them, also of a way that was never tried:

```console
$ printf 'way = "token"\npage_id = "1"\nfallback = ["website"]\n\n[setup]\ntrial_post = true\n' > config/facebook.toml
$ churchkit provider facebook | grep -E '^  (built-in|website|token)|\[(done|TO)'
  built-in (instructions for the agent, providers/facebook/built-in.md)
      [done] The agent has posted to the Page once as a trial by its built-in connection, and the church has seen it
  website (instructions for the agent, providers/facebook/website.md)  <- a fallback
      [done] The agent has posted to the Page once as a trial in the browser, and the church has seen it
  token (a program)  <- THE WAY THIS CHURCH USES
      [TO CONFIRM] The token reads the church's Page
      [done] A sermon has been posted to the Page once as a trial with the token, and the church has seen it
```

YouTube's two ways to post share it too, and so do Google Drive's two ways for the agent (`trial`).

## For an agent

- **Reach for it** before you choose or change a way in; when a step says that something is not set up; and with `--check` after you repaired a key, before you run the step again.
- **Afterwards you know** what to write in which file, by the name of the setting, and what is missing on this machine.
- **It leaves you** without the next step. `--check` that succeeds does not say to confirm anything under `[setup]`, nor which step of which flow waited for it. `churchkit next` says that.

It is safe to run again. `--check` ends with 1 when any way failed, or none is chosen; everything else with 0, also with a `PROBLEM`.

## Who makes sure

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| A fallback counts only when all its set-up is done or confirmed (`providers.fallbacks`, `providers.unproven`) | To confirm only what a person has seen | That the trial that was confirmed was made by this way |
| A failed check gives exit 1 | To do what stands under "Check" in the way's instructions | Whether an agent's way was ever checked |
| Settings that wait for a yes are not shown as if they counted (`agreed.waits`) | To keep `resources/NAME/notes.md` | A key's rights, where the check only reads |
