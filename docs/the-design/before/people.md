# People

ChurchKit asks people for a yes, for something that's missing, or for a decision. To do that, it has to know who's who at the church, what each person may do, and how to reach them.

**Decided on this page:**

- People and how they're reached are kept in the church's private repository. Nothing about a person goes on the website, into a public repository or into a report.
- Whoever ChurchKit has to contact has to be saved in it, by default in the private repository. It sends no mailing lists.
- **There are roles, and a person can have several.** A pastor who's an elder has both.
- A flow asks `role.elder` or `person.john-carter`, and nothing else. `role.elder` is everyone with that role, whatever else they may do.
- **What a person may do is on a list of permissions.** Each one comes with a role, or is given to one person. A church can make a role of its own, like one for whoever takes care of the flows.
- An admin has every permission.
- If nobody answers, a church can say what happens then. One of the choices is a person who goes and asks.
- An admin can always say yes. So can the owner, in the agent's chat.
- Each way to reach someone says what it can do: send, read replies, or both. One that only sends isn't used for a question.

Everything else here is [a proposal](the-whole-picture.md#how-to-read-the-design). Most of it is how ChurchKit works today, and nobody has gone over it for this design.

## A person

Each person has a record, like `data/people/john-carter.json`:

```json as=person
{
  "id": "john-carter",
  "type": "person",
  "name": "John Carter",
  "also_called": ["Pastor John"],
  "roles": ["pastor", "elder"],
  "reach": [
    { "by": "muse-network", "at": "John Carter", "answered": "2026-01-14T16:02:11Z" },
    { "by": "gmail", "at": "john@example.org" }
  ]
}
```

- **Only the name has to be there.** Someone without a role is a person too.
- **The id is made from the name, and it never changes.** It's in flows and in the log. If John Carter leaves, no one else ever gets that id. A second John Carter is `john-carter-2`. If no letter of a name is left, like in Korean, it's `person-1`.
- **`roles`** says what they are at the church. [`may`](#permissions) has what only this one person may do besides that. John Carter doesn't have that line.
- **`reach`** says how to reach them, the best way first.
- **Nothing else is kept:** no birthday, no home address.

[Every field](records.md#person) is in the details.

**Whoever ChurchKit has to contact has to be saved here.** That's a requirement: it doesn't write to anyone that it doesn't have as a person. They're kept in the church's private repository, so that nobody is lost if a computer breaks. A church that doesn't want that can choose `kept: computer` in `config/people.yaml`. Then they're only on the computer that sends, in `private/`, and backing that up is the church's own job. ChurchKit says so once.

**A church can have a list of its whole congregation somewhere else.** ChurchKit doesn't need it, because it only contacts people who do something in its flows. If someone from that list has to be asked, `churchkit person find --words "lee"` looks them up there and keeps nothing, and `churchkit person add` saves that one person. `look_up_in` in `config/people.yaml` names the list: a file, or a provider that has the tool `list-people`. `churchkit person import` brings in several at once.

**ChurchKit sends no mailing lists.** A message goes to people who are saved here, and each of them gets one of their own.

## Roles

A role says what someone is at the church, or what they take care of: elder, pastor, office, flow manager. Each church makes its own list in `config/people.yaml`:

```yaml as=people-settings
roles:
  elder:
    called: Elder
    may: [change-sermon]
  pastor:
    called: Pastor
  flow-manager:
    called: Flow manager
    may: [change-flow, run-flow]
```

- **A person can have several roles.** A pastor who's an elder has both.
- **A role can do two things.** A flow can ask everyone who has it, with `role.elder`. And it can bring [permissions](#permissions), under `may`. Here, a pastor has no permission because of that role alone.
- **`role.elder` is everyone with that role,** whatever else they may do. One elder who also takes care of the flows is asked like every other elder, and that yes counts the same.
- **`admin` is always there.** An admin has every permission, also one that a later version adds. A church doesn't write `admin` into the list, and can't change what it means.
- **Everyone who had the role when a question was asked** can answer it. Someone who becomes an elder later is asked the next time.
- **A role that isn't on the list is a mistake.** ChurchKit finds `role.eldar` when it checks a flow, and says so.

**What someone does on one day isn't a role.** Who runs the slides this Sunday is in [the order of service](services.md#the-order-of-service), under `serving`. A flow can't ask or remind "whoever does the slides that day" for now. That comes later. Until then, a flow names a role or a person.

> **Open:** [Is the speaker a name or a person?](open-questions.md#speaker-person)

## Reaching someone

`reach` is a list. Each line names a configured provider that can send messages, and the person's address or name there.

- **The first way is used first.** The next one is used if the first one can't be sent, or if nobody answered and the rule says to try another way.
- **With `every_way`, all of them are used at the same time.** It's still one question. When it's settled, the other ways are told.
- **A way that can't bring an answer back isn't used for questions.** A mail server that only sends is fine for telling someone something.
- **Each message goes to one person.** If five elders are asked, that's five messages with five names in them, and one that can't be sent doesn't hold up the others.

**An address is only in the person's record,** and in what was agreed about them. It isn't in a flow, a setting, the log or the outbox. When something is sent, ChurchKit looks it up at that moment. If the agent sends it, the address is in [what the command answers](approvals.md#how-a-message-goes-out), and in no file.

### The first hello

A wrong address would only be noticed three days later, when nobody has answered. So when someone new is added, or their address changes, ChurchKit sends a short hello by each way, and asks for a word back. When they answer, the agent hands it in with `churchkit message answered`, like every answer. Any friendly word counts, and that way has `answered` from then on. Until then, `churchkit person list` says that it hasn't been tried.

**Only people who will be asked for something get a hello:** those with a role, and those that a flow or a setting names. A list of the whole congregation that was brought in gets none.

The answer isn't a yes to anything, and nobody is reminded if none comes. A question can go out that way before it has been tried.

### An inbox that several people read

Anyone who reads `office@example.org` can answer as whoever is saved with it. ChurchKit notices such an address by its name: office, info, church, contact, hello, admin, mail, team, staff or secretary. It says so once, and the church decides. If two people have the same address, their answers count as one.

## The owner and the admins

**The owner** is the person who writes to the agent in its own chat. It's the one place where ChurchKit doesn't need an address to know who's talking. There, the owner can do everything that an admin can. Exactly one person is the owner. If someone else takes over, an admin says yes to it.

If several people share that chat, each of them counts as the owner, and the log can't tell them apart. ChurchKit says so once, at setup.

**An admin** says yes to changes in how ChurchKit works, and hears when something breaks. The person who sets ChurchKit up is the owner and the first admin. A church can have several, and should have two.

- **There's always at least one.** The last admin who can be reached can't be taken off.
- **If the only admin is gone,** the agent makes someone else an admin with `churchkit person replace-admin PERSON --instead-of PERSON --reason WORDS`. It doesn't need a yes, because nobody is left to give one. It's written in the log, everyone with a role is told, and the one who's gone isn't an admin anymore. If there's another admin, ChurchKit refuses, and that one is asked.

> **Open:** [What if a church has no admin, or the only one is gone?](open-questions.md#no-admin)

## Permissions

A **permission** is something that a person can be allowed to do. Most commands that change something take one, and [the list of commands](lists.md#commands) says which.

| Permission | What it allows |
| --- | --- |
| `change-flow` | Add or change a flow, and when it runs |
| `run-flow` | Start or stop a flow, or have a step done again |
| `change-sermon`, `change-service`, `change-song`, `change-clip` | Hand in or correct something on such a record. A kind that the church adds gets its own, like `change-retreat` |
| `post` | Post something outside a flow, or change or hide what's posted |
| `change-setting` | Change settings, providers and what's in `custom/`, and take a new version |
| `change-person` | Change people, roles and permissions |
| `change-look` | Change the church's look |
| `override` | Go over someone's no, or decide when nobody can answer |

**There are two ways to have one.** It comes with a role, or one person has it. Mark Jones is an elder, takes care of the flows, and can correct songs, too:

```json as=person
{
  "id": "mark-jones",
  "type": "person",
  "name": "Mark Jones",
  "roles": ["elder", "flow-manager"],
  "may": ["change-song"]
}
```

With the roles from above, he can correct a sermon and a song, change a flow, and start or stop one.

- **What's given to nobody is up to the admins.** If no role and no person has `change-sermon`, only an admin can hand in a recording without being asked. So setup asks the church who should be able to.
- **Whoever a step asks can answer,** with no permission at all.
- **An admin can always say yes,** no matter whom a step names. Going over someone's no takes `override`, and saying so on purpose.
- **Nobody can give a permission that they don't have.** And nobody can change someone, or take them off, who may do more than they may. So whoever has `change-person` can't make themselves an admin. They can't change an admin's address either, and then answer as that admin.
- **People can change their own address** without any permission, by a way that already worked.

`churchkit person show person.mark-jones` says everything that he may do, and where each permission comes from.

### How a change waits for its yes

A flow, a setting, a person or something in `custom/` can be changed at any time, by the agent or by hand. The change doesn't count until someone with [the permission](#permissions) for it has said yes: `change-flow` for a flow or the schedule, `change-person` for a person or a role, `change-look` for the look, and `change-setting` for the rest. Until then, everything goes on the way it was.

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

- **What was agreed is kept** in `data/agreed/`, whole, for each flow, each settings file, each person and everything in `custom/`. That's what ChurchKit goes by. If someone corrects the church's own tool, the version from before runs until there's a yes. The agent can try the new one with `churchkit tool use`, as long as it doesn't send.
- **The change is saved to the repository like everything else.** It just doesn't count yet, on any computer.
- **If someone who has the permission asked for the change,** they see the difference once, and say whether it's right. That's the yes, and nobody else is asked.
- **The yes is for what they were shown.** If the file is changed again before they answer, they're asked again.
- **Of a person, everything counts that says who they are:** the name, other names, roles, permissions, `owner`, and every way to reach them. Whoever can change an elder's address could otherwise say yes as that elder. Until the yes, the old address is used.
- **Comments and the order of lines aren't changes.**

**This isn't a wall.** Whoever can write to the church's repository, or runs the agent, can get around it. ChurchKit makes a change visible and stops. Who has access at GitHub is up to the church.

> **Open:** [What happens to a change that nobody has said yes to?](open-questions.md#changes-waiting)

## What people can ask the agent for

Anyone can write to the agent's mailbox. That doesn't mean that the agent does what they say.

- **The owner can ask for anything,** in the agent's chat.
- **Someone else can ask for what their permissions allow.** Paul Reed is an elder, and elders have `change-sermon`. So he can write that a passage is wrong.
- **If someone asks for what they may not do,** nothing is done, and [an admin is asked](lists.md#may-they). The admin's yes is enough, and then it's done. A church that wants someone to be able to do it without that gives them the permission.
- **Whatever is allowed is still confirmed first.** [Nothing is done](approvals.md#what-comes-in-without-being-asked) before the person has seen what would change.
- **What nobody can ask for in a message, whatever they may do:** sending something private, spending money, or deleting anything. That's for the owner, in the chat. An answer to something that ChurchKit asked isn't a request, so an admin can answer ["Delete it"](lists.md#only-copy) when ChurchKit asks about an only copy.

A sender can be faked. So a request counts only if it comes from an address that's saved for that person. The agent hands in where it came from, with `--by`, `--address` and `--message-id`, in every command that has `--from`. ChurchKit compares the address each time, and does nothing if it doesn't fit. Without doing anything yet, `churchkit permission check` answers whether that person may. What someone asked for gets a line in the log, whatever became of it.

**Some agents have a list of their own.** Whoever is on Muse's list of verified senders can order anything that the owner can, whatever ChurchKit says. The church hears that at setup.

ChurchKit's own check of the mailbox reads two things: replies to its own messages, and what comes from the address of someone it knows. If a stranger sends a recording, an admin hears that one came. Everything else is left where it is, and nothing of it is kept.

> **Open:** [Who can ask the agent for what?](open-questions.md#requests)

## When someone leaves

`churchkit person remove` takes someone off. Their record is deleted. What they said yes to stays, under their name, and their id stays taken.

If a question to them is open, they don't have to answer anymore, and the next one is asked. If a flow names them, or a role that nobody else has, ChurchKit says so right away, and not on Sunday.

## Seeing who's who

`churchkit person list` shows everyone with their roles and how they're reached, without the addresses. `churchkit person list --asked` shows who's asked what, for all flows and all changes:

```text
Before the picture of a sermon is used, one of these says yes:
  John Carter (pastor, elder), Mark Jones (elder, flow manager), Paul Reed (elder)
  If nobody answers in 1 day: Ada Vale (admin)

Nobody is asked about:
  sunday, summary
  clips, posts
```
