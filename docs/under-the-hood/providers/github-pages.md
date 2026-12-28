# The provider github-pages

Puts the finished website in the public repository that GitHub serves it from.

<!-- church: outside, git -->
```console
$ churchkit provider github-pages | grep -E '^  [a-z-]+ \((a program|instr)|^      \['
  key (a program)
      [done] git is installed
      [done] The program ssh is installed
      [TO DO] The key is here as WEBSITE_DEPLOY_KEY
  token (a program)
      [done] git is installed
  git-push (a program)
      [done] git is installed
$ churchkit provider github-pages --check
No way in to GitHub Pages is chosen yet. Write `way = "..."` in config/github-pages.toml.
[exit 1]
```

| Way | How git gets in | Where it is used |
| --- | --- | --- |
| `key` | a deploy key for that one repository | GitHub's own run |
| `token` | `WEBSITE_TOKEN`, or `GITHUB_TOKEN` | an agent's machine |
| `git-push` | as the machine is signed in | a person's computer |

With a `repository` in its settings and no `way`, `by_itself` in `providers/github-pages/provider.py` says that GitHub's run sends it. Then `churchkit send website` stops here on purpose, and `--check` ends with 0 without having tried anything:

```console
$ printf 'repository = "grace-chapel/sermons"\n' > config/github-pages.toml
$ churchkit provider github-pages --check
No way has to be chosen: GitHub's Action makes the website and sends it to grace-chapel/sermons each time something it shows is saved, by the way "key". That key is a secret of the church's own repository, which cannot be read back, so this machine does not have it and cannot try it. Whether what was sent is live: `churchkit show latest`. What the Action did: the Actions tab of the church's repository on GitHub.
$ printf 'way = "git-push"\nrepository = "grace-chapel/church-kit"\n' > config/github-pages.toml
$ sed -i '1a repository = "grace-chapel/church-kit"' config/github.toml
$ churchkit make website --quick
built 1 sermon pages (1 with transcripts) -> /home/you/church/dist
$ churchkit send website
config/github-pages.toml: grace-chapel/church-kit is the church's own repository, with everything in it. The website goes to one that holds nothing else, since what is there is replaced. Nothing was sent.
[exit 1]
```

All three ways end in `_send`. [The sermon website](../website.md) has its steps, and [churchkit send](../commands/send.md) shows it at work. The check pushes an empty tree with `--dry-run`, so it knows whether GitHub would take one.

With `key`, the kit asks GitHub which keys its machines answer with, and shows the church's key to no other (`_githubs_keys`).

## Who makes sure

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| What is there and is no website is not replaced (`_send`) | To run `churchkit setup website` first | Whether GitHub Pages serves the branch |
| Work that a machine saved there by mistake is not replaced (`saved_here`) | To bring that work home | Whether the search index is there |
| The push replaces only what was seen there (`--force-with-lease`) |  |  |
