# `churchkit agree`

What was changed that takes an admin's yes, and the yes or the no itself.

Reach for it after changing a file in `flows/` or `config/`, `church.toml`, or somebody's titles or ways; and when any command ends with "a change waits for a yes". It is not for a question at a pause (`churchkit answer`) and not for a design (`churchkit design`).

Afterwards the agent knows each change in words, by number, with whose yes it takes. Once the yes is written down, the change counts.

The code is `people_commands.cmd_agree`, over `agreed.show` and `agreed.agree`. How it works as a whole is in [What was agreed to](../what-was-agreed-to.md).

## What it reads and writes

| File | Without `--by` | With `--by` |
| --- | --- | --- |
| `flows/*.toml`, `config/*.toml`, `config/*.prompt.md`, `church.toml`, the people | read | read; with `--refuse` written back |
| `data/agreed/` and `data/agreed-NAME.json` | read | what was agreed to, and a word in `data/agreed/words/` |
| `work/_kit/agree.json` | written: what was shown, by a digest of each | read |
| `flows/*.md` | | written again (`flows.write_pages`), but not with `--refuse` |
| `work/_kit/refused/` | | with `--refuse`: the file as it was |

## Options

| Option | Does |
| --- | --- |
| (none) | shows what waits |
| `--by WHO --way WAY --words "..."` | takes the yes of that person, by a way of theirs, in their words |
| `--only 1,3` | a yes to these alone, by the numbers that were shown last |
| `--refuse 2` | a no to these: the file is put back |

## Showing, and a yes

<!-- church: elders -->
```console
$ churchkit agree
Everything is as it was agreed to.
$ printf 'routine = "email"\n' > config/notify.toml
$ sed -i 's/^after = \["draft"\]/after = ["draft"]\nwho = { person = "Mia Lund" }/' flows/sunday.toml
$ churchkit agree --by ada-vale --way chat --words "Mia looks at it, and email me."
These 2 changes do not count yet. Until the yes is written down, everything goes on as it was agreed to last. Each can be taken or refused by itself.

1. The flow “Sunday”
   - “Can this sermon go out like this?”: Who says yes. Before: any elder says yes. After: Mia Lund says yes.
   whose yes: Ada Vale (chat)

2. New settings for how the church is told things
   - routine: "email" is new.
   whose yes: Ada Vale (chat)

Did Ada Vale ask you for this, in words of their own? Then those words are the yes, and it is only not written down yet. Do not ask "is this what you want?". Run this now, with what they wrote:

yes to all:  churchkit agree --by ada-vale --way chat --words "..."

Is there something in it that they did not ask for, or did nobody ask? Then tell them in a sentence for each what will be different, and not the lines of a file, and wait for their answer. If you are talking with Ada Vale, ask here: what they say in your chat counts (--way chat). Only what they really wrote goes in --words.

yes to some: churchkit agree --only 1,3 --by ada-vale --way chat --words "..."
no:   churchkit agree --refuse 1 --by ada-vale --way chat --words "..."   (that file is put back as it was)

Nothing was recorded: this is what there is to agree to now, and it had not been shown. If this is what they said yes to, run the same command again.
[exit 1]
```

Nothing was taken, since these two had not been shown. The same command a second time is taken, whether or not anybody saw the list in between:

```console
$ churchkit agree --by ada-vale --way chat --words "Mia looks at it, and email me."
agreed to by Ada Vale, by chat: the flow “Sunday”. It counts from now on
agreed to by Ada Vale, by chat: new settings for how the church is told things. It counts from now on
next: say hello to John Carter, to see that muse-network and email reaches them: churchkit people hello john-carter
next: say hello to Paul Reed, to see that email reaches them: churchkit people hello paul-reed
next: say hello to Tom Hale, to see that email reaches them: churchkit people hello tom-hale
$ cat data/agreed/words/2026-12-28*
{
 "at": "2026-12-28T15:04:00+00:00",
 "by": "Ada Vale",
 "way": "chat",
 "words": "Mia looks at it, and email me.",
 "to": [
  "flow sunday",
  "setting config/notify.toml"
 ]
}
$ written | grep -v words
+ config/notify.toml
~ data/agreed/flows/sunday.json
+ data/agreed/settings/config-notify.toml.json
~ data/people/ada-vale.json
~ flows/README.md
+ flows/sunday.md
~ flows/sunday.toml
+ work/_kit/agree.json
  work/_kit/locks/ (lock files)
```

`agreed._picked` compares a digest of each change with what `work/_kit/agree.json` says was shown. That is a guard against a file that changed after it was shown. Shown means printed for the agent, and not seen by a person.

## Some, and a no

