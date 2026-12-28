# Fixing things

> "The speaker on last Sunday's sermon is wrong."

Just tell your agent. It makes the correction, and your website shows it a few minutes later.

> The speaker on last Sunday's sermon is wrong. It was Daniel Okafor.

> The transcript says "Colossus." It should be "Colossians."

> The sermon video cuts off the closing prayer.

> Take last week's sermon down.

When you correct something, your correction stays. ChurchKit won't replace it with its own version later. If a post is already up on YouTube or Facebook with the
old information, your agent tells you where it is so it can be fixed there.

---

The rest of this page is for your agent, or for you at a command line.

`SERMON` is a sermon's id, any part of its id that no other sermon shares, or `latest`. An order of service
or a song is called by its type and its id (`service/2026-12-27-morning-worship`), and is put right in the
same way ([Orders of service](orders-of-service.md#when-the-order-changes), [Songs](songs.md#put-one-right)).

## See what a sermon has

```sh
uv run kit show SERMON
```

```
2026-03-08-the-good-shepherd: The Good Shepherd
  title         The Good Shepherd   [person, kit 0.8.0]
  date          2026-03-08   [person, take-in, kit 0.8.0]
  passage       John 10:1-18   [agent, read-transcript, kit 0.8.0]
  summary       In this sermon on John 10, John shows ...   [agent, read-transcript, kit 0.8.0]
  media         youtube: https://www.youtube.com/watch?v=abc123XYZ_0, 40:12 long   [agent, post, kit 0.8.0]
  posts         youtube: https://www.youtube.com/watch?v=abc123XYZ_0, 2026-03-08 18:20   [agent, post, kit 0.8.0]
  the sermon is 40:12 long
  plays from: youtube (youtube)
  on the website: yes
  live: yes, as it is now, since 2026-03-08 at 13:31
  every step of its flow is done
  history:
    2026-03-08  made (person, take-in), kit 0.8.0
    2026-03-08  finished the flow weekly, kit 0.8.0. approve passed by the pastor on 2026-03-08
```

In square brackets is who gave each part: a person, a program (`tool`) or an agent, with which tool and which
version of the kit. `media` is where the recording exists, and `posts` is what was put out. At the end is what
has happened to it.

## Correct a detail

```sh
uv run kit set SERMON title "The Good Shepherd"
uv run kit set SERMON speaker "John Smith"
uv run kit set SERMON passage "John 10:1-18"
uv run kit set SERMON date 2026-03-08
uv run kit set SERMON summary "In this sermon on John 10, John shows how ..."
uv run kit set SERMON topics '["Who Jesus Is", "Assurance of Salvation"]'
uv run kit save "Correct The Good Shepherd"
```

What you set is a person's word. No tool and no agent replaces it. `--note "why"` after any of them keeps the
reason in the sermon's history.

The kit checks what you give, and refuses in plain words what does not fit. `uv run kit pieces` lists every
piece. A value that is more than a line is written as JSON inside single quotes, as the topics are.

**What was made from it is made again.** On a sermon still going through its flow, a new title means a new
card, then a new video. The kit says which steps are to be done again, and `uv run kit go` does those that are
code. If someone had said yes, they are asked again. For a sermon that has finished, it says what still shows
the old words and the command that makes each again ([Flows](flows.md#when-something-changes)).

**What it does not change:**

- **The address of its page.** The id stays as it was when the sermon went public, so links go on working.
- **What is already posted.** Correct it on YouTube, in the podcast and on Facebook too. The kit says which
  places have the old words.

## Take a sermon down

```sh
uv run kit set SERMON public false --note "The family asked"
uv run kit save "Take a sermon down"
```

Its page is off the website some minutes later, and nobody is asked to work on it. Nothing is deleted:
`public true` puts it back. Where it is posted, it stays until you take it down there, and so does each
[clip](clips.md) of it: `uv run kit clips SERMON` says where they are. No new clip of it is made or posted.

GitHub may show the old copy for a time to somebody who has its exact address. When something must vanish, see
[Taking a sermon down](../tools/make-website/docs/online.md#taking-a-sermon-down).

## Stop playing from one place

When a post was taken down or made private, its player would show nothing:

```sh
uv run kit set SERMON media '{"at": "youtube", "play": false}'
```

If there are two copies in that place, the kit names them, and you say which: `{"id": "stream", "at": "youtube", "play": false}`.

## Say where a sermon is posted

A post that somebody made by hand, so that the website plays it and the kit never posts it again:

```sh
uv run kit set SERMON media '{"at": "youtube", "kind": "video", "url": "https://www.youtube.com/watch?v=abc123XYZ_0"}'
uv run kit set SERMON posts '{"at": "youtube", "url": "https://www.youtube.com/watch?v=abc123XYZ_0", "when": "2026-03-08T18:20:00Z"}'
```

An address that was wrong is another copy: give the right one, and take the wrong one off with the command it prints.
`uv run kit unset SERMON posts.youtube` takes the note of the post off, and `media.youtube` that of the copy. The post
itself is untouched.

## Hand a piece back to the tools

```sh
uv run kit unset SERMON picture
uv run kit next SERMON
```

`unset` takes the piece off and opens the step that gave it, so the next `uv run kit go` or `uv run kit do` makes it
afresh. It says which steps it opened. A file made from the piece is made again too: taking off the picture opens
the card and the video made from it. What was written from it is left (a summary, from a transcript), and a step
that posts is never opened. `wording.youtube` takes off the words written for a place and not posted yet.

## Do a step again

```sh
uv run kit do SERMON STEP --again --note "The first was too long"
```

`uv run kit next SERMON` and the flow's page show the steps' names. A program runs at once. A step that is the
agent's is opened, and its job is written out afresh.

Before you do:

- **Only that step is done.** What was made from its earlier result stays, on a sermon that has finished its flow.
  A transcript is different: it is compared with the one before, and when much changed, the reading is opened again
  ([When a transcript is made again](#when-a-transcript-is-made-again)).
- **A person's word is still kept.** Take the piece off first if it should be replaced.
- **A step that posts would post again.** It looks first, and finds the post that is there. Correct a post where
  it is posted.
- **A step that works on the recording needs it on this machine.** When it is not there, the kit says so. Do the
  step that fetches it first.
- **A pause passed before that step** is asked again, on a sermon still part-way through.

To try a tool without touching the flow, with a setting changed for that once:

```sh
uv run kit use level-audio SERMON --target -14
```

## Keep a note

```sh
uv run kit note SERMON "The sound was lost for a minute at 12:30."
uv run kit note SERMON "Transcribed from the backup recording." --part transcript
```

goes in the sermon's history, for whoever looks next. A line for the website's visitors, under the transcript, is a
piece of its own:

```sh
uv run kit set SERMON note "The recording ends early."
uv run kit set SERMON note ""            # take it away
```

## Find what an older version made

When a newer kit makes something better, this lists what the older ones made:

```sh
uv run kit find --part transcript --before 0.7.1
uv run kit find --part summary --by person
uv run kit find --part picture --tool make-card
```

## A wrong word in the transcript

**Look twice at the small words that turn a sentence round:** *not*, *no*, *is*, *has*, *was*, *can* and *cannot*. The transcriber hears nearly every word rightly, and a sentence that is wrong by one of
these reads as smoothly as a right one. "She has a savior" heard as "She is a savior" says the opposite of what was preached, and no check of the kit can know it. So where a sentence that teaches something surprises you, or does not fit
the one before it, do not summarize it or make a clip of it as it stands: have somebody listen to that place, and put it right.

Open `data/transcripts/<id>.json` and correct the text. Each line is one sentence:

```json
  [11.96, 18.22, "This morning we come to one of the best known pictures in all of Scripture."],
```

Change only the words between the quotation marks. The two numbers are where the sentence starts and ends. The kit
sees that the words were changed, and the transcript is a person's from then on. For one made before 0.6.4 it cannot
see it, so say so:

```sh
uv run kit transcripts --corrected SERMON
```

When the same name is misheard in every sermon, the transcriber can be told it, in
`config/transcribe.toml`. It goes with every part of the recording. A hint makes Whisper more likely to leave a sentence out, so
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

## What the kit says about a recording

Before a sermon is posted, you are told what is wrong with its recording, if anything is:

- **a long silence:** 30 seconds or more at the start or the end, or a minute or more within;
- **a recording that is far too quiet,** so that whoever plays it will hardly hear it. Where the flow levels the sound
  first, it says that instead: it is made louder, and its noise with it;
- **an empty channel:** all the sound is on one side, and with headphones it is heard in one ear;
- **two channels that cancel each other:** each has sound, but a telephone or a single speaker mixes them into one, and then next to
  nothing is left. The kit transcribes one of them alone, and leaves the recording as it is;
- **sentences broken into bits** in the transcript, for a long stretch ([below](#sentences-broken-into-bits)).

The transcribing step prints it as a `caution`, and `uv run kit next` gives it with the pause before the post
(`tell them as you ask`). In a flow with no pause, it is printed as the sermon is posted. It stops nothing: pass it on to the
person who says yes, and let them decide. For a sermon that is still to be cut out of a longer recording, only what will be in the
sermon counts.

A silence at an end can be cut off ([The sermon starts or ends in the wrong place](#the-sermon-starts-or-ends-in-the-wrong-place)).
For the rest, ask whether there is a better recording, and do something about the microphone or the mixer before the next service.

## Words missing from a transcript

Whisper, the transcriber, sometimes leaves a stretch of the recording without words:
often a reading of Scripture, ten to thirty seconds long. Its output does not say so.
The kit measures it. Every tenth of a second of the recording that has sound is held
against the sentences of the transcript, and a stretch of five seconds or more of sound
with no words is a stretch that is missing.

**A recording is transcribed in order,** each part with the text before it, so that few words are lost where two parts meet
and few full stops fall inside a sentence. `batch_size` in `config/transcribe.toml` has a graphics card work on several parts at
once. That is meant to be quicker, and it is less careful: each part is read with nothing before it. 0, the default, is in order.

**A very quiet recording is made louder first,** in a copy that is thrown away afterwards. The kit says so. The recording itself is
not changed: `level-audio` does that, for what is posted.

**A new transcript fills its own.** After that, `transcribe` finds each stretch
of two seconds or more of sound with no words (a single sentence Whisper skipped is that
short), transcribes it again on its own, and puts the words in their place. It says
so as it goes, and the transcript notes what it filled (`filled`) and anything that
still has no words (`unheard`: music, noise, or speech that cannot be made out). Nothing
is left for you to do. Listen at those times if it matters.

**Where two hearings meet,** a sentence can break. Whisper hears half a minute at a time, and where that ends inside a sentence it sometimes guesses how it goes on;
the next half minute then begins with what was said: "a woman saw the sheep. searched for the coin". It gives such a guess no time, and by that the kit finds it, as it finds
a few words that are written twice when the one took no time to say, and a short sound with no words. It hears the
few seconds around it in one, and does the same at both ends of a stretch that was filled. What it hears so is taken only between words that both hearings have, so
where they do not meet, nothing is changed. A transcript made by 0.8.0 to 0.8.4 did not have this: `uv run kit check` names each one, with the command that transcribes it again.
Its text does not show where it is wrong, since most of such sentences read like any other.

**What is said between songs** is easily missed: before it transcribes, a filter looks for speech, and near singing or over music
it often finds none. So a stretch of 20 seconds or more that still has no words is heard once more without that filter, and what comes at the
pace of somebody speaking is kept, as `filled` too. What is sung is left out. It goes by the pace alone, so a few words of
a quick song can come in, and a short word between two songs can still be missed. A service with many songs takes longer to transcribe.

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

**Long passages without a full stop.** Given no text to go on, Whisper sometimes writes a
minute of speech with no full stop and no capitals: the words are right, but the website shows
one long lowercase sentence. The transcripts of 0.6.3 and 0.6.4 have it most often. Reading in
order has made it rare. The transcriber still reads again each passage of 40 words or more without a
sentence end, one window at a time going on from the text before it, and takes only
the punctuation and capitals from that second reading: a word it leaves out is kept as
the first pass had it, so no word is lost. The transcript notes it (`punctuated`). A
transcript without that note, with a twentieth or more of its words in passages of 60
words or more without a full stop, is listed by `uv run kit transcripts` from its text
alone, with nothing fetched, and `--fix` transcribes it again.

<a id="sentences-broken-into-bits"></a>
**Sentences broken into bits.** Whisper can also do the opposite, for minutes on end: "That we. Ought to love." The transcriber reads
such a passage again with nothing before it and takes only the full stops and capitals from that reading, so no word is changed. Where 30
or more sentences in a row stay so, the kit names the place, as it transcribes and at the pause before a post. Some
preachers do speak in short sentences: listen there, and if the full stops are wrong, correct them
([A wrong word in the transcript](#a-wrong-word-in-the-transcript)).

**What Whisper says over.** Given its own text to go on from, Whisper can begin to say one thing again and again, or say the end of
one part once more at the start of the next. The kit hears a run that comes too often once more by itself: if it is not said there, it
is left out. Words that come twice close together, in less time than anybody needs to say them, are left out as well. What a preacher
or a song repeats stays. Each thing left out is noted in `invented`, and can be put back as below.

**Lines Whisper made up.** Given a stretch of music, noise or a pause to read on its
own, Whisper sometimes writes a line from the captions it was trained on: "We'll be
right back.", "I'll see you next time.", "For more information, visit www.fema.gov".
Most of them come from the transcriber's second look at a stretch with sound and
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
Each takes a while, much longer on a processor than with a graphics card. A run that is stopped carries on from where it
stopped the next time, since each one done is whole. `--limit 20` measures 20 at a time,
and `uv run kit transcripts SERMON` does one sermon. Without `--fix` it measures and
lists, and transcribes nothing; since it fetches each recording to measure it, and
`--fix` fetches it again, run `--fix` straight away when you mean to transcribe them.

**To transcribe a sermon again whatever is known of its transcript,** name it:

```sh
uv run kit transcripts --again SERMON
```

It is worth it for a recording that was far too quiet, a transcript with words that make no sense or sentences in bits, or a whole service
where what was said between the songs is missing. No transcript is made again by
itself, also not after an update of the kit.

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

<a id="when-a-transcript-is-made-again"></a>
**When a transcript is made again,** by either command or by its step, it is compared with the one before. It is a new one and not a
correction of the old: words come back different here and there, some better and some worse, most of all where Whisper is unsure.
The kit says how many words in 100 differ, and the sermon's history keeps it.

- **Little changed:** the summary, topics and sections stay as they are.
- **Much changed:** those that the agent wrote are to be written again, also a summary it gave outside the flow (`kit use`),
  and `uv run kit next SERMON` has the job. Much is more than 5
  words in 100 (`much` in `config/transcribe.toml`), or 100 words or more in one place.
- **What a person wrote stays,** always. The kit says so when much changed: see that it still fits.
- **Of another recording,** everything is read again, however little changed and whoever wrote the summary, and the sermon is looked for in
  it. What a person wrote stays here too.
- **Subtitles, and a post that is up,** stay as they were on a sermon that has finished its flow (before that, the
  subtitles are made again by themselves). Do the step that makes the subtitles again ([Do a step again](#do-a-step-again)), and change them by hand where the sermon is posted.

**A transcript a person corrected is never replaced without asking.** The kit keeps a
fingerprint of the sentences it wrote (`made`, beside the transcript's name in the record), so it knows when they have
been changed by hand: such a transcript, and one a person gave, is not measured and not
transcribed again, and a transcribing step done again leaves it as it is. For a
transcript made before 0.6.4 the kit has no fingerprint. It is taken to be the kit's own
when the model it names is a plain model name (`large-v3-turbo`); one that says it was
corrected, or was made some other way, is listed and left. To replace one anyway, ask
the church first, since their corrections would have to be made again, then name it:
`uv run kit transcripts --again --replace SERMON`.

**A church whose posted videos are whole services** sees every transcript listed as
missing words: the singing is sound with no spoken words. `--fix` transcribes them all
again, and that is fine. What is said between the songs (a reading, a prayer, the
notices) comes back, but for a short word here and there; the songs themselves stay `unheard`, and a line Whisper made up over
one is left out. A word said between two songs is timed where it was said, not across the song.

A sermon whose recording was cut out of a whole service cannot be transcribed again this
way from where it is posted, since that holds the whole service: do the flow's steps that
fetch and cut the recording again, then the transcribing step
(`uv run kit do SERMON STEP --again`).

## A sermon's files on another machine

The recording, the video and the subtitles are kept in `work/<sermon>/`, which is never
saved to the repository: they are too large, and what is saved of the work names them only by file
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

## A machine saved to the website's repository

The website is not sent, and the kit says "A machine is saving the church's work to the wrong repository". On GitHub the Action **Make the
website and send it** stops with the same words, and GitHub may send an email that it failed. The website that is online stays as it is. The
kit stops because the next website replaces what is on that branch, and what it found may be nowhere else.

It says this whenever something that is not the website's lies at the top of the branch, and it names the commits. There are two cases:

- **A stray file,** which somebody put there by hand. Keep it if anybody needs it, and do step 3 and step 4. (One inside a folder of the
  website's, such as `assets/`, stops nothing: the next website that is sent takes it away.)
- **The church's work.** A machine was not told that the church's own repository has another name, and what it saved can be read by anyone.
  Do every step, and soon.

Work in an up-to-date copy of the church's folder on any machine. `OWNER/WEBSITE` is the website's repository, `BRANCH` and `COMMIT` are
what the kit named.

1. Stop whatever saves by itself on that machine.
2. See what the church's own repository does not have. That machine may have pushed its whole history, and most of it is here already:

   ```sh
   uv run kit pull
   git fetch https://github.com/OWNER/WEBSITE BRANCH
   git log --oneline --reverse HEAD..FETCH_HEAD
   ```

   Leave out the ones called "The website". If nothing else is listed, there is nothing to bring home: go on with step 3. Otherwise,
   for each one, in the order listed:

   ```sh
   git cherry-pick COMMIT
   ```

   Then:

   ```sh
   uv run kit migrate
   uv run kit save "What was saved to the website's repository"
   ```

   If git says there is a conflict, run `git cherry-pick --abort`. `git show COMMIT` prints what was changed: put it in with
   `uv run kit set` and the other commands.
3. Take it out of the website's repository. This throws away what is there, so look first that step 2 has all of it. Where BRANCH is
   `main` or `master`:

   ```sh
   git push https://github.com/OWNER/WEBSITE --delete BRANCH
   ```

   Where it is the branch the website is on, take it out with an ordinary change, in a copy of its own. Never force a push. `COMMIT` is the first one
   named, and `COMMIT^` is the website as it was just before it. If `git config user.email` prints nothing on that machine,
   [give git a name](updating.md#a-name-for-git) first:

   ```sh
   git clone --branch BRANCH https://github.com/OWNER/WEBSITE.git website-tidy
   cd website-tidy
   git rm -r --quiet .
   git checkout COMMIT^ -- .
   git commit -m "The website alone again"
   git push
   ```

   For one stray file, `git rm FILE` does in place of the `git rm` and `git checkout` lines. The folder `website-tidy` may be deleted afterwards.

4. Send the website: on GitHub, **Actions**, **Make the website and send it**, **Run workflow**; or `uv run kit make website` and
   `uv run kit send website`.
5. On the machine that was forgotten, make a fresh copy of the church's folder beside the old one
   ([Start here](start.md#stage-4-get-it-onto-your-machine-and-read-its-rules)), and move `.env` and `work/` into it.
6. Tell the church what could be read, and for how long. It is off the branch, and still in the branch's history until the next website with
   something new in it is sent, since each one is sent without what came before. After that GitHub may still show the commit to someone who has its address. If
   a password or a key was in it, it must be changed.

## The sermon starts or ends in the wrong place

For a recording of a whole service, `sermon_bounds` is where the sermon is in it, in seconds
from the start of the recording:

```sh
uv run kit set SERMON sermon_bounds '{"start": 1680, "end": 4370}'
```

The kit answers with the words at each end: the last ones left out and the first ones kept at
the start, the last kept and the first left out at the end, each with its time. It says them
again at the pause before the cut and in every job that works from them. Give the person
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

**What the kit says of an end** is what is there: the next words, however far off, with a song or a silence between, or that there are
none. Where a long song is kept at an end, the words it gives as the sermon's first or last are still the sermon's own.
A word of whoever speaks next does not hold the end open. In a noisy room a pause is still known as one, most of the time: have
the ends heard again if it matters.

**When another recording is given before the cut,** it is transcribed and read afresh, and the sermon is looked for in it, since the times
are others. That is so whoever wrote the summary, and one that a person wrote stays.
What you had said of the one before is told to you with the question. The same recording handed over again changes nothing.

**Once the recording has been cut,** it is the sermon alone, and every time in the transcript has moved with it. To move an end by a few seconds, either way,
set them again:

- **Counted on the longer recording,** the times that were seen at the check:
  `uv run kit set SERMON sermon_bounds '{"start": 1680, "end": 4372}'`.
- **Counted on the sermon as it is now,** to trim more off it: the same with `--further`.

Where the longer recording is still in `work/`, it is cut again from that. Nothing is transcribed
or read again, and a correction made to the transcript since is kept. The pause before the cut is
asked again: `uv run kit next SERMON` puts the question, and `uv run kit go` cuts it after the new yes. The level, the subtitles and the video
are then made again, so sound takes seconds, and a video as long as it took the first time. What the
summary says is left as it is.

To say no to a move after all, before it is cut: `uv run kit unset SERMON sermon_bounds`. The sermon stays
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

## Check, then save

```sh
uv run kit check
uv run kit save "Correct the speaker of The Good Shepherd"
```

`check` reads everything, changes nothing, and says what is wrong in plain words. `save` runs it too, and sends
nothing while it finds an error.

## Editing a record by hand

`uv run kit set` and `uv run kit unset` keep the rules and check the shape. A record is still a plain file
([the data format](data-format.md)), and can be edited in any editor. If you do:

- never change `id`, or the file's name;
- take out the entry under `sources` for what you changed, so that the kit knows it is a person's word;
- run `uv run kit check` before saving.
