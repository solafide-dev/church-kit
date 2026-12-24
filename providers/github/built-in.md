Use the connection to GitHub that your own product gives you. The church's repository is
`$repository` (left empty, it is the `origin` of this folder), and the branch is
`$branch`.

A built-in connection often sends less than git does. Before you rely on it, know what
yours does with: a file that is not text (a sermon's picture), a file that was removed,
a file that was renamed, and more than a few hundred files at once. If it cannot send
any one of those, this is the wrong way in for this church: tell the church, and set up
the way "token" instead.

## repository.send

1. Run `git status --porcelain -- $paths` to see what has changed. Those files, and
   only those, are what you send.
2. Make sure nobody else has saved a change since this folder was last brought up to
   date: compare `git rev-parse HEAD` with the head of `$branch` on GitHub. If they
   differ, bring them in first (`uv run kit pull` says how) and start again.
3. Send every changed file, and every removal, as **one** saved change, with the
   message you were given.
4. Bring this folder level with what you sent: `git fetch origin $branch`, then
   `git reset <the saved change>`. `git status` must then show nothing waiting.

Hand back the name of the saved change. If nothing had changed, say so and send nothing.

## repository.fetch

1. Compare `git rev-parse HEAD` with the head of `$branch` on GitHub. If they are the
   same, there is nothing to bring in.
2. Try `git fetch origin $branch`. If git here can read the repository, run
   `git pull --rebase --autostash origin $branch`, and you are done.
3. If it cannot (the repository is private, and git here has no key), read each file that
   changed since through your own connection and write it here, and remove each one that
   was removed. Do not write over a file `git status` shows as changed here: stop and say
   which it is. A machine in this position is better served by the way "token", which
   reads and sends.

## Check

Change one line in `agent/log/`, add a small picture under `resources/`, and remove a
file you added for the purpose. Send them as above. Open the repository on GitHub and
confirm that all three are as you left them, in one saved change. Then remove what you
added, the same way.
