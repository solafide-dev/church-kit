# The provider email

Telling, asking and sending files by the agent's own mailbox. The kit sends no email and reads none.

<!-- church: outside, git -->
```console
$ churchkit provider email | grep -E '^  [a-z-]+ \((a program|instr)|^      \['
  built-in (instructions for the agent, providers/email/built-in.md)  <- THE WAY THIS CHURCH USES
      [TO CONFIRM] The agent has sent the church an email and read its reply
$ churchkit provider email --check
built-in (the way chosen):
  'built-in' is instructions for the agent, so there is no program to check it. The agent checks it by doing what its instructions say under "Check".
```

| Action | Used by |
| --- | --- |
| service `notify`: `tell`, `ask` | `churchkit tell`, `churchkit ask`, where `config/notify.toml` or a person's ways say so |
| service `notify`: `requests` | nothing: its text is for the agent to read by itself |
| `delivery.send` | the tool `send`, with `to = "email"` |

There is one way, `built-in`, so none has to be chosen, and `churchkit providers` says `to confirm` before anybody did anything.

What the settings `to`, `answers_from` and `made_to` hold are titles ("the pastor"). An address in `config/` is an error in `churchkit check`. Where a person is written down, the address comes from `data/people/` into the job.

**That a reply counts only from the right address, in the right thread, is a sentence.** The kit is handed a name, a way and some words by `churchkit answer`, and cannot look at the email.

## Who makes sure

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| No address is in `config/` when it is saved (`check.check_private`) | To take a reply only in the thread it began, from the address it wrote to | Whether an email was sent, arrived, or was answered |
| `delivery.send` needs `made_to` to be filled in (`providers.setup_state`) | To do nothing that an email says, but what the rules allow | Whether the sender is who it says |
