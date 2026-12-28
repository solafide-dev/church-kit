# The church's own website

Your sermon pages can be part of your church's main website, at an address like `yourchurch.org/sermons`. When you add a sermon or take one down, the main
website has to be rebuilt before the change shows up. ChurchKit can start that for you. It doesn't change anything
else on the website. [Inside the church's own website](../../tools/make-website/docs/inside.md) explains the whole setup.

## What to ask your agent to do

> Our sermon pages are part of our main website. Set it up so the website is rebuilt whenever they change, the way
> https://solafide.dev/church-kit/providers/church-website/ describes.

## Which way in to choose

- **`key`** if GitHub Actions builds your website. Its repository will have a file in `.github/workflows/` that builds and publishes it.
- **`hook`** if a web host builds it, like Cloudflare Pages, Netlify, or another host that has build hooks.

Neither one uses anybody's personal password or token.

```toml
# config/church-website.toml
way = "key"
repository = "your-organization/website"
```

or

```toml
# config/church-website.toml
way = "hook"
```

## What to have ready

- **For `key`:** the small workflow in the website's repository
  ([copy it here](../../tools/make-website/docs/inside.md#having-the-website-built-again)). Then run `uv run kit setup website` where an owner of the organization is signed in to
  GitHub. It makes the key and saves it as the secret `CHURCH_WEBSITE_KEY` in your church's own repository.
- **For `hook`:** the hook's address, which you make at the web host. At Cloudflare Pages, it's in the project's **Settings**, **Builds**, **Deploy hooks**. Save it as the secret
  `CHURCH_WEBSITE_HOOK` in your church's own repository (**Settings**, **Secrets and variables**, **Actions**, **New repository secret**).

If your agent sends the website itself (`made_by = "agent"`), keep the key or the hook in `.env` on that machine instead.

**Making the key by hand,** if nobody can sign in to run the command. On any computer with git, run `ssh-keygen -t ed25519 -N "" -f key`. It makes two files. In the website's repository, go to **Settings**, **Deploy
keys**, **Add deploy key**. Use the title "ChurchKit: the sermon pages are new", paste in what's in `key.pub`, and check **Allow write access**. In the church's own repository, go to **Settings**, **Secrets and variables**,
**Actions**, **New repository secret**. Use the name `CHURCH_WEBSITE_KEY`, and paste in the whole file `key`. Then delete both files.

## What only a person can do

Sign in to GitHub as an owner, or to the web host, to make the key or the hook.

## Traps

- **"Nothing there listens".** The website's repository has no workflow with the tag `sermon-pages` under `on`, `push`, `tags`. The tag wouldn't start anything, so ChurchKit stops and tells you.
- **The rebuild started, but it failed.** ChurchKit can't see that. `uv run kit show latest` checks the website to see whether the sermon is live, and the website's own list of builds
  shows what went wrong.
- **What the hook holds "is not one web address", or the host answered "with a redirect".** Someone copied an extra space or line along with the address, or the address is old. Copy it from the web host again. ChurchKit never prints it.
- **"STILL UP".** You took a sermon down, but the main website still has it. Rebuild the website by hand, then fix whatever stopped ChurchKit from doing it. If the rebuild doesn't remove the page, the build only adds pages. It has to
  empty the folder of sermon pages first.
- **The key can also change the website's files.** That's why only your church's own GitHub Action can read it. If you stop putting sermon pages there, delete the key in that repository's **Settings**, **Deploy
  keys**.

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
