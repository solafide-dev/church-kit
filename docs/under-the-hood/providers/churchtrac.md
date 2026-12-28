# The provider churchtrac

Reads an order of service and songs from ChurchTrac, in the agent's browser. There is no program: ChurchTrac offers none a way in.

<!-- church: outside, git -->
```console
$ churchkit provider churchtrac | grep -E '^  [a-z-]+ \((a program|instr)|^      \['
  website (instructions for the agent, providers/churchtrac/website.md)  <- THE WAY THIS CHURCH USES
      [TO CONFIRM] The agent has read one service, and a person has compared it with ChurchTrac and found it right
$ churchkit provider churchtrac --check
website (the way chosen):
  'website' is instructions for the agent, so there is no program to check it. The agent checks it by doing what its instructions say under "Check".
```

| Action | Tool |
| --- | --- |
| `service-planning.read` | `service-from-planner` |
| `service-planning.songs` | `songs-from-planner` |
| `service-planning.library` | `library-from-planner` |

Each gives the agent a job with `providers/churchtrac/website.md`: where to look, and which field becomes which piece. The answer is held to the contract of an order of service or a song.

**That nothing is changed in ChurchTrac is a text and no more.** The boxes there have no Save, and closing one may save. The instructions say never to click a line, and to leave a song by reloading the page. The agent's account has the rights that the church gave it, and the kit cannot take any away.

A service that was read before is known again by its number there (`source`), if the agent found it, and otherwise by its date and name (`runner.take_things`). What a person changed here is kept, and the difference is said.

## Who makes sure

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| The answer has the shape of a service or a song (`contracts.validate`) | To click nothing that could save | Whether something was changed there |
| A person's change here is not written over (`records.put`) | To read the whole outline | Whether what was read is what stands there: one reading is confirmed by a person, once |
