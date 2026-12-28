# Posting, and never twice

How a sermon or a clip gets to a place such as YouTube, what keeps it from going there twice, and where nothing does.

A post is made by a step with the tool `post`, `post-clip` or `post-story`. The tool knows the sermon: which words, which file. The provider knows the place. These pages use a made-up place, the Hall, whose program writes a line in `work/hall/wall.txt`.

## From beginning to end

```mermaid
flowchart TD
  A{step ready?} -- no --> W[waits, and<br>says why]
  A -- yes --> B{in the record<br>already?}
  B -- yes --> X[stops]
  B -- no --> C{way in is<br>a program?}
  C -- no --> J[job for<br>the agent]
  J --> K[agent posts,<br>writes answer]
  C -- yes --> D{find it<br>there?}
  D -- found --> R
  D -- "no, or it<br>cannot look" --> E[post it]
  E -- answer --> R[write it in<br>the record]
  E -- fails --> J
  K --> R
```

1. `flows.state` says whether the step is ready: its pause was passed, what it needs is there, its [day](days.md) has come, and the sermon is not at that place by its record.
2. `runner._do` takes a lock on this sermon and step, so that no other run on this machine does it too.
3. A program way runs `run` in `tools/post/tool.py`. That looks at the record (`copies.posted`), asks the place (`posting.find`, where the way has a program for it), and then posts.
4. An agent's way writes `work/SERMON/STEP/job.md`. The agent posts, writes `answer.json` beside it, and runs `churchkit do` again.
5. `runner.accept` holds the answer to its contract. `runner._as_now` makes a copy of the recording (`media`) out of the post's address, and `records.save` writes the record.

<!-- church: outside, git -->
<!-- hidden:
mkdir -p work/2026-12-27-the-good-shepherd
printf x > work/2026-12-27-the-good-shepherd/recording.mp3
churchkit flows write
-->
```console
$ churchkit go

ran 0 steps
waiting:
  2026-12-27-the-good-shepherd  approve: a person (`churchkit next 2026-12-27-the-good-shepherd` says what to ask them)
$ churchkit pass 2026-12-27-the-good-shepherd approve --by "the pastor"
2026-12-27-the-good-shepherd approve: passed
$ churchkit go
2026-12-27-the-good-shepherd: Post the sermon to a place
  posts: saved
2026-12-27-the-good-shepherd: Save the church's work to its repository
  pushed

ran 2 steps
$ cat work/hall/wall.txt
The Good Shepherd, by wire
$ sed -n '/"posts"/,/\]/p' data/sermons/2026-12-27-the-good-shepherd.json
 "posts": [
  {"at": "hall", "when": "2026-12-28T15:00:00+00:00", "media": "hall", "title": "The Good Shepherd", "words": "Come and hear about the shepherd who knows his sheep."}
 ],
```

## The five things that keep a post single

| What | Where | What it catches |
| --- | --- | --- |
| The record says it is there | `copies.posted`, read by `flows.state` and by the tool | every repetition once the first post was written down |
| A lock on the sermon and the step | `locks.take` in `runner.do` | two runs at once **on one machine** |
| A look at the place | `posting.find` and `posting.find-clip` | a post that the record does not know, where the way in is a program that can look |
| A note of what was sent off | `begun-PLACE.json` in the sermon's folder in `work/`, written by the place's program | a lost answer, where the program writes the note |
| A sentence in the job | `tools/post/prompt.md` | whatever the agent sees |

Asked again, the program way stops by the record:

```console
$ churchkit do 2026-12-27-the-good-shepherd hall
  already done
  to do it again: churchkit do 2026-12-27-the-good-shepherd hall --again
Done.
$ churchkit do 2026-12-27-the-good-shepherd hall --again
  This sermon is already posted to hall: https://hall.example.org/7. Nothing was posted.
Failed.
[exit 1]
```

**Of the kit's own places only Facebook's `token` has a program that posts, and with it the third and the fourth thing.** YouTube and Spotify are posted to by the agent, so there all rests on the record and on the sentence.

| Place | Way | Looks first | Keeps a note |
| --- | --- | --- | --- |
| [Facebook](providers/facebook.md) | `token` | by title or words, among the Page's 25 newest videos | yes |
| Facebook, a story | `token` | cannot: a story has no words | yes |
| Facebook | `built-in`, `website` | the agent is asked to | no |
| [YouTube](providers/youtube.md) | `built-in`, `website` | the agent is asked to | no |
| [Spotify](providers/spotify.md) | `website` | the agent is asked to | no |
| A church's own | a program | only if it has the function `WAY_posting_find` | only if it writes one |

## Where it is posted twice

**The answer is lost.** The Hall's program cannot look and keeps no note, which the contract allows. It posts, and the answer does not arrive. The step is still to be done, and the next `churchkit go` posts again:

<!-- church: outside, git -->
<!-- hidden:
mkdir -p work/2026-12-27-the-good-shepherd work/hall
printf x > work/2026-12-27-the-good-shepherd/recording.mp3
churchkit flows write
churchkit pass 2026-12-27-the-good-shepherd approve --by "the pastor"
-->
```console
$ echo lost > work/hall/weather
$ churchkit go
2026-12-27-the-good-shepherd: Post the sermon to a place
  The Hall, the way "wire", failed: The Hall's answer did not arrive.
  so this one is now the agent's. What to do is written in /home/you/church/work/2026-12-27-the-good-shepherd/hall/job.md

ran 0 steps
waiting:
  2026-12-27-the-good-shepherd  hall: code (it did not finish)
$ echo fine > work/hall/weather
$ churchkit go
2026-12-27-the-good-shepherd: Post the sermon to a place
  posts: saved
2026-12-27-the-good-shepherd: Save the church's work to its repository
  pushed

ran 2 steps
$ cat work/hall/wall.txt
The Good Shepherd, by wire
The Good Shepherd, by wire
```

