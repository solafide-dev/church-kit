# Fixing things

Everything the kit knows about a sermon is in one small file, its record. A correction
is a change to that record: make it, check it, send it. The website is rebuilt with it a
few minutes later.

Run every command from the top of the repository. `SERMON` is a sermon's id, any part of
its id that no other sermon shares, or `latest`.

## See what a sermon has

```sh
uv run kit show SERMON
```

```
2026-03-08-the-good-shepherd: The Good Shepherd
  date         2026-03-08   [person, take-in]
  passage      John 10:1-18   [agent, read-transcript]
  places       youtube: https://www.youtube.com/watch?v=abc123XYZ_0   [agent, post]
  summary      In this sermon on John 10, John shows ...   [agent, read-transcript]
  title        The Good Shepherd   [person]
  ...
  plays from: youtube (youtube)
  on the website: yes
  every step of its flow is done
```

Each line is one piece of the sermon. The square brackets say what filled it: a person,
a program (`tool`) or an agent, and which tool.

## Correct a detail

```sh
uv run kit set SERMON title "The Good Shepherd"
uv run kit set SERMON speaker "John Smith"
uv run kit set SERMON passage "John 10:1-18"
uv run kit set SERMON date 2026-03-08
uv run kit set SERMON summary "In this sermon on John 10, John shows how ..."
uv run kit set SERMON topics '["The Person of Christ", "Assurance"]'
```

What you set is a person's word. From then on no tool and no agent replaces it: a step
that would have filled that piece says it was kept, and moves on.

The kit checks what you give and refuses what does not fit, in plain words
(`title: is empty.`). `uv run kit pieces` lists every piece and what it holds. A value
that is more than a word or a line (a list of topics, the sections, the bounds) is
written as JSON inside single quotes, as in the last line above.

