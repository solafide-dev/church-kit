# `churchkit providers`

Lists every outside system the kit knows, the way in that is in force for each, and which of the church's work goes through it. It asks nobody outside.

<!-- church: outside, git -->
```console
$ churchkit providers
agent                  set up        way: itself              answering (answer)
chat                   set up        way: chat                notify (tell, ask, requests)
church-website         not in use    no way in chosen         building (start)
churchtrac             to confirm    way: website             service-planning (read, songs, library)
drive                  not in use    no way in chosen         storage (fetch, file), delivery (send)
email                  to confirm    way: built-in            notify (tell, ask, requests), delivery (send)
facebook               not in use    no way in chosen         posting (post, find, clip, find-clip, story, label)
folder                 set up        way: copy                delivery (send)
gemini                 not in use    way: key                 answering (answer)
github                 set up        way: git-push            repository (send, fetch)
github-pages           not in use    no way in chosen         delivery (send)
muse-network           to confirm    way: built-in            notify (tell, ask, requests)
podcast                set up        way: feed                importing (list, fetch)
spotify                to confirm    way: website             posting (post, find)
youtube                not in use    posting: none chosen; importing: yt-dlp posting (post, find, clip, find-clip), importing (list, fetch)
custom-hall            set up        way: wire                posting (post)

Who does each thing this church's work needs, and why:
  answering    agent                the kit's own, for every thinking step whose `answered_by` is not set
  posting      custom-hall          named like the place in the step `hall` in flows/sunday.toml
  repository   github               the only provider that offers repository.send, for the step `publish` in flows/sunday.toml
  notify       chat                 routine: the chat, when config/notify.toml does not say
  notify       chat                 urgent: the chat, when config/notify.toml does not say
  notify       chat                 ask: the chat, when config/notify.toml does not say

The church is told routine things through `chat`, urgent things through `chat`, and asked through `chat` (config/notify.toml; the chat when it is not there).
"not in use" means no step of the church's flows goes through it, so there is nothing to set up.
`churchkit provider NAME` says everything about one: its ways in, and how each is set up.
```

It takes no options.

## What it reads and writes

It writes nothing. It reads each `provider.toml` of the kit and of `custom/providers/` (`providers.every`), `config/NAME.toml` of each provider (`providers.config`), `config/notify.toml`
(`notify.chosen`), the flows, and the people who are written down. For a provider with a set-up list it looks whether a program is on the path, a Python module is
installed, or a key is in the environment or `.env` (`providers.setup_state`).

## Step by step

`cli.cmd_providers` goes through `providers.every()` in this order: the kit's, by name, and then the church's own.

1. For each service of the provider it asks `providers.chosen` for the way. A service that only one way serves has that way, chosen or not.
2. It works out one word for the second column. The first line of this table that fits is the word:

| Word | When |
| --- | --- |
| `has problems` | `provider.toml` or `config/NAME.toml` is wrong |
| `set up` | nobody chose a way, and `provider.py` says that it goes by itself (`providers.by_itself`; only GitHub Pages does) |
| `not in use` | nothing in `providers.in_use` reaches it, and it has no way or its set-up lacks something |
| `not chosen` | something reaches it, and no way is chosen |
| `needs set-up` | a program, a setting or a key is missing |
| `to confirm` | only things that a person confirms are left (`confirm:` in the set-up list) |
| `set up` | everything else |

3. "Who does each thing" is `providers.filling`: for each step of each flow, which provider its tool goes through, and which rule said so.

```mermaid
flowchart TD
  A[a step's tool] --> B{provider named<br>in the step or<br>config/TOOL.toml?}
  B -- yes --> Z[that one]
  B -- no --> C{one called like<br>the place?}
  C -- yes --> Z
  C -- no --> D{only one offers<br>the service?}
  D -- yes --> Z
  D -- no --> E[none: the step<br>cannot run]
```

## What the words do not say

- **`set up` is not "works".** Nothing was tried. A provider with no set-up list is `set up` with its settings empty: above, `folder` has no folder and `podcast` has no feed.
- **`not in use` has a narrow meaning.** `providers.in_use` counts a provider as soon as it has a file in `config/`.
- **`to confirm` counts for a flow's own step in `churchkit go`** when what is to be confirmed is a trial and the way is a program (`runner.awaiting_trial`).

## When it fails

One settings file that is no TOML stops the whole list, and only that file is named.

```console
$ echo 'way = ' > config/email.toml
$ churchkit providers
config/email.toml: not valid TOML: Invalid value (at line 1, column 7)
[exit 1]
```

## For an agent

- **Reach for it** to learn through what the church's work goes, before you change a flow or connect an account. For one provider use [churchkit provider](provider.md). To learn whether
  something works, use `churchkit provider NAME --check`: this list cannot tell you.
- **Afterwards you know** the name to use in `config/` and in `churchkit provider`, and which steps depend on it.
- **It leaves you** with that one next command, and no order: it does not say which provider is the most urgent, nor which of them stops a sermon now. `churchkit next` does.

It can be run at any time and any number of times. Its exit code is 0 also where a provider has problems.

## Who makes sure

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| Each provider's file and settings are read and held to its contract (`providers.config_problems`) | That a way is weighed with the church before it is chosen (the end of `churchkit provider NAME`) | Whether an account can be reached, or a key is still good |
| Which provider a step gets is worked out by one rule, the same as when the step runs (`tools.provider_of`) | That what stands under `[setup]` is true: anybody who can write the file can write `trial_post = true` | Whether `set up` is so |
