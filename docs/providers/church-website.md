# The church's own website

For a church whose sermon pages are inside its own website, at an address such as `yourchurch.org/sermons`. That website takes the
pages in when it is built. So when a sermon is new, or is taken down, it has to be built again, and this is how the kit starts that.
It changes nothing on the website. [Inside the church's own website](../../tools/make-website/docs/inside.md) has the whole of it.

## What to ask your agent to do

> Our sermon pages are inside our own website. Have it built again by itself whenever they change, as the page for the
> `church-website` provider says.

## Which way in to choose

- **`key`** where GitHub Actions builds the website: there is a file in `.github/workflows/` of its repository that builds and publishes it.
- **`hook`** where a host builds it: Cloudflare Pages, Netlify, or another that has build hooks.

Neither needs a token of a person's.

```toml
# config/church-website.toml
way = "key"
repository = "your-organisation/website"
```

or

```toml
# config/church-website.toml
way = "hook"
```

## What to have ready

- **For `key`:** the small workflow in the website's repository
  ([to copy](../../tools/make-website/docs/inside.md#having-the-website-built-again)), then `uv run kit setup website`, where an owner of the organization is signed in to
  GitHub. It makes the key, and keeps it as the secret `CHURCH_WEBSITE_KEY` of the church's own repository.
- **For `hook`:** the hook's address, made at the host. At Cloudflare Pages it is in the project's **Settings**, **Builds**, **Deploy hooks**. Keep it as the secret
  `CHURCH_WEBSITE_HOOK` of the church's own repository (**Settings**, **Secrets and variables**, **Actions**, **New repository secret**).

A church whose agent sends the website (`made_by = "agent"`) keeps either in that machine's `.env`.

**The key by hand,** where nobody can be signed in for the command. On any computer with git: `ssh-keygen -t ed25519 -N "" -f key` makes two files. In the website's repository, **Settings**, **Deploy
keys**, **Add deploy key**: the title "ChurchKit: the sermon pages are new", what is in `key.pub`, and **Allow write access** ticked. In the church's own repository, **Settings**, **Secrets and variables**,
**Actions**, **New repository secret**: the name `CHURCH_WEBSITE_KEY`, and the whole of the file `key`. Then delete both files.

## What only a person can do

Sign in to GitHub as an owner, or to the host, to make the key or the hook.

## Traps

- **"Nothing there listens".** The website's repository has no workflow with the tag `sermon-pages` under `on`, `push`, `tags`. A tag alone would start nothing, so the kit says so and stops.
- **The build was started and failed.** The kit cannot see that. `uv run kit show latest` asks the website itself whether the sermon is live, and the website's own list of builds
  says what went wrong.
- **What the hook holds "is not one web address", or the host answered "with a redirect".** A space or a second line came along when it was copied, or it is an old one. Copy it from the host again. Its address is never printed.
- **"STILL UP".** A sermon was taken down, and the church's own website still has it. It was not built again: build it by hand, and then put right what stopped the kit. Or its build only adds pages: it has to
  empty the folder of sermon pages first.
- **A key that opens the website's repository can also change it.** It is kept where only the church's own Action reads it. Delete it in that repository's **Settings**, **Deploy
  keys**, when the pages no longer go there.

## Reference

This part is written from `providers/church-website/provider.toml` by `uv run kit reference`. `uv run kit provider church-website` prints the same, with the way in this church chose and what is still to set up.

The provider is `church-website`. The church's main website, where the sermon pages are inside it. It takes them in when it is built, so after they are sent it has to be built again. The kit starts that build, and changes nothing there.

### What it gives

**Having a website built** (`building`). Starting a build of a website that is made somewhere else than here.

- **`building.start`:** Have it built again, now.

### Ways in

In the order they are preferred. The church chooses one, as `way` in `config/church-website.toml`, and may list others it has set up and checked as `fallback`.

- **`key`** (a program). For a website that GitHub Actions builds. git moves one tag, `sermon-pages`, in the website's repository, with a key that opens that repository and no other, and a small workflow there starts the website's own build. No branch is touched. *Needs:* The website's repository named in `repository`; the workflow there that listens for the tag; and the key, as CHURCH_WEBSITE_KEY. `uv run kit setup website` makes the key and puts it where the Action finds it.
  - Set-up: git is installed. Install git from git-scm.com.
  - Set-up: The program ssh is installed. It comes with git for Windows, and with almost every other system. Otherwise install OpenSSH.
  - Set-up: The website's repository is named. Write `repository = "owner/name"` in config/church-website.toml.
  - Set-up: The key is here as CHURCH_WEBSITE_KEY. For the GitHub Action it is a secret of the church's repository: `uv run kit setup website --yes`, where an owner is signed in to GitHub, makes it. First `uv run kit pull` there, in a folder with nothing unsaved.
- **`hook`** (a program). For a website that a host builds, such as Cloudflare Pages or Netlify. The host gives an address, a build hook, and builds the website each time that address is called. *Needs:* The hook's address, as CHURCH_WEBSITE_HOOK. Whoever has it can start a build and nothing else, so it is kept as a secret.
  - Set-up: The build hook's address is here as CHURCH_WEBSITE_HOOK. Make a build hook at the host (at Cloudflare Pages: the project, Settings, Builds, Deploy hooks). For the GitHub Action keep it as a secret of the church's own repository: Settings, Secrets and variables, Actions, New repository secret. For a machine of the church's: in its .env.

### Settings

In `config/church-website.toml`, beside `way` and `fallback`:

| Setting | What it is | Unless the church says otherwise |
| --- | --- | --- |
| `repository` | For the way `key`: the repository of the church's own website, as owner/name. | `""` |
