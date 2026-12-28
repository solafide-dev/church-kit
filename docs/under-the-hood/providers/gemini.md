# The provider gemini

Google's model, asked by the kit in the agent's place for a thinking step.

<!-- church: outside, git -->
```console
$ churchkit provider gemini | grep -E '^  [a-z-]+ \((a program|instr)|^      \['
  key (a program)  <- THE WAY THIS CHURCH USES
      [TO DO] A Gemini key is available to this machine
$ churchkit provider gemini --check
key (the way chosen): FAILED
  GEMINI_API_KEY is not set, so Gemini cannot be asked. Make a free key at aistudio.google.com and put it in .env or the machine's environment.
[exit 1]
```

A tool uses it with `answered_by = "gemini"`, in `config/TOOL.toml` or on a step. `runner._do` then calls `key_answering_answer` in `providers/gemini/provider.py` with the same instructions and the same material as the agent would have.

- The key is `GEMINI_API_KEY`, or one in an agent's store.
- When Gemini is busy (429, 500, 503) it is asked four times, with 20, 40 and 60 seconds between.
- When it fails, the job goes to the agent with what failed, and "tell the church". No setting is needed for that.
- An answer that does not fit the contract is refused. The kit does not ask again by itself, and the step ends as `refused`.
- `churchkit go` can do such a step with nobody there, where for the agent it would stop.

**What is sent to Google** is the whole material: the transcript of the sermon, or the picture. The job says so to nobody.

## Who makes sure

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| The answer has the shape of the contract (`runner.accept`) | To tell the church when it fails | Whether the answer is true |
| A failure does not lose the step: the agent gets it (`runner._do`) |  | Whether the church knows that its transcripts go to Google |
