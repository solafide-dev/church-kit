# agent/

What the church's AI agent knows about doing this church's work, kept in the repository
so it is not lost. The agent writes everything here except this file.

There are two reasons it is kept here and not in the agent's memory or on its machine:

- **The church can change agents.** A new one reads this folder and carries on.
- **Someone can help.** When something goes wrong, the church, or the people who maintain
  ChurchKit, can read what was done and why.

`AGENTS.md` at the top of the repository has the rules. This file has the layout and the
formats.

## What goes here, and what does not

| Path | What it is | When it is written |
| --- | --- | --- |
| `agent/decisions.md` | Each change to how the work is done: the date, what changed, why, and who decided. | When the decision is made. |
| `agent/hurdles.md` | Every snag the agent has hit doing this church's work, and what to do instead. | The day the snag is met. |
| `agent/setup.md` | Everything outside this repository that the work depends on, and how to put each back. | At set-up, and whenever any of it changes. |
| `agent/log/` | One file for each run of the work. | During the run, as things happen. |
| `agent/reports/` | One file for each report to the people who make ChurchKit: what it was, and its address there. | By `uv run kit report`, never by hand (`docs/reports.md`). |
| `agent/kit-version` | The version of the kit the church has taken in: its changes read, and the church's flows looked over for what they could improve. | By `uv run kit version --read`, never by hand ([Updating](../docs/updating.md#after-an-update-what-changed)). |
| `agent/flows.json` | What the church said about flows that looked left over or were put away: keep or away, and who said so. | By `uv run kit flows keep`, `away` and `back`, never by hand ([Looking after your flows](../docs/looking-after-flows.md)). |
| `agent/decisions-read` | The heading of each entry of `agent/decisions.md` the church's agent has read. Every `kit` command shows the agent an entry not on it. | By `uv run kit version --read`, never by hand ([Updating](../docs/updating.md#after-an-update-what-changed)). |

Some things that an agent might expect to keep here live elsewhere, where the kit reads
them:

| What | Where it lives |
| --- | --- |
| How the work is done, step by step | `flows/<name>.toml`, and the page the kit writes beside it. |
| How a tool is set for this church (a voice for posts, a design for slides) | `config/<tool>.toml` |
| How the church gets in to an outside system: the way chosen, and any fallback | `config/<provider>.toml` (`docs/providers-and-ways-in.md`) |
| What the agent has learned about getting in to an outside system: the account to be in, a button that moved, an order that works | `resources/<provider>/notes.md`. The kit gives it back with every job that uses the provider. |
| Files a tool needs (example slides, a font, a background) | `resources/<tool>/` |
| A tool the agent wrote, and anything else it built for the church (a provider, a task, a piece of sermon data, a check) | `custom/`, made as `docs/custom.md` says |
| What the agent is asked in one of the kit's jobs, when the church wants it changed | `instructions` in `config/<tool>.toml`, or `config/<tool>.prompt.md` (`docs/settings.md`) |

## What never goes in it

What is saved stays in the repository's history, also after the file is deleted. So never write here, or in `config/`,
`flows/` or `resources/`:

- a password, key, token or sign-in code;
- a link to, or the id of, a private file, folder or form: it is the way in to it;
- an email address or a phone number. The agent keeps those itself.

Describe the thing in words: "the church mailbox", "the upload folder", "the form the recording is sent through". A role
("the pastor", "the person who approves posts") says more to the next agent than a name.

`uv run kit check` reads these folders and reports the obvious cases as errors. It cannot find everything, so read what
you wrote. If a password, key or code is saved all the same, tell a person at once: it must be changed, since deleting the
file does not make it safe.

## `decisions.md`

Newest last. One entry each:

```markdown
## 2026-03-08: Post the sermon only, not the whole service

Decided by: the pastor.
Why: visitors look for the sermon, and the songs cannot be posted.
What changes: the recording is cut to the sermon before it is posted anywhere.
Changed: `flows/weekly.toml` (new steps `check-the-cut` and `cut`; `read` now has
`whole_service = true`).
```

The last line names what was changed for this decision, in the same commit: a flow, a
tool's settings, a file in `resources/`. A decision does not describe the work; the flow
does. An entry with nothing to put on that line changed nothing about the work, and does
not belong in this file. One exception: what the church was offered, and what it said, stands here
even where it said no, so that nobody offers it again.

"Decided by" is a person's role, or "the agent". When the agent decides something itself,
it says so here; it does not leave the choice to be found in a log.

Whoever works in the repository writes here: the church's agent, another agent, a person,
or the people who maintain ChurchKit when they take a version in for the church. Each
entry begins with its own `## ` heading, and every `kit` command shows the church's agent
each entry it has not yet marked as read (with `uv run kit version --read`), so that work
done by someone else is never missed. Correcting an entry's heading shows it again.

## `hurdles.md`

