"""Under the hood, kept true: every `console` block of docs/under-the-hood/ is run in a made-up church, and what the
page says comes out has to be what comes out.

    uv run python -m tests.hood docs/under-the-hood/commands/next.md            is the page true? Prints what differs
    uv run python -m tests.hood --write docs/under-the-hood/commands/next.md    put what comes out into the page
    uv run python -m tests.hood --try small                                     a church to look around in, with the same clock
    uv run python -m tests.hood --index                                         write docs/under-the-hood.md, which lists every page

A page begins with `# Title` and one line that says what it is about: that is how the list of pages is made. A name in backticks is held
to the code: a path (`kit/runner.py`), and a function, class or constant by its file (`runner.go`, `runner.Job.tell`, `flows.LAST`).
Every page has a table with the three columns: What the code makes sure of | What the kit only asks of the agent | What nobody checks.
tests/test_under_the_hood.py runs all of it.

How a page is written:

    <!-- church: small -->                       a fresh copy of tests/hood/churches/small/, with the whole kit in it. Every page begins with one;
                                                 another one further down begins afresh. Add `, git` for a repository with a remote on this machine,
                                                 and `, at 2027-01-02 09:00` for another day (it is 2026-12-28 15:00 in UTC else, a Monday)
    <!-- hidden: churchkit go -->                run, and not shown. One command to a line. Say on the page what was done, where it matters
    <!-- clock: +3 days -->                      the time goes on: minutes, hours, days
    ```console
    $ churchkit next                             run as it stands, by sh, at the top of the church's folder, in the page's order
    what it printed                              written by --write, never by hand
    [exit 1]                                     written where a command ended with anything but 0
    ```

A church with a file `like` in it, that names another, has all that the other has and its own over it.

`$ cat FILE`, `ls`, `sed -n` and so on are the machine's own. A command goes on over a line that ends in `\\`; the lines of a
<<'END' go below it as they are. Files a page needs that are no church's stand in tests/hood/given/, in the shell as $GIVEN. Three
more words are made for these pages, and a page that uses one says so:

    $ written        the files made (+), changed (~) and gone (-) since `written` was last asked, or since the church was made.
                     The kit's own folders are left out, and locks are one line
    $ opened         the church's files that the last churchkit command opened to read, folders in one line each
    $ churchkit ...  is `python -m kit` here: ./churchkit's own way to uv is not run

Each command is one minute after the one before, by a clock that the kit is given in place of the machine's. There is no network,
no uv, no key, no git name but the made-up one. A word of seven or more of the digits and the letters a to f (a commit, a digest, also a
number that long) is not compared, since it changes with the kit; everything else is.
"""
