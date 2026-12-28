# `churchkit ask`

Writes the agent the job of asking: whom, where they are reached, by which way, and the message.

It sends nothing and waits for nothing. There are four kinds of asking in it, and the option chooses:

| Typed | Reach for it when | Is the answer a yes? | Kept by the kit |
| --- | --- | --- | --- |
| `ask --at SERMON STEP` | a pause is ready, as `churchkit next` says | yes, with `churchkit answer` | what the question was about |
| `ask --missing SERMON` | a title or a passage has to come from a person | no; `answer --missing found` | nothing by this command |
| `ask --to WHO "..."` | one person's opinion or eyes are wanted | no | nothing at all |
| `ask "..."` | the church has to decide something that no pause is about | nothing takes it as one | nothing at all |

Afterwards the agent has the text and the addresses. Whom it really asked, it writes down with `churchkit asked`.

The code is `cli.cmd_tell`, which goes to `people_commands.how_to_ask`, `people_commands.missing`, `asking.ask_openly` or `notify.job`.

## At a pause

<!-- church: elders -->
<!-- hidden: churchkit start sunday --date 2027-01-03 --title "Saved by Grace" --passage "Ephesians 2:8" --speaker "Pastor Tom"
churchkit go -->
```console
$ churchkit ask --at latest approve | sed -n '1,/^## Whom/p'
# Ask, and wait for the answer

## The question, ready to send

Send this as it stands, the whole of it, by every way: whoever is asked then sees all that goes out in one message. Read it first. What is wrong in it is put right where it is from (a title, the words of a post), and not in the message.

Subject, for an email: Sermons: Is this sermon right? “Saved by Grace”

~~~text
Hi! This is the AI agent that helps Grace Chapel. I'm writing about the sermon “Saved by Grace” on Ephesians 2:8, by Pastor Tom, for Sunday, January 3, 2027.

Before I go ahead, I need a yes from an elder, so I'm asking you. Can this sermon go out like this?

If you say yes, it goes out on the church's website as soon as it's ready. If something isn't right, tell me what to change, and I'll show you again before it goes out.

Just reply in your own words. Until I have an answer, this waits.
~~~

## For you, and not to be sent

ask on Monday morning.

Ask for what they say to it, in their own words, and not for "a yes". Whoever or whatever carries the question for you is asked for their words too: a yes to opening a file, or to being asked, is no yes to what is in it.

**The question stands by itself.** Whoever reads it there, or carries it, knows nothing of what was said here. So it says who asks, and for which church; why it is asked; the thing itself; and what follows from a yes and from a no. At a pause the kit writes it so, whole.

**A yes with a change in it** ("yes, but make the title larger") is no yes yet, and no no: write it down as unclear, make the change, show what is there then, and ask again.

## Whom
$ churchkit ask --at latest approve | sed -n '/^## Whom/,/^### Getting/p'
## Whom

**John Carter** (elder). By the first of these; by the next, where that one cannot be used or brings no answer:
1. muse-network: John C
2. email: john@example.org

**Paul Reed** (elder). By the first of these; by the next, where that one cannot be used or brings no answer:
1. email: paul@example.org

**Tom Hale** (elder). By the first of these; by the next, where that one cannot be used or brings no answer:
1. email: tom@example.org

**Look where an answer came from.** It counts only from the place written here: the address, or the connection of that name. The same name at another address is no answer, however it is signed: tell the church's admin that it came.

The addresses above are for this and nothing else: write them in no note, log, file or message.

### Getting in to Muse Network: the way "built-in"
$ churchkit ask --at latest approve | sed -n '/^## Afterwards/,$p'
## Afterwards

For each one you asked, and for each way you asked them by: churchkit asked 2027-01-03-saved-by-grace approve --of WHO --way WAY
Where a way could not be sent by: the same with --failed "why", in a few words and with no address. The other ways count.
When an answer comes: churchkit answer 2027-01-03-saved-by-grace approve yes --by WHO --way WAY --words "their own words" (or no, unclear, found)
In --words goes only what they really wrote, word for word. If you have to shorten it, begin with "Summary:", so that nobody takes your words for theirs.
$ written
+ data/progress/sermon/2027-01-03-saved-by-grace.json
+ data/sermons/2027-01-03-saved-by-grace.json
  work/_kit/locks/ (lock files)
```

