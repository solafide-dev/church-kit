# Saving the church's work

> "What happens if this computer dies?"

ChurchKit saves your church's files to a private account on GitHub: your sermons, services, songs, settings and your agent's notes. If you
lose a computer or switch agents, you can pick up where you left off. Your agent does this for you. If you want to be sure, ask:

> Is everything saved? When was the last time?

**Recordings and videos aren't included,** because they're too big. Keep a copy of any recording that matters somewhere else, like your church's Google Drive.

---

The rest of this page is for your agent, or for you at a command line.

```sh
churchkit save "Choose email for approvals"
```

The text in quotes is a note about what you changed. This saves everything, so if a flow has a save step waiting, that step is done too.

In a flow, saving is a step, usually the last one:

```toml
[steps.publish]
tool = "save"
after = ["youtube", "spotify"]
```

## What is saved

`data/`, `flows/`, `config/`, `resources/`, `design/`, `custom/`, `agent/`, `church.toml`, and a schedule of your own in
`.github/workflows/`. The
list is in the setting `paths` in `config/github.toml`. ChurchKit never saves anything else, so any other file
stays on your computer. That includes a skill in `.agents/skills/`: put your own in `custom/skills/`, and `churchkit save` tells you if you forgot.

ChurchKit runs `churchkit check` first. If there's an error, it doesn't save, and it tells you what
to fix.

**The repository has to be private.** It has names, notes and orders of service in it. `churchkit save` checks every
time, and stops if the public could read it. Your website is in a separate repository that only
has the finished pages ([Putting it online](../tools/make-website/docs/online.md)).

If you've added [people](people.md), ChurchKit never saves to a repository that others can
read, not even with `--still-public`.

**The website takes a few minutes to update after you save.** `churchkit show SERMON` tells you whether a sermon's
page is live, and since when.

## Bringing in what others saved

```sh
churchkit pull
```

Run this before you start, if someone else, another computer or another agent may have saved something. Also run it
if `churchkit save` says that GitHub has changes this folder doesn't. You keep your own unsaved changes.
Use it instead of `git pull`, which can't read a private repository if the computer only has a
token.

- **If you both changed the same lines,** ChurchKit doesn't bring anything in, and tells you which file it is. Set your change
  aside, run `churchkit pull`, and then make your change again.
- **If it gets interrupted,** the next command tells you. Run `churchkit pull` again. It restores
  your unsaved changes and finishes.

To make a full copy on a new computer that only has a token:

```sh
churchkit pull --new ../church-kit-copy
```

## Recordings stay on the machine

When you send in a recording, ChurchKit copies it into `work/<sermon>/`, along with the video and
captions it makes. It works from that copy, so you can move or change the
original.

ChurchKit doesn't save `work/` to GitHub, because recordings are too big. They're only on this
computer, so keep a copy of any important recording somewhere else, like your church's Google
Drive. If you lose a sermon's folder in `work/`, you still have its details, its transcript and its web page.
To finish a sermon on another computer, see
[A sermon's files on another machine](fixing-things.md#a-sermons-files-on-another-machine).

## Choosing how it gets there

| Way | What it is | Choose it when |
| --- | --- | --- |
| `git-push` | git saves your changes to GitHub. | `git push` works on the computer without asking for anything. This is usually your own computer, after you've signed in once with `gh auth login`. |
| `token` | ChurchKit sends the files to GitHub with a token that only opens this repository. | Your agent works on its own, or it keeps its keys in secure storage, where git can't use them. |
| `built-in` | Your agent uses its own connection to GitHub. | That connection can save every changed file, including pictures and deleted files. Many can't. |

Write down the one you chose, and test it. The check doesn't change anything.

```toml
# config/github.toml
way = "git-push"
```

```sh
churchkit provider github --check
```

If it passes, confirm it under `[setup]` in the same file: `can_push = true` for `git-push`, or
`can_send = true` for the others.

<a id="with-a-token"></a>
### With a token

Make a fine-grained token that only opens your church's own repository, with **Contents: Read and write**.
[GitHub](providers/github.md) explains every field. Then keep it in one of two places:

- **On the computer,** as `GITHUB_TOKEN` in the file `.env` at the top of the folder (git
  ignores that file), or in the computer's environment.
- **In your agent's secure storage.** Write the name it
  has there:

  ```toml
  # config/github.toml
  way = "token"
  credential = "custom.github-sermons"
  ```

If a computer has its own `GITHUB_TOKEN`, it uses that one, no matter what `credential` says. That way, your own
computer and your church's agent can both save with the same settings. Never save a token in the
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

`providers/github/built-in.md` has the agent test whether its connection can handle a picture,
a deleted file, a renamed file and a few hundred files at once. If it can't do all of them, use
`token` instead.

## When it does not go

| What it says | What to do |
| --- | --- |
| GitHub has changes this folder does not | `churchkit pull`, then save again. |
| Somebody else saved at the same moment | The same. |
| Both changed the same lines | It tells you which file. Your version is still here. Decide what the lines should say, then save again. |
| Anyone can read the repository | Make it private. The message tells you how. `churchkit save --still-public "..."` saves once anyway. If there are orders of service, songs, work files or notes in it, it saves nothing and lists them, unless you give the flag twice. |
| `churchkit check` finds an error | Fix what it lists. |
| A change saved here with git holds a file that is not in `paths` | It tells you which file. If it should be saved, add it to `paths`. |
| The repository there has nothing in common with this folder | Your church's repository was renamed, and the website now has its old name. The message tells you how to point this folder at the right one. |
| This change has a file of `.github/workflows/` in it | Your token isn't allowed to change workflows. It can save everything else. [GitHub](providers/github.md#a-change-to-a-workflow) has the two ways. |
| GitHub did not take the token | It has expired, or it's for a different repository. Make a new one with the steps in `agent/setup.md`. |

If saving fails during a flow, your agent gets a job to fix it. If you've set up a second way to save, it uses
that one
([Providers and ways in](providers-and-ways-in.md#when-a-way-in-fails)). ChurchKit doesn't mark a sermon as
saved until it really is.

## Settings

`churchkit provider github` lists them all: `paths`, `repository`, `branch`, `credential`,
`look_for_updates`, `hold`. The note saved by a flow's step is `message` in `config/save.toml`.

To save somewhere other than GitHub, build a provider for it that offers
`repository.send` and `repository.fetch` ([Build your own](custom.md#a-provider)), and name it as
`provider` in `config/save.toml`.
