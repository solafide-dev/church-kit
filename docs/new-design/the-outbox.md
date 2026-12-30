# The outbox

Everything ChurchKit sends to an outside place goes through the outbox: a video to YouTube, a post to Facebook, a file to Drive, the bulletin by email, a page to the
website, a reminder to someone who serves.

Most of the time, you won't notice it. Something goes in, and a moment later it's sent. The outbox matters on the day a place can't be reached.

## When a place is down

Say YouTube signs the church out, and nobody fixes it for three weeks. The Sunday flow still runs every week. The video is made, Facebook gets its post, and the
website is updated. Only the YouTube video waits.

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

- **The flow goes on.** Everything that doesn't need the video's link is done. The flow says that it's only waiting for YouTube, and doesn't hold up the next one.
  [Flows](flows.md#steps-after-one-that-sends) explains what happens to a step that uses the link.
- **The admin hears about it once,** when YouTube stops working, with what to do.
- **The website shows the sermon without the video.** When the video is up, the page gets it.
- **Each video keeps its own date,** the day the sermon was preached.
- **Nobody has to run the old flows again.** When YouTube works, the outbox sends what's there.

## The life of an entry

There's one entry for each thing and each provider it goes to. A sermon that goes to YouTube and Facebook has two, and each one goes its own way.

```mermaid
flowchart TD
  waiting["<b>waiting</b>"]
  sending["<b>sending</b>"]
  sent["<b>sent</b>"]
  there(["<b>there</b>"])
  unsure["<b>not sure</b>"]
  failed["<b>failed</b>"]
  dropped(["<b>dropped</b>"])

  waiting -->|it's its turn| sending
  sending -->|the place took it| sent
  sending -->|the place can't be reached| waiting
  sent -->|ChurchKit looked, and it's there| there
  sending -->|it broke off partway| unsure
  unsure -->|it's there| there
  unsure -->|it isn't there| waiting
  sending -->|the place refused it| failed
  failed -->|it's fixed| waiting
  waiting -->|it's too late to be useful| dropped
```

| State | What it means | What happens next |
| --- | --- | --- |
| `waiting` | It hasn't been sent, or the place can't be reached | It's sent as soon as the provider works |
| `sending` | A worker or the agent is doing it now | If it ends without an answer, it's `not sure` |
| `sent` | The place said it took it | ChurchKit looks for it at the place |
| `there` | ChurchKit found it at the place, and it's right | Nothing. It's finished, and the link is saved |
| `not sure` | The sending broke off, so it could have gone out or not | ChurchKit looks at the place before it does anything else. If it can't tell, it asks the admin |
| `failed` | The place refused it, like a video that's too long | The admin hears why. It waits until someone fixes it |
| `dropped` | It was too late to be useful, or someone took it out | Nothing. The admin is told |

Some places don't let ChurchKit look. Then an entry stays at `sent`, and ChurchKit says that it couldn't check.

**What's waiting keeps its files.** The video stays on the computer as long as its entry is open. On a new computer, it's made again from the church's records. If that isn't possible, because the recording is gone, the entry has failed, and the admin hears why.

## Before anything is sent

ChurchKit checks three things every time, even if the entry has been waiting for weeks:

1. **Is any piece waiting for a yes?** A yes stays good while an entry waits. If a piece was changed since then and its step has an `approval` line, it needs a new yes, and then the new version goes out.
2. **Is the provider working?**
3. **Is it there already?**

## When it's late, and when it's there already

The outbox doesn't know anything about YouTube or email. Each tool that sends says two things about its own work.

**What to do if it's late:**

| Choice | Example |
| --- | --- |
| Send it anyway | A sermon video |
| Send only the newest | This week's announcements |
| Drop it after its day | A reminder about serving last Sunday |

**What to do if it's there already:**

| Choice | Example |
| --- | --- |
| Never send it twice | A video or a post |
| Replace it | A page on the website |

A church can change the first one in the tool's settings.

## What an entry looks like

```json
{
  "entry": "c2d8",
  "tool": "youtube.post-video",
  "for": "sermon/2026-03-08-the-good-shepherd",
  "state": "waiting",
  "why": "YouTube is signed out",
  "tries": 2,
  "added": "2026-03-08T18:20:05Z",
  "last_try": "2026-03-15T13:00:12Z",
  "link": null
}
```

Entries are saved with the church's records, so another computer knows what has gone out too. Every change is also written in the log.

## Who empties it

A flow tries to send right away. Whatever is left is picked up by a check that runs a few times a day, on the agent's own schedule. The check only looks at the outbox, so it doesn't
start a flow, and it does nothing when nothing is waiting.

If the agent has to do the sending, such as in a browser, it gets an agent task like any other.

When a link comes in late, the steps that use it are done again. That's how the sermon's page on the website gets its video, even weeks later. A step that was waiting for the link starts then.

## Only one computer sends

If ChurchKit is on more than one computer, only one of them sends. The church's records say which one. That one also asks people, sends reminders, and has the agent's schedule. The others can make things, and leave what's ready in the outbox. Letting another computer
do the sending is one command.

That way, two computers never post the same sermon or ask the pastor twice.

**If that computer is lost,** the new one starts from what was last saved, and ChurchKit saves right after each thing it sends. It still doesn't trust that completely. It looks at the place before it sends anything that was waiting. If it can't look, like
with an email, it asks the admin first.

## What doesn't go through it

- **A question to someone,** like asking the pastor for a yes. The tool that asks keeps track of that. A message that doesn't need an answer, like telling an admin that something broke, does go through it.
- **Saving to the church's own repository.**
- **Anything that's only fetched or made,** like a transcript or a picture.

## What is always true

1. **Nothing goes out without an entry,** except a question and the church's own saved work.
2. **Nothing is sent again on a guess.**
3. **One place that's down never holds up another.**
4. **Nothing disappears quietly.** If something is dropped, the admin hears about it.
