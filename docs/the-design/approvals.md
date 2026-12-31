# Approvals and questions

Some things shouldn't go out until a person has seen them. A church decides what those are, step by step, in its flows.

**Decided on this page:**

- An approval is one line on a step. What the step made is shown to people right away, in a message of its own.
- **Asking for a yes, asking for something, and telling someone something work the same way.** ChurchKit writes the message, and says who gets it and how. Telling someone just needs no answer.
- The step isn't done until there's a yes, and nothing uses what it made before that.
- A step that posts can have an `approval` line, too, for one last look at the whole post. It's only there if the church writes it.
- A yes covers everything that the step made, and the message shows all of it.
- A yes is kept with the field, with who said it and when, and only for the version that they saw.
- Whoever may approve something approves it by giving it. That has to be their own words. What the agent improved needs a yes.
- **An admin can always say yes,** whoever a step names. So can the owner, in the agent's chat.
- What was shown to someone and has no yes is sent by nothing. What nobody was asked about goes out.
- A no to something that was made means "try again", with whatever they said about it. An admin can go over it, but only by saying so on purpose.
- **What someone wants different is kept with the version that they saw,** whoever they said it to. A tool that does it over finds it there. It goes on from the last version, with the files that it was drawn from, and keeps everything that was changed since the last yes.
- **When something looks off, ChurchKit holds it and asks.** It never drops it by itself, and never sends it anyway.
- **Every question lists its answers,** with numbers. People can always answer in their own words.
- "No, cancel the post" is clear, and it's done. If someone only sounds as if they want to cancel, the agent asks first.
- When someone wants a change, or something changes while people are being asked, everyone who was asked hears about it.
- Anything but a plain yes isn't a yes. The agent brings back the exact words.
- What comes from a source that the church trusts counts as approved.
- A step that has waited too long asks a person for help. They can give what's missing, say that it's there now, or stop the flow for this time.
- If a recording could belong to two sermons, ChurchKit asks.
- An answer belongs to a question if the way it came says so, like a reply in an email thread, or if its words make it clear. Otherwise, the agent asks which one was meant.
- **Whatever someone asks for that changes something is confirmed first.** Not confirmed again: an answer to something that ChurchKit asked, looking something up, and what a routine starts.
- What comes in without being asked is confirmed before anything is done: ChurchKit shows what it has for the sermon it would go to. A request for a change is answered with what it is now and what it would be.
- There's no approval step in a flow, no message that gathers everything, and no table of who approves what.
- `churchkit flow show` says who approves what each step makes, and "nobody" where nobody does. It stops nothing. In a chat, the agent shows a new version before it's saved.

