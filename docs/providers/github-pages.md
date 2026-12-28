# GitHub Pages

GitHub Pages puts your sermon website online for free. The website gets its own public repository (a folder with a history) on GitHub, which holds only the finished pages. Your church's other files stay in a separate, private one.

## What to ask your agent to do

> Put our sermon website online, the way https://solafide.dev/church-kit/providers/github-pages/ describes. Before you do it, show me what will be
> public.

It takes one command. Run it where someone is signed in to GitHub (`gh auth login`) as an owner of
the church's organization:

```sh
uv run kit setup website
```

It tells you what it's going to do. Because it makes something public, it doesn't do anything until you run it again with `--yes`. It skips any
step that's already done. If a step has to be done by hand, it tells you what to click.

**Be careful if your website is already online.** With `--yes` or `--new-key --yes`, this command rebuilds the website from the folder you run it in, and publishes it. An old copy
of the folder would publish an old website, and an unsaved change would become public. So run
`uv run kit pull` first, and make sure nothing is unsaved (`git status --short` prints nothing) or unsent (`git log --oneline @{u}..` prints
nothing).

**If your agent only has a token,** the owner can run the command on their own computer
([here's how](../updating.md#step-4-on-the-owners-computer)). If that isn't possible either, `uv run kit setup website --by-hand` prints every step for a browser. If your website is
already online, it will be down while you do them.

**The address.** A GitHub address comes from the repository's name. If your church's own repository serves the
website today, the command gives that name to the website's new repository and renames the church's, so your links keep
working. The church's repository keeps its settings, its secrets and its token. On every other computer that has a copy of the church's folder, point it at the new name
(`git remote set-url origin ...`) before you run anything else.

**The pages are on a branch called `site`,** and there's no `main`. That protects you if you forget a computer that still saves to the old name. It looks
for `main`, doesn't find it, and stops, so your private files don't end up there. If something does get there, ChurchKit won't publish the website over it:
[Fixing things](../fixing-things.md#a-machine-saved-to-the-websites-repository).

## Which way in to choose

- **`key`** is what most churches use, and you don't have to choose it. GitHub rebuilds and publishes the website every time you save something it
  shows, with a key that only opens the website's repository. If you ever need to publish it from your own computer:
  `uv run kit send website --way git-push`, or `--way token`.
- **`token`** or **`git-push`** is for publishing the website from your agent's computer, or your own,
  instead of from GitHub. Write `made_by = "agent"` in `config/make-website.toml`, so they don't both do it.

## What to have ready

- Your church's organization on GitHub, and one of its owners signed in where you run the command.
- If you want your own address, like `sermons.yourchurch.org`, the person who manages your church's
  domain. They add one `CNAME` record, once.

## What only a person can do

Approve making the website public, and sign in to GitHub. If you do the steps by hand, GitHub also asks for a
password or a code before it accepts a key.

## What is public, and what happens to a page that is taken down

Anyone can see what's in the website's repository: the finished pages, the pictures, and `made.json`, which
lists the sermons on the website, when each one was added, and which version of ChurchKit built it. Each new version of the website replaces
the last one. When you take a sermon down, it's gone from both the website and the repository. For a while, GitHub may
still show the old copy to someone who has its exact address.
[Putting it online](../../tools/make-website/docs/online.md#taking-a-sermon-down) explains what to do if something has to be
completely gone.

## The token

For the way `token`: a fine-grained token whose **Repository access** is **Only select
repositories**, the website's alone, with **Contents: Read and write**. Keep it in `.env` as
`WEBSITE_TOKEN`. Where the church's saving token opens both repositories, `GITHUB_TOKEN` is used.

## Traps

- **GitHub didn't accept the key.** Run `uv run kit pull` first, in a folder with nothing unsaved. Then run `uv run kit setup website --new-key --yes`. It makes a new
  key, replaces the old one, and saves it as the secret.
- **Deploy keys are turned off.** GitHub turns them off in new organizations. If an owner is signed in, `uv run kit setup
  website` tells you and then turns them on. **That also turns every older deploy key back on,**
  in every repository in the organization. The command lists the ones that can make changes. If you don't need one, delete it in that repository's **Settings**, **Deploy keys**.
- **The old repository is still using the address.** Only one repository can use an address at
  a time. The command moves it from the old one to the new one, and the website stays up.
- **A link goes to the old repository's issues.** The website's repository has issues turned off, unless it took the name of a repository that had them on. If you ask people to report problems there, turn them on in its
  **Settings**, **Features**.
- **Your church's own repository used to serve the website.** GitHub stops that when the repository becomes private. You don't have to turn anything off.
- **"The website to be sent has 2 sermons, and the one that is there has 40".** ChurchKit didn't publish it, because something is
  probably missing. If you meant to do that, run `uv run kit send website --fewer`. On GitHub, use the Action's **Run workflow** and
  check the box.
- **Don't name your church's own repository here.** Publishing the website replaces everything in the repository you name, so
  ChurchKit refuses this one.

## Reference

This part is written from `providers/github-pages/provider.toml` by `uv run kit reference`. `uv run kit provider github-pages` prints the same, with the way in this church chose and what is still to set up.

The provider is `github-pages`. Free hosting for your sermon website. The website has its own public repository on GitHub, which only holds the finished pages. ChurchKit updates it for you.

### What it gives

**Sending what was made** (`delivery`). Sending something ChurchKit made to where you need it.

- **`delivery.send`:** Put the website that was made in the public repository, in place of the one that is there. It is kept as one saved change, replaced each time, so that a page taken down is gone. When no page has changed, nothing is sent.

### Ways in

In the order they are preferred. The church chooses one, as `way` in `config/github-pages.toml`, and may list others it has set up and checked as `fallback`.

- **`key`** (a program). git publishes the website with a key that only opens the public repository. The GitHub Action uses this way, with the key saved as a secret in your church's own repository. *Needs:* The key, as WEBSITE_DEPLOY_KEY. `uv run kit setup website` makes it and saves it where the Action can find it.
  - Set-up: git is installed. Install git from git-scm.com.
  - Set-up: The program ssh is installed. It comes with git for Windows, and with almost every other system. Otherwise install OpenSSH.
  - Set-up: The key is here as WEBSITE_DEPLOY_KEY. For the GitHub Action it is a secret of the church's repository: `uv run kit setup website --new-key --yes`, where an owner is signed in to GitHub, makes a new one and puts it where the Action finds it. First `uv run kit pull` there, in a folder with nothing unsaved: the command also makes the website from that folder, and sends it. The key cannot be read from there: to send from this machine, choose the way "token" or "git-push".
- **`token`** (a program). git publishes the website with a token. git only uses it for that one connection, and doesn't save it. *Needs:* A fine-grained token for the public repository with Contents set to read and write, as WEBSITE_TOKEN. If your GITHUB_TOKEN opens both repositories, you can use that.
  - Set-up: git is installed. Install git from git-scm.com.
- **`git-push`** (a program). git publishes the website with the GitHub account that's signed in on this computer. *Needs:* A computer where `git push` to the public repository works, such as your own computer, signed in to GitHub.
  - Set-up: git is installed. Install git from git-scm.com.

### Settings

In `config/github-pages.toml`, beside `way` and `fallback`:

| Setting | What it is | Unless the church says otherwise |
| --- | --- | --- |
| `repository` | The public repository for the website, as owner/name. `uv run kit setup website` creates it and writes it here. Never use your church's own repository. If it's empty, the website still comes from your church's own repository, as it did before 0.8. | `""` |
| `branch` | The branch GitHub serves the website from. Don't use main or master. A computer that still has the old name for your church's own repository could save your private files there. | `"site"` |
