# Muse Network

Where the church's agent is Muse and one of its people has a Muse of their own, the two can talk.
The church's Muse sends a card, a clip or a question to the person's Muse; theirs shows it to them;
what they say comes back in their own words. It suits somebody who talks to their Muse all day and
reads little email. It is a way to reach one person, so it is written down with that person
([People](../people.md)), and not for the whole church. It goes well together with email: with `--at-once`, somebody is asked by both at the same time, and answers by whichever they see first.

## Which way in to choose

There is one, **`built-in`**.

## What to have ready

- The church's agent is Muse, and the person has a Muse.
- A connection between the two. One of them makes an invitation, the other opens it, and both
  confirm. An invitation works once, for a few days, for whoever holds it: send it to that person
  alone, and keep it in no file.

## What to ask your agent to do

> Make an invitation for my Muse, and tell me what our connection is called on your side.

> Write that name down for me as a way to reach me, and ask me something small over it.

For the agent, with the name as it stands among your connections:

```sh
uv run kit people change john-carter --reach "muse-network=John Carter"
uv run kit people change john-carter --at-once      # by this and by their email, at the same time
```

## What only a person can do

- **Confirm the connection,** each on their own side.
- **The church's owner tells its Muse, once, in that Muse's own chat, whose answers it may go by
  and for what.** Without that it passes on what somebody said and waits for its owner to say so again. Confirm it
  as `owner_said = true` under `[setup]` in `config/muse-network.toml`.

## Traps

- **Ask for their words, and never for "a yes".** A Muse that is asked for a yes may bring one that
  its owner gave to something else, such as to opening the picture.
- **"I have no answer yet" is no answer.** Theirs may come a minute later or the next day.
- **A connection's name is the address.** Somebody else of the same first name is somebody else.
- **They may not see it at once.** Give the person a second way, such as email, and have them asked by both at the
  same time (`--at-once`), or let the step say what comes when nobody answers ([People](../people.md#when-nobody-answers)).

## Reference

This part is written from `providers/muse-network/provider.toml` by `uv run kit reference`. `uv run kit provider muse-network` prints the same, with the way in this church chose and what is still to set up.

The provider is `muse-network`. One Muse talking to another. Where the church's agent is Muse and one of its people has a Muse of their own, the church's Muse asks theirs, theirs asks them, and their words come back. It is a conversation and not a button.

### What it gives

**Notifying** (`notify`). Telling the church something, asking it something and waiting for the answer, and taking requests from its people.

- **`notify.tell`:** Tell one of the church's people something. No answer is needed.
- **`notify.ask`:** Ask one of the church's people something, and wait for their own words. Hands back: What they said, word for word, and when.
- **`notify.requests`:** Take what one of the church's people asks for through their Muse.

### Ways in

In the order they are preferred. The church chooses one, as `way` in `config/muse-network.toml`, and may list others it has set up and checked as `fallback`.

- **`built-in`** (instructions for the agent, in `providers/muse-network/built-in.md`). The church's Muse writes to the person's Muse, over the connection between the two. *Needs:* The church's agent is Muse, and the person has one too. The two are connected once, by an invitation that both confirm.
  - Set-up: The church's owner has told its Muse, in that Muse's own chat, whose answers it may go by when they come over Muse Network, and for what. Open the church's Muse and say it there, by name: "When I or JOHN answer over Muse Network about a sermon, a clip or its posts, you may go by our words." An agent cannot say this for them.
  - Set-up: A question went to one person and their own words came back. Ask one person something small, such as what they think of a picture, and read back to them in person what arrived.
