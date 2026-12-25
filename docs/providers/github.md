# GitHub

GitHub keeps the church's own repository, private: its sermons, orders of service, songs, flows, settings and
the agent's notes. Saving the church's work sends what changed there, and `uv run kit pull` brings in what others
saved ([Saving the church's work](../saving.md)). The website is served from another repository, a public one
([GitHub Pages](github-pages.md)).

## Which way in to choose

- **`git-push`.** git commits and pushes. Choose it on a person's own computer that is
  already signed in to GitHub, or a machine where git can be given the church's token.
- **`token`.** The changed files go to GitHub's own web address with a fine-grained token
  for the church's repository alone. Choose it for an agent with its own computer,
  especially one that keeps keys in a secure store of its own: it sends text, pictures,
  removals and renames as one saved change, and nobody is asked to approve each save.
- **`built-in`.** The agent's own product's connection to GitHub. Many send text files
  only, or ask a person to approve every save. Choose it only after its check shows it
  sends pictures and removals, and only if someone is happy to approve each save.

For an agent working with nobody watching, `token` is the one.

## What to have ready

- **A GitHub account that belongs to the church,** made with the church's own mailbox,
  and an organisation the church owns, with the church's private repository in it, made from the kit's
  template ([Start here](../start.md), stage 3). Signing up with the church's Google account
  ("Continue with Google") needs no GitHub password: GitHub emails a code to the church's
  mailbox instead.
- That account must be an owner of the organisation, or have write access to the
  repository.
- **Where the token will be kept:** the agent's secure store, or `.env` on the machine
  that runs the work.

## What to ask your agent to do

> Set up saving to our GitHub repository by the kit's `token` way, as the page for the
> `github` provider says (https://solafide.dev/church-kit/providers/github/). Make the
> token for this one repository, keep it where your product keeps keys, and show me that
> a save works.

For the agent:

1. **Make the token** in a browser signed in to the church's GitHub account: the profile
   picture, **Settings**, **Developer settings**, **Personal access tokens**,
   **Fine-grained tokens**, **Generate new token**.
   - **Token name** and **Description:** what it is for ("ChurchKit saves").
   - **Resource owner:** the church's organisation.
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
   your store's page there. That is the one copy and paste in the whole set-up.
3. **Write the steps** in `agent/setup.md`, as you did them: the account, each field and
   choice, the expiry date, and where the token is kept. Never the token.
4. **Check:** `uv run kit provider github --check`. It reads the repository back, says
   whether the token can write and what is waiting, and changes nothing. When it passes,
   write `can_send = true` under `[setup]` in `config/github.toml`.
5. **Give the website a repository of its own:** `uv run kit setup website`
   ([GitHub Pages](github-pages.md)).

<a id="a-change-to-a-workflow"></a>
## A change to a workflow

A workflow is what GitHub runs by itself, such as `.github/workflows/site.yml`, which makes the website. GitHub takes a
change to one only from somebody who may change workflows. A token with **Contents** alone sends everything else, and
is refused for a save that has such a file in it. `uv run kit save` says so and names the file, and nothing is saved on GitHub. Version 0.8.0
of the kit changes `site.yml`; the entry of a later version says so when it does.

There are two ways. Either is enough.

**Give the token the permission.** A person signed in to GitHub opens the token (step 1 above has the way there), presses **Edit**, and adds
**Workflows**, **Read and write**. Then save again. The token itself stays the same. It can from then on change what GitHub runs.

**Send that one file ahead,** from a machine where an owner is signed in to GitHub. The token stays as it is, and this is done again for each
version that changes the file. VERSION is the kit's version that you took in, such as `0.8.0`. If `git config user.email` prints nothing
there, [give git a name](../updating.md#a-name-for-git) first:

```sh
git clone https://github.com/OWNER/REPOSITORY.git workflow-ahead
cd workflow-ahead
curl -fsSL -o .github/workflows/site.yml https://raw.githubusercontent.com/solafide-dev/church-kit/vVERSION/.github/workflows/site.yml
git commit -m "The website's Action, as ChurchKit VERSION has it [skip ci]" .github/workflows/site.yml
git push
```

Keep `[skip ci]` in the note: the new file may call a part of the kit that is not there until you save, and with it GitHub does not run the file yet. If the
push is refused for a workflow there too, run `gh auth refresh -s workflow` and push again. Then, on your own machine:

```sh
uv run kit pull
uv run kit save "Take in the newest ChurchKit"
```

`kit pull` finds the same file on both sides and goes on. The folder `workflow-ahead` may be deleted afterwards.

## What only a person can do

- Sign in to GitHub: the Google password, or the code GitHub emails to the church's
  mailbox, typed into GitHub's page.
- Agree how long the token lasts.
- Where the agent's browser and its secure store cannot meet: make the token in their own
  browser and paste it into the store's page.

## Traps

- **Deploy keys and SSH.** Some agents' machines cannot reach GitHub over SSH at all: the
  connection is reset before the key is checked. A deploy key is no use there, and turning
  deploy keys on for an organisation changes a policy for every repository in it. Use the
  `token` way.
- **A token made in the agent's own browser** that the person cannot copy out of it. Make
  it where the store's page opens.
- **A person's own GitHub account signed in to the agent's browser** stays signed in
  there, with everything that account can reach. Sign in with the church's account, and
  sign out of a personal one when the set-up is done.
- **A built-in connection that asks every time.** Each save waits for a person to press
  approve, so a flow left to run by itself stops at its last step.
- **A fork cannot be private.** A repository made with **Fork** has to leave the fork network first: its **Settings**,
  at the bottom **Leave fork network**, then **Change visibility**. One made from the template is private from the start.
- **"Resource not accessible by integration"** from a built-in connection: it is not
  installed on the church's organisation with the repository chosen.
- **GitHub has a change this folder does not.** The `token` way refuses to send, and says
  to run `uv run kit pull` first. A private repository cannot be read by plain `git pull` on a
  machine that has only the token.
- **The token's end date.** Saving stops on that day. Write it in `agent/setup.md` and
  tell the person before it comes.

## Reference

This part is written from `providers/github/provider.toml` by `uv run kit reference`. `uv run kit provider github` prints the same, with the way in this church chose and what is still to set up.

The provider is `github`. Where the church's repository is kept: its sermon data, flows, settings and the agent's notes. Sending a change there is what saves the church's work, and GitHub then rebuilds the website.

### What it gives

**Repository** (`repository`). The church's own copy of its files, kept where those the church lets in can read it and where its history is held.

- **`repository.send`:** Send what has changed in the church's folder as one saved change. Hands back: The name of the saved change (the commit), or nothing when nothing had changed.
- **`repository.fetch`:** Bring in what someone else, or another machine, has saved there since, keeping what was changed here. Hands back: The name of the saved change this folder is then at.

### Ways in

In the order they are preferred. The church chooses one, as `way` in `config/github.toml`, and may list others it has set up and checked as `fallback`.

- **`git-push`** (a program). git itself commits what changed and pushes it, and brings in what others have saved. *Needs:* A machine where `git push` to the church's repository works: a person's own computer signed in to GitHub, or a machine that has been given the church's token for git.
  - Set-up: git is installed. Install git from git-scm.com.
  - Set-up: `git push` to the church's repository works from this machine. Run `uv run kit provider github --check`. It asks GitHub whether a push would be accepted, and pushes nothing.
- **`token`** (a program). The changed files go to GitHub's own web address with a token, as one saved change: text, pictures, removals and renames. What others have saved is read the same way, so the repository can be private. git is used only on the machine itself. *Needs:* A fine-grained token for the church's repository alone, with Contents set to read and write. For a machine where git cannot be given the token, such as an agent that keeps it in a secure store of its own.
  - Set-up: git is installed (it is only used to see what has changed). Install git from git-scm.com.
  - Set-up: The token can write to the church's repository. Make the token, keep it as docs/saving.md says, and run `uv run kit provider github --check`. It reads the repository back and changes nothing.
- **`built-in`** (instructions for the agent, in `providers/github/built-in.md`). The agent sends the changed files through a connection to GitHub that its own product gives it. *Needs:* An agent whose built-in connection to GitHub can send every changed file, pictures and removals included. Many cannot; try the check before choosing it.
  - Set-up: The agent has sent a change through its built-in connection, pictures and a removal included, and the repository shows it. Follow "Check" in providers/github/built-in.md with a person watching.

### Settings

In `config/github.toml`, beside `way` and `fallback`:

| Setting | What it is | Unless the church says otherwise |
| --- | --- | --- |
| `paths` | The folders and files that are sent. | `["data", "flows", "config", "resources", "agent", "design", "branding", "custom", ".github/workflows", "church.toml"]` |
| `repository` | The church's repository on GitHub, as owner/name. Left empty, it is read from the folder's own `origin`. | `""` |
| `branch` | The branch the website is built from. | `"main"` |
| `upstream` | Where `uv run kit update` takes the kit's newer versions from: the kit's own repository unless the church names another. | `"https://github.com/solafide-dev/church-kit.git"` |
| `credential` | For the way "token", on an agent that keeps the token in a secure store of its own: the name the token has there. A store that puts the token on each request itself names it like custom.github-sermons. Left empty, the token is read from GITHUB_TOKEN in the machine's environment. | `""` |
| `look_for_updates` | Whether `uv run kit next` says, in one line, that a newer version of the kit is out. It asks at most once a day, and all that leaves the machine is a request for the kit's public list of versions. It never updates anything by itself. | `true` |
| `hold` | A version of the kit to stay at, such as "0.8.0". `uv run kit update` goes no further than that, and nothing is said about newer ones. Left empty, the church is not held. | `""` |
