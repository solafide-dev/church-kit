# Approvals and questions

Some things shouldn't go out until a person has seen them. A church decides what those are, step by step, in its flows.

**Decided on this page:**

- An approval is one line on a step. What the step made is shown to people right away, in a message of its own.
- **Asking for a yes, asking for something, and telling someone something work the same way.** ChurchKit says what the message has to say, who gets it and how. Telling someone just needs no answer.
- **A message that asks is about one thing:** what one step made on one record, or what its `approval` line covers there, like a clip with its words. Three clips are three messages, each with a yes of its own.
- The step isn't done until there's a yes, and nothing uses what it made before that.
- A step that posts can have an `approval` line, too, for one last look at the whole post. It's only there if the church writes it.
- A yes covers everything that the step made, and the message shows all of it. With `covers`, it's also for what another step made on the same record, like a clip's video together with its words.
- A yes is kept with the field, with who said it and when, and only for the version that they saw.
- Whoever may approve something approves it by giving it. That has to be their own words. What the agent improved needs a yes. Whatever someone hands over in the agent's main chat counts as approved.
- **An admin can always say yes,** whoever a step names. Whoever writes in the agent's main chat counts as an admin.
- What was shown to someone and has no yes is sent by nothing. What nobody was asked about goes out.
- A no to something that was made means "try again", with whatever they said about it. An admin can go over it, but only by saying so on purpose.
- **What someone wants different is kept with the version that they saw,** whoever they said it to. A tool that does it over finds it there. It goes on from the last version, with the files that it was drawn from, and keeps everything that was changed since the last yes.
- **When something looks off, ChurchKit holds it and asks.** It never drops it by itself, and never sends it anyway.
- **The agent or a person can put a flow on hold,** and says why. Nothing of that flow goes out until someone lets it go.
- **If someone who may not decide it asks that something isn't posted, or is canceled,** the agent tells them so, and offers to pass it on to someone who may. Their request alone stops nothing. If it sounds serious, the agent can put the flow on hold itself, and says why. Every other request that someone may not decide is passed on the same way, only if they want that.
- **Every question that has answers to pick from lists them,** with numbers. People can always answer in their own words.
- If it's clear that someone wants to cancel, the agent does it right away. If they could also mean that something should be changed, the agent asks which one, and nothing of it goes out until that's clear.
- When someone wants a change, or something changes while people are being asked, everyone who was asked hears about it.
- Anything but a plain yes isn't a yes. The agent brings back the exact words.
- What comes from a source that the church trusts counts as approved.
- A step that has waited too long asks a person for help. They can give what's missing, say that it's there now, put it off, or stop the flow for this time.
- **If nobody answers, the admins get one message:** that the flow is stuck, why, and how to go on. They can fix it, put it off, or cancel it. It's never dropped by itself.
- The flow says who gives something that's missing, like the title.
- If a recording could belong to two sermons, ChurchKit asks.
- An answer belongs to a question if the way it came says so, like a reply in an email thread, or if its words make it clear. Otherwise, the agent asks which one was meant.
- **Whatever someone asks for that changes something is confirmed first.** Not confirmed again: an answer to something that ChurchKit asked, looking something up, and what the schedule starts.
- What comes in without being asked is confirmed before anything is done: the agent shows what ChurchKit has for the sermon it would go to. A request for a change is answered with what it is now and what it would be.
- There's no approval step in a flow, no message that gathers everything, and no table of who approves what.
- `churchkit flow show` says who approves what each step makes, and "nobody" where nobody does. It stops nothing. In a chat, the agent shows a new version before it's saved.

**These follow from that, or rest on a line that the maintainer was shown and didn't name. They can still be turned down:**

- The agent can put ChurchKit's messages in its own words, as long as everything to approve is in them.
- If someone brings another person's yes, it counts, and the log says who brought it.
- After a yes, the others who were asked get no message, unless it's something that they'd post by hand. If something changes later that had someone's yes, they hear that.
- What the flow needs from a person, like the title, the passage and the preacher, is asked for together, at the start.
- After the yes to a change that someone asked for, one command does it. If they wrote by email or over Muse Network, that command needs the message that it came in, and ChurchKit holds its address to the ones that are saved for them.
- "Cancel it" on one stuck clip cancels only that clip, and not the whole flow.
- If someone cancels a post, a message that was to tell someone about it isn't sent. Whoever canceled it hears who now isn't told.
- A yes stays, also if whoever gave it loses the role before the others have answered.
- If someone says not to send one post or one clip, that stays with it until they or an admin take it back.
- Someone can say that about one post, one clip or the sermon's page before it's made, with `churchkit feedback add` and `--meaning stop`.
- If someone doesn't want a sermon on one of the church's pages at all, that's for everything of it that goes there, also for clips that are begun later.
- If a post has the address of the sermon's page in it, and the page is canceled or the church has none, the agent writes the words without it. The question shows them, and the yes is for those words.
- If an admin says whom to ask, that person is asked, and their yes counts, because an admin may decide it.

