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