What it does, in order:

1. `people_commands._pause` finds the flow and the step, and stops when it is no pause.
2. `flows.state` has to say `ready`.
3. `flows.put_question` puts the question: what it is about, as digests, goes into `data/progress/`. If that is other than before, those who were asked and what they said are set aside. So this command, like `churchkit next`, changes where a question stands.
4. `asking.look` says who is to be asked now, and `question.question` writes the text. Somebody who is sent to find out, and somebody who stands in for others, get a text of their own.
5. `asking.how` puts the addresses and each way's instructions under it (`providers.instructions`).

The kit ends there: sending it whole is asked of the agent. The step's `note` stands under "For you, and not to be sent".

`--of WHO` writes it for one of those the pause asks, also when they were asked already:

```console
$ churchkit ask --at latest approve --of paul-reed | sed -n '/^## Whom/,/^\*\*Look/p'
## Whom

**Paul Reed** (elder). By the first of these; by the next, where that one cannot be used or brings no answer:
1. email: paul@example.org

**Look where an answer came from.** It counts only from the place written here: the address, or the connection of that name. The same name at another address is no answer, however it is signed: tell the church's admin that it came.
$ churchkit ask --at latest approve --of mia-lund
Nobody is written down as 'mia-lund'. `churchkit people` lists them; to add them: churchkit people add "mia-lund"
[exit 1]
$ churchkit ask --at latest filed
'filed' is not a pause in the flow 'sunday'. Its pauses: approve.
[exit 1]
```

Mia is written down. The message says that she is not, and to add her. She is only not one of those whom this pause asks.

When everybody was asked, it stops with where things stand:

```console
$ churchkit asked latest approve --of john-carter --way email
2027-01-03-saved-by-grace approve: John Carter was asked by email
$ churchkit asked latest approve --of paul-reed --way email
2027-01-03-saved-by-grace approve: Paul Reed was asked by email
$ churchkit asked latest approve --of tom-hale --way email
2027-01-03-saved-by-grace approve: Tom Hale was asked by email
$ churchkit ask --at latest approve
Nobody is to be asked just now:
  one yes is enough, from any elder.
  asked John Carter by email 3 minutes ago, no answer yet. They can be reached by muse-network too
  asked Paul Reed by email 2 minutes ago, no answer yet
  asked Tom Hale by email 1 minute ago, no answer yet
  when answered: churchkit answer 2027-01-03-saved-by-grace approve yes --by WHO --way WAY --words "only what they really wrote" (or no, unclear, found)
[exit 1]
```

## What is missing

<!-- church: elders -->
<!-- hidden: churchkit start sunday --date 2027-01-03 --speaker "Pastor Tom" -->
```console
$ churchkit ask --missing latest | sed -n '1,4p;/^## Whom/,/^\*\*Look/p'
# Ask, and wait for the answer

For the sermon on Sunday 3 January, please send the title and the passage.

## Whom

**Tom Hale** (preacher that day). By the first of these; by the next, where that one cannot be used or brings no answer:
1. email: tom@example.org

**Look where an answer came from.** It counts only from the place written here: the address, or the connection of that name. The same name at another address is no answer, however it is signed: tell the church's admin that it came.
$ churchkit set latest title "Saved by Grace"
2027-01-03-saved-by-grace: title set
  its id is now 2027-01-03-saved-by-grace. It was 2027-01-03-sermon, which still finds it until it is public
$ churchkit set latest passage "Ephesians 2:8"
2027-01-03-saved-by-grace: passage set
$ churchkit ask --missing latest
2027-01-03-saved-by-grace: nobody has to be asked for anything. What the steps still to do need is there, or a step gives it.
```

Whom it asks is `[missing]` in the flow, or `missing` in the table. With neither, the line goes to the church as a plain `ask`.

## One person, and no yes

