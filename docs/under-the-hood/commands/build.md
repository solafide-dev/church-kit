# `churchkit build`

The name that `churchkit make website` had before version 0.8. It still works, and says so.

<!-- church: outside, git -->
```console
$ churchkit build --quick
note: `churchkit build` is `churchkit make website` since version 0.8.
built 1 sermon pages (1 with transcripts) -> /home/you/church/dist
$ churchkit --help | grep -c "^    build"
0
[exit 1]
```

It is not in the list that `churchkit --help` prints. `cli.cmd_build` writes the note on the error stream and calls `making.make` as [churchkit make](make.md) does, with the same two options, `--base` and `--quick`. All that is said there of the
website holds here.

**For an agent:** never reach for it. It is there for a script that a church wrote before 0.8.

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| The same website comes out as by `churchkit make website` (one function) | To use the new name (a note) | Whether a script still uses the old one |
