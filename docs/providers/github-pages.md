# GitHub Pages

GitHub serves the church's website free of charge from a public repository. The church's own
repository, with its records, its settings and its agent's notes, is private, so the website
has one of its own: it holds the finished pages and nothing else, and only the kit writes to it.

## What to ask your agent to do

> Give our sermon website a repository of its own, as the page for the `github-pages` provider
> says. Show me what will be made public before you do it.

One command does it, run where someone is signed in to GitHub (`gh auth login`) as an owner of
the church's organisation:

```sh
uv run kit setup website
```

It says what it will do, and does nothing until it is run again with `--yes`, because it makes
something public. Each step looks whether it is done already. Where a step cannot be done by a
command, it says what to press.

**Run again for a website that is up, with `--yes` or `--new-key --yes`, it makes the website from the folder it is run in, and sends it.** So first
`uv run kit pull`, in a folder with nothing unsaved (`git status --short` prints nothing) and nothing unsent (`git log --oneline @{u}..` prints
nothing: an update is saved in the folder before it is sent). An older copy would put an older website up, and a
change that is not saved yet would be public.

**Where the agent's own machine has only a token,** the owner's computer can run the command
([how](../updating.md#step-4-on-the-owners-computer)). `uv run kit setup website --by-hand` prints every step for a browser, and
is for where that cannot be: for a church whose website is up already, it is away while the steps are done.

**The address.** One of GitHub's own goes with the name of the repository that is served. So where the church's own repository serves the
website today, the command gives that name to the website's new repository and renames the church's own, so that every link goes on
working. Its settings, its secrets and a token for it stay with it. Every other copy of the church's folder has to be told
(`git remote set-url origin ...`), before anything else is run there.

**The pages are on a branch called `site`,** and there is no `main`. A machine that was forgotten, and still saves to the old name, looks
for `main` first and stops, so that nothing of the church's gets there. If something does all the same, the website is not sent over it:
[Fixing things](../fixing-things.md#a-machine-saved-to-the-websites-repository).

## Which way in to choose

- **`key`** is for the GitHub Action, which makes and sends the website each time something it is
  made from is saved. Nothing has to be chosen for it: the Action always goes this way, with a key
  that opens the website's repository and no other. To send it from a machine once all the same:
  `uv run kit send website --way git-push`, or `--way token`.
- **`token`** or **`git-push`** are for a church whose agent, or a person's computer, sends the
  website. Write `made_by = "agent"` in `config/make-website.toml`, so that only one does it.

## What to have ready

- The church's organisation on GitHub, and someone who is an owner of it signed in where the command
  is run.
- For an address of the church's own (`sermons.yourchurch.org`): whoever manages the church's
  domain, once, to add one `CNAME` record.

## What only a person can do

Say yes to making the website's repository public, and sign in to GitHub. By hand, GitHub also asks them to confirm that it is them, by a
password or a code, before it takes a key.

## What is public, and what happens to a page that is taken down

Everything in the website's repository can be read by anyone: the finished pages, the pictures, and `made.json`, which
says which sermons are on the website, since when, and which version of the kit made it. Each new website takes the
place of the last, so a sermon that is taken down is gone from the website and from the repository at once. GitHub may go
on showing the old copy for a time to somebody who has its exact address.
[Putting it online](../../tools/make-website/docs/online.md#taking-a-sermon-down) says what to do when something must
vanish.

## The token

For the way `token`: a fine-grained token whose **Repository access** is **Only select
repositories**, the website's alone, with **Contents: Read and write**. Keep it in `.env` as
`WEBSITE_TOKEN`. Where the church's saving token opens both repositories, `GITHUB_TOKEN` is used.

## Traps

- **The Action says GitHub did not take the key.** First `uv run kit pull`, in a folder with nothing unsaved. Then `uv run kit setup website --new-key --yes` makes a new
  one, in place of the old, and keeps it as the secret.
- **Deploy keys turned off.** GitHub turns them off in new organisations. `uv run kit setup
  website` turns them on, when an owner is signed in, and says so before it does. **Every older key works again by that,**
  in every repository there: it names those that may write, and one that nothing needs is deleted in that repository's **Settings**, **Deploy keys**.
- **The address is in use by the old repository.** GitHub serves an address from one repository at
  a time. The command takes it off the old one and puts it on the new one, one after the other, and the website goes on answering.
- **A link to the old repository's issues.** The website's repository has its issues off, unless it takes the name of one that had them on. Turn them on in its
  **Settings**, **Features**, where the church asks people to write there.
- **The church's own repository served pages before.** GitHub stops that when it turns private, and nothing has to be turned off.
- **"The website to be sent has 2 sermons, and the one that is there has 40".** It was not sent, since something is
  probably missing. If it is meant to be so: `uv run kit send website --fewer`, or on GitHub the Action's **Run workflow**, with
  the box ticked.
- **The church's own repository named here.** Everything in the place named is replaced, so the
  kit refuses it.

## Reference

This part is written from `providers/github-pages/provider.toml` by `uv run kit reference`. `uv run kit provider github-pages` prints the same, with the way in this church chose and what is still to set up.

The provider is `github-pages`. The church's website, served free by GitHub from a public repository of its own. That repository holds the finished pages and nothing else, and only the kit writes to it.

### What it gives

**Sending what was made** (`delivery`). Taking something the kit made to where it is needed.

- **`delivery.send`:** Put the website that was made in the public repository, in place of the one that is there. It is kept as one saved change, replaced each time, so that a page taken down is gone. When no page has changed, nothing is sent.

### Ways in

In the order they are preferred. The church chooses one, as `way` in `config/github-pages.toml`, and may list others it has set up and checked as `fallback`.

- **`key`** (a program). git sends it with a key that opens the public repository and no other. This is the way the GitHub Action goes, with the key kept as a secret of the church's own repository. *Needs:* The key, as WEBSITE_DEPLOY_KEY. `uv run kit setup website` makes it and puts it where the Action finds it.
  - Set-up: git is installed. Install git from git-scm.com.
  - Set-up: The program ssh is installed. It comes with git for Windows, and with almost every other system. Otherwise install OpenSSH.
  - Set-up: The key is here as WEBSITE_DEPLOY_KEY. For the GitHub Action it is a secret of the church's repository: `uv run kit setup website --new-key --yes`, where an owner is signed in to GitHub, makes a new one and puts it where the Action finds it. First `uv run kit pull` there, in a folder with nothing unsaved: the command also makes the website from that folder, and sends it. The key cannot be read from there: to send from this machine, choose the way "token" or "git-push".
- **`token`** (a program). git sends it with a token, which git is handed for that one connection and does not keep. *Needs:* A fine-grained token with Contents set to read and write for the public repository, as WEBSITE_TOKEN; or GITHUB_TOKEN, where that token opens both repositories.
  - Set-up: git is installed. Install git from git-scm.com.
- **`git-push`** (a program). git sends it as this machine is signed in. *Needs:* A machine where `git push` to the public repository works: a person's own computer signed in to GitHub.
  - Set-up: git is installed. Install git from git-scm.com.

### Settings

In `config/github-pages.toml`, beside `way` and `fallback`:

| Setting | What it is | Unless the church says otherwise |
| --- | --- | --- |
| `repository` | The public repository that holds the website, as owner/name. `uv run kit setup website` makes it and writes it here. Never the church's own repository. Left empty, the website is still served from the church's own repository, as before 0.8. | `""` |
| `branch` | The branch GitHub serves the website from. Not main or master: a machine that was not told that the church's own repository was renamed would save the church's work to that. | `"site"` |
