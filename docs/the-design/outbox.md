# The outbox

Everything that ChurchKit sends goes through the outbox: a video to YouTube, a post to Facebook, a file to Drive, the bulletin by email, a page to the website, a reminder to someone who serves.

Most of the time, nobody notices it. Something goes in, and a moment later it's sent. The outbox matters on the day that a website can't be reached.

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

- **The flow goes on.** Everything that doesn't need the video's link is done. The flow says that it's only waiting for YouTube, and it doesn't hold up the next one.
  [Flows](flows.md#steps-after-one-that-sends) explains what happens to a step that uses the link.
- **The admin hears about it once,** when YouTube stops working, with what to do.
- **The website shows the sermon without the video.** When the video is up, the page gets it.
- **Each video keeps its own date,** the day the sermon was preached, if the website has a field for that.
- **Nobody has to run the old flows again.** When YouTube works, the outbox sends what's there.

## The life of an entry

There's one entry for each thing and each configured provider it goes to. A sermon that goes to YouTube and Facebook has two, and each one goes its own way.

```mermaid
flowchart TD
  waiting["<b>waiting</b>"]
  sending["<b>sending</b>"]
  sent["<b>sent</b>"]
  there(["<b>there</b>"])
  unsure["<b>not-sure</b>"]
  failed["<b>failed</b>"]
  dropped(["<b>dropped</b>"])

  waiting -->|it's its turn| sending
  sending -->|the provider took it| sent
  sending -->|the provider can't be reached| waiting
  sent -->|ChurchKit looked, and it's there| there
  sending -->|it broke off partway| unsure
  unsure -->|it's there| there
  unsure -->|it isn't there| waiting
  sending -->|the provider refused it| failed
  failed -->|it's fixed| waiting
  waiting -->|it's too late to be useful| dropped
```

| State | What it means | What happens next |
| --- | --- | --- |
| `waiting` | It hasn't been sent, or the provider can't be reached | It's sent as soon as the provider works |
| `sending` | A worker or the agent is doing it now | If it ends without an answer, it's `not-sure` |
| `sent` | The provider said it took it | ChurchKit looks for it there |
| `there` | ChurchKit found it, and it's right | Nothing. It's finished, and the link is saved |
| `not-sure` | The sending broke off, so it could have gone out or not | ChurchKit looks before it does anything else. If it can't tell, it asks the admin |
| `failed` | The provider refused it, like a video that's too long | The admin hears why. It waits until someone fixes it |
| `dropped` | It was too late to be useful, or someone took it out | Nothing. The admin is told |

Some providers don't let ChurchKit look. Then an entry stays at `sent`, and ChurchKit says that it couldn't check.

**What's waiting keeps its files.** The video stays on the computer as long as its entry is open. On a new computer, it's made again from the church's records. If that isn't possible, because the recording is gone, the entry has failed, and the admin hears why.

## What an entry looks like

```json as=outbox-entry
{
  "entry": "c2d8",
  "tool": "main-channel.post-video",
  "about": "sermon/2026-03-08-the-good-shepherd",
  "run": "sunday/2026-03-08-the-good-shepherd",
  "step": "youtube",
  "sends": { "sermon.posts.main-channel.post-video.title": 1, "sermon.posts.main-channel.post-video.words": 1, "sermon.video": 1, "sermon.subtitles": 1 },
  "state": "waiting",
  "why": "YouTube is signed out",
  "tries": 2,
  "added": "2026-03-08T22:20:05Z",
  "last_try": "2026-03-15T13:00:12Z",
  "late": "send",
  "there_already": "once"
}
```

It names the fields and their versions, and not the words themselves. [Every field of an entry](work-files.md#outbox-entry) is in the details.

Entries are saved with the church's records, so another computer knows what has gone out too. Every change is also written in the log.

A message to a person is an entry as well. It says who gets it, and the exact words. It has no address, because the outbox is saved to the repository, and addresses are looked up only when a message is sent.

## Before anything is sent

ChurchKit checks these every time, even if the entry has been waiting for weeks:

1. **Is anything in it waiting for a yes?** A yes stays good while an entry waits. If a field was changed since then and its step has an `approval` line, it needs a new yes, and then the new version goes out.
2. **Has it been tested?** The first time a provider is used for this, [the church sees a test](tools.md#setting-one-up).
3. **Is it the day?** A sermon can have [a day to go out](flows.md#when-it-goes-out-and-where-it-goes).
4. **Does it break one of [the church's own rules](flows.md#a-church-s-own-rules)?**
5. **Is the provider working?**
6. **Is it there already?**

**The entry is taken before the sending begins.** If the agent has it, no program sends it at the same time, and the other way around. That's true for a flow, a second flow and a request in a chat.

## Is it there already?

ChurchKit asks the provider's `find-post`, or whatever tool the contract names in `finds`. It looks for the sermon's own post, whether ChurchKit put it there or a person did.

- **By its id,** if ChurchKit knows it. That's sure.
- **By its title,** close to the sermon's date. Capital letters don't matter. If the title was given to another sermon that ChurchKit knows, that one doesn't count.
- **Hidden ones count too,** like a draft or a video that only people with the link can see.

If it's found, the link is saved, and nothing is sent.

### When it isn't clear

A post can break off right at the end. ChurchKit doesn't know if it went out, and a website can take a while to show what it took. So "it isn't there" is only believed after some time. Each provider says how long, in `shows_within`: ten minutes for most, and an hour for Facebook.

If a website gives a post its id before the last step, ChurchKit saves that id first. Then it can ask for exactly that one.

Until it's clear, nobody sends it another way, and nobody does it by hand. If the time is up and it isn't there, it's sent again. If ChurchKit can't look, it asks the admin.

> **Open:** [When does "it isn't there" count?](open-questions.md#shows-late)

## When it's late, and when it's there already

The outbox doesn't know anything about YouTube or email. The contract of each tool that sends says two things.

**`late`: what to do if it's late**

| It says | Example |
| --- | --- |
| `send`: send it anyway | A sermon video |
| `newest`: send only the newest | The website |
| `drop`: drop it once its time is over | A bulletin for last Sunday, a reminder, a story |

A church can change this for each tool, in the settings.

**`there_already`: what to do if it's there already**

| It says | Example |
| --- | --- |
| `once`: never send it twice | A video, a post, a message |
| `replace`: put the new one in its place | The website, a bulletin in a folder |

**A file always has its date and what it's for in its name,** like `2026-03-08 Morning worship, bulletin.pdf`. So this week's never replaces last week's. If the same bulletin is made again, the new one takes its place. A file that someone else changed in the folder is never replaced. ChurchKit says which one it is.

## Taking something back

- **To change a post that's up,** the agent uses `change-post`. If the words came from a step with an `approval` line, the new ones need that yes first.
- **To hide a post,** there's `hide-post`. ChurchKit doesn't hide the last place where a sermon can be played, unless someone says so.
- **If someone removed a post on the website itself,** ChurchKit notices the next time it looks, and asks what to do. It doesn't post it again by itself.
- **To send something again on purpose,** someone says so. The old post is taken off the record first, and the log keeps it.
- **To take something out before it goes,** there's `churchkit outbox drop c2d8`. The step that was waiting for it is skipped.

> **Open:** [What if a post is changed or removed on the website?](open-questions.md#posts-changed-there)

## Who empties it

A flow tries to send right away. Whatever is left is picked up by [a regular check](agent.md#the-schedule) that runs a few times a day. It only looks at the outbox, so it doesn't start a flow, and it does nothing when nothing is waiting.

If the agent has to do the sending, such as in a browser, it gets an agent task like any other.

When a link comes in late, the steps that were waiting for it start. A page on the website gets its video then, even weeks later.

## Only one computer sends

If ChurchKit is on more than one computer, only one of them sends. [The church's records](work-files.md#computers) say which one. That one also asks people, sends reminders, and has the agent's schedule. The others can make things, and leave what's ready in the outbox. `churchkit setup send-from-here` lets another computer do the sending.

That way, two computers never post the same sermon or ask the pastor twice.

**If that computer is lost,** the new one starts from what was last saved, and ChurchKit saves right after each thing it sends. It still doesn't trust that completely. It looks first before it sends anything that was waiting. If it can't look, like with an email, it asks the admin.

> **Open:** [Does only one computer send?](open-questions.md#one-computer)

## What doesn't go through it

- **A question to someone,** like asking the pastor for a yes. [The question](approvals.md) keeps track of that itself. A message that doesn't need an answer does go through the outbox, like telling an admin that something broke.
- **Saving to the church's own repository.**
- **Anything that's only fetched or made,** like a transcript or a picture.

## What is always true

1. **Nothing goes out without an entry,** except a question and the church's own saved work.
2. **Nothing is sent again on a guess.**
3. **One provider that's down never holds up another.**
4. **Nothing disappears quietly.** If something is dropped, the admin hears about it.
