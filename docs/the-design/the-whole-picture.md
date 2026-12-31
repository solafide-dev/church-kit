# The whole picture

ChurchKit is a toolkit that an AI agent uses to do the work that a church repeats every week. The agent drives. ChurchKit does everything that's code, and keeps track of the rest. People decide what goes out.

This page shows how the parts fit together. Every other page explains one of them.

**Decided on this page:** what each word in the table means, except for "part". Who does what, and that the agent drives. And the nine things that are always true. [The last part](#how-to-read-the-design) says what that means for the other pages.

## The parts, from the outside in

```mermaid
flowchart TB
  subgraph flow["<b>Flow</b>: what a church wants done, like Sunday's sermon"]
    direction TB
    subgraph step["<b>Step</b>: one line of it, called picture"]
      direction TB
      subgraph tool["<b>Tool</b>: what gets done, and who does it. churchkit.make-picture"]
        direction TB
        p1["<b>Part</b>: design the picture<br>an <b>agent task</b>"]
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

| Word | What it is | More |
| --- | --- | --- |
| **Record** | One sermon, one service, one song, one clip or one person. Its **fields** are things like the title or the picture | [What ChurchKit keeps](data.md) |
| **Flow** | What a church wants done with one kind of record, as a list of steps | [Flows](flows.md) |
| **Step** | One line of a flow: a tool, its settings, what this church wants to wait for, and who has to say yes | [Flows](flows.md#what-a-flow-looks-like) |
| **Tool** | Does one thing, like transcribing. Its name stands for a contract: what goes in, and what comes out | [Tools and providers](tools.md) |
| **Provider** | Whoever does the work of a tool: Whisper, YouTube by browser, or ChurchKit itself | [Tools and providers](tools.md#what-makes-something-a-provider) |
| **Configured provider** | One that this church has set up, with an id like `main-channel` | [Tools and providers](tools.md#a-configured-provider) |
| **Part** | One thing that happens inside a tool. Code does it, or an AI, or a person | [Tools and providers](tools.md#inside-a-tool) |
| **Agent task** | A part that an AI does: one small piece of work, with exact instructions and an answer to fill in | [When a tool needs an AI](agent-tasks.md) |

## From the start to the finish

Someone asks the agent for something, or it's time for something on its schedule. The agent starts the flow and stays with it. The same few things happen over and over until every step is done.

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

**A step runs when the data it needs is there.** Nobody writes down the order. The video needs a recording and a picture, so it's made as soon as both are there, no matter who made them. A step doesn't hold up the ones that don't need it.

Here is a Sunday at two moments. Someone gave the title and the passage earlier in the week. Gray is done. Blue can run, and code does it. Green can run, and the agent does it. Orange waits for a person. A dashed box can't run yet.

**The summary is written, and an elder is looking at it:**

```mermaid
flowchart LR
  T["transcript"]
  L["level"]
  S["subtitles"]
  M["summary"]
  P["picture"]
  W["posts"]
  V["video"]
  Y["youtube"]
  F["facebook"]
  B["website"]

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
  class T,L done
  class S code
  class P agent
  class M person
  class W,V,Y,F,B later
```

**The elder has said yes, and the picture is approved too:**

```mermaid
flowchart LR
  T["transcript"]
  L["level"]
  S["subtitles"]
  M["summary"]
  P["picture"]
  W["posts"]
  V["video"]
  Y["youtube"]
  F["facebook"]
  B["website"]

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
  class T,L,S,M,P done
  class V,B code
  class W agent
  class Y,F later
```

## Who does what

**ChurchKit is the program.** It knows what each step needs, who has to say yes to what, and what has already gone out. It never guesses, and it does the same thing the same way every week.

**The agent drives.** It starts a flow, sees what can be done now, and does its part: it writes a summary, designs a picture, uses a website, or carries a message to someone. Each of those is one small piece of work with exact instructions. It decides what it does first, and it stays with the flow until it's over. A person can drive one, too.

**People decide.** They give the title, approve the picture, or say what's wrong with it. The agent never says yes for them.

**A helper** is an AI that ChurchKit starts in the background for one agent task: a new session of the agent itself, or another AI, like a model's API. It's optional, and [it never talks to people](agent-tasks.md#who-does-it-the-agent-or-a-helper).

### How the agent drives a flow

| Command | What it does |
| --- | --- |
| `churchkit flow start sunday --record sermon/today` | Starts a flow. The answer has the id of this run, like `7c31` |
| `churchkit flow status 7c31` | Says where it stands, and what can be done now |
| `churchkit flow do 7c31 --step picture` | Opens what the agent has to do for a step |
| `churchkit task finished 4f2a` | Hands in the agent task with that code |
| `churchkit message sent 5e1c` | Says that the agent has sent a message to someone |
| `churchkit message answered 5e1c` | Hands in what that person answered |
| `churchkit flow wait 7c31` | Answers as soon as there's something for the agent |

Each of them answers with [where the flow stands now](running.md#what-a-command-answers), and with the exact command for everything that can be done. Steps that are code run [in the background](running.md), one after another, while the agent does its part or waits. If the computer restarts, the next command picks up where it stopped.

## What's kept

- **[Records](data.md)** say what's true now. Each field remembers who or what made it, from what, and who said yes to it.
- **[The log](log.md)** says how it got that way. Nothing in it is ever changed.
- **[The outbox](outbox.md)** has everything that's on its way out. If YouTube is down for three weeks, the videos wait there, and everything else goes on.
- **[People](people.md)** are records too: their roles, what they may do, and how they're reached.

All of it is in the church's own private repository, so another computer or another agent can go on from there.

## What is always true

1. **ChurchKit knows what can be done now, and the agent decides what it does first.** Nobody has to work out the order.
2. **Nothing goes out while something in it is waiting for someone's yes,** whether a flow sends it or someone asks for it in a chat.
3. **Every tool has a contract,** and code checks what goes in and what comes out.
4. **A yes covers what that person saw,** and nothing else.
5. **What a person gave is never replaced** by a tool or an AI.
6. **What's broken only stops what depends on it.** Someone hears about it, with what to do.
7. **Nothing is sent twice on a guess.** ChurchKit looks first.
8. **It's all written down:** who gave it, who said yes to it, and what sent it.
9. **No AI speaks for the church.** [It never writes a sermon, a prayer or a word of counsel, and it never settles a question of doctrine.](safe.md)

## How to read The Design

These pages say how ChurchKit works, in every detail. The code is checked against them, and where the two don't agree, one of them is changed. They're for the people who build ChurchKit, and not a guide for churches.

**Not everything on them is decided.** So each page says what is:

| You see | It means |
| --- | --- |
| **Decided on this page,** and a list | The maintainer has decided these. Everything else on that page is a proposal: it's what seemed to follow. ChurchKit is built that way, and the maintainer can still change any of it |
| **Open:** and a question | It has to be settled before it's built. What's written there is the proposal |
| **Carried over** | It's how ChurchKit works today. Nobody has gone over it for this design |
| **Proposed** or **Partly decided** | The same, for one file or one list under "Every detail" |

[Open questions](open-questions.md) has all of them in one place, and says which ones have to be talked over. [The words](words.md) says what each word means.
