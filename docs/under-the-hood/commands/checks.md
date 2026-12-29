# `churchkit checks`

Lists the rules that sermons are held to beside what the kit always checks, and whether each is on. It does not run them.

## When to reach for it

To see which rules of the church's are in force, or whether a file in `custom/checks/` was understood. To hold the sermons to them, [check](check.md), without the s.

Afterwards you know the names and states. You do not know whether any sermon breaks one.

## What it does

`cmd_checks` in `kit/cli.py` prints `rules.every`: each file in `checks/` (the kit's, off until `config/<name>.toml` says `on = true`) and in `custom/checks/` (the church's, always on). It writes nothing.

<!-- church: data -->

```console
$ churchkit checks
posted-everywhere            off           Every sermon is posted everywhere
custom-has-a-passage         error         Every sermon has a passage

A check that is off comes with the kit; `on = true` in config/<name>.toml turns it on (docs/checks.md).
A check of the church's own is a file in custom/checks/ (docs/custom.md).
$ printf 'on = true\n' > config/posted-everywhere.toml
$ churchkit checks | head -2
posted-everywhere            has problems  Every sermon is posted everywhere
    is on, but config/posted-everywhere.toml does not say where the church posts. Add a line like: places = ["youtube", "podcast"]
$ printf 'on = true\nplaces = ["facebook", "youtube"]\n' > config/posted-everywhere.toml
$ churchkit checks | head -1
posted-everywhere            warning       Every sermon is posted everywhere
$ churchkit check | grep posted-everywhere
warning: data/sermons/2026-12-20-the-good-shepherd.json: is not posted to youtube (posted-everywhere: Every sermon is posted everywhere)
```

A rule with a problem is not run (`rules.run`), and [check](check.md) reports the problem as an error.

It has no options, always ends with 0 (also where a rule has problems), needs nothing, and can be run any number of times.

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| A rule that is not understood is said to have problems and is an error of `churchkit check`. | Nothing. | Whether a rule says what the church meant. |

Belongs with: [check](check.md), [The checks](../checks.md), [A church's own](../own-types-and-tools.md).
