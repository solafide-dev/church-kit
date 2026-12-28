# The provider podcast

Reads a podcast's public feed: the list of episodes, and an episode's sound. It cannot post.

<!-- church: outside, git -->
```console
$ churchkit provider podcast | grep -E '^  [a-z-]+ \((a program|instr)|^      \['
  feed (a program)  <- THE WAY THIS CHURCH USES
$ churchkit provider podcast --check
feed (the way chosen):
  A feed is public: there is nothing to sign in to. No feed's address is set (`feed`), so none was read.
```

| Action | Tool |
| --- | --- |
| `importing.list` | `import-podcast`; and `runner.fill_from_feed` after `churchkit go` |
| `importing.fetch` | `fetch-recording`, for a sermon whose sound is at the podcast |

One way, `feed`, and no key. With no address it is `set up` in the list, and its check ends with 0 and says that nothing was read. `import-podcast` needs the setting, and stops without it.

`runner.fill_from_feed` runs at the end of each `churchkit go`. For a sermon that is on Spotify and has no sound file with an address, it reads the feed, finds the episode **by its title**, and among several takes the one nearest to the sermon's date. An episode whose title was changed at Spotify is not found.

A feed that cannot be read fails a start with a job for the agent, and nothing is brought in.

## Who makes sure

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| An episode that is known is not brought in again (`runner._find`) | To repair the address of the feed | Whether the feed is the church's own |
| Only an address beginning with http is opened (`_web` in `providers/podcast/provider.py`) |  | Two sermons with one title |
