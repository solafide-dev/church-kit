# The provider chat

The conversation between the agent and the church's owner: how the church is told and asked when it chose nothing else.

<!-- church: outside, git -->
```console
$ churchkit provider chat | grep -E '^  [a-z-]+ \((a program|instr)|^      \['
  chat (instructions for the agent, providers/chat/chat.md)  <- THE WAY THIS CHURCH USES
$ churchkit provider chat --check
chat (the way chosen):
  'chat' is instructions for the agent, so there is no program to check it. The agent checks it by doing what its instructions say under "Check".
```

`notify.DEFAULT` is this provider. `churchkit tell` and `churchkit ask` write out a job with the text of `providers/chat/chat.md`, and send nothing: the agent says it in its own chat.

```console
$ churchkit tell "The website is up again."
# Tell the church this

The website is up again.

### Getting in to The agent's own chat: the way "chat"

Write in the conversation you have with the church. Use plain words and keep it short:
a person reads this on a phone.

Say it once, in a message of its own, with what happened first and what, if anything,
they need to do. Do not bury it in a longer report.

When you learn something that would have saved you time here (a page that moved, a button's new name, an order that works), write it in `resources/chat/notes.md` before you finish, so the next run starts from it.
```

Its instructions have no part "Check", though `--check` points to one.

There is no program on the way back either. Whoever writes in that chat counts as the owner by a sentence in the text. The kit does not see the chat.

## Who makes sure

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| The words that were to be told are in the job as they were given (`notify.job`) | To say it once, by itself, and to wait for an answer | Whether it was said, and whether anybody read it |
| Nothing | To take no silence for a yes | Who writes in the chat |
