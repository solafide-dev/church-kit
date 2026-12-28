# The owner and the admins

The owner is whoever writes in the agent's own chat. An admin is somebody with a title. The kit keeps the two apart.

## Three words

| Word | Is | Decided by |
| --- | --- | --- |
| Admin | somebody with the title `admin` | the `change_this` line of the table, `admin` when there is none (`who_may.Table.whose`) |
| Owner | the one person whose word counts by the way `chat` | `owner` on the person, agreed to; or the only admin there is (`agreed.owner`) |
| The church | whoever `churchkit tell` and `churchkit ask` reach | `config/notify.toml`, and for `ask` the owner first |

```mermaid
flowchart TD
  Q["agreed.owner"] --> O{"owner is agreed of"}
  O -->|"one"| P["That person"]
  O -->|"several"| X["Nobody"]
  O -->|"none"| A{"How many admins?"}
  A -->|"one"| P
  A -->|"more"| X
```

## What being the owner does

Their word counts by `--way chat`, though `chat` is not among their ways (`agreed.heard_by`). Everybody else's counts only by a way of theirs. And when they are to be asked, the job says to ask in the chat if they are there.

<!-- church: elders -->
```console
$ churchkit people
ada-vale: Ada Vale (admin), chat (not tried yet: chat). The owner: whoever writes in your own chat
john-carter: John Carter (elder), muse-network, then email (not tried yet: muse-network, email)
paul-reed: Paul Reed (elder), email (not tried yet: email)
tom-hale: Tom Hale (pastor), email (not tried yet: email)
and 1 more with no title
To show somebody who is who, and who gets asked what: churchkit map people
$ churchkit may change_flows --by ada-vale --way chat
yes.
$ churchkit may "print more copies" --by john-carter --way chat
John Carter is not written down with the way 'chat', so an answer by it is not taken. Their ways: muse-network, email. The agent's own chat is Ada Vale's: what they pass on from somebody else is no word of that person.
[exit 1]
```

The kit does not see the chat. `--way chat` is what the agent typed, so all this rests on the agent telling the owner's own message from one that was passed on. "John says it's fine", written by Ada, is stopped only if the agent writes `--by john-carter --way chat`. If it writes `--way email`, it is taken.

It gives no other right. Here Mia, who has no title, was made the owner by Ada's word, and a setting was changed:

<!-- hidden: churchkit people change mia-lund --owner --by ada-vale --way chat --words "Mia writes in this chat now." -->
```console
$ churchkit people | tail -n 3
tom-hale: Tom Hale (pastor), email (not tried yet: email)
and 1 more with no title
To show somebody who is who, and who gets asked what: churchkit map people
$ printf 'routine = "email"\n' > config/notify.toml
$ churchkit agree | sed -n '3,$p'
1. New settings for how the church is told things
   - routine: "email" is new.
   whose yes: Ada Vale (chat)

Did Mia Lund ask you for this, in words of their own? Then those words are the yes, and it is only not written down yet. Do not ask "is this what you want?". Run this now, with what they wrote:

yes:  churchkit agree --by WHO --way WAY --words "..."

Is there something in it that they did not ask for, or did nobody ask? Then tell them in a sentence for each what will be different, and not the lines of a file, and wait for their answer. If you are talking with Mia Lund, ask here: what they say in your chat counts (--way chat). Only what they really wrote goes in --words.

no:   churchkit agree --refuse 1 --by WHO --way WAY --words "..."   (that file is put back as it was)
$ churchkit agree --by mia-lund --way chat --words "Yes"
Mia Lund may agree to none of this. To change a setting: Ada Vale (chat).
[exit 1]
```

The list says that what Mia says in the chat counts, and that her words are the yes. Her word is then not taken: `agreed.show` names the owner there without looking whether they may.

## The first admin

`churchkit people add NAME --title admin --reach WAY` in a church with nobody, or `churchkit people admin NAME` where people are written down and none is an admin. That moment is the line between two states (`agreed.begun`: whether `data/agreed/table.json` is there):

| | Before | After |
| --- | --- | --- |
| A pause | passed by `churchkit pass --by "anybody"` | takes an answer, where it or the table names somebody |
| A changed flow or setting | counts at once | counts after a yes |
| Titles | count for nothing at a pause | count when agreed to |
| A sermon taken off its flow | may go out | is held (`flows.left_unanswered`) |

Nobody has to agree to the first admin: there is nobody yet who could.

## A second one

When a second admin is written down and nobody has `owner` yet, the first gets it in the same go (`people_commands._add`), so that the chat stays theirs. With `people change WHO --title admin` that is not done. Then no word by `chat` counts, unless `chat` is a way of theirs:

<!-- church: elders -->
<!-- hidden: churchkit people change ada-vale --no-reach chat --email ada@example.org --by ada-vale --way chat --words "Email me."
sed -i '/"owner"/d' data/people/ada-vale.json
churchkit agree
churchkit agree --by ada-vale --way email --words "Fine." -->
```console
$ churchkit people change mia-lund --title admin --by ada-vale --way chat --words "Mia is an admin too."
mia-lund: changed
agreed to by Ada Vale, by chat: Mia Lund has the title admin now. It counts from now on
Nobody has seen an answer from Mia Lund by email yet. Try it before you count on it: churchkit people hello mia-lund
$ churchkit agree --by ada-vale --way chat --words "Fine."
Everything is as it was agreed to: there is nothing to say yes to.
next: say hello to John Carter, to see that muse-network and email reaches them: churchkit people hello john-carter
next: say hello to Mia Lund, to see that email reaches them: churchkit people hello mia-lund
next: say hello to Paul Reed, to see that email reaches them: churchkit people hello paul-reed
next: say hello to Tom Hale, to see that email reaches them: churchkit people hello tom-hale
$ printf 'routine = "email"\n' > config/notify.toml
$ churchkit agree > /dev/null; churchkit agree --by ada-vale --way chat --words "Fine."
The church has several admins, and it is not written down which of them writes in your chat. Ask one of them, by a way of theirs, whether it is Ada Vale: churchkit people change ada-vale --owner
[exit 1]
```

(Ada was reached by email alone here, and `owner` was taken out of the file by hand first.)

## There is always one

`agreed._somebody_left` is asked before anything is agreed to: somebody who may change the table, and has a way, must be left. `people remove` looks too. `people admin --instead-of` is the way out when the only one is gone: it takes no word, checks none of what it is told, and leaves a heading in `agent/decisions.md` ([`churchkit people`](commands/people.md#an-admin-without-anybodys-word)).

## What an admin is asked for

Where the table has no line, an admin: agrees to changes of flows, settings, people and the table, approves a design, and settles a question. `approve` and `correct` are nobody's until the church names somebody (`who_may.OPEN`).

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| Nobody but the owner's word is taken by `chat`, unless it is a way of theirs (`agreed.check_way`) | To tell the owner's own words from what they pass on | Who really writes in the chat |
| There is one owner or none (`agreed.owner`) | To ask which admin it is, when the kit cannot tell | That the answer is true |
| One who can change the table is left (`agreed._somebody_left`) | To offer a second admin | That the only one still answers |
| An admin made without a word is written in `agent/decisions.md` | To do that only when the last has gone | That they have, or that no other admin could be asked |

**Belongs with:** [`churchkit people`](commands/people.md), [`churchkit agree`](commands/agree.md); [What was agreed to](what-was-agreed-to.md).
