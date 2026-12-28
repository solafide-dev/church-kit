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
- **"STILL UP".** You took a sermon down, but the main website still has it. Rebuild the website by hand, then fix whatever stopped ChurchKit from doing it. If the page is still there after a rebuild, your build only adds pages. It has to empty the folder of sermon pages first.
- **The key can also change the website's files.** That's why only your church's own GitHub Action can read it. If you stop putting sermon pages there, delete the key in that repository's **Settings**, **Deploy
  keys**.