```console
$ printf 'routine = "chat"\n' > config/notify.toml
$ printf 'title = "Deacons"\non = "church"\n[steps.ask]\npause = "Is the hall ready?"\n' > flows/hall.toml
$ churchkit agree | grep '^[0-9]'
1. The flow “Deacons” is new
2. The settings for how the church is told things
$ churchkit agree --refuse 2 --by ada-vale --way chat --words "No, keep email."
refused by Ada Vale, by chat: the settings for how the church is told things. config/notify.toml is as it was agreed to again
still waiting for a yes: the flow “Deacons” is new
next: say hello to John Carter, to see that muse-network and email reaches them: churchkit people hello john-carter
next: say hello to Paul Reed, to see that email reaches them: churchkit people hello paul-reed
next: say hello to Tom Hale, to see that email reaches them: churchkit people hello tom-hale
$ cat config/notify.toml
routine = "email"
$ churchkit agree --only 1 --by ada-vale --way chat --words "Yes to the hall."
agreed to by Ada Vale, by chat: the flow “Deacons” is new. It counts from now on
next: say hello to John Carter, to see that muse-network and email reaches them: churchkit people hello john-carter
next: say hello to Paul Reed, to see that email reaches them: churchkit people hello paul-reed
next: say hello to Tom Hale, to see that email reaches them: churchkit people hello tom-hale
```

The numbers are those of the last list that was printed, and stay so after some were taken.

`agreed._put_back` looks in git for the last saved file that fits what was agreed to, back over 60 commits. Where there is none, as here, it writes the values out again without the comments.

**`--refuse` with nobody's word** shows the list, refuses nothing, and ends with 0:

```console
$ printf 'routine = "chat"\n' > config/notify.toml
$ churchkit agree --refuse 1 | head -n 4
This change does not count yet. Until the yes is written down, everything goes on as it was agreed to last.

1. The settings for how the church is told things
   - routine: "email" is now "chat".
$ cat config/notify.toml
routine = "chat"
```

## Whose yes

```console
$ churchkit agree --by john-carter --way email --words "Fine by me"
John Carter may agree to none of this. To change a setting: Ada Vale (chat).
[exit 1]
$ churchkit agree --by ada-vale --way email --words "Fine by me"
Ada Vale is not written down with the way 'email', so an answer by it is not taken. Their ways: chat.
[exit 1]
$ churchkit agree --by ada-vale --way chat --words " "
Give what they said, in their own words: --words "..."
[exit 1]
$ churchkit agree --by ada-vale --way chat --words "Fine, call 555-010-0200"
Their words have a phone number in them, and they are kept. Write [left out] in its place, and the rest as they said it.
[exit 1]
```

Somebody's own ways are an exception: the person may say yes to a change of them, by a way that they had before (`agreed.Change.only_ways`).

## When it stops

| Exit | When |
| --- | --- |
| 0 | the list; nothing to agree to; a yes or a no taken; no admin yet |
| 1 | not shown as it is now; not theirs; not by a way of theirs; no words; an address or a number in them; a wrong number; `--only` and `--refuse` together; nobody would be left who may change the table; people kept somewhere else and not moved |

Where some of the changes are theirs to say and others are not, it takes the ones it can, says "not theirs to say, so it still waits" of the rest, and ends with 0.

## Twice, and broken off

A yes twice: the second finds nothing to agree to. It is all under `records.BOOKS`. Each thing agreed to has a file of its own, each written whole; the word comes after them and `table.json` last (`agreed._write`). Broken off in between, those that were written count, those that were not still wait, and the word may be missing.

## What the agent is told next

To ask nobody again who asked for this already; else to say it in a sentence for each, and to wait. Then the commands, whole. After a yes, up to five people whose ways are untried, each with `churchkit people hello`. They come after every yes, whatever it was about, until they have answered.

Not said: that a change of `config/data.toml` counts already ([What was agreed to](../what-was-agreed-to.md#what-does-not-wait)).

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| Only one who may, by a way of theirs (`agreed.agree`) | Not to ask again where the request was the yes | Whether the words are about these changes, or are a yes |
| What is taken is as it was printed last (`agreed._picked`) | To tell the person each thing that will be different | That anybody but the agent saw the list. The second try goes through |
| Each word is kept, with the time, the way and what it was to (`agreed._word`) | To give only what they really wrote | That they wrote it |
| No address or known form of a phone number is kept in it (`asking.no_address`) | To leave out others | Numbers in other forms |

**Belongs with:** `churchkit people`, `churchkit map FLOW --was agreed`, `churchkit flows`; [What was agreed to](../what-was-agreed-to.md), [The owner and the admins](../owner-and-admins.md).
