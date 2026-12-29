# `churchkit setup`

`churchkit setup website` gives the sermon website a public repository of its own, a key for it, GitHub Pages and its address. Without `--yes` it only says what it would do.

There is no other thing to set up by this command: `website` is the only word it takes.

| Option | What it does |
| --- | --- |
| `--yes` | do it |
| `--repository OWNER/NAME` | what the public repository is called. Left out: the one in `config/github-pages.toml`; else the one that the address names; else `sermons` beside the church's own |
| `--address URL` | the website's address, where it is not `url` in `config/make-website.toml` |
| `--own-name NAME` | the new name of the church's own repository, where the website takes over its name |
| `--new-key` | a new key in place of the one there is |
| `--by-hand` | prints the steps for a person in a browser, and asks GitHub nothing |

**What it does at GitHub cannot be run on this page,** which has no network. What stands here of it was read in `kit/setup_website.py`, and run against a stand-in for GitHub's web address.

## What it needs

Git, `ssh-keygen`, and GitHub's own program `gh`, signed in as an owner of the organisation. The token that a church's agent has for one repository is not enough.

<!-- church: outside, git -->
```console
$ churchkit setup website
This folder's `origin` is not a GitHub repository. Write repository = "owner/name" in config/github.toml.
[exit 1]
$ sed -i '1a repository = "grace-chapel/church-kit"' config/github.toml
```

## Step by step

`setup_website.main` makes a `setup_website.Site`, which works out the names, and asks `setup_website.Site.steps` what is left. Each step looks at GitHub first, and is only in the list when it is still to be done:

```mermaid
flowchart TD
  A["rename the church's<br>own repository<br>(only if needed)"] --> B[make the PUBLIC<br>repository]
  B --> C[allow keys in the<br>organisation]
  C --> D[make a key, keep<br>it as a secret]
  D --> E[write two files<br>in config/]
  E --> F[make and send<br>the website]
  F --> G[have Pages<br>serve it]
  G --> H[move the<br>address, https]
```

| Step | What changes, and where |
| --- | --- |
| Rename | the church's own repository at GitHub; this folder's git remote; `repository` in `config/github.toml` (`setup_website.follow`) |
| The public repository | a new one. One that is there and private, or holds something other than a website, stops the command |
| Keys allowed | a setting of the whole organisation. **Every older deploy key there works again by it**, and the list says which can write |
| The key | the public half is a deploy key of the website's repository, the other half the secret `WEBSITE_DEPLOY_KEY` of the church's own. It is made in a temporary folder that is deleted (`setup_website.Site.key`) |
| Settings | `repository` in `config/github-pages.toml`, `url` in `config/make-website.toml` |
| The website | made in `dist/`, and pushed to the branch `site` |
| Pages, address, https | the settings of the website's repository |
| The key to the church's own website | only where `config/church-website.toml` says `way = "key"` |

It never makes a repository private, and never deletes one. That the church's own is still public is said at the end, as a thing for an owner to do.

## What is said before the yes

The plain run lists the steps, and in front of them whether **the address changes**, which links then stop working, and, with a renaming, that every other machine with a copy would from then on save to the public repository. It ends with "Show the church this".

The kit does not record who said yes. `--yes` is typed by whoever types it.

## Twice, and broken off

It is made to be run again. A step that stops prints its number, and what came before it stays done. The same command then does what is left. Two things come back each time: the website is made and sent again if it is different, and https is
turned on once GitHub has a certificate, which can take an hour.

**A moment to know about:** the secret is written with `gh secret set` after the public half is at GitHub. When that fails, the public half is taken away again. When the kit is killed between the two, a key stays in the website's repository
that opens for nobody, and the next run makes another and deletes it.

After it, `config/` has changes that are not saved. The command says so, and does not save them.

## By hand

```console
$ churchkit setup website --by-hand | sed -n 1,12p
# The website in a repository of its own, by hand

The address stays as it is, and with it every link to a sermon.

For a person signed in to GitHub as an owner of `grace-chapel`. Do them in this order. Each step can be done again.

**The command is the better way, wherever an owner can sign in with GitHub's program `gh`,** on their own computer too: the website
is then away for some minutes at most. By hand it is away from step 4 (from step 0, if there is one) until step 7, however long that takes. So begin
when there is time to finish.
docs/updating.md, "Step 4 on the owner's computer", says what that computer needs.


$ churchkit setup website --by-hand | grep -E '^[0-9]\.'
1. **A public repository.** Open https://github.com/organizations/grace-chapel/repositories/new (or
2. **Let repositories have keys.** Open https://github.com/organizations/grace-chapel/settings/deploy_keys
3. **A key.** Make it on the computer whose browser is signed in to GitHub, so that its private half never travels. In the church's
4. **Make the church's own repository private,** if it is not. Its settings and data are saved in the next step, and
5. **The settings.** In `config/github-pages.toml`: `repository = "grace-chapel/sermons"`. In
6. **The first website.** Open https://github.com/grace-chapel/church-kit/actions, choose **Make the website and send
7. **Serve it.** Open https://github.com/grace-chapel/sermons/settings/pages. Under **Build and deployment**, choose
8. **The church's own address,** if there is one (sermons.example.com):
9. **Look.** Open https://sermons.example.com and a sermon on it.
```

By hand the website is away from step 4 to step 7: the church's own repository turns private before the new one is served.

## For an agent

- **Reach for it** when a church has no website of its own yet (`churchkit save` says that GitHub makes one, and `churchkit show` says it is not there), or when GitHub no longer takes the key: `--new-key --yes`.
- **Afterwards you know** each step with its number, and what a person has to do.
- **It leaves you** two things to do that are easy to miss in the last lines: save, and have an owner make the church's own repository private, in that order only if it is private already. Otherwise first private, and then save.

Exit 0 when all was done or only listed, 1 where it stopped, 2 for another word than `website`.

## Who makes sure

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| Nothing is changed without `--yes` (`setup_website.main`) | To show the church the list, and to have its yes first | Whether anybody was shown it |
| It never makes something public that exists and is private (`setup_website.Site.steps`) | To tell every other machine of a new name | Whether another machine still saves to the old name, until the next website is sent (`saved_here` in `providers/github-pages/provider.py`) |
| The key is in no file of the church's, and in no message (`setup_website.Site.key`) | To write in `agent/setup.md` how the key was made | Which older keys of the organisation are still wanted |
