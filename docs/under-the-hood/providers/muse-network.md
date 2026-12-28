# The provider muse-network

Tells and asks one person through their own Muse, where the church's agent is Muse too.

<!-- church: outside, git -->
```console
$ churchkit provider muse-network | grep -E '^  [a-z-]+ \((a program|instr)|^      \['
  built-in (instructions for the agent, providers/muse-network/built-in.md)  <- THE WAY THIS CHURCH USES
      [TO CONFIRM] The church's owner has told its Muse, in that Muse's own chat, whose answers it may go by when they come over Muse Network, and for what
      [TO CONFIRM] A question went to one person and their own words came back
$ churchkit provider muse-network --check
built-in (the way chosen):
  'built-in' is instructions for the agent, so there is no program to check it. The agent checks it by doing what its instructions say under "Check".
```

There is no program. `churchkit ask --to WHO` and a pause that names whom it asks write the text of `providers/muse-network/built-in.md` into the job, with the name of the connection from the person's record.

The other Muse brings back a quote. The text says when a quote counts as the person's answer: from that connection, to that question, word for word, and after the owner has allowed it. The kit is given the words by `churchkit answer --way muse-network`. **It cannot tell a quote from a retelling.**

It is `to confirm` until two lines are written under `[setup]`: that the owner has said whose words count (`owner_said`), and that one question came back (`round_trip`).

## Who makes sure

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| An answer is taken from somebody who is written down with this way (`agreed.check_way`) | To send the whole question, and to take only quoted words | Whether the words are the person's |
| Nothing goes out by the kit itself | To write the invitation nowhere: it is a key | Who else has the invitation |
