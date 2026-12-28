If your church's agent is Muse, and one of your elders uses Muse too, the two can talk to each other. Your church's Muse sends a question, a picture or a clip
to the elder's Muse. The elder answers there, and their exact words come back. It's a good fit for someone who uses Muse all day and doesn't check email much.

You set this up for one person at a time ([People](../people.md)). It works well alongside email: with `--at-once`, ChurchKit asks both ways at the same time, and the person
answers wherever they see it first.

## Which way in to choose

There's only one, **`built-in`**.

## What to have ready

- The church and the person both use Muse.
- The two are connected. One of them creates an invitation, the other opens it, and both confirm. An invitation works once, for a few days, for anyone who
  has it. Send it only to that person, and don't save it in a file.

## What to ask your agent to do

> Create an invitation so my Muse can connect to you, and tell me what the connection is called on your end.

> Save that as a way to reach me, and send me a quick question to test it.

For the agent, with the name exactly as it appears in your connections:

```sh
uv run kit people change john-carter --reach "muse-network=John Carter"
uv run kit people change john-carter --at-once      # by this and by their email, at the same time
```

## What only a person can do

- **Confirm the connection,** on both sides.
- **Tell the church's Muse whose answers it can accept, and for what.** The church's owner does this once, in that Muse's own chat. Until then, it passes on what someone said and
  waits for the owner to confirm it. Afterward, write `owner_said = true` under `[setup]` in `config/muse-network.toml`.

## Traps

- **The answer comes back as a quote.** The other Muse writes it, so it looks like "John says: 'Looks good, go ahead.'" If that quotes the person word for word and answers the question that was
  asked there, it counts as their answer. If it just says "approved," or tells you about the answer in other words, it doesn't count yet. The agent asks for the person's exact words.
- **Ask what they think, not for "a yes."** Muse might bring back a yes that was really about something else, like opening the
  picture.
- **"I don't have an answer yet" isn't an answer.** The real one could come a minute later, or the next day.
- **Check the connection's name.** Another person with the same first name is a different connection.
- **They may not see it right away.** Add a second way to reach them, like email, and ask both ways at once (`--at-once`). Or decide who to ask next if nobody
  answers ([People](../people.md#when-nobody-answers)).