Things that got in the way, and the way round each. A new agent reads it before its
first run, so that nothing is discovered twice. Group it by the thing concerned (saving
to the repository, each site posted to, the recording's folder, email, the tools). For
each snag say what was tried, what happened, what works instead, and the date. Keep a
snag that has been solved, with its solution; mark it solved. When the way round is a
tool, name the tool.

```markdown
## Saving to the repository

- 2026-03-08. The built-in GitHub connection asks a person to approve every save, and
  cannot be told to stop asking. Works instead: `git push` with a token limited to this
  repository, made by the steps in `agent/setup.md`. The church's way in to GitHub is
  now `git-push` (`config/github.toml`), and the flow's `publish` step uses it. Solved.
```

## `setup.md`

The flow says how the work is done. This file says what has to exist before it can be
done at all, so that the work can be started again from nothing: by a different agent,
or by the same one after it has lost its machine, its memory or its account. The test is
this: a new agent, given this repository and one person from the church, gets a sermon
from recording to website without asking the old agent anything.

Describe everything in words, as everywhere in this folder. Name a key; never write it.

```markdown
# What this work depends on

Last checked: 2026-03-08, by doing each step below.

## The agent

Which product and plan. Which of its features the work uses (its own email address, a
schedule, a place for keys, a browser) and how each was turned on.

## Accounts

| Account | Belongs to | Used for | If the sign-in is lost |
| --- | --- | --- | --- |
| GitHub organisation | the church mailbox | the repository and the website | reset by email to the church mailbox |

## Connections and keys

One entry for each way in to a provider that needs something set up outside this
repository: a key, a token, a script's address, a connection the agent's product gives
it, a browser kept signed in. The way chosen is in `config/<provider>.toml`; this says
how it was made. The steps are the part that matters: exact enough that another agent
could follow them and have it working again in a few minutes.

### GitHub, the way `token`

- What it can do: save files to this repository, and nothing else.
- Kept: as GITHUB_TOKEN in the machine's environment (or: in the agent's own store,
  named as `credential` in `config/github.toml`).
- Ends: never.
- Checked by: `uv run kit provider github --check`.
- To make it again, with the person signed in to GitHub as the organisation's owner:
  1. Profile picture, Settings, Developer settings, Personal access tokens,
     Fine-grained tokens, Generate new token.
  2. Resource owner: the church's organisation. Repository access: only this
     repository. Permissions: Contents, read and write.
  3. Generate, and keep it as above.

### The website's key

- What it can do: put the finished pages in the website's public repository, and nothing else.
- Kept: as the secret `WEBSITE_DEPLOY_KEY` of the church's own repository. Nobody can read it again.
- To make it again: first `uv run kit pull`, in a folder with nothing unsaved, since the command also sends the website as
  that folder has it. Then `uv run kit setup website --new-key --yes`, on a machine where an owner is signed in with
  `gh auth login`.

### YouTube, the way `website`

- What it is: the agent's browser, signed in to the church's Google account.
- If the sign-in is lost: the person signs the browser in again; the password is in
  the church's own password manager.

## Programs on the agent's machine

Each program and model, the version that worked, and the command that installs it
(`uv sync --extra transcribe`, ffmpeg, and so on). `uv run kit tools` shows what each
tool still needs.

## Kept outside the repository

| What | Where | How to get it again |
| --- | --- | --- |
| Each week's recording | the church's storage, folder "Sermon recordings" | shared with the agent's account by the person who records |

## What starts the work each week

The schedule, reminder or message that begins a run, and where it is set.

## Starting again from nothing

The steps, in order, that take a new agent from this repository to a finished sermon.
```

Three things keep this true:

- **Nothing the work needs is only on the agent's machine.** Settings are in `config/`,
  files a tool uses are in `resources/`, what the agent built is in `custom/`, and anything private or
  large is in the church's storage and listed above.
- **A tool runs from a fresh copy of the repository.** If it leans on something only one
  product has, its `tool.toml` says what, and what another agent would use.
- **Accounts belong to the church, not to the agent or to one person.** Keys are not
  backed up anywhere. A key that is lost with the agent is made again from the steps
  above, which is why the steps have to be exact.

## `log/`

One file for each run, named for the date and what was done:
`2026-03-08-the-good-shepherd.md` for a sermon, `2026-03-08-old-recordings-batch-3.md`
for other work.

The sermon's own record already holds what was done, when, and who said yes (`uv run kit show SERMON`), and a remark about
one sermon goes there too (`uv run kit note`). Do not copy that out. The log holds what the record cannot.
Write each part when it happens, not at the end, so a run that stops half-way leaves a
record of how far it got.

```markdown
# 2026-03-08 The Good Shepherd

- Agent: which agent and model did the run
- Flow: `weekly`
- Started: 2026-03-08 12:40 (church's time)
- Finished: 2026-03-08 13:25
- Result: finished (or: stopped at the step `facebook`)

## Handed over

What arrived and how: the file's name, its length, the details given with it.

## Approvals

- The pause `approve`: yes from the pastor, by email, 13:05. Asked for the second
  sentence of the Facebook words to be dropped; done before posting.

## Problems

Anything that failed, was retried, or looked wrong, with the message a command printed.

## Not done

Anything left for next time, or for a person.
```

Leave a heading in place with "None." under it when there is nothing to say, so a reader
knows it was not skipped.
