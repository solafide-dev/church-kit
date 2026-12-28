# What an update replaces

Whose each file in a church's folder is, by the code that decides it, and what happens to a file that both have changed.

<!-- church: small, git -->
<!-- hidden:
sh $GIVEN/newer-kit.sh
git add -A
git commit -qm "Where the kit comes from"
-->

A church's folder holds the kit and the church's work side by side, in one repository. `update.whose` says of each path whose it is, by its name alone:

| Path | Whose |
| --- | --- |
| `church.toml` | Church |
| `config/`, `data/`, `resources/`, `design/`, `branding/`, `custom/`, `agent/` | Church |
| ... but the `README.md` directly in each of them | Kit |
| `flows/` | Church |
| ... but `flows/README.md` | Church: `churchkit flows write` makes it |
| ... but `flows/examples/` | Kit |
| `.github/workflows/` | Church |
| ... but `.github/workflows/site.yml` | Kit |
| Everything else, also a file the kit has never had | Kit |

```mermaid
flowchart TD
  A[A path in the<br/>merged tree] --> B{Whose?}
  B -->|church's| C[As the church<br/>had it]
  B -->|kit's| D{Same lines<br/>changed by both?}
  D -->|yes| E[As the kit has it,<br/>and named]
  D -->|no| F[Both changes<br/>stay, unsaid]
```

## The rule, case by case

What `update.lay_over` does with a file. "Changed" is against the commit of the kit the church had.

| Whose | The church | The kit | Afterwards | Said |
| --- | --- | --- | --- | --- |
| Kit | Did not touch it | Changed it | The kit's | No |
| Kit | Changed other lines | Changed it | Both | No |
| Kit | Changed the same lines | Changed it | The kit's | Yes |
| Kit | Removed it | Changed it | The kit's: it is back | Yes |
| Kit | Changed it | Did not touch it | The church's | No |
| Kit | Added a file | Does not have it | It stays | No |
| Church | Did not touch it | Changed it | The kit's, but not in `data/` | No |
| Church | Changed or removed it | Changed it | The church's | Yes |

The seventh row is a file of the starter's that a church never touched, such as `design/design.toml` in a church that never opened it. It is "the church's" by name, and an update still brings the kit's newer copy.

## Run

The church changes a guide of the kit's, one line that the kit changes too, and adds a file to a folder of the kit's:

```console
$ sed -i '1s/.*/# Settings, as we say it/' docs/settings.md
$ sed -i '1s/.*/# Ours/' AGENTS.md
$ echo "Ours." > docs/ours.md
$ git add -A
$ git commit -qm "Changes in the kit's files"
$ churchkit update | sed -n '2,/^$/p'
this folder now has ChurchKit 0.12.1; it had 0.12.0
  AGENTS.md (kit's): both had changed the same place in it, and it is now as the kit has it. As it was here: git show fcde812:AGENTS.md

$ head -1 docs/settings.md AGENTS.md docs/ours.md
==> docs/settings.md <==
# Settings, as we say it

==> AGENTS.md <==
# AGENTS.md, as the newer version has it

==> docs/ours.md <==
Ours.
$ tail -1 design/design.toml
# One line more.
```

The last line is from the newer kit, in a file the church had never touched. `docs/settings.md` keeps the church's line. Neither is said. What a church changed in the kit's files is listed by git, against the commit in `agent/kit.json`:

```console
$ git diff --stat $(sed -n 's/.*"commit": "\(.*\)"/\1/p' agent/kit.json) -- kit tools providers contracts checks docs
 docs/ours.md     | 1 +
 docs/settings.md | 2 +-
 2 files changed, 2 insertions(+), 1 deletion(-)
```

Nothing is lost by it: what was there before the update is in the commit before it, and the output names it for each file that was settled.

## What a church may change

By the code, everything: no file is locked, and `churchkit save` sends it. The rule that the kit's folders are not to be edited is a sentence in `docs/for-the-agent.md`. What stands behind it is this page: such a change is dropped by the first update that touches the same lines, or stays on
beside code that was written without it.

What an update never touches, and what the kit offers for it:

| To change | Goes in |
| --- | --- |
| What a tool does | `config/TOOL.toml` |
| What the agent is asked in a job | `config/TOOL.prompt.md` |
| The way in to a system | `config/PROVIDER.toml`, `resources/PROVIDER/notes.md` |
| The order of the work | `flows/NAME.toml` |
| How things look | `design/` |
| Something the kit does not have | `custom/` |

## What is not saved with a change in the kit's folders

`churchkit save` sends the folders in `paths` of `config/github.toml`, which has none of the kit's in it. A change there that was only written, and not committed with git, stays on this machine. `churchkit update` refuses to begin while it is there, in a file git tracks.
[What an agent writes down](what-an-agent-writes-down.md) shows it for a skill.

## Who makes sure of what

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| A church's file that it changed is as it was (`update.lay_over`) | Not to edit the kit's folders (`docs/for-the-agent.md`) | That it did not |
| Nothing in `data/` comes from an update (`update.lay_over`) | To look at each file that is named | A kit file in which both changes stay: it is not named, and may no longer fit |
| Where both changed the same lines, it is said, with the command that shows the older text (`update.update`) | To move a change of its own to `config/` or `custom/` | |
