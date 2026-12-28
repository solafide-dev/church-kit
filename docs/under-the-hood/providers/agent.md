# The provider agent

The church's own agent as the one who answers thinking steps: the default for the service `answering`.

<!-- church: outside, git -->
```console
$ churchkit provider agent | grep -E '^  [a-z-]+ \((a program|instr)|^      \['
  itself (instructions for the agent, providers/agent/itself.md)  <- THE WAY THIS CHURCH USES
$ churchkit provider agent --check
itself (the way chosen):
  'itself' is instructions for the agent, so there is no program to check it. The agent checks it by doing what its instructions say under "Check".
```

There is no program and nothing to sign in to. `default_for = ["answering"]` in its `provider.toml` makes it the answer where a tool's `answered_by` is empty (`providers.default`, `providers.answerer_of`).

## What happens

A step whose tool has `service = true` (`read-transcript`, `read-picture`, `write-posts`, `write-clip-posts`) asks `providers.answers_by_program`. For the agent that is no, so `runner._do` writes `work/SERMON/STEP/job.md` and ends with "Waiting". The agent writes `answer.json` or `answer.md` beside it and runs the same
command again. `runner.accept` holds the answer to the task's contract.

The text `providers/agent/itself.md` is **not** put into that job: `runner.prepare` adds a way's text only for tools that work through a provider. What stands there reaches an agent only if it opens the file.

A model that was to answer and failed ([gemini](gemini.md)) leaves its job here too, with what failed.

## Who makes sure

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| The answer has the shape of the contract (`runner.check_output`) | To use only what is in the material | Whether the answer is true |
| A person's own word is not written over (`records.put`) | To hand back `null` for what it does not know | Which model the agent is |
