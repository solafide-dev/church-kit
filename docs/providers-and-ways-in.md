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

A provider describes what a service can do, and every way to get into it. That keeps the tools simple. The tool that posts sermons only knows the video, the title and the
description. The YouTube provider knows how to get into YouTube. Each provider has its own page ([Facebook](providers/facebook.md), [YouTube](providers/youtube.md),
[GitHub](providers/github.md) and [the rest](providers.md)) that explains what you need, how to set it up, what to ask
your agent, and what to watch out for.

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
| `delivery` | Sending what was made | Sending something ChurchKit made, like the website or a bulletin, to where you need it. | `send` | `github-pages`, `folder`, `drive`, `email` |
| `building` | Having a website built | Rebuilding your main website, so it picks up new sermon pages. | `start` | `church-website` |
| `posting` | Publishing | Posting a sermon, or finding a post that's already there. | `post`, `find` | `youtube`, `spotify`, `facebook` |
| `importing` | Importing | Bringing in sermons you've already posted. | `list`, `fetch` | `youtube`, `podcast` |
| `notify` | Notifying | Telling you something, asking a question, and taking requests. | `tell`, `ask`, `requests` | `chat`, `email`, `muse-network` |
| `storage` | Storage | Your folders for new recordings and finished ones. | `fetch`, `file` | `drive` |
| `service-planning` | Service planning | Reading your order of service, lyrics and song library. | `read`, `songs`, `library` | `churchtrac` |
| `answering` | Answering | Reading a transcript, reading a picture, or writing the posts. | `answer` | `agent` (the default), `gemini` |

[The providers](providers.md#by-what-they-give) are grouped by service. Any provider that offers `posting` works with the tool `post`. If you wanted to keep your files somewhere other than GitHub, you'd
only need a provider that offers `repository`. One provider can offer several services.
Church management software, for example, might offer a schedule, service plans and a song list, all with one
sign-in.

## Which provider does each thing

ChurchKit chooses a provider the same way every time:

- **You can name it** in the tool's `provider` setting, either in the step's `with`
  or in `config/<tool>.toml` for every step that uses that tool.
- **If you don't, it uses the one with the same name as the place** (`post` with
  `place = "youtube"` uses `youtube`), **or the only one that can do the
  job** (`save` uses `github`, and `take-from-storage` uses `drive`).