**What was made from it is made again.** On a sermon still going through its flow, a new
title means a new slide, and a new video after it. The kit says which steps are to be done
again, and `uv run kit go` does those that are code. If someone had already said yes, they
are asked again. For a sermon that has finished its flow, the kit says what still shows the
old words and the command that makes each again, and does nothing by itself
([Flows](flows.md#when-something-changes)).

Three things a correction does not do:

- **It does not change the sermon's id.** The id is the last part of the sermon's
  address on the website, so it stays as it was when the sermon went public, even when
  the title or the date is corrected. Links to the page keep working.
- **It does not change what is already posted.** A title corrected here is still the old
  title on YouTube, in the podcast and on Facebook. Correct it there too, by hand or by
  asking the agent that posts. The kit says which places have the old one.
- **It does not publish itself.** See "Send the correction" below.

## Hand a piece back to the tools

To have a tool or an agent fill a piece again, take it off:

```sh
uv run kit unset SERMON picture
uv run kit next SERMON
```

`unset` removes the piece and the note of what filled it, and opens again the step of
the sermon's flow that gave it, so the next `uv run kit go` or `uv run kit do` makes it
afresh. It says which steps it opened. A step after it that made a file from the piece is
opened too: taking off the picture opens the slide and the video made from it. What was
written from the piece is left (a summary from a transcript; do that step again if it
should change), and a step that posts is never opened: what is up stays up. An approval
already given is asked again once a step before it has been done again. For one place, name it:
`uv run kit unset SERMON places.youtube` takes off the link to that post (the post itself
is untouched), and `wording.youtube` takes off the words written for it. Taking off the
transcript or the picture deletes its file in `data/` too.

## Hide a sermon, or one place it is posted

```sh
uv run kit set SERMON hidden true        # off the website, and out of every flow
uv run kit set SERMON hidden false       # back again
uv run kit set SERMON places '{"youtube": {"hidden": true}}'    # stop playing from that place
```

A hidden sermon keeps its record and its files. Nothing is deleted, and nobody is asked
to work on it. Hiding a place tells the website not to play from it, which is what you
want when the post there has been taken down or made private.

## Add a note under the transcript

```sh
uv run kit set SERMON note "The recording ends early."
uv run kit set SERMON note ""            # take it away
```

## Do a step again

```sh
uv run kit do SERMON STEP --again
```

`STEP` is the step's name in the sermon's flow; `uv run kit next SERMON` and the flow's
page in `flows/` show them. A step that is a program runs at once. A step that is the
agent's is opened again: the job is written out afresh and the step waits for the new
answer ([Working with an AI agent](ai-agents.md)).

What to know before you do:

- **Only that step is done again.** What was made from its earlier result stays as it
  was. After transcribing again, do the reading step again too if you want the summary
  to follow the new transcript, then the subtitles, and so on down the flow.
- **A person's word is still kept.** A new reading does not replace a summary someone
  set by hand. Take the piece off first (above) if it should.
- **A posting step posts.** Doing `youtube` again puts the sermon up a second time
  unless the first post is taken down first. Correct a post where it is posted instead.
- **A step that works on the recording needs the recording on this machine,** in
  `work/<id>/`. When it is not there the kit says
  `needs recording, which this sermon does not have`. In a flow with a step that fetches
  the recording, do that step again first.
- **On a sermon still part-way through its flow,** a pause that was passed before the
  step was done again is asked again, since what the person said yes to has changed.

To run one tool on a sermon without touching its flow, with a setting changed for that
one run:

```sh
uv run kit use level-audio SERMON --target -14
```

## A wrong word in the transcript

Open `data/transcripts/<id>.json` and correct the text. Each line is one sentence:

```json
  [11.96, 18.22, "This morning we come to one of the best known pictures in all of Scripture."],
```

Change only the words between the quotation marks. Leave the two numbers, which are
where the sentence starts and ends in the recording, and leave the commas and brackets.

The corrected transcript is then a person's. For one made since 0.6.4 the kit sees that
the words were changed. For an older one, say so, or `uv run kit transcripts --fix` and
a transcribing step done again could put a new one in its place:

```sh
uv run kit transcripts --corrected SERMON
```

That takes the transcript's entry out of `filled` on the record, which is how the kit
knows a piece is a person's ([the data format](data-format.md#what-filled-each-piece)).

When the same name is misheard in every sermon, the transcriber can be told it, in
`config/transcribe.toml`. A hint makes Whisper more likely to leave a sentence out, so
try it on two or three sermons before keeping it:

```sh
uv run kit transcripts --hint --words "Pastor Cronin, Habakkuk" SERMON SERMON
```

Each sermon is transcribed with the words and without, and nothing is saved. It says how
often each name in the hint came out as written each way, how many stretches the first
pass left without words each way, where the two differ, and whether to keep it. Keep it
only when it says so; then set it, and later sermons are transcribed with it:

```toml
hint = "Pastor Cronin, Habakkuk"
```

With `hint` set, `uv run kit transcripts --hint SERMON` tries the church's own. Nothing
else is sent to the transcriber: not the church's name, nor the sermon's title, speaker or
passage.

## The transcriber's model will not download

`transcribe` needs the Whisper model on the machine. The first time it runs,
faster-whisper downloads it by itself: about 1.6 GB for the default, one file at a
time, from huggingface.co and one Hugging Face download server (a name ending in hf.co).
After that it loads from disk and asks the network nothing. `uv run kit tool transcribe`
says whether the model is there.

If the download is refused or fails, the step says so in a line, with what to do. Let
the machine reach those two sites (on a machine that asks its person to approve each
site, ask them once to always allow both), and run the step again. A download that
stopped carries on from where it stopped. Do not fetch the model's files yourself.

## Words missing from a transcript

Whisper, the transcriber, sometimes leaves a stretch of the recording without words:
often a reading of Scripture, ten to thirty seconds long. Its output does not say so.
The kit measures it. Every tenth of a second of the recording that has sound is held
against the sentences of the transcript, and a stretch of five seconds or more of sound
with no words is a stretch that is missing.

**A new transcript fills its own.** As it transcribes, `transcribe` finds each stretch
of two seconds or more of sound with no words (a single sentence Whisper skipped is that
short), transcribes it again on its own, and puts the words in their place. It says
so as it goes, and the transcript notes what it filled (`filled`) and anything that
still has no words (`unheard`: music, noise, or speech that cannot be made out). Nothing
is left for you to do. Listen at those times if it matters.

**Whisper is given no hint.** Told what to expect (the church's name, how Scripture is
cited), Whisper leaves sentences out more often, so the kit sends nothing of its own. The
`hint` setting in `config/transcribe.toml` is for a church whose recordings have a name
Whisper spells wrong every time; leave it empty otherwise, and try it before keeping it
([A wrong word in the transcript](#a-wrong-word-in-the-transcript)).

**An older transcript** may have such stretches:

- one made before 0.6 was never filled. It is measured against its recording for
  stretches of two seconds or more;
- one made by 0.6.0 to 0.6.2 was filled only for stretches of five seconds or more, and
  those versions sent Whisper a hint that made it leave out single sentences. Measuring
  does not find those (the sentence either side covers the gap), so each is transcribed
  again. The kit tells them by the version of the kit in the commit that last saved each
  transcript; a transcript saved with 0.6.3 or later is whole;
- one made by 0.6.3 or 0.6.4 may run on without full stops (below).

**Long passages without a full stop.** Whisper reads a recording thirty seconds at a
time, many stretches at once on a graphics card, and each stretch with nothing before
it. Given no text to go on, it sometimes writes a minute of speech with no full stop and
no capitals: the words are right, but the website shows one long lowercase sentence.
The hint the kit sent until 0.6.2 happened to stop that, and took sentences with it.
Since 0.6.5 the transcriber reads again each passage of 40 words or more without a
sentence end, one window at a time going on from the text before it, and takes only
the punctuation and capitals from that second reading: a word it leaves out is kept as
the first pass had it, so no word is lost. The transcript notes it (`punctuated`). A
transcript without that note, with a twentieth or more of its words in passages of 60
words or more without a full stop, is listed by `uv run kit transcripts` from its text
alone, with nothing fetched, and `--fix` transcribes it again.

**Lines Whisper made up.** Given a stretch of music, noise or a pause to read on its
own, Whisper sometimes writes a line from the captions it was trained on: "We'll be
right back.", "I'll see you next time.", "For more information, visit www.fema.gov".
Nearly all of them come from the transcriber's second look at a stretch with sound and
no words, and Whisper is unsure of each: the line's log-probability and its words'
probability are both low, where speech, even a mumbled word, is rarely both. Since 0.6.6
the transcriber leaves out each line it is that unsure of, and notes it in the
transcript (`invented`, with its times), so you can see what was left out and put back
one that was said. An older transcript has only its text to go by: a well-known made-up
line, standing as a sentence of its own where the transcriber filled words in, is listed
by `uv run kit transcripts`, and `--fix` takes it out, word for word, with nothing
fetched and every other word left as it was (and notes it in `invented` too). A preacher
who really says "see you next time" says it in the first pass, so it is not listed:
since 0.6.7 the filled stretch has to reach the line itself (the last sentence of its
segment when the stretch reaches the segment's end, the first when it reaches its
start, one between when it lies inside), not merely come near the segment.

To see what was left out of a sermon's transcript, and to put a line back that was
really said:

```sh
uv run kit transcripts SERMON --put-back                       # list them, with their times
uv run kit transcripts SERMON --put-back "See you next time."  # or its time: --put-back 29:09
```

The line goes back where it was, the transcript stays the kit's (so it can still be
transcribed again), and it is not taken out again.

One command finds them and transcribes them again, or takes the made-up lines out:

```sh
uv run kit transcripts --fix
```

It measures each transcript made before 0.6 against its recording, and writes what it
found into the transcript (`unheard`, and `measured`). A recording that is not on this
computer is fetched from where the sermon is posted, into `work/_kit/transcripts/`, and
removed again when it is done; a download that fails is tried once more. One found
missing words is transcribed again at once from the same download. The sermon's record
goes on naming its own recording, even if the run is stopped part-way, and what a
stopped run left fetched is removed when the next one starts. Then it transcribes again
each one still listed: made by 0.6.0 to 0.6.2, or running on without full stops, or
measured missing words before. It uses the church's settings in `config/transcribe.toml`.
Each takes a while: on a graphics card about a minute for a sermon, with the download,
and many times that on a processor. A run that is stopped carries on from where it
stopped the next time, since each one done is whole. `--limit 20` measures 20 at a time,
and `uv run kit transcripts SERMON` does one sermon. Without `--fix` it measures and
lists, and transcribes nothing; since it fetches each recording to measure it, and
`--fix` fetches it again, run `--fix` straight away when you mean to transcribe them.

Transcribing again is a new first pass, not a correction of the old one: where Whisper
was sure (the preaching, the readings) the words come back the same, but where it was
unsure (a sound check, noise, a pause) a word or a line can come back different. A line
it makes up there is left out since 0.6.6.

While transcripts are still to be measured or transcribed again, `uv run kit check` says
how many, in a line that is not a warning:

```
note: 372 transcripts were made before 0.6 and have not been measured for short stretches of words left out. To measure them: uv run kit transcripts
note: 5 transcripts were made by 0.6.0 to 0.6.2, whose transcriber could leave out a sentence of two or three seconds. To transcribe them again: uv run kit transcripts --fix
note: 20 transcripts run on for a minute or more without a full stop (Whisper left out the punctuation, most often in 0.6.3 and 0.6.4). To list them: uv run kit transcripts; to transcribe them again: uv run kit transcripts --fix
note: 26 transcripts have lines Whisper made up in music or a pause, such as "We'll be right back." or "For more information, visit www...". To list them: uv run kit transcripts; to take them out: uv run kit transcripts --fix
```

Once a transcript is measured and found missing words, `uv run kit check` warns about
it until it is transcribed again:

```
warning: data/transcripts/2026-01-18-speaking-the-truth.json: is missing what was said where the recording has sound: 21 seconds at 0:51. Transcribe it again: uv run kit transcripts --fix 2026-01-18-speaking-the-truth
```

What was made from the old transcript stays as it was: the summary and sections, the
subtitles, a posted description. The words that come back are usually a reading, so the
summary rarely needs it, but to have one made afresh, do that step again
([Do a step again](#do-a-step-again)).

**A transcript a person corrected is never replaced without asking.** The kit keeps a
fingerprint of the sentences it wrote (`made` on the record), so it knows when they have
been changed by hand: such a transcript, and one a person gave, is not measured and not
transcribed again, and a transcribing step done again leaves it as it is. For a
transcript made before 0.6.4 the kit has no fingerprint. It is taken to be the kit's own
when the model it names is a plain model name (`large-v3-turbo`); one that says it was
corrected, or was made some other way, is listed and left. To replace one anyway, ask
the church first, since their corrections would have to be made again, then name it:
`uv run kit transcripts --fix --replace SERMON`.

**A church whose posted videos are whole services** sees every transcript listed as
missing words: the singing is sound with no spoken words. `--fix` transcribes them all
again, and that is fine. What is said between the songs (a reading, a prayer, the
notices) comes back; the songs themselves stay `unheard`, and a line Whisper made up over
one is left out. A word said between two songs is timed where it was said, not across the song.

A sermon whose recording was cut out of a whole service cannot be transcribed again this
way from where it is posted, since that holds the whole service: do the flow's steps that
fetch and cut the recording again, then the transcribing step
(`uv run kit do SERMON STEP --again`).

## A sermon's files on another machine

The recording, the video and the subtitles are kept in `work/<sermon>/`, which is never
saved to the repository: they are too large, and the record names them only by file
name. So when one machine takes a sermon in and makes its video, and another posts it,
the second has nothing to post.

The kit says so on both machines. On the one that made them, `uv run kit save` and the
step that saves the work name each sermon part-way through its flow whose files are on
that machine only, and the steps still to do that need them. On the other, a step that
needs one stops and names the file; it never does the step with less (the recording
posted where the video was meant).

Either do those steps on the machine that has the files, or copy the sermon's folder in
`work/` to the other machine, at the same place, before doing them there: by the
church's storage (a private folder in the church's Drive does), or any other way the two
machines share files. A sermon whose steps are all done needs its files nowhere: the
website plays from where it was posted.

## The sermon starts or ends in the wrong place

For a recording of a whole service, `bounds` is where the sermon is in it, in seconds
from the start of the recording:

```sh
uv run kit set SERMON bounds '{"start": 1680, "end": 4370}'
```

The kit answers with the words at each end: the last ones left out and the first ones kept at
the start, the last kept and the first left out at the end, each with its time. It says them
again at the pause before the cut and in every job that works from the bounds. Give the person
those words, and not the times alone: a time does not show that a sermon ends with the thanks of
whoever speaks next. An end may fall anywhere, inside a sentence too: the sentence is divided
there, and the rest of it is left out. The best place is a silence.

A reader's answer is not taken when the sermon in it is under five minutes, which is more often a
song or a reading. The kit says so, and the command above gives it by hand.

When the kit says that it only guessed which words are kept, have it listen:

```sh
uv run kit edges SERMON
```

It transcribes a few seconds around each end, not the whole recording, and prints when each word
there begins. After a cut it hears the first and last seconds of the sermon as it is now.

**Once the recording has been cut,** the bounds are gone, because the recording is now the sermon
and every time in the transcript has moved with it. To move an end by a few seconds, either way,
set them again:

- **Counted on the longer recording,** the times that were seen at the check:
  `uv run kit set SERMON bounds '{"start": 1680, "end": 4372}'`.
- **Counted on the sermon as it is now,** to trim more off it: the same with `--further`.

Where the longer recording is still in `work/`, it is cut again from that. Nothing is transcribed
or read again, and a correction made to the transcript since is kept. The pause before the cut is
asked again: `uv run kit next SERMON` puts the question, and `uv run kit go` cuts it after the new yes. The level, the subtitles and the video
are then made again, so sound takes seconds, and a video as long as it took the first time. What the
summary says is left as it is.

To say no to a move after all, before it is cut: `uv run kit unset SERMON bounds`. The sermon stays
as it is cut now, and nobody is asked again.

Where the longer recording is gone from `work/`, the kit says where to put it back. With the same
file there, an end can be moved as above. Without it, the sermon can still be trimmed with
`--further`, but what was cut away cannot come back, and once it has been trimmed that way,
putting the file back no longer helps.

The longer recording is not cut again either when someone has since given another recording or
transcript of the sermon, since that would be lost: `--further` then trims the one they gave. A
video or subtitles that a person gave have to be taken off first, because the kit does not make
them again. While a move waits for its yes, none are taken in either: give them after the cut.

In those cases, and for a sermon cut by a version before 0.7.2 or on another machine, the kit lists
the commands that put the whole recording through the flow afresh, which transcribes it again.

A sermon that has been posted is not cut again unless you say `--further`, and what is posted
stays as it is.

**Words that were cut off and are still in the transcript.** A version before 0.7.2 left them there
when an end fell inside a sentence. `uv run kit edges SERMON` prints the words that are in the first
and last seconds. Take the others out of the first or last line of `data/transcripts/<id>.json`
([a wrong word in the transcript](#a-wrong-word-in-the-transcript)), then make the subtitles again:
`uv run kit do SERMON subtitles --again`, with the name that step has in the church's flow. Where
the sermon is posted, the subtitles there are changed by hand.

## Topics

`data/topics.json` is the church's list of topics, in groups. Each has a name, a line
about it, and other words people search for ([the data format](data-format.md#the-topic-list)).
A sermon is tagged only with names from this list, and the website leaves out a name
that is not on it.

- **To suit the list to your church,** edit the file. Best done before the first
  sermons are read, since that is when they are tagged.
- **To rename or merge topics later,** change the list, then change the name in each
  sermon's `topics` and `sections` that used the old one. `uv run kit check` names every
  sermon that still has a topic the list lacks.
- **New topics.** When no topic fits, the reader may add one to a group called "Other".
  To stop that, set `new_topics = false` in `config/read-transcript.toml`.

## Check, then send the correction

```sh
uv run kit check
```

It changes nothing. It reads the settings, every sermon, every transcript, the flows and
the tools, and says what is wrong in plain words. An error is something that would break
the website; GitHub runs the same check before it publishes, and does not publish while
there is one.

Then send the change. In a flow that ends by pushing, do that step again:

```sh
uv run kit do SERMON publish --again
```

Or with git, by hand:

```sh
git add data
git commit -m "Correct the speaker of The Good Shepherd"
git push
```

## Editing a record by hand

`uv run kit set` and `uv run kit unset` are the safe way, because they keep the rules
and check the shape. A record is still a plain file, `data/sermons/<id>.json`, and can be
edited in any editor. If you do:

- Never change `id`, or the file's name.
- A piece a person changes by hand should lose its entry under `filled`, so the kit
  knows it is now a person's word ([the data format](data-format.md#what-filled-each-piece)).
- Run `uv run kit check` before sending it.
