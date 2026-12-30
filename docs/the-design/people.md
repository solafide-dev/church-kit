# People

ChurchKit asks people for a yes, for something that's missing, or for a decision. To do that, it has to know who's who at the church, what each person is there, and how to reach them.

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
- **The id is made from the name, and it never changes.** It's in flows and in the log. If John Carter leaves, no one else ever gets that id. A second John Carter is `john-carter-2`.
- **`titles`** says what they are at the church, whatever day it is.
- **`reach`** says how to reach them, the best way first.
- **Nothing else is kept:** no birthday, no home address.

[Every field](records.md#person) is in the details.

> **Open:** [Where are people kept, and can a church's own list be used?](open-questions.md#people-kept)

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
- **One title can count as another.** With `counts_as: [elder]`, a pastor is asked whenever an elder is. It doesn't go the other way around.
- **Everyone who had the title when a question was asked** can answer it. Someone who becomes an elder later is asked the next time.

> **Open:** [Is there a list of titles, or can any word be one?](open-questions.md#titles-list)

## Roles

A role is what someone **does** on one day: preaching, running the slides, reading. It's kept with the day, and never with the person.

| The role | Where ChurchKit looks |
| --- | --- |
| `role.preacher` | On a sermon, it's `sermon.speaker`. On a clip, it's the speaker of its sermon. On a service, it's whoever leads the sermon |
| Any other, like `role.slides` | `service.serving` of that day |

For a flow that isn't about one day, it's the next day that has a service.

A record says "Pastor John", and ChurchKit has to find out who that is. It compares the name with each person's `name` and `also_called`, with or without a title in front. Exactly one person has to fit. If nobody does, like with a guest preacher, or if two do, then nobody is asked for that role. ChurchKit goes on to whoever is next.

> **Open:** [Is the speaker a name or a person?](open-questions.md#speaker-person)

## Reaching someone

`reach` is a list. Each line names a configured provider that can send messages, and the person's address or name there.

- **The first way is used first.** The next one is used if the first one can't be sent, or if nobody answered and the rule says to try another way.
- **With `at_once`, all of them are used at the same time.** It's still one question. The first answer counts, and the other ways are told that it's settled.
- **A way that can't bring an answer back isn't used for questions.** A mail server that only sends is fine for a reminder.

**An address is only in the person's record.** It isn't in a flow, a setting, the log or the outbox. When something is sent, ChurchKit looks it up at that moment.

### The first hello

A wrong address would only be noticed three days later, when nobody has answered. So when someone new is added, or their address changes, ChurchKit sends a short hello by each way, and asks for a word back. When they answer, that way has `answered`. Until then, `churchkit people` says that it hasn't been tried.

A hello isn't a question, so the answer isn't a yes to anything. A question can go out that way before it has been tried.

### An inbox that several people read

Anyone who reads `office@example.org` can answer as whoever is saved with it. ChurchKit says so once, and the church decides. If two people have the same address, their answers count as one.

## The owner and the admins

**The owner** is the person who writes to the agent in its own chat. It's the one place where ChurchKit doesn't need an address to know who's talking. Exactly one person is the owner. If someone else takes over, an admin says yes to it.

**An admin** says yes to changes in how ChurchKit works, and hears when something breaks. The person who sets ChurchKit up is the owner and the first admin. A church can have several, and should have two.

- **There's always at least one.** The last admin who can be reached can't be taken off.
- **If the only admin is gone,** the agent makes someone else an admin with `churchkit people admin NAME --instead-of WHO --why "…"`. It doesn't need a yes, because nobody is left to give one. It's written in the log, and everyone with a title is told.

> **Open:** [What if a church has no admin, or the only one is gone?](open-questions.md#no-admin)

## Who may do what

Some things take someone's yes, even though they aren't a step of a flow. The church says whose in `config/who-may.yaml`:

```yaml as=who-may
change_flows: title.admin
correct: [title.elder, title.office]
requests:
  change the wording on the website:
    who: title.elder
    then: propose
```

| Line | What it's about | If it's left out |
| --- | --- | --- |
| `change_flows` | A new or changed flow | An admin |
| `change_settings` | Settings, providers, and something new in `custom/` | An admin |
| `change_people` | A new person, a title, or how someone is reached | An admin |
| `change_this` | This file | An admin |
| `approve_look` | The church's look | An admin |
| `settle` | Deciding when someone said no, or when nobody can answer | An admin |
| `correct` | Correcting a sermon, a service or a song | Anyone the agent listens to |
| `requests` | Things that people can ask the agent for | Only the owner |

A role can't be in this file, because nothing here is about one day.

> **Open:** [What takes a yes besides the steps of a flow?](open-questions.md#who-may)

### How a change waits for its yes

A flow, a setting or a person can be changed at any time, by the agent or by hand. The change doesn't count until someone who may has said yes. Until then, everything goes on the way it was.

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

- **What was agreed is kept** in `data/agreed/`, for each flow, each settings file and each person. That's what ChurchKit goes by.
- **If an admin asked for the change, that's the yes.** Nobody is asked twice.
- **A change in how someone is reached counts as much as a change of title.** Whoever can change an elder's address could otherwise say yes as that elder. The person can also change it themselves, by a way that already worked.
- **Comments and the order of lines aren't changes.**

> **Open:** [What happens to a change that nobody has said yes to?](open-questions.md#changes-waiting)

## What people can ask the agent for

Anyone can write to the agent's mailbox. That doesn't mean that the agent does what they say.

- **The owner can ask for anything.**
- **Someone else can ask for what the church allowed them,** under `requests`. With `then: propose`, the agent prepares it and asks the owner. With `then: do`, it does it and tells the owner.
- **For everything else,** the agent does nothing, and tells the owner what was asked and by whom.
- **What nobody can ask for by a message, whatever a rule says:** changing who may ask, sending something private, spending money, or deleting anything. That's for the owner, in the chat.

A sender can be faked. So a request counts only if it comes from an address that's saved for that person.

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
