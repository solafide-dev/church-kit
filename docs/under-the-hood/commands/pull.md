# `churchkit pull`

Brings in what somebody else, or another machine, saved to the church's repository, and keeps what was changed here and not saved.

<!-- church: outside, git -->
<!-- hidden:
git clone -q ../github.git ../other
cd ../other && echo "The key is with the sexton." > agent/keys.md && git add -A && git commit -qm "Where the key is" && git push -q
churchkit flows write
-->
```console
$ echo "Not saved yet." > agent/mine.md
$ churchkit pull | sed -E 's/\b[0-9a-f]{7}\b/(commit)/g'
brought in 1 changed file(s): this folder is now at (commit), with what was not saved kept
$ cat agent/keys.md agent/mine.md
The key is with the sexton.
Not saved yet.
$ churchkit pull
this folder already has everything that is saved
```

| Option | What it does |
| --- | --- |
| (none) | brings this folder level with the repository |
| `--new FOLDER` | makes a fresh copy in an empty or a new folder, by GitHub's web address and the token |
| `--repository OWNER/NAME` | with `--new`: which one |
| `--credential NAME` | with `--new`: the token's name in an agent's own secure store |
| `--history` | with `--new`: every saved change, and not only the newest |

## What it reads and writes

It writes the files that came, and git's own. While it works, what is not saved stands in `git stash list`, with a note in `work/_kit/not-saved.json` (`unsaved.keep`). Both are gone when it ends (`unsaved.let_go`). It sends nothing.

## Step by step

`cli.cmd_pull` finds the provider of the tool `save`, and the way in. For a program it calls `git_push_repository_fetch` or `token_repository_fetch` in `providers/github/provider.py`. Both end in `take_in` in `providers/github/reading.py`:

```mermaid
flowchart TD
  A[fetch] --> B{same church?}
  B -- no --> X[stop]
  B -- yes --> C[put back what an<br>earlier pull left]
  C --> D{new file here<br>and there,<br>different?}
  D -- yes --> X
  D -- no --> E[put unsaved<br>changes by]
  E --> F[take in, or<br>put together]
  F -- clash --> G[all as before,<br>stop]
  F -- fine --> H[unsaved changes<br>back on top]
  H -- clash --> G
  H -- fine --> I[done]
```

- **"Same church"** means that the two have a common beginning (`one_church`). A website's repository that took the church's old name has none.
- **Put together** is a rebase, and where that fails a merge (`_together`).
- It holds the lock `the folder`, so that two pulls wait for each other.
- By the token it reads each commit, folder and file through GitHub's web address, and refuses one whose name in git comes out different (`keep_commit`).

## When it refuses

The same line was changed here and there:

<!-- hidden:
cd ../other && echo "The key is with the pastor." > agent/keys.md && git commit -qam "The key" && git push -q
-->
```console
$ echo "The key is lost." > agent/keys.md
$ churchkit pull
Nothing was brought in: these files were changed here, and not saved, in the same places as on GitHub: agent/keys.md. This folder is as it was. Put your change to each aside, run `churchkit pull`, and make it again on what came.
[exit 1]
$ cat agent/keys.md
The key is lost.
```

A save in the same state makes a commit here, does not send it, names `git merge` as the way out, and ends with 1 (`sed` hides that here, and the commits' names):

```console
$ churchkit save "The key" 2>&1 | sed -E 's/\b[0-9a-f]{7}\b/(commit)/g'
Nothing was brought in: what was saved here and what was saved on GitHub change the same lines of agent/keys.md. This folder is as it was. The change on GitHub is (commit); `git merge (commit)` shows each place, to be settled by hand.
Auto-merging agent/keys.md
CONFLICT (content): Merge conflict in agent/keys.md
Automatic merge failed; fix conflicts and then commit the result.
Nothing was sent. What you saved is kept in this folder, and goes with the next `churchkit save` once that is settled.
$ git status -sb | head -1
## main...origin/main [ahead 1, behind 1]
```

From there `churchkit pull` and `churchkit save` say the same until somebody settles the lines with git. **No command of the kit does that.**

A misspelled way ends in a crash, where `churchkit save` stops with the name of the mistake:

```console
$ sed -i 's/git-push/gitpush/' config/github.toml
$ churchkit pull
ChurchKit itself broke here (AttributeError in kit/cli.py, cmd_pull). It is not you, and not the church's data, so there is nothing to look for in the files.
The church has not been asked yet whether you may report such things. Ask once: churchkit report ask. After a yes: churchkit report fault
Then go on with what you were asked. Say in a sentence what does not work just now, and don't make up what the command would have said.
[exit 1]
$ churchkit save "x"
Nothing was sent: `churchkit check` finds an error, and the website would not be published with it:
  config/github.toml: 'way' is 'gitpush'. GitHub's ways in: git-push, token, built-in.
Put it right, run `churchkit check` until it reports 0 errors, and save again.
[exit 1]
```

## Broken off

When it is killed between putting the changes by and bringing them back, they are not in the files. Every command says so first, and none of them stops for it. The next pull puts them back (`_put_back`).
What follows is that state, made by hand with the kit's own function:

<!-- church: outside, git -->
<!-- hidden:
churchkit flows write
echo "One." > agent/hurdles.md
churchkit save "One"
echo "Two, and not saved." > agent/hurdles.md
python3 -c "from kit import unsaved; import subprocess; unsaved.keep(subprocess.run(['git', 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip())"
git reset -q --hard HEAD
-->
```console
$ churchkit pieces 2>&1 | head -1
`churchkit pull` was stopped half way here, and what was not saved then is not in the files now. It is safe in git (stash@{0} in `git stash list`). Run `churchkit pull` before anything else: it puts it back.
$ cat agent/hurdles.md
One.
$ churchkit pull
put back what was not saved when a pull was stopped half way
this folder already has everything that is saved
$ cat agent/hurdles.md
Two, and not saved.
```

Only files that git knows are put by. A file that is new here stays where it is all the while.

## A fresh copy

`copy` in `providers/github/provider.py` fetches the branch by the token. A folder with something in it is refused. Recordings, `work/` and `.env` are not in the repository, and the command says so. It needs GitHub, so it is not run here.

```console
$ churchkit pull --new agent
/home/you/church/agent is there already, and has something in it. Name a new folder. Nothing was changed.
[exit 1]
$ churchkit pull --repository grace-chapel/church-kit
--repository, --credential and --history are for a fresh copy: churchkit pull --new FOLDER
[exit 1]
```

## For an agent

- **Reach for it** at the start of a session, and whenever a save says that GitHub has changes this folder does not. Not for a new version of the kit: that is `churchkit update`.
- **Afterwards you know** how many files came, and at which commit the folder is. Which files they are it does not say: `git diff --name-only ORIG_HEAD HEAD`, or `churchkit next` for what that means for the work.
- **It leaves you** alone with a clash. It names the files, and the rest is git.

Exit 0 when it is level, 1 when anything stopped it. By the way `built-in` it prints a job for the agent and ends with 0; nothing was brought in then.

## Who makes sure

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| A clash leaves the folder as it was (`_take_in` in `providers/github/reading.py`) | To pull before it works | Whether a folder is behind: no other command asks GitHub |
| What was not saved survives a pull that was killed (`unsaved.keep`) | To run `churchkit pull` when a command says that one was broken off: the others go on all the same | Whether what came changed something that this agent has just told somebody |
| What came by the token is what GitHub has, by its name in git | To settle a clash by hand | How it was settled |
