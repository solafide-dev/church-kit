# GitHub

GitHub is a free service that stores your church's files. ChurchKit uses it to back up your sermons, services, songs and settings in a private folder,
called a repository, that belongs to your church. If a computer dies or you switch agents, everything is still there
([Saving the church's work](../saving.md)). Your sermon website has its own public repository
([GitHub Pages](github-pages.md)).

## Which way in to choose

- **`token`.** Your agent uses a special key, called a token, that only opens your church's repository. **Choose this if your agent works on its own.** It can save
  everything, including pictures and deleted files, and nobody has to approve each save.
- **`git-push`.** Choose this on your own computer, if you're
  already signed in to GitHub there.
- **`built-in`.** Your agent's own connection to GitHub. Many of these only save text files, or ask you to approve every save. Choose it only if its check shows that it can
  save pictures and delete files, and if you don't mind approving each save.

## What to have ready

- **A GitHub account that belongs to the church,** set up with the church's email address,
  and a GitHub organization with your church's private repository in it ([Start here](../start.md), stage 3 sets this up). If you sign up with the church's Google account
  ("Continue with Google"), you don't need a GitHub password. GitHub emails you a code instead.
- That account has to own the organization, or have write access to the
  repository.
- **A safe place for the token:** your agent's secure storage, or `.env` on the computer
  that does the work.

## What to ask your agent to do

> Set up GitHub so you can save our files by yourself, the way https://solafide.dev/church-kit/providers/github/ describes. Use a token that
> only opens our repository, keep it somewhere safe, and show me that saving works.

For the agent:

1. **Make the token** in a browser signed in to the church's GitHub account: the profile
   picture, **Settings**, **Developer settings**, **Personal access tokens**,
   **Fine-grained tokens**, **Generate new token**.
   - **Token name** and **Description:** what it is for ("ChurchKit saves").
   - **Resource owner:** the church's organization.
   - **Expiration:** agree it with the person. A custom date a year away is usual; tell
     them the date, because saving stops then until another is made.
   - **Repository access:** **Only select repositories**, the church's repository alone.
   - **Repository permissions:** **Contents**, **Read and write**. GitHub adds
     **Metadata**, read-only, by itself. That is enough for every save but one that changes a
     file in `.github/workflows/`, as some of the kit's updates do. Add **Workflows**, **Read and
     write**, if this token is to send those too; or leave it out, and have that file sent ahead
     ([A change to a workflow](#a-change-to-a-workflow)). Nothing else.
   - **Generate token**, and confirm. The token is shown once.
2. **Keep it.** On a machine of its own: `GITHUB_TOKEN` in `.env` or the environment. On
   an agent with a secure store that puts the token on each request itself: in that store
   for `api.github.com`, and its name as `credential`:

   ```toml
   # config/github.toml
   way = "token"
   credential = "custom.github-sermons"
   ```

   The church's settings are the same on every machine; a key is the machine's. A
   machine with `GITHUB_TOKEN` of its own uses it, whatever `credential` says, so a
   person's computer can save for the church beside the agent without changing
   `config/github.toml`. A machine with neither is told to keep the token in its `.env`.

   A store that takes a value only through a page the person pastes into needs the token
   made in **the same browser as that page**. If your browser's copy does not reach the
   person's computer, the person makes the token in their own browser and pastes it into
   your store's page there. That is the one copy and paste in the whole setup.
3. **Write the steps** in `agent/setup.md`, as you did them: the account, each field and
   choice, the expiry date, and where the token is kept. Never the token.
4. **Check:** `uv run kit provider github --check`. It reads the repository back, says
   whether the token can write and what is waiting, and changes nothing. When it passes,
   write `can_send = true` under `[setup]` in `config/github.toml`.
5. **Give the website a repository of its own:** `uv run kit setup website`
   ([GitHub Pages](github-pages.md)).

<a id="a-change-to-a-workflow"></a>
## A change to a workflow

A workflow is something GitHub runs by itself, like `.github/workflows/site.yml`, which builds your website. Some ChurchKit updates change that file, and
GitHub only accepts the change from someone who's allowed to change workflows. If your token only has **Contents**, GitHub refuses the whole
save. `uv run kit save` tells you which file caused it. The changelog says when a version changes this file.

You can fix it either of these ways.

**Give the token permission.** Someone signed in to GitHub opens the token (step 1 above shows where), clicks **Edit**, and adds
**Workflows**, **Read and write**. Then save again. The token stays the same, but from now on it can change what GitHub runs.

**Or send that one file first,** from a computer where an owner is signed in to GitHub. The token doesn't change, but you'll do this again for each
version that changes the file. VERSION is the version you're updating to, such as `0.8.0`. If `git config user.email` prints nothing
there, [give git a name](../updating.md#a-name-for-git) first:

```sh
git clone https://github.com/OWNER/REPOSITORY.git workflow-ahead
cd workflow-ahead
curl -fsSL -o .github/workflows/site.yml https://raw.githubusercontent.com/solafide-dev/church-kit/vVERSION/.github/workflows/site.yml
git commit -m "The website's Action, as ChurchKit VERSION has it [skip ci]" .github/workflows/site.yml
git push
```

Keep `[skip ci]` in the note. The new file may need parts of ChurchKit that aren't there until you save, and this keeps GitHub from running it too early. If the
push is refused for a workflow there too, run `gh auth refresh -s workflow` and push again. Then, on your own machine:

```sh
uv run kit pull
uv run kit save "Take in the newest ChurchKit"
```

`kit pull` sees that the file is already there and goes on. You can delete the folder `workflow-ahead` afterward.

<a id="reports"></a>
## Your token can't post reports

[Reports to ChurchKit](../reports.md) go to our repository, not yours. A fine-grained token only writes where its owner is a member, so GitHub answers
403, "Resource not accessible by personal access token". No permission you add changes that. Your agent posts with its browser, signed in to the church's GitHub account, or sends you a link.
The token can still read what's public there, so ChurchKit may use it to check whether a problem was already reported.
Don't make a classic token for it. That kind can change every public repository you have, your website included.

## What only a person can do

- Sign in to GitHub, with a password or the code that GitHub emails to the church.
- Decide how long the token should last. When it runs out, your agent can't save until you make a new one.
- Sometimes, make the token in your own browser and paste it into your agent's secure storage. Your agent will tell you if you need to.

## Traps

- **Don't use deploy keys or SSH.** Some agents' computers can't reach GitHub over SSH at all, so a deploy key doesn't help. Turning
  deploy keys on also changes a rule for every repository in the organization. Use the
  `token` way.
- **The token was made in the agent's browser, and you can't copy it out.** Make
  it in the browser where the secure storage page opens.
- **Someone's personal GitHub account is signed in to the agent's browser.** The agent can then reach everything that account can. Use the church's account, and
  sign out of the personal one when you're done.
- **A built-in connection that asks every time.** Each save waits for someone to press
  approve, so work that should run by itself stops at the last step.
- **A fork can't be private.** If your repository was made with **Fork**, open its **Settings**,
  scroll down to **Leave fork network**, and then use **Change visibility**. A repository made from the template is private from the start.
- **"Resource not accessible by integration"** from a built-in connection means it isn't
  installed on the church's organization with this repository chosen.
- **GitHub has a change this folder doesn't.** The `token` way won't send anything until you run
  `uv run kit pull`. On a machine that only has the token, plain `git pull` can't read a private repository.
- **The token runs out.** Saving stops on that day. Write the date in `agent/setup.md`, and
  tell the person ahead of time.

## Reference

This part is written from `providers/github/provider.toml` by `uv run kit reference`. `uv run kit provider github` prints the same, with the way in this church chose and what is still to set up.

The provider is `github`. Where your church's files are stored: sermons, services, songs, flows, settings and your agent's notes. ChurchKit saves your changes there, and GitHub rebuilds the website when it needs to.

### What it gives

**Repository** (`repository`). The church's own copy of its files, with their history. Only people the church lets in can read it.

- **`repository.send`:** Send what has changed in the church's folder as one saved change. Hands back: The name of the saved change (the commit), or nothing when nothing had changed.
- **`repository.fetch`:** Bring in what someone else, or another machine, has saved there since, keeping what was changed here. Hands back: The name of the saved change this folder is then at.

### Ways in

In the order they are preferred. The church chooses one, as `way` in `config/github.toml`, and may list others it has set up and checked as `fallback`.

- **`git-push`** (a program). git saves your changes and sends them to GitHub, and brings in what others have saved. *Needs:* A computer where `git push` to your church's repository works, such as your own computer, signed in to GitHub, or one where git has the church's token.
  - Set-up: git is installed. Install git from git-scm.com.
  - Set-up: `git push` to the church's repository works from this machine. Run `uv run kit provider github --check`. It asks GitHub whether a push would be accepted, and pushes nothing.
- **`token`** (a program). ChurchKit sends the changed files to GitHub with a token, as one saved change. It can handle text, pictures, deleted files and renamed ones. It reads what others have saved the same way, so the repository can be private. *Needs:* A fine-grained token that only opens your church's repository, with Contents set to read and write. Use it on a computer where git can't have the token, such as an agent that keeps it in its own secure storage.
  - Set-up: git is installed (it is only used to see what has changed). Install git from git-scm.com.
  - Set-up: The token can write to the church's repository. Make the token, keep it as docs/saving.md says, and run `uv run kit provider github --check`. It reads the repository back and changes nothing.
- **`built-in`** (instructions for the agent, in `providers/github/built-in.md`). Your agent sends the changed files with its own connection to GitHub. *Needs:* An agent whose own connection to GitHub can save every changed file, including pictures and deleted files. Many can't, so run the check before you choose this.
  - Set-up: The agent has sent a change through its built-in connection, pictures and a removal included, and the repository shows it. Follow "Check" in providers/github/built-in.md with a person watching.

### Settings

In `config/github.toml`, beside `way` and `fallback`:

| Setting | What it is | Unless the church says otherwise |
| --- | --- | --- |
| `paths` | The folders and files that get saved. | `["data", "flows", "config", "resources", "agent", "design", "branding", "custom", ".github/workflows", "church.toml"]` |
| `repository` | Your church's repository on GitHub, as owner/name. Leave it empty to read it from the folder's own `origin`. | `""` |
| `branch` | The branch your church's files are on, which the website is built from. | `"main"` |
| `upstream` | Where `uv run kit update` gets new versions from. You don't need to change this. | `"https://github.com/solafide-dev/church-kit.git"` |
| `credential` | For the way "token", if your agent keeps the token in its own secure storage: the name the token has there, such as custom.github-sermons. Leave it empty to read the token from GITHUB_TOKEN in the computer's environment. | `""` |
| `look_for_updates` | Whether `uv run kit next` tells you when there's a new version of ChurchKit. It checks the public list of versions at most once a day, and doesn't send anything about your church. It never updates anything by itself. | `true` |
| `hold` | A version to stay on, such as "0.8.0". `uv run kit update` won't go past it, and you won't hear about newer ones. Leave it empty to get the latest. | `""` |