- **For reading and writing steps, `answered_by`** decides. Normally that's
  `agent`, your own agent, with nothing to set up. You can choose `gemini`
  instead
  ([Settings](settings.md#who-answers-a-thinking-step)).
- **For telling you things and asking questions,** `config/notify.toml` decides
  (below).

`uv run kit providers` shows which provider your flows use for each service, and why.

## Ways in

Each provider lists its ways in, with the best one first. There are three
kinds:

- **A program.** ChurchKit runs it, usually with a key. It works the same way every
  week with nobody watching.
- **Your agent's own connection.** Many AI agents can already connect to common
  services. The provider tells the agent how to use its connection, and what that connection might not be able to
  do.
- **The website.** Your agent uses a browser, signed in as the church. The provider
  describes each screen in order, so the agent doesn't have to figure out the site every week.

If a way isn't a program, it's **a set of instructions for the agent**, in
`providers/<name>/<way>.md`. ChurchKit adds the right part to the agent's job.

Some ways only cover part of what a provider does. For YouTube, `built-in` and
`website` post videos, and `yt-dlp`, a program that reads public videos without an account,
imports them. When there's only one way to do something, you don't have to choose.
You can post through the website and still import with `yt-dlp`.

## Choosing a way in

**You choose one way in for each provider during setup.** Your agent explains what each one takes to set up, who
has to do it, how reliable it is, and what the agent itself can do. A program is the most reliable, but it's only the better choice
if it's easy to set up. Either the agent can make the key by itself, or it can
walk you through it without much work on your part. If not, or if
the service doesn't let programs in, use the website.

Your choice goes in the provider's settings file:

```toml
# config/youtube.toml
way = "website"
visibility = "public"

[setup]
trial_post = true
```

`way` is the one you chose. The other lines are the provider's
own settings. `uv run kit provider youtube` lists them all. `[setup]` is for things only a person can
confirm, like a test post that the church has seen. If a provider only has one way in, you don't need
a `way` line.

## The agent's own notes

As your agent learns its way around a service, it writes notes in
`resources/<provider>/notes.md`: which account to switch to, a button
that moved, the order that works. ChurchKit includes those notes with every job
that uses the provider, and reminds the agent to add to them.
So the second week goes more smoothly than the first, and a new agent doesn't have to start
over.

Never put a password or a key in the notes, because everything saved stays in the repository's history. Describe the account in
words ("the church's Google account").

## When a way in fails

Keys expire, and websites change. When the way you chose stops working, ChurchKit gives your agent a
job that says what failed and what to do:

1. **Fix it.** The steps for making each key again are in
   `agent/setup.md`. The agent follows them, runs the provider's check, and tries the
   step again.
2. **Use a backup.** If it can't fix the problem right away, the agent uses another way
   you've already set up, without waiting to ask.
3. **Tell you** what it did, and what needs to be fixed.

The next run goes back to the way you chose, so a backup never quietly becomes
the normal way.

Importing works the same way (`uv run kit start`, or `uv run kit go --start`). If ChurchKit can't read the feed, the playlist or the shared folder, it
doesn't bring anything in. It writes the job in `work/_kit/<step>/job.md`. After the agent fixes the problem, run
the command again. If the agent does the importing itself, like getting a recording from Google Drive in a browser, its
job is in the same place. After it's done, run the command
again to start the sermon.

You list the backups:

```toml
# config/github.toml
way = "token"
fallback = ["built-in"]
```

There are three limits:

- **The agent checks the site first.** If the first try got partway, it
  finishes that one. Nothing gets posted twice.
- **A backup can't cost money, and it can't need anyone to type a password** or
  a sign-in code into the chat.
- **A backup has to be set up and tested first.** Only add a way to `fallback` after its
  check passes. ChurchKit won't use one that isn't finished, and `uv run kit check` reports it as an
  error. If it's easy to do, set up a backup when you set up the first way.

If you don't have a backup and the agent can't fix the problem, the step waits, and the agent tells
you.

## Telling and asking the church

You decide how your agent tells you things and asks you questions:

```toml
# config/notify.toml
routine = "chat"     # things worth knowing
urgent = "email"     # things that cannot wait
ask = "email"        # questions that hold the work until they are answered
```

Without this file, everything goes through `chat`, the conversation you already
have with your agent.

```sh
uv run kit tell "The usual way in to Spotify failed, so I posted through the website."
uv run kit tell --urgent "Sunday's recording has not arrived."
uv run kit ask "May Sunday's sermon go out? The title, the card and the posts are below."
```

**If your church has an admin,** `uv run kit ask` goes to the admin, in the ways you've saved for them ([People](people.md)), and not by `ask` in this file. If they're asked every way at once, that goes for this too.

If you've added people, a pause can name who to ask, and each person has their own ways to be reached
([People](people.md)). `routine` and `urgent` still apply to messages for the church in general.
`uv run kit tell --to john-carter "..."` sends a message to one person, and `uv run kit ask --to john-carter "..."` asks them
[a question that needs no yes](people.md#a-question-that-needs-no-yes).

These commands print instructions for the agent: send one message, say what happened first, and for a question, who's allowed to answer.
No answer never counts as a yes, and a yes only counts from someone who's allowed to give it.

Test email before you count on it. The agent
sends a message to the person who'll be asked, and that person replies. Once the
agent has read the reply, it confirms that here, and `uv run kit check`
stops reminding you:

```toml
# config/email.toml
[setup]
round_trip = true
```

Sending the message isn't enough. The reply has to come back, too.

## Who may ask the agent for what

Normally, only the person who set up the agent can ask it to do things.
To let someone else ask, like an elder by email, add a rule:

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

Use a title for `who`, not an address. The agent keeps the
addresses. If you've added people, you can write the same rule in one line of `config/who-may.toml`,
`"a change of wording on the church's website" = { title = "elder", then = "propose" }`
([People](people.md#who-may-do-what)), and `uv run kit may` tells you whether someone is allowed. ChurchKit reads both places. With `"propose"`, the agent prepares the change, shows it to the owner (the person who set up the agent), and waits for a yes. With `"do"`, the agent makes the change and
tells the owner afterward. `uv run kit requests` lists the rules.

Before you write a rule:

- **An email isn't an instruction by itself.** Anyone can write to
  your church. The agent only acts on a request if a rule lets that person ask for that
  thing.
- **A sender's address can be faked.** Use `propose` unless
  the change is small and easy to undo.
- **Your agent may have its own setting for this, and it's usually too broad.**
  Some agents let you add another email address that can give instructions. That address
  can then ask for anything you can. A rule here
  only covers one kind of person and one kind of request.

No matter what the rules say, the agent never acts on a request to change who can ask, to
send something private, to spend money or to delete anything.

## What does not go through a provider

ChurchKit downloads a few public files directly, without a provider: a sermon's YouTube thumbnail, a recording at a plain web address, like an
audio file on your church's website (`fetch-recording` tells you when it does this), and the
Whisper model, once. Your web pages link to Bible text, fonts and the YouTube player, but ChurchKit doesn't
download those.

## A provider of the church's own

If you use a service ChurchKit doesn't have a provider for, your agent can build one in
`custom/providers/`. Its name starts with `custom-`.
[Build your own](custom.md#a-provider) shows how. A provider can be nothing more than
instructions, so the first version is often just the steps your agent wrote down the first time it
signed in.
