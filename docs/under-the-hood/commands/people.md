# `churchkit people`

Who is written down, what they are, how each is reached, and the first admin.

Reach for it when somebody is named, joins, leaves, gets a new address or title, or says how they want to be asked. Not for who serves on one day (`churchkit serving`), not for what somebody may do (`config/who-may.toml` and `churchkit may`), and not to ask anybody anything (`churchkit ask`).

Afterwards the agent knows the person's id, which every `--by`, `--of` and `--to` takes, and whether what it wrote counts yet.

The code is `kit/people_commands.py` (`people_commands.cmd_people` and one function for each part) over `kit/people.py` and `kit/agreed.py`.

## The parts

| Part | Function | Writes |
| --- | --- | --- |
| (none) | `people_commands._list` | nothing |
| `add NAME` | `people_commands._add` | the person; with the first admin, all of `data/agreed/`; with `--by`, the word |
| `change WHO` | `people_commands._change` | the person; with `--by`, the word |
| `show WHO` | `people_commands._show` | nothing; prints addresses |
| `hello WHO` | `people_commands._hello` | with `--answered`, a line in the person's history |
| `remove WHO` | `people_commands._remove` | deletes the person's file; with `--by`, the word |
| `take-in FILE` | `people_commands._take_in` | one file for each new person |
| `everyone [WORDS]` | `people_commands._everyone` | nothing; prints addresses |
| `admin WHO` | `people_commands._admin` | the person, `data/agreed/`, and with `--instead-of` a heading in `agent/decisions.md` |

A person is `data/people/ID.json`, or `work/person/ID/record.json` where `config/data.toml` has `person = "machine"` under `[kept]`. Each write is made by `records._write`: to a temporary file that then takes the name of the real one.

## Options

