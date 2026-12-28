# The sermon website, from the data to online

What is on it, who makes it, how it gets to GitHub Pages, and how the kit finds out whether a page is live.

## Three repositories at the most

| Repository | Who can read it | What is in it |
| --- | --- | --- |
| The church's own | those the church lets in | everything in `paths` |
| The website's | anyone | the finished pages, on the branch `site`, one commit |
| The church's main website, if the sermon pages are inside it | as the church has it | not the kit's |

## From a save to a page

```mermaid
flowchart TD
  A[save] --> B{a file it is<br>made from?}
  B -- no --> N[no run]
  B -- yes --> C["for_github.py:<br>send, here, nothing"]
  C -- nothing --> N
  C -- send --> D[churchkit check]
  D -- error --> X[stops: the old<br>website stays]
  D --> E[make website]
  E --> F[send, with the key]
  F --> G[branch site]
  G --> H[GitHub Pages<br>serves it]
```

`.github/workflows/site.yml` begins when a push to `main` changes one of the paths it lists, or when somebody presses **Run workflow**. It has no clock. First, before anything is installed, `for_github.decide` says what is to be done:

| `made_by` | A repository in `config/github-pages.toml` | The church's own is private | What it does |
| --- | --- | --- | --- |
| `agent` | any | any | nothing |
| `github` | yes | any | `send`: makes it and sends it |
| `github` | no | yes | nothing, and says to run `churchkit setup website` |
| `github` | no | no | `here`: serves it from the church's own repository, as before 0.8 |

"Nothing" is a run that went well: green in GitHub's list, with the reason in its summary. Nobody is told.

<!-- church: outside, git -->
```console
$ PRIVATE=true python3 kit/for_github.py
The website has no repository of its own yet, and GitHub serves none from a private one. Run `churchkit setup website` in the church's folder.
$ PRIVATE=false python3 kit/for_github.py
The website is served from this repository, until it has one of its own (`churchkit setup website`).
$ printf 'repository = "grace-chapel/sermons"\n' > config/github-pages.toml
$ PRIVATE=true python3 kit/for_github.py
The website is made here and sent to grace-chapel/sermons.
$ echo 'made_by = "agent"' >> config/make-website.toml
$ PRIVATE=true python3 kit/for_github.py
The church's agent makes and sends the website (made_by = "agent" in config/make-website.toml), so there is nothing to do here.
```

**When that run fails, only GitHub knows.** Its email goes to whoever saved, by GitHub's own settings, which may be an agent's account. No command of the kit asks GitHub how the run went. `churchkit show` asks the website, and says "not yet" as it would two minutes after a save.

## Which sermons are on it

`records.is_public`: `public` is true on the record, it has a title and a date, and there is something to play or a transcript to read (the setting `readable`).

`public` is written by `records.settle_public` whenever a record is saved. It goes by the pauses of the flows the sermon is on (`flows.kept_back`), and by a person's word, which stands above it.

- A yes lets the page out **at once**, also when the sermon has a [day](days.md) for its posts.
- Once a sermon plays somewhere, its page stays when what was approved changes. While it can only be read, it comes off until there is a new yes.
- A sermon on no flow is public as soon as it has what a page needs.

## What is on a page

The pieces in `reads` in `tools/make-website/tool.toml`, and those of the church's own `blocks`. `load` in `tools/make-website/build.py` takes the notes and the history off before a template sees the record.

**The whole transcript is there, not the sermon's part alone.** Where the recording is of a whole service, what was said before and after the sermon is folded away on the page, and is in its source for anyone:

```console
$ sed -i 's/"start": 0,/"start": 70,/; s/"end": 204.0/"end": 146.0/' data/sermons/2026-12-20-the-vine.json
$ churchkit make website --quick
built 1 sermon pages (1 with transcripts) -> /home/you/church/dist
$ grep -c "Good morning, church" dist/sermon/2026-12-20-the-vine/index.html
1
```

A prayer for somebody by name in the same recording would be there too.

## Sending it

`_send` in `providers/github-pages/provider.py`:

1. reads the branches `site`, `main` and `master` of the website's repository;
2. stops if a machine saved the church's own work there (`saved_here`), or if it holds something that is no website;
3. stops if there are far fewer sermons than before (`live.fewer`);
4. compares file by file, and sends nothing when nothing is different, **the search index left out** ([churchkit send](commands/send.md) shows what follows from that);
5. pushes one commit with no parent in place of the last one, and only if the branch is where it was seen (`--force-with-lease`).

Because each website has no history, a page that is taken down is gone from the repository's branch. GitHub may still have the old commit by its number for a time. How long is not established here.

## Is it live?

Every website carries `made.json`: for each sermon a digest of what its page shows (`live.page`), and since when it was there like that. `churchkit show SERMON` fetches it from the website and compares:

| It says | It means |
| --- | --- |
| `yes, as it is now, since …` | the digest is the same |
| `yes, as it was on …` | there, and older than the record |
| `not yet` | may be shown, and is not there |
| `not known` | the website could not be asked from this machine |

```console
$ churchkit show 2026-12-20-the-vine | grep -A1 "on the website"
  on the website: yes, to read (nowhere to play yet)
  live: not known: https://sermons.example.com could not be reached from this machine ([Errno 111] Connection refused). That says nothing about the page: look at it in a browser. An agent's machine may have to be allowed to reach that address
```

## In the church's own website

With `inside` set, the same build also writes the pages without a frame to `dist/inside/`, for the church's main website to take in when it is next built. `making.have_it_built` starts that build by [church-website](providers/church-website.md), where a way is set.
Then the kit looks for sermons that were taken down and are still up there, and ends the run as a failure when it finds one, since nobody reads a run that went well.

With `moved = true` each old page leads to the new one. `live.too_early` stops that while the new pages cannot be seen.

## Who makes sure

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| No page for a sermon that waits for its yes (`records.settle_public`) | With `made_by = "agent"`: to make and send it at all | Whether GitHub's run went well |
| A folder with an error is not published (`site.yml` runs the check) | To look at the page | What was said before and after a sermon, and is on its page |
| A machine that saves to the wrong repository is found at the next sending (`saved_here`) | To tell the church that a page is live only when `churchkit show` says so | Addresses and names in a summary |