Everything else here is [a proposal](the-whole-picture.md#how-to-read-the-design).

## One line on a step

```yaml as=flow.steps
- name: picture
  tool: churchkit.make-picture
  approval:
    who: [role.elder]
```

With that line, the step isn't done when the picture is made. It's done when an elder has said yes to it.

```mermaid
flowchart TD
  make["Make the picture"]
  ask["Ask an elder right away"]
  answer{"What do they say?"}
  done(["The step is done.<br>Other steps can use the picture"])
  again["Make it again<br>with their note"]
  stop["It's canceled, and the agent<br>says what was stopped"]

  make --> ask
  ask --> answer
  answer -->|yes| done
  answer -->|"no, try again"| again
  again --> ask
  answer -->|"no, cancel it"| stop
```

**Until the yes, no other step gets the picture.** The video isn't made and the post isn't sent, because the picture that they need isn't there yet. The rest of the flow goes on.

A step without the line is done as soon as its work is done. Nobody is asked.

**The yes covers everything that the step made.** `write-summary` may also find the passage and pick topics. Those are in the message too, and nothing uses them before the yes. If someone says that the passage is wrong and the summary is good, the summary has its yes, and only the passage is corrected. A church that doesn't want to wait for that gives the passage itself.

## Who's asked

Most of the time, it's one name: a [role](people.md#roles) or a person.

| To ask | Write |
| --- | --- |
| Anyone with a role | `approval: {who: [role.elder]}` |
| One person | `approval: {who: [person.john-carter]}` |
| Any elder, or one other person | `approval: {who: [role.elder, person.ada-vale]}` |
| Two elders | `approval: {who: [role.elder], how_many: 2}` |
| Every elder | `approval: {who: [role.elder], rule: all}` |
| An elder **and** an admin | `approval: {who: [role.elder, role.admin], rule: one-of-each}` |
| One after the other | `approval: {who: [role.elder], in_turn: P1D}` |

It always has the same form, and `who` is always a list.

And what happens if the answers don't come:

```yaml as=asking
who: [person.john-carter]
if_nobody_answers:
  - after: PT3H
    another_way: true
  - after: P1D
    ask: [role.elder]
  - after: P1D
    ask: [role.office]
    can_approve: false
```

John Carter is asked. After three hours, he's asked again, another way. A day later, the elders are asked. A day after that, the office is asked to go and find out. Someone there can bring back an answer, but can't say yes for him or for an elder. What they bring back is shown to those who can. If that doesn't settle it within a day, an admin hears about it.

[Every field](church-files.md#who-is-asked) is in the details.

### How the yeses are counted

- **Each person counts once.** Someone who's both an elder and an admin gives one of the two yeses, not both.
- **It takes that many different people.** With the rule `all`, it's everyone who had the role when the question was asked.
- **What counts is the last clear answer of each person.**
- **One no holds it,** however many yeses there are.
- **When there are enough, it's settled.** The others are told that they don't have to answer anymore.
- **If one message is about several things,** like three clips, the yeses are counted for each one by itself. "All of them look good" is a yes to all, if all of them can be made. [Only a number isn't](#several-things-in-one-message). If only one can be used, like of three pictures, the agent asks which one.
- **An admin can always say yes,** without being asked, and that settles it. If someone said no, it takes [an override](#after-a-no).
- **If fewer people can be reached than yeses are needed,** ChurchKit doesn't wait for something that can't come. It asks the next ones right away, or tells an admin why.

## Asking and telling

There are three ways to bring a person into a flow, and they all work the same way:

| In a flow | What it's for | When the step is done |
| --- | --- | --- |
| [`approval`](#one-line-on-a-step), a line on a step | A yes to what the step made | When the yes is in |
| `churchkit.ask`, a step | Something that a person gives, [like a title](#asking-for-something-thats-missing) | When the answer is saved |
| `churchkit.notify`, a step | Something that [a person should hear](#telling-someone) | When the message is sent |

A tool never contacts anyone by itself, so an email provider has no tool for asking:

```mermaid
flowchart TD
  tool["A step or a tool says<br>what a person is needed for"]
  who["<b>Who?</b> The step says it,<br>or the church's settings"]
  how["<b>How?</b> That person's entry says it,<br>like Muse Network or email"]
  words["ChurchKit writes the message"]
  send["That provider's <b>send-message</b><br>carries it"]
  needs{"Does it need<br>an answer?"}
  back["The answer is handed in,<br>and the flow goes on"]
  on(["The flow goes on"])

  tool --> who
  who --> how
  how --> words
  words --> send
  send --> needs
  needs -->|yes| back
  needs -->|no| on
```

### How a message goes out

If a program can carry it, it goes out in the background. But most of the time, the connection is the agent's own: its mailbox, Muse Network, or its chat. So the agent sends it. `churchkit flow do 7c31 --step picture` answers with everything that it takes, one line for each person. Each one is a **message** with an id of its own:

```json as=flow-answer.send
[
  {
    "message": "5e1c",
    "person": "person.john-carter",
    "name": "John Carter",
    "by": "muse-network",
    "text": "Hi John Carter! This is the AI agent that helps Grace Church.\n\nIs this picture okay? It's for The Good Shepherd, March 8.\n\nReply with a number, or in your own words:\n1 - Yes. It's then used for the video and the posts\n2 - No, try again. Tell me what should be different\n3 - No, don't post this sermon\n\nThis picture doesn't go out without a yes.",
    "attach": ["/home/agent/church/data/pictures/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6.jpg"],
    "then": ["churchkit", "message", "sent", "5e1c"],
    "if_it_fails": ["churchkit", "message", "failed", "5e1c", "--reason", "WORDS"],
    "when_answered": ["churchkit", "message", "answered", "5e1c", "--meaning", "MEANING", "--their-words", "WORDS", "--by", "muse-network", "--address", "ADDRESS"]
  }
]
```

The agent sends `text` word for word, with every file in `attach`, and runs `then`. If it can't be sent, it runs `if_it_fails`, and ChurchKit takes the next way to reach that person. If the message has an id there, like an email does, the agent adds it with `--message-id`. Then a reply to it can be found.

A message that only tells someone something looks the same. It has no `when_answered`. `churchkit message show 5e1c` hands a message over again.

**ChurchKit knows where each message stands** from the moment that the question is made. It's in [the question's file](#the-questions-file):

| State | What it means |
| --- | --- |
| `to-send` | Nobody has it yet |
| `handed-over` | The agent has it, since when, and hasn't said that it's sent |
| `sent` | It's sent |
| `failed` | It couldn't be sent. The next way to reach that person gets a message of its own |

**For 15 minutes after it was handed over, no chat gets it again.** So two chats never send the same one. If nobody has said by then that it's sent, the agent may have stopped in the middle, and nobody knows whether the message went out. So it's handed over again with `look_first`, and the agent looks in that connection before it sends anything. A message that only tells something is in the outbox, and it's the same there.

### How the answer comes back

- **If only the agent can see it,** like in its own mailbox, `asked` says `answer_comes_to: you`. The agent looks there each time it comes back from [waiting](running.md#waiting), and runs `when_answered` with the exact words.
- **It has to say where the answer came from,** with `--by`, `--address` and `--message-id`. ChurchKit compares the address with the ones that are saved for that person. If it isn't one of them, nothing counts, and [an admin hears about it](lists.md#not-one-of-us). Where messages have no id, like in Muse Network, the provider says so, and the log says that there was none. The owner's answer in the chat needs none of the three.
- **If ChurchKit can read that mailbox by itself,** the answer shows up in `do_now` with the words filled in. The agent only says what they mean.
- **It doesn't matter which chat of the agent hears it.** John may answer in another one than the one that asked. `churchkit flow status` shows there, too, who was asked what, and what to run. Whoever is waiting for the flow in the other chat notices it right away.

Understanding a reply is always the agent's work. A program or an outside helper never decides what someone meant.

### Telling someone

**If someone has to be told something, that's a step.** Then nobody has to remember it, and the flow isn't finished before it's done:

```yaml as=flow.steps
- name: tell-ada
  tool: churchkit.notify
  settings:
    to: [person.ada-vale]
    words: "{sermon.title} is online now."
  requires: [step.website]
```

Each person gets a message of their own. It goes through [the outbox](outbox.md), so that it's never sent twice. If one way to reach someone doesn't work, ChurchKit takes the next one.

If it's about a post that can't go out yet, because the website is down, there's nothing to tell. Then the message waits in the outbox right behind that post.

## The question

Everything that needs an answer is a **question**. It has [a file of its own](#the-questions-file), and goes out as one message to each person who's asked:

| Kind | What it asks | Who's asked |
| --- | --- | --- |
| `approval` | "Is this okay?" | Whoever the step names under `approval` |
| `missing` | "What's the title?" | Whoever `missing` names, or whoever a step with `churchkit.ask` names |
| `help` | "The recording isn't there. Can you help?" | Whoever the step names under `ask`, or `missing` |
| `choose` | "Which of these two is it?" | Whoever `missing` names |
| `confirm` | "Is this what you mean?" | Whoever asked for it. If they may not do it, an admin |

There are [a few more](work-files.md#question), for a test, a changed setting, a decision, something that a person posts by hand, and a look at a website that ChurchKit can't see.

**One question can be about several things,** like three clips or the words of two posts. Each of them is settled by itself: one has its yes, one is made over, and one is canceled. The question is answered when all of them are.

### What it says

Each step asks its own question, right away. A question about the summary and one about the picture are two conversations, so an answer can only mean one thing.

ChurchKit writes the message. It has to make sense to someone who hasn't seen anything else. So it says who's writing and for which church, shows the real words or the real picture, says what happens after a yes, and asks what should be different if something isn't right.

- **The thing itself goes along,** as an attached picture or file. It's never just a path or the name of a step. If a video is too big for an email, over 20 MB, its first minute and three pictures from it go along, and the message says so. Of the website, it's pictures of the first page, of one sermon and of a list.
- **What the tool noticed is in it,** like "The recording is silent for 40 seconds near the start."
- **If there are several to choose from,** like three pictures, the message shows all of them. The answer says which one, and that's the one that's approved.
- **It lists the answers, with numbers.** That way, nobody has to guess what a "no" would do:

```text
Do you approve this picture for The Good Shepherd, March 8?

Reply with a number, or in your own words:
1 - Yes
2 - No, try again. Tell me what should be different
3 - No, don't post this sermon
```

The last answer always says exactly what would be canceled, so picking it is enough.

#### Several things in one message

**Things have letters, and answers have numbers.** So "1" can never be taken for the first clip:

```text
These are the clips from The Good Shepherd, March 8. Is each of them okay?

A: The lost sheep
B: The open gate
C: The hired hand

Reply with a letter and a number for each, or in your own words:
1 - Yes
2 - No, try again. Tell me what should be different
3 - No, don't make this clip
```

Someone can write "A 1, B 2: shorter". That's a yes to A, and B is made again. C is still open. **Only a number is `unclear`,** and the agent asks which one is meant. If the agent hands it in as something else, the command refuses. A message about one thing has no letters.

It's the same if there's something to choose from, like three pictures or three parts of a sermon. "A and C" is handed in with `--chose A --chose C`.

ChurchKit keeps which number meant what in each message. If someone writes just "2" and the agent hands it in with another meaning, the command refuses that, too.

Where a provider can show choices to press, it does. Everywhere else, it's the numbers. An answer in someone's own words is just as good.

The agent sends the message exactly as written. It hands in the reply word for word, and says whether it's a yes, a no or a change. If it isn't sure, it says `unclear`. Then the question stays open, and that person is asked once more, about just that.

[The words of each message](lists.md#messages) are in the lists, with what each answer does.

> **Open:** [What exactly does each message say?](open-questions.md#messages)

## What an answer counts for

| They say | It counts as | What happens |
| --- | --- | --- |
| "1", or "Looks great, go ahead" | **Yes** | It's saved with the picture, and the step is done |
| "Yes, but make the title larger" | **Try again** | It isn't a yes yet. [The step does it over](#when-someone-wants-it-different), and they see the new one |
| "2", or "No, not this one" | **Try again** | The same, with whatever they said about it. If they said nothing, the new one is clearly different |
| "The YouTube text is good, Facebook is too long" | **Yes** to one, **try again** for the other | Only the Facebook text is done over |
| "3", or "Don't post this at all" | **Cancel** | [It's canceled](#after-a-no), and they hear what was stopped |
| "Let me think about it" | **Not an answer yet** | The question stays open |
| "John says it's fine" | **Not John's yes** | It's what this person said. John is still asked, or an admin decides |
| "Sure, send me the picture" | **Not an answer yet** | A yes to seeing something isn't a yes to it |

Only a clear yes is a yes. The exact words are saved, along with who said them, when, and how.

**A yes covers the version they saw.** If the picture changes afterward, that yes is gone, and they're asked about the new one. A yes to something else stays. Looking at something never changes what was asked, and never asks again.

### When someone wants it different

People mean one of three things, and each one is other work:

| They say | What it is | What the agent does |
| --- | --- | --- |
| "Can you use a lighter background?" | It should be made differently | Hands it in as a change: with `churchkit message answered` if they were asked, and otherwise with `churchkit feedback add`. The step does it over |
| "It's Shepherd, not Shephard" | The exact words | Puts those words in, and changes nothing else |
| "The passage is wrong, it's John 10:1-21" | What it was made from is wrong | Corrects the passage. The picture is made again because of that |

**If someone who can approve it gives the exact words, that's their yes.** They've seen the rest, and said what should be there instead. The agent hands in the yes together with the corrected text. ChurchKit checks that every word that's new in it is one that this person wrote. If not, it counts as a change, and they see the new version first. The text stays the tool's work, so if the title changes later, it's still written again.

**What people want is kept with the picture or the text,** together with the version that they were looking at. It doesn't matter whether they said it in the chat, by email or to another chat of the agent. This is what `sermon.picture` remembers after John and then Paul wanted something different:

```json as=sermon.sources.picture
{
  "version": 2,
  "by": "agent",
  "tool": "churchkit.make-picture",
  "churchkit": "0.12.0",
  "at": "2026-03-08T21:58:12Z",
  "source_files": [
    "data/versions/sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6/picture/2/card.typ",
    "data/versions/sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6/picture/2/art.jpg"
  ],
  "wanted": [
    { "person": "person.john-carter", "words": "Can you use a lighter background?", "version": 1 },
    { "person": "person.paul-reed", "words": "The title is too small.", "version": 2 }
  ],
  "approval": { "state": "change", "version": 2, "at": "2026-03-08T22:10:40Z", "question": "a3e1" }
}
```

- **The step runs again the same way as before.** Nobody passes anything along. The tool finds what's wanted on the sermon, like it finds the title there. If the agent does the work, it's in [the task](agent-tasks.md#when-something-is-done-over), next to everything else that it always gets.
- **Everything counts that was wanted since the last yes,** and not only the last thing. So the title gets larger, and the background stays light.
- **It goes on from the last version,** with the files that it was drawn from. It isn't begun anew.
- **Only what was turned down is done over.** If the words for Facebook are too long and those for YouTube are good, YouTube's keep their yes.
- **When a version has its yes,** the list is empty again. The log keeps all of it.

**Someone can want something while the next version is being made.** John asked for a lighter background, the agent is at it, and then Paul writes that the title is too small. That's kept with the others, and it goes into this version, too: [the agent gets its task back once](agent-tasks.md#when-something-is-done-over), with Paul's words. If code does it, it just runs again. Nobody is shown a version that was made without something that someone had already said.

**If someone only picks "2 - No, try again",** those are their words. Then the next one is clearly different, and still does everything that was wanted before. If that happens twice, the agent asks what they'd like.

### After a no

**A no can mean "not like this" or "not at all."** What it means depends on where it's said:

- **Something was made,** like a picture, a summary or clips: it means "not like this", and the step tries again. That's true even if someone else has said yes. If someone turns down clips a second time without saying why, the agent asks whether there should be any from this sermon.
- **Something is about to go out,** like a post with [a last look](#on-a-step-that-sends) or a message to people: a plain "no" could be either one. So the agent asks once: "Should I change something, or not send it at all?"

**A clear cancel is done right away.** "No, cancel the post" is its own confirmation, and so is picking that answer from the list. Nobody is asked again. The agent says what it stopped and what still goes out: "The YouTube video is canceled. The Facebook post still goes out at noon."

**Someone can change their mind about it.** `churchkit feedback add` takes what was canceled up again, with what should be different. So does a yes from whoever canceled it, or [an override](people.md#permissions).

**If it isn't clear, the agent asks first.** "Hmm, maybe not this one" could be a cancel or a wish for something else. A lot of work is behind a finished post, so it asks whether to cancel, and how much: only this post, or everything for this sermon.

Then [the post is dropped](outbox.md#the-life-of-an-entry), or [the flow is stopped](flows.md#taking-a-sermon-off-a-flow). If it's going up at that moment, it can't be stopped halfway. It's taken down or hidden once it's there, after someone has said so.

**The new version needs that person's yes.** John turned down the first picture. The second one is shown to everyone whom the step names, and John's yes has to be one of the yeses, no matter how many others there are. If Paul turns down the second one, the third one takes a yes from both. It's always everyone who wanted something since the last yes. Nobody can go over their heads by accident.

**An admin can override.** They have to say it on purpose, and the log says that they did. "Looks good" isn't enough for that. It takes the permission `override`, and a church can give that to [someone else, too](people.md#permissions).

**If John and Paul have both turned one down and don't answer about the new one,** an admin hears that [nobody has answered](lists.md#nobody-answered). That message says whom a yes goes over: "John Carter and Paul Reed turned the last one down. If you say yes, that goes over both of them." So a yes to that is on purpose, and it's the override.

**Until it's settled, nothing goes out,** even if there were enough yeses before. That also holds what was made from that version, like the video with that picture in it. ChurchKit reads every reply until then. If someone changes their mind after it's posted, ChurchKit says where it is and asks what to do. It doesn't take anything down by itself.

**If they say yes one way and no another,** and nobody can tell which one came later, the no holds until the agent has asked which one they meant. Otherwise, the later one counts.

**If someone answers who wasn't asked,** it's kept, and it only counts if it's an admin, or the owner in the chat. Otherwise, [an admin hears about it](lists.md#answered-unasked).

## How an answer finds its question

1. **By the way it came.** Each question by email is a thread of its own, so a reply belongs to that question.
2. **By its words.** In a chat, several questions can be open at once, in Muse Network as well as with the agent. "The picture looks good" can only mean the picture.
3. **Otherwise, the agent asks.** If the picture and the summary are both open and someone writes "Looks good", it asks: "The picture, the summary, or both?" If only one question is open for that person, that's the one.

| How it was asked | How ChurchKit knows |
| --- | --- |
| By email | It's a reply to that message, from the address that's saved for that person |
| By Muse Network | It comes over that person's connection. All the questions are in one chat there, so if more than one is open, the words have to make clear which one is meant. What counts is what the person wrote. If their Muse only says "Approved", or tells it in its own words, the agent asks once more |
| In the agent's chat | It's the owner who's writing there. The agent looks up what they were asked, and hands in the one that they mean |

Someone who signs as John from another address isn't John. The agent tells an admin that it came.

The agent looks for replies each time it comes back from waiting. [Each morning](agent.md#the-look-each-morning), each mailbox is read once as a whole, so nothing gets lost. By email, only a reply to one of ChurchKit's own messages counts as an answer. [What someone writes without being asked](#what-comes-in-without-being-asked) is confirmed first. If someone just writes "Looks good" in the chat, the agent hands it in right away:

```text
churchkit message answered 5e1c --meaning yes --their-words "Looks good"
```

If an answer is only about one of several things, `--about B` says which. If someone says something different about each one, like "The first one is good, the second one is too long," the command is run once for each. Without `--about`, it's about everything that's still open in that question. `--chose C` says which of three pictures they took, and it can be there several times. Without `--from`, the answer is from the person whom the message went to. If someone else answered, `--from` says who. For everything that didn't come from the owner in the chat, [`--by`, `--address` and `--message-id`](lists.md#commands) say where it came from. It's the same in every other command that has `--from`, like `churchkit record set` or `churchkit person change`.

An answer to an old question still counts for what that person saw. If there's a newer version, they're told that it's coming.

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

Everyone who was asked hears about it, the same way they were asked. If the message was about several things, they hear [what's settled and what still needs their answer](lists.md#still-open): "A and C still need your answer. B is being changed." If John answers the old question anyway, that answer is saved and counts for the picture it was about. ChurchKit writes back that a newer one is coming.

### When something changes while people are asked

Someone corrects the title while the elders are looking at the picture. The picture is made again, so what they were asked about isn't what will be used. Everyone who was asked hears it right away: "The title has changed, so I'm making the picture again. You'll get the new one when it's ready."

The new one goes to whoever the step names then. If the church changed that on Friday, it may be someone else, and the first one hears that they don't have to answer.

## When nobody answers

The clock runs as long as the yeses that are needed aren't there. If two are needed and one came in, it still runs.

- **If the step says what happens then,** that's what happens, line by line.
- **If it doesn't,** whoever hasn't answered gets one reminder, after a day, the same way they were asked.
- **When nothing is left to try,** an admin hears about it: a day after the last people were asked, or after three days if the step doesn't say anything. After that, they hear about it once a week until someone answers or takes the sermon off the flow.

**Silence is never a yes.** Everything that doesn't need the field goes on.

**If nobody can be asked at all,** ChurchKit doesn't wait for the time to run out. If the only elder has no address that works, whoever is next is asked right away.

**ChurchKit writes to nobody at night:** from 8 in the evening to 8 in the morning by the church's clock, unless the church chose [other quiet hours](church-files.md#the-churchs-settings). A picture that's finished at 3 a.m. is shown at 8. Only someone who has written to the agent within the last hour isn't kept waiting. If the owner says "Let's do it now" at nine in the evening, they see the picture as soon as it's there.

When something is due, like a reminder, it's in [`do_now`](running.md#what-can-be-in-do_now). Its command is `churchkit message show`, which hands the message over. `come_back` tells the agent when that is. If nobody has the flow anymore, [the look each morning](agent.md#the-look-each-morning) finds it.

## When a person gives it

If the pastor writes the summary, nobody else writes one. If the pastor is someone who could approve it, that's the approval too. Nobody asks them about their own words.

| Where it came from | Does it need the yes that the step asks for? |
| --- | --- |
| Someone who can approve it | No. Giving it is that person's yes. If it takes two, one more is needed |
| Someone who can't | Yes, if the step always makes that field. Not if it only might have found it, like the passage that `write-summary` may find |
| The owner, in the agent's chat, or an admin | No |
| A source the church trusts, like its planning program | No |
| The agent or a helper | Yes |
| A person's words, improved by the agent | Yes. The new words are the agent's |
| Someone who changed the file by hand | Yes. ChurchKit can't tell who it was |

The church says which sources it trusts under `trusted` in [its settings](church-files.md#the-churchs-settings).

## On a step that sends

The yes comes first there, since it's too late afterward:

```yaml as=flow.steps
- name: youtube
  tool: youtube.post-video
  approval:
    who: [role.admin]
```

The admin sees everything exactly as it will go out: the title, the words, the picture and the video. It's posted after the yes. This is for churches that want one last look, even if each field already has its own yes.

**The post waits for that yes in [the outbox](outbox.md),** and not in the flow. So the flow can finish, and the question stays open after that. The yes is kept with the entry, for exactly the versions that it sends. If something in the post changes before it goes out, they're asked again.

## What can't be sent

**If someone was asked about something and hasn't said yes, nothing can send it.** Not this flow, not another one, and not a request in a chat. The tool says whose yes is missing. It doesn't send anyone a message about it.

**It stays held if the flow or the step is gone.** Taking a sermon off its flow isn't a yes. It takes someone who has the permission `override`. Taking the `approval` line out of the flow isn't one either: [what's waiting goes on waiting](flows.md#when-something-is-still-waiting).

If someone asks "Why isn't the sermon posted yet?", the agent looks and answers. A question isn't a request to post it.

When the owner says "Post it" in the chat, that's a yes to everything that's still waiting for one, whether they've looked at it or not. The agent's answer says what that was. If someone said no to it, or wanted it different, the agent says that first. To go over someone's no takes [the permission `override`](people.md#permissions), and saying so on purpose.

What nobody was asked about goes out.

### When something looks off

Sometimes everything has its yes, and something still doesn't look right. **ChurchKit holds it and asks.** It doesn't drop it, and it doesn't send it anyway.

| What it noticed | What it asks |
| --- | --- |
| Someone hid the sermon, and a clip of it is still on its way | "You hid this sermon. Should Wednesday's clip still go out?" |
| It's time for a clip, and its sermon is still waiting for a yes. (Not for a clip with [`ahead: true`](clips.md#its-words-and-where-it-goes)) | "The sermon isn't out yet. Post the clip anyway?" |
| The words of a clip changed in the transcript after its yes | "This is what it says now. Is it still okay?" |
| The new website has fewer than half as many sermons as the one that's up | "It would go from 370 sermons to 150. Is that right?" |
| It breaks [a rule that the church wrote](flows.md#a-churchs-own-rules) | "This sermon has no passage, and your rule says that every sermon has one. Send it anyway?" |

Whoever caused it is asked, like the person who hid the sermon, and otherwise an admin. The answers have numbers, like in every question. Everything else goes on in the meantime.

- **One reason makes one question.** If three clips wait for the same sermon, nobody is asked three times. The answer counts for all of them.
- **If the reason goes away first,** because the sermon gets its yes, the question is closed. The clip goes out then, unless it had a day of its own and that has passed.

None of this ever keeps something from being taken down.

## When a flow forgets to ask

ChurchKit doesn't decide for a church what needs a yes. Two things help it not to forget:

- **The skill for writing flows.** When the agent writes or changes a flow, it looks at everything the flow makes that people will see: pictures, summaries, posts. If nobody approves one of them, it asks: "Nobody approves the summary. Should someone?" The answer goes into the flow.
- **`churchkit flow show`** has a column that says who approves what each step makes, and "nobody" where the line is missing.

## What comes in without being asked

Someone emails a recording. Someone writes "It's John 10 to verse 21" in the chat. Nobody asked for either one, so ChurchKit makes sure that it understood before it does anything. That's true even if the message says "It's for today's sermon."

**If something new came in,** the answer shows what ChurchKit has for the sermon it would go to:

> Thanks! I got a recording, 41 minutes long. I'd add it to this one:
>
> **The Good Shepherd**, Sunday, March 8. John 10:1-18, John Carter. No recording yet.
>
> Is that the right one?

**If someone wants something changed,** the answer shows what it is now and what it would be:

> For The Good Shepherd, March 8:
>
> **Passage now:** John 10:1-18<br>
> **Passage after:** John 10:1-21
>
> The picture and the text for YouTube would be made again. Is that right?

### How the command holds to it

The agent doesn't have to remember this. **The first command changes nothing.** It makes a question, and answers with the message to send, in [the same form](#how-a-message-goes-out) as every other:

```text
$ churchkit record set sermon/2026-03-08 --field passage --value "John 10:1-21"
```

```json as=flow-answer
{
  "record": "sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6",
  "name": "The Good Shepherd, March 8",
  "do_now": [],
  "send": [
    {
      "message": "7d1f",
      "person": "person.ada-vale",
      "name": "Ada Vale",
      "by": "chat",
      "text": "Here's what I'd change for The Good Shepherd, March 8:\n\nPassage now: John 10:1-18\nPassage after: John 10:1-21\n\nThis would be made again: the picture, the words for YouTube.\n\nReply with a number, or in your own words:\n1 - Yes, change it\n2 - Not quite. Tell me what's different\n3 - Never mind",
      "attach": [],
      "then": ["churchkit", "message", "sent", "7d1f"],
      "if_it_fails": ["churchkit", "message", "failed", "7d1f", "--reason", "WORDS"],
      "when_answered": ["churchkit", "message", "answered", "7d1f", "--meaning", "MEANING", "--their-words", "WORDS"]
    }
  ],
  "wait": ["churchkit", "flow", "wait"],
  "come_back": {
    "at": "2026-03-08T16:21:31-05:00",
    "prompt": "Ada Vale was asked whether the passage of The Good Shepherd, March 8, should be changed. Look for the answer, run churchkit flow status, and go on from there. Use the skill churchkit-flows."
  }
}
```

Nothing has changed yet. After a yes, `churchkit message answered` does what was shown, and nothing else. If something has changed in the meantime, it asks again.

**If they say "Not quite," what's right comes with the answer:**

```text
churchkit message answered 7d1f --meaning change --their-words "Not quite, only to verse 20" --passage "John 10:1-20"
```

It stays the same question, from the same person who asked first. Whoever said it sees the new change and says yes to that. So if an admin corrects what Sam asked for, Sam still hears what came of it. If they didn't say what's right, the agent asks them.

- **By email or Muse Network,** the answer has to say where it came from, and name the message that it was in if that provider's messages have an id. If ChurchKit can read that mailbox by itself, it looks whether the message is there, and whether it's from that person. If only the agent can, it's the agent's word, and the log says so.
- **In the owner's own chat,** ChurchKit can't see whether the agent really asked. There, it's up to the agent, and [what it's told](agent.md#asking-before-doing).

If the person can also approve what they were shown, their yes is the approval too. Nobody is asked twice.

**Whoever asked always hears what came of it:** that it's [done](lists.md#request-done), that an admin [said no](lists.md#request-turned-down), or that it was [closed](lists.md#request-closed) because nobody answered. If the answer comes by email the next day, the agent finds it like every other one: `wait` and `come_back` are there for a question without a flow, too.

**Not confirmed again:** an answer to something that ChurchKit asked, looking something up, and [what the schedule starts](agent.md#when-the-schedule-starts-something). What can't be shown ahead of time, like a new picture, is made first and shown then. If nobody answers, there's one reminder after a day. After a week, the request is closed, nothing was done, and whoever asked hears that.

### Whose it is, and where it goes

1. **May they do this?** ChurchKit looks at [their permissions](people.md#permissions). Handing in a recording or a detail for a sermon takes `change-sermon`. If someone doesn't have it, nothing is done, and [an admin is asked](lists.md#may-they). The admin's yes is enough.
2. **Which sermon is it for?** A recording goes by [the same rules as everywhere](recordings.md#which-sermon-it-goes-to): the sermon that's waiting for one, a new one, or a question.
3. **Is a flow working on that sermon?** Then it goes on, because what it needs is there now. If not, the agent starts the flow for it. If more than one could be meant, it asks.

If the field came from a step with an `approval` line, the new version needs that yes again. If the person who asked can't give it, ChurchKit asks whoever can.

## When a step needs help

A step like the one that brings in the recording can say [how long it waits](flows.md#when-something-isnt-there-yet) before it asks someone. It goes on looking in the meantime.

| They say | What happens |
| --- | --- |
| They send the file, or say which one it is | It's saved with the sermon, and the flow goes on |
| "Sorry, I just uploaded it" | ChurchKit looks again right away |
| "Cancel this week" | [The flow is stopped](flows.md#taking-a-sermon-off-a-flow) for this sermon |
| Nothing | The next person is asked, if the step or the church's settings name one |

If the file turns up first, the question is closed, and whoever was asked hears that they don't have to do anything.

## Asking for something that's missing

Some things only a person can give, like the title of next week's sermon. Nobody has to write that into a flow. If a step needs a title, no step is left that could make one, and the sermon doesn't have one, ChurchKit asks.

- **Who's asked** is under `missing` in [the church's settings](church-files.md#the-churchs-settings), in the same form as an approval. Without it, an admin is asked.
- **One message asks for everything that's missing** for that sermon.
- **An answer can have several things in it.** "It's called The Good Shepherd, on John 10." The command that hands the answer in has a place for each thing that was asked for. What's filled in is saved as given by that person.
- **If only some of it comes back,** that's saved, and the same person is asked for the rest. If they don't have it, the next one is.
- **If it was given somewhere else in the meantime,** the question is closed, and no reminder follows.
- **Nobody is asked twice for the same thing.** If two flows need the title of the same sermon, they share one question.

When someone gives the title, whatever was waiting for it goes on right away.

**A flow can also ask on purpose,** with a step. `churchkit.ask` has a setting `for`, which says which fields the answer fills in. A church where someone sends the recording each week can have that in the place of a step that looks in a folder:

```yaml as=flow.steps
- name: recording
  tool: churchkit.ask
  settings:
    for: [sermon.recording]
    who: [person.ada-vale]
    words: "Can you send me today's recording?"
```

If the file is there already, nobody is asked. A file that comes with the answer is saved as the recording.

### Asking which one it is

A tool can find two that could both be right: two recordings in the folder, two services on one day, two songs with the same name. It never guesses. It's the same the other way around: one recording, and two sermons on that day that both need one. ChurchKit asks whoever `missing` names, with a number in front of each, and the tool begins again with the answer.

## Asking something else

People can also be asked things that aren't about a step.

**What someone thinks.** "Does the video play with sound on your phone?" The agent uses `churchkit message new` with `--wants-answer`. An answer to that is never a yes to anything. Without `--wants-answer`, it only tells someone something.

**A decision,** like a new line in what the church believes. In a flow, that's `churchkit.ask` with the setting `decides`, which says whose yes it takes, in the same form as an approval. Everyone sees the exact words. A yes covers those words and nothing else. If someone wants a change, everyone gets the new version. The decision is kept with every answer. After it, the agent does nothing by itself. It tells the owner how it came out.

These are two kinds of question, and they never mix.

> **Open:** [How does a church decide something with ChurchKit?](open-questions.md#decisions)

## The question's file

Each question has a file, like `data/questions/91c0.json`. It says what was asked, about which version, who was asked and how, and what each one said. If three people were asked, that's one question with three messages, and the file has the id of each, and where it stands. [Every field](work-files.md#question) is in the details.

The file stays until everything it's about has gone out, even if the flow is finished before that. That's how an answer that comes late still counts. After that, the yes is with the field, and the log has everything.

It has the exact words of each answer. Only an address or a phone number is left out, like in the log, because the file is saved to the repository.

## What the agent may never do

- Say yes for a person, or treat its own check as an approval.
- Shorten or improve what someone said.
- Take an `approval` line out of a flow because it's in the way.
- Post something because someone asked why it isn't posted.