The same happens when the kit is killed after the post and before the record is written.

**The agent and the program both do it.** When a program fails, the kit writes the agent a job with the next way in. The step stays "ready", and is still a program's. If `churchkit go` runs on a schedule while the agent works through its job by hand, it tries
the program again:

<!-- church: outside, git -->
<!-- hidden:
mkdir -p work/2026-12-27-the-good-shepherd work/hall
printf x > work/2026-12-27-the-good-shepherd/recording.mp3
churchkit flows write
churchkit pass 2026-12-27-the-good-shepherd approve --by "the pastor"
-->
```console
$ echo shut > work/hall/weather
$ churchkit go
2026-12-27-the-good-shepherd: Post the sermon to a place
  The Hall, the way "wire", failed: The Hall answered 503.
  so this one is now the agent's. What to do is written in /home/you/church/work/2026-12-27-the-good-shepherd/hall/job.md

ran 0 steps
waiting:
  2026-12-27-the-good-shepherd  hall: code (it did not finish)
$ churchkit next
2026-12-27-the-good-shepherd  (flow: sunday)
  ready   hall: Post the sermon to a place (code)
            churchkit do 2026-12-27-the-good-shepherd hall
  later   publish: Save the church's work to its repository (code), after hall
$ echo "The Good Shepherd, pinned up by the agent" > work/hall/wall.txt
$ echo fine > work/hall/weather
$ churchkit go
2026-12-27-the-good-shepherd: Post the sermon to a place
  posts: saved
2026-12-27-the-good-shepherd: Save the church's work to its repository
  pushed

ran 2 steps
$ cat work/hall/wall.txt
The Good Shepherd, pinned up by the agent
The Good Shepherd, by wire
```

`churchkit next` does not speak of the failure or of the job either. An agent that comes new to it sees a step for the program.

**Two machines.** The lock is a file in `work/`, which is not shared. Two machines that both have the yes and have not pulled can both post.

**An answer about another place.** What the agent hands back is held to a shape, and `at` may be any words. An answer with a wrong `at` is written into the record, the step is said to have failed, and it stays open: a second post is asked for.

## What goes out without its yes, or before its day

`churchkit use` runs a tool outside any flow. In a church where nobody is written down, nothing then asks after the flow's pause, nor after the sermon's day:

<!-- church: outside, git -->
<!-- hidden:
mkdir -p work/2026-12-27-the-good-shepherd
printf x > work/2026-12-27-the-good-shepherd/recording.mp3
churchkit flows write
-->
```console
$ churchkit set 2026-12-27-the-good-shepherd goes_out friday
2026-12-27-the-good-shepherd: goes_out set
  goes out on Friday 1 January 2027: hall
$ churchkit do 2026-12-27-the-good-shepherd hall
  after approve
Not ready.
[exit 1]
$ churchkit use post 2026-12-27-the-good-shepherd --place hall
  posts: saved
Done.
$ cat work/hall/wall.txt
The Good Shepherd, by wire
```

In a church with an admin, `flows.goes_out_unasked` stops the same command until the answer is there. After the yes it posts at once, whatever the day: the day is looked at in neither (`runner._do` asks `days.holds` for a step of a flow only).

## The answer is taken as it is

The kit does not open the address that an agent hands back. It is held to "begins with https://" and nothing more:

<!-- church: outside, git -->
<!-- hidden:
mkdir -p work/2026-12-27-the-good-shepherd
printf x > work/2026-12-27-the-good-shepherd/recording.mp3
churchkit flows write
sed -i 's/"wire"/"by-hand"/; /fallback/d' config/custom-hall.toml
churchkit pass 2026-12-27-the-good-shepherd approve --by "the pastor"
-->
```console
$ churchkit do 2026-12-27-the-good-shepherd hall
  this one is the agent's. The job is written in /home/you/church/work/2026-12-27-the-good-shepherd/hall/job.md
Waiting.
$ echo '{"posts": [{"at": "hall", "url": "https://hall.example.org/nobody-looked"}]}' > work/2026-12-27-the-good-shepherd/hall/answer.json
$ churchkit do 2026-12-27-the-good-shepherd hall
  posts: saved
Done.
$ churchkit do 2026-12-27-the-good-shepherd hall --again
  this one is the agent's. The job is written in /home/you/church/work/2026-12-27-the-good-shepherd/hall/job.md
  what was handed in before is kept as accepted-answer.json. To change it, copy it to answer.json and work on that
Waiting.
$ grep -c "already posted" work/2026-12-27-the-good-shepherd/hall/job.md
0
[exit 1]
```

With `--again` the agent is given the whole job to post once more, and the job does not say that the record has a post there. For a clip, `clips.may_post` stops this; for a sermon nothing does.

## The first one, on trial

`churchkit go` leaves a place alone until the church has confirmed a trial there, where the way in is a program and lists `trial_post`, `trial_clip` or `trial_story` in its set-up (`runner.awaiting_trial`). `churchkit do` posts all the same: that is how the trial is made. An
agent's way has no such stop, only a line in `churchkit check`.

## Who makes sure

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| In a flow, no post before the pauses in front of it (`flows.state`) | To look at the place before it posts (`tools/post/prompt.md`, and each way's `posting.find`) | That the post is there, is public, and has the right words |
| No second post by a program where the record has one (`copies.posted`) | To finish a try that got part of the way, and not to post beside it (`providers.repair`) | Whether an agent and a program are at the same post |
| One run at a time on one machine (`runner.do`) | To hand back the right `at` | What another machine is doing |
| A post is written down with who made it and when (`copies.add_post`) | To use `churchkit do`, and not `churchkit use`, for what waits for a yes | |
