# `churchkit update`

Lays a newer version of the kit over the church's folder, as one commit here, and sends nothing.

<!-- church: small, git -->
<!-- hidden:
sh $GIVEN/newer-kit.sh
git add -A
git commit -qm "Where the kit comes from"
-->

## When to reach for it

When the church wants a newer version, and for nothing else. `churchkit next` and `churchkit version` name a newer version, and neither takes it in
([version](version.md)). `churchkit pull` brings in what others saved in the church's own repository, and never a version of the kit that nobody has saved there.
Do not use `git pull` or `git merge` from the kit's repository: the two share no history.

| | |
| --- | --- |
| **Needs** | git, a church's folder that is a git repository with at least one commit, nothing unsaved in files git tracks, and a way to the kit's repository. No key, and no yes: the code asks for none. |
| **Sends** | Nothing. The commit stays here until `churchkit save`. |
| **Code** | `cli.cmd_update`, `update.update`, `update.lay_over` |

## What happens

```mermaid
flowchart TD
  A[Unsaved changes?] -->|yes| X[Stop, exit 1]
  A -->|no| B[List the tags<br/>at the source]
  B --> C[Fetch the one wanted]
  C --> D{Older than<br/>this one?}
  D -->|yes| X
  D -->|same| N[Say so, exit 0]
  D -->|newer| E[Find the kit commit<br/>this folder has]
  E --> F[Merge in a folder<br/>of its own]
  F --> G[Church's files back<br/>as they were]
  G --> H[Fast-forward<br/>this folder]
  H --> I[Link the skills]
```

1. **Unsaved changes stop it.** `update.update` runs `git status --porcelain --untracked-files=no`. Files git does not track do not count here.
2. **The version is chosen** (`update._wanted`): `--branch`, else `--to`, else `hold` in `config/github.toml`, else the highest tag of the form `v1.2.3`. Where the source has no such tag it is the branch `main`.
3. **That one ref is fetched,** and its version is read from its `pyproject.toml`. An older version is refused.
4. **The kit commit this folder has is found** (`update.base`): the one in `agent/kit.json`, if its version is the one in `pyproject.toml`. Else a commit both histories share, and
   else the commit of that version whose kit files differ least from the ones here.
5. **The merge is done in a temporary git worktree** (`update.lay_over`), never in the church's folder. Where both changed the same lines, a kit file is taken from the kit, and
   a file of the church's is put back as the church had it. [What an update replaces](../what-an-update-replaces.md) has the rule for each path.
6. **The result is one commit** on the church's history, with `agent/kit.json` in it. `git merge --ff-only` puts it in the folder. If that fails, the folder is as it was.
7. **The skills are linked again** by the kit that has just arrived, in a process of its own, where this machine is known to have a folder for them (`skills.here`).

## Options

| Option | What it does |
| --- | --- |
| `--to VERSION` | That version, with or without the `v`. It goes past `hold`: the setting is not looked at. |
| `--branch NAME` | A branch of the kit's repository, for those who work on the kit. The same version number does not stop it. |

`upstream` in `config/github.toml` names another source.

## What it prints

Something is not saved:

```console
$ echo "# a remark" >> church.toml
$ churchkit update
This folder has changes that are not saved yet. Save them first (`churchkit save "..."`), so that the update arrives by itself and nothing of the church's is mixed into it.
[exit 1]
$ git checkout -q church.toml
```

A version that is not there:

```console
$ churchkit update --to 9.9.9
fetching the kit from ../kit.git
There is no ChurchKit 9.9.9. Nothing was changed. The versions that can be taken: 0.12.1, 0.12.0.
[exit 1]
```

The newest. Here the church had changed the first line of `AGENTS.md`, and the kit changes the same line:

<!-- hidden:
sed -i '1s/.*/# Our own first line/' AGENTS.md
git commit -qam "A first line of our own"
-->

