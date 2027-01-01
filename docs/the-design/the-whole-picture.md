# The whole picture

ChurchKit is a toolkit that an AI agent uses to do the work that a church repeats every week. The agent drives. ChurchKit does everything that's code, and keeps track of the rest. People decide what goes out.

This page shows how the parts fit together. Every other page explains one of them. If you're an agent with a piece of work to do, [Where to look](where-to-look.md) says which of them to read for it.

**Decided on this page:** what each word in the table means, except for "part". Who does what, and that the agent drives. And the nine things that are always true. [The last part](#how-to-read-the-design) says what that means for the other pages.

## The parts, from the outside in

```mermaid
flowchart TB
  subgraph flow["<b>Flow</b>: what a church wants done, like Sunday's sermon"]
    direction TB
    subgraph step["<b>Step</b>: one line of it,<br>called title-card"]
      direction TB
      subgraph tool["<b>Tool</b>: what gets done, and who<br>does it. churchkit.make-title-card"]
        direction TB
        p1["<b>Part</b>: design the card<br>an <b>agent task</b>"]
        p2["<b>Part</b>: draw it, and check that it can be read<br>code"]
        p1 --> p2
      end
      yes["<b>Approval</b>: an elder says yes"]
      p2 --> yes
    end
  end
  classDef code fill:#2f6fdb,stroke:#2f6fdb,color:#fff
  classDef agent fill:#15805a,stroke:#15805a,color:#fff
  classDef person fill:#a85a14,stroke:#a85a14,color:#fff
  class p2 code
  class p1 agent
  class yes person
```

The **Sermon Title Card** is the picture that goes with a sermon. Each church says what it shows, like the title, the passage and the preacher, or only the title. Not every church has one.

| Word | What it is | More |
| --- | --- | --- |
| **Record** | One sermon, one service, one song, one clip or one person. Its **fields** are things like the title or the summary | [What ChurchKit keeps](data.md) |
| **Flow** | What a church wants done with one kind of record, as a list of steps | [Flows](flows.md) |
| **Step** | One line of a flow: a tool, its settings, what this church wants to wait for, and who has to say yes | [Flows](flows.md#what-a-flow-looks-like) |
| **Tool** | Does one thing, like transcribing. Its name stands for a contract: what goes in, and what comes out | [Tools and providers](tools.md) |
| **Provider** | Whoever does the work of a tool: Whisper, YouTube by browser, or ChurchKit itself | [Tools and providers](tools.md#what-makes-something-a-provider) |
| **Configured provider** | One that this church has set up, with an id like `main-channel` | [Tools and providers](tools.md#a-configured-provider) |
| **Part** | One thing that happens inside a tool. Code does it, or an AI, or a person | [Tools and providers](tools.md#inside-a-tool) |
| **Agent task** | A part that an AI does: one small piece of work, with exact instructions and an answer to fill in | [When a tool needs an AI](agent-tasks.md) |

## From the start to the finish

Someone asks the agent for something, or it's time for something on its schedule. The agent starts the flow and is responsible for it until it's done. It doesn't have to stay the whole time: it comes back when something needs it. The same few things happen over and over until every step is done.

Blue is ChurchKit. Green is the agent. Orange is a person.

```mermaid
flowchart TD
  begin["Start the flow"]
  find["Say what can be done now"]
  who{"Who can do it?"}
  code["Do it in the background"]
  agent["Do the agent task and hand in the answer"]
  save["Check the result and save it"]
  yes{"Does someone have to say yes to it?"}
  person["Say yes, no, or what should be different"]
  left{"Any steps left?"}
  over(["The flow is finished"])

  begin --> find
  find --> who
  who -->|code| code
  who -->|an AI| agent
  code --> save
  agent --> save
  save --> yes
  yes -->|yes| person
  person --> left
  yes -->|no| left
  left -->|yes| find
  left -->|no| over

  classDef code fill:#2f6fdb,stroke:#2f6fdb,color:#fff
  classDef agent fill:#15805a,stroke:#15805a,color:#fff
  classDef person fill:#a85a14,stroke:#a85a14,color:#fff
  class find,who,code,save,yes,left code
  class begin,agent agent
  class person person
```

**A step runs when the data it needs is there.** Nobody writes down the order. If a video needs a recording and a Sermon Title Card, it's made as soon as both are there, no matter who made them. A step doesn't hold up the ones that don't need it.

Here is [one church's flow for a sermon](flows.md#what-a-flow-looks-like) at two moments. Its step `details` asks for the title and the passage, and the pastor gave both earlier in the week. Gray is done. Blue can run, and code does it. Green can run, and the agent does it. Orange waits for a person. A dashed box can't run yet.

**The summary is written, and an elder is looking at it:**

```mermaid
flowchart LR
  D["details"]
  R["recording"]
  T["transcript"]
  L["level"]
  S["subtitles"]
  M["summary"]
  P["title-card"]
  W["posts"]
  V["video"]
  Y["youtube"]
  F["facebook"]
  B["website"]

  D --> P & W & B
  R --> L & T
  T --> S & M
  M --> W & B
  L --> V
  P --> V & F
  W --> Y & F
  V --> Y
  S --> Y

  classDef done fill:#5b6270,stroke:#5b6270,color:#fff
  classDef code fill:#2f6fdb,stroke:#2f6fdb,color:#fff
  classDef agent fill:#15805a,stroke:#15805a,color:#fff
  classDef person fill:#a85a14,stroke:#a85a14,color:#fff
  classDef later fill:transparent,stroke:#888,color:#aaa,stroke-dasharray:4 3
  class D,R,T,L done
  class S code
  class P agent
  class M person
  class W,V,Y,F,B later
```

**The elder has said yes, and the Sermon Title Card is approved too:**

```mermaid
flowchart LR
  D["details"]
  R["recording"]
  T["transcript"]
  L["level"]
  S["subtitles"]
  M["summary"]
  P["title-card"]
  W["posts"]
  V["video"]
  Y["youtube"]
  F["facebook"]
  B["website"]

  D --> P & W & B
  R --> L & T
  T --> S & M
  M --> W & B
  L --> V
  P --> V & F
  W --> Y & F
  V --> Y
  S --> Y

  classDef done fill:#5b6270,stroke:#5b6270,color:#fff
  classDef code fill:#2f6fdb,stroke:#2f6fdb,color:#fff
  classDef agent fill:#15805a,stroke:#15805a,color:#fff
  classDef later fill:transparent,stroke:#888,color:#aaa,stroke-dasharray:4 3
  class D,R,T,L,S,M,P done
  class V,B code
  class W agent
  class Y,F later
```

## Who does what

**ChurchKit is the program.** It knows what each step needs, who has to say yes to what, and what has already gone out. It never guesses, and it does the same thing the same way every week.

**The agent drives.** It starts a flow, sees what needs it now, and does its part: it writes a summary, designs a Sermon Title Card, uses a website, or carries a message to someone. Each of those is one small piece of work with exact instructions. It decides what it does first, and it's responsible for the flow until it's done. A person can drive one, too.

**The agent also looks at what was made,** and says so if something seems wrong. It can put a flow [on hold](flows.md#when-a-flow-is-on-hold), with the reason, and so can a person. Nothing of that flow goes out until it's let go.

**People decide.** They give the title, approve the Sermon Title Card, or say what's wrong with it. The agent never says yes for them.

**A helper** is an AI that ChurchKit starts in the background for one agent task: a new session of the agent itself, or another AI, like a model's API. It's optional, and [it does what a flow gives it](agent-tasks.md#who-does-it-the-agent-or-a-helper). What it can't do goes back to the agent.

### How the agent drives a flow

| Command | What it does |
| --- | --- |
| `churchkit flow start sunday --record sermon/today` | Starts a flow. The answer has the id of this run, like `7c31` |
| `churchkit flow status 7c31` | Says where it stands, and what needs the agent now |
| `churchkit flow do 7c31 --step title-card` | Opens what the agent has to do for a step |
| `churchkit task finished 4f2a` | Hands in the agent task with that code |
| `churchkit message sent 5e1c` | Says that the agent has sent a message to someone |
| `churchkit message answered 5e1c` | Hands in what that person answered |
| `churchkit flow wait 7c31` | Answers as soon as there's something for the agent |

Each of them answers with [where the flow stands now](running.md#what-a-command-answers), and with the exact command for everything that can be done. Steps that are code run [in the background](running.md), side by side where they can, while the agent does its part or waits. If the computer restarts, the next command picks up where it stopped.

## What's kept

- **[Records](data.md)** say what's true now. Each field remembers who or what made it, from what, and who said yes to it.
- **[The log](log.md)** says how it got that way. Nothing in it is ever changed, unless something has to go away for good, or a key or a password got in.
- **[The outbox](outbox.md)** has everything that's on its way out. If YouTube is down for three weeks, the videos wait there, and everything else goes on.
- **[People](people.md)** are records too: their roles, what they may do, and how they're reached.

All of it is in the church's own private repository, so another computer or another agent can go on from there.

## What is always true

1. **ChurchKit knows what can be done now, and the agent decides what it does first.** Nobody has to work out the order.
2. **Nothing goes out while something in it is waiting for someone's yes,** whether a flow sends it or someone asks for it in a chat. And nothing of a flow goes out while it's on hold. [One list](outbox.md#before-anything-is-sent) says everything that's looked at before.
3. **Every tool has a contract,** and code checks what goes in and what comes out.
4. **A yes covers what that person saw,** and nothing else.
5. **What a person gave is never replaced** by a tool or an AI.
6. **What's broken only stops what depends on it.** Someone hears about it, with what to do.
7. **Nothing goes out twice without a yes to that.** ChurchKit looks first. If it can't tell whether something went out, the agent says what it doesn't know, and a person picks: post it again, or leave it.
8. **It's all written down:** who gave it, who said yes to it, and what sent it.
9. **No AI speaks for the church.** [It never writes a sermon, a prayer or a word of counsel, and it never settles a question of doctrine.](safe.md)

## How to read The Design

These pages say how ChurchKit works, in every detail. The code is checked against them, and where the two don't agree, one of them is changed. They're for the people who build ChurchKit, and not a guide for churches.

**Not everything on them is decided.** So each page says what is:

| You see | It means |
| --- | --- |
| **Decided on this page,** and a list | The maintainer has decided these. Everything else on that page is a proposal: it's what seemed to follow. It comes to the maintainer before it's built |
| **They can still be turned down,** and a list | These follow from what was decided, or rest on a line that the maintainer was shown and didn't name. They're built like this unless the maintainer says no |
| **Open:** and a question | It has to be settled before it's built. What's written there is the proposal |
| **Carried over** | It comes from how ChurchKit works today, and nobody has gone over it for this design. What a decision has changed is in it already, so it's no proof of how the program works now. Where a page knows what was changed, it says so |
| **In development** | It isn't the core. It's gone over when its turn comes, and until then, it says what it's for. It comes from how it is today, with the same changes in it |
| **Proposed** or **Partly decided** | The same, for one file or one list under "Every detail" |

What a person says in The Design is an example. It's never a command, and no code looks for those words. The agent works out what the person means, and asks if it isn't clear. A rule covers what it says and nothing more: don't build a bigger one from it.

[Open questions](open-questions.md) has all of them in one place, and says which ones have to be talked over. [The words](words.md) says what each word means.
