# People

ChurchKit asks people for a yes, or for something that's missing. To do that, it has to know who's who at the church, what each person may do, and how to reach them.

**Decided on this page:**

- People and how they're reached are kept in the church's private repository.
- Whoever ChurchKit has to contact has to be saved in it, by default in the private repository. It sends no mailing lists.
- **There are roles, and a person can have several.** A pastor who's an elder has both.
- A flow asks `role.elder` or `person.john-carter`, and nothing else. `role.elder` is everyone with that role, whatever else they may do.
- **What a person may do is on a short list of permissions.** Each one comes with a role, or is given to one person. A church can make a role of its own, like one for whoever takes care of the flows.
- **Who can change a sermon's title or passage without having been asked for it: whoever the church allows.** Until the church gives that to someone, only the admins have it.
- An admin has every permission.
- **Whoever writes in the agent's main chat counts as an admin.** So a church is never without one.
- An admin can always say yes.
- A step says who is asked, and how many yeses it takes. If nobody answers, the admins hear once that the flow is stuck, and why.
- Each person has their own ways to be reached, and those can change. If one doesn't work, the next one is used, and the admins hear that and why.
- Each way to reach someone says what it can do: send, read replies, or both. One that only sends isn't used for a question.

**These follow from that, or rest on a line that the maintainer was shown and didn't name. They can still be turned down:**

- Nothing from a person's record goes on the website, into a public repository or into a report. Who preached a sermon is on its page.
- Changing a service, a song or a clip without having been asked takes a permission, like changing a sermon does.
- Handing in a recording takes none. Besides changing a record, the permissions are only for flows, people, settings, new versions, posting, and tools that send something.
- After a yes, nobody gets a message that it's settled, unless several people were asked to post something by hand. That's also so for the other way, if someone was asked by two at the same time.

