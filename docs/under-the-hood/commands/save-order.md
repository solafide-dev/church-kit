# `churchkit save-order`

Keeps the order of one service under a name, for others to begin from.

## When to reach for it

When a church says "do it like this again next time". To begin a service from one, `churchkit start` on a flow whose first tool is `service-from-saved-order`. To change one line of a saved order, `churchkit set saved-order/ID lines '[...]'`.

Afterwards there is a record of the type `saved-order`. No command lists them: `ls data/saved-orders/`, or `churchkit show saved-order/ID`.

## What it does

`cmd_save_order` in `kit/cli.py` reads the service, takes out what was of that day (`services.to_save`) and writes `data/saved-orders/<name>.json`.

- Always taken out: the sermon's title, passage and preacher; notes; what was sung.
- With `--bare`, also the songs and readings and who leads them, on each line that has a label of its own.
- Never taken over: the service's notes, its season and theme, who serves.

<!-- church: data -->

```console
$ churchkit save-order 2027-01-03 "First Sunday" --bare
saved-order/first-sunday: 5 lines, from service/2027-01-03-morning-worship. A service begins from it in a flow whose first step is the tool `service-from-saved-order`. To change a line: churchkit set saved-order/first-sunday lines '[...]'
$ churchkit show saved-order/first-sunday
saved-order/first-sunday: First Sunday
  name          First Sunday   [person]
  time          10:00   [person, kit 0.12.0]
  lines         [{"label": "Welcome", "led_by": "Sam Reed"}, {"label": "Opening song", "kind": "song"}, {"label": "Scripture reading", "kind": "scripture"}, {"label": "Sermon", "kind": "sermon"}, {"label": "Closing song", "kind": "song"}]   [person, kit 0.12.0]
$ written
+ data/saved-orders/first-sunday.json
  work/_kit/locks/ (lock files)
```

The lines count as a person's word, whoever typed the command.

**A name that is there already is written over,** whatever its capitals, and the message is the same as for a new one:

```console
$ grep -c '"title"' data/saved-orders/morning-worship.json
2
$ churchkit save-order 2027-01-03 "MORNING WORSHIP" --bare
saved-order/morning-worship: 5 lines, from service/2027-01-03-morning-worship. A service begins from it in a flow whose first step is the tool `service-from-saved-order`. To change a line: churchkit set saved-order/morning-worship lines '[...]'
$ grep -c '"title"' data/saved-orders/morning-worship.json
0
[exit 1]
```

A line of the record's history says that `lines` changed, without the old ones. Git has them, if they were saved.

## When it refuses

```console
$ churchkit save-order 2026-12-20 "First Sunday"
No order of service's id contains '2026-12-20'.
[exit 1]
```

It needs no yes, extra or network. Run twice, it writes the same again. The record is written whole or not at all.

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| A sermon's title and preacher do not come along into other weeks (`services.to_save`). | Nothing. | That the name is not another order's. |

Belongs with: [songs](songs.md), [Songs and services](../songs-and-services.md).
