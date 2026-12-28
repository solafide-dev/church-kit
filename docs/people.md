# People

> "Any of the elders can approve it. Ask whichever one you can reach."

ChurchKit can keep track of who's who at your church: your elders, your deacons, the office staff, the volunteers. It knows the best way to reach each
one, and what each one is allowed to decide. Then your agent knows who to ask, and what to do when nobody answers.

## What to say to your agent

> Before you post anything, check with our elders. Any one of them can approve it. John likes email. Paul uses the chat.

> Ask John by email and in the chat at the same time. Whichever he answers first is fine.

> If nobody answers by the next day, let me know.

> Any change to our statement of faith needs a yes from every elder.

> Anyone in the office can fix a sermon title. Only I can change how things are set up.

**What happens then.** Your agent asks each person what they think, in the way they like to be asked. It keeps their answer in their own words. **One clear no stops
it,** even if someone else said yes, until you've worked it out. If nobody answers, that never counts as a yes.

**You don't have to do any of this.** If one person approves everything at your church, your agent just asks that person.

**Is it private?** Names and email addresses stay in your church's private files. They never go on the website or in the bulletin.

**It isn't a mailing list.** You can keep your whole church directory here, but ChurchKit won't email everyone in it.

---

The rest of this page is for your agent, or for you at a command line.

A church that writes down nobody needs none of what follows. Its pauses go on as they are: somebody says
yes, and `uv run kit pass SERMON STEP --by "the pastor"` records it.

Three words, each for one thing:

| Word | What it is | Where it is kept |
| --- | --- | --- |
| **Person** | Somebody, with a name. A member of the congregation with no title is a person too. | `data/people/` |
| **Title** | What somebody *is* in the church: elder, deacon, admin. Whatever words the church uses, and as many for one person as are true. | With the person. |
| **Role** | What somebody *does on one day*: preacher, media, music. | With that day: a sermon's speaker, and who serves in its order of service. |

## Writing somebody down

The first person is the church's **admin**, whoever answers for the agent and its flows. Everything
the church has set up so far counts as it stands. Ask them under what name they want to stand: it is written beside each yes they give, in the church's repository.

```sh
uv run kit people add "Ada Vale" --title admin --reach chat
uv run kit people add "John Carter" --title elder --reach "muse-network=John Carter" --email john@example.org
uv run kit people add "Tom Hale" --email tom@example.org --also "Pastor Tom"
uv run kit people
uv run kit agree
```

- **By all their ways at once.** Most people answer sooner when they can use whichever they like. `--at-once` has somebody asked by every way that is written down for them, at the same time:

  ```sh
  uv run kit people change john-carter --at-once        # and back: --one-by-one
  ```

  It is one question, and one answer: whichever way it comes by, it counts once, a no as well as a yes. The agent then says so by the other ways, shortly, so that nobody answers an old question later. When one way cannot be sent by, the others count, and it is said. Without this, one way is
  tried after the other. It changes no title and no address, so it counts as soon as it is written.
