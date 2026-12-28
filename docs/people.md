# People

> "Any of the elders can approve it. Ask whichever one you can reach."

ChurchKit can keep track of who's who at your church: your elders, your deacons, the office staff, the volunteers. It knows the best way to reach each
one, and what each one is allowed to decide. Then your agent knows who to ask, and what to do when nobody answers.

## What to say to your agent

> Add John, he's an elder. Email is best.

> Before you post anything, check with our elders. Any one of them can approve it. John likes email. Paul uses the chat.

> Ask John by email and in the chat at the same time. Whichever he answers first is fine.

> If nobody answers by the next day, let me know.

> Any change to our statement of faith needs a yes from every elder.

> Anyone in the office can fix a sermon title. Only I can change how things are set up.

> Show me who's who, and who gets asked what.

**What happens then.** Your agent asks each person what they think, in the way they like to be asked. It keeps their answer in their own words. **One clear no stops
it,** even if someone else said yes, until you've worked it out. If nobody answers, that never counts as a yes.

**You can see all of it.** Ask, and you get two pictures for your phone: who's who, with how each person is reached and what they can do; and who gets asked what, with what happens if nobody answers.

![Who's who at a made-up church: seven people with their titles and how each is reached, one of them with no way to reach them, and below that who may do what and who may ask the agent for what](pictures/who-is-who.png)

**You come first.** When you set up your agent, it asks what to call you and how you like to be reached, and you become the first admin: the person who decides how things are set up. You can add a second one for when you're away.

**Each new person gets a short hello.** They write back a word or two, and then your agent knows it can reach them.

**If you use a shared inbox,** like office@, anyone who reads it can answer as you. That may be fine. It's your choice.

**You don't have to do any of this.** If one person approves everything at your church, your agent just asks that person.

**Is it private?** Names and email addresses stay in your church's private files. They never go on the website or in the bulletin.

**It isn't a mailing list.** You can keep your whole church directory here, but ChurchKit won't email everyone in it.

---

The rest of this page is for your agent, or for you at a command line.

Until you add someone, nothing changes. A pause still waits until somebody says yes, and `uv run kit pass SERMON STEP --by "the pastor"` records it.

ChurchKit uses three words:

| Word | What it means | Where it's kept |
| --- | --- | --- |
| **Person** | Someone with a name. A church member with no title is a person too. | `data/people/` |
| **Title** | What someone *is* in your church: elder, deacon, admin. Use your own words. A person can have several. | With the person. |
| **Role** | What someone *does on a certain day*: preacher, media, music. | With that day: the sermon's speaker, or the people serving in the order of service. |

## Whoever writes in the agent's chat is the owner

One person set up the agent and writes to it in its own chat. ChurchKit calls that person the **owner**. What they write there counts, however else they're reached. If they're usually asked by email and they
happen to be in the chat, the agent asks them right there, and their answer counts.

If your church has one admin, that's the owner. When you add a second admin, ChurchKit writes down which of them is in the chat (`owner` on that person). To change it:
`uv run kit people change WHO --owner`. That takes an admin's yes.

This is only for the owner. An elder's answer still has to come from the elder, by email or however you've saved it. "John says it's fine" in the chat is the owner talking, not John.

## Writing somebody down

The first person you add is the church's **admin**, the one who's responsible for the agent and how it's set up. Everything you've already
set up stays the way it is. Ask the admin what name they want to use, because it's saved next to each approval they give.

```sh
uv run kit people add "Ada Vale" --title admin --reach chat
uv run kit people add "John Carter" --title elder --reach "muse-network=John Carter" --email john@example.org
uv run kit people add "Tom Hale" --email tom@example.org --also "Pastor Tom"
uv run kit people
uv run kit agree
```

- **How to reach them.** List the ways in the order to try them. You can use
  [the agent's chat](providers/chat.md), [email](providers/email.md),
  [Muse Network](providers/muse-network.md), or [one you add yourself](custom.md#a-provider).
- **Asking every way at once.** People often answer sooner if they can use whichever one they see first:

  ```sh
  uv run kit people change john-carter --at-once        # and back: --one-by-one
  ```

  It's still one question, and the first answer counts, whether it's a yes or a no. The agent then sends a short note the other ways, so the person
  doesn't answer again. If one way doesn't work, the agent uses the others and tells you. This setting works right away. Unlike a new address or title, it doesn't need an admin's approval. Without it, the agent tries one way
  at a time.
- **Other names.** `--also` adds another name your church uses. That way, when the speaker is "Pastor Tom", ChurchKit
  knows it's Tom Hale. You don't need it for a title in front of the name if the person has that title.
- **An admin has to approve each new person.** That's what the last command is for ([below](#a-change-takes-a-word)). One yes covers everyone on the list.

To change someone, use `uv run kit people change WHO` (`--title`, `--no-title`, `--email`, `--reach`, `--no-reach`, `--at-once`, `--one-by-one`, `--also`,
`--name`). `uv run kit people show WHO` prints their details, including addresses, and `uv run kit people remove WHO` takes them off the list. Anything they
already approved stays approved, under their name. If you later add someone else with the same name, ChurchKit treats them as a different person.

**If one title includes another,** say so in `config/who-may.toml`. Here, a pastor counts as an elder:

```toml
[counts_as]
pastor = "elder"
```

**Don't save a role with a person.** Roles change from week to week. The `preacher` is the sermon's `speaker`. Every other role comes from `serving`
in that day's [order of service](orders-of-service.md), in the words you use there. If you only want to track who's serving, an order of service can have just a date,
a name and the people. In a flow for the whole church, roles come from the next service.

## "Add John, he's an elder"

One sentence from an admin is enough. For "Add John, he's an elder. Email is best.":

1. **Ask only for what's missing,** in one message: "What's John's last name, and his email address?"
2. **Write him down.** If the owner or an admin asked you, their sentence is the yes, all in one go:

   ```sh
   uv run kit people add "John Carter" --title elder --email john@example.org --by ada-vale --way chat --words "Add John, he's an elder. Email is best."
   ```

3. **If someone else asked,** leave `--by` out, and ask an admin: `uv run kit agree`.
4. **Say hello.** `uv run kit people hello john-carter` writes a short message for him. Send it, and wait.
5. **When he answers,** record it: `uv run kit people hello john-carter --answered email`. An answer to any question counts too. Until then `uv run kit people` says "not tried yet."
6. **Tell the admin in a sentence:** "John's added. He answered by email."

If no answer comes, tell the admin and ask for another way. A hello isn't a question, so his answer isn't a yes to anything. Don't send one to a whole directory, only to people who'll be asked.

## Who has to say yes?

```sh
uv run kit who                # everything
uv run kit who sermon         # before a sermon goes out; or clip, bulletin, or a flow's name
```

One command, and it answers in sentences you can send.

## See who's who, and who gets asked what

```sh
uv run kit map people
```

This makes two pictures to read on a phone, and prints the same thing in words:

- **Who's who:** each person, their titles, and how they're reached. Then who may do what, and who may ask the agent for what. It says "email" or "Muse Network," and never an address.
- **Who gets asked what:** every question in your flows, and every decision [people make together](#all-the-elders-for-something-that-is-no-sermon). For each one: who has to say yes, who's next if nobody answers, and what happens in the end. If several flows ask the
  same question, it's there once. At the end, it lists what goes out without anyone being asked.

**Send the pictures and the words as they are.** They come from your files, so they match what ChurchKit really does. A drawing or a description you make up won't.

**Some things depend on the day,** like who preaches or runs media. It says "the preacher" and doesn't guess a name. It only shows what an admin has approved. If a change is still waiting for a yes, it says that.

**It points out what's missing:** someone who gets asked but can't be reached, a title nobody has, or something nobody is named for. Ask the church what they want to do about it.

**People's names are on these pictures.** Send them only to people at your church who should see that. Don't put them in a post, a bulletin, a report or anything you save. ChurchKit keeps them in `work/`, which is never saved.

## Whom a step asks

Use `who` on a pause:

```toml
[steps.approve]
pause = "The card and the posts are right."
after = ["card"]
who = { title = "elder" }
```

This needs a yes from any one elder. Here are some other choices:

| Who should approve | What to write |
| --- | --- |
| Any elder, or an admin | `who = { title = ["elder", "admin"] }` |
| One person | `who = { person = "John Carter" }` |
| Whoever is preaching that day | `who = { role = "preacher" }` |
| Two elders | `who = { title = "elder" }` and `yes = 2` |
| Every elder | `who = { title = "elder" }` and `yes = "all"` |
| An elder *and* an admin | `who = [{ title = "elder" }, { title = "admin" }]` and `yes = "each"` |
| One at a time, with a day to answer | `in_turn = "1 day"` (or `true`, to wait for each answer before asking the next person) |

- **It takes different people.** If someone is both an elder and an admin, their yes only counts once.
- **"All" means everyone who has the title when the agent asks.** If you add an elder later, they're asked the next time.
- **`who` on a step always wins.** It can name someone who doesn't normally approve things, like
  a guest preacher.

**To use the same rule everywhere,** write it in `config/who-may.toml`, and leave `who` off the steps:

```toml
# config/who-may.toml
approve = { title = "elder" }
```

You can list more than one title, `approve = { title = ["elder", "admin"] }`, and any of them can approve. You can also use `yes`,
`in_turn` and `no_answer`: `approve = { title = "elder", yes = 2 }`.
Until you add this line, ChurchKit doesn't check who approves a pause that doesn't name anyone.
**After that, it applies to every pause that doesn't name anyone.** That includes a pause where the agent only checks a fact and doesn't need approval, so go
through your flows when you add this line, and mark those pauses as shown below.

### What the agent checks itself

Sometimes a pause just waits for a fact, like "Is the sermon online yet?" before its clips go up. The agent can check that itself:

```toml
[steps.approve]
pause = "The clip and its words are right."
who = { title = "elder" }

[steps.sermon-out]
pause = "The whole sermon can be watched on the church's channel."
after = ["approve"]
who = "agent"
```

The agent looks, and then records what it saw: `uv run kit pass CLIP sermon-out --by "the agent" --note "..."`. The flow's page says *the agent checks this itself*.

**It only works after a pause where a person said yes,** because the agent never approves what goes out. If no such pause comes first, ChurchKit reports a problem, and the flow doesn't run until
you fix it. ChurchKit never assumes `who = "agent"`. You have to write it, and like any change to a flow, it needs
[an admin's approval](#a-change-takes-a-word) if you have an admin.

### When nobody answers

```toml
[steps.details]
pause = "Are the title and the passage right?"
after = ["card"]
who = { role = "preacher" }
no_answer = [
  { after = "3 hours", who = { role = "media" }, to = "find out" },
  { after = "1 day", who = { title = "elder" } },
]
```

This asks the preacher first. After three hours, it asks the person running media to find out. A day after that, it asks an elder.

- **`to = "find out"`** asks someone to go and get the answer. They can bring back an answer, but they can't approve. Without it,
  the next person can approve it themselves.
- **`way = "next"`** instead of `who` asks the same person again, using the next way on their list. If they were already asked every way
  at once, it moves on right away.
- **The time starts when the last question was sent.**
- **If nobody has that title or role that day,** it moves on right away.
- **If everyone has been asked and nobody answers,** the agent tells an admin once, and the step waits. Without `no_answer`, that happens three days after the last question. No answer never counts as a yes.

### What is missing

A flow's `ask` lists the details it needs from a person. `[missing]`, above the first step, says who to ask:

```toml
ask = ["title", "passage"]

[missing]
who = { role = "preacher" }
no_answer = [{ after = "3 hours", who = { role = "media" } }]
```

`uv run kit ask --missing SERMON` then says who to ask and how to reach them. To use the same rule for every flow, write
`missing = ...` in `config/who-may.toml`. When an answer comes, record it with
`uv run kit answer SERMON --missing found ...`, and enter the details with `uv run kit set`. Until you've entered them, nobody else gets asked.

### All the elders, for something that is no sermon

You can use the same rules for a decision that has nothing to do with a sermon. Write it in your own words:

```toml
# config/who-may.toml
"change what the church believes" = { title = "elder", yes = "all" }
```

```sh
uv run kit run "change what the church believes" --about "The statement of faith gets this line: ..."
uv run kit next
```

`yes` is what makes this a question for people to answer. `yes = 1` means one is enough. Without `yes`, the line only says who can ask the agent to do it.

Everyone sees exactly what you write after `--about`, and their answer only covers that. ChurchKit keeps each decision, and `uv run kit show change-what-the-church-believes` shows
what people were asked and what each one said. If you ask the same thing again later, an earlier no still counts until that person changes their mind.

**An admin can settle a no, or a question nobody has answered in three days** ([below](#who-may-do-what)). If only the elders should be able to do that, add this line too:

```toml
# config/who-may.toml
"change what the church believes" = { title = "elder", yes = "all" }
settle = { title = "elder" }
```

`settle` applies to every pause. If there's more to do than ask, write
[a flow for the whole church](flows.md#a-flow-that-runs-for-the-church-as-a-whole). That kind of flow can start with a pause.

### A question that needs no yes

Sometimes you just want to know what someone thinks, or whether something worked:

> Ask John if the video plays with sound on his phone, and what he'd change.

```sh
uv run kit ask --to john-carter "I sent you a short video as a test. Does it play with sound? What would you change?"
```

ChurchKit writes a short message around it and shows how to reach that person. The message says that their answer won't post anything or count as a yes.
If something is waiting for approval, use the pause, or `kit run` as shown above. `kit run` asks for a yes or a no, so it won't take an open question.
If a question is part of the text people are approving, like a line from a catechism, put it in quotes.

## Asking, and what came back

`uv run kit next` shows who to ask now, how to reach them, who has already been asked, and what they said:

```
2027-01-03-saved-by-grace  (flow: sunday)
  ready   approve: a pause for a person. The card and the posts are right.
            one yes is enough, from any elder.
            Ask now, all at once:
              John Carter (elder): by muse-network, then email
              Paul Reed (elder): by email
            how: uv run kit ask --at 2027-01-03-saved-by-grace approve
```

ChurchKit doesn't send anything itself. The agent asks, and records what happened:

```sh
uv run kit ask --at latest approve        # the whole question, ready to send; whom to ask, where, and how
uv run kit asked latest approve --of john-carter --way email         # once for each way; --failed "why" where it could not be sent
uv run kit answer latest approve yes --by john-carter --way email --words "Ship it"
```

An answer is `yes`, `no`, `unclear` or `found`. As soon as enough people have said yes, the step is done, and ChurchKit lists
anyone else who was asked, so the agent can let them know. If someone was asked more than one way, `kit answer` says which of the other ways to use to tell them it's settled.

What the agent keeps to:

- **It asks what people think, not for "a yes".** Someone might say yes to opening a file without agreeing to what's in it.
  Their exact words are saved with the sermon, along with who said them, when, and how they answered.
- **`--words` is only what they really wrote,** word for word. If it has to be shorter, begin it with "Summary:", so nobody takes the agent's words for theirs.
- **It sends one complete message.** `uv run kit ask --at` writes the whole question: who's asking and for which church, what it's about, the full text of each post, the one thing they're being asked, where it will be posted and when, and how to answer. It also
  lists the files to attach, with their sizes. The agent sends it exactly as written.
- **The question speaks to the person who gets it.** Write `pause` in the flow as a question to them: "Can this sermon go out like this?" Put anything that's for the agent, like when to ask or when to send a reminder, in the step's `note`:

  ```toml
  [steps.approve]
  pause = "Can this sermon go out like this?"
  note = "For the agent: ask on Monday morning. If nobody has answered by Tuesday, ask once more."
  ```

  The message also asks what to change if something isn't right, so you don't need to put that in the question. The agent sees the note when it gets to the pause, and it's never sent. If a pause is worded to the agent, ChurchKit asks in its own words instead, and tells the agent to have it fixed.
- **The message makes sense on its own.** The person reading it hasn't seen your chat, so it includes the actual words and pictures instead of a link to go find them, and says what happens after a
  yes or a no.
- **"Yes, but..." isn't a yes yet.** If someone says "Yes, but make the title larger," the agent records it as `unclear`, makes the change, shows them the new version, and asks again.
- **The answer has to come from the right place.** It only counts if it comes from the address or connection you saved for
  that person. The agent has to check this, because ChurchKit can't see where a message came from.
  Over [Muse Network](providers/muse-network.md#traps), the person's Muse passes the answer on as a quote. A word-for-word quote counts. A bare "approved" doesn't.
- **It leaves out addresses and phone numbers,** because people's answers are saved. It writes `[left out]` instead.
  ChurchKit refuses an email address, a phone number that starts with `+`, or a ten-digit American number. It can't recognize
  other phone numbers, so the agent checks for those.
- **A clear answer counts until the person clearly changes it.** "Let me think about it" doesn't cancel a yes or a no.
- **If someone says yes one way and no another,** ChurchKit can't tell which came last. The no counts until the agent has asked them which one they meant.
- **Anything they say after the step is done is kept too.** If they wanted something changed and it hasn't gone out yet, the agent records a no, makes the change, and asks again.
- **An answer only covers what the person saw.** If something changes after the agent asks, it asks again, and the earlier
  answers don't count ([Flows](flows.md#pauses)).

**One clear no stops the step,** even if you only need one yes. It can go ahead when the person who said no changes to a yes, when
you change what they objected to and ask again, or when someone who's allowed to settle it does: `uv run kit answer SERMON STEP settled ...`.
If you change it back to the way it was, the no counts again. You can only settle a pause if someone said no, or if ChurchKit says that nobody can answer or
nobody did. You can't settle it while the people who were asked still have time to answer.

If a no comes in after enough people said yes, it stops anything that hasn't gone out yet. If something is already posted, ChurchKit
tells you where it is and who to ask about it. It doesn't take anything down.

**You can't skip an approval by taking a sermon or clip off its flow.** Once your church has an admin, anything you remove (`uv run kit leave`) while it's still waiting for approval
stays off the website and doesn't get posted, even if you put it on another flow. It needs a yes, or someone who's allowed to settle it can release it.
Ask them first, and record what they say: `uv run kit set SERMON public true --by WHO --way WAY --words "what they said"`. `uv run kit show` tells you if a sermon or clip is on hold.

**A second flow doesn't get around it either.** If one flow is waiting for approval before it posts somewhere, another flow that posts to the same place without asking anyone waits too. A flow with its own pause goes
by its own approval.

## Who may do what

One table covers the whole church, by title:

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

| Line | What these people can do | If you leave it out |
| --- | --- | --- |
| `approve` | Approve any pause that doesn't name someone, except [what the agent checks itself](#what-the-agent-checks-itself). | ChurchKit doesn't check who approves. |
| `correct` | Make corrections with `uv run kit set` and `uv run kit unset`, using `--by`. | ChurchKit doesn't ask who's making the correction. |
| `approve_design` | Approve [a design](design-language.md). | An admin. |
| `settle` | Settle a pause when someone said no, when nobody is able to answer, or when nobody did. They can also release a sermon that's still waiting for approval (`uv run kit set SERMON public true --by WHO --way WAY --words "..."`, after you've asked them). | An admin. |
| `change_flows` | Change a flow. | An admin. |
| `change_settings` | Change `config/`, including your own prompts there, and `church.toml`. | An admin. |
| `change_people` | Change titles, and how people are reached. | An admin. |
| `change_this` | Change this table. | An admin. |
| Your own words, in quotes | Ask the agent to do that. With `yes`, they decide it together ([above](#all-the-elders-for-something-that-is-no-sermon)). `then` is `"propose"` (the owner, the person who set up the agent, has to approve it first) or `"do"`. | The agent tells the owner and doesn't do it. |

To check one person, use `uv run kit may "change the wording on the website" --by john-carter --way email`.
`uv run kit requests` lists your own lines, along with any rules in [`config/requests.toml`](providers-and-ways-in.md#who-may-ask-the-agent-for-what).

### A change takes a word

Once your church has an admin, some changes need approval before they count: changes to a flow, a setting, someone's titles or how to reach them, or this
table. The agent makes the change you asked for, and then runs:

```sh
uv run kit agree
uv run kit agree --by ada-vale --way chat --words "Yes, let the elders approve it"
```

The first command lists each change by number, in plain words: what it was, what it would be, and who has to approve it. The agent explains it to that person. The second command
records their yes. **Nothing stops while a change waits.** Everything goes on the way it was last approved, until the yes: the flows, the settings, the people and this table. `uv run kit next`, `uv run kit clips` and `uv run kit flows` say that something is waiting.

Each change can be approved or refused by itself:

```sh
uv run kit agree --only 1,3 --by ada-vale --way chat --words "Yes to the elders, and to the new address"
uv run kit agree --refuse 2 --by ada-vale --way chat --words "No, keep Spotify"
```

A no puts that file back the way it was. A flow that's new doesn't run until someone approves it.

If an admin asked for exactly this, their own sentence is the yes, and nobody asks them twice. For people it goes in one step: add `--by`, `--way` and `--words` to `uv run kit people add` or `change`.
People can approve changes to how they're reached themselves, if they answer from an address or connection they already had.

These don't need approval: adding a comment or changing the order of lines, confirming something under `[setup]`, anything in `custom/` or `resources/`, and
your designs in `design/`, which have [their own approval](design-language.md). An [update](updating.md) doesn't change any of the files that need approval, and `uv run kit migrate` keeps
the approvals you have. You can always save your work.

If two people with titles share an address, both of their answers count as one. `uv run kit check` tells you who they are, so you can give each one their own.

ChurchKit keeps what was approved in `data/agreed/`. If that folder is missing, ChurchKit stops and tells you to restore the last saved copy. If two
computers have different approvals for the same thing, `uv run kit pull` tells you which file it is. Keep either one, and run `uv run kit agree` again.

**There's always at least one admin.** You can't remove the last one. If the only admin has left and can't be reached, replace them
with `uv run kit people admin NAME --instead-of WHO --why "..."`. This doesn't need anyone's approval, but it's written in `agent/decisions.md`, so the next person or agent
to work here sees it.

**This makes changes visible. It doesn't lock the files.** Your agent, and anyone else who can save to your church's repository,
could still edit them. To control that, manage who has access on GitHub.

## Where people are kept

People are saved in `data/people/`, in your church's private repository. ChurchKit checks that it's private before it saves anyone. If it can't tell, it asks your agent to do one thing: open the repository's page in a browser where nobody is signed in. If others
can read it, ChurchKit won't add people, and `uv run kit save` stops if the repository becomes public later.

- **To keep people on one computer only,** write `person = "machine"` under `[kept]` in `config/data.toml`, and run `uv run kit migrate` to move anyone
  you've already added ([Settings](settings.md#where-each-kind-of-thing-is-kept)). You can then only add, change and ask people from that computer. Any other
  computer tells you which one it is.
- **If you don't save to GitHub,** ChurchKit can't check whether your files are private. If you know nobody else can read them, write
  `person = "repository"` there.

Addresses never go on the website, in the bulletin or in a log. The repository does keep its history, including people you've removed.

**You can keep your whole congregation here,** or just look someone up in a list when you need to. ChurchKit doesn't send messages to everyone on it.

```sh
uv run kit people take-in "C:\Lists\directory.csv"    # adds everyone on the list
uv run kit people everyone "lee"                      # looks someone up, and saves nothing
```

The second command uses the list you name in `config/people.toml`:

```toml
# config/people.toml
from = "work/directory.csv"
```

`from` can be a spreadsheet saved as `.csv`. It needs a Name column (or First name and Last name), and it can have
Title and Email columns. ChurchKit ignores any others. It can also be [a provider you've built](custom.md#a-provider) that offers `people.list`,
a program that returns rows with those columns. To count someone's approval, you have to add them here.
