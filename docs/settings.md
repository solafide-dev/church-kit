# Settings

You can change almost anything about how ChurchKit works. The easiest way is to tell your agent what you want:

> Our posts sound too formal. Make them friendlier.

> Always end our Facebook posts with our service times.

This page is for your agent, or for you at a command line. Settings are in a few places:

| Where | What it holds |
| --- | --- |
| `church.toml` | Your church's name, location and time zone. Your branding is in `design/` ([Your church's look](design-language.md)). |
| `config/<tool>.toml` | Your settings for one tool. Each tool has its own file. |
| `config/<tool>.prompt.md` | Your own instructions for one of the agent's jobs, to use instead of ChurchKit's. Most churches don't need this. |
| `config/<provider>.toml` | How to get into an outside service ([below](#a-providers-settings)). |
| `config/data.toml` | Where each kind of thing is kept ([below](#where-each-kind-of-thing-is-kept)). |
| `config/who-may.toml`, `config/people.toml` | Who may do what, by title, and where the church's list of people is ([People](people.md)). |
| `resources/<tool>/` | Files a tool's settings point at: the words and pictures of the bulletin's blocks, a style guide for posts. |

These files are all saved in your church's private repository. Never put a key or a password in them, because anything you
save stays in the history for good. See [Keys](#keys). `uv run kit check` looks for keys, email addresses, phone numbers and links to private files, and reports them as
errors.

## `church.toml`

This file is about your church. Each line has an explanation next to it.

```toml
schema = 3

[church]
name = "Grace Community Church"        # required
location = "Springfield, Ohio"
url = "https://example.org"
timezone = "America/Chicago"           # required
```

- Almost every tool uses `[church]`. Your name goes on slides and in posts, and the time zone decides a sermon's date.
- Your colors, fonts, logo and designs are in the folder `design/` instead ([Your church's look](design-language.md)).
- `[work]` is optional. Its one setting, `at_once`, is how many steps `uv run kit go`
  does at the same time. Normally it's 2 on a computer with four or more processors, and 1 on anything smaller. Set it to 1 if the
  computer is low on memory or busy with other work.
- Don't change `schema`. It's the version of this file's layout.

Settings for a tool go in that tool's own file. If ChurchKit finds a section it doesn't recognize here, it tells you.

## A tool's settings: three layers

Every tool comes with default settings that work for most churches. ChurchKit looks in three places, and the last one
it finds wins:

1. **The tool's default,** in its own `tool.toml`.
2. **Your setting,** in `config/<tool>.toml`.
3. **One step's setting,** in a flow: `with = { ... }` on that step.

So you only write down what you want to change.

The website is a tool too. Your settings for it go in
`config/make-website.toml`
([Every setting](../tools/make-website/docs/settings.md)). For a tool you've built, use
`config/custom-<name>.toml` ([Build your own](custom.md)).

```toml
# config/transcribe.toml
hint = "Preachers: John Smith, Daniel Okafor. Words: Heidelberg, sanctification."
```

```toml
# flows/live-stream.toml
[steps.read]
tool = "read-transcript"
after = ["transcribe"]
with = { whole_service = true }
```

### Seeing what is in force

```sh
uv run kit tools              # every tool, and whether it is set up here
uv run kit tool transcribe    # one tool
```

The second command shows each setting, what it means, its current value, and where that value
comes from:

```
Settings in force:
  model = "large-v3-turbo"   [the tool's default]
      The Whisper model.
  hint = "Preachers: John Smith, Daniel Okafor."   [config/transcribe.toml]
      Extra words the model should expect, such as preachers' names ...
```

[The tools](tools.md) lists every tool's settings and defaults.

### Settings only the church can give

A few settings don't have a default, like your podcast feed's address or the places you
post. `uv run kit tool NAME` marks them
"(must come from the church)". The tool won't run until you fill them in. `uv run kit flows` lists the ones your flow is waiting for.

### A setting that is a table

Some settings have several values, like the website's `bible`. Only write the lines
you want to change.

```toml
# config/make-website.toml
[bible]
display = "kjv"
display_name = "King James Version"
display_abbreviation = "KJV"
```

### Changing a setting for one run

`uv run kit use TOOL SERMON --name value` runs one tool on one sermon with a different
setting, without changing your flow:

```sh
uv run kit use transcribe latest --device cpu
uv run kit use make-card latest --way template
```

### Mistakes are caught

If you misspell a setting or use the wrong kind of value, `uv run kit check` tells you
which file it's in:

```
config/level-audio.toml: 'loudness' is not a setting of level-audio. Its settings: bitrate, peak, range, target.
```

## Set-up that someone has to vouch for

Each tool lists what it needs. ChurchKit can check most of it, like whether ffmpeg is
installed or a setting is filled in. Some things only a
person can confirm, like whether you've seen the agent's test post on YouTube.

`uv run kit tool NAME` shows those as `TO CONFIRM`, and tells you what to do. When it's done,
write it under `[setup]` in the tool's or the provider's settings file:

```toml
# config/youtube.toml
way = "website"

[setup]
trial_post = true
```

You can still run the tool before you confirm it, because the
test is a run too. `uv run kit check` keeps reminding you until you do.

## Who answers a thinking step

Three tools read or write something: `read-transcript`, `write-posts` and `read-picture`.
Two settings decide who does the work:

| Setting | What it is |
| --- | --- |
| `answered_by` | The provider that answers. `"agent"`, the default, is [the church's agent](providers/agent.md): the agent running the kit does the job itself, with nothing to set up. `"gemini"` is [Google Gemini](providers/gemini.md), optional: the kit sends the same job to Gemini in the agent's place. |
| `model` | With a provider, the model to ask; left empty, the provider's own `model` setting (`config/gemini.toml`). With an agent, a label saved with the answer, such as the agent's own model name. |

Normally your agent does it, and you don't have to set anything up.

With Gemini, `uv run kit go` can do these steps with nobody
there. You need a free key (see "Keys"), and a sermon is well within the free tier's
limits. Choose it for each tool:

```toml
# config/read-transcript.toml
answered_by = "gemini"
```

Gemini gets the same job your agent would, and ChurchKit checks its answer the same way. If Gemini fails, because the key
expired or the service is down, the job goes to your agent, along with what went wrong. The next run tries Gemini again.

## Shaping what an agent is asked

Each of the agent's jobs comes with a **prompt**, the written instructions for that job. They work for most churches, but you
can change them in three ways. Start with the
simplest one that does what you need.

| | What you write | Where | Use it when |
| --- | --- | --- | --- |
| 1 | **A setting the prompt has a blank for.** | `config/<tool>.toml` | The tool already has a setting for it, like how your posts should sound. |
| 2 | **More instructions,** added after the tool's prompt. | `instructions = "..."` in `config/<tool>.toml` | No setting covers it: "never name a child", "always end with the service times". |
| 3 | **Your own prompt,** instead of the tool's. | `config/<tool>.prompt.md` | You want the whole job done differently, and the first two can't do that. |

`uv run kit tool NAME` shows which of these a tool is using.
`uv run kit tool NAME --prompt` shows the full instructions the agent gets.

### 1. A setting the prompt has a blank for

A prompt has blanks, written `$name`, that are filled in from the setting with the same name.
The prompt for `write-posts` has the line "The church's voice: `$voice`", and you
set the voice:

```toml
# config/write-posts.toml
places = ["youtube", "facebook"]
voice = "Plain and warm. Two or three sentences. No emoji, no hashtags."
```

`uv run kit tool write-posts` lists these under "Settings written into it". They keep working when an update improves the
prompt, so use a setting whenever there is one.

### 2. More instructions

Every one of the agent's tools has the setting `instructions`. The agent reads what you write
there after the tool's own prompt, under the heading "For this
church":

```toml
# config/write-posts.toml
instructions = """
Never name a child or a person who was prayed for.
End the Facebook post with: Sundays at 10:30, 12 High Street.
"""
```

The agent still gets the whole prompt, and updates still improve it. If your instructions should replace something in the prompt, say so
clearly ("Ignore the length given
above: write one sentence.").

To use instructions for just one step in a flow, write `with = { instructions = "..." }` on that step.

### 3. A prompt of the church's own

Copy the tool's prompt and change the copy:

```sh
cp tools/write-posts/prompt.md config/write-posts.prompt.md
```

From then on, the agent gets `config/write-posts.prompt.md` instead of the tool's. The
blanks still work: `$voice` comes from the setting,
`$church` is your church's name, and `$$` is a dollar sign. If you've set `instructions`, they're
still added at the end. To go back to the tool's prompt, delete the file.

Two things stay the same, no matter what the prompt says:

- **ChurchKit still checks the answer.** A prompt
  can't make a tool produce something different from what its task allows.
- **The agent gets the same material.**

### Using them together, and when the kit is updated

- You can use all three together. ChurchKit starts with your own prompt, or the tool's if you don't have one. It fills in
  the blanks and adds your `instructions` at the end.
- **Updates don't change your own prompt.** If an update improves the
  tool's prompt, compare `tools/<tool>/prompt.md` with your `config/<tool>.prompt.md`, and copy over
  anything you want. [Updating](updating.md) reminds you to do this.
- **Keep the blanks.** If your prompt doesn't say `$voice`, changing the `voice` setting doesn't do
  anything.
- **Write down why.** In `agent/decisions.md`, note what your church asked for, so the next person or agent doesn't
  undo it.
- A tool you've built, in `custom/tools/`, has its prompt in its own folder.
  You can change that file directly
  ([Build your own](custom.md#a-job-for-the-agent)).

## A provider's settings

Each outside service has its own settings file too, named after the
provider ([Providers and ways in](providers-and-ways-in.md)):

```toml
# config/youtube.toml
way = "website"                # the way in this church chose
fallback = ["built-in"]        # others it has set up, in the order to try them
visibility = "public"          # the provider's own settings
playlist = "https://www.youtube.com/playlist?list=..."      # the one a posted video is added to
import_from = "https://www.youtube.com/@yourchurch"         # where sermons are brought in from

[setup]
trial_post = true
```

`uv run kit provider NAME` shows every way in, every setting and its current value. `uv run kit check` tells you if something is
misspelled. Your agent's notes on a provider are in
`resources/<provider>/notes.md`.

Two more files control how your agent contacts you, and who can ask it for
things: `config/notify.toml` and `config/requests.toml` ([Providers and ways in](providers-and-ways-in.md#telling-and-asking-the-church)). If you've added people, `config/who-may.toml` says who can do what, and changing a setting needs
approval ([People](people.md#a-change-takes-a-word)).

<a id="where-each-kind-of-thing-is-kept"></a>
## Where each kind of thing is kept

ChurchKit saves your sermons, services, songs and other records to GitHub, so all your computers
have them. To keep one kind on just one computer:

```toml
# config/data.toml
[kept]
service = "machine"          # or "repository", which is what it is without this line
custom-visit = "machine"
```

Then run `uv run kit migrate` to move the ones you already have. They're now in `work/` and are never sent anywhere, so if you lose that computer, you lose them, unless you keep a
copy. Anything you saved before stays in the
repository's history. Sermons always have to be in the repository, because the website is built there.

## `resources/`

This folder has files that your settings use, like pictures. Each tool has its own folder here. Write the file's name in the
setting:

```toml
# config/make-bulletin.toml
[[blocks]]
block = "cover"
picture = "harbor.jpg"                    # resources/make-bulletin/harbor.jpg
```

Keep pictures small, a few hundred kilobytes each, because they're saved to GitHub with everything else. Don't put
recordings here. They're too big.

## Keys

A key is like a password for a program. You only need one if you chose a way in that uses it. These are the ones ChurchKit's
providers use:

| Key | Provider and way in | What it is |
| --- | --- | --- |
| `GEMINI_API_KEY` | `gemini`, `key` | A free key from [Google AI Studio](https://aistudio.google.com/apikey), for answering the thinking steps. |
| `GITHUB_TOKEN` | `github`, `token` | A token for the church's repository alone ([Saving the church's work](saving.md)). |
| `WEBSITE_TOKEN` | `github-pages`, `token` | A token for the website's repository, where the church's own machine sends the website. |
| `FACEBOOK_PAGE_TOKEN` | `facebook`, `token` | A token for the church's Page ([Posting your sermons](publishing.md)). |
| `DRIVE_SCRIPT_URL` | `drive`, `apps-script` | The address of the church's own Drive script ([The week from a Drive folder](from-drive.md)). |

- **On your own machine,** put it in a file named `.env` at the top of the church's
  folder: `GEMINI_API_KEY=...`. ChurchKit never saves that file.
  `.env.example` shows what it looks like.
- **On GitHub,** make it a repository secret: Settings, Secrets and variables, Actions,
  New repository secret.
- **If your agent has its own secure storage,** keep the key there, and write
  its name as `credential` in the provider's settings file
  (`config/gemini.toml`, `config/github.toml`, `config/facebook.toml`). ChurchKit never sees the key itself.
- **Anywhere else,** set it in the computer's environment.

Never write a key in `church.toml`, `config/`, a flow or `agent/`. If you build your own provider, it can use keys the same
way ([Build your own](custom.md#one-with-a-program)). Write down how you made each key in
`agent/setup.md`, so you can make it again ([agent/README.md](../agent/README.md)).

## Trying another church's folder

`KIT_HOME` runs every command on a different church's folder, with the tools and code from the copy
you're in. It's for ChurchKit's
maintainers, and for testing a change on a copy of a church's data.

```sh
KIT_HOME=../another-church uv run kit check
```