| Option | On | Does |
| --- | --- | --- |
| `--title T` | add, change | adds a title; once for each |
| `--no-title T` | change | takes one off |
| `--reach WAY=WHERE`, `--email A` | add, change, admin | a way, in the order it is to be tried. On `change`, one that is there is replaced |
| `--no-reach WAY` | change | takes a way off |
| `--also N`, `--no-also N` | add, change | another name they go by |
| `--name N` | change | a new name. The id stays |
| `--at-once`, `--one-by-one` | change; add has only the first | ask by all ways together, or in order. Needs nobody's yes, though the line about a yes is printed when something else about people waits |
| `--owner` | add, change | whoever writes in the agent's own chat is this person. Taken off whoever had it |
| `--by`, `--way`, `--words` | add, change, remove | an admin asked for it, and this is their yes. All three, or none |
| `--private` | add | the agent opened the repository signed in to nothing, and could not see it. It has no effect on the first person ([below](#the-first-person)) |
| `--way W`, `--answered W` | hello | one way alone; an answer came by it |
| `--instead-of WHO`, `--why` | admin | an admin who takes a place without anybody's word |

## The first person

<!-- church: small -->
```console
$ churchkit people
Nobody is written down yet. Ask the person you are talking with, once: what name they go by, and how they like to be reached (this chat, email, Muse Network, or several at once).
They are the first admin, whose word counts for how things are set up:
  churchkit people add "NAME" --title admin --reach chat --email ADDRESS --at-once
If they would rather not, that is fine: write it in agent/decisions.md, and don't ask again. docs/people.md says what it is for.
$ churchkit people add "John Carter" --title elder --email john@example.org
The first person to be written down is the church's admin, with a way to reach them, since every change after that takes the word of one: churchkit people add "John Carter" --title admin --reach chat
[exit 1]
$ churchkit people add "Ada Vale" --title admin --reach chat
Nobody was written down yet: the kit could not see whether the church's repository is private, and people's addresses go in it.
Do this one thing: open the church's repository at GitHub in a browser window where nobody is signed in. If it says "404" or "not found", it is private: run the same command again with --private.
If the page opens, anyone can read it. Then make it private first (docs/saving.md).
[exit 1]
```

The last one stopped because `people.make_sure_private` could not see whether the repository is private. It asks the provider that the tool `save` uses. "Private" lets it through. "Public" stops it, whatever is said. "Cannot tell" is let through by `person = "repository"` in `config/data.toml`, or by anybody being written down already.

The message says to run it again with `--private`. For the first person that does not work:

```console
$ churchkit people add "Ada Vale" --title admin --reach chat --private
Nobody was written down yet: the kit could not see whether the church's repository is private, and people's addresses go in it.
Do this one thing: open the church's repository at GitHub in a browser window where nobody is signed in. If it says "404" or "not found", it is private: run the same command again with --private.
If the page opens, anyone can read it. Then make it private first (docs/saving.md).
[exit 1]
```

`people.add` takes `--private` and goes on, and then `records.save` asks `people.make_sure_private` a second time, without it. The line in `config/data.toml` is what helps, and the message does not name it:

```console
$ printf '[kept]\nperson = "repository"\n' > config/data.toml
$ churchkit people add "Ada Vale" --title admin --reach chat
ada-vale: Ada Vale is written down
They are the church's first admin. Everything counts as it stands now; a change of a flow, a setting, a title or a way takes the word of somebody who may from here on (docs/people.md).
nobody is named for approving yet, so a pause that names nobody is passed as before. To name them, in config/who-may.toml: approve = { title = "elder" }
Nobody has seen an answer from Ada Vale by chat yet. Try it before you count on it: churchkit people hello ada-vale
Then offer a second admin, in case the first is away. They can skip it.
$ written | grep -v words
+ config/data.toml
+ data/agreed-make-website.json
+ data/agreed/flows/handout.json
+ data/agreed/people/ada-vale.json
+ data/agreed/settings/church.toml.json
+ data/agreed/settings/config-data.toml.json
+ data/agreed/table.json
+ data/people/ada-vale.json
  work/_kit/locks/ (lock files)
```

Everything in `data/agreed/` is the church's flows, settings, table and people as they stood at that moment, taken without anybody being shown them (`agreed.begin`).

## Somebody more

<!-- church: elders -->
```console
$ churchkit people
ada-vale: Ada Vale (admin), chat (not tried yet: chat). The owner: whoever writes in your own chat
john-carter: John Carter (elder), muse-network, then email (not tried yet: muse-network, email)
paul-reed: Paul Reed (elder), email (not tried yet: email)
tom-hale: Tom Hale (pastor), email (not tried yet: email)
and 1 more with no title
To show somebody who is who, and who gets asked what: churchkit map people
$ churchkit people add "Sam Oak" --title elder --email office@example.org
sam-oak: Sam Oak is written down
It counts once somebody who may has said yes to it (Ada Vale (chat)): churchkit agree
If Ada Vale asked you for this in your chat, that is the yes: run churchkit agree, and then churchkit agree --by ada-vale --way chat --words "what they wrote"
That looks like a shared inbox. Mention it to them once: anyone who reads it can answer as Sam Oak. It is their choice.
$ churchkit people add "Bea Cole" --email bea@example.org --by ada-vale --way chat --words "Add Bea Cole to the list."
bea-cole: Bea Cole is written down
agreed to by Ada Vale, by chat: Bea Cole is new, reached by email. It counts from now on
agreed to by Ada Vale, by chat: Sam Oak is new, with the title elder, reached by email. It counts from now on
Nobody has seen an answer from Bea Cole by email yet. Try it before you count on it: churchkit people hello bea-cole
$ churchkit agree
Everything is as it was agreed to.
```

**Look at what Ada's sentence did.** Sam Oak was written down by the first command with nobody's yes. The second command was about Bea alone, and it made Sam an elder. `people_commands._word_needed` gathers every change about people that waits, and hands them all to `agreed.take_at_once`. So the word that is kept for Sam is "Add Bea Cole to the list." The same happens with `change --by` and `remove --by`.

## Changing somebody

<!-- church: elders -->
<!-- hidden: churchkit start sunday --date 2027-01-03 --title "Saved by Grace" --passage "Ephesians 2:8" --speaker "Pastor Tom"
churchkit go -->
```console
$ churchkit people change john-carter --email john.new@example.org
john-carter: changed
It counts once somebody who may has said yes to it (Ada Vale (chat)): churchkit agree
If Ada Vale asked you for this in your chat, that is the yes: run churchkit agree, and then churchkit agree --by ada-vale --way chat --words "what they wrote"
Nobody has seen an answer from John Carter by muse-network or email yet. Try it before you count on it: churchkit people hello john-carter
$ churchkit people show john-carter
john-carter: John Carter (elder)
  muse-network: John C
  email: john.new@example.org   (nobody who may has said yes to this yet, so john@example.org is where they are asked)
Write no address in a note, a log or a message.
$ churchkit people change john-carter --at-once
john-carter: changed
It counts once somebody who may has said yes to it (Ada Vale (chat)): churchkit agree
If Ada Vale asked you for this in your chat, that is the yes: run churchkit agree, and then churchkit agree --by ada-vale --way chat --words "what they wrote"
Nobody has seen an answer from John Carter by muse-network or email yet. Try it before you count on it: churchkit people hello john-carter
$ churchkit people change john-carter --at-once
john-carter: nothing is different
$ churchkit people change john-carter --title elder --no-reach pigeon
john-carter: nothing is different
```

A changed address does not count until somebody has said yes to it: John is asked at the old one (`agreed._as_agreed` finds it in his history). `--no-reach` with a way that they do not have is no error.

## Trying a way

```console
$ churchkit people hello paul-reed | sed '/^### Getting/,/^## Afterwards/d'
# Say hello to Paul Reed, and wait for the answer

Send this as it stands, by each way below, and once by each:

Subject, for an email: Sermons: Can you read this?

~~~text
Hi Paul! This is the AI agent that helps Grace Chapel. I may write to you here when the church has a question for you. I have you down as an elder. If that's wrong, tell me.

Please write back a word or two, so I know this reaches you.
~~~

## Where

1. email: paul@example.org

**Look where an answer came from.** It counts only from the place written here: the address, or the connection of that name. The same name at another address is no answer, however it is signed: tell the church's admin that it came.

The addresses above are for this and nothing else: write them in no note, log, file or message.


When they have answered by email: churchkit people hello paul-reed --answered email
Where nothing comes, or it cannot be sent: tell whoever gave you this way, and ask for another. Do not count on it until an answer came. Their answer is no yes to anything.
$ churchkit people hello paul-reed --answered email
Paul Reed can be reached by email.
$ churchkit people
ada-vale: Ada Vale (admin), chat (not tried yet: chat). The owner: whoever writes in your own chat
john-carter: John Carter (elder), muse-network and email, at the same time (not tried yet: muse-network, email)
paul-reed: Paul Reed (elder), email
tom-hale: Tom Hale (pastor), email (not tried yet: email)
and 1 more with no title
To show somebody who is who, and who gets asked what: churchkit map people

a change waits for a yes: John Carter is reached by email in another place than before (`churchkit people show john-carter` says where). Until then everything goes on as it was agreed to last. `churchkit agree` says what each is, and whom to ask
```

`--answered` is taken on the agent's word. A way also counts as tried when `churchkit answer` or `churchkit agree` took something by it (`people.heard`). "Not tried yet" holds nothing up: a question goes to an untried way as to any other.

## A list

```console
$ printf 'Name,Title,Email,Shoe size\nAmy Ash,,amy@example.org,7\nJohn Carter,elder,other@example.org,9\nCy Dunn,,nowhere,8\n' > work-list.csv
$ churchkit people take-in work-list.csv
1 written down, 1 there already and left as they are
not written down:
  number 3 on the list: what is written for email is no address.
not read, since nothing uses it: Shoe size
It counts once somebody who may has said yes to it (Ada Vale (chat)): churchkit agree
If Ada Vale asked you for this in your chat, that is the yes: run churchkit agree, and then churchkit agree --by ada-vale --way chat --words "what they wrote"
[exit 1]
$ churchkit people everyone amy
No list is named, or nobody is on it. Name it in config/people.toml: from = "a file saved as .csv", or a provider that offers people.
[exit 1]
```

Somebody who is there already is left as they are, also when the list has something else. Exit 1 means that some were left out; the others are written. `everyone` reads the list that `from` in `config/people.toml` names, and keeps nothing (`people.elsewhere`).

## Taking somebody off

```console
$ churchkit people remove ada-vale
Ada Vale is the only one who may change who may do what, and there is always one. Make somebody else an admin first: churchkit people change WHO --title admin
[exit 1]
$ churchkit people remove paul-reed
paul-reed: taken off. What they said yes to stays as it was.
It counts once somebody who may has said yes to it (Ada Vale (chat)): churchkit agree
If Ada Vale asked you for this in your chat, that is the yes: run churchkit agree, and then churchkit agree --by ada-vale --way chat --words "what they wrote"
$ churchkit answer latest approve yes --by paul-reed --way email --words "Fine"
Nobody is written down as 'paul-reed'. `churchkit people` lists them; to add them: churchkit people add "paul-reed"
[exit 1]
```

Until the yes, a step that wants every elder still waits for Paul (`agreed.taken_off`), and nobody can take an answer from him, since his file is gone. The words that he gave before stay where they were given.

## An admin without anybody's word

<!-- church: elders -->
```console
$ churchkit people add "Bea Cole" --title admin --email bea@example.org --by ada-vale --way chat --words "Bea is an admin too."
bea-cole: Bea Cole is written down
agreed to by Ada Vale, by chat: Bea Cole is new, with the title admin, reached by email. It counts from now on
Nobody has seen an answer from Bea Cole by email yet. Try it before you count on it: churchkit people hello bea-cole
$ churchkit people admin mia-lund
The church has an admin, so another takes the word of one: churchkit people change WHO --title admin, and then churchkit agree.
Only where the last one has gone and cannot be asked: churchkit people admin NAME --instead-of WHO --why "what happened"
[exit 1]
$ churchkit people admin mia-lund --instead-of ada-vale --why "She moved away"
mia-lund: Mia Lund is an admin. That took nobody's word, and is written in agent/decisions.md, where whoever works here next is shown it.
Ada Vale is one still. To take the title off, with Mia Lund's word: churchkit people change ada-vale --no-title admin, and then churchkit agree
$ tail -n 6 agent/decisions.md

## 2026-12-28: Mia Lund is an admin in the place of Ada Vale

She moved away

This took nobody's word, since there was no admin left to ask (`churchkit people admin --instead-of`). Whoever reads this and did not know of it: ask.
```

The code does not look whether there is another admin who could be asked: Bea could. It asks only that both options are there. The page it writes says all the same that "there was no admin left to ask", and Ada is an admin still.

## When it stops

Exit 1, and nothing is written, for: no name; a way that no provider offers; an address with no `@`; a name that is there already; a first person who is no admin or has no way; a word of somebody who may not; one or two of `--by`, `--way`, `--words`; the last admin removed; people kept on another machine or in two places. A missing argument is argparse's, exit 2.

## Twice, and broken off

`add` twice stops at the name. `change` twice says that nothing is different. `take-in` twice adds nobody. `admin --instead-of` twice writes the heading twice.

All of it is under `records.BOOKS`, one lock for the whole church on this machine. Between the files there is no going back:

- **`add` of the first admin** writes the person, then `data/agreed/people/`, `flows/`, `settings/`, the word, and `data/agreed/table.json` last. Broken off before the table, every command that needs to know who may do what stops, and says to bring back `data/agreed` from what was saved. Where nothing was saved yet, there is nothing to bring back. The way out is to move `data/agreed/` away and run `churchkit people admin`.
- **`add --by`** writes the person first and the word after. Broken off between them, the person waits, and `churchkit agree` shows them.

<!-- church: small, git -->
<!-- hidden: printf '[kept]\nperson = "repository"\n' > config/data.toml
churchkit people add "Ada Vale" --title admin --reach chat
mv data/agreed/table.json $HOME/ -->
```console
$ churchkit people
data/agreed/table.json is gone, and it is what the church agreed to, so nothing goes on without it: put back the last one that was saved (`git checkout HEAD -- data/agreed`, and data/people where that is gone too; or the side of it that stands, where two were put together).
[exit 1]
$ git checkout HEAD -- data/agreed
error: pathspec 'data/agreed' did not match any file(s) known to git
[exit 1]
$ mv data/agreed $HOME/agreed-aside
$ churchkit people admin ada-vale
ada-vale: Ada Vale is the church's first admin. Everything counts as it stands now.
nobody is named for approving yet, so a pause that names nobody is passed as before. To name them, in config/who-may.toml: approve = { title = "elder" }
```

(The table was moved away here, to stand for a run that ended before it was written.)

## What the agent is told next

After `add` and `change`: whether it counts, whose yes it takes, the two commands for that, and to say hello. This is enough, but for three things: it does not say what else waits and would be taken with it; it does not say that a hello may wait until the person counts; and `change --at-once` ends with a line about a hello and none about its counting at once.

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| The first person is an admin with a way (`people_commands._add`) | To ask what name the owner goes by, and once only (`people_commands.FIRST`) | That the first admin is who they say, or is responsible for anything |
| No first person is written into a repository known to be public (`people.make_sure_private`) | To look at the repository signed in to nothing | Whether the repository is private, where `config/data.toml` says `person = "repository"` and the provider cannot tell |
| A new title or way counts for nothing before a yes (`agreed.all_as_agreed`) | To give as `--words` what was really written | Whose words they are, and that they were about this person |
| One who may change the table is always left (`agreed._somebody_left`) | `--instead-of` only where the last admin has gone | That they have gone |
| Two people never have the same id, also after one was removed (`agreed.ids`) | To send the hello, and to wait | That an answer came, when `--answered` says so |
| | To write no address in a note, a log or a message | Where printed addresses end up. `churchkit check` finds some in `agent/` |

**Belongs with:** `churchkit agree`, `churchkit may`, `churchkit map people`; [People, titles and roles](../people-titles-and-roles.md), [The owner and the admins](../owner-and-admins.md), [What was agreed to](../what-was-agreed-to.md).
