# Saving the church's work

> "What happens if this computer dies?"

ChurchKit saves your church's files to a private account on GitHub: your sermons, services, songs, settings and your agent's notes. If you
lose a computer or switch agents, you can pick up where you left off. Your agent does this for you. If you want to be sure, ask:

> Is everything saved? When was the last time?

**Recordings and videos aren't included,** because they're too big. Keep a copy of any recording that matters somewhere else, like your church's Google Drive.

---

The rest of this page is for your agent, or for you at a command line.

```sh
uv run kit save "Choose email for approvals"
```

A save by hand carries everything, so a step of a flow that only saves, and was ready, is done by it, and the kit says which.

The words are a note of what changed. In a flow the same thing is a step, usually the last:

```toml
[steps.publish]
tool = "save"
after = ["youtube", "spotify"]
```

## What is saved

`data/`, `flows/`, `config/`, `resources/`, `design/`, `custom/`, `agent/`, `church.toml`, and a schedule of your own in
`.github/workflows/`. That
list is the setting `paths` in `config/github.toml`, and nothing outside it is ever sent. A file
you leave beside those folders stays on your machine.

Before anything is sent the whole of `uv run kit check` is run. While it finds an error, nothing is
sent, and it says what to put right.

**The repository is private.** It holds names, notes and orders of service. `kit save` looks each
time, and stops if anyone could read it. The church's website is a separate repository that holds
only finished pages ([Putting it online](../tools/make-website/docs/online.md)).

Where the church has [its people](people.md) in it, nothing lets a save through to a repository that others can
read, `--still-public` neither.

**Saved is not yet live.** When something the website shows was saved, GitHub makes the website
again and sends it, which takes a few minutes. `uv run kit show SERMON` says whether a sermon's
page is live, and since when.

## Bringing in what others saved

```sh
uv run kit pull
```

Use it whenever somebody else, another machine or another agent has saved: before you begin, and
when `kit save` says that GitHub has changes this folder does not. Your own unsaved changes stay.
Use it in place of `git pull`, which cannot read a private repository on a machine that has only a
token.

- **Both of you changed the same lines, and not to the same.** Nothing is brought in, your folder is as it was, and it
  names the file. Put your change aside, run `kit pull`, and make it again on what came.
- **It was stopped half way.** The next command you run says so. Run `uv run kit pull` again: it puts back
  what you had not saved, and goes on.

A whole copy on a new machine that has only a token:

```sh
uv run kit pull --new ../church-kit-copy
```

## Recordings stay on the machine

A recording you hand over is copied into `work/<sermon>/`, with the video, the leveled sound and
the subtitles made from it. That copy is the one the kit works on: moving or changing the original
changes nothing.

`work/` is not saved, because recordings are too large for a repository. So they are on this machine
alone. Keep a recording that matters somewhere of the church's own as well, such as its shared
drive. A sermon whose folder in `work/` is gone still has its details, its transcript and its page.
To go on with a half-done sermon on another machine, see
[A sermon's files on another machine](fixing-things.md#a-sermons-files-on-another-machine).

## Choosing how it gets there

| Way | What it is | Choose it when |
| --- | --- | --- |
| `git-push` | git commits what changed and pushes it. | `git push` works on the machine without asking anything: a person's own computer, signed in once with `gh auth login`. |
| `token` | The files go to GitHub's own web address with a token for this one repository. | git cannot be given the token: an agent that keeps its keys in a store of its own. |
| `built-in` | The agent sends the files through its own product's connection to GitHub. | That connection can send every changed file, pictures and removed files included. Many cannot. |

Write the one the church chose, and try it. The check changes nothing.

```toml
# config/github.toml
way = "git-push"
```

```sh
uv run kit provider github --check
```

When it passes, confirm it under `[setup]` in the same file: `can_push = true` for `git-push`,
`can_send = true` for the others.

<a id="with-a-token"></a>
### With a token

Make a fine-grained token for the church's own repository alone, with **Contents: Read and write**.
[GitHub](providers/github.md) has every field. Then keep it in one of two places:

- **On the machine:** as `GITHUB_TOKEN` in the file `.env` at the top of the folder, which git
  ignores, or in the machine's environment.
- **In an agent's own secure store,** which puts the token on each request itself. Write the name it
  has there:

  ```toml
  # config/github.toml
  way = "token"
  credential = "custom.github-sermons"
  ```

A machine with a `GITHUB_TOKEN` of its own uses that one whatever `credential` says, so a person's
computer and the church's agent can both save with the same settings. Never write a token in the
repository.

The check prints:

```
token (the way chosen):
  repository: grace-chapel/church-kit (private)
  can write: yes
  branch: main at 4f2a9c1
  waiting: 3 file(s) to send, 0 to remove
```

### With the agent's own connection

`providers/github/built-in.md` has the agent find out first what its connection does with a picture,
a removed file, a renamed file and a few hundred files at once. If it cannot do one of them, set up
`token`.

## When it does not go

| What it says | What to do |
| --- | --- |
| GitHub has changes this folder does not | `uv run kit pull`, then save again. |
| Somebody else saved at the same moment | The same. |
| Both changed the same lines | It names the file. What you saved is kept here. Settle the lines, then save again. |
| Anyone can read the repository | Make it private: it says how. `uv run kit save --still-public "..."` lets one save through on purpose, but not orders of service, songs, work files or notes: it names them, and sends them only when the flag is given twice. |
| `kit check` finds an error | Put right what it names. |
| A change saved here with git holds a file that is not in `paths` | It names the file. Add it to `paths` if it should go. |
| The repository there has nothing in common with this folder | The church's repository was renamed, and its website's has the old name. It says how to point this folder at the right one. |
| This change has a file of `.github/workflows/` in it | The token may not change workflows. Everything else goes with it. [GitHub](providers/github.md#a-change-to-a-workflow) has the two ways. |
| GitHub did not take the token | It has run out, or was made for another repository. Make it again by the steps in `agent/setup.md`. |

When the way in itself has failed in a flow, the agent is given a job to repair it, and falls back
on another way if the church set one up
([Providers and ways in](providers-and-ways-in.md#when-a-way-in-fails)). A sermon is not marked as
saved until it is.

## Settings

`uv run kit provider github` lists them all: `paths`, `repository`, `branch`, `credential`,
`look_for_updates`, `hold`. The note saved by a flow's step is `message` in `config/save.toml`.

To keep the repository somewhere other than GitHub, write a provider for that place that offers
`repository.send` and `repository.fetch` ([Build your own](custom.md#a-provider)), and name it as
`provider` in `config/save.toml`.