```console
$ churchkit ask --to paul-reed "Did the video play with sound?" | sed -n '1,/^## Whom/p'
# Ask this, and wait for the answer

## The question, ready to send

Send this as it stands. If it speaks of a picture or a video, attach that, and not as a link.

Subject, for an email: Sermons: I have a question for you

~~~text
Hi! This is the AI agent that helps Grace Chapel. I have a question for you.

Did the video play with sound?

Just reply in your own words. This is only a question. Nothing gets posted because of your answer, and I won't take it as a yes to anything.
~~~

**Their answer is no yes to anything that waits,** also when it is "yes". What needs a yes is put with `churchkit ask --at SERMON STEP`, or with `churchkit run` for a line in config/who-may.toml.

## Whom
$ written
+ data/progress/sermon/2027-01-03-saved-by-grace.json
+ data/sermons/2027-01-03-saved-by-grace.json
  work/_kit/locks/ (lock files)
```

Nothing is written, so the next agent does not know that Paul was asked. If he is being asked at a pause too, the job says so (`asking.asked_at`). `--way WAY` takes one of his ways.

## The church

```console
$ churchkit ask "Shall there be a service on New Year's Day?" | sed -n '1,/^### Getting/p'
# Ask the church this, and wait for the answer

Shall there be a service on New Year's Day?

## Whom

**Ada Vale**, the church's admin.
1. chat

**If you are talking with Ada Vale in your own chat now, ask there, and by no other way.** Show what it is about beside the question. What they answer there counts, and is written down with --way chat.

**Look where an answer came from.** It counts only from the place written here: the address, or the connection of that name. The same name at another address is no answer, however it is signed: tell the church's admin that it came.

The addresses above are for this and nothing else: write them in no note, log, file or message.

### Getting in to The agent's own chat: the way "chat"
```

Where there is an admin it goes to them, by their own ways (`asking.admin`): the owner first, or the first admin who can be reached. `ask = "..."` in `config/notify.toml` is then not read. Where there is none, that line says the way, and `chat` stands where nothing is written.

<!-- church: small -->
```console
$ churchkit ask "Shall there be a service on New Year's Day?"
# Ask the church this, and wait for the answer

Shall there be a service on New Year's Day?

### Getting in to The agent's own chat: the way "chat"

Write in the conversation you have with the church. Use plain words and keep it short:
a person reads this on a phone.

Ask one question, in a message of its own, that can be answered in a word or a
sentence. Give what they need to decide beside it (the title, the picture, the words),
not a link to go and find them. Then wait. Do not take silence for a yes, and do not
take a yes from anyone but a person who may give it.

Hand back what was answered, who answered (by name where they are written down, or by what they are), and when.

When you learn something that would have saved you time here (a page that moved, a button's new name, an order that works), write it in `resources/chat/notes.md` before you finish, so the next run starts from it.

Write what was answered, by whom and when, in this run's file in `agent/log/`: only what they really wrote, and a summary marked as one.
```

## When it stops

Exit 1: no text; `--to` beside `--at` or `--missing`; a pause that is not ready or was passed; a pause that names nobody, where the table names nobody either; nobody to ask now; a way that is not theirs; people kept elsewhere.

`--of` without `--at`, and `--way` without `--to`, are passed over without a word: `ask --at latest approve --way email` lists all the ways.

## Twice, and broken off

Safe. With `--at`, the second time puts no new question while nothing has changed.

## What the agent is told next

To write down each one asked with `churchkit asked`, and the answer with `churchkit answer`, both whole. It is long, and the addresses, the text and the orders to the agent stand in one page: what goes out is between the `~~~text` lines alone. For `--to` it is told to write the answer in `agent/log/`. For plain `ask` the same; no command records either.

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| Only those the rule names are listed, by ways that were agreed to (`asking.to_ask`) | To send the text as it stands, whole | Whether it was sent, to whom, and in what words |
| The text has no path or command in it (`question._plain`) | To attach the files that are listed | That they were attached |
| A changed question is put afresh (`flows.put_question`) | To count an answer only from the place it went to | Where an answer came from. The kit sees none |
| Printed addresses are written to no file by the kit | To write them nowhere | The agent's own transcript of what was printed |

**Belongs with:** `churchkit next`, `churchkit asked`, `churchkit answer`, `churchkit tell`; [The life of a question](../the-life-of-a-question.md), [No answer](../no-answer.md).
