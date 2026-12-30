# Approvals and asking

Some things shouldn't go out until a person has seen them. A church decides what those are, step by step, in its flows.

## One line on a step

```yaml
  - name: picture
    tool: churchkit.make-card
    approval: elder
```

With that line, the step isn't done when the picture is made. It's done when an elder has said yes to it.

```mermaid
flowchart TD
  make["Make the picture"]
  ask["Ask an elder right away"]
  answer{"What do they say?"}
  done(["The step is done.<br>Other steps can use the picture"])
  again["Make it again<br>with their note"]
  stop["It waits, and nothing<br>uses the picture"]

  make --> ask
  ask --> answer
  answer -->|yes| done
  answer -->|a change| again
  again --> ask
  answer -->|no| stop
```

**Until the yes, nobody else gets the picture.** The video isn't made and the post isn't sent, because the picture they need isn't there yet. The rest of the flow goes on.

A step without the line is done as soon as its work is done. Nobody is asked.

## Who's asked

| To ask | Write |
| --- | --- |
| Anyone with a title | `approval: elder` |
| One person | `approval: John Carter` |
| Whoever has a role that day | `approval: preacher` |
| Two of them, or all of them | `approval: { who: elder, how_many: 2 }`, or `how_many: all` |
| Someone else if nobody answers | `approval: { who: preacher, then: elder, after: 1 day }` |

If one yes is enough, the first one settles it, and the others are told that they don't have to answer anymore. Two titles for one person count once, and so do two people who answer from the same address.

An admin can also say yes, without being asked. If a church wants only the people it named, it adds `only: true`. The person who set ChurchKit up is the **owner**, and the first admin.

## The message

Each step sends its own message, right away. A question about the summary and a question about the picture are two conversations, so an answer can only mean one thing.

ChurchKit writes the message, and it makes sense to someone who hasn't seen anything else. It says who's asking and for which church, shows the real words or the real picture, says where it will be used, and asks what should be different if something isn't right.

If the tool made several to choose from, like three pictures, the message shows all of them. The answer says which one, and that's the one that's approved.

The agent sends the message exactly as written. It brings back the reply word for word, and says whether it's a yes, a no or a change. If it isn't sure, it says so, and the question stays open. If a program can send and read the messages, the agent doesn't
carry them. Understanding the reply still takes an AI, so the agent or a helper gets that part as an agent task.

How each person is reached is kept with that person: the chat, email, Muse Network. They can have more than one, in order.

## What an answer counts for

| They say | It counts as | What happens |
| --- | --- | --- |
| "Looks great, go ahead" | **Yes** | It's saved with the picture, and the step is done |
| "Yes, but make the title larger" | **Change** | It isn't a yes yet. The step does it over, and they see the new one |
| "The YouTube text is good, Facebook is too long" | **Yes** to one, **change** for the other | Only the Facebook text is done over |
| "No, not this one" | **No** | The step waits |
| "Let me think about it" | **Not an answer yet** | The question stays open |

Only a clear yes is a yes. The exact words are saved, along with who said them, when, and how. A reply only counts if it comes from the address or account that's saved for that person.

**A yes covers the version they saw.** If the picture changes afterward, that yes is gone, and they're asked about the new one. A yes to something else stays. Looking at something never changes what was asked, and never asks again.

**A no stays** until that person takes it back, or someone who's allowed to settle it does. If what they objected to was changed, they're shown the new version. A yes from someone else doesn't cancel it.

**If they change their mind** before it has gone out, it's held. If it's already posted, ChurchKit says where it is and asks an admin what to do. It doesn't take anything down by itself.

## When two people are asked, and one wants a change

```mermaid
sequenceDiagram
  participant Jim
  participant K as ChurchKit
  participant John
  K->>Jim: Is this picture okay?
  K->>John: Is this picture okay?
  Jim->>K: Please use a different one
  K->>John: Jim asked for a change. You'll get a new one when it's ready.
  Note over K: The step makes a new picture
  K->>Jim: Here's the new picture
  K->>John: Here's the new picture
```

Everyone who was asked hears about it, the same way they were asked. If John answers the old question anyway, his answer is saved and counts for what he saw. He's told that a newer one is coming.

## When nobody answers

A step can say who's next, and after how long. If it doesn't, an admin hears about it after three days. **Silence is never a yes.** Everything that doesn't need the piece goes on.

The regular check looks for questions that are due for a reminder ([The agent and its schedule](the-agent.md)).

## When a person gives it

If the pastor writes the summary, the step that would have written it is done. If the pastor is someone who could approve it, that's the approval too. Nobody asks them about their own words.

| Where it came from | Does it need the yes that the step asks for? |
| --- | --- |
| Someone who can approve it | No. Giving it is the yes |
| Someone who can't | Yes |
| The owner, in the agent's chat | No, unless the step says `only: true` for someone else |
| A source the church trusts, like its planning program or a form | No |
| The agent or a helper | Yes |
| A person's words, improved by the agent | Yes. The new words are the agent's |

## On a step that sends

The yes comes first there, since it's too late afterward:

```yaml
  - name: youtube
    tool: youtube.post-video
    approval: admin
```

The admin sees everything exactly as it will go out: the title, the words, the picture and the video. It's posted after the yes. This is for churches that want one last look, even if each piece already has its own.

## What can't be sent

**If someone was asked about a piece and hasn't said yes, nothing can send it.** Not this flow, not another one, and not a request in a chat. The tool says whose yes is missing. It doesn't send anyone a message about it.

If someone asks "Why isn't the sermon posted yet?", the agent looks and answers. A question isn't a request to post it.

When the owner says "Post it" in the chat, that's a yes to everything that's still waiting for one, unless a step says `only: true` for someone else. The agent shows what's going out first.

A piece that nobody was asked about goes out.

## When a flow forgets to ask

ChurchKit doesn't decide for a church what needs a yes. Two things help it not to forget:

- **The skill for writing flows.** When the agent writes or changes a flow, it looks at everything the flow makes that people will see: pictures, summaries, posts. If nobody approves one of them, it asks: "Nobody approves the summary. Should someone?" The answer goes into the flow.
- **`churchkit flow show`** has a column that says who approves what each step makes, and "nobody" where the line is missing.

## When someone asks for a change in a chat

"Can you update the description of last week's sermon?" There's no flow there, so a skill covers it. If it's something people will see, the agent shows the new version and saves it after the person says it's right.

If the piece came from a step with an `approval` line, the new version needs that yes again. If the person in the chat can give it, their "looks good" is the yes. If they can't, ChurchKit asks whoever can.

## Asking for something that's missing

Some things only a person can give, like the title of next week's sermon. Nobody has to write that into a flow. If a step needs a title, no step makes one, and the sermon doesn't have one, ChurchKit asks.

The church says once who to ask, and who's next if they don't answer. If it hasn't, an admin is asked. When someone gives the title, whatever was waiting for it goes on. If it was given somewhere else in the meantime, the question is closed, and no reminder follows.

## Asking something else

A flow can have a step that asks a plain question with `churchkit.ask`, like "Does the video play with sound on your phone?" An answer to that is never a yes to anything.

It also works for a decision that has nothing to do with a sermon, like a new line on the church's website. Everyone sees the exact words, and the answer only covers those.

## Changes to ChurchKit itself

A change to a flow, a setting, or someone's title takes a yes too, from an admin unless the church says otherwise. Until then, everything goes on the way it was.

## What the agent may never do

- Say yes for a person, or treat its own check as an approval.
- Shorten or improve what someone said.
- Take an `approval` line out of a flow because it's in the way.
- Post something because someone asked why it isn't posted.
