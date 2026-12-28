# What was agreed to, and a change that waits

From the first admin on, the kit works by the flows, settings and people that somebody said yes to, and not by what the files say now.

## Two copies

What is written stands in `flows/`, `config/`, `church.toml` and `data/people/`. What counts stands in `data/agreed/`:

| File | Holds |
| --- | --- |
| `data/agreed/table.json` | the table, `config/requests.toml`, and that the church has an admin at all |
| `data/agreed/flows/NAME.json` | a flow's values |
| `data/agreed/settings/NAME.json` | a file of settings, or a prompt of the church's own. Without `[setup]` |
| `data/agreed-NAME.json` | the same for the website's settings (`agreed.WEBSITE`) |
| `data/agreed/people/ID.json` | titles, and marks of names and ways |
| `data/agreed/words/TIME.json` | one word: who, by which way, what they said, to what |

They are values, so a comment or another order of lines is no change.

```mermaid
flowchart TD
  E["A file is changed"] --> D{"Same values?"}
  D -->|"yes"| N["Nothing waits"]
  D -->|"no"| W["Waits. The old counts"]
  W -->|"yes"| T["The new counts"]
  W -->|"--refuse"| B["File put back"]
  W -->|"changed again"| W
```

## How the old goes on

<!-- church: elders -->
<!-- hidden: churchkit start sunday --date 2027-01-03 --title "Saved by Grace" --passage "Ephesians 2:8" --speaker "Pastor Tom"
churchkit go -->
```console
$ sed -i '/^\[steps.approve\]/,/^after/d; s/after = \["approve"\]/after = ["draft"]/' flows/sunday.toml
$ grep -c pause flows/sunday.toml
0
[exit 1]
$ churchkit next | grep -A 1 'approve:\|waits for a yes'
  ready   approve: a pause for a person. Can this sermon go out like this?
            for you, and not to be sent: ask on Monday morning.
--
a change waits for a yes: the flow “Sunday”. Until then everything goes on as it was agreed to last. `churchkit agree` says what each is, and whom to ask
$ churchkit agree | sed -n '3,7p'
1. The flow “Sunday”
   - “Can this sermon go out like this?” goes away.
   - “Print a draft” comes after: “Print a draft”. Before, it came after: “Can this sermon go out like this?”.
   More than who is asked is different, so they have to have seen it before their yes counts: churchkit map sunday --was agreed
   whose yes: Ada Vale (chat)
```

The pause is out of the file, and it holds all the same. `flows.every` goes through `agreed.flows_in_force`, and each file of settings through `agreed.in_force`. A flow whose file was deleted goes on too.

`agreed.changes` compares everything on each call where one of the files has another time or size. The table is compared line by line, people one by one, and the rest file by file: one yes covers all that is different in a file.

## A new flow

There is no old one to go on with, so it is held until the yes (`agreed.stops`). A run can be begun; no step of it is ready.

## What does not wait

- **`config/data.toml`, where things are kept.** It counts at once: `contracts.kept` reads the file itself. The kit says that the change waits, and then does what it says:

<!-- church: elders -->
```console
$ printf '[kept]\nperson = "machine"\n' > config/data.toml
$ churchkit people
The church has its people kept somewhere else now (config/data.toml), and they were not moved: churchkit migrate
$ churchkit agree --refuse 1 --by ada-vale --way chat --words "No, leave them."
The church has its people kept somewhere else now (config/data.toml), and they were not moved: churchkit migrate
[exit 1]
$ churchkit migrate | grep people
move data/people/ada-vale.json to where the church has the type 'person' kept
move data/people/john-carter.json to where the church has the type 'person' kept
move data/people/mia-lund.json to where the church has the type 'person' kept
move data/people/paul-reed.json to where the church has the type 'person' kept
move data/people/tom-hale.json to where the church has the type 'person' kept
$ churchkit people | tail -n 1
a change waits for a yes: the settings for where things are kept. Until then everything goes on as it was agreed to last. `churchkit agree` says what each is, and whom to ask
```

The no could not be taken before `churchkit migrate`, and that had moved everybody already.

- **`custom/` and `resources/`.** A tool, a check, a prompt or a task of the church's own is used as it is written. A flow that nobody changed does something else when its tool is changed.
- **`design/`,** which has a yes of its own.
- **What is under `[setup]`** in a file of settings: "this was seen to work".
- **`at_once`** on a person.
- **An order of service**, with who serves, and any sermon's data.

## The yes that is given with the request

`people add`, `people change`, `people remove` and `churchkit remind` take `--by`, `--way` and `--words`, and write the yes in the same go (`agreed.take_at_once`). It is meant for what was just asked for. With `remind` it is that one flow. With `people` it is every change of people that waits: see [`churchkit people`](commands/people.md#somebody-more).

## Lost, or changed by hand

`agreed.lost` looks whether the table is there, and whether there is reason to think that it was. If so everything stops, since anybody could be made admin otherwise. But the files are plain files. Whoever writes in them has agreed to it, and no command notices:

<!-- church: elders -->
```console
$ sed -i 's/"elder"/"deacon"/' data/agreed/people/paul-reed.json data/people/paul-reed.json
$ churchkit agree
Everything is as it was agreed to.
$ churchkit people | grep paul
paul-reed: Paul Reed (deacon), email (not tried yet: email)
$ grep -l deacon data/agreed/words/* | wc -l
0
```

`agreed.words` can read every word that was given; no command compares them with what counts. Git has who saved the files, and when.

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| A changed flow or setting has no effect before a yes, but for those above (`agreed.flows_in_force`, `agreed.in_force`) | To say each change to the person in a sentence | That they were told |
| Only the word of one who may (`agreed.agree`) | To give the person's own words | That the words mean this change |
| Without `data/agreed/` nothing goes on (`agreed.lost`) | To bring back the last that was saved | An edit of `data/agreed/` itself |
| A change is named by `churchkit next`, `churchkit flows`, `churchkit people` and `churchkit clips` (`agreed.in_short`) | To run `churchkit agree` | How long it waits. Nothing presses for it |

**Belongs with:** [`churchkit agree`](commands/agree.md), [`churchkit may`](commands/may.md); [The owner and the admins](owner-and-admins.md).
