# Approvals and questions

Some things shouldn't go out until a person has seen them. A church decides what those are, step by step, in its flows.

## One line on a step

```yaml as=flow.steps
- name: picture
  tool: churchkit.make-card
  approval: title.elder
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

**Until the yes, no other step gets the picture.** The video isn't made and the post isn't sent, because the picture that they need isn't there yet. The rest of the flow goes on.

A step without the line is done as soon as its work is done. Nobody is asked.

## Who's asked

Most of the time, it's one name: a [title, a role or a person](people.md). For everything else, there's a longer form.

| To ask | Write |
| --- | --- |
| Anyone with a title | `approval: title.elder` |
| One person | `approval: person.john-carter` |
| Whoever does something that day | `approval: role.preacher` |
| Any elder, or an admin | `approval: { who: [title.elder, title.admin] }` |
| Two elders | `approval: { who: title.elder, how_many: 2 }` |
| Every elder | `approval: { who: title.elder, how_many: all }` |
| An elder **and** an admin | `approval: { who: [title.elder, title.admin], how_many: one-of-each }` |
| One after the other | `approval: { who: title.elder, in_turn: 1 day }` |

And what happens if nobody answers:

```yaml as=asking
who: role.preacher
if_nobody_answers:
  - after: 3 hours
    another_way: true
  - after: 1 day
    ask: title.elder
  - after: 1 day
    ask: role.media
    can_approve: false
```

The preacher is asked. After three hours, they're asked again, another way. A day later, the elders are asked. A day after that, whoever does media that day is asked to go and find out. That person can bring back an answer, but can't say yes for the preacher.

[Every field](church-files.md#who-is-asked) is in the details.

### How the yeses are counted

- **Each person counts once.** Someone who's both an elder and an admin gives one of the two yeses, not both.
- **It takes that many different people.** With `all`, it's everyone who had the title when the question was asked.
- **What counts is the last clear answer of each person.**
- **One no holds it,** however many yeses there are.
- **When there are enough, it's settled.** The others are told that they don't have to answer anymore.
- **An admin can say yes without being asked,** and that settles it. If a church wants only the people it named, it adds `only: true`.

> **Open:** [Can an admin always say yes?](open-questions.md#admin-yes)

## The question

Each step asks its own question, right away. A question about the summary and one about the picture are two conversations, so an answer can only mean one thing.

ChurchKit writes the message. It has to make sense to someone who hasn't seen anything else. So it says who's writing and for which church, shows the real words or the real picture, says what happens after a yes, and asks what should be different if something isn't right.

- **The thing itself goes along,** as an attached picture or file. It's never a link, a path or the name of a step. If a video is too big for an email, a smaller copy goes along.
- **What the tool noticed is in it,** like "The recording is silent for 40 seconds near the start."
- **If there are several to choose from,** like three pictures, the message shows all of them. The answer says which one, and that's the one that's approved.

The agent sends the message exactly as written. It brings back the reply word for word, and says whether it's a yes, a no or a change. If it isn't sure, it says so, and the question stays open. If a program can send and read the messages, the agent doesn't carry them. Understanding the reply still takes an AI, so the agent or a helper gets that as an agent task.

[The words of each message](lists.md#messages) are in the lists.

> **Open:** [What exactly does each message say?](open-questions.md#messages)

## What an answer counts for

| They say | It counts as | What happens |
| --- | --- | --- |
| "Looks great, go ahead" | **Yes** | It's saved with the picture, and the step is done |
| "Yes, but make the title larger" | **Change** | It isn't a yes yet. The step does it over, and they see the new one |
| "The YouTube text is good, Facebook is too long" | **Yes** to one, **change** for the other | Only the Facebook text is done over |
| "No, not this one" | **No** | The step waits, and an admin hears about it |
| "Let me think about it" | **Not an answer yet** | The question stays open |

Only a clear yes is a yes. The exact words are saved, along with who said them, when, and how.

**A yes covers the version they saw.** If the picture changes afterward, that yes is gone, and they're asked about the new one. A yes to something else stays. Looking at something never changes what was asked, and never asks again.

**A no stays** until that person takes it back, or someone who may [settle it](people.md#who-may-do-what) does. If what they objected to was changed, they're shown the new version. A yes from someone else doesn't cancel it.

**If they say yes one way and no another,** the no holds until the agent has asked which one they meant.

**If they change their mind** before it has gone out, it's held. If it's already posted, ChurchKit says where it is and asks an admin what to do. It doesn't take anything down by itself.

> **Open:** [What happens after a no?](open-questions.md#settling)

## How an answer finds its question

| How it was asked | How ChurchKit knows |
| --- | --- |
| By email | It's a reply to that message, from the address that's saved for that person |
| By Muse Network | It comes over that person's connection, after that question |
| In the agent's chat | It's the owner who's writing there. The agent looks up what's open for them, and hands in the one that they mean |

Someone who signs as John from another address isn't John. The agent tells an admin that it came.

If a reply is waiting in the mailbox, the regular check reads it. If someone just writes "Looks good" in the chat, the agent hands it in right away:

```text
churchkit question answer 91c0 --by person.ada-vale --means yes --words "Looks good"
```

If two questions are open and it isn't clear which one they mean, the agent asks.

An answer to an old question still counts for what that person saw. If there's a newer version, they're told that it's coming.

> **Open:** [Which command takes an answer that someone gives in the chat?](open-questions.md#chat-answers)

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

The rule says who's next, and after how long. If there's no rule, or it has run out, an admin hears about it after three days. **Silence is never a yes.** Everything that doesn't need the field goes on.

**If nobody can be asked at all,** ChurchKit doesn't wait for the time to run out. A guest preacher who isn't in the records can't be asked, so the next one is asked right away.

The regular check looks for questions that are due ([The schedule](agent.md#the-schedule)).

> **Open:** [Does ChurchKit remind people, and how often?](open-questions.md#numbers)

## When a person gives it

If the pastor writes the summary, the step that would have written it is done. If the pastor is someone who could approve it, that's the approval too. Nobody asks them about their own words.

| Where it came from | Does it need the yes that the step asks for? |
| --- | --- |
| Someone who can approve it | No. Giving it is the yes |
| Someone who can't | Yes |
| The owner, in the agent's chat | No, unless the step says `only: true` for someone else |
| A source the church trusts, like its planning program | No |
| The agent or a helper | Yes |
| A person's words, improved by the agent | Yes. The new words are the agent's |

The church says which sources it trusts under `trusted` in [its settings](church-files.md#the-church-s-settings).

> **Open:** [What does it mean that a church trusts a source?](open-questions.md#trusted)

## On a step that sends

The yes comes first there, since it's too late afterward:

```yaml as=flow.steps
- name: youtube
  tool: youtube.post-video
  approval: title.admin
