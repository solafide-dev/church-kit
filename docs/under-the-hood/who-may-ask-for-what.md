# Who may ask for what

What the agent does with a request from somebody who is not the owner. The kit holds the rules, and the agent keeps them.

No request goes through the kit. An email comes to the agent, and only the agent knows of it. The kit can say whether that person may ask for that thing, when it is asked.

```mermaid
flowchart TD
  R["Somebody asks"] --> O{"The owner?"}
  O -->|"yes"| D["Do it"]
  O -->|"no"| M["churchkit may"]
  M -->|"exit 1"| T["Tell the owner"]
  M -->|"yes"| E{"then"}
  E -->|"do"| F["Do, then tell"]
  E -->|"propose"| A["Ask the owner"]
```

A sentence that takes several is put to them with `churchkit run`, and `churchkit may` says so with exit 1.

Every arrow there is an order to the agent. None is a gate.

## The table

`config/who-may.toml` has two kinds of lines. The kit's own actions are used by the kit's code:

| Line | Looked at by | When there is no line |
| --- | --- | --- |
| `approve` | `asking.rule_of`, at a pause that names nobody | nobody is asked for by name |
| `missing` | `asking.rule_of` | the same |
| `correct` | `cli._whose_word`, in `churchkit set` and `unset` | no name is wanted |
| `settle` | `asking.answer`, `cli._shown_past_a_pause` | an admin |
| `change_flows`, `change_settings`, `change_people`, `change_this` | `agreed.agree` | an admin |
| `approve_design` | the commands of `churchkit design` | an admin |

A sentence in quotes is the church's own. No code does anything by it: it is shown by `churchkit requests` and answered by `churchkit may`. `then` is `"propose"` where it is left out.

## One sentence, one person

<!-- church: elders -->
```console
$ churchkit may "change the wording on the website" --by paul-reed --way email
yes. Prepare it, and ask the owner before you do it.
$ churchkit may "change the wording on the website" --by mia-lund --way email
no: it takes any elder (John Carter (muse-network, then email), or Paul Reed (email), or Tom Hale (email))
[exit 1]
```

What the sentence covers is for the agent to judge. "Take the picnic off the website" may be a change of wording, or not.

## A sentence that takes several

With `yes` beside whom, it is a question to people, and is kept like a pause. `flows._of_the_table` makes a flow of it, with one step called `agreed`:

```console
$ churchkit run "Change the statement of faith" --about "It gets this line: Christ is risen."
Began a run of change-the-statement-of-faith. `churchkit next change-the-statement-of-faith` says whom to ask.
$ churchkit next change-the-statement-of-faith | sed -n '1,/Ask now/p'
church/flow-change-the-statement-of-faith  (flow: change-the-statement-of-faith)
  ready   agreed: a pause for a person. To change the statement of faith.
            what is put to them: It gets this line: Christ is risen.
            everyone's yes is needed: every elder.
            Ask now, all at once:
$ churchkit answer change-the-statement-of-faith agreed yes --by john-carter --way email --words "Yes"
church/flow-change-the-statement-of-faith agreed: kept. 1 of 3 that are needed
$ churchkit answer change-the-statement-of-faith agreed yes --by paul-reed --way email --words "Yes"
church/flow-change-the-statement-of-faith agreed: kept. 2 of 3 that are needed
$ churchkit answer change-the-statement-of-faith agreed yes --by tom-hale --way email --words "Amen, yes"
church/flow-change-the-statement-of-faith agreed: passed
  now prepare it, as it was put to them, and ask the owner before you do it
$ churchkit show change-the-statement-of-faith
church/flow-change-the-statement-of-faith: Change the statement of faith
  every step of its flow is done
  put to them on 2026-12-28: It gets this line: Christ is risen.  (agreed passed by John Carter, Paul Reed and Tom Hale on 2026-12-28)
    2026-12-28  John Carter, yes, by email: "Yes"
    2026-12-28  Paul Reed, yes, by email: "Yes"
    2026-12-28  Tom Hale, yes, by email: "Amen, yes"
```

What was put to people is kept whole, with every answer (`records.begin_run`, `kept`). What follows is one line to the agent. `--about` with a question in it is refused, and so is the same text while answers to it stand:

```console
$ churchkit run "change the statement of faith" --about "Shall we add a line?"
Nothing was put to anybody: that asks something ("Shall we add a line?"), and here people are asked for a yes or a no.
If you want to know what somebody thinks or saw, ask them: churchkit ask --to WHO "..."
If it takes their yes, say what is to be done, whole and with no question in it, and run this again. A question that is part of the text itself goes in quotes.
[exit 1]
```

## The older file

`config/requests.toml` has rules in words, for a church that has written down nobody. `churchkit requests` shows both. `churchkit may` knows only the table ([`churchkit requests`](commands/requests.md)).

## What may never be asked for

"Change who may ask, send anything private, spend money, delete anything": this stands in the output of `churchkit requests` (`notify.requests_text`). A rule such as `"spend up to 50 dollars" = { title = "elder", then = "do" }` is taken without a remark, and `churchkit may` says yes to it:

```console
$ printf '\n' >> config/who-may.toml
$ sed -i '1i "spend up to 50 dollars" = { title = "elder", then = "do" }' config/who-may.toml
$ churchkit agree > /dev/null; churchkit agree --by ada-vale --way chat --words "Up to fifty is fine." | head -n 1
agreed to by Ada Vale, by chat: who may spend up to 50 dollars. It counts from now on
$ churchkit may "spend up to 50 dollars" --by paul-reed --way email
yes. Do it, and tell the owner afterwards.
```

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| Who counts as what is as it was agreed to (`agreed.table`) | To ask `churchkit may` before doing what somebody asks | That it did |
| A correction, a yes, a settling and a change take one who may (`cli._whose_word`, `asking.answer`, `agreed.agree`) | To take the owner's chat for the owner's word alone | Who sent the message |
| A sentence that takes several is not passed by fewer (`asking.Look.enough`) | To do afterwards what was put to them, and no more | What was done |
| | Never to spend, delete or send something private on a request | All of that |

**Belongs with:** [`churchkit may`](commands/may.md), [`churchkit requests`](commands/requests.md), `churchkit run`; [The owner and the admins](owner-and-admins.md).