Everything else here is [a proposal](the-whole-picture.md#how-to-read-the-design).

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
    { "by": "gmail", "at": "john@example.org" },
    { "by": "muse-network", "at": "John Carter" }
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
  office:
    called: Office
  flow-manager:
    called: Flow manager
    may: [change-flow, run-flow]
```

- **A person can have several roles.** A pastor who's an elder has both.
- **A role can do two things.** A flow can ask everyone who has it, with `role.elder`. And it can bring [permissions](#permissions), under `may`. Here, every elder can correct a sermon. A pastor has no permission because of that role alone.
- **`role.elder` is everyone with that role,** whatever else they may do. One elder who also takes care of the flows is asked like every other elder, and that yes counts the same.
- **`admin` is always there.** An admin has every permission, also one that a later version adds. A church doesn't write `admin` into the list, and can't change what it means.
- **Everyone who has the role can answer,** and so can someone who became an elder after the question was asked. What counts is who can approve it at the moment when they answer. If someone loses the role later, their yes stays.
- **A role that isn't on the list is a mistake.** ChurchKit finds `role.eldar` when it checks a flow, and says so.

**What someone does on one day isn't a role.** Who runs the slides this Sunday is in [the order of service](services.md#the-order-of-service), under `serving`. A flow can't ask "whoever does the slides that day" for now. That comes later. Until then, a flow names a role or a person. Reminding everyone who serves is a flow of the church's own.

> **Open:** [Is the speaker a name or a person?](open-questions.md#speaker-person)

## Reaching someone

`reach` is a list. Each line names a configured provider that can send messages, and the person's address or name there.

- **The first way is used first.** The next one is used if the first one can't be sent. The admins hear [that it was, and why](lists.md#second-way-used), so that someone can mend what broke. If a message was sent and nobody answers, no other way is tried.
- **With `every_way`, all of them are used at the same time.** It's still one question.
- **A way that can't bring an answer back isn't used for questions.** A mail server that only sends is fine for telling someone something.
- **Each message goes to one person.** If five elders are asked, that's five messages with five names in them, and one that can't be sent doesn't hold up the others.

**An address is kept in the person's record,** and in what was agreed about them. A flow, a setting or the outbox doesn't have it, because ChurchKit looks it up at the moment when something is sent. If the agent sends it, the address is in [what the command answers](approvals.md#how-a-message-goes-out). The log only has one if someone wrote it in an answer.

**Nobody gets a message just because they were added.** The first real question to them shows whether the address is right. If it can't be sent, or nobody answers, the admins hear that.

### An inbox that several people read

Anyone who reads `office@example.org` can answer as whoever is saved with it. ChurchKit notices such an address by its name: office, info, church, contact, hello, admin, mail, team, staff or secretary. It says so once, and the church decides. If two people have the same address, their answers count as one.

## The admins

**An admin** can do and approve everything, says yes to changes in how ChurchKit works, and hears when something breaks or a flow is stuck. The person who sets ChurchKit up is the first one who's written down, and an admin. A church can have several.

**Whoever writes to the agent in its main chat counts as an admin.** It's the one place where ChurchKit doesn't need an address to know who's talking. So a church always has someone who can decide, even if nobody else is an admin anymore.

**If nobody has said which person it was, it's written down as `system`,** everywhere that a person could stand: in the log, with a yes, with a field, and in a run that someone started, stopped or put on hold. `system` counts as an admin, and as one person. If the agent knows who it was, `--from` says so, and that person is written down. If nobody else is an admin, what goes to the admins goes to the main chat, and `system` is who was asked. In a message, its name is "Admin".

If several people share that chat, each of them counts as an admin, and the log can't tell them apart. It says `system` for all of them, unless they say who they are. ChurchKit says so once, at setup.

## Permissions

A **permission** is something that a person can be allowed to do. [The list of commands](lists.md#commands) says which command takes one.

| Permission | What it allows |
| --- | --- |
| `change-flow` | Add or change a flow, and when it runs |
| `run-flow` | Start or stop a flow, put one on hold or let it go, have a step done again, or take something out before it's sent, also one post, one clip or a sermon's page that isn't made yet |
| `change-sermon`, `change-service`, `change-song`, `change-clip` | Give or change something on such a record without having been asked for it, like a sermon's title or passage. A kind that the church adds gets its own, like `change-retreat` |
| `post` | Post something outside a flow, or change or hide what's posted. Take a sermon off the website, or bring it back |
| `change-setting` | Change settings and providers, the church's look, its own rules, and its own tools that send something. Take a new version |
| `change-person` | Change people, roles and permissions |

**Everything else takes none.** Anyone whom ChurchKit knows can hand in a recording. If a flow has to start for it, [the agent does that](approvals.md#whose-it-is-and-where-it-goes), and that takes none either. [It's shown first](approvals.md#what-comes-in-without-being-asked), like everything. If it comes from someone who can't approve it, it still needs the yes that [the step asks for](approvals.md#when-a-person-gives-it).

**There are two ways to have one.** It comes with a role, or one person has it. Mark Jones is an elder, takes care of the flows, and can have something posted, too:

```json as=person
{
  "id": "mark-jones",
  "type": "person",
  "name": "Mark Jones",
  "roles": ["elder", "flow-manager"],
  "may": ["post"]
}
```

With the roles from above, he can correct a sermon, change a flow, start or stop one, and post something outside a flow.

- **What's given to nobody is up to the admins.** If no role and no person has `change-sermon`, only an admin can have a title changed without having been asked. So setup asks the church who should be able to.
- **Whoever a step asks can answer,** with no permission at all. If the flow asks the pastor for the title, that answer counts.
- **An admin can always say yes,** no matter whom a step names. Only an admin can [go over someone's no](approvals.md#after-a-no), and has to say so on purpose.
- **Nobody can give a permission that they don't have.** And nobody can change someone, or take them off, who may do more than they may. So whoever has `change-person` can't make themselves an admin. They can't change an admin's address either, and then answer as that admin.
- **People can change their own address** without any permission, by a way that already worked.

`churchkit person show person.mark-jones` says everything that he may do, and where each permission comes from.

### How a change waits for its yes

A flow, a setting or a person can be changed at any time, by the agent or by hand. So can what the church made itself in `custom/`. The change doesn't count until someone with [the permission](#permissions) for it has said yes: `change-flow` for a flow or the schedule, `change-person` for a person or a role, and `change-setting` for the rest. Until then, everything goes on the way it was. Only a task for a record with a date, or a new time for it, [the agent adds itself](agent.md#what-should-be-on-it), and that counts right away. If a file was changed by hand, [whoever may say yes to that is asked](lists.md#change-waits). If someone asks the agent for a change that they may not make, no file is changed yet, and [the agent offers to pass it on](#what-people-can-ask-the-agent-for).

**In `custom/`, that's only so for a skill, a rule, and a provider that sends something.** A skill takes an admin's yes. Everything else there runs as it is, like a program that draws the Sermon Title Card. What it makes still gets the yes that the flow asks for, and putting it into a flow is a change to that flow.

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

- **What was agreed is kept** in `data/agreed/`, whole, for each flow, each settings file, each person, and each skill, rule and sending provider of the church's own. That's what ChurchKit goes by. If someone corrects a provider of the church's own that posts something, the version from before runs until there's a yes. The agent can try the new one with `churchkit tool use`, as long as it doesn't send.
- **The change is saved to the repository like everything else.** It just doesn't count yet.
- **If someone who has the permission asked for the change,** the agent shows them the difference and asks whether it's right. That's the yes. Then one command makes the change, and nobody else is asked.
- **The yes is for what they were shown.** If the file is changed again before they answer, they're asked again.
- **Of a person, everything counts that says who they are:** the name, other names, roles, permissions, and every way to reach them. Whoever can change an elder's address could otherwise say yes as that elder. Until the yes, the old address is used.
- **Comments and the order of lines aren't changes.**

**This isn't a wall.** Whoever can write to the church's repository, or runs the agent, can get around it. ChurchKit makes a change visible and stops. Who has access at GitHub is up to the church.

> **Open:** [What happens to a change that nobody has said yes to?](open-questions.md#changes-waiting)

## What people can ask the agent for

Anyone can write to the agent's mailbox. That doesn't mean that the agent does what they say.

- **An admin can ask for anything,** by any way that's saved for them. Whoever writes in the agent's main chat counts as one.
- **Someone else can ask for what their permissions allow,** and for everything that takes none. Paul Reed is an elder, and here, elders have `change-sermon`. So he can write that a passage is wrong, and he can't have a flow changed.
- **If someone asks for what they may not do,** it's denied: the agent tells them that they can't decide that, and [offers to pass it on](approvals.md#whose-it-is-and-where-it-goes). Only if they want that, [whoever has that permission is asked](lists.md#may-they). If they ask that something isn't posted, or is canceled, that alone stops nothing. If it takes more than one, like making Sam an elder, it's whoever has all of them: `change-person`, and here `change-sermon`, which elders have. If nobody has, the admins are asked. One yes is enough, and then it's done. So if Paul wants a flow changed, and wants it passed on, Mark is asked, because he's the flow manager. A church that wants someone to be able to do it without that gives them the permission.
- **Whatever is allowed is still confirmed first.** [Nothing is done](approvals.md#what-comes-in-without-being-asked) before the person has seen what would change.
- **Only an admin can ask for these:** sending something private, spending money, or deleting something. (Taking someone off this list is different. That takes `change-person`.) Before anything is gone for good, the agent asks once. If ChurchKit asked about it already, like about [an only copy](lists.md#only-copy), "Delete it" is enough.

A sender can be faked. So a request counts only if it comes from an address that's saved for that person. The agent hands in where it came from, with `--by`, `--address` and `--message-id`, in every command that has `--from`. ChurchKit compares the address each time, and does nothing if it doesn't fit. Without doing anything yet, `churchkit permission check` answers whether that person may. What someone asked for gets a line in the log, whatever became of it.

**Some agents have a list of their own.** Whoever is on Muse's list of verified senders can order anything that an admin can, whatever ChurchKit says. The church hears that at setup.

ChurchKit's own check of the mailbox reads two things: replies to its own messages, and what comes from the address of someone it knows. If a stranger sends a recording, an admin hears [that one came](lists.md#stranger-sent-something). Everything else is left where it is, and nothing of it is kept.

## When someone leaves

`churchkit person remove` takes someone off. Their record is deleted. What they said yes to stays, under their name, and their id stays taken.

If a question to them is open, the others who were asked can still answer it. If nobody is left who can, the admins hear right away that the flow is stuck. If a flow names them, or a role that nobody else has, ChurchKit says so right away, and not on Sunday.

## Seeing who's who

`churchkit person list` shows everyone with their roles and how they're reached, without the addresses. `churchkit person list --asked` shows who's asked what, for all flows and all changes. With `--picture`, ChurchKit draws either one: who's who, with how they're reached and what they may do, or who's asked what. As text, the second one looks like this:

```text
Before the Sermon Title Card of a sermon is used, one of these says yes:
  John Carter (pastor, elder), Mark Jones (elder, flow manager), Paul Reed (elder)
  If nobody answers in 1 day, the admins hear that it's stuck: Ada Vale

Nobody is asked about:
  podcast, summary
  clips, find
```
