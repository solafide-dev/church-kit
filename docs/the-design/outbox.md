# The outbox

Everything that ChurchKit sends goes through the outbox: a video to YouTube, a post to Facebook, a file to Drive, the bulletin by email, a page to the website, a message that tells someone something.

Most of the time, nobody notices it. Something goes in, and a moment later it's sent. The outbox matters on the day that a website can't be reached.

**Decided on this page:**

- The agent's schedule empties it. Who does the work is chosen the way a flow does it: a helper that can, and otherwise the agent.
- There's one entry for each thing and each configured provider that it goes to, with where it stands: waiting, sent, seen there, failed, or not sure.
- A flow can finish while an entry is open, and says so.
- What needs the link of a post that's still waiting waits for it. Everything else goes on.
- What's waiting goes out oldest first.
- If it isn't clear whether something went out, ChurchKit looks before it sends anything again.
- A yes stays good while an entry waits, unless something changed.
- Each tool that sends says two things: what to do if it's late, and what to do if it's there already. A church can change the first one.
- What's dropped is told to the admin.
- A question for a yes doesn't go through it, and neither does saving to the church's own repository.
- **The date is in every file name.** It comes first, and then what the file is of.

Everything else here is [a proposal](the-whole-picture.md#how-to-read-the-design).

## When a provider is down

Say YouTube signs the church out, and nobody fixes it for three weeks. The Sunday flow still runs every week. The video is made, Facebook gets its post, and the website is updated. Only the YouTube video waits.

```mermaid
flowchart LR
  s1["March 8"]
  s2["March 15"]
  s3["March 22"]
  box["<b>The outbox</b><br>3 videos waiting<br>for YouTube"]
  fixed["YouTube is<br>signed in again"]
  sent["All 3 are posted,<br>oldest first"]

  s1 --> box
  s2 --> box
  s3 --> box
  box --> fixed
  fixed --> sent
```

- **The flow goes on, and finishes.** It says what's still on its way. A post that needs the video's link [waits here too](flows.md#steps-after-one-that-sends), next to the video, and goes out after it.
- **The admin hears about it** when YouTube stops working, with what to do. As long as it stays broken, that's [once a week](trouble.md#what-can-go-wrong), with what's waiting by then.
- **The website shows the sermon without the video.** When the video is up, the page gets it.
- **Each video keeps its own date,** the day the sermon was preached, if the website has a field for that.
- **Nobody has to run the old flows again.** When YouTube works, the outbox sends what's there.

## The life of an entry

A sermon that goes to YouTube and Facebook has two entries, and each one goes its own way. A message to five people is five entries.

```mermaid
flowchart TD
  waiting["<b>waiting</b>"]
  sending["<b>sending</b>"]
  sent["<b>sent</b>"]
  there(["<b>there</b>"])
  unchecked(["<b>unchecked</b>"])
  unsure["<b>not-sure</b>"]
  failed["<b>failed</b>"]
  dropped(["<b>dropped</b>"])

  waiting -->|it's its turn| sending
  sending -->|the provider took it| sent
  sending -->|the provider can't be reached| waiting
  sent -->|ChurchKit looked, and it's there| there
  sent -->|nobody can look| unchecked
  sent -->|it never shows up| failed
  sending -->|it broke off partway| unsure
  unsure -->|it's there| there
  unsure -->|it isn't there| waiting
  sending -->|the provider refused it| failed
  failed -->|it's fixed| waiting
  waiting -->|it's too late to be useful,<br>or someone took it out| dropped
```

| State | What it means | What happens next |
| --- | --- | --- |
| `waiting` | It hasn't been sent, the provider can't be reached, or it needs the link of another post that isn't up yet | It's sent as soon as nothing is in the way |
| `sending` | A worker or the agent is doing it now | If it ends without an answer, or [its time is up](agent-tasks.md#where-a-task-can-be), it's `not-sure` |
| `sent` | The provider said it took it | ChurchKit looks for it there, and for everything that belongs to it. If the video is up and its subtitles couldn't be added, it stays at `sent`, and they're tried again each morning |
| `there` | ChurchKit found it, with everything on it, and those who are meant to can see it | It's finished. The link is saved. If something about it is wrong and can't be corrected, the admin hears what |
| `unchecked` | The provider took it, and nobody can look, like at an email | It's finished, and ChurchKit says that it couldn't check |
| `not-sure` | The sending broke off, so it could have gone out or not | ChurchKit looks before it does anything else. If it can't tell, [someone is asked to look](lists.md#not-sure). "It's there" closes the entry, "It isn't" makes it `waiting` again, and without an answer, nothing happens |
| `failed` | The provider refused it, like a video that's too long, or took it and never showed it | The admin hears why. When it's fixed, `churchkit outbox send CODE` sends this same entry again |
| `dropped` | It was too late to be useful, or someone took it out | The admin is told |

**What's waiting keeps its files.** The video stays on the computer as long as its entry is open. On a new computer, it's made again from the same versions, and the yes still counts. If that isn't possible, because the recording is gone, the entry has failed, and the admin hears why.

**A finished entry stays for 30 days.** So ChurchKit still knows which file in a folder it put there, and can replace it with a corrected one. After that, the log has the rest.

## What an entry looks like

```json as=outbox-entry
{
  "entry": "c2d8",
  "tool": "main-channel.post-video",
  "settings": { "visibility": "public", "playlist": "Sermons" },
  "about": "sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6",
  "run": "7c31",
  "step": "youtube",
  "sends": { "sermon.posts.main-channel.post-video.title": 1, "sermon.posts.main-channel.post-video.words": 1, "sermon.video": 1, "sermon.subtitles": 1 },
  "state": "waiting",
  "why": "YouTube is signed out",
  "tries": 0,
  "added": "2026-03-08T22:20:05Z",
  "late": "send",
  "there_already": "once"
}
```

It names the fields and their versions, and not the words themselves. It keeps the settings as they were when it was put in, so a flow that's changed later doesn't change what's on its way. [Every field of an entry](work-files.md#outbox-entry) is in the details.

Entries are saved with the church's records, so another computer knows what has gone out too. Every change is also written in the log.

A message to a person is an entry as well, and the entry's code is the id of the message. So the agent says `churchkit message sent` with it, like for every message. While the agent has it, the entry is `sending`, and `handed_over` says since when. After 15 minutes, it's handed over again, and [the agent looks first](approvals.md#how-a-message-goes-out). The entry says who gets it, and the exact words. It has no address, because the outbox is saved to the repository, and addresses are looked up only when a message is sent. If a message is about a record that stays on this computer, its entry stays here too, in `private/`.

**If the step has an `approval` line,** the entry has that yes, for exactly the versions that it sends.

## Before anything is sent

ChurchKit checks these every time, even if the entry has been waiting for weeks:

1. **Is anything in it waiting for a yes, or did someone say no?** That goes all the way down: a no to the picture also holds the video that was made with it. A yes stays good while an entry waits. If a field was changed since then and its step has an `approval` line, it needs a new yes, and then the new version goes out. If a field is being made again, the entry waits for it.
2. **Did someone hide it?** If a person set `public` to `false`, whatever is still on its way for that sermon or its clips is held, and [that person is asked](approvals.md#when-something-looks-off).
3. **Is it still supposed to go there?** If [`goes_to`](flows.md#when-it-goes-out-and-where-it-goes) leaves that place out now, it's dropped.
4. **For a clip: is its sermon ready?** If anything of the sermon is still waiting for a yes, the clip is held, and [someone is asked](approvals.md#when-something-looks-off). Only a clip with [`ahead: true`](clips.md#its-words-and-where-it-goes) isn't held for that. A clip whose words [changed in the transcript](clips.md#when-the-sermon-changes) is always held.
5. **Is this the first one of its kind?** [The church looks at a test first](tools.md#the-test).
6. **Is it the day?** A post can have [a day to go out](flows.md#when-it-goes-out-and-where-it-goes).
7. **Does it break one of [the church's own rules](flows.md#a-churchs-own-rules)?** Then it's held, and someone is asked. For the website, there are [a few more](website.md#before-its-published).
8. **Is the provider working, and is every link there that it needs?**
9. **Is it there already?**

### When a person says "go ahead"

If one of these checks holds something back, [someone is asked](approvals.md#when-something-looks-off). When they say "Send it anyway," the entry keeps that in `go_ahead`: which check, who, when, and for which versions. From then on, that check is skipped. The others aren't, and if a version changes, it's asked about again.

It's the same if nobody could tell whether something is there, and a person looked: "It isn't there." Then it's sent without another look. That's used up as soon as the sending begins. If it breaks off again, ChurchKit has to look again, or the video could be there twice.

**A yes can't be skipped like that.** For number 1, it takes the yes itself, or an override.

### What always goes ahead

**The first seven are only for what puts something out.** Hiding a post, taking one down, or publishing the website without a sermon always goes ahead. Otherwise, a sermon that was hidden couldn't be taken off YouTube.

**The entry is taken before the sending begins.** If the agent has it, no program sends it at the same time, and the other way around. That's true for a flow, a second flow and a request in a chat.

## Is it there already?

ChurchKit asks the provider's `find-post`, or whatever tool the contract names in `finds`. It looks for the sermon's own post, whether ChurchKit put it there or a person did.

- **By its id,** if ChurchKit knows it. That's sure.
- **By its title,** within a week of the sermon's date, or at any time since it went into the outbox. Capital letters don't matter. A post without a title, like a message on Facebook, is found by exactly the same words. If two fit, ChurchKit asks.
- **What it knows as something else doesn't count:** another sermon's post, a clip, or the livestream of the same Sunday, even if the title is the same.
- **If the look didn't go back far enough,** like in a list of the 25 newest videos, the answer isn't "no". It's that nobody knows. The entry is `not-sure`, and the admin is asked once.

| What it finds | What happens |
| --- | --- |
| It's there, and everyone who's meant to can see it | The link is saved, and nothing is sent |
| It's there, and fewer people can see it than are meant to, like a draft that a broken connection left behind | It's finished: the last step is done again with that same post. Nothing is uploaded twice |
| It isn't there | It's sent |

The entry says who's meant to see it. If a church posts its videos so that only people with the link can see them, or if it's a test, that's how it stays.

### When it isn't clear

A post can break off right at the end. ChurchKit doesn't know if it went out, and a website can take a while to show what it took. So "it isn't there" is only believed after some time. Each provider says how long, in `shows_within`: ten minutes for most, and an hour for Facebook and Spotify.

If code does the posting and the website gives a post its id before the last step, that id is saved first. Then ChurchKit can ask for exactly that one, and the next try goes on with it. An agent in a browser can't report that. So whoever takes up its task looks first.

Until it's clear, nobody sends it another way, and nobody does it by hand. If the time is up and it isn't there, it's sent again. If ChurchKit can't look, like with an email, it asks the admin.

## When it's late, and when it's there already

The outbox doesn't know anything about YouTube or email. The contract of each tool that sends says two things.

**`late`: what to do if it's late**

| It says | Example |
| --- | --- |
| `send`: send it anyway | A sermon video |
| `newest`: send only the newest | The website |
| `drop`: drop it once its time is over | A bulletin for last Sunday, a message about this Sunday |

Its time is over at the end of the day of its service. Something that isn't about a service is never too late. A church can change this for each tool, in the settings. Something with a day of its own, in `goes_out`, isn't sent late and isn't dropped: [ChurchKit asks for a new day](flows.md#when-it-goes-out-and-where-it-goes).

**When the newest one is up, the older ones are closed with it,** as `there`. Everything in them is in it. Their steps are done, and nobody is told that something was dropped.

**`there_already`: what to do if it's there already**

| It says | Example |
| --- | --- |
| `once`: never send it twice | A video, a post, a message |
| `replace`: put the new one in its place. It's also sent again by itself when it's out of date | The website, a bulletin in a folder |

If the same bulletin is made again, the new one takes its place. ChurchKit keeps a mark of each file that it put somewhere. If the one that's there has another mark, someone else changed it, and it's never replaced. ChurchKit says which one it is.

### What a file is called

**Every file that ChurchKit puts somewhere for people begins with the date, and says what it's of:** `2026-03-08-the-good-shepherd.mp4`, or `2026-03-08-bulletin.pdf`. That's so in a folder on this computer or in Google Drive, and for a file that goes along with a message. So this week's never replaces last week's, and a folder is in order by itself.

- **The date** is the day of the sermon or the service, and not the day that the file was made. Something without a day, like a song, has the day on which it was first put there.
- **What it's of** is a sermon's title, and otherwise what it is, like `bulletin`. It's in small letters, with hyphens.
- **If two would have the same name,** what tells them apart comes at the end: `2026-03-08-bulletin-evening-service.pdf`.
- **The name stays** if the same thing is put there again, even if the title was corrected in between. So a link that someone has still works, and nothing is there twice.

A recording that a person put into the folder keeps the name that they gave it.

### If it went out by email

An email can't be replaced. If a bulletin that went out by email is corrected on Saturday, whoever approves the new one [also hears who has the old one](lists.md#send-again), and says whether they should get the new one. If nobody approves it, an admin is asked. After a yes, it goes to the same people.

## Taking something back

- **To change a post that's up,** the agent uses `change-post`, with the new words. They're kept with the entry, and they're in the record once the change is up. If the old ones came from a step with an `approval` line, the new ones need that yes first.
- **To hide a post,** there's `hide-post`. ChurchKit doesn't hide the last place where a sermon can be played, unless someone says so. Then the agent sets `last_one`.
- **If someone removed a post on the website itself,** ChurchKit notices the next time it looks, and asks what to do. It doesn't post it again by itself.
- **To send something again on purpose,** someone says so. The old post is taken off the record first, with `churchkit record unset`, and the log keeps it.
- **To take something out before it goes,** there's `churchkit outbox drop c2d8`, with a `--reason`. The step that was waiting for it is skipped. Taking a sermon off its flow does the same for everything that flow still has in the outbox.

> **Open:** [What if a post is changed or removed on the website?](open-questions.md#posts-changed-there)

## Who empties it

A flow sends what it can right away: code in the background, and the agent with what's in [`do_now`](running.md#what-can-be-in-do_now). It stays open until that's done. What can't go out now stays here, and [the flow finishes without it](flows.md#when-a-flow-is-finished).

**What's left is part of [the look each morning](agent.md#the-look-each-morning).** It has no round of its own.

```mermaid
flowchart TD
  wake["The schedule starts the agent.<br>It looks at everything that's open"]
  check{"Does the provider<br>work again?"}
  waits(["It goes on waiting"])
  who{"Who can<br>send it?"}
  code["ChurchKit sends it<br>in the background"]
  agent["It's in <b>do_now</b>,<br>and the agent sends it"]
  look(["ChurchKit looks<br>whether it's there"])

  wake --> check
  check -->|no| waits
  check -->|yes| who
  who -->|code or a helper| code
  who -->|the agent| agent
  code --> look
  agent --> look
```

[Who does it](agent-tasks.md#who-does-it-the-agent-or-a-helper) is decided the same way as in a flow. A new session of the agent itself can send. An outside helper never does.

- **A provider that's broken is checked first,** if something waits for it. Otherwise, nobody would notice that YouTube is back. If code does the check, any command does it, once an hour at most. If the agent has to, it's once a day.
- **If someone says that it's fixed,** nobody waits for the morning. The agent runs `churchkit provider check main-channel`, and if it passes, everything that waited for it goes out.
- **If something has a time to go out,** like Wednesday at noon, that's a task on the agent's schedule that runs once, a few minutes after noon. ChurchKit says so in `do_now` when it gets its time.

When a link comes in late, whatever waited for it in the outbox is sent next. No flow has to be open for that. A page on the website gets its video then, even weeks later.

## Only one computer sends

If ChurchKit is on more than one computer, only one of them sends. [The church's records](work-files.md#computers) say which one. That one also asks people, reminds them, and has the agent's schedule. The others can make things, and leave what's ready in the outbox. `churchkit setup run send-from-here` lets another computer do the sending.

That way, two computers never post the same sermon or ask the pastor twice.

**Which computer this is** can't be in the church's folder, because every copy of it would say the same. It's in [a small file outside of it](work-files.md#this-computer), `~/.churchkit/computer.json`, together with the path of the church's folder. A folder with another path is only a copy. It never sends anything, so anyone can try something with one.

**If that computer is lost,** the new one starts from what was last saved, and ChurchKit saves right after each thing it sends. It still doesn't trust that completely. It looks first before it sends anything that was waiting. If it can't look, like with an email, it asks the admin.

## What doesn't go through it

- **A question to someone,** like asking the pastor for a yes. [The question](approvals.md#the-question) keeps track of that itself. A message that doesn't need an answer does go through the outbox, like telling an admin that something broke.
- **Saving to the church's own repository.**
- **Anything that's only fetched or made,** like a transcript or a picture.

## What is always true

1. **Nothing goes out without an entry,** except a question and the church's own saved work.
2. **Nothing is sent again on a guess.**
3. **One provider that's down never holds up another.**
4. **Nothing disappears quietly.** If something is dropped, the admin hears about it.