```

The admin sees everything exactly as it will go out: the title, the words, the picture and the video. It's posted after the yes. This is for churches that want one last look, even if each field already has its own yes.

## What can't be sent

**If someone was asked about something and hasn't said yes, nothing can send it.** Not this flow, not another one, and not a request in a chat. The tool says whose yes is missing. It doesn't send anyone a message about it.

If someone asks "Why isn't the sermon posted yet?", the agent looks and answers. A question isn't a request to post it.

When the owner says "Post it" in the chat, that's a yes to everything that's still waiting for one, unless a step says `only: true` for someone else. The agent shows what's going out first.

What nobody was asked about goes out.

## When a flow forgets to ask

ChurchKit doesn't decide for a church what needs a yes. Two things help it not to forget:

- **The skill for writing flows.** When the agent writes or changes a flow, it looks at everything the flow makes that people will see: pictures, summaries, posts. If nobody approves one of them, it asks: "Nobody approves the summary. Should someone?" The answer goes into the flow.
- **`churchkit flow show`** has a column that says who approves what each step makes, and "nobody" where the line is missing.

## When someone asks for a change in a chat

"Can you update the description of last week's sermon?" There's no flow there, so a skill covers it. If it's something people will see, the agent shows the new version and saves it after the person says it's right.

If the field came from a step with an `approval` line, the new version needs that yes again. If the person in the chat can give it, their "looks good" is the yes. If they can't, ChurchKit asks whoever can.

## Asking for something that's missing

Some things only a person can give, like the title of next week's sermon. Nobody has to write that into a flow. If a step needs a title, no step makes one, and the sermon doesn't have one, ChurchKit asks.

- **Who's asked** is under `missing` in [the church's settings](church-files.md#the-church-s-settings), in the same form as an approval. Without it, an admin is asked.
- **One message asks for everything that's missing** for that sermon.
- **If only some of it comes back,** that's saved, and the same person is asked for the rest.
- **If it was given somewhere else in the meantime,** the question is closed, and no reminder follows.

When someone gives the title, whatever was waiting for it goes on.

## Asking something else

People can also be asked things that aren't about a step.

**What someone thinks.** "Does the video play with sound on your phone?" The agent uses `churchkit ask`. An answer to that is never a yes to anything.

**A decision,** like a new line in what the church believes. The church says who decides, and everyone sees the exact words. A yes covers those words and nothing else. If someone wants a change, everyone gets the new version. The decision is kept with every answer.

These are two kinds of question, and they never mix.

> **Open:** [How does a church decide something with ChurchKit?](open-questions.md#decisions)

## The question's file

Each question has a code and a file, `data/questions/91c0.json`, for as long as it's open. It says what was asked, about which version, who was asked and how, and what each one said. [Every field](work-files.md#question) is in the details. When it's settled, the yes is saved with the field, and the log has everything.

> **Open:** [What is kept of a question?](open-questions.md#question-file)

## What the agent may never do

- Say yes for a person, or treat its own check as an approval.
- Shorten or improve what someone said.
- Take an `approval` line out of a flow because it's in the way.
- Post something because someone asked why it isn't posted.
