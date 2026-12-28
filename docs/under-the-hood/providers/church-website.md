# The provider church-website

Has the church's main website built again when the sermon pages inside it are new. It changes no page there.

<!-- church: outside, git -->
```console
$ churchkit provider church-website | grep -E '^  [a-z-]+ \((a program|instr)|^      \['
  key (a program)
      [done] git is installed
      [done] The program ssh is installed
      [TO DO] The website's repository is named
      [TO DO] The key is here as CHURCH_WEBSITE_KEY
  hook (a program)
      [TO DO] The build hook's address is here as CHURCH_WEBSITE_HOOK
$ churchkit provider church-website --check
No way in to The church's own website is chosen yet. Write `way = "..."` in config/church-website.toml.
[exit 1]
```

It offers one action, `building.start`. No step of a flow uses it: `making._built` calls it after the sermon website was sent, and only where `inside` is set in `config/make-website.toml`.

| Way | What it does |
| --- | --- |
| `key` | puts the tag `sermon-pages` on the newest commit of the website's repository, with a deploy key. A workflow there that listens for the tag starts |
| `hook` | sends an empty POST to an address that the host gave |

## Step by step

1. `making._built` asks the church's website for its `made.json`. If it has these pages already, nothing is started.
2. With `key`, `newest` in `providers/church-website/provider.py` reads the workflows there, and `listens` looks whether one has the tag below `on`, `push`, `tags`. If none has, it stops: a build would not start.
3. With `hook`, a redirect or an answer of `"success": false` is a failure. The address is in no message.

The check of `key` is a push with `--dry-run`. The check of `hook` only looks whether the address is there, since trying it would start a build.

Neither way learns whether the build went well. If no way is chosen, `making._built` says `NOBODY STARTS A BUILD`; it ends as a failure only where a sermon that was taken down is still up.

Both keys, `CHURCH_WEBSITE_KEY` and `CHURCH_WEBSITE_HOOK`, are secrets for GitHub's run. What was said here of the two ways was read in the code, since it needs GitHub or a host.

## Who makes sure

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| No branch of the website is touched: a tag alone is pushed | To put the workflow into the website, as the guide has it | Whether the build that was started went well |
| A sermon that was taken down and is still up ends the run as a failure (`making.have_it_built`) | To build by hand where nothing starts it | A website that nobody builds for months, while nothing was taken down |
