# Records and the log

ChurchKit keeps two things: what's true now, and how it got that way. The first is in the **records**. The second is in the **log**.

## Records and pieces

```mermaid
flowchart TD
  rec["<b>Record</b><br>sermon: The Good Shepherd"]
  t["<b>Piece</b><br>title"]
  p["<b>Piece</b><br>picture"]
  s["<b>Piece</b><br>summary"]
  f["what it is<br>who or what made it<br>which version<br>who approved it"]

  rec --> t
  rec --> p
  rec --> s
  p --> f
```

A **record** is one sermon, one service, one song, one clip or one person. A **piece** is one thing on it. A church can add kinds of records and pieces of its own.

Every piece says:

| What | Example |
| --- | --- |
| What it is | The words of the summary |
| Its version | `v3`, with a fingerprint of exactly what it said |
| Where it came from | Written by the agent, with the tool `read-transcript` |
| What it was made from | Version 2 of the transcript |
| Its approval | John Carter, March 8, by email, for version 3 |

Pieces have rules: a date is a date, and a title isn't empty. ChurchKit checks them whenever something is saved. **What a person gave or corrected is never replaced by a tool.**

## Where each piece of a sermon is

Tools don't hand anything to each other. Each one saves what it makes with the sermon, and the next one finds it there.

| Piece | Where it's kept |
| --- | --- |
| Title, date, passage, speaker, summary, topics | In the sermon's record, `data/sermons/2026-03-08-the-good-shepherd.json` |
| Transcript | In a file of its own next to it, `data/transcripts/`, because it's long |
| Picture | In a file of its own, `data/pictures/` |
| The words for each post | With the sermon's unfinished work, `data/progress/`, one for each post. Once a post is out, its words are saved in the sermon's record, together with the link |
| Recording, subtitles, video | In `work/`, on this computer. They're too big for the repository, or can be made again |

## Where things are kept

| Folder | What's in it | Is it saved to the church's repository? |
| --- | --- | --- |
| `data/` | Records, approvals, the outbox, how each provider is doing, the log | Yes |
| `flows/`, `config/` | What the church has decided | Yes |
| `custom/`, `resources/` | What the church has added, and the agent's notes | Yes |
| `work/` | Recordings, videos, workers' folders, agent tasks | No. It stays on the computer |

Keys and passwords are never in any of these.

**The repository has to be private,** because it says how people are reached. ChurchKit checks that before it saves the first person, and every time it saves after that. If the repository is public, or ChurchKit can't tell, it doesn't save them, and says why.

Only one thing changes a record: the ChurchKit command that's running. Tools and agents hand in results, and ChurchKit saves them. That way, two things that happen at the same time never overwrite each other.

ChurchKit saves to the repository whenever a flow stops and right after something is sent, so a new computer can take over from there. What was only in `work/` is made again.

## The log

Everything that's asked, given, approved, changed and sent adds a line to the log. Nothing in it is ever changed or removed.

```json
{
  "when": "2026-03-08T18:05:12Z",
  "main-data-type": "sermon",
  "data-ref": "2026-03-08-the-good-shepherd",
  "piece": "description",
  "version": "v3",
  "what": "approved",
  "who": "john-carter",
  "way": "email",
  "words": "Looks great, go ahead",
  "handed_in_by": "the agent, task 91c0",
  "flow": "sunday"
}
```

| Field | What it says |
| --- | --- |
| `when` | The exact time |
| `main-data-type`, `data-ref` | Which record it's about. It can be any kind: a sermon, a person, a setting, a provider |
| `piece`, `version` | Which piece of it, and which version |
| `what` | What happened |
| `who` | Who did it: a person, the agent, a helper or a tool |
| `way`, `words` | How they answered, and exactly what they said |
| `handed_in_by` | How ChurchKit knows |
| `flow` | The flow it was part of, if there was one |

What gets a line:

- **Pieces:** given, made, changed, approved, refused, approval gone because it changed
- **Questions:** asked, reminded, answered, withdrawn, closed
- **Sending:** put in the outbox, sent, seen there, failed, dropped
- **Agent tasks:** handed over, answered, sent back, failed
- **Providers:** set up, broke, works again
- **Decisions:** a flow, a setting or a title changed, and who said yes

There are no email addresses, phone numbers or keys in the log. People are named by their record. If someone's reply has a phone number in it, the log says `[left out]` there.

### It answers questions

> "How did the wrong picture get out?"

```text
2026-03-08-the-good-shepherd, picture

Mar 8  1:10 PM  v1  made by the agent (make-card)
Mar 8  1:14 PM      John Carter asked, by email
Mar 8  2:02 PM      John Carter: "Can you use a lighter background?"
Mar 8  2:20 PM  v2  made by the agent (make-card)
Mar 8  2:21 PM      John Carter asked, by email
Mar 8  3:05 PM  v2  approved by John Carter: "Much better, thanks"
Mar 8  3:06 PM  v2  sent to YouTube
```

`churchkit log` shows it for one piece, one record, one person, or a stretch of time. It shows the version that was approved, even if it has changed since. For a picture or words, the old version is kept. For a video, only its
fingerprint is.

Tools use the same log. That's how the approval step knows that a question has already been answered, even after a restart or on another computer.

A piece also shows its current approval, so that it's quick to look up. It's always taken from the log. If the two ever disagree, the log is right, and ChurchKit says that something was changed by hand.

If the agent brought back an answer, the log says that it's the agent's word, and points to the message it came from if there is one.

### It stays small

There's a folder for each month, `data/log/2026-03/`, with a file for each computer that writes to it. Two computers never write to the same file, so their logs always fit together.

ChurchKit only reads the months it needs. What's still open, like a question or something in the outbox, is also kept in its own small file, so nothing has to search old months for it. If that file is lost, ChurchKit makes it again from the log.

Each line has a fingerprint of the line before it. If someone edits the log by hand, ChurchKit notices and says where.
