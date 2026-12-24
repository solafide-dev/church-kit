The sermon is posted by itself now. Hide the live stream it was cut from.

The stream is the copy with the `id` `$place` in the material below. What to do to it: $action.

How this church changes a video there:

$how

Before you do it, check that the sermon has another copy that plays: one without
`play: false`.
If it has none, stop and hand back `null`: hiding the stream would leave the sermon with
nowhere to play.

When it is done, hand back `media` with one entry: the stream's `id` and `at` as they are
below, and `play: false`. If it
could not be done, hand back `null` and say what failed.