- **Ways** are written in the order to try them, or to be used together. Each is a provider that can ask somebody:
  [the agent's chat](providers/chat.md), [email](providers/email.md),
  [Muse Network](providers/muse-network.md), or [one of the church's own](custom.md#a-provider).
- **`--also`** is another name the church writes them by, so that "Pastor Tom" as a sermon's speaker is
  known to be Tom Hale. A title they have may stand in front of their name without it.
- **After the first, each counts once an admin has said yes** to what was written: that is the last
  command ([below](#a-change-takes-a-word)). One yes does for all of them.

`uv run kit people change WHO` changes somebody (`--title`, `--no-title`, `--email`, `--reach`, `--no-reach`, `--at-once`, `--one-by-one`, `--also`,
`--name`), `uv run kit people show WHO` prints them with their addresses, and `uv run kit people remove WHO` takes them off. What
somebody said yes to stays as it was, by their name. Somebody else of the same name is somebody else.

**A title that counts as another** is a line in `config/who-may.toml`:

```toml
[counts_as]
pastor = "elder"
```

**A role** is never written with the person. `preacher` is the sermon's `speaker`. Any other is the `role` in `serving`
of that day's [order of service](orders-of-service.md), as the church words it there. An order of service may hold
nothing else than its date, its name and who serves. In a flow for the church as a whole, it is
the next service to come.

## Whom a step asks

A pause says it with `who`:

```toml
[steps.approve]
pause = "The card and the posts are right."
after = ["card"]
who = { title = "elder" }
```

One yes from any elder passes it. The few lines for other wishes:

| What the church wants | The lines |
| --- | --- |
| Any elder, or an admin | `who = { title = ["elder", "admin"] }` |
| One person by name | `who = { person = "John Carter" }` |
| Whoever preaches that day | `who = { role = "preacher" }` |
| Two elders | `who = { title = "elder" }` and `yes = 2` |
| Every elder | `who = { title = "elder" }` and `yes = "all"` |
| An elder *and* an admin | `who = [{ title = "elder" }, { title = "admin" }]` and `yes = "each"` |
| One after the other, each with a day to answer | `in_turn = "1 day"` (or `true`: the next is asked when the one before has answered) |

- **Different people.** Somebody who is an elder and an admin does not sign twice.
- **"All" is counted when the question is put.** An elder added since is asked the next time.
- **The step's own `who` decides,** also for somebody whose title is nowhere else named for approving, such as
  a guest who preaches.

**For every flow at once,** write it in the church's table, and leave `who` out of the steps:

```toml
# config/who-may.toml
approve = { title = "elder" }
```

Two titles stand in one line, `approve = { title = ["elder", "admin"] }`: any of them will do. It takes `yes`,
`in_turn` and `no_answer` as well: `approve = { title = "elder", yes = 2 }`.
Until a church writes this line, a pause that names nobody is passed as it always was. **From then on it holds for every pause that names nobody,** also for one that asks for no yes and is only there for the agent to look something up. Go
through the flows as you write it, and give such a pause the line below.

### What the agent checks itself

Some pauses wait for a fact and not for a yes: "Is the sermon out yet?", before its clips go up. Such a pause says so:

```toml
[steps.approve]
pause = "The clip and its words are right."
who = { title = "elder" }

[steps.sermon-out]
pause = "The whole sermon can be watched on the church's channel."
after = ["approve"]
who = "agent"
```

The agent looks, and passes it itself, with what it saw: `uv run kit pass CLIP sermon-out --by "the agent" --note "..."`. The flow's page says of it: *the agent checks this itself*. It is never what is meant when `who` is left out, and
**it stands only after a pause at which a person said yes.** A flow in which none comes before it has a problem, and does nothing until that is mended: the agent never gives the yes to what goes out. Once the church has an admin, writing this line is a change to a flow and takes
[a word](#a-change-takes-a-word), as any does.

### When nobody answers

```toml
[steps.details]
pause = "The preacher has said that the title and the passage are right."
after = ["card"]
who = { role = "preacher" }
no_answer = [
  { after = "3 hours", who = { role = "media" }, to = "find out" },
  { after = "1 day", who = { title = "elder" } },
]
```

Each line comes that long after the last question of the one before. `way = "next"` in place of `who` asks the
same people again, by their next way. Somebody who is asked by all of them at once has none left, and the line after it comes at once. The time runs from the last question that was sent.

- **`to = "find out"`** sends somebody to go and ask. What they bring is an answer, and no yes. Left out,
  those who are asked may say yes themselves.
- **A title or a role that nobody has that day** goes on to the next line at once.
- **When all are through** and nobody has answered, the kit has an admin told, once, and the step
  waits. Where nothing is said of `no_answer`, that is three days after the last was asked. Silence is never a yes.

### What is missing

A flow's `ask` lists what a person is asked for. `[missing]`, above the first step, says who that is:

```toml
ask = ["title", "passage"]

[missing]
who = { role = "preacher" }
no_answer = [{ after = "3 hours", who = { role = "media" } }]
```

`uv run kit ask --missing SERMON` then says whom, and where they are reached. The same line in `config/who-may.toml`
(`missing = ...`) holds for every flow that does not say. An answer is kept with
`uv run kit answer SERMON --missing found ...`. Nobody else is then asked while what they gave is still to be put in
(`uv run kit set`).

### All the elders, for something that is no sermon

A sentence of the church's own in the table takes the same keys:

```toml
# config/who-may.toml
"change what the church believes" = { title = "elder", yes = "all" }
```

```sh
uv run kit run "change what the church believes" --about "The statement of faith gets this line: ..."
uv run kit next
```

`yes` is what makes it a question that is put to people: `yes = 1` means that one is enough. A line without it says only who may ask the agent for that.

It is asked, answered and kept as a pause is. What stands after `--about` is what is put to each of them, whole, and
their yes is to that and to nothing else. Every one that had an answer is kept, and `uv run kit show change-what-the-church-believes` prints
what was put to them and what each said. Put the same words to them again later, and a no that nobody took back still stands.

A no, or a silence of three days, may be settled by an admin, here as at any pause ([below](#who-may-do-what)). So "all the elders" is all of them only
as long as no admin settles it. A church that means the elders and nobody else writes both lines:

```toml
# config/who-may.toml
"change what the church believes" = { title = "elder", yes = "all" }
settle = { title = "elder" }
```

`settle` holds for every pause. Where more is to be done than ask, write
[a flow for the church as a whole](flows.md#a-flow-that-runs-for-the-church-as-a-whole). Such a flow may begin with its pause.

## Asking, and what came back

`uv run kit next` says whom to ask now, by which ways, who was asked and what they said:

```
2027-01-03-saved-by-grace  (flow: sunday)
  ready   approve: a pause for a person. The card and the posts are right.
            one yes is enough, from any elder.
            Ask now, all at once:
              John Carter (elder): by muse-network, then email
              Paul Reed (elder): by email
            how: uv run kit ask --at 2027-01-03-saved-by-grace approve
```

The kit sends nothing. The agent asks, and writes down what happened:

```sh
uv run kit ask --at latest approve        # the whole question, ready to send; whom to ask, where, and how
uv run kit asked latest approve --of john-carter --way email         # once for each way; --failed "why" where it could not be sent
uv run kit answer latest approve yes --by john-carter --way email --words "Ship it"
```

An answer is `yes`, `no`, `unclear` or `found`. When somebody was asked by several ways, `kit answer` says by which of them to tell them that it is settled. The first that are enough pass the step, and the kit
names whoever was asked too, so that they can be told.

- **Their own words.** The agent asks what somebody says to it, and not for "a yes". A yes to opening a file is no
  yes to what is in it. The words are kept with the sermon, with who, when and by which way.
- **One message with all of it.** `uv run kit ask --at` writes the question as one text, the same for every way: who asks and for which church, why they are asked, the title, the whole words of each post, the places, the day, what follows from a yes, and how to answer; and beside
  it the files to attach, with their size. The agent sends it as it stands.
- **A question that goes to somebody elsewhere stands by itself.** They, and whatever carries it to them, know nothing of what was said in your chat. It says who asks, and for which church; why; the thing itself, and not a link to go and find; and what follows from a
  yes and from a no.
- **A yes with a change in it** ("yes, but make the title larger") is written down as `unclear`. The change is made, what is there then is shown, and it is asked again.
- **By a way that is theirs.** An answer counts from the address, or the connection, that is written down for
  that person. The agent has to look: the kit cannot see where a message came from.
- **An address or a phone number** in their words is left out by the agent, since the words are kept: `[left out]` stands in its place. The
  kit refuses words with an email address in them, or a phone number that begins with `+` or has ten digits as in America. Other
  numbers it cannot tell from a verse, a time or a sum, so the agent looks for them itself.
- **What somebody said plainly stands** until they plainly say the other. "Let me think" takes back neither a no nor a yes.
- **To what was there.** When something changes after the question was put, it is put afresh, and what was
  said of the old one counts no more ([Flows](flows.md#pauses)).

**One clear no holds the step,** also where one yes would do. It goes on when whoever said no says yes after all, when
what was asked about is changed and asked afresh, or when somebody who may settles it: `uv run kit answer SERMON STEP settled ...`.
Changed back, the no is there again. A pause is settled only when a no holds it, or when the kit says that nobody can answer or
nobody did, and never while those who are asked still can.
A no that comes after enough had said yes holds what has not gone out yet. For what is out, the kit
says where it is and to whom to go. It takes nothing down.

**Taking a sermon or a clip off a flow is no answer.** Once the church has an admin, one that is taken off (`uv run kit leave`) while a pause still held
something back stays off the website and is posted nowhere, whatever flow it is put on next, until there is a yes. Or somebody who may settle it lets it
out. Ask them first, and write down what they say: `uv run kit set SERMON public true --by WHO --way WAY --words "what they said"`. `uv run kit show` says of a sermon and of a clip that it is held.

**Nor is another flow beside it a way round.** As long as one flow waits for an answer before it posts to a place, a second flow that posts there and asks nobody waits too.

## Who may do what

One table for the whole church, by title:

```toml
# config/who-may.toml
approve         = { title = "elder" }
approve_design  = { title = "elder" }
correct         = { title = ["elder", "office"] }
change_flows    = { title = "admin" }
"change the wording on the website" = { title = "elder", then = "propose" }

[counts_as]
pastor = "elder"
```

| Line | Who may | Left out |
| --- | --- | --- |
| `approve` | Say yes at a pause that names nobody itself: every one of them, but for [what the agent checks itself](#what-the-agent-checks-itself). | As before: nobody is named. |
| `correct` | Give `uv run kit set` and `uv run kit unset` their word, with `--by`. | As before: nobody's name is asked. |
| `approve_design` | Say yes to [a design](design-language.md). | An admin. |
| `settle` | Settle a pause that a no holds, or that nobody can answer or did; and have a sermon shown that still waits for an answer (`uv run kit set SERMON public true --by WHO --way WAY --words "..."`, once they were asked). | An admin. |
| `change_flows` | Change a flow. | An admin. |
| `change_settings` | Change `config/`, the church's own prompts in it among them, and `church.toml`. | An admin. |
| `change_people` | Change titles, and how people are reached. | An admin. |
| `change_this` | Change this table. | An admin. |
| A sentence in quotes | Ask the agent for that, or, with `yes`, say yes to it together ([above](#all-the-elders-for-something-that-is-no-sermon)). `then` is `"propose"` (the owner says yes first) or `"do"`. | Told to the owner, and not done. |

`uv run kit may "change the wording on the website" --by john-carter --way email` answers for one person, and
`uv run kit requests` prints the church's own lines, with those of [`config/requests.toml`](providers-and-ways-in.md#who-may-ask-the-agent-for-what)
where a church has that.

### A change takes a word

Once the church has an admin, a change to a flow, a setting, somebody's titles or ways, or this
table counts when somebody who may has said yes to it. An agent makes the change it was asked for, and then:

```sh
uv run kit agree
uv run kit agree --by ada-vale --way chat --words "Yes, let the elders approve it"
```

The first says what is different and whose word it takes. The agent puts that to them in plain words. The second takes
their yes, for all of it at once. Until then:

- a flow that was changed does none of its steps, and no new page comes onto the website by it;
- a setting that was changed stops the steps whose tool or provider it belongs to, and nothing else. A check that was
  changed stops what goes out;
- what is new counts for nothing: a title, an address, a person. What was changed or taken away counts as it was. Somebody who was taken off
  is still waited for, and somebody whose address was changed is asked at the one before;
- for their own ways somebody's own word is enough, by a way they had before.

A yes covers what `uv run kit agree` showed, so that is all of it: a text that was changed where it was changed, and something new with what is in it.

A comment or another order of the lines is no change. What is confirmed under `[setup]` is no
setting. What the church made for itself in `custom/`, its files in `resources/` and its look in `design/`, which has [a yes of
its own](design-language.md), are not held by this. An [update](updating.md) of the kit touches none of these files, and `uv run kit migrate` carries over what was agreed to.
Saving the church's work is never stopped by it.

Two people with titles who are reached at one address each count for one yes. `uv run kit check` names them, so that each can be given a way of their own.

What was agreed to is in `data/agreed/`, a file for each thing. Where it is gone, the kit stops and says to put back the last that was saved. Where two
machines were given different words about the same thing, `uv run kit pull` names the file: keep either one, and run `uv run kit agree` again.

**There is always one admin.** The last cannot be taken off. One who has gone and cannot be asked is
replaced with `uv run kit people admin NAME --instead-of WHO --why "..."`. That takes nobody's word, and writes itself into `agent/decisions.md`, where whoever
works there next is shown it.

**This makes a change seen. It is no wall.** The agent, and anybody who can write to the church's repository,
could change these files too. Who can write there is GitHub's own list, and that is the wall.

## Where people are kept

In `data/people/`, in the church's repository, once the kit has seen that it is private. Where
others can read it, nobody is written down, and `uv run kit save` stops if it turns public later.

- **On this machine alone:** `person = "machine"` under `[kept]` in `config/data.toml`, and then `uv run kit migrate`, which moves those
  there are ([Settings](settings.md#where-each-kind-of-thing-is-kept)). They are then written down, changed and asked on that machine only. Another machine
  says which one it is, and writes nobody down.
- **A church that saves somewhere the kit cannot ask,** and knows that nobody else can read it, writes
  `person = "repository"` there.

An address is on no website, in no bulletin, and in no log. A repository keeps its history, also of somebody who was taken off.

**The whole congregation** can be kept there too, or read when it is needed, to find somebody or how to reach them. Nothing here sends a message to everybody on it.

```sh
uv run kit people take-in "C:\Lists\directory.csv"    # writes everybody on it down
uv run kit people everyone "lee"                      # reads it, and keeps nothing
```

The second reads the list named in `config/people.toml`:

```toml
# config/people.toml
from = "work/directory.csv"
```

`from` is a file saved from a sheet as `.csv`, with a column Name (or First name and Last name) and, where there
are any, Title and Email. No other column is read. Or it is [a provider of the church's own](custom.md#a-provider) that offers `people.list`:
a program that hands back rows with those columns. Somebody whose yes is to count is written down here.
