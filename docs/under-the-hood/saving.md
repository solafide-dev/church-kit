# Saving, and GitHub's own runs

How the church's folder and its private repository are kept level, by three ways in, and what GitHub does by itself afterwards.

## What is saved

`paths` in `config/github.toml`: folders and files, by default `data`, `flows`, `config`, `resources`, `agent`, `design`, `branding`, `custom`, `.github/workflows` and `church.toml`. The kit's own folders are not among them. They change by `churchkit update`, which makes a commit, and that commit goes with the next save.

`work/`, `dist/`, `.env` and sound files are left out by `.gitignore`. So **a recording is on one machine only**, and no save helps against its loss.

## Two programs and a text

| | `git-push` | `token` | `built-in` |
| --- | --- | --- | --- |
| Done by | git | the kit, by GitHub's web address | the agent |
| Commit is made | here, and then pushed | at GitHub, and then taken in here | as the agent does it |
| Somebody else saved meanwhile | taken in first, then pushed | stops: `churchkit pull` first | the agent is asked to look |
| When it fails halfway | a commit waits here | nothing changed at GitHub's branch | unknown |

```mermaid
flowchart TD
  subgraph token
  T1[ask where the<br>branch is] --> T2[send files as<br>a new tree]
  T2 --> T3[read it back,<br>compare names]
  T3 --> T4[commit]
  T4 --> T5[move the branch]
  T5 --> T6[bring this<br>folder level]
  end
  subgraph git-push
  P1[fetch] --> P2[add, commit]
  P2 --> P3{others saved?}
  P3 -- yes --> P4[rebase or merge]
  P3 -- no --> P5[push]
  P4 --> P5
  end
```

By the token the branch moves last. Killed before that, GitHub has some files nobody can find, and the branch is as it was. Killed after it, this folder thinks it is behind, and `churchkit pull` makes it level.

**The text for `built-in` has a mistake in it.** It tells the agent to run `git status` on the paths, and the kit fills them in with commas between. Git then looks for folders whose names end in a comma, finds none, and prints nothing: as if there were nothing to save.

<!-- church: outside, git -->
```console
$ sed -i 's/git-push/built-in/' config/github.toml
$ echo "Something new." > agent/hurdles.md
$ churchkit save "A note" | grep "git status --porcelain"
1. Run `git status --porcelain -- data, flows, config, resources, agent, design, branding, custom, .github/workflows, church.toml` to see what has changed. Those files, and
$ git status --porcelain -- data, flows, config, agent,
$ git status --porcelain -- data flows config agent
 M config/github.toml
?? agent/hurdles.md
```

## Saving as a step

The tool `save` works on many sermons at once: `churchkit go` runs it once for all that are ready. `run_all` in `tools/save/tool.py` does what [churchkit save](commands/save.md) does, with two differences. The note is made of the sermon's title. And when the way in fails, the agent gets a job with a repair and the
fallbacks.

The step is marked as done **before** it is sent, so that the repository says so too (`runner.Job.mark_done`). A failure takes that back (`runner.Job.unmark`). A kill does not ([churchkit save](commands/save.md), "Twice, and broken off").

## Before every save

1. The whole of `churchkit check` (`check.before_sending`).
2. Whether the repository is private (`private.make_sure`): [what is private and what is public](private-and-public.md).
3. Whether git would push to the same repository that was asked about (`saves_where_it_was_asked`).
4. Whether a commit that waits here holds a file outside `paths` that is not the kit's (`only_what_is_named`).

## What GitHub does then

One workflow comes with the kit: `.github/workflows/site.yml`, "Make the website and send it". It begins for changes in `data/sermons`, `data/transcripts`, `data/pictures`, the files right in `data/`, `design`, `branding`, `custom`, the flows, some settings and the kit's own code. A save of `agent/`, of a service or of a song
begins nothing.

It has the right to read the repository, and two keys as secrets. It cannot write to the church's repository. It does no step of a flow, transcribes nothing, and wakes no agent. [The sermon website](website.md) says what it does.

A change to a file in `.github/workflows/` needs a token with one right more. GitHub refuses it otherwise, and `_workflows_too` in `providers/github/provider.py` says what to do.

## Who makes sure

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| Nothing of somebody else's is written over (a rebase, a merge, or a stop) | To save after its work, and to pull before it | How long a folder has not been saved |
| What arrived by the token is what was sent (the names are compared) | With `built-in`: which files to send, and that all arrived | Whether GitHub's run went well |
| A push goes to the repository that was asked about (`saves_where_it_was_asked`) | To copy `work/` where another machine is to go on | Recordings that are nowhere else |
