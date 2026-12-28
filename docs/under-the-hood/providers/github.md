# The provider github

The church's private repository: sending what changed, and bringing in what others saved.

<!-- church: outside, git -->
```console
$ churchkit provider github | grep -E '^  [a-z-]+ \((a program|instr)|^      \['
  git-push (a program)  <- THE WAY THIS CHURCH USES
      [done] git is installed
      [done] `git push` to the church's repository works from this machine
  token (a program)
      [done] git is installed (it is only used to see what has changed)
      [TO CONFIRM] The token can write to the church's repository
  built-in (instructions for the agent, providers/github/built-in.md)
      [TO CONFIRM] The agent has sent a change through its built-in connection, pictures and a removal included, and the repository shows it
$ churchkit provider github --check
git-push (the way chosen):
  `git push` to /home/you/github.git would be accepted (nothing was pushed)
```

| Action | Used by |
| --- | --- |
| `repository.send` | [churchkit save](../commands/save.md), and the tool `save` |
| `repository.fetch` | [churchkit pull](../commands/pull.md) |

Its settings `upstream`, `look_for_updates` and `hold` are about new versions of the kit, and not about this repository.

[Saving, and GitHub's own runs](../saving.md) compares the three ways. What the program does besides:

- `repository` finds the name in the settings, or in the address of `origin`.
- `saves_where_it_was_asked` stops where git would push to another repository than the one that is asked about.
- `send` puts files into one tree, up to 3 million letters in a request, and compares what arrived by its name in git.
- `reading.py` beside it makes the same commits here as GitHub has. A commit that cannot be made the same is refused.

The check of `git-push` is a push with `--dry-run`. The check of `token` reads the repository, and prints `can write`. **With `can write: no` it still ends with 0.**

## Who makes sure

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| A save goes to the repository that was asked about (`saves_where_it_was_asked`) | With `built-in`: all of it | Whether two agents work on the same thing |
| What was saved there meanwhile is not written over | To settle clashes by hand with git | When the token runs out |
