# What is private and what is public

Where each kind of thing is kept, who can read it there, and which looks are made before something leaves the machine.

## Where things are

| What | Where | Who can read it |
| --- | --- | --- |
| Recordings, videos, jobs, answers | `work/` | whoever uses the machine |
| Keys | `.env`, the environment, an agent's store, GitHub's secrets | the same |
| Sermons, services, songs, clips, people, notes, settings, flows | the church's repository | those the church lets in |
| Titles, dates, preachers, passages, summaries, topics, whole transcripts, pictures | the website and its repository | anyone |
| Posts | the place | as the place has it |

`contracts.kept` says of each type of record whether it is kept in the repository or on the machine alone. `config/data.toml` can change it: `person = "machine"` under `[kept]`.

```mermaid
flowchart TD
  M[machine: work/, .env] -- "save: paths only" --> R[church's own<br>repository]
  R -- "is_public, and<br>the pieces a page shows" --> W[website:<br>anyone]
  M -- post --> P[places: anyone]
  R -. "check looks in<br>six folders" .- R
```

## Is the repository private?

Before a save, and before a person is written down, the kit asks. `is_private` in `providers/github/provider.py` asks GitHub by the token, or, with `git-push`, asks as a stranger would and takes "404" for private.

| Answer | Sermons only | Also services, songs, notes | People written down |
| --- | --- | --- | --- |
| Private | saved | saved | saved |
| Anyone can read it | stops; `--still-public` | stops; `--still-public` twice | stops, whatever is typed |
| Nobody can say | **saved**, with a note | **saved**, with a note | stops, unless `config/data.toml` says where people are kept |

This church's repository is a folder on this machine, so nobody can say:

<!-- church: outside, git -->
```console
$ sed -i '1a repository = "grace-chapel/church-kit"' config/github.toml
$ echo "A note." > agent/hurdles.md
$ churchkit save "A note"
note: git saves to /home/you/github.git, which is not on GitHub, so nobody looked whether others can read it
note: GitHub could not be asked whether grace-chapel/church-kit is private, so nobody looked. Its page says so beside its name: https://github.com/grace-chapel/church-kit
note: git saves to /home/you/github.git, which is not on GitHub, so nobody looked whether others can read it
pushed
Saved. GitHub now makes the website, if what was saved shows on it, and it is live some minutes later. `churchkit show SERMON` says when.
```

A provider of the church's own that has no function `is_private` is saved to without a question, but where people are written down.

Data in the format from before 0.8 is let through by `private.make_sure`. `churchkit save` does not get that far then: `cli.main` stops every command but a few until the data is moved.

## What is looked for in the files

`check.check_private` reads each text file in `agent`, `config`, `custom`, `design`, `flows` and `resources`, line by line, for five things (`check.PRIVATE`): forms of keys, a value behind a word such as "password", an email address, a phone number, and a link to a private file. Each is an error, so nothing is saved.

**It does not read `data/`.** That is where the text is that becomes public:

```console
$ churchkit set 2026-12-20-the-vine summary "Ring Joan on 555-555-0123, or write to joan.smith@gracechapel.example."
2026-12-20-the-vine: summary set
$ churchkit check | tail -1
checked 2 sermons (1 on the website), 2 transcripts, 1 flows, 48 tools: 0 errors, 3 warnings
$ churchkit make website --quick
built 1 sermon pages (1 with transcripts) -> /home/you/church/dist
$ grep -c "joan.smith@gracechapel.example" dist/sermon/2026-12-20-the-vine/index.html
3
```

It leaves out pictures and `.svg` files, and names. A person's name in a note is no error anywhere.

## What stays once it was there

A saved change stays in the repository's history, also after the line is taken out. The kit has no command that takes something out of the history. The website has no history: each sending replaces it whole.

A repository that turns private takes its GitHub Pages down with it, by GitHub's own rule. That is why the website has one of its own (`churchkit setup website`).

## Who makes sure

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| No save to a repository that GitHub shows to anyone (`private.make_sure`) | To look itself when GitHub could not be asked | Whether it did |
| Where people are written down, no save while that is not known (`people.why_not_saved`) | To leave addresses out of what it writes | Addresses, numbers and names in `data/`, and so on the website |
| Notes on who gave what, and the history, stay off the pages (`load` in `tools/make-website/build.py`) | Not to put a prayer request in a summary | What was said in the service around the sermon |
| Services, songs and people are on no page (the website reads sermons) | | Who has been let into the repository |
