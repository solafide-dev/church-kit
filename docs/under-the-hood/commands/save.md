# `churchkit save`

Sends what changed in the church's folder to its private repository, as one saved change, outside any flow.

<!-- church: outside, git -->
<!-- hidden:
churchkit flows write
churchkit save "The flow's page"
written
-->
```console
$ echo "The projector is in the vestry." > agent/hurdles.md
$ churchkit save "Where the projector is"
pushed
Saved. GitHub now makes the website, if what was saved shows on it, and it is live some minutes later. `churchkit show SERMON` says when.
$ git log --format=%s -1 origin/main
Where the projector is
$ churchkit save "Again"
nothing has changed since the last push
$ written
+ agent/hurdles.md
```

| Option | What it does |
| --- | --- |
| `MESSAGE` | the note kept with the change. Without one: exit 2 |
| `--still-public` | save this once although anyone can read the repository |
| the same, twice | also where there is more in it than sermons |

## What it reads and writes

It reads every file that `churchkit check` reads. It sends the folders and files in `paths` of `config/github.toml`, and nothing else: `data`, `flows`, `config`, `resources`, `agent`,
`design`, `branding`, `custom`, `.github/workflows` and `church.toml`. `work/`, `dist/` and `.env` stay on the machine by `.gitignore`. It writes git's own files here, a commit in the
repository, and for each sermon that waits at a step that only saves, that the step is done (`data/progress/`, or the sermon's history).

## Step by step

`cli.cmd_save`:

```mermaid
flowchart TD
  A[churchkit save] --> B{way in<br>set up?}
  B -- no --> X[exit 1]
  B -- yes --> C{check finds<br>an error?}
  C -- yes --> X
  C -- no --> D{is it private?}
  D -- "no" --> X
  D -- "yes, or<br>cannot be told" --> E[steps that only<br>save: marked done]
  E --> F[send]
  F -- fails --> G[marks taken back,<br>exit 1]
  F -- goes --> H[says what follows]
```

1. `providers.lacking` looks at the set-up of the way in.
2. `check.before_sending` runs the whole of `churchkit check`. One error stops the save.
3. `private.make_sure` asks whether anyone can read the repository. See [what is private and what is public](../private-and-public.md).
4. `runner.only_here` names recordings that a later step needs and that are on this machine alone.
5. `runner.saved_with_the_rest` marks each `save` step that is ready as done, **before** anything is sent, so that what is sent says so already.
6. The way in sends (`send` in `providers/github/provider.py`, or `git_push_repository_send`). When that raises, step 5 is undone.
7. `making.the_website_is_made` prints a line about the website.

How each way sends stands under [saving and GitHub's own runs](../saving.md).

## When it refuses

An error in the check:

```console
$ echo "Write to joan.smith@gracechapel.example" >> agent/hurdles.md
$ churchkit save "Notes"
Nothing was sent: `churchkit check` finds an error, and the website would not be published with it:
  agent/hurdles.md: line 2 has an email address. This folder is saved to the church's repository, and stays in its history. Take it out and describe it in words ("the church mailbox", "the upload folder").
Put it right, run `churchkit check` until it reports 0 errors, and save again.
[exit 1]
```

**The check looks for keys and addresses in six folders only:** `agent`, `config`, `custom`, `design`, `flows` and `resources` (`check.PUBLIC_FOLDERS`). The same line in `data/`, `branding/` or `church.toml` is
saved without a word:

```console
$ printf 'Notes for John 10.\n' > agent/hurdles.md
$ mkdir -p branding && echo "Write to joan.smith@gracechapel.example" > branding/note.txt
$ churchkit set 2026-12-20-the-vine summary "Write to joan.smith@gracechapel.example."
2026-12-20-the-vine: summary set
$ churchkit save "A summary"
pushed
Saved. GitHub now makes the website, if what was saved shows on it, and it is live some minutes later. `churchkit show SERMON` says when.
```

That summary is also on the public website from the next build on.

A repository that has changes this folder does not, in the same lines: see [churchkit pull](pull.md). With `git-push` what you saved is by then a commit in this folder, and goes with the next save. With `token` nothing was committed.

| What happened | Exit |
| --- | --- |
| Sent, or nothing had changed | 0 |
| The way in is instructions: the job was printed, and **nothing was sent** | 0 |
| Anything that stopped it | 1 |
| No message | 2 |

## The line about the website

`making.the_website_is_made` looks at two settings: that `url` is not the starter's, and `made_by`. It does not look whether the website has a repository that GitHub could send it to. This church has none, and GitHub's run
would do nothing (`for_github.decide`), and still the save says:

```console
$ echo "One more line." >> agent/hurdles.md
$ churchkit save "One more line"
pushed
Saved. GitHub now makes the website, if what was saved shows on it, and it is live some minutes later. `churchkit show SERMON` says when.
$ PRIVATE=true python3 kit/for_github.py
The website has no repository of its own yet, and GitHub serves none from a private one. Run `churchkit setup website` in the church's folder.
```

It says it after every save, also one of a note that no website shows ("if what was saved shows on it").

## Twice, and broken off

Twice is safe: with nothing changed nothing is sent. When the kit is killed between step 5 and the end of step 6, the mark stays. The sermon's flow is then finished by its record, `churchkit next` names nothing, and nothing was sent.
Here the program is killed by the machine while it saves:

<!-- church: outside, git -->
<!-- hidden:
mkdir -p work/2026-12-27-the-good-shepherd custom/providers/hut
printf x > work/2026-12-27-the-good-shepherd/recording.mp3
churchkit flows write
printf 'name = "hut"\ntitle = "The Hut"\nabout = "Dies."\n[services.repository]\ntitle = "Repository"\nabout = "A made-up one."\n[services.repository.actions.send]\nabout = "Send."\n[[ways]]\nname = "wire"\nkind = "program"\nabout = "By wire."\n' > custom/providers/hut/provider.toml
printf 'import os\n\n\ndef wire_repository_send(settings, **what):\n    os._exit(9)\n' > custom/providers/hut/provider.py
printf 'provider = "custom-hut"\n' > config/save.toml
churchkit pass 2026-12-27-the-good-shepherd approve --by "the pastor"
churchkit do 2026-12-27-the-good-shepherd hall
-->
```console
$ churchkit save "The sermon"
[exit 9]
$ churchkit next
Nothing is waiting: every sermon on a flow has finished it.
$ git status --short data | head -3
 D data/progress/sermon/2026-12-27-the-good-shepherd.json
 M data/sermons/2026-12-27-the-good-shepherd.json
```

The next save of any kind sends it.

## For an agent

- **Reach for it** after you changed anything that is no step of a flow: a setting, a flow, a note, a person's correction. In a flow, a step with the tool `save` does the same, and `churchkit go` runs it.
- **Afterwards you know** that GitHub has it, when it says `pushed` or `sent`. "nothing has changed since the last push" means that nothing in `paths` changed: a file elsewhere is not spoken of.
- **It leaves you** with a claim about the website that you have to check: `churchkit show SERMON` asks the website itself. When the way in fails, this command prints the failure and ends. The job with a repair and a fallback is written only
  when a **step** saves.

## Who makes sure

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| No save with an error in the check (`check.before_sending`) | To save at all: nothing reminds it of a folder with unsaved changes | Keys and addresses in `data/`, `branding/` and `church.toml` |
| No save to a repository that GitHub shows to anyone, but with `--still-public` (`private.make_sure`) | To look at GitHub's page when nobody could be asked (a note) | Whether the message says what changed |
| With people written down, no save where it cannot be told (`people.why_not_saved`) | With the way `built-in`: everything, the privacy included in part | That a save that was killed had arrived |
| What the church did not name in `paths` is not sent with it (`only_what_is_named` in `providers/github/provider.py`) | | |
