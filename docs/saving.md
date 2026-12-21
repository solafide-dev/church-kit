# Saving the church's work

Everything the kit keeps for a church is in files: the sermons, the flows, the
settings, the agent's notes. Saving means sending what has changed to the church's
repository. For a repository on GitHub that also rebuilds the website
([Putting it online](../products/sermon-index/docs/online.md)).

The tool is `send`, and it is the last step of a flow:

```toml
[steps.publish]
tool = "send"
after = ["youtube", "spotify"]
```

It sends the sermon data, flows, settings, resources, branding, the agent's notes and
everything in `custom/`, as one saved change. Before it sends anything it runs the whole
of `uv run kit check`, and sends nothing while that finds an error: something private
written where the public can read it (the repository is public), or a settings file
that is not valid TOML, which the website's run would stop on once it had arrived. It
says what to put right. Recordings are never sent.

### Recordings stay on the machine

A recording the kit takes in (`take-in --file`, `hand-over --file`, a folder of old
recordings with `import-archive`) is copied into `work/<sermon>/`, the sermon's working
folder. From then on that copy is the church's:
moving, changing or remaking the original does not change a recording the kit has
already transcribed or made a video from. Everything the kit makes from it (the levelled
sound, the video, the subtitles) is kept in the same folder.

`work/` is left out of git (the starter's `.gitignore` names it), so recordings are
never in the repository and never make it large. That also means they are kept only on
this machine. A recording that matters after it is posted should be kept somewhere of
the church's own as well, such as its shared drive. A sermon whose working folder is
gone still has its record, transcript and picture in `data/`, and is still on the
website; only the steps that need the recording would have to be given it again.

Outside a flow, after changing a flow, a setting or the agent's notes, the same
saving is one command:

```sh
uv run kit save "Choose email for approvals"
```

How it gets there is the `github` provider's
([Providers and ways in](providers-and-ways-in.md)). There are three ways in.

| Way | What it is | Choose it when |
| --- | --- | --- |
| `git-push` | git commits what changed and pushes it. | `git push` works on the machine: a person's own computer, or a machine that has been given the church's token for git. |
| `token` | The changed files go to GitHub's own web address with a token: text, pictures, removals and renames, as one saved change. | git cannot be given the token, such as an agent that keeps it in a secure store of its own. |
| `built-in` | The agent sends the files through its own product's connection to GitHub. | The connection can send every changed file, pictures and removals included. Many cannot. |

Write the one the church chose in `config/github.toml`, and try it:

```toml
# config/github.toml
way = "git-push"
```

```sh
uv run kit provider github --check
```

The check changes nothing. When it passes, write `can_push = true` (or
`can_send = true` for the other two ways) under `[setup]` in the same file.

## With `git push`

On a person's own computer, sign in once with `gh auth login`, or however you already
push to GitHub. On an agent's machine, give git the church's token
([Start here](start.md), stage 3, says how the token is made). The check asks GitHub
whether a push would be accepted, and pushes nothing.

When it sends, `send` commits what changed, brings in anything someone else has saved
since, and pushes.

## With a token

The token is a fine-grained one, for the church's repository alone, with **Contents:
Read and write** ([Start here](start.md), stage 3). git must still be installed; it
is used only on the machine itself, to see what has changed.

Where the token is kept decides one setting:

- **In the machine's environment,** as `GITHUB_TOKEN`, or in `.env` at the top of the
  folder, which git ignores. Nothing to set. Never write the token in the repository.
- **In an agent's secure store** that puts the token on a request itself: write the name the token has in the store.

  ```toml
  # config/github.toml
  way = "token"
  credential = "custom.github-sermons"
  ```

The church's settings are the same on every machine, and a key is the machine's. A
machine that has `GITHUB_TOKEN` (in `.env` or its environment) uses it, whatever
`credential` says, so the church's agent and a person's computer can both save without
either changing `config/github.toml`. A machine with neither stops and says to put the
token in its `.env`, leaving the church's settings as they are.

The check needs the token: run it before the token is in place and it stops with
"There is no token", having read nothing. When it works it prints:

```
token (the way chosen):
  repository: grace-chapel/sermons (public)
  can write: yes
  branch: main at 4f2a9c1
  waiting: 3 file(s) to send, 0 to remove
```

When it sends, `send` refuses if GitHub has a change this folder does not, and says to
run `git pull` first. When this folder has saved changes GitHub does not (the merge
`uv run kit update` makes), they go with it, in the same commit, with the kit's history
([Updating](updating.md)). Afterwards it brings the folder level with what it sent, so
`git status` shows nothing waiting.

## With the agent's own connection

The provider's instructions for this way (`providers/github/built-in.md`) tell the
agent to find out first what its connection does with a picture, a removed file, a
renamed file and a few hundred files at once. A connection that cannot send any one of
those is the wrong way in, and the agent says so and sets up `token`.

## When it fails

`send` works like any tool that goes through a provider: if the way the church chose
fails, the agent is given what failed, the steps to repair it, and the next way in
`fallback` ([Providers and ways in](providers-and-ways-in.md#when-a-way-in-fails)).
The sermons are not marked as saved until they are.

## Settings

`uv run kit provider github` lists them: `paths` (what is sent), `repository`,
`branch` and `credential`. The note saved with each change is the tool's own setting,
`message`, in `config/send.toml`.

A repository kept somewhere other than GitHub needs a provider that offers
`repository.send` ([Make your own](custom.md#a-provider)); name it in
`config/send.toml` as `provider`. The website's own publishing is set up for GitHub.