Everything else here is [a proposal](the-whole-picture.md#how-to-read-the-design).

## One line on a step

Say a church has a Sermon Title Card made for each sermon. Not every church has one.

```yaml as=flow.steps
- name: title-card
  tool: churchkit.make-title-card
  approval:
    who: [role.elder]
```

With the `approval` line, the step isn't done when the card is made. It's done when an elder has said yes to it.

```mermaid
flowchart TD
  make["Make the Sermon Title Card"]
  ask["Ask an elder right away"]
  answer{"What do they say?"}
  done(["The step is done.<br>Other steps can use the card"])
  again["Make it again<br>with their note"]
  stop["The whole flow is stopped for<br>this sermon, and the agent says so"]

  make --> ask
  ask --> answer
  answer -->|yes| done
  answer -->|"no, try again"| again
  again --> ask
  answer -->|"no, don't post<br>this sermon"| stop
```

**Until the yes, no other step gets the card.** A step that makes the video with `requires: [sermon.title_card]` waits for it, and so does the post that needs this video. The rest of the flow goes on.

A step without the line is done as soon as its work is done. Nobody is asked.

**The yes covers everything that the step made.** `write-summary` may also find the passage and pick topics. Those are in the message too, and nothing uses them before the yes. If someone says that the passage is wrong and the summary is good, the summary has its yes, and only the passage is corrected. A church that doesn't want to wait for that gives the passage itself.

### One yes for what two steps made

A clip's video comes from one step, and the words that are posted with it from another. An elder should see both together and answer once. So the step that writes the words names the video under `covers`:

```yaml as=flow.steps
- name: clip
  tool: churchkit.make-clip

- name: posts
  tool: churchkit.write-clip-posts
  settings:
    for: [church-page.post-short]
  approval:
    who: [role.elder]
    covers: [clip.video]
```

These are two steps of [the flow for clips](clips.md#from-the-sermon-to-the-clip). Its other steps choose the part, cut the sound, and find when each word is said, which both of these need.

- **The yes is for everything that the other step made.** `make-clip` can make a cover, too, the picture that's shown before the clip plays. If there's one, it's in the message, and the yes is also for that. `covers` names only the video, because that's what the step always makes.
- **The message goes out when all of it is there,** and shows all of it. Until the yes, nothing uses or sends any of it.
- **If only the words are wrong,** only they are written again, and the next message shows both.
- **The step `clip` has no `approval` line of its own.** Otherwise, it would be two messages.
- **Three clips are still three messages,** because `covers` is always about the same record.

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

It always has the same form, and `who` is always a list.

If the answers don't come, [the admins hear that the flow is stuck](#when-nobody-answers).

[Every field](church-files.md#who-is-asked) is in the details.

### How the yeses are counted

- **Each person counts once.** Someone who's both an elder and an admin gives one of the two yeses, not both.
- **It takes that many different people.** If the line or a role changes after people were asked, a yes from whoever can approve it now counts. A yes that was given before stays, also if that person doesn't have the role anymore: it was right when it was given. The number stays: where two were needed, it still takes two. With the rule `all`, it's everyone who had the role when the question was asked. Someone who gets it in the meantime isn't needed, and neither is someone who doesn't have it anymore.
- **What counts is the last clear answer of each person.**
- **One no holds it,** however many yeses there are.
- **When there are enough, it's settled.** The others get no message about that. There's one exception: if several people were asked to [post something by hand](provider-list.md#by-hand), and one says that it's up, the others hear that it's done. It's still in their hands, so one of them could post it a second time.
- **If the step made several things on that record,** like the words for two pages, a yes counts for all of them, unless someone says which one they mean. If there are several to choose from, like three pictures, only one can be used. If someone just writes "Looks good", the agent asks which one.
- **An admin can always say yes,** without being asked, and that settles it. If someone said no, it takes [an override](#after-a-no).
- **If fewer people can be reached than yeses are needed,** ChurchKit doesn't wait for something that can't come. The admins hear right away [that it's stuck](#when-nobody-answers), and why.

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
  who["<b>Who?</b> The step says it.<br>Otherwise, it's the admins"]
  how["<b>How?</b> That person's entry says it,<br>like Muse Network or email"]
  words["ChurchKit says what<br>the message has to say"]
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

If a program can carry it, it goes out in the background. But most of the time, the connection is the agent's own: its mailbox, Muse Network, or its chat. So the agent sends it. `churchkit flow do 7c31 --step title-card` answers with everything that it takes, one line for each person. Each one is a **message** with an id of its own:

```json as=flow-answer.send
[
  {
    "message": "5e1c",
    "person": "person.john-carter",
    "name": "John Carter",
    "by": "gmail",
    "address": "john@example.org",
    "subject": "Sermons: Is this okay? The Good Shepherd, March 8",
    "text": "Hi John Carter! This is the AI agent that helps Grace Church.\n\nIs this Sermon Title Card okay? It's for The Good Shepherd, March 8.\n\nReply with a number, or in your own words:\n1 - Yes. It's then used for the video and the posts\n2 - No, try again. Tell me what should be different\n3 - No, don't post this sermon\n\nThis card doesn't go out without a yes.",
    "attach": ["/home/agent/church/work/messages/5e1c/2026-03-08-the-good-shepherd.jpg"],
    "then": ["churchkit", "message", "sent", "5e1c", "--message-id", "ID"],
    "if_it_fails": ["churchkit", "message", "failed", "5e1c", "--reason", "WORDS"],
    "when_answered": ["churchkit", "message", "answered", "5e1c", "--meaning", "MEANING", "--their-words", "WORDS", "--by", "gmail", "--address", "ADDRESS", "--message-id", "ID"]
  }
]
```

The agent sends what's in `text`, with every file in `attach`, and runs `then`. Each of those files is a copy whose name [begins with the date](outbox.md#what-a-file-is-called). In a mailbox, the subject begins with what the church has set under `subject`, and that's `Sermons` if it has set nothing. If the message has an id there, like an email does, the agent adds it with `--message-id`. Then a reply to it can be found.

**The agent can use its own words,** as long as everything to approve is in them. The numbered answers keep their numbers, because a "2" has to mean what the person read. What a preacher, a hymn or a person said stays exact. If the agent used its own words, it hands in exactly what it sent, with `--words`. That's what the answer counts for.

If it can't be sent, the agent runs `if_it_fails`, and ChurchKit takes the next way to reach that person. The admins hear [that it did, and why](lists.md#second-way-used), so that someone can mend what broke.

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

- **If only the agent can see it,** like in its own mailbox, `asked` says `answer_comes_to: you`. The agent watches for the answer there if it can. If it can't, [it decides when to look again](running.md#waiting). Then it runs `when_answered` with the exact words.
- **It has to say where the answer came from,** with `--by`, `--address` and `--message-id`. ChurchKit compares the address with the ones that are saved for that person. If it isn't one of them, the answer doesn't count. Where messages have no id, like in Muse Network, the provider says so, and the log says that there was none. What's said in the agent's main chat needs none of the three. If nobody has said who it was there, it's [`system`](people.md#the-admins).
- **If ChurchKit can read that mailbox by itself,** the answer shows up in `needs_you` with the words filled in. The agent only says what they mean.
- **It doesn't matter which chat of the agent hears it.** John may answer in another one than the one that asked. `churchkit flow status` shows there, too, who was asked what, and what to run. Whoever is waiting for the flow in the other chat notices it right away.

Understanding a reply is the agent's work. A program never decides what someone meant. ChurchKit doesn't forbid it to [a helper](agent-tasks.md#who-does-it-the-agent-or-a-helper) that a flow gives it to, but none of its examples do that.

### Telling someone

**If someone has to be told something, that's a step.** Then nobody has to remember it, and the flow isn't finished before it's done:

```yaml as=flow.steps
- name: tell-ada
  tool: churchkit.notify
  settings:
    to: [person.ada-vale]
    words: "{sermon.title} is online now."
  requires: [sermon.title, step.website]
```

**What the message says has to be true when it goes out, so the step says what it waits for.** Here, that's the title, which the words name, and the website being online. If the words name a field that the step neither needs nor has under `requires`, ChurchKit refuses the flow before it runs, and says which one is missing.

**To say where the sermon's page is,** the words have `{sermon.page}`, and the step requires `step.website`. It's filled in as the whole address, like `https://sermons.example.org/sermon/2026-03-08-the-good-shepherd/`. The words of a post can have `{sermon.page}`, too. They're written and approved right away, and whoever approves them sees that the address comes in there. Then the post waits in [the outbox](outbox.md) until the page is up, whether its step requires `step.website` or not, because the words need it. That's as it is for [the link of another post](flows.md#steps-after-one-that-sends), and the address is filled in when it's sent. So the flow doesn't stay open because the website waits. Before that, the page isn't there, and nobody can know its address. If someone cancels the page, or if no flow of the church puts sermons on the website, the post is held, and [someone is asked](#when-something-looks-off) whether it should go out without the address. The agent writes the words without it, and the question shows them as they'd go out. The yes is for those words.

Each person gets a message of their own. It goes through [the outbox](outbox.md), so that it's never sent twice. If one way to reach someone doesn't work, ChurchKit takes the next one, and the admins hear that and why.

**If it's about a post that can't go out, because that website is down, or because it waits for the link of another post that can't go out,** they hear now [that it's ready, and that it's late](lists.md#late). The flow doesn't stay open for that, because they know where things stand. The message that the step has goes into the outbox and waits there for what the step requires: a link, or a step like `step.website`, until what that step sends is there. When the post is up, they get it. If nothing is down, they hear once, when it's up.

Outside a flow, the agent tells someone something with `churchkit message new --to person.ada-vale --words WORDS`.

**Some of ChurchKit's messages go out when the agent decides,** like that [a step needs help](lists.md#help), that [a flow is stuck](lists.md#stuck), that [something looks wrong](lists.md#noticed), or that [it needs a code](lists.md#code-needed). It's the same command, with `--kind`:

```text
churchkit message new --kind stuck --about run/7c31 --step title-card --words "Nobody has answered about the Sermon Title Card"
```

ChurchKit fills in what it knows, like who was asked and when, and answers with the message to send, in [the same form](#how-a-message-goes-out) as every other. Its numbered answers are in it, and it belongs to that run, so what an admin answers goes back to the right flow. If the step [works on several records](flows.md#a-step-that-works-on-several-records), like the clips of a sermon, `--record` says which one. The message names it, and what an admin answers is about that one only.

## The question

Everything that needs an answer is a **question**. It has [a file of its own](#the-questions-file), and goes out as one message to each person who's asked:

| Kind | What it asks | Who's asked |
| --- | --- | --- |
| `approval` | "Is this okay?" | Whoever the step names under `approval` |
| `missing` | "What's the title?" | Whoever the step with `churchkit.ask` names |
| `help` | "The recording isn't there. Can you help?" | Whoever the step names under `ask`, and otherwise the admins |
| `stuck` | "This flow is stuck. How do we proceed?" | The admins |
| `choose` | "Which of these two is it?" | Whoever the step names under `ask`, and otherwise the admins |
| `confirm` | "Is this what you mean?" or "Paul asked for this. Is it okay?" | Whoever asked for something, before it's done. Whoever has the permission for it, if someone asks for something that they may not do, and wants it passed on. If nobody has it, the admins. Whoever [stopped a flow](flows.md#a-flow-that-was-stopped-stays-stopped), if something new comes in for it, like a recording |

There are [a few more](work-files.md#question), for a flow, a setting or a person that was changed by hand, something that looks off, something that a person posts by hand, and a post of which the agent can't tell whether it's there.

**A question is about what one step made on one record,** and what [its `approval` line covers](#one-yes-for-what-two-steps-made) there. If a step works on three clips, each clip has its own question, its own message and its own yes. So on Sunday, an elder gets three clips one by one, and can approve each one or ask for a change. If that's too many messages, the flow asks fewer people.

**One yes covers everything that the step made there,** like a summary with its passage and its topics, or the words for two pages. People can also answer about one part of it: "The YouTube text is good, Facebook is too long." Then YouTube's words have their yes, and only Facebook's are written again.

### What it says

Each step asks its own question, right away. A question about the summary and one about the Sermon Title Card are two conversations, so an answer can only mean one thing.

ChurchKit says what has to be in the message. It has to make sense to someone who hasn't seen anything else. So it says who's writing and for which church, shows the real words or the real picture, says what happens after a yes, and asks what should be different if something isn't right.

- **The thing itself goes along,** as an attached picture or file. It's never just a path or the name of a step. If it can't go along, like a website or a video that's too big for an email, the agent finds a way for them to see it, like a link to the whole video. If they only see a part of it, the message says so. What the agent put somewhere for that, it takes away again after the yes, if it doesn't belong there.
- **What the tool noticed is in it,** like "The recording is silent for 40 seconds near the start."
- **If there are several to choose from,** like three pictures, the message shows all of them. The answer says which one, and that's the one that's approved.
- **It lists the answers, with numbers.** That way, nobody has to guess what a "no" would do:

```text
Do you approve this Sermon Title Card for The Good Shepherd, March 8?

Reply with a number, or in your own words:
1 - Yes
2 - No, try again. Tell me what should be different
3 - No, don't post this sermon
```

The last answer always says exactly what would be canceled, so picking it is enough. **It does what it says, no less and no more:**

| What it's about | The last answer | What it does |
| --- | --- | --- |
| Something that was made for the record that the flow works on, like a sermon's card, its summary or the words of its posts | "No, don't post this sermon" | [The whole flow is stopped](flows.md#taking-a-sermon-off-a-flow) for this sermon. That it isn't to be posted is kept with the sermon, so [nothing of it goes out](outbox.md#before-anything-is-sent) from any other flow either |
| A clip | "No, don't use this clip" | That clip is canceled, and [the others go on](clips.md#when-someone-says-no-to-a-clip) |
| One post, with [a last look](#on-a-step-that-sends) | "No, don't send this post" | Only that post is canceled, and the rest goes on |

Someone who wants to drop only one post of several says so in their own words, like "No, cancel the Facebook post." Then only that one is canceled.

**If there are several to choose from,** the choices and the answers are one list. For three pictures, 1, 2 and 3 are the pictures, 4 is "None of them, try again", and 5 cancels. Where someone can pick several, they write "1 and 3", and that's handed in with `--chose 1 --chose 3`.

ChurchKit keeps which number meant what in each message. If someone writes just "2" and the agent hands it in with another meaning, the command refuses.

Where a provider can show choices to press, it does. Everywhere else, it's the numbers. An answer in someone's own words is just as good.

The agent hands in the reply word for word, and says whether it's a yes, a no or a change. If it isn't sure, it says `unclear`. Then the question stays open, and that person is asked once more, about just that.

[What each message has to say](lists.md#messages) is in the lists, with what each answer does.

> **Open:** [What exactly does each message say?](open-questions.md#messages)

## What an answer counts for

| They say | It counts as | What happens |
| --- | --- | --- |
| "1", or "Looks great, go ahead" | **Yes** | It's saved with the card, and the step is done |
| "Yes, but make the title larger" | **Try again** | It isn't a yes yet. [The step does it over](#when-someone-wants-it-different), and they see the new one |
| "2", or "No, not this one" | **Try again** | The same, with whatever they said about it. If they said nothing, the new one is clearly different. For a clip, [another part is picked](#after-a-no) |
| "The YouTube text is good, Facebook is too long" | **Yes** to one, **try again** for the other | Only the Facebook text is done over |
| "3", or "Don't post this sermon at all" | **Cancel** | [The whole flow is stopped](#what-it-says) for this sermon, and they hear what that stopped |
| A no that could also mean that something should be changed, like "Don't post that" | **Not clear yet** | [The agent asks](#after-a-no) which one. Nothing of it goes out until that's clear |
| "Let me think about it", or "I'll look at it tonight" | **Later** | The question stays open. The agent decides when to bring it up again |
| "John says it's fine" | **John's yes** | It counts, and the log says who brought it |
| "Sure, send me the picture" | **Not an answer yet** | A yes to seeing something isn't a yes to it |

Only a clear yes is a yes. The exact words are saved, along with who said them, when, and how.

**A yes covers the version they saw.** If the card changes afterward, that yes is gone, and they're asked about the new one. A yes to something else stays. Looking at something never changes what was asked, and never asks again.

### When someone wants it different

People mean one of three things, and each one is other work:

| They say | What it is | What the agent does |
| --- | --- | --- |
| "Can you use a lighter background?" | It should be made differently | Hands it in as a change: with `churchkit message answered` if they were asked, and otherwise with `churchkit feedback add`. The step does it over |
| "It's Shepherd, not Shephard" | The exact words | Puts those words in, and changes nothing else |
| "The passage is wrong, it's John 10:1-21" | What it was made from is wrong | Corrects the passage. If the card shows it, the card is made again because of that |

**If someone who can approve it gives the exact words, that's their yes.** They've seen the rest, and said what should be there instead. The agent hands in the yes together with the corrected text. ChurchKit checks that every word that's new in it is one that this person wrote. If not, it counts as a change, and they see the new version first. The text stays the tool's work, so if the title changes later, it's still written again.

**What people want is kept with the card or the text,** together with the version that they were looking at. It doesn't matter whether they said it in the chat, by email or to another chat of the agent. This is what `sermon.title_card` remembers of a sermon after John and then Paul wanted something different:

```json as=sermon.sources.title_card
{
  "version": 2,
  "by": "agent",
  "tool": "churchkit.make-title-card",
  "churchkit": "0.12.0",
  "at": "2026-03-15T21:58:12Z",
  "source_files": [
    "data/versions/sermon/d83b5f16-4a2e-47c9-b0f8-6c1e95a7d240/title_card/2/card.typ",
    "data/versions/sermon/d83b5f16-4a2e-47c9-b0f8-6c1e95a7d240/title_card/2/art.jpg"
  ],
  "wanted": [
    { "person": "person.john-carter", "words": "Can you use a lighter background?", "version": 1 },
    { "person": "person.paul-reed", "words": "The title is too small.", "version": 2 }
  ],
  "approval": { "state": "change", "version": 2, "at": "2026-03-15T22:10:40Z", "question": "b6f2" }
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

- **Something was made,** like a Sermon Title Card, a summary or a clip: it means "not like this", and the step tries again. That's true even if someone else has said yes. A plain no to a clip, with nothing about what should be different, means that [another part is picked](clips.md#when-someone-says-no-to-a-clip). If that happens a second time, the agent asks whether they want clips from this sermon at all.
- **Something is about to go out,** like a post with [a last look](#on-a-step-that-sends) or a message to people: a no could be either one, whether it's an answer or said in a chat. If it isn't clear which, the agent asks once: "Should I change something, or not send it at all?" Nothing of it goes out until that's clear. In a chat, the agent puts the flow on hold for that, in that person's name.

**A clear cancel is done right away.** "No, cancel the post" is its own confirmation, and so is picking that answer from the list. Nobody is asked again. The agent says what it stopped and what still goes out: "The YouTube video is canceled. The Facebook post still goes out at noon. Ada Vale was to hear when the video is up, and now she won't." How much is canceled is [what the answer says](#what-it-says).

**What's out already stays out.** Say an elder turns down the card with "No, don't post this sermon", and the sermon's page is on the website already. The agent says that, too, and [asks whether it should be taken down](lists.md#changed-their-mind).

**What can't be done without it is skipped,** and nobody is asked about that. That's also so for a message that tells someone about it, in a step or in the outbox already. The answer to whoever canceled it says what else falls away, and who now isn't told. There's one exception: a finished post, or the website, that has every yes that it needs and only waited for the link of the canceled post, or for the address of the canceled page. It's held, and [someone is asked](#when-something-looks-off) whether it should go out without it.

**Someone can change their mind about it.** If it was one post or one clip, whoever canceled it, or an admin, [takes it up again](#where-a-no-is-kept): with a yes, or with what should be different. If the whole flow was stopped, one sentence is enough, like "Actually, let's post it." [That takes back everything that the cancel did](flows.md#a-flow-that-was-stopped-stays-stopped), also that the sermon isn't to be posted, and the same flow goes on from where it was. Whoever stopped it can say it, someone else with the same role, anyone who may run flows, or an admin.

**If it isn't clear, the agent asks first.** "Hmm, maybe not this one" could be a cancel or a wish for something else. A lot of work is behind a finished post, so it asks whether to cancel, and how much: only this post, or everything for this sermon.

If it's only the post, [that one is dropped](outbox.md#the-life-of-an-entry). If it's everything for this sermon, [the flow is stopped](flows.md#taking-a-sermon-off-a-flow), and it counts as "Don't post this sermon". If it's going up at that moment, it can't be stopped halfway. It's taken down or hidden once it's there, after someone has said so.

**The new version goes to everyone whom the step names.** It takes as many yeses as the step says, and it doesn't matter whose they are. If John turned down the first card and Paul says yes to the second one, one yes is enough.

**An admin can override a no.** They have to say it on purpose, and the log says that they did. "Looks good" isn't enough for that. Nobody else can.

**Until it's settled, nothing goes out,** even if there were enough yeses before. That also holds what was made from that version, like the video with that card in it. ChurchKit reads every reply until then. If someone changes their mind after it's posted, ChurchKit says where it is and asks what to do. It doesn't take anything down by itself.

**If they say yes one way and no another,** and nobody can tell which one came later, the no holds until the agent has asked which one they meant. Otherwise, the later one counts.

**If someone answers who wasn't asked,** it's kept, and it counts if they can approve it now, like someone who became an elder after the question went out. It also counts if it's an admin, or if they bring the answer of someone who was asked. Otherwise, it doesn't. With `rule: all`, the ones who were asked are the ones who are needed, so a new elder's yes doesn't take the place of one of theirs. What's said in the agent's main chat counts as an admin's.

### Where a no is kept

**A no stays with what it was said about.** It's the same for a sermon, a clip, a post and a file, and it makes no difference whether someone said it as an answer or in a chat, or had it taken out of the outbox: no flow, no task and no `churchkit tool use` picks it up again. For one that was canceled, `approval.state` is `canceled` under [`sources`](records.md#where-a-field-came-from), and that's the one place for it, also if nobody had ever been asked about it:

| What they said no to | Where it's kept |
| --- | --- |
| The whole sermon | In the sermon's own field, [`not_to_be_posted`](records.md#sermon) |
| A clip, on every page | On the line of its video |
| One post, with one provider, like "Not as a story" | On a line of that post, like `posts.church-page.post-story`. It's there also if that post has no words |
| Everything of a sermon that goes to one page, like "Not on Facebook" | On the sermon, on a line for that page, like `posts.church-page`. It counts for each of its clips, too |
| A sermon's page on the website | On the line of `public` |
| A file in a folder | On its entry in the outbox, under `approval`, because nothing on the record says which folder. The entry stays as long as the no counts |

`approval.by` says who said it, and the log has their words.

**Someone can say it before there's anything to answer,** like "Not on Facebook this week", when the post isn't made yet and nobody was asked about it. It counts from then on. The agent hands it in with `churchkit feedback add` and `--meaning stop`, and with `--meaning yes` if they change their mind:

```text
churchkit feedback add sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6 --field posts.church-page --meaning stop --their-words "Not on Facebook this week" --from person.mark-jones
churchkit feedback add sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6 --field posts.church-page --meaning yes --their-words "Facebook is fine after all" --from person.mark-jones
```

**If someone doesn't want a sermon on one of the church's pages at all, that's for everything of it that goes there.** So the no names only the page, and no single post. It counts for the message on the page, a video, and each of the sermon's clips, also one that's begun later, whichever tool posts it.

For a whole clip, it's the clip's record, and the field is `video`. For only the sermon's page on the website, it's the sermon, and the field is `public`. That hides nothing: the rest of the sermon goes out. If the page is online already, [it's taken down another way](website.md#which-sermons-are-on-it). The steps that would make or send that post skip it, and the rest goes on. After the yes, they're done as if nothing had been said, also if the flow was finished in the meantime. That yes only takes the no back: what needs someone's approval still needs it. Saying no takes the permission `run-flow`, like taking something out of the outbox. If someone without it asks for that, [the agent offers to pass it on](#whose-it-is-and-where-it-goes), and that alone stops nothing.

- **Only whoever said it, or an admin, takes it back.** For a whole sermon, it's [everyone who may take a cancel back](flows.md#a-flow-that-was-stopped-stays-stopped). They say yes to it, with `churchkit feedback add` and `--meaning yes`, or say what should be different, without `--meaning`. If it was taken out of the outbox, it's `churchkit outbox send c2d8` with `--from` and that person. The agent never does that by itself. Then it goes through [every check](outbox.md#before-anything-is-sent) again.
- **If the reason for a no goes away, the no stays.** Say a clip was held because its sermon wasn't out, and someone said "Don't send it." On Wednesday the sermon is out, and the clip still isn't posted.
- **A plain no to something that was made is something else.** It means "try again", as above.
- **A no to a website with [far fewer sermons](website.md#before-its-published) is for that version of the website only.** No sermon is canceled by it. It's kept with the question, which has a mark of the version that they were shown. Nobody is asked about that version again. If the next one still has far too few, they're asked about that one.
- **Stopping a flow is no such no.** What it made [doesn't go out](flows.md#taking-a-sermon-off-a-flow) as long as it's stopped, and can go out if [someone who may has it go on](flows.md#a-flow-that-was-stopped-stays-stopped). That a sermon isn't to be posted is one, and it's taken back together with the stop.
- **A message that's taken out** isn't sent. Its step is skipped, and nothing else is kept about it.

## How an answer finds its question

1. **By the way it came.** Each question by email is a thread of its own, so a reply belongs to that question.
2. **By its words.** In a chat, several questions can be open at once, in Muse Network as well as with the agent. "The card looks good" can only mean the Sermon Title Card.
3. **Otherwise, the agent asks.** If the card and the summary are both open and someone writes "Looks good", it asks: "The card, the summary, or both?" If only one question is open for that person, that's the one.

| How it was asked | How ChurchKit knows |
| --- | --- |
| By email | It's a reply to that message, from the address that's saved for that person |
| By Muse Network | It comes over that person's connection. All the questions are in one chat there, so if more than one is open, the words have to make clear which one is meant. What counts is what the person wrote. If their Muse only says "Approved", or tells it in its own words, the agent asks once more |
| In the agent's main chat | Whoever writes there counts as an admin. The agent looks up what's open, and hands in the one that they mean |

Someone who signs as John from another address isn't John, and the answer doesn't count.

The agent watches for replies if it can, and otherwise decides when to look. [A few times a day](agent.md#a-few-looks-a-day), each mailbox is also read as a whole, so nothing gets lost. By email, only a reply to one of ChurchKit's own messages counts as an answer. [What someone writes without being asked](#what-comes-in-without-being-asked) is confirmed first. If someone just writes "Looks good" in the chat, the agent hands it in right away:

```text
churchkit message answered 5e1c --from system --meaning yes --their-words "Looks good"
```

`system` is [the main chat](people.md#the-admins), if nobody has said which person it was. If the agent knows who it was, it names them.

If an answer is only about one part of what the step made, `--about` has the name of that field, like `--about posts.church-page.post-message.words`. If someone says something different about each part, the command is run once for each. `--chose 3` says which of three pictures they took. Without `--from`, the answer is from the person whom the message went to. If someone else answered, `--from` says who. If someone else brought that person's answer, `--brought-by` says who. For everything that wasn't said in the agent's main chat, [`--by`, `--address` and `--message-id`](lists.md#commands) say where it came from. It's the same in every other command that has `--from`, like `churchkit record set` or `churchkit person change`.

An answer to an old question still counts for what that person saw. If there's a newer version, they're told that it's coming.

## When two people are asked, and one wants a change

```mermaid
sequenceDiagram
  participant Jim
  participant K as ChurchKit
  participant John
  K->>Jim: Is this Sermon Title Card okay?
  K->>John: Is this Sermon Title Card okay?
  Jim->>K: Please use a different one
  K->>John: Jim asked for a change. You'll get a new one when it's ready.
  Note over K: The step makes a new card
  K->>Jim: Here's the new card
  K->>John: Here's the new card
```

Everyone who was asked hears about it, the same way they were asked. If only one part is made again, like the words for one page, the next message shows everything that still needs an answer. The yeses that the other parts have stay. If the line [covers](#one-yes-for-what-two-steps-made) something that another step made, the message shows all of it again. If John answers the old question anyway, that answer is saved and counts for the card it was about. ChurchKit writes back that a newer one is coming.

### When something changes while people are asked

Someone corrects the title while the elders are looking at the card. The card is made again, so what they were asked about isn't what will be used. Everyone who was asked hears it right away: "The title has changed, so I'm making the card again. You'll get the new one when it's ready."

The new one goes to whoever the step names then. If the church changed that on Friday, it may be someone else. Then the first one hears [that they don't have to answer](lists.md#not-needed-anymore).

**If something changes that already had their yes,** and nobody asks them about the new one, they hear that, too: [what it said, and what it says now](lists.md#changed-after-your-yes). That's how it is if one elder corrects a word after another one has said yes.

## When nobody answers

As long as the yeses that are needed aren't there, the step isn't done. If two are needed and one came in, it still waits for the other.

**Silence is never a yes.** Everything that doesn't need the field goes on.

**If nobody answers, the admins get one message:** "[This flow is stuck](lists.md#stuck) because nobody has answered about the Sermon Title Card. How do we proceed?" It goes out once. A church can write on the step how long that takes, like `help_after: 1d`. If it doesn't, the agent decides when it has waited long enough, and [sends it](#telling-someone).

| The admin says | What happens |
| --- | --- |
| Yes, or what should be different | It counts, because an admin can approve everything. The flow goes on, or the step does it over |
| Whom else to ask, like "Ask Ben" | That person is asked the same thing, and their yes counts |
| "Later" | Nothing changes. The agent decides when to bring it up again |
| "Cancel it" | The flow is stopped. If it was about one clip, only that clip is canceled, and the others go on |

**If an admin says whom to ask, that person's yes counts,** also if the step doesn't name them: an admin may decide it, and has said who does. It counts as one yes, in the place of one that's missing. The agent hands it in with `--ask`, and the log has both, who said to ask Ben and what Ben said:

```text
churchkit message answered 8c30 --meaning found --their-words "Ask Ben, he's seen it" --ask person.ben-stone
```

**The agent never drops it by itself, and never offers to.** ChurchKit sends no reminders at fixed times, and it doesn't go on to another person by itself.

**If nobody can be asked at all,** ChurchKit doesn't wait for the time to run out. If the only elder has no address that works, the admins hear right away that it's stuck, and why.

**A request goes out as soon as there's something to show,** at any hour.

When something is due, like the message that it's stuck, it's in [`needs_you`](running.md#what-can-be-in-needs_you), with the command that hands the message over. For an agent that can't watch for an answer, `come_back` has the words for a reminder of its own. If nobody has the flow anymore, [one of the day's looks](agent.md#a-few-looks-a-day) finds it.

## When a person gives it

If the pastor writes the summary, nobody else writes one. If the pastor is someone who could approve it, that's the approval too. Nobody asks them about their own words.

| Where it came from | Does it need the yes that the step asks for? |
| --- | --- |
| Someone who can approve it | No. Giving it is that person's yes. If it takes two, one more is needed |
| Someone who can't | Yes |
| An admin, or whoever writes in the agent's main chat | No. Whatever is handed over there counts as approved |
| A source the church trusts, like its planning program | No |
| The agent or a helper | Yes |
| A person's words, improved by the agent | Yes. The new words are the agent's |
| Someone who changed the file by hand | Yes. ChurchKit can't tell who it was |

The church says which sources it trusts under `trusted` in [its settings](church-files.md#the-churchs-settings).

## On a step that sends

The yes comes first there, since it's too late afterward:

```yaml as=flow.steps
- name: youtube
  tool: main-channel.post-video
  requires: [sermon.posts.main-channel.post-video.words]
  approval:
    who: [role.admin]
```

The admin sees everything exactly as it will go out: the title, the words, the card and the video. It's posted after the yes. This is for churches that want one last look, even if each field already has its own yes. The tool needs only the video and a title. This church wants its words in every post, so they're under `requires`.

**The step isn't done before that yes, so the flow stays open until then.** It holds up no other flow, not even one of the same kind. With the yes, the post goes into [the outbox](outbox.md), and the yes is kept with the entry, for exactly the versions that it sends. If something in the post changes before it goes out, they're asked again.

## What can't be sent

**If someone was asked about something and hasn't said yes, nothing can send it.** Not this flow, not another one, and not a request in a chat. It's the first thing on [the list that everything goes through](outbox.md#before-anything-is-sent). The tool says whose yes is missing. It doesn't send anyone a message about it.

**It stays held if the flow or the step is gone.** Taking a sermon off its flow isn't a yes. Taking the `approval` line out of the flow isn't one either: [what's waiting goes on waiting](flows.md#when-something-is-still-waiting). A yes from whoever can approve it now lets it go, or as many as the step asked for. If no line names anyone for it anymore, that's an admin.

If someone asks "Why isn't the sermon posted yet?", the agent looks and answers. A question isn't a request to post it.

When an admin says "Post it", the agent first says what's still waiting for a yes, and who said no to something or wanted it different. It's posted after they confirm. So nobody says yes to something that they don't know about. To go over someone's no, they have to [say so on purpose](#after-a-no).

What nobody was asked about goes out.

### When a flow is on hold

The agent looks at what was made, and brings it up if something seems wrong to it, like a name that was misheard in the transcript. [A misheard name it corrects itself](agent.md#when-something-looks-wrong), and says what it did. If it seems wrong enough, it puts the flow on hold and says why, with `churchkit flow hold 7c31 --from agent --reason WORDS`. A person can have that done, too. **Nothing of that flow goes out until someone lets it go,** [whoever or whatever would send it](outbox.md#before-anything-is-sent). What doesn't go out is still made.

- **If the agent did it, the admins hear right away** [which flow is on hold, and why](lists.md#on-hold).
- **What the agent held, it can let go itself,** with `churchkit flow let-go 7c31 --from agent`. It tells the same people [what it found and what it did](lists.md#let-go).
- **What a person held, only a person lets go:** an admin, or someone with the permission [`run-flow`](people.md#permissions). If a person wants it held that the agent holds already, [it's theirs from then on](flows.md#when-a-flow-is-on-hold).
- **What was changed in the meantime needs its yes again,** as always.

### When something looks off

Sometimes everything has its yes, and something still doesn't look right. **ChurchKit holds it and asks.** It doesn't drop it, and it doesn't send it anyway. [The list in the outbox](outbox.md#before-anything-is-sent) says exactly when something is held. This is what people are asked:

| What it noticed | What it asks |
| --- | --- |
| Someone hid the sermon, and a clip of it is still on its way | "You hid this sermon. Should Wednesday's clip still go out?" |
| It's time for a clip, and its sermon isn't out yet | "The sermon isn't out yet. Post the clip anyway?" |
| Someone said not to post this sermon, and a clip of it has its yes, or another flow has a post of it | "You said not to post this sermon. Should its clip still go out?" |
| The video that a post links to was canceled, so the link will never come | "The video was canceled. Should the post go out without the link?" |
| The words of a post have the address of the sermon's page, and there won't be one: it was canceled, or no flow of the church puts sermons on the website | "There won't be a page for this sermon. This is the post without its address. Should it go out like this?" |
| It's late, and its words are about a day that has passed. [The agent reads them and judges that](outbox.md#when-its-late-and-when-its-there-already) | "This is about last Sunday. Should it still go out?" |
| It's late, and the church wants to be asked about that each time, with [`late: ask`](outbox.md#when-its-late-and-when-its-there-already) | "This was to go out on Wednesday. Should it still go out?" |
| A clip changed after its yes, because a word, the title, the passage or the speaker was corrected | "This is what it says now. Is it still okay?" |
| The new website has fewer than half as many sermons as the one that's up | "It would go from 370 sermons to 150. Is that right?" |
| It breaks [a rule that the church wrote](flows.md#a-churchs-own-rules) | "This sermon has no passage, and your rule says that every sermon has one. Send it anyway?" |

The person who hid the sermon or said not to post it is asked. About a clip that changed, it's whoever the step's `approval` line names, with as many yeses as it says, and without such a line whoever approved it. For everything else, and if that person can't be reached anymore, it's an admin. The answers have numbers, like in every question. Everything else goes on in the meantime.

- **Each clip has a question of its own,** even if three of them wait for the same sermon. So an answer can only mean one clip. One yes is for that clip on every page that its flow names.
- **If several of these are true at once, one message names all of them,** and one yes settles them. Whoever hid the sermon or said not to post it is asked about all of them. If those are two people, [both are](outbox.md#when-a-person-says-go-ahead). An admin's word is always enough.
- **"Don't send it" stays,** [like every no](#where-a-no-is-kept). About a website with far fewer sermons, it's a no to that version, and not to a sermon.
- **If the reason goes away first,** because the sermon is out now, the question is closed. The clip goes out then, unless its words are about a day that has passed.

None of this ever keeps something from being taken down.

## When a flow forgets to ask

ChurchKit doesn't decide for a church what needs a yes. Two things help it not to forget:

- **The skill for writing flows.** When the agent writes or changes a flow, it looks at everything the flow makes that people will see: pictures, summaries, posts. If nobody approves one of them, it asks: "Nobody approves the summary. Should someone?" The answer goes into the flow.
- **`churchkit flow show`** has a column that says who approves what each step makes, and "nobody" where the line is missing.

## What comes in without being asked

Someone emails a recording. Someone writes "It's John 10 to verse 21" in the chat. Nobody asked for either one, so the agent makes sure that it understood before it does anything. That's true even if the message says "It's for today's sermon."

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
> The Sermon Title Card and the text for YouTube would be made again. Is that right?

If something of it is posted already, the sermon and its page on the website are corrected, and no post is changed by itself. The agent lists what still shows the old one, and the person picks what else to change.

### The agent shows it, and one command does it

The agent shows the change and asks, because [its instructions say so](agent.md#asking-before-doing). What it has to say is in the lists, [for something new](lists.md#is-this-the-one) and [for a change](lists.md#is-this-the-change). After the yes, it runs one command, and that does it:

```text
churchkit record set sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6 --field passage --value "John 10:1-21" --from person.paul-reed --by gmail --address ADDRESS --message-id ID
```

**What it asks is kept as a question,** if the answer won't come right there in the chat, like by email or over Muse Network. The agent asks with `churchkit message new`, and ChurchKit makes a question of it:

```text
churchkit message new --kind is-this-the-change --to person.paul-reed --about sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6 --words "Passage now: John 10:1-18. Passage after: John 10:1-21."
```

So Paul's "Yes" the next day finds its question, also in a chat that knows nothing of it: `churchkit flow status` shows what he was asked, and the exact words. The agent hands his answer in, and then runs the command that makes the change. He isn't asked again.

**If something has changed in the meantime, he is.** `churchkit message answered` says what has changed on that sermon since he was asked. If that's something that he was shown, like the passage, because the pastor has given John 10:1-30 by then, the agent doesn't run the command. It shows him the change as it would be now, and asks again.

**If they say "Not quite,"** the agent shows the new change and asks again. Nothing is saved before they've said yes to what they see.

- **By email or Muse Network,** the command has to say where the request came from, and name the message that it was in if that provider's messages have an id. ChurchKit holds the address to the ones that are saved for that person. Without that, or if it's another address, the command does nothing. If only the agent can read that mailbox, it's the agent's word, and the log says so.
- **Whether the agent really asked,** ChurchKit can't see. That's up to the agent, and [what it's told](agent.md#asking-before-doing).

If the person can also approve what they were shown, their yes is the approval too. Nobody is asked twice.

**If someone asks for something that they may not do,** it's denied. The agent tells them that they can't decide that, and offers to pass it on. Only if they want that, it runs the command, and that does nothing yet. It makes a question to whoever has the permission that it takes, or all of them if it takes several, and to the admins if nobody has. It answers with the message to send, in [the same form](#how-a-message-goes-out) as every other. Say Paul Reed writes: "Please add Grace Lee. She's new in the office, grace@example.org." The agent has shown him what it would do, and he said yes. But he doesn't have the permission `change-person`, and here, nobody but the admins has it. The agent tells him so, and he wants it passed on:

```text
$ churchkit person add --name "Grace Lee" --role office --reach gmail=grace@example.org --from person.paul-reed --by gmail --address ADDRESS --message-id ID
```

```json as=flow-answer
{
  "needs_you": [],
  "send": [
    {
      "message": "7d1f",
      "person": "person.ada-vale",
      "name": "Ada Vale",
      "by": "chat",
      "text": "Paul Reed asked me for something that isn't theirs to change: \"Please add Grace Lee. She's new in the office, grace@example.org.\"\n\nThis is what it would do: Grace Lee is added, with the role Office, and is reached by email at grace@example.org.\n\nReply with a number, or in your own words:\n1 - Yes, do it\n2 - Not quite. Tell me what's different\n3 - No\n\nI won't do anything until you say so.",
      "attach": [],
      "then": ["churchkit", "message", "sent", "7d1f"],
      "if_it_fails": ["churchkit", "message", "failed", "7d1f", "--reason", "WORDS"],
      "when_answered": ["churchkit", "message", "answered", "7d1f", "--meaning", "MEANING", "--their-words", "WORDS"]
    }
  ],
  "wait": ["churchkit", "flow", "wait"],
  "come_back": {
    "at": "2026-03-10T16:21:31-05:00",
    "prompt": "Ada Vale was asked whether Grace Lee should be added, as Paul Reed asked. Look for the answer, run churchkit flow status, and go on from there. Use the skill churchkit-flows."
  }
}
```

Nothing has changed yet. After a yes, `churchkit message answered` does what was shown, and nothing else. If something has changed in the meantime, it asks again. If Ada says "Not quite," what's right comes with the answer:

```text
churchkit message answered 7d1f --meaning change --their-words "Not quite, her address is grace.lee@example.org" --reach gmail=grace.lee@example.org
```

It stays the same question. Ada sees the new change and says yes to that.

**Whoever asked always hears what came of it:** that it's [done](lists.md#request-done), or that whoever was asked [said no](lists.md#request-turned-down). If the answer comes by email the next day, the agent finds it like every other one: `wait` and `come_back` are there for a question without a flow, too.

**Not confirmed again:** an answer to something that ChurchKit asked, looking something up, and [what the schedule starts](agent.md#when-the-schedule-starts-something). What can't be shown ahead of time, like a new card, is made first and shown then. If nobody answers, nothing is done, and the request isn't closed by itself. The agent decides when to bring it up again.

### Whose it is, and where it goes

1. **May they do this?** Anyone whom ChurchKit knows can hand in a recording. Giving or changing anything else on a sermon without having been asked takes `change-sermon`, and it's the same for a service, a song and a clip. Changing a flow, a person or a setting, taking a new version, or posting something takes [a permission](people.md#permissions), too. If someone doesn't have it, it's denied: the agent tells them that they can't decide that, and offers to pass it on. Only if they want that, [whoever has that permission is asked](lists.md#may-they). If nobody has it, the admins are. One yes is enough. **If they ask that something isn't posted, or is canceled,** like a preacher who writes "Please don't post my sermon", it's the same, and his request alone stops nothing. If what he says sounds serious, the agent can [put the flow on hold](#when-a-flow-is-on-hold) itself, and says why.
2. **Which sermon is it for?** A recording goes by [the same rules as everywhere](recordings.md#which-sermon-it-goes-to): the sermon that's waiting for one, a new one, or a question.
3. **Is a flow working on that sermon?** Then it goes on, because what it needs is there now. If not, the agent starts the flow for it, with `churchkit flow start`, `--from agent`, and `--for` with the person who handed in the recording. That takes no permission, neither the agent's nor theirs, and the run says that the agent started it, and for whom. **If someone stopped that flow for this sermon,** the agent doesn't start it. [It asks whoever stopped it, or an admin](flows.md#a-flow-that-was-stopped-stays-stopped). If someone has said not to post this sermon, that stays so until it's taken back, and what the flow makes is held. If more than one flow could be meant, it asks.

If the field came from a step with an `approval` line, the new version needs that yes again. If the person who asked can't give it, ChurchKit asks whoever can.

## When a step needs help

A step like the one that brings in the recording can say [how long it waits](flows.md#when-something-isnt-there-yet) before it asks someone, and whom. If it names no time, the agent decides when. If it names nobody, the admins are asked. It goes on looking in the meantime. The agent sends the question with this:

```text
churchkit message new --kind help --about run/7c31 --step recording
```


| They say | What happens |
| --- | --- |
| They send the file, or say which one it is | It's saved with the sermon, and the flow goes on |
| "Sorry, I just uploaded it" | ChurchKit looks again right away |
| "Cancel this week" | [The flow is stopped](flows.md#taking-a-sermon-off-a-flow) for this sermon, and so is every other one that the schedule starts for that day, [also if it hasn't begun](flows.md#stopping-a-flow-before-it-has-begun). If the recording comes after all, [they're asked](flows.md#a-flow-that-was-stopped-stays-stopped) whether it should start again |
| "Ask me again tonight" | Nothing changes. The agent decides when to bring it up again |
| Nothing | The admins hear [that it's stuck](#when-nobody-answers). If they were the ones who were asked, they don't get a second message about it |

If the file turns up first, the question is closed, and whoever was asked hears [that it's here](lists.md#not-needed-there).

## Asking for something that's missing

Some things only a person can give, like the title of next week's sermon. **The flow says who gives it,** with a step `churchkit.ask`. Its setting `for` says which fields the answer fills in:

```yaml as=flow.steps
- name: details
  tool: churchkit.ask
  settings:
    for: [sermon.title, sermon.passage]
    who: [role.pastor]
    words: "What's the title of Sunday's sermon, and which passage is it?"
```

This step needs nothing, so it runs as soon as the flow starts, and everything in `for` is asked for together. That's whatever this flow needs from a person, like the title, the passage and the preacher. If a flow has no step that makes or asks for something that another step needs, and the sermon doesn't have it, the flow gets stuck there, and the admins hear that. `churchkit flow show` says so before it starts.

- **One message asks for everything in `for`** that isn't there yet.
- **An answer can have several things in it.** "It's called The Good Shepherd, on John 10." The command that hands the answer in has a place for each thing that was asked for. What's filled in is saved as given by that person.
- **If only some of it comes back,** that's saved, and the same person is asked for the rest.
- **"I'll send it tonight" and "I don't have one yet" mean "later".** The question stays open, and the agent decides when to bring it up again. If they say that they can't give it at all, the admins hear that the flow is stuck.
- **"There's no service this week, cancel it"** [stops the flow](flows.md#stopping-a-flow-before-it-has-begun), and the others for that day, just as when [a step needs help](#when-a-step-needs-help).
- **If someone else gives it in the meantime,** the question is closed, and whoever was asked is left alone. They get no message about it.
- **Nobody is asked twice for the same thing.** If two flows need the title of the same sermon, they share one question.

When someone gives the title, whatever was waiting for it goes on right away.

**The same step can ask for a file.** A church where someone sends the recording each week can have that in the place of a step that looks in a folder:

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

A tool can find two that could both be right: two recordings in the folder, two services on one day, two songs with the same name. It never guesses. It's the same the other way around: one recording, and two sermons on that day that both need one. ChurchKit asks whoever the step names under `ask`, and otherwise the admins, with a number in front of each. The tool begins again with the answer.

## The question's file

Each question has a file, like `data/questions/91c0.json`. It says what was asked, about which version, who was asked and how, and what each one said. If three people were asked, that's one question with three messages, and the file has the id of each, and where it stands. [Every field](work-files.md#question) is in the details.

The file stays until everything it's about has gone out, even if the flow is finished before that. That's how an answer that comes late still counts. After that, the yes is with the field, and the log has everything.

It has the exact words of each answer. Only a key or a password is left out, like in the log. If the agent asked in its own words, it has those, too.

## What the agent may never do

- Say yes for a person, or treat its own check as an approval.
- Shorten or improve what someone said.
- Take an `approval` line out of a flow because it's in the way.
- Post something because someone asked why it isn't posted.
