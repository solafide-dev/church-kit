# Approvals and asking

Nothing goes out until the right people have said yes. This page explains whose yes it takes, how they're asked, and what an answer counts for.

## A yes belongs to a piece

A sermon has a title, a picture, a description and more. Each one is a piece, and each piece keeps its own approval: who said yes, when, how, and to which version.

```mermaid
flowchart TD
  t["<b>Title</b><br>given by the pastor<br>approved"]
  p["<b>Picture</b><br>made by the agent<br>approved by John"]
  d["<b>Description</b><br>written by the agent<br>nobody has said yes"]
  post{"Can it be posted?"}
  no(["Not yet. The description<br>is waiting for John"])

  t --> post
  p --> post
  d --> post
  post --> no
```

When every piece that goes out has its yes, the whole thing is approved. Any tool that sends something looks at this first, in a flow or outside of one. If a yes is missing, the tool refuses and
says whose. It doesn't send anyone a message about it.

## Whose yes it takes

The church decides that once, for each kind of piece:

```toml
# config/who-may.toml
[approve]
title = { role = "preacher" }
picture = { title = "elder" }
description = { title = "elder", yes = 2 }
bulletin = { title = "elder", only = true }
everything_else = { title = "admin" }
```

- **This is who gets asked.** An admin can also approve any of it, without being asked. With `only = true`, nobody else can, not even an admin.
- **Someone always can.** The person who sets ChurchKit up is the **owner**, and the first admin. The owner is whoever writes in the agent's own chat. For anything the church hasn't decided, an admin is asked.
- **It can take more than one person:** any elder, two elders (`yes = 2`), every elder, or an elder and an admin. If one is enough, the first yes settles it, and the others are told that they don't have to answer anymore.
- **A flow can ask for more, never for less.** One flow can also ask the guest preacher. It can't leave out someone the church always asks.
- **Two titles for one person count once.** So do two people who answer from the same address.

## Giving a piece is approving it

If the pastor gives the title, and the pastor can approve titles, it's approved. Nobody asks the pastor about it again.

| Where it came from | Does it need a yes? |
| --- | --- |
| Someone who can approve it | No |
| Someone who can't | Yes |
| The owner, in the agent's chat | No, unless the church says that only someone else can |
| A source the church trusts, like its planning program or a form | No |
| The agent or a helper | Yes, always |
| A person's words, improved by the agent | Yes. The new words are the agent's |

So on a Sunday morning, someone who's allowed to can give the missing title in the chat, and the sermon goes out. If the pastor had been asked for it, that question is closed, and no reminder follows.

When the owner says "Post it" in the chat, that's a yes to everything that's still waiting for one, unless the church says that only someone else can. The agent shows what's going out first.

## The approval step

In a flow, one tool does the asking. It collects everything that was made and has no yes yet, and sends each person **one message** with everything that's theirs.

```mermaid
flowchart TD
  gather["Collect every piece<br>that has no yes"]
  sort["Sort them by who has to approve"]
  john["John gets one message:<br>the picture and the description"]
  ruth["Ruth gets one message:<br>the bulletin"]
  replies["Save each answer with its piece"]
  all{"Does every piece<br>have its yes?"}
  done(["Approved"])
  change["Change what they asked for"]

  gather --> sort
  sort --> john
  sort --> ruth
  john --> replies
  ruth --> replies
  replies --> all
  all -->|yes| done
  all -->|no| change
  change --> gather
```

A church can add a **final approval** to its flow: one last look at everything together, exactly as it will go out. It takes one more yes, even if every piece already has its own.

## The message

ChurchKit writes it, and it makes sense to someone who hasn't seen anything else. It says who's asking and for which church, shows the real words and the real picture, says where it will go and when, and asks what
should be different if something isn't right.

The agent sends it exactly as written. It brings back the reply word for word, and says for each piece whether it's a yes, a no or a change. If it isn't sure, it says so, and the question stays open.

If a program can send and read the messages, the agent doesn't carry them. Reading what someone meant still takes an AI, so the agent or a helper gets that part as an agent task.

How each person is reached is kept with that person: the chat, email, Muse Network. They can have more than one, in order.

## What an answer counts for

| They say | It counts as | What happens |
| --- | --- | --- |
| "Looks great, go ahead" | **Yes** | Saved with each piece they were shown |
| "Yes to the picture, but the description is too long" | **Yes** to one, **change** for the other | Only the description is done over |
| "Yes, but make the title larger" | **Change** | It isn't a yes yet. They see the new one |
| "No, not this one" | **No** | It stops |
| "Let me think about it" | **Not an answer yet** | The question stays open |

Only a clear yes is a yes. The exact words are saved, along with who said them, when, and how. A reply only counts if it comes from the address or connection that's saved for that
person.

**A yes covers the version they saw.** If the title changes afterward, the yes to the title is gone, and the yes to the picture stays. Looking at something never changes what was asked, and never asks again.

**A no stays** until that person takes it back, or someone who's allowed to settle it does. If what they objected to was changed, they're shown the new version and asked again. A yes from someone else doesn't cancel it.

**Someone changes their mind after enough people said yes.** If it hasn't gone out yet, it's held, and it's handled like any other change or no. If a no comes after something was posted, ChurchKit says where it is and asks an admin what to do. It doesn't take anything down by itself.

## When something changes while people are being asked

John and Jim were both asked. Jim wants a different picture.

```mermaid
sequenceDiagram
  participant Jim
  participant K as ChurchKit
  participant John
  K->>Jim: Can this go out?
  K->>John: Can this go out?
  Jim->>K: Please use a different picture
  K->>John: Jim asked for a change. You'll get a new one when it's ready.
  Note over K: A new picture is made
  K->>Jim: Here's the new picture
  K->>John: Here's the new picture
```

- **Everyone who was asked hears about it,** the same way they were asked.
- **They only see what changed.** What they already approved stays approved.
- **Changes that come close together make one message,** not five.
- **If John answers the old question anyway,** his answer is saved and counts for what he saw. He's told that a newer one is coming.

## When nobody answers

The church decides that too: who's next, after how long, and whether the next person can approve or only goes to find out.

```mermaid
flowchart LR
  a["Ask the preacher"]
  b["After 3 hours:<br>ask whoever runs media<br>to find out"]
  c["After 1 day:<br>ask an elder"]
  d["Nobody left:<br>tell an admin, and wait"]

  a --> b
  b --> c
  c --> d
```

If the church hasn't decided, an admin hears about it after three days. **Silence is never a yes.** Everything that doesn't depend on the answer goes on.

The regular check looks for questions that are due for a reminder ([The agent and its schedule](the-agent.md)).

## Asking for something else

The same tool also asks:

- **for something that's missing,** like a title or a passage,
- **a plain question,** like "Does the video play with sound on your phone?" An answer to that is never a yes to anything,
- **for a decision that has nothing to do with a sermon,** like a new line on the church's website. Everyone sees the exact words, and the answer only covers those.

## Changes to ChurchKit itself

A change to a flow, a setting, who may approve, or someone's title also takes a yes, from an admin unless the church says otherwise. Until then, everything goes on the way it was.

## What the agent may never do

- Say yes for a person, or treat its own check as an approval.
- Shorten or improve what someone said.
- Ask people outside of the approval step because it noticed that a yes is missing.
- Post something because someone asked why it isn't posted.
