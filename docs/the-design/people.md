# People

ChurchKit asks people for a yes, for something that's missing, or for a decision. To do that, it has to know who's who at the church, what each person is there, and how to reach them.

**Decided on this page:**

- People and how they're reached are kept in the church's private repository. Nothing about a person goes on the website, into a public repository or into a report.
- Whoever ChurchKit has to contact has to be saved in it, by default in the private repository. It sends no mailing lists.
- Who approves something goes by title. A church says who it is, step by step.
- A flow says `title.elder`, `role.preacher` or `person.john-carter`.
- If nobody answers, a church can say what happens then. One of the choices is a person who goes and asks.
- The owner in the agent's chat can approve everything, unless the church says otherwise.
- Each way to reach someone says what it can do: send, read replies, or both. One that only sends isn't used for a question.

Everything else here is [a proposal](the-whole-picture.md#how-to-read-the-design). Most of it is how ChurchKit works today, and nobody has gone over it for this design.

> **Open:** [What does ChurchKit know about a person, and how does it know that they can be reached?](open-questions.md#person-known)

## A person

Each person has a record, like `data/people/john-carter.json`:

```json as=person
{
  "id": "john-carter",
  "type": "person",
  "name": "John Carter",
  "also_called": ["Pastor John"],
  "titles": ["pastor"],
  "reach": [
    { "by": "muse-network", "at": "John Carter", "answered": "2026-01-14T16:02:11Z" },
    { "by": "gmail", "at": "john@example.org" }
  ]
}
```

- **Only the name has to be there.** Someone without a title is a person too.
- **The id is made from the name, and it never changes.** It's in flows and in the log. If John Carter leaves, no one else ever gets that id. A second John Carter is `john-carter-2`. If no letter of a name is left, like in Korean, it's `person-1`.
- **`titles`** says what they are at the church, whatever day it is.
- **`reach`** says how to reach them, the best way first.
- **Nothing else is kept:** no birthday, no home address.

[Every field](records.md#person) is in the details.

**Whoever ChurchKit has to contact has to be saved here.** That's a requirement: it doesn't write to anyone that it doesn't have as a person. They're kept in the church's private repository, so that nobody is lost if a computer breaks. A church that doesn't want that can write `kept: computer` in `config/people.yaml`. Then they're only on the computer that sends, in `private/`, and backing that up is the church's own job. ChurchKit says so once.

**A church can have a list of its whole congregation somewhere else.** ChurchKit doesn't need it, because it only contacts people who do something in its flows. If someone from that list has to be asked, `churchkit people find "lee"` looks them up there and keeps nothing, and `churchkit people add` saves that one person. `look_up_in` in `config/people.yaml` names the list: a file, or a provider that has the tool `list-people`. `churchkit people import` brings in several at once.

**ChurchKit sends no mailing lists.** A reminder to those who serve on Sunday is something else: each of them is saved here, and does something that day.

## Titles

A title is what someone **is**, on every day of the week: admin, elder, pastor, office. Each church makes its own list in `config/people.yaml`:

```yaml as=people-settings
titles:
  admin:
    called: Admin
  elder:
    called: Elder
  pastor:
    called: Pastor
    counts_as: [elder]
```

- **ChurchKit only knows one title by itself: `admin`.** Admins decide about how ChurchKit is set up. All the others mean what the church wants them to.
- **One title can count as another.** With `counts_as: [elder]`, a pastor is asked whenever an elder is. If elders count as deacons, a pastor does too. It doesn't go the other way around.
- **Everyone who had the title when a question was asked** can answer it. Someone who becomes an elder later is asked the next time.

> **Open:** [Is there a list of titles, or can any word be one?](open-questions.md#titles-list)

## Roles

A role is what someone **does** on one day: preaching, running the slides, reading. It's kept with the day, and never with the person.

| The role | Where ChurchKit looks |
| --- | --- |
| `role.preacher` | On a sermon, it's `sermon.speaker`. On a clip, it's the speaker of its sermon. On a service, it's whoever leads the sermon |
| Any other, like `role.slides` | `service.serving` of that day |
| `role.everyone` | Everyone in `service.serving` of that day, once each, even if they do two things |

A role is written like in the order of service, in small letters with hyphens: "Slide operator" is `role.slide-operator`. There's no list of roles, so ChurchKit can't know that `role.slids` is a mistake. If nobody has had that role in the last eight weeks, it points that out when the flow is checked.

For a flow that isn't about one day, it's the next day that has a service. If a day has two services, it's everyone who has that role in either one.

A record says "Pastor John", and ChurchKit has to find out who that is. It compares the name with each person's `name` and `also_called`, with or without a title in front. Exactly one person has to fit. If nobody does, like with a guest preacher, or if two do, then nobody is asked for that role. ChurchKit goes on to whoever is next.

A message that isn't a question, like a reminder, has nobody next. There, each name counts by itself. If two people do the slides and one of the names fits nobody, the other one gets the message, and an admin hears who couldn't be reached. Only if nobody could be is the step failed.

> **Open:** [Is the speaker a name or a person?](open-questions.md#speaker-person)

## Reaching someone

`reach` is a list. Each line names a configured provider that can send messages, and the person's address or name there.

- **The first way is used first.** The next one is used if the first one can't be sent, or if nobody answered and the rule says to try another way.
- **With `every_way`, all of them are used at the same time.** It's still one question. When it's settled, the other ways are told.
- **A way that can't bring an answer back isn't used for questions.** A mail server that only sends is fine for a reminder.
- **Each message goes to one person.** If five people serve on Sunday, that's five messages with five names in them, and one that can't be sent doesn't hold up the others.

**An address is only in the person's record,** and in what was agreed about them. It isn't in a flow, a setting, the log or the outbox. When something is sent, ChurchKit looks it up at that moment. If the agent sends it, the address is in [its task](agent-tasks.md#the-folder) for as long as that's open.

### The first hello

A wrong address would only be noticed three days later, when nobody has answered. So when someone new is added, or their address changes, ChurchKit sends a short hello by each way, and asks for a word back. When they answer, that way has `answered`. Until then, `churchkit people` says that it hasn't been tried.

**Only people who will be asked for something get a hello:** those with a title, and those that a flow or a setting names. A list of the whole congregation that was brought in gets none.

A hello isn't a question, so the answer isn't a yes to anything. A question can go out that way before it has been tried.

### An inbox that several people read

Anyone who reads `office@example.org` can answer as whoever is saved with it. ChurchKit notices such an address by its name: office, info, church, contact, hello, admin, mail, team, staff or secretary. It says so once, and the church decides. If two people have the same address, their answers count as one.

## The owner and the admins

**The owner** is the person who writes to the agent in its own chat. It's the one place where ChurchKit doesn't need an address to know who's talking. Exactly one person is the owner. If someone else takes over, an admin says yes to it.

If several people share that chat, each of them counts as the owner, and the log can't tell them apart. ChurchKit says so once, at setup.

**An admin** says yes to changes in how ChurchKit works, and hears when something breaks. The person who sets ChurchKit up is the owner and the first admin. A church can have several, and should have two.

- **There's always at least one.** The last admin who can be reached can't be taken off.
- **If the only admin is gone,** the agent makes someone else an admin with `churchkit people admin NAME --instead-of WHO --why "…"`. It doesn't need a yes, because nobody is left to give one. It's written in the log, everyone with a title is told, and the one who's gone loses the title. If there's another admin, ChurchKit refuses, and that one is asked.

> **Open:** [What if a church has no admin, or the only one is gone?](open-questions.md#no-admin)

## Who may do what

Some things take someone's yes, even though they aren't a step of a flow. The church says whose in `config/who-may.yaml`:

```yaml as=who-may
change_flows: [title.admin]
correct: [title.elder, title.office]
requests:
  change the wording on the website:
    who: [title.elder]
    then: propose
```

| Line | What it's about | If it's left out |
| --- | --- | --- |
| `change_flows` | A new or changed flow | An admin |
| `change_settings` | Settings, providers, anything in `custom/`, and a new version of ChurchKit | An admin |
| `change_people` | A new person, a title, how someone is reached, or taking someone off | An admin |
| `change_this` | This file | An admin |
| `approve_look` | The church's look | An admin |
| `override` | Deciding when someone said no, or when nobody can answer | An admin |
| `correct` | Giving or correcting something for a sermon, a service or a song, like a recording that someone emails. What's published is corrected with it | The owner, and everyone who has a title |
| `requests` | Things that people can ask the agent for | Only the owner |

A role can't be in this file, because nothing here is about one day.

> **Open:** [What takes a yes besides the steps of a flow?](open-questions.md#who-may)

### How a change waits for its yes

A flow, a setting, a person or something in `custom/` can be changed at any time, by the agent or by hand. The change doesn't count until someone who may has said yes. Until then, everything goes on the way it was.

```mermaid
flowchart TD
  change["Someone changes the file"]
  see["ChurchKit compares it with<br>what was agreed"]
  show["It shows each difference<br>in plain words"]
  yes{"What do they say?"}
  counts(["It counts from now on"])
  back(["The file goes back<br>to what it was"])

  change --> see
  see --> show
  show --> yes
  yes -->|yes| counts
  yes -->|no| back
```

- **What was agreed is kept** in `data/agreed/`, whole, for each flow, each settings file, each person and everything in `custom/`. That's what ChurchKit goes by. If someone corrects the church's own tool, the version from before runs until there's a yes. The agent can try the new one with `churchkit use`, as long as it doesn't send.
- **The change is saved to the repository like everything else.** It just doesn't count yet, on any computer.
- **If an admin asked for the change,** they see the difference once, and say whether it's right. That's the yes, and nobody else is asked.
- **The yes is for what they were shown.** If the file is changed again before they answer, they're asked again.
- **Of a person, everything counts that says who they are:** the name, other names, titles, `owner`, and every way to reach them. Whoever can change an elder's address could otherwise say yes as that elder. A person can also change their own address, by a way that already worked. Until the yes, the old address is used.
- **Comments and the order of lines aren't changes.**

**This isn't a wall.** Whoever can write to the church's repository, or runs the agent, can get around it. ChurchKit makes a change visible and stops. Who has access at GitHub is up to the church.

> **Open:** [What happens to a change that nobody has said yes to?](open-questions.md#changes-waiting)

## What people can ask the agent for

Anyone can write to the agent's mailbox. That doesn't mean that the agent does what they say.

- **The owner can ask for anything.**
- **Someone else can ask for what the church allowed them,** under `requests`. With `then: propose`, the agent prepares it and asks the owner. With `then: do`, it does it and tells the owner.
- **For everything else,** the agent does nothing, and tells an admin what was asked and by whom.
- **Whatever is allowed is still confirmed first.** [Nothing is done](approvals.md#what-comes-in-without-being-asked) before the person has seen what would change.
- **What nobody can ask for by a message, whatever a rule says:** changing who may ask, sending something private, spending money, or deleting anything. That's for the owner, in the chat.

A sender can be faked. So a request counts only if it comes from an address that's saved for that person. The agent asks ChurchKit with `churchkit may`, and what someone asked for gets a line in the log, whatever became of it.

**Some agents have a list of their own.** Whoever is on Muse's list of verified senders can order anything that the owner can, whatever this file says. The church hears that at setup.

ChurchKit's own check of the mailbox reads two things: replies to its own messages, and what comes from the address of someone it knows. If a stranger sends a recording, an admin hears that one came. Everything else is left where it is, and nothing of it is kept.

> **Open:** [Who can ask the agent for what?](open-questions.md#requests)

## When someone leaves

`churchkit people remove` takes someone off. Their record is deleted. What they said yes to stays, under their name, and their id stays taken.

If a question to them is open, they don't have to answer anymore, and the next one is asked. If a flow names them or their title and nobody else has it, ChurchKit says so right away, and not on Sunday.

## Seeing who's who

`churchkit people` shows everyone with their titles and how they're reached, without the addresses. `churchkit people --asked` shows who's asked what, for all flows and all changes:

```text
Before the picture of a sermon is used, one of these says yes:
  John Carter (pastor, counts as elder), Ruth Hale (elder)
  If nobody answers in 1 day: Ada Vale (admin)

Nobody is asked about:
  sunday, summary
  clips, posts
```
