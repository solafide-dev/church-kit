# The provider spotify

Posts a sermon as an episode at Spotify for Creators, in the agent's browser. There is no other way in.

<!-- church: outside, git -->
```console
$ churchkit provider spotify | grep -E '^  [a-z-]+ \((a program|instr)|^      \['
  website (instructions for the agent, providers/spotify/website.md)  <- THE WAY THIS CHURCH USES
      [TO CONFIRM] The agent has posted an episode once as a trial, and the church has seen it
$ churchkit provider spotify --check
website (the way chosen):
  'website' is instructions for the agent, so there is no program to check it. The agent checks it by doing what its instructions say under "Check".
```

The step is the tool `post` with `place = "spotify"`. `run` in `tools/post/tool.py` is not used; `prepare` is, which gives the agent a square copy of the card (`picture = "square"` in `provider.toml`).

What comes back is held to the contract of `posts` and `media`, and the address is not opened.

- **With `also_feed`** the agent is to hand back a second entry, `podcast`, with the address of the sound. If the feed has not caught up, `runner.fill_from_feed` adds it in a later `churchkit go`.
- **`posting.find` in `website.md` names a wrong field.** It asks for the time as `at`. In a post, `at` is the place, and the time is `when`. An answer written that way goes on the record under a place called by a time, the step fails, and it asks for a post again:

<!-- hidden:
mkdir -p work/2026-12-27-the-good-shepherd custom/none
printf x > work/2026-12-27-the-good-shepherd/recording.mp3
sed -i 's/"hall"\]/"spotify"]/; s/place = "hall"/place = "spotify"/; s/steps.hall/steps.spotify/; s/\["hall"\]/["spotify"]/' flows/sunday.toml
sed -i 's/"hall": {/"spotify": {/; s/words.hall/words.spotify/' data/progress/sermon/2026-12-27-the-good-shepherd.json
churchkit flows write
churchkit pass 2026-12-27-the-good-shepherd approve --by "the pastor"
churchkit do 2026-12-27-the-good-shepherd spotify
-->
```console
$ grep -n "went up as" providers/spotify/website.md
63:when it went up as `at`, and put nothing up. If it is not there, say so.
$ echo '{"posts": [{"at": "2026-12-28T15:00:00+00:00", "url": "https://creators.spotify.com/episode/7", "id_there": "7"}]}' > work/2026-12-27-the-good-shepherd/spotify/answer.json
$ churchkit do 2026-12-27-the-good-shepherd spotify
  posts: saved
  Not done: nothing came back for the posts, which this step is there to give. Put right what stopped it, then do the step again.
Failed.
[exit 1]
$ churchkit next
2026-12-27-the-good-shepherd  (flow: sunday)
  ready   spotify: Post the sermon to a place (the agent)
            churchkit do 2026-12-27-the-good-shepherd spotify
  later   publish: Save the church's work to its repository (code), after spotify
```

## Who makes sure

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| In a flow, no job before the yes and the day (`flows.state`) | To look under Episodes before it posts | Whether the episode is there |
| The answer has the right shape (`runner.check_output`) | To upload sound, or video, as `send` says | Whether `at` is the place that was meant |
|  | To date the episode as the sermon | Whether the feed has the episode |