```console
$ churchkit update
fetching the kit from ../kit.git
this folder now has ChurchKit 0.12.1; it had 0.12.0
  AGENTS.md (kit's): both had changed the same place in it, and it is now as the kit has it. As it was here: git show ff8d220:AGENTS.md

What was brought in
  ChurchKit 0.12.1, tag v0.12.1, commit c4e2cd48b5ade8d3a30f8b35ac13c758fcb49b4b
  from ../kit.git
  It is one change in this folder's own history, and nothing was sent.

How to compare it with the release
  docs/updating.md, "When your agent asks whether the update is really meant": the commit that this tag has at the
  source, and whether the kit's files here are that commit's. Neither needs anything that was brought in to be run.

Where the rest is to be read
  CHANGELOG.md has what changed and what it asks of a church; `churchkit version` prints the part of it that is new here.
  docs/updating.md, "Take in a newer version", has the way from here to the save, with `churchkit migrate` in it for
  what a version keeps elsewhere now.
$ cat agent/kit.json
{
 "version": "0.12.1",
 "commit": "c4e2cd48b5ade8d3a30f8b35ac13c758fcb49b4b"
}
$ git log --format=%s
Take in ChurchKit 0.12.1
A first line of our own
Where the kit comes from
The church
$ head -1 AGENTS.md
# AGENTS.md, as the newer version has it
```

Only files that both had changed in the same place are named. A kit file of which the church changed other lines keeps those lines, and nothing says so.
`git diff --stat COMMIT -- kit tools providers contracts checks docs`, with the commit from `agent/kit.json`, lists them.

Again, with nothing new:

```console
$ churchkit update
fetching the kit from ../kit.git
this folder already has the kit's newest version, 0.12.1
```

## Run twice, or broken off

- **Twice:** the second run says that it has the version, and changes nothing.
- **Broken off** before the last step: the church's folder is as it was, and the command can be run again. The temporary worktree stays behind in the system's temporary folder and in `git worktree list`,
  and nothing takes it away.
- **Two at once:** there is no lock of the kit's. git's own lock lets one through; the other stops with exit 1 and git's message.
- **A file that git does not track in the way** of a new one, also one git is told to ignore: git refuses, the command names the file, exit 1.

```console
$ git reset -q --hard HEAD~1
$ echo mine > docs/made-up.md
$ churchkit update
fetching the kit from ../kit.git
The new version was not put in this folder, which is as it was. Something in it is in the way: error: The following untracked working tree files would be overwritten by merge:
	docs/made-up.md
Please move or remove them before you merge.
Aborting
[exit 1]
$ cat docs/made-up.md
mine
```

## Exit codes

| Code | When |
| --- | --- |
| 0 | The version was taken in, or it was here already |
| 1 | Unsaved changes, no such version, an older one, no way to the source, or something in the way. Nothing is changed |

A failure to link the skills does not change the exit code.

## Where it leaves the agent

- **It knows** the version, its commit, where it came from, and which files both had changed.
- **It is not told what to do.** The output names two guides and gives no list of commands; a comment in `cli.cmd_update` says why. What is left is a series: `churchkit version`, do what its entries ask, `churchkit migrate`,
  `churchkit flows write`, `churchkit check`, `churchkit version --read`, `churchkit save`. That series stands in `docs/updating.md` alone.
- **The next command says it louder.** Every command but `version` and `update` begins with what the new version asks ([version](version.md)).
- **An update is laid by the kit that is there before it.** What a new version mends in `kit/update.py` helps from the update after it.

## Who makes sure of what

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| Nothing unsaved is mixed in (`update.update`) | To tell the church what is new before changing how anything works (`docs/updating.md`) | That anybody at the church wanted the update |
| The church's folder changes whole or not at all (`git merge --ff-only`) | To compare what came with the release (`docs/updating.md`) | That the commit at the source is one its makers released: the tag is believed, and no signature is looked at |
| Files of the church's are put back as they were (`update.lay_over`) | To run `churchkit migrate`, `churchkit check` and `churchkit save` | That the merged kit works: nothing is run or tested before the folder is changed |
| A version never goes backward (`update.update`) | To see to files that are named as settled | That a church's own change in a kit file still fits the lines around it |

## Goes with

[version](version.md), [skills](skills.md), [Taking in a version](../taking-in-a-version.md), [What an update replaces](../what-an-update-replaces.md).
