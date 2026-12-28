# Settings

A church's settings are in a few places, each for one kind of thing:

| Where | What it holds |
| --- | --- |
| `church.toml` | Who the church is, and how many steps are done at once. How it looks is in `design/` ([Your church's look](design-language.md)). |
| `config/<tool>.toml` | The church's settings for one tool. One file each. |
| `config/<tool>.prompt.md` | A prompt of the church's own for a tool an agent does, in place of the tool's. Most churches have none. |
| `config/<provider>.toml` | How the church gets in to an outside system ([below](#a-providers-settings)). |
| `config/data.toml` | Where each kind of thing is kept ([below](#where-each-kind-of-thing-is-kept)). |
| `config/who-may.toml`, `config/people.toml` | Who may do what, by title, and where the church's list of people is ([People](people.md)). |
| `resources/<tool>/` | Files a tool's settings point at: the words and pictures of the bulletin's blocks, a style guide for posts. |

All of it is saved in the church's private repository. Keys and passwords are in none of them, since what is
saved stays in the repository's history for good: see [Keys](#keys). `uv run kit check` looks for the obvious
ones, and for an email address, a phone number or a link to a private file, and reports each as an error.

## `church.toml`

The church itself. Every key is explained beside it in the file.

```toml
schema = 3

[church]
name = "Grace Community Church"        # required
location = "Springfield, Ohio"
url = "https://example.org"
timezone = "America/Chicago"           # required
```

- `[church]` is used by nearly every tool: the name goes on slides and in posts, the
  town is a hint for transcription, and the time zone decides a sermon's date.
- How things look is not here: the church's colors, fonts and logo, and the design of its card, slides,
  bulletin and website, are in the folder `design/` ([Your church's look](design-language.md)).
- `[work]` is optional and holds one setting, `at_once`: how many steps `uv run kit go`
  does at the same time, where they are programs that work on this machine only. Left out,
  it is 2 on a machine with four processors or more, and otherwise 1. Set it to 1 on a
  machine that is short of memory or has other work to do.
- `schema` is the version of the file's layout. Leave it alone.

The settings of one tool go in that tool's own file. The kit stops with a plain message if it finds a section
here that it does not know.

## A tool's settings: three layers

Every tool comes with settings and a default for each, so a tool with nothing set runs
in a way that suits most churches. A value comes from three layers, the later one
winning:

1. **The tool's default,** in its own `tool.toml`.
2. **The church's setting,** in `config/<tool>.toml`.
3. **One step's setting,** in a flow: `with = { ... }` on that step.

So `config/` holds only what this church does differently, and a flow holds only what
one step does differently from the church's usual.

The website is a tool too: its
defaults are in `tools/make-website/tool.toml`, and the church's are in
`config/make-website.toml`
([Every setting](../tools/make-website/docs/settings.md)). A tool the
church made for itself is called with `custom-` in front, so its settings are in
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

The second prints each setting, what it means, its value in force, and where that value
came from:

```
Settings in force:
  model = "large-v3-turbo"   [the tool's default]
      The Whisper model.
  hint = "Preachers: John Smith, Daniel Okafor."   [config/transcribe.toml]
      Extra words the model should expect, such as preachers' names ...
```

[The tools](tools.md) lists every tool's settings and defaults.

### Settings only the church can give

A few settings have no sensible default: a podcast feed's address, which places to write
posts for, how this church posts to YouTube. `uv run kit tool NAME` marks them
"(must come from the church)", and a tool with one still empty is "needs set-up" and
will not run. `uv run kit flows` lists every one a flow is waiting on.

### A setting that is a table

Some settings hold several values, such as the website's `bible`. Write only the lines
you want to change; the rest keep their defaults.

```toml
# config/make-website.toml
[bible]
display = "kjv"
display_name = "King James Version"
display_abbreviation = "KJV"
```

### Changing a setting for one run

`uv run kit use TOOL SERMON --name value` runs one tool on one sermon, outside any flow,
with the settings given:

```sh
uv run kit use transcribe latest --device cpu
uv run kit use make-card latest --way template
```

### Mistakes are caught

A setting the tool does not have, or a value of the wrong kind, is an error in
`uv run kit check`, and it names the file:

```
config/level-audio.toml: 'loudness' is not a setting of level-audio. Its settings: bitrate, peak, range, target.
```

## Set-up that someone has to vouch for

A tool lists the set-up it needs. A program can check most of it: whether ffmpeg is
installed, whether a setting is filled in, whether a key is there. Some of it only a
person can vouch for: that the agent has posted to YouTube once as a trial and the
church has seen it, or that this machine can push to the church's repository.

`uv run kit tool NAME` shows those as `TO CONFIRM`, with what to do. When it is so,
write it under `[setup]` in the tool's settings file, or the provider's:

```toml
# config/youtube.toml
way = "website"

[setup]
trial_post = true
```

A set-up item waiting to be confirmed does not stop the tool from running, because the
trial is itself a run. `uv run kit check` keeps warning about it until it is confirmed.

## Who answers a thinking step

Three tools need a language model: `read-transcript`, `write-posts` and `read-picture`.
Each has two settings for who does the thinking:

| Setting | What it is |
| --- | --- |
| `answered_by` | The provider that answers. `"agent"`, the default, is [the church's agent](providers/agent.md): the agent running the kit does the job itself, with nothing to set up. `"gemini"` is [Google Gemini](providers/gemini.md), optional: the kit sends the same job to Gemini in the agent's place. |
| `model` | With a provider, the model to ask; left empty, the provider's own `model` setting (`config/gemini.toml`). With an agent, a label saved with the answer, such as the agent's own model name. |

Answering is a service that providers offer, like posting
([Providers and ways in](providers-and-ways-in.md)), and the church's agent is the
provider the kit uses unless the church chooses another. Nothing has to be set up for it:
no key is needed, nothing is sent anywhere by the kit, and a church that has never
touched `answered_by` is already using it.

Gemini is for a church that wants some steps answered without its agent. With
`"gemini"`, the step becomes one a program can do, so `uv run kit go` runs it with nobody
there. It needs a free key (see "Keys"), and a sermon is well inside the free tier's
limits. Choose it tool by tool:

```toml
# config/read-transcript.toml
answered_by = "gemini"
```

The same job and the same checks apply either way. If Gemini fails (the key has run
out, the service is down), the step falls back to the church's agent: it becomes the
agent's job, with what failed written at the top, and the next run asks Gemini again.

## Shaping what an agent is asked

A tool an agent does comes with a **prompt**: the written description of the job, which
any agent follows. The kit's prompts are written to suit most churches. A church shapes
what its agent is asked in three ways, from the lightest to the heaviest. Use the
lightest that does what you need.

| | What you write | Where | Use it when |
| --- | --- | --- | --- |
| 1 | **A setting the prompt has a blank for.** | `config/<tool>.toml` | The tool already has a setting for it: the voice of the church's posts, how it posts to YouTube. |
| 2 | **More instructions,** added after the tool's prompt. | `instructions = "..."` in `config/<tool>.toml` | The church wants something the settings cannot say: "never name a child", "always end with the service times". |
| 3 | **A prompt of the church's own,** in place of the tool's. | `config/<tool>.prompt.md` | The church wants the job itself described differently, and the first two cannot get there. |

`uv run kit tool NAME` says which of the three are in use for a tool, and
`uv run kit tool NAME --prompt` prints the prompt in force with whatever is added
after it.

### 1. A setting the prompt has a blank for

A prompt has blanks, written `$name`, and each is filled from the setting of that name.
The prompt of `write-posts` has the line "The church's voice: `$voice`", and the church
sets the voice:

```toml
# config/write-posts.toml
places = ["youtube", "facebook"]
voice = "Plain and warm. Two or three sentences. No emoji, no hashtags."
```

`uv run kit tool write-posts` lists "Settings written into it". This is the way the
tool was built to be changed, so it carries on working when the kit is updated and the
tool's prompt is improved.

### 2. More instructions

Every tool an agent does has the setting `instructions`. Whatever the church writes
there is given to the agent after the tool's own prompt, under the heading "For this
church":

```toml
# config/write-posts.toml
instructions = """
Never name a child or a person who was prayed for.
End the Facebook post with: Sundays at 10:30, 12 High Street.
"""
```

The tool's prompt is still given in full and still improves with updates. Because the
church's words come last, write them to add to the prompt or to narrow it, and say so
plainly when they are meant to overrule something in it ("Ignore the length given
above: write one sentence.").

A flow's step can give its own with `with = { instructions = "..." }`, for one step
alone.

### 3. A prompt of the church's own

Copy the tool's prompt and change the copy:

```sh
cp tools/write-posts/prompt.md config/write-posts.prompt.md
```

From then on the agent is given `config/write-posts.prompt.md` and not the tool's. The
blanks work in it as they do in the tool's: `$voice` is still filled from the setting,
`$church` is the church's name, and `$$` is a dollar sign. `instructions`, when set, is
still added after it. Delete the file to go back to the tool's prompt.

Two things do not change, whatever the prompt says:

- **What the agent hands back is still checked** against the task's contract. A prompt
  cannot make a tool give a piece its task does not give, or give one in another shape.
- **The material is the same:** the pieces of the sermon the task needs and uses.

### Using them together, and when the kit is updated

- The three stack. The prompt in force is the church's own if there is one and the
  tool's if not; its blanks are filled from the settings; `instructions` is added last.
- **A prompt of the church's own stops following the kit.** When an update improves the
  tool's prompt, or gives it a new setting with a new blank, the church's copy has
  neither until someone compares the two and brings the change across. After an update,
  compare `tools/<tool>/prompt.md` with `config/<tool>.prompt.md` for each prompt the
  church has replaced. [Updating](updating.md) lists this among the things to do.
- **A blank left out of the church's own prompt makes its setting do nothing.** If the
  copy no longer says `$voice`, changing `voice` changes nothing. Keep the blanks, or
  know which you dropped.
- **Say why.** Note in `agent/decisions.md` what the church asked for that led to
  `instructions` or to a prompt of its own, so that the next person or agent does not
  undo it.
- A tool the church made itself, in `custom/tools/`, has its prompt in its own folder.
  Change that file directly: it is the church's already
  ([Build your own](custom.md#a-job-for-the-agent)).

## A provider's settings

How the church gets in to an outside system is a settings file too, named for the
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

`uv run kit provider NAME` shows every way in, every setting and what is in force, and
`uv run kit check` refuses a way, a fallback or a setting the provider does not have.
The agent's own notes on a provider are a file beside the tools' resources:
`resources/<provider>/notes.md`.

Two more files hold how the church is told and asked things, and who may ask its agent
for what: `config/notify.toml` and `config/requests.toml`. Both are explained with
providers. A church that has written its people down has its table of who may do what in
`config/who-may.toml`, and a change to a setting then takes the word of somebody who may ([People](people.md#a-change-takes-a-word)).

<a id="where-each-kind-of-thing-is-kept"></a>
## Where each kind of thing is kept

Sermons, orders of service, songs and the church's own types are saved in the repository with the rest, so
that every machine has them. A church that would sooner keep one kind on one machine alone says so:

```toml
# config/data.toml
[kept]
service = "machine"          # or "repository", which is what it is without this line
custom-visit = "machine"
```

Then run `uv run kit migrate`, which moves the ones there are. Kept on the machine, they are in `work/`, are
never sent, and are lost with the machine unless you keep a copy. What was saved before stays in the
repository's history. Sermons are always in the repository, since the website is made there.

## `resources/`

Files a tool's settings point at, one folder a tool. A setting names the file, and the
tool looks for it in its own folder:

```toml
# config/make-bulletin.toml
[[blocks]]
block = "cover"
picture = "harbor.jpg"                    # resources/make-bulletin/harbor.jpg
```

Keep pictures small, a few hundred kilobytes each: they travel with the repository, so
another machine or another agent has the same files to work from. A recording is too large for
this: it goes in the church's storage.

## Keys

A key belongs to a provider's way in, and only a way that is a program needs one. The ones the kit's own
providers read:

| Key | Provider and way in | What it is |
| --- | --- | --- |
| `GEMINI_API_KEY` | `gemini`, `key` | A free key from [Google AI Studio](https://aistudio.google.com/apikey), for answering the thinking steps. |
| `GITHUB_TOKEN` | `github`, `token` | A token for the church's repository alone ([Saving the church's work](saving.md)). |
| `WEBSITE_TOKEN` | `github-pages`, `token` | A token for the website's repository, where the church's own machine sends the website. |
| `FACEBOOK_PAGE_TOKEN` | `facebook`, `token` | A token for the church's Page ([Posting your sermons](publishing.md)). |
| `DRIVE_SCRIPT_URL` | `drive`, `apps-script` | The address of the church's own Drive script ([The week from a Drive folder](from-drive.md)). |

- **On your own machine,** put it in a file named `.env` at the top of the church's
  folder: `GEMINI_API_KEY=...`. That file is ignored by git and is never saved.
  `.env.example` shows the form.
- **On GitHub,** make it a repository secret: Settings, Secrets and variables, Actions,
  New repository secret.
- **On an agent that keeps keys in a secure store of its own,** keep it there, and write
  the name it has there as `credential` in the provider's settings file
  (`config/gemini.toml`, `config/github.toml`, `config/facebook.toml`). The agent puts it
  on each request itself, and the kit never sees it.
- **Anywhere else,** set it in the machine's environment.

Never write a key in `church.toml`, `config/`, a flow or `agent/`. A provider of the church's own names the keys
it needs in the same way ([Build your own](custom.md#one-with-a-program)). How each key was made,
so it can be made again, is written in `agent/setup.md` ([agent/README.md](../agent/README.md)).

## Trying another church's folder

`KIT_HOME` points every command at another folder that holds a `church.toml`, `config/`,
`flows/`, `custom/` and `data/`, while the kit's own tools and code come from the copy
you run. It is for the
kit's maintainers and for trying a change against a copy of a church's data.

```sh
KIT_HOME=../another-church uv run kit check
```
