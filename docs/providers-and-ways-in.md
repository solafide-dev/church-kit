# Providers and ways in

> "We use Google Drive, YouTube and ChurchTrac. Can it work with those?"

ChurchKit connects to services your church already uses, like YouTube, Google Drive and email. Each one is called a **provider**, and
[the providers](providers.md) lists the ones that come with ChurchKit. If yours isn't on the list, your agent may still be able to connect to it. Ask:

> We keep our volunteer schedule in Planning Center. Can you get to it? Tell me what you'd need from me.

There's usually more than one **way in.** A program with a key runs by itself. Your agent may have a connection of its own. Or your agent can use the
website, signed in as the church. Your agent tells you what each one takes to set up, and you choose. If one stops working, it can use another one you've set up,
and it lets you know.

---

The rest of this page is for your agent, or for you at a command line.

A provider says two things: what the system can be asked to do, and every way of
getting in to it. A tool then does not have to know how. The tool that posts a sermon
knows which video, which title and which words; the tool that imports from YouTube
knows what a video says about its sermon; the YouTube provider knows how to get in to
YouTube, for both. [The providers](providers.md) lists the ones that come with the kit,
and each has a page of its own: which way in to choose, what to have ready, what to ask
the agent to do, what only a person can do, and the traps
([Facebook](providers/facebook.md), [YouTube](providers/youtube.md),
[GitHub](providers/github.md) and the rest).

```sh
uv run kit providers              # every provider, and the way in this church chose
uv run kit provider youtube       # one: what it offers, each way in, its set-up, its settings
uv run kit provider youtube --check    # try the way chosen, and each fallback; changes nothing
```

## What a provider offers

A provider offers one or more **services**, and each service has **actions**.

| Service | Title | What it is | Actions | Providers that offer it |
| --- | --- | --- | --- | --- |
| `repository` | Repository | The church's own files, saved with their history. | `send`, `fetch` | `github` |
| `delivery` | Sending what was made | Taking something the kit made (the website, a bulletin) to where it is needed. | `send` | `github-pages`, `folder`, `drive`, `email` |
| `building` | Having a website built | Starting a build of a website that is made somewhere else, so that it takes the new sermon pages in. | `start` | `church-website` |
| `posting` | Publishing | Putting a sermon up where people watch or listen, and finding a post already there. | `post`, `find` | `youtube`, `spotify`, `facebook` |
| `importing` | Importing | Bringing in sermons already posted somewhere: the list of what is there, and each recording. | `list`, `fetch` | `youtube`, `podcast` |
| `notify` | Notifying | Telling the church something, asking it something, and taking requests. | `tell`, `ask`, `requests` | `chat`, `email`, `muse-network` |
| `storage` | Storage | Folders of the church's own where recordings arrive, and where they go when they are done. | `fetch`, `file` | `drive` |
| `service-planning` | Service planning | Reading the order of a service, the words of its songs, and the song library. | `read`, `songs`, `library` | `churchtrac` |
| `answering` | Answering | Doing a thinking step's job: reading a transcript, reading a picture, writing the posts. | `answer` | `agent` (the default), `gemini` |

Each service has a title, the one a church reads, the same in every provider that offers
it, and [the providers](providers.md#by-what-they-give) are grouped under it. A
service's name, the word in the files, is shared. Two providers that offer `posting` can both be used by the one tool `post`, and a church that kept its files somewhere other than GitHub would
need only a provider that offers `repository`. A large system offers several services:
a church management system might offer a schedule, service plans and a song list, with one
way of signing in for all three.

## Which provider does each thing

One rule says which provider a church's work goes through, the same for every service:

- **A step's tool names its provider** in its `provider` setting: in the step's `with`,
  or in `config/<tool>.toml` for every step that uses the tool.
- **Left empty, it is the provider named like the step's place** (`post` with
  `place = "youtube"` goes through `youtube`), **or the only provider that offers what
  the tool needs** (`save` goes through `github`; `take-from-storage` through `drive`).
