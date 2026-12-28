# The provider facebook

Puts a sermon's video, a clip or a story on the church's Page: by a program with a token, or by the agent.

<!-- church: outside, git -->
```console
$ churchkit provider facebook | grep -E '^  [a-z-]+ \((a program|instr)|^      \['
  built-in (instructions for the agent, providers/facebook/built-in.md)
      [TO CONFIRM] The agent has posted to the Page once as a trial by its built-in connection, and the church has seen it
  website (instructions for the agent, providers/facebook/website.md)
      [TO CONFIRM] The agent has posted to the Page once as a trial in the browser, and the church has seen it
  token (a program)
      [TO CONFIRM] The token reads the church's Page
      [TO CONFIRM] A sermon has been posted to the Page once as a trial with the token, and the church has seen it
$ churchkit provider facebook --check
No way in to Facebook is chosen yet. Write `way = "..."` in config/facebook.toml.
[exit 1]
```

| Way | Who posts |
| --- | --- |
| `built-in` | the agent, by its own connection |
| `website` | the agent, in a browser |
| `token` | `providers/facebook/provider.py`, by Meta's Graph API |

## The way `token`, a sermon

```mermaid
flowchart TD
  A[same title or words<br>among the 25<br>newest videos?] -- yes --> Z[that one]
  A -- no --> B{a note of an<br>earlier try?}
  B -- yes --> C[ask after it]
  B -- no --> D[upload in parts]
  D --> E[write the note]
  E --> F[last request:<br>it is out]
  F --> G[wait until<br>processed]
  C --> G
  G --> H[captions]
```

- **The note** is `begun-facebook.json` in the sermon's folder in `work/`: Facebook's id of the video, written before the request that puts it out (`upload`). If the answer to that request is lost, the next try asks after this id and posts no other (`taken_up`). `runner._write_down` deletes the note once the post is on the record.
- **While it is not known whether it is out,** a failure is `providers.MayYetCome`, and the agent's job forbids to post it another way.
- **It waits up to half an hour** for Facebook (`PATIENCE`), and prints nothing meanwhile.
- **Captions** come after the post. If they fail, the post stands, and a line says so.
- **A clip** goes the same way, after its size and length were looked at (`fits`): upright, 3 to 90 seconds. **A story** goes to an address of its own, 3 to 60 seconds. It has no words, so nobody can look for it: the note and the record are all there is.

The look is at 25 videos. A sermon that was posted by hand and is older than those is not found. A video with the same title as another sermon is taken for this one, unless it is known as a clip.

`--check` reads the Page's name and its newest videos. That the token may post is only shown by a post, and the check says so.

None of this could be run here, since it needs Facebook. It was read in the code.

## A trial for all three

`trial_post` is one name for the three ways, and `trial_clip` and `trial_story` are too ([churchkit provider](../commands/provider.md)).

## Who makes sure

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| By `token`: no second post while the first may still come (`may_yet_come`) | By the agent's ways: to look first, and to post as the Page | Whether the post can be seen by people who are signed out |
| The token follows no redirect (`web.NoRedirect`) | To show the church a trial | Which way the confirmed trial was made by |
| `churchkit go` waits for a trial, by `token` (`runner.awaiting_trial`) |  | Whether Facebook's own label for AI is seen |
