Look in the place `$place` for this sermon of $church's, and bring back its post. Put
nothing up, and change nothing there.

It is the post with the title written for the place `$place` (or the sermon's title
when none was written), from about the sermon's date. A person may have put it up by
hand, so the title may differ a little: the words, the date and the video tell you it
is the same sermon. If two posts could be it, hand back neither and say which.

Hand back `posts` with one entry: `at` is `$place`, `url` its address (beginning
https://), `id_there` the id it has there, and `when` it went up, as an ISO time with its
zone. If it is not there yet, hand back `null` for `posts`: the step waits, and is tried again on the next run.