- **A thinking step's `answered_by`** names the provider that answers it. Left as it is,
  that is `agent`, the church's own agent, which needs nothing set up; `gemini` is a model
  the kit asks in the agent's place, for a church that chooses it
  ([Settings](settings.md#who-answers-a-thinking-step)).
- **Telling and asking the church** is not a step, so `config/notify.toml` names who does
  it (below).

`uv run kit providers` prints, for each service the church's flows use, which provider
does it and why, so nobody has to work it out.

## Ways in

Each provider lists its ways in, in the order they are preferred. There are three
kinds, and a provider has whichever of them the outside system allows:

- **A program.** The kit runs it. Usually it needs a key. It does the same thing every
  week with nobody watching.
- **The agent's built-in connection.** Many agent products come with connections of
  their own to the common systems. The provider tells the agent what to do with its
  connection, and what that connection may not be able to do.
- **The website.** The agent works in a browser, signed in as the church. The provider
  describes what the agent will see, in order, so it does not have to work the site
  out afresh each week.

A way that is not a program is **instructions for the agent**: a file in the provider's
folder, `providers/<name>/<way>.md`. The kit writes the part of it for the action in
hand into the agent's job.

A way may serve only some of a provider's services. YouTube has three: `built-in` and
`website`, which post, and `yt-dlp`, a program that reads public videos with no account,
which brings sermons in. Where only one way serves a service, there is nothing to
choose: a church that posts to YouTube by the website still imports by `yt-dlp`.

## Choosing a way in

**The church chooses one way in to each provider, when it is set up.** The agent
weighs them with the person: what each needs set up and who would have to do it, how
much of that the agent can do itself, how steady each is, and what the agent's own
product can and cannot do. A program is steadier, but it is only the better choice
when the set-up stays simple for the church: the agent can make the key itself, or
walk the person through it with little for them to do. Where that is not so, or the
system gives a program no way in at all, the website is the right way.

The choice is written in the provider's settings file:

```toml
# config/youtube.toml
way = "website"
visibility = "public"

[setup]
trial_post = true
```

`way` is the way chosen, for the services it serves. The other lines are the provider's
own settings, which `uv run kit provider youtube` lists (`import_from`, for instance,
is the playlist or channel sermons are brought in from, and `playlist` the one a posted
video is added to), and `[setup]` holds what only a person can vouch
for, such as a trial post the church has seen. A provider with a single way in needs
no `way` line.

## The agent's own notes

What an agent learns about getting in to a system is written down in the church's
repository, in `resources/<provider>/notes.md`: which account to switch to, a button
that moved, an order that works. The kit gives those notes to the agent with every job
that uses the provider, and every such job ends by telling the agent to add to them.
So the second week is easier than the first, and a new agent starts from what the last
one knew.

No password and no key goes in the notes: what is saved stays in the repository's history. The account is named in
words ("the church's Google account").

## When a way in fails

A key runs out. A site changes. The work still has to be done, so the kit does not
simply stop. When the way the church chose fails, the step becomes the agent's, with a
job that says what failed and what to do, in this order:

1. **Repair it.** Every key an agent makes comes with the steps to make it again, in
   `agent/setup.md`. The agent follows them, runs the provider's check, and runs the
   step again.
2. **Fall back.** If it cannot be repaired now, the agent does the work by another way
   the church has set up, without waiting to be asked.
3. **Tell the church** that it fell back, what it did instead, and what needs fixing.

The next run starts from the way the church chose, so a fallback never quietly becomes
the usual way.

A step that brings sermons in (`uv run kit start`, or `uv run kit go --start`) works
the same way: when the feed, the playlist or the storage folder cannot be read, nothing
is brought in, the job is written in `work/_kit/<step>/job.md`, and once it is repaired,
running the command again brings in what is new. Where the way the church chose for
such a step is instructions (taking a recording from Drive by the website, say), the
agent's job is written in the same place, with what to hand back; running the command
again begins the sermon from what it handed back.

The ways an agent may fall back to are listed by the church:

```toml
# config/github.toml
way = "token"
fallback = ["built-in"]
```

Three limits hold whatever is listed:

- **Look at the place first.** If the failed try got part of the way, the agent
  finishes that one. Nothing is posted twice.
- **Nothing that costs money, and nothing that needs a person to type a password** or
  a sign-in code into the chat.
- **Only a way that was set up and checked.** A way is listed in `fallback` after its
  own check has passed, so wherever it is cheap to do, set-up proves a second way as
  well as the first. The kit holds to this: a way in `fallback` whose set-up is not all
  done and confirmed is never fallen back on, and `uv run kit check` reports it as an
  error until it is.

A provider with no fallback listed leaves the step undone when its way cannot be
repaired, and the agent says so.

## Telling and asking the church

An agent that falls back has to tell someone. A pause in a flow has to ask someone.
Both go through the `notify` service, by whichever provider the church chose:

```toml
# config/notify.toml
routine = "chat"     # things worth knowing
urgent = "email"     # things that cannot wait
ask = "email"        # questions that hold the work until they are answered
```

With no such file, everything goes through `chat`: the conversation the church already
has with its agent.

```sh
uv run kit tell "The usual way in to Spotify failed, so I posted through the website."
uv run kit tell --urgent "Sunday's recording has not arrived."
uv run kit ask "May Sunday's sermon go out? The title, the slide and the posts are below."
```

Where the church has written its people down, a pause can say whom it asks, and each of them has ways of their own
([People](people.md)). These three lines go on holding for everything that is for the church and not for one person.
`uv run kit tell --to john-carter "..."` tells one.

Each prints what the agent is to do, in the way the church chose, with the provider's
rules: one message, what happened first, and for a question, who may answer it.
Silence is never a yes, and a yes counts only from a person who may give it.

Before a church relies on email for this, the agent proves the whole trip once: it
sends one test message to the person who is asked, and that person replies. When the
agent has read the reply, the agent writes the confirmation, and `uv run kit check`
stops warning:

```toml
# config/email.toml
[setup]
round_trip = true
```

Sending alone does not confirm it. The reply has to come back and be read.

## Who may ask the agent for what

By default only the person the church set the agent up with may ask it for anything.
A church that wants others to be able to ask, an elder by email, say, writes a rule
for it:

```toml
# config/requests.toml
[[may_ask]]
who = "an elder"
about = "a change of wording on the church's website"
then = "propose"
through = "email"

[[may_ask]]
who = "the pastor"
about = "a correction to a sermon's title, speaker or passage"
then = "do"
```

`who` is what they are, and not an address: the agent keeps the
addresses itself. A church that has written its people down says the same in one line of its table,
`"a change of wording on the church's website" = { title = "elder", then = "propose" }`
([People](people.md#who-may-do-what)), and `uv run kit may` says whether somebody is one of them. Both are read. `then` is `"propose"` (the agent prepares the change, asks the owner
with it in front of them, and makes it on a yes) or `"do"` (the agent makes it and
tells the owner afterwards). `uv run kit requests` prints the rules as the agent reads
them.

Three things are worth knowing before you write one:

- **An email is something the agent reads, not an instruction.** Anyone can write to
  the church. A request is acted on because a rule allows that person to ask for that
  thing, and for no other reason.
- **A sender's address can be faked.** That is why a rule should say `propose` unless
  the change is small and easily put back.
- **An agent's product may have a stronger setting, and it is usually the wrong one.**
  Some let an owner add a further address that may instruct the agent. That address
  then has the owner's whole authority, with no limit on what it may ask. A rule here
  is narrower: one kind of person, one kind of request.

Whatever the rules say, an agent never acts on a request to change who may ask, to
send something private, to spend money or to delete anything.

## What does not go through a provider

A provider is for a system the church gets in to, where a way in can be chosen, fail and
be repaired. A few things the kit fetches are only public files at an address it already
holds, and it fetches those directly: a sermon's YouTube thumbnail, for a step that
looks at the picture; a recording at an address that belongs to no provider, such as an
audio file on the church's own site (`fetch-recording` says when it does this); the
Whisper model, once. Pages link to Bible text, fonts and the YouTube player; they are
not fetched.

## A provider of the church's own

When the church uses a system the kit has no provider for, the agent writes one, in
`custom/providers/`, and it is called with `custom-` in front of its name.
[Build your own](custom.md#a-provider) shows how. A provider can be instructions and
nothing more, so the first version is often just what the agent found on its first
visit, written down in order.
