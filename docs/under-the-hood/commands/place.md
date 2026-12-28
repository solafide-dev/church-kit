# `churchkit place`

Lists everything in the church's files that names a place it posts to.

## When to reach for it

Before a place is taken out, or its way of posting is changed. To see one provider's set-up, `churchkit provider NAME`. Afterwards the agent knows which files have to change together. It changes nothing itself.

## What it does

`places.whole` looks in the steps of each flow, in every file of `config/` but the place's own, in the sermons that the website plays from there, and in words that are written for it and not posted.

## Files

Read: `flows/`, `config/*.toml`, every sermon and clip. Written: nothing.

## What it prints

<!-- church: busy -->
```console
$ churchkit place facebook
Nothing names Facebook.
$ printf 'places = ["youtube", "facebook"]\n' > config/write-posts.toml
$ sed -i '$a\\n[steps.facebook]\ntool = "post"\nwith = { place = "facebook" }' flows/poster.toml
$ churchkit place Facebook
Facebook, everywhere it is named

In the flows:
  flows/poster.toml, the step 'facebook' posts there

In the settings:
  config/write-posts.toml: places

To take Facebook out: change a copy of each flow above, and each of those settings, together. `churchkit map FLOW --to COPY.toml` shows the flow, and `churchkit agree` all of it.
What is posted there stays, and so does the note of it on each sermon.
$ churchkit place facebok
Nothing names Facebok.
```

A name with a mistake in it gets the same answer as a place that nothing names. A flow with problems is passed over, with no word of it.

## Twice, and broken off

It only reads.

## What comes next

It names `churchkit map FLOW --to COPY.toml` and `churchkit agree`.

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| Every step and setting whose value is the place's name is found | To change all of them together | A place that is named only in a pause's words, a note or a prompt: `churchkit place` reads `with`, and not those |

Belongs with: [`map`](map.md), [`flows`](flows.md), [`provider`](provider.md).
