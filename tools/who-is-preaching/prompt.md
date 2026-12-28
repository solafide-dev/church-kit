Say who is preaching, in each shot of this clip. The picture will be cut upright around that
person, so it must be the right one: the nearest person is often somebody in a pew, and the
largest is often in the choir.

There is one picture of each shot, from its middle, listed below with the people that were found
in it. Each has a number on them in the picture.

**Open each picture and look.** Then write, for each shot, one of these:

- `{"shot": 1, "who": 2}`: number 2 is preaching.
- `{"shot": 1, "x": 0.52, "y": 0.31}`: the preacher has no number, or the wrong box. Point at
  their face: how far across the picture and how far down it, each from 0 to 1.
- `{"shot": 1, "nobody": true}`: nobody is preaching in this shot (the congregation, a slide).

Where the preacher is small in one shot and not in the others, that shot may come closer: add
`"closer": 1.8` to its entry, from 1 (the whole height of the picture) to 4. Closer is larger, and
softer: twice as close is about as far as a 1080p recording goes. Leave it out where he is large enough.

**If you cannot see pictures,** do not guess from the numbers. Send each picture to a person at
the church, in the way the church chose (`uv run kit ask "..."`), and ask: "Which number is the
preacher?" Their answer is yours.

Look at one more thing while the picture is open, and write it in `remarks` when it is so: a
picture on a screen behind the preacher with words that will be cut through, a face of a child
near the preacher, or a preacher who is so small that nobody would look at this on a phone.
