# The log

ChurchKit keeps two things: what's true now, and how it got that way. The first is in [the records](data.md). The second is in the log.

**Decided on this page:**

- One field, `about`, says what a line is about: the kind, a slash and which one, like `sermon/` and its id, or `flow/sunday`.
- Everything that's asked, given, approved and sent is kept, with who did it, and can be followed back. Names and exact words are in it. A key or a password never is.
- It's JSON that a program can search, and each line points to the data that it's about.
- Tools use the same log, for example to see whether something has been answered already.
- Old logs are split up, so that ChurchKit doesn't have to read them all.

Everything else here is [a proposal](the-whole-picture.md#how-to-read-the-design).

Everything that's asked, given, approved, changed and sent adds a line to the log. **Nothing in it is ever removed, and it's only changed [in two cases](#whats-never-in-it).**

```json as=log-line
{
  "at": "2026-03-08T22:05:12Z",
  "about": "sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6",
  "field": "title_card",
  "version": 2,
  "what": "approved",
  "who": "person.john-carter",
  "by": "gmail",
  "words": "Much better, thanks",
  "handed_in_by": "gmail 18e31c",
  "code": "a3e1",
  "run": "7c31",
  "churchkit": "0.12.0",
  "before": "sha256:c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4"
}
```

A line can be about anything that ChurchKit keeps: a sermon, a person, a flow, a provider or a setting. [Every field, and everything that gets a line](work-files.md#log-line), is in the details.

| What | What gets a line |
| --- | --- |
| **Fields** | Given, made, corrected, taken off, approved |
| **Questions** | Asked, brought up again, answered, withdrawn, closed |
| **Sending** | Put in the outbox, sent, seen there, refused, held, taken out by someone |
| **Agent tasks** | Handed over, handed in, sent back |
| **Flows** | Started, finished, a step that failed, a sermon that was taken off. Put on hold and let go, with who did it and why |
| **Providers** | Set up, broke, works again |
| **Changes** | A flow, a setting, a person or something in `custom/`, and who said yes. An update of ChurchKit |
| **Requests** | What someone asked the agent for that takes a yes, or that it didn't do |
| **Notes** | What someone wants to be remembered |

## It answers questions

> "How did the wrong card get out?"

```text
The Good Shepherd, March 8 (sermon/6f1c), Sermon Title Card

Mar 8  4:06 PM  version 1  made by the agent (churchkit.make-title-card)
Mar 8  4:06 PM             John Carter, Mark Jones and Paul Reed asked, by gmail
Mar 8  4:52 PM             John Carter: "Can you use a lighter background?"
Mar 8  4:58 PM  version 2  made by the agent (churchkit.make-title-card)
Mar 8  4:59 PM             John Carter, Mark Jones and Paul Reed asked, by gmail
Mar 8  5:05 PM  version 2  approved by John Carter: "Much better, thanks"
Mar 8  5:22 PM  version 2  sent with main-channel.post-video
```

`churchkit log show` shows it for one field, one record, one person, or a stretch of time. It shows the version that was approved, even if it has changed since. With `--json`, it prints the lines as they are, for a program to go through.

**Tools use the same log.** That's how ChurchKit knows that a question has already been answered, even after a restart or on another computer.

**The log is right.** A field also shows its current yes, so that it's quick to look up. It's always taken from the log. If the two ever disagree, ChurchKit goes by the log, and says that something was changed by hand.

**The log says how it knows.** If the agent brought back an answer, the line says that it's the agent's word, and points to the message it came from if there is one. If someone else brought a person's yes, the line says who.

**It also shows what the people who make ChurchKit changed** in a church's folder, if they ever do. Those lines are from `makers`, and they're in `needs_you` until the agent has seen them.

**A flag to the admins is in it, too,** if the agent thinks that [a sermon departs from the creeds](safe.md#the-two-rules-about-teaching). It's a message like every other, and it's never saved with the sermon.

## What's never in it

There are no passwords and no keys in the log. If someone's reply has one in it, the log says `[left out]` there. Everything else that they wrote stays, word for word, also a name, an address or a phone number, because the church's repository is private. Who did something is named by their record.

There are two cases in which a line is changed: something has to [go away for good](safe.md#getting-something-away-for-good), like a name that never should have been said, or a key or a password got in. Then its words are replaced with `[left out]`. The line itself stays, and a new line says which one was emptied, and by whom. So ChurchKit can tell that one apart from an edit by hand.

## It stays small

There's one file for each month, like `data/log/2026-03.jsonl`.

ChurchKit only reads the months it needs. What's still open, like a question or something in the outbox, is also in its own small file, so nothing has to search old months for it.

Each line has a mark of the line before it. If someone edits the log by hand, ChurchKit notices and says where.
