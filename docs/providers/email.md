# Email

Your agent can email you to tell you what it did, ask a question, or get your approval before it posts something. Other people can email requests too, if you allow
it. Email reaches you wherever you are, and you have a record of what was asked and answered.

## Which way in to choose

There's only one, **`built-in`**. Your agent uses its own mailbox, or a church mailbox
you've connected to it. In `config/notify.toml`, you choose which messages come by email
([Providers and ways in](../providers-and-ways-in.md#telling-and-asking-the-church)).

## What to have ready

- **A mailbox your agent can send from and read.**
- **Who should get the emails, and whose answer counts.** In the settings, use titles like "the pastor" or "the church
  office." The addresses go in your agent's own settings, or with
  [the people you've added](../people.md) to ChurchKit.

## What to ask your agent to do

> From now on, ask for my approval by email, the way https://solafide.dev/church-kit/providers/email/ describes. Send me a test first, and make sure you can read my
> reply.

For the agent:

1. Write what each person is, never an address:

   ```toml
   # config/email.toml
   way = "built-in"
   to = "the pastor"
   answers_from = "the pastor"
   subject = "Sermons"
   ```

   In `config/notify.toml`, write which messages go by email (`ask = "email"`, for example).
2. Send a short test that asks for a reply. Once you've read the reply, write
   `round_trip = true` under `[setup]` in `config/email.toml`. Don't write it before then. Sending isn't enough; you have to get the
   answer back.
3. In `agent/setup.md`, describe which mailbox you send from and where the addresses are kept.

## What only a person can do

- Reply to the test.
- Verify their own address, if the agent's mailbox only takes instructions from verified addresses. The mailbox sends them a code.

## Traps

- **Anyone can send an email, and a sender's address can be faked.** Your agent reads email, but it only acts on a request if
  your church's rules allow it (`uv run kit requests`).
- **No answer doesn't count as a yes.** Nothing gets posted. The agent sends one reminder, after the amount of time you agreed on.
- **Email addresses don't belong in settings or notes.** ChurchKit refuses to save one in `config/` or `agent/`. Keep them in the agent's own settings, or
  with the person in `data/people/`.
- **Be careful with "trusted" or "verified" senders.** Some agents let a verified address do anything the owner can do. If you just want an elder to be able to
  ask for small things, write a rule in `config/requests.toml` instead.

## Reference

This part is written from `providers/email/provider.toml` by `uv run kit reference`. `uv run kit provider email` prints the same, with the way in this church chose and what is still to set up.

The provider is `email`. Email between the agent and the church's people. It reaches a person wherever they are, and the thread is a record of what was asked and what was answered. An email's sender can be faked, so who may ask for what is the church's rule, not the email's word.

### What it gives

**Notifying** (`notify`). Telling the church something, asking it something and waiting for the answer, and taking requests from its people.

- **`notify.tell`:** Tell the church something. No answer is needed.
- **`notify.ask`:** Ask the church something and wait for the answer of the person who may give it. Hands back: What was answered, who answered, and when.
- **`notify.requests`:** Take what the church's people ask for by email.

**Sending what was made** (`delivery`). Taking something the kit made to where it is needed.

- **`delivery.send`:** Email a file the kit made to those the church named.

### Ways in

In the order they are preferred. The church chooses one, as `way` in `config/email.toml`, and may list others it has set up and checked as `fallback`.

- **`built-in`** (instructions for the agent, in `providers/email/built-in.md`). The agent sends and reads email through a mailbox or a connection its own product gives it. *Needs:* An agent that can send email and read the replies. The addresses are in the agent's own settings; or, for somebody the church has written down, with that person (docs/people.md).
  - Set-up: The agent has sent the church an email and read its reply. Send the person a short test, have them reply, and read the reply back to them in the chat.

### Settings

In `config/email.toml`, beside `way` and `fallback`:

| Setting | What it is | Unless the church says otherwise |
| --- | --- | --- |
| `to` | Who is written to, in words, by what they are: "the pastor", "the church mailbox". Never an address: those stay in the agent's own settings, or with the person in data/people/. | `""` |
| `answers_from` | Whose reply counts as the church's answer, in words, by what they are. Never an address. | `""` |
| `subject` | How the subject line begins, so the church can find these emails. | `"Sermons"` |
| `made_to` | Who is sent what the kit makes (a bulletin, a presentation), in words, by what they are: "the church office". Never an address. | `""` |
