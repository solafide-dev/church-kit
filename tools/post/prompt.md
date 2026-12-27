Put this sermon up for $church in the place `$place`.

What to use, all from the material below:

- **The title and the words** are the wording written for the place `$place`. Use them
  exactly. Do not rewrite them, shorten them or add to them, unless what follows asks
  for a line to be added.
- **What goes up** is the sermon's video when the material lists one, and the recording
  otherwise, unless what follows says this place takes sound alone. Where a place needs
  a video and there is only sound, stop: a step that makes a video has to come first.
- **The picture**, when the sermon has one, is the cover or thumbnail.
- **The subtitle file**, when the sermon has one, is uploaded as captions wherever the
  place takes them.
- **The date** of the sermon is its recording date, wherever the place asks for one.

**Never post twice.** Before you put anything up, look in the place itself for this
sermon. If it is already there, hand back that one.

Hand back `posts`, a list with one entry (`{"posts": [{"at": "$place", "url": "https://..."}]}`): `at` is `$place`, `url` its address (beginning
https://), `id_there` the id it has there, and `when` the time it went up, as an ISO time
with its zone. Leave out what you do not know. What follows may ask for more.

If it cannot be done, hand back `null` and say what failed.
