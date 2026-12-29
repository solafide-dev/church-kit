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

In these commands, `SERMON` is a sermon's id, any part of the id that no other sermon has, or `latest`. For an order of service
or a song, use its type and its id (`service/2026-12-27-morning-worship`). You fix those the
same way ([Orders of service](orders-of-service.md#when-the-order-changes), [Songs](songs.md#put-one-right)).

## See what a sermon has

```sh
churchkit show SERMON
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

The square brackets show where each detail came from: a person, a program (`tool`) or an agent, along with the tool and the
version of ChurchKit. `media` lists the places that have the recording, and `posts` lists what's been posted. The history is at the
end.

## Correct a detail

```sh
churchkit set SERMON title "The Good Shepherd"
churchkit set SERMON speaker "John Smith"
churchkit set SERMON passage "John 10:1-18"
churchkit set SERMON date 2026-03-08
churchkit set SERMON summary "In this sermon on John 10, John shows how ..."
churchkit set SERMON topics '["Who Jesus Is", "Assurance of Salvation"]'
churchkit save "Correct The Good Shepherd"
```

Your correction stays. No tool or agent replaces it. To save the reason in the sermon's history, add `--note "why"` to any of
these commands.

ChurchKit checks what you enter. If something doesn't fit, it tells you why. `churchkit pieces` lists every detail you can
set. For anything longer than a line, like the topics above, write JSON inside single quotes.

**ChurchKit redoes whatever used the old detail.** If the sermon is still in progress, a new title means new
artwork and a new video. ChurchKit lists the steps that have to be redone, and `churchkit go` does the ones a program can
do. If someone already approved the sermon, they're asked again. If the sermon is finished, ChurchKit tells you what still has
the old detail, and which command fixes each one ([Flows](flows.md#when-something-changes)).

**Two things don't change:**

- **The address of the sermon's page.** Links people already have keep working.
- **Anything that's already posted.** You have to fix those on YouTube, Facebook or your podcast. ChurchKit tells you which
  ones have the old detail.

## Take a sermon down

```sh
churchkit set SERMON public false --note "The family asked"
churchkit save "Take a sermon down"
```

In a few minutes, the sermon is gone from the website, and nobody is asked to work on it. ChurchKit doesn't delete anything:
`public true` puts it back. If the sermon is posted somewhere, like YouTube, you have to take it down there yourself. The same goes for its
[clips](clips.md). `churchkit clips SERMON` shows where they are. ChurchKit won't make or post any new clips of it.

For a while, GitHub may still show the old page to someone who has its exact address. If something has to be completely gone, see
[Taking a sermon down](../tools/make-website/docs/online.md#taking-a-sermon-down).

## Stop playing from one place

If you took down a video or made it private, tell the website not to play it:

```sh
churchkit set SERMON media '{"at": "youtube", "play": false}'
```

If there are two copies in the same place, ChurchKit lists them, and you choose one: `{"id": "stream", "at": "youtube", "play": false}`.

## Say where a sermon is posted

If someone posted a sermon by hand, tell ChurchKit where it is. The website can then play it, and ChurchKit won't post it again:

```sh
churchkit set SERMON media '{"at": "youtube", "kind": "video", "url": "https://www.youtube.com/watch?v=abc123XYZ_0"}'
churchkit set SERMON posts '{"at": "youtube", "url": "https://www.youtube.com/watch?v=abc123XYZ_0", "when": "2026-03-08T18:20:00Z"}'
```

If you entered the wrong address, add the right one, and then remove the wrong one with the command it prints.
Ask first, if a person entered it. `churchkit unset SERMON posts.youtube --replace` removes the record of the post, and `media.youtube` removes the record of the copy. Neither one touches the post
itself.

## Hand a piece back to the tools

```sh
churchkit unset SERMON picture
churchkit next SERMON
```

Use `unset` to remove a detail and have a tool make it again. The next `churchkit go` or `churchkit do` makes a new
one. ChurchKit lists the steps it will redo, including any files that were made from it. If you remove the picture, for example, it redoes
the artwork and the video. It doesn't redo writing (like a summary that came from a transcript), and it never
posts again. `wording.youtube` removes the description written for YouTube, if it isn't posted yet.

**If a person gave it or corrected it,** `unset` doesn't remove it until you've asked them. That goes for everything: a summary, the description for YouTube, a title, a picture, a transcript. After they
say yes, or if they're the one who asked for it, add `--replace`. If a person gives something new with `set`, nobody is asked again.

ChurchKit keeps a copy of whatever a person gave, when it's removed or something else takes its place, and of every transcript and picture it removes. If somebody corrected one of ChurchKit's own files by hand, like the captions, that one is kept too when ChurchKit makes it again. The copy is in `work/dropped/`, in a folder
with the day's date, and the command says where. It's only on that computer. To put a transcript or a picture back, use `churchkit set SERMON transcript FILE` or `churchkit set SERMON picture FILE`. For
words, give the text again with `churchkit set`. A recording, video or caption file of a person's moves there when you take it off, so that ChurchKit's own doesn't end up on top of it.

## Do a step again

```sh
churchkit do SERMON STEP --again --note "The first was too long"
```

To find a step's name, look at `churchkit next SERMON` or the flow's page. If a program does the step, it runs right away. If it's
your agent's, ChurchKit writes the job again.

Before you do:

- **It only redoes that one step.** If the sermon is finished, anything made from the old result stays the same.
  A transcript is the exception. ChurchKit compares the new one with the old one, and if a lot changed, the agent reads it again
  ([When a transcript is made again](#when-a-transcript-is-made-again)).
- **It keeps anything a person entered.** If you want to replace that, remove it first.
- **It won't post twice.** A step that posts checks first and finds the post that's already there. To change a post, edit it on that
  site.
- **It may need the recording.** If the recording isn't on this computer, ChurchKit tells you. Run the
  step that downloads it first.
- **It may need approval again,** if the sermon is still in progress and someone approved it before this step.

To try a tool with a different setting, without changing your flow:

```sh
churchkit use level-audio SERMON --target -14
```

## Keep a note

```sh
churchkit note SERMON "The sound was lost for a minute at 12:30."
churchkit note SERMON "Transcribed from the backup recording." --part transcript
```

This saves a note in the sermon's history. To show a note to people on the website, under the transcript, use
this instead:

```sh
churchkit set SERMON note "The recording ends early."
churchkit set SERMON note ""            # take it away
```

## Find what an older version made

A new version of ChurchKit may do something better. This lists what the older versions made:

```sh
churchkit find --part transcript --before 0.7.1
churchkit find --part summary --by person
churchkit find --part picture --tool make-card
```

## A wrong word in the transcript

**Double-check the small words that can flip a sentence:** *not*, *no*, *is*, *has*, *was*, *can* and *cannot*. The transcriber gets nearly every word right, but one wrong little
word can change the meaning, and the sentence still sounds fine. If "She has a savior" comes out as "She is a savior," no program can tell that it's wrong. If a sentence about doctrine surprises you, or doesn't fit
the one before it, don't use it in a summary or a clip yet. Have someone listen to that part, and fix it.

Open `data/transcripts/<id>.json` and correct the text. Each line is one sentence:

```json
  [11.96, 18.22, "This morning we come to one of the best known pictures in all of Scripture."],
```

Only change the words inside the quotation marks. The two numbers are the times when the sentence starts and ends. From then on, ChurchKit
knows that a person corrected this transcript. If the transcript was made before version 0.6.4, you have to tell
it:

```sh
churchkit transcripts --corrected SERMON
```

If it gets the same name wrong in every sermon, you can give it a hint in
`config/transcribe.toml`. A hint also makes the transcriber, Whisper, more likely to skip a sentence, so
test it on two or three sermons first:

```sh
churchkit transcripts --hint --words "Pastor Okafor, Habakkuk" SERMON SERMON
```

This transcribes each sermon with the hint and without it, and doesn't save anything. It shows
how each name came out both ways, how many parts were left without words, where the two versions differ, and whether you should keep the hint. Only keep it
if it says so. Then add it, and it applies to new sermons:

```toml
hint = "Pastor Okafor, Habakkuk"
```

Once you've set a `hint`, `churchkit transcripts --hint SERMON` tests that one. ChurchKit doesn't give the transcriber
any other hints, like your church's name or the sermon's title.

## The transcriber's model will not download

The first time you transcribe a sermon, ChurchKit downloads the Whisper model by itself. It's about 1.6 GB, and it comes one file at a
time from huggingface.co and one other Hugging Face server (its name ends in hf.co).
After that, it doesn't need the internet. `churchkit tool transcribe`
tells you whether the model is there.

If the download is blocked or fails, the step tells you what to do. Allow the computer to reach those two sites. If your agent asks you to approve each
site, choose "always allow" for both. Then run the step again. It picks up where the download
stopped. Don't download the model's files yourself.

## What the kit says about a recording

Before a sermon is posted, ChurchKit warns you about problems with the recording:

- **A long silence:** 30 seconds or more at the start or end, or a minute or more in the middle.
- **Very low volume,** so people would hardly hear it. If your flow evens out the volume first, it warns you that this
  also makes the background noise louder.
- **An empty channel:** all the sound is on one side, so people with headphones only hear it in one ear.
- **Two channels that cancel each other out:** this sounds fine in stereo, but on a phone or a single speaker, almost nothing is
  left. ChurchKit transcribes one of the channels by itself, and doesn't change the recording.
- **Choppy sentences** in a long part of the transcript ([below](#sentences-broken-into-bits)).

You see these as a `caution` when the sermon is transcribed, and again when you're asked to approve it
(`tell them as you ask`). If your flow has no pause, they're printed when the sermon is posted. They don't stop anything. The
person who approves the sermon decides. If the sermon still has to be cut out of a longer recording, ChurchKit only looks at the sermon
part.

You can cut off a silence at the start or end ([The sermon starts or ends in the wrong place](#the-sermon-starts-or-ends-in-the-wrong-place)).
For the other problems, see if there's a better recording, and check the microphone or the sound board before the next service.

## Words missing from a transcript

Whisper, the transcriber, sometimes skips part of a recording. It's often a Scripture
reading, ten to thirty seconds long, and Whisper doesn't tell you. ChurchKit checks for this. It compares
the sound in the recording with the transcript, and looks for places with sound but no words.

**To check your transcripts and fix them:**

```sh
churchkit transcripts              # lists the ones with problems
churchkit transcripts --fix        # fixes them
churchkit transcripts --again SERMON     # transcribes one sermon again, whatever its transcript looks like
```

Use `--again` if the recording was very quiet, if the transcript has words that make no sense or choppy sentences, or if something said between the songs
is missing. ChurchKit never transcribes a sermon again by itself, even after an update.

### How a new transcript is made

- **It goes in order.** Each part is transcribed with the text before it, so few words get lost where two parts
  meet. If you have a graphics card, you can set `batch_size` in `config/transcribe.toml` to work on several parts at
  once. That's faster but less careful. The default, 0, goes in order.
- **It makes a quiet recording louder first,** in a temporary copy. Your recording doesn't change. (`level-audio` evens out the volume of the one you
  post.)
- **It goes back for what it missed.** It finds each spot of two seconds or more that has sound but no words, transcribes it by itself, and adds the words. The transcript lists what was
  added (`filled`) and what still has no words (`unheard`), like music, noise or speech that nobody could make out. You don't have to do anything. Listen at
  those times if it matters.
- **It checks where two parts meet.** Whisper listens to about half a minute at a time. If a part ends in the middle of a sentence, Whisper sometimes guesses the rest, and the next part starts with what was really said:
  "a woman saw the sheep. searched for the coin". ChurchKit finds these spots and listens to them again in one piece. It only makes a change when both versions agree on the words around it. Versions 0.8.0 to 0.8.4 didn't do this.
  `churchkit check` lists those transcripts, with the command to redo each one. You can't tell from reading them, because most of these sentences look normal.
- **It listens again between songs.** Before it transcribes, a filter looks for speech, and it often misses speech near singing or music. If 20 seconds or more
  still have no words, ChurchKit listens again without the filter and keeps anything that has the pace of
  speech. It leaves out singing. It can still pick up a few words of a fast song, or miss a short word between two songs. A service with a lot of songs takes longer.
- **It doesn't give Whisper hints.** Whisper skips more sentences when you tell it what to expect. Only use the
  `hint` setting if it spells the same name wrong every time, and test it first
  ([A wrong word in the transcript](#a-wrong-word-in-the-transcript)).

### Missing periods

Whisper sometimes writes a minute of speech with no periods or capital letters. The words are right, but the website shows
one long sentence. ChurchKit reads any passage of 40 words or more without a
sentence end again, and only takes the punctuation and capitals from the second reading, so no words are lost. The transcript notes this (`punctuated`).
Transcripts from versions 0.6.3 and 0.6.4 have this problem most often. `churchkit transcripts` lists them if 5 percent or more of the words are in passages of 60 words or more with no period, and `--fix` transcribes them again.

<a id="sentences-broken-into-bits"></a>
### Choppy sentences

Whisper can also do the opposite: "That we. Ought to love." ChurchKit reads
these passages again and fixes the punctuation without changing any words. If 30
or more sentences in a row are still choppy, it tells you where, both when it transcribes the sermon and when you're asked to approve it. Some
preachers do speak in short sentences. Listen to that part, and correct the periods if they're wrong
([A wrong word in the transcript](#a-wrong-word-in-the-transcript)).

### Words nobody said

**Repeats.** Whisper can get stuck and write the same thing over and over, or repeat the end of one part at the start of the next. ChurchKit listens to that spot again by itself and leaves out what wasn't
said. It also leaves out words that come twice, faster than anyone could say them. If the preacher or a song really repeats something, it stays.

**Made-up lines.** During music, noise or a pause, Whisper sometimes writes a line it learned from other videos' captions: "We'll be
right back.", "I'll see you next time.", "For more information, visit www.fema.gov". ChurchKit
leaves out each line that Whisper is very unsure of (since 0.6.6). In an older transcript, `churchkit transcripts` lists the well-known ones,
but only in spots that Whisper filled in later. `--fix` takes them out and leaves every other word alone. If your preacher
really says "See you next time," it isn't listed.

Everything that was left out is saved in the transcript as `invented`, with its times. To see it, and to put back a line that someone really
said:

```sh
churchkit transcripts SERMON --put-back                       # list them, with their times
churchkit transcripts SERMON --put-back "See you next time."  # or its time: --put-back 29:09
```

The line goes back where it was, and ChurchKit won't take it out again. You can still transcribe the sermon again later.

### Fixing older transcripts

```sh
churchkit transcripts --fix
```

This fixes transcripts from older versions:

- **Made before 0.6:** ChurchKit never checked these for missing words. It compares each one with its recording, saves what it finds in the transcript (`unheard` and `measured`), and transcribes it again if words are
  missing.
- **Made by 0.6.0 to 0.6.2:** these versions could skip a single sentence, and comparing doesn't always find that, so ChurchKit transcribes them all
  again. It knows the version from when the transcript was last saved. Versions 0.6.3 and later don't have this problem.
- **Made by 0.6.3 or 0.6.4:** these may be missing periods, as above.

If a recording isn't on this computer, ChurchKit downloads it from where the sermon is posted, into `work/_kit/transcripts/`, and
deletes it when it's done. If a download fails, it tries once more. It uses your settings in `config/transcribe.toml`.

This takes a while, especially without a graphics card. You can stop it at any time, and the next run picks up where it
stopped. `--limit 20` does 20 at a time,
and `churchkit transcripts SERMON` does just one. Without `--fix`, it only checks and
lists. That still downloads each recording, and `--fix` downloads it again, so if you already know you want to fix them, use `--fix` right away.

`churchkit check` tells you how many are left. These notes aren't warnings:

```
note: 372 transcripts were made before 0.6 and have not been measured for short stretches of words left out. To measure them: churchkit transcripts
note: 5 transcripts were made by 0.6.0 to 0.6.2, whose transcriber could leave out a sentence of two or three seconds. To transcribe them again: churchkit transcripts --fix
note: 20 transcripts run on for a minute or more without a full stop (Whisper left out the punctuation, most often in 0.6.3 and 0.6.4). To list them: churchkit transcripts; to transcribe them again: churchkit transcripts --fix
note: 26 transcripts have lines Whisper made up in music or a pause, such as "We'll be right back." or "For more information, visit www...". To list them: churchkit transcripts; to take them out: churchkit transcripts --fix
```

If a transcript is missing words, `churchkit check` warns you until it's transcribed again:

```
warning: data/transcripts/2026-01-18-speaking-the-truth.json: is missing what was said where the recording has sound: 21 seconds at 0:51. Transcribe it again: churchkit transcripts --fix 2026-01-18-speaking-the-truth
```

### When a transcript is made again

ChurchKit compares the new transcript with the old one. It's a completely new transcript, so a few words will be different here and there. Some will be better and some worse.
ChurchKit tells you how many words in 100 changed, and saves that in the sermon's history.

- **If only a little changed,** the summary, topics and sections stay the same.
- **If a lot changed,** your agent writes them again,
  and `churchkit next SERMON` has the job. "A lot" means more than 5
  words in 100 (`much` in `config/transcribe.toml`), or 100 words or more in one place.
- **Anything a person wrote always stays.** If a lot changed, ChurchKit reminds you to check that it still fits.
- **If it's a different recording,** your agent reads everything again, no matter how little changed, and finds the sermon in it again. Anything a person wrote
  still stays.
- **Captions and posts don't change** if the sermon is finished. (If it's still in progress, ChurchKit redoes the
  captions.) Run the step that makes the captions again ([Do a step again](#do-a-step-again)), and replace them by hand where the sermon is posted.

**ChurchKit doesn't replace a transcript that a person corrected** without asking. It keeps a
fingerprint of the sentences it wrote (`made`, next to the transcript's name in the record), so it can tell when someone has
changed them. It doesn't check those transcripts or transcribe them again. A transcript from before 0.6.4 has no fingerprint. ChurchKit assumes it wrote that one itself
if the model has a normal name (`large-v3-turbo`). If the name says it was
corrected or made some other way, ChurchKit lists it and leaves it alone. To replace a corrected transcript anyway, ask
the church first, because someone will have to make the corrections again. Then use
`churchkit transcripts --again --replace SERMON`. The corrected one is kept in `work/dropped/`.

**If your videos are whole services,** ChurchKit lists every transcript as
missing words, because singing has sound but no spoken words. It's fine to let `--fix` transcribe them all
again. You get back most of what was said between the songs, like a reading, a prayer or the
announcements. The songs stay in `unheard`.

**If the sermon was cut out of a whole service,** you can't transcribe it again this
way, because the posted video is still the whole service. Run the steps that
download and cut the recording again, and then the transcribing step
(`churchkit do SERMON STEP --again`).

## A sermon's files on another machine

ChurchKit keeps the recording, the video and the captions in `work/<sermon>/`. They're too big to save to
GitHub, so they stay on that computer. If one computer makes a sermon's video and another one posts it,
the second one doesn't have the file.

ChurchKit tells you on both computers. On the first one, `churchkit save` lists each unfinished sermon whose files are
only there, and the steps that still need them. On the other one, a step that
needs a missing file stops and names it. It never uses something else instead, like posting the audio because the video is missing.

You can run those steps on the computer that has the files. Or copy the sermon's folder in
`work/` to the same place on the other computer first, using a private folder in your church's Google Drive or any other way you share
files. Once a sermon is finished, you don't need the files anywhere. The
website plays it from where you posted it.

## A machine saved to the website's repository

ChurchKit won't publish the website, and says "A machine is saving the church's work to the wrong repository". On GitHub, the Action **Make the
website and send it** stops with the same message, and GitHub may email you that it failed. Your website stays online as it is. ChurchKit
stops because publishing the website would erase what it found there, and that may be the only copy.

The message lists the commits that don't belong. There are two possibilities:

- **A stray file** that someone put there by hand. Save it if anyone needs it, and do steps 3 and 4. (If it's inside one of the website's own
  folders, such as `assets/`, it doesn't stop anything. The next update removes it.)
- **Your church's own files.** A computer is still saving to the old name of your church's repository, and anyone can read what it saved.
  Do all the steps, and do them soon.

Work in an up-to-date copy of your church's folder, on any computer. `OWNER/WEBSITE` is the website's repository. `BRANCH` and `COMMIT` are
the ones in the message.

1. On the computer that's saving to the wrong place, stop anything that saves by itself.
2. Find out what your church's own repository is missing. That computer may have sent its whole history, and you already have most of it:

   ```sh
   churchkit pull
   git fetch https://github.com/OWNER/WEBSITE BRANCH
   git log --oneline --reverse HEAD..FETCH_HEAD
   ```

   Ignore the ones called "The website". If there's nothing else, go to step 3. Otherwise,
   do this for each one, in order:

   ```sh
   git cherry-pick COMMIT
   ```

   Then:

   ```sh
   churchkit migrate
   churchkit save "What was saved to the website's repository"
   ```

   If git says there is a conflict, run `git cherry-pick --abort`. `git show COMMIT` prints what was changed: put it in with
   `churchkit set` and the other commands.
3. Remove it from the website's repository. This deletes what's there, so make sure step 2 saved all of it first. If BRANCH is
   `main` or `master`:

   ```sh
   git push https://github.com/OWNER/WEBSITE --delete BRANCH
   ```

   If it's the branch the website is on, remove the files with a normal commit, in a separate copy. Never force a push. `COMMIT` is the first one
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

   If it's just one stray file, use `git rm FILE` instead of the `git rm` and `git checkout` lines. You can delete the folder `website-tidy` afterward.

4. Publish the website: on GitHub, **Actions**, **Make the website and send it**, **Run workflow**; or `churchkit make website` and
   `churchkit send website`.
5. On the computer that was saving to the wrong place, make a fresh copy of the church's folder next to the old one
   ([Start here](start.md#stage-4-get-it-onto-your-machine-and-read-its-rules)), and move `.env` and `work/` into it.
6. Tell the church what was public, and for how long. The files are gone from the branch, but they stay in its history until the next time you publish a website
   with something new in it. Even after that, GitHub may show the old commit to someone who has its address. If
   it had a password or a key in it, change it.

## The sermon starts or ends in the wrong place

If you record the whole service, ChurchKit saves where the sermon starts and ends as `sermon_bounds`, in seconds
from the start of the recording. To change it:

```sh
churchkit set SERMON sermon_bounds '{"start": 1680, "end": 4370}'
```

ChurchKit shows you the words at each end, with their times: the last words it leaves out and the first ones it keeps at
the start, and the last ones it keeps and the first ones it leaves out at the end. You see them
again when you're asked to approve the cut. Check the words and not just the times. A time can't show you that the sermon ends with
the next speaker saying thank you. You can cut in the middle of a sentence, and ChurchKit splits it there. A silence is the best place.

If the agent thinks the sermon is less than five minutes long, ChurchKit doesn't believe it, because that's usually a
song or a reading. It tells you, and you can set the times with the command above.

If ChurchKit says it's only guessing which words are kept, have it listen again:

```sh
churchkit edges SERMON
```

This transcribes a few seconds around each end and shows when each word
starts. After the cut, it listens to the first and last seconds of the sermon as it is now. It also tells you what comes next: the next words, a song, a silence, or nothing.

### If you add a different recording before the cut

ChurchKit transcribes the new recording and looks for the sermon in it again, because the times are
different. It keeps a summary that a person wrote, and it reminds you what you decided about the first recording. If you add the same recording again, nothing changes.

### If the recording has already been cut

You can still move the start or end by a few seconds, in either direction. Set the times again:

- **Using the times from the longer recording,** the ones you saw when you checked it:
  `churchkit set SERMON sermon_bounds '{"start": 1680, "end": 4372}'`.
- **Using the times in the sermon as it is now,** to trim off a little more: the same command with `--further`.

If the longer recording is still in `work/`, ChurchKit cuts it again from that. It doesn't transcribe
or read anything again, and it keeps your corrections to the transcript. You have to approve the cut
again: `churchkit next SERMON` asks the question, and `churchkit go` makes the cut after you say yes. Then it evens out the volume and redoes the captions and the video.
Audio takes seconds, and a video takes as long as the first time. The summary
doesn't change.

If you change your mind before the cut, use `churchkit unset SERMON sermon_bounds`. The sermon stays
the way it is, and nobody is asked again.

**If the longer recording isn't in `work/` anymore,** ChurchKit tells you where to put it back. Without it, you can only trim off more with
`--further`. You can't get back anything that was already cut off. After you've trimmed it that way,
putting the file back doesn't help.

**If someone added another recording or
transcript later,** ChurchKit doesn't cut the longer one again, because you'd lose the new one. `--further` trims the new one instead. If a person added a
video or captions, remove them first, because ChurchKit doesn't make those again. You also can't add any while a cut is waiting for approval. Add them after the cut.

In these cases, or if the sermon was cut on another computer or by a version before 0.7.2, ChurchKit lists
the commands to start over with the whole recording. That transcribes it again.

**If the sermon is already posted,** by ChurchKit or by hand, ChurchKit doesn't cut it again unless you use `--further`, and the post
doesn't change. The livestream it was cut from doesn't count as a post here.

### Words that were cut off but are still in the transcript

Versions before 0.7.2 left these behind
when a cut fell in the middle of a sentence. `churchkit edges SERMON` shows which words are really in the first
and last seconds. Delete the others from the first or last line of `data/transcripts/<id>.json`
([a wrong word in the transcript](#a-wrong-word-in-the-transcript)). Then make the captions again with
`churchkit do SERMON subtitles --again`, using that step's name in your flow. If the
sermon is posted, replace the captions there by hand.

## Topics

Your church's topics are in `data/topics.json`. Each one has a name, a short
description, and other words people might search for ([the data format](data-format.md#the-topic-list)).
Sermons can only use topics from this list.

- **To fit the list to your church,** edit the file. It's best to do this before your first
  sermons are summarized, because that's when topics are added.
- **To rename or combine topics later,** change the list first. Then change the name in the
  `topics` and `sections` of each sermon that used the old one. `churchkit check` lists every
  sermon with a topic that isn't on the list.
- **New topics.** If nothing fits, the agent can add a topic to a group called "Other".
  To stop that, set `new_topics = false` in `config/read-transcript.toml`.

## Check, then save

```sh
churchkit check
churchkit save "Correct the speaker of The Good Shepherd"
```

`check` looks at everything and tells you what's wrong. If a file is broken, it names that file and still checks the rest. It doesn't change anything. `save` runs it too, and won't
save while there's an error.

## Editing a record by hand

It's safer to use `churchkit set` and `churchkit unset`, because they check what you enter. But each record is an ordinary file
([the data format](data-format.md)), and you can edit it in any text editor. If you do:

- never change `id`, or the file's name;
- delete the entry under `sources` for what you changed, so ChurchKit knows a person entered it;
- run `churchkit check` before saving.
