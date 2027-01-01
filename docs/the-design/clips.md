# Clips

A clip is a short part of a sermon that goes out by itself, upright, with the words on the screen. It's a record of its own, because one sermon can have several, and each one has its own words and its own yes.

> **In development.** Clips beyond what's decided aren't the core. They're gone over when their turn comes, and until then, this page says what they're for. It comes from how it is today. These parts of it are new or were changed, so don't take them for how the program works now: one flow makes all the clips of a sermon, each one has one yes for the clip and its words, a plain no picks another part, a clip whose sermon isn't out yet is always asked about, `make-clip` works from the film and from the sound, Instagram has a provider, a corrected word is corrected in the clip, and nobody has to look at or listen to a clip in a certain way unless the church wants that.
>
> **Open:** [What's still missing about recordings and clips?](open-questions.md#recordings)

## From the sermon to the clip

```mermaid
flowchart TD
  find["<b>find-clips</b><br>picks up to 3 parts,<br>and begins a clip for each"]
  time["<b>time-words</b><br>cuts the sound, and finds<br>when each word is said"]
  lines["<b>words-in-lines</b><br>puts them in short lines"]
  who["<b>find-preacher</b><br>finds who's preaching,<br>if the sermon was filmed"]
  make["<b>make-clip</b><br>crops the film, or makes<br>the clip from the sound"]
  posts["<b>write-clip-posts</b><br>writes the words for each post"]
  yes{"Are this clip<br>and its words okay?"}
  ready(["The clip is ready"])

  subgraph days["<b>A task on the agent's schedule</b>, on its own days"]
    pick["The agent picks a clip that's ready"]
    out["<b>post-short</b> on Facebook<br>and on YouTube"]
    pick --> out
  end

  find --> time
  time --> lines
  time --> who
  time -->|its sound| make
  lines --> make
  who --> make
  lines --> posts
  make --> yes
  posts --> yes
  yes -->|yes| ready
  ready -.-> pick
```

**One flow makes all the clips of a sermon.** It works on the sermon, and there's no flow for each clip:

```yaml as=flow
title: Clips
works_on: sermon

steps:
  - name: find
    tool: churchkit.find-clips
    settings:
      how_many: 3

  - name: times
    tool: whisper.time-words

  - name: lines
    tool: churchkit.words-in-lines

  - name: preacher
    tool: churchkit.find-preacher

  - name: clip
    tool: churchkit.make-clip
    requires: [step.preacher]

  - name: posts
    tool: churchkit.write-clip-posts
    settings:
      for: [main-channel.post-short, church-page.post-short]
    approval:
      who: [role.elder]
      covers: [clip.video]
```

**A task on the agent's schedule starts it, or a person,** once the sermon has its transcript. No step of this flow makes one. The sermon also has to have its recording here, or be posted somewhere. If it has neither, the step `times` stops and [asks for the recording](approvals.md#when-a-step-needs-help), as for anything that's missing.

These steps can also be part of Sunday's flow. Then that flow stays open until the clips are done, and nothing of the sermon waits for them. If both could run at the same time, [the sermon's steps come first](running.md#how-many-at-once). `make-clip` works on clips, and the flow works on a sermon. So that step [does its work once for each clip of the sermon](flows.md#a-step-that-works-on-several-records). The run keeps track of each one by itself. This is the step `posts` when one is done and an elder is looking at the other:

```json as=run.steps.posts
{
  "state": "waiting",
  "since": "2026-03-09T15:20:11Z",
  "each": {
    "clip/0b7d52c1-6a0e-4f3b-8c55-21e9d4a7f680": { "state": "done", "since": "2026-03-09T15:41:02Z", "tries": 1, "made": { "clip.posts.main-channel.post-short.words": 1, "clip.posts.church-page.post-short.words": 1 } },
    "clip/c93e1f04-57ab-4d28-b1d6-8f0a3e62b719": { "state": "waiting", "since": "2026-03-09T15:20:11Z", "codes": ["d04b"], "made": { "clip.posts.main-channel.post-short.words": 1, "clip.posts.church-page.post-short.words": 1 }, "why": "Waiting for a yes from an elder to the clip and its words" }
  }
}
```

**Each clip is asked about by itself.** With three clips, an elder gets three messages, one as soon as each clip is ready. **Each message has the clip and the words for its posts, and one yes is for both.** That's what `covers` says. It names the clip's video, and that takes in everything that `make-clip` made, so also the clip's cover, whenever there is one. If only one part is wrong, only that part is made again, and the next message shows all of it. One clip can have its yes while another one is made again. [One question is never about several clips](approvals.md#the-question).

**A church can also ask before a clip is made,** with an `approval` line on the step `find`. Then people see the words of each part first, before a video is made, and say yes, ask for another part, or drop it.

### When someone says no to a clip

**A plain no means "pick another part."** That's so for the finished clip and for a part before it's made, whichever step has the `approval` line. The agent hands it in with `--meaning no`. Then:

- **The old clip is canceled,** and its stretch is kept in `sermon.passed_over`, so that it isn't proposed again.
- **The step that began it picks another part,** here `find`. Nothing has to be written in the flow for that. [The contract of `find-clips`](tool-list.md#find-clips) says it.
- **The new clip takes the place of the old one.** It doesn't count as one more toward `how_many`, and it goes the same way as the others, with a message of its own.
- **If there's no other good part,** it says so, and there's one clip fewer.

**If they say what should be different,** like "The words are too small", that's another thing. The same clip is made again. If a person picked the part themselves, a plain no only cancels it.

**At the second plain no,** the agent asks [whether they want clips from this sermon at all](lists.md#clips-at-all), before another part is picked.

**If someone cancels the words for one page,** only that post is canceled. "Not on Facebook" doesn't stop the clip on YouTube. If it's said about the sermon, [it's for each of its clips](approvals.md#where-a-no-is-kept), also for one that's begun later. The whole clip is canceled if someone cancels its video, or all of its posts. Then no step works on it anymore, an open question about it is closed, and everyone who was asked hears that. The other clips go on. [It can be taken up again](approvals.md#after-a-no).

**If the recording isn't on this computer anymore,** ChurchKit gets the part that it needs from wherever the sermon is posted. It asks nobody, as long as it's posted somewhere.

## Choosing a part

- **It's one stretch, and never two joined together.** Otherwise, someone could say something that the preacher never said.
- **It has to make sense by itself:** a whole thought, a first sentence that needs nothing before it, and a last one that ends.
- **It isn't chosen to make the preacher say something else.** `clip.misheard` says what someone who didn't hear the sermon could take the wrong way, if there's something.
- **It's 20 to 60 seconds long,** with the closing screen of about 3 seconds. A person can choose a longer one. Facebook takes 90 seconds from a program at most.
- **A person can give the part themselves,** with a start, an end and a title. Then nobody reads the transcript.
- **Several clips come from different parts of the sermon,** and not from the same five minutes.
- **The same part never becomes a clip twice,** even under another name.

## The words on the screen

**Every word that was said, in order, and no other.** That's the rule that keeps a preacher from being misquoted in large letters.

1. The clip's sound is heard again by itself. The transcript's times aren't exact enough to light up a word.
2. The start and the end move into the quiet next to the first and last word.
3. Where the two hearings agree, that's the word. Where they don't, the agent takes one of the two. If it isn't clear which, it brings that up.
4. A word that's in neither isn't allowed. If both are wrong, like with a name, [the transcript is corrected](recordings.md#correcting-a-word) first.

## A clip from the film

The frame is upright, 1080 by 1920. That's a third of a wide picture. ChurchKit takes one picture of each shot and puts a number on every person in it. The agent says which one is preaching. After that, a program follows that person.

When the clip is made, the agent looks at it. If something looks wrong, like a face that's too small to see on a phone or that leaves the frame, it brings that up, and it can [put the flow on hold](lists.md#on-hold). The picture is only cropped and enlarged. Nothing in it is changed.

**Two things no program finds:** children or other people who didn't come to be filmed, and music that someone owns. A church that wants a person to look for them says so.

## A clip from the sound

If there's no film, the clip is made from the sound: the words light up as they're said, with the church's colors and a closing screen. Behind them is a picture of its own in 9:16, or something that moves. It also works without making an image. The agent can design each clip, or the church approves [one design for all of them](look.md#made-new-each-time-or-designed-once). A design is a small Python file that only draws. It runs with no keys and no internet.

**Neither the agent nor ChurchKit can hear a clip.** A church that wants each one played once with sound before its yes says so.

## Its words, and where it goes

- **`write-clip-posts`** writes a title and one or two lines for each post. Links under a clip don't work on YouTube or Instagram, so a church can have it say in words where the whole sermon is, with the setting `whole_sermon`.
- **On Facebook,** a clip can go on the page as an ordinary video (`post-video`), as a Reel (`post-short`) and as a story (`post-story`). **On YouTube,** it's a Short (`post-short`), on the same day.
- **`goes_out` and `goes_to`** are for a clip that a person wants [on a certain day, or only on one page](flows.md#when-it-goes-out-and-where-it-goes).
- **For Instagram,** a person posts it. That was decided. The provider for it is [`by-hand`](provider-list.md#by-hand). Set up with the id `instagram`, it has `instagram.post-short` like any other. It sends the clip, its cover and its words to someone's phone, and asks them to post it. If they don't answer, the admins hear once that it's stuck. When they say that it's up, it's saved, with the link if they send one.
- **A story has no words and is gone after a day.** Facebook doesn't show stories to people who aren't signed in, so ChurchKit can't look whether one is there.

**If it's time for a clip and its sermon isn't out yet,** the clip is held, and [someone is asked](outbox.md#before-anything-is-sent) whether to post it anyway. That's so each time, and no setting turns it off. One yes posts that clip, on every page that its flow names. Each clip has its own question. Otherwise, a clip could be the first thing that people see of a sermon that the pastor hasn't approved.

**It's also held if someone said not to post the sermon, or hid it.** [The outbox](outbox.md#before-anything-is-sent) has the whole list of what's checked before a clip goes out, whatever sends it.

### Posting them on their days

**Posting a clip on Monday, Wednesday and Friday isn't a step of the flow.** It's a task on [the agent's schedule](agent.md#the-schedule):

```yaml as=schedule
tasks:
  - name: post-a-clip
    cron: "0 12 * * 1,3,5"
    prompt: Put each clip that's ready and has a day of its own into the outbox. Then pick one that has none, and post it on the church's Facebook page, church-page, and on YouTube, main-channel. If there's none, tell the admins. Use the skill churchkit-using-tools.
```

The agent looks for the clips that are ready for each of them, and picks one of them. **A clip is ready for a provider** if it has every yes it needs, and its flow named that provider, like under `for` of the step `posts`. So a clip never goes somewhere with no words, because nobody wrote any for it. Left out are the ones that are posted there already, that are in the outbox for that page, that someone hid there, or that are canceled, as a whole or for every post that the flow names there. "Don't send it" counts as that, and so does taking a clip out of the outbox: [nothing picks it up again](approvals.md#where-a-no-is-kept) until whoever said it, or an admin, takes it back. A clip can go on one page as a video, a Reel and a story. If someone only said "Not as a story", it's still on the list, and goes out as the other two. Left out, too, are those that are [on hold](flows.md#when-a-flow-is-on-hold): a clip whose own flow is, or a flow that works on its sermon. And so are those whose own flow [was stopped](flows.md#taking-a-sermon-off-a-flow), whatever it was stopped for. If someone asks for one of those, ChurchKit says so.

**A clip isn't left out because of its sermon.** If that isn't out yet, if someone hid it, or if someone said not to post it, its clip is on the list, with a note that says so. If the agent picks it, the outbox [holds it, and someone is asked](outbox.md#before-anything-is-sent). Otherwise, nobody would hear of it. Which clip it picks is up to the agent.

**A clip with [a day of its own](flows.md#when-it-goes-out-and-where-it-goes) isn't picked for today.** The list shows its day. The same task puts it into the outbox, with the same command, and it waits there for that day. Then the agent takes another one for today. If its day comes before this task runs again, the agent puts it in when someone with the permission `post` asks for that day. Otherwise, it goes out with the next run, like anything that couldn't go out on its day.

Then the agent posts the one that it picked with each provider that it's ready for, and says that [the schedule started it](agent.md#when-the-schedule-starts-something):

```text
churchkit record find clip --ready-to-post church-page
churchkit record find clip --ready-to-post main-channel
churchkit tool use church-page.post-short --record clip/0b7d52c1-6a0e-4f3b-8c55-21e9d4a7f680 --from schedule.post-a-clip
churchkit tool use main-channel.post-short --record clip/0b7d52c1-6a0e-4f3b-8c55-21e9d4a7f680 --from schedule.post-a-clip
```

**Before a clip goes out, the agent reads the words of its posts,** if they were [written on an earlier day](outbox.md#when-its-late-and-when-its-there-already). Most clips wait for some days, so that's usual. Words like "This Sunday we heard" don't fit three weeks later. If they still hold, the agent sends that entry. If they don't, someone is asked.

- **If Facebook is down on Monday,** Monday's clip waits in the outbox, and Wednesday takes the next one. When Facebook works again, both go out.
- **No clip needs a day.** One that isn't approved in time simply isn't the next one.
- **If there's none,** the admins hear that there's [no clip to post today](lists.md#no-clip-ready), with `churchkit message new --kind no-clip-ready`.
- **Another task can pick an older sermon** and start this flow for it. [A skill of the church's own](agent.md#a-churchs-own-skills) says how to choose.

## When the sermon changes

A clip keeps the words that it was chosen with. Each time something is done with it, ChurchKit compares them with the transcript:

| What it finds | What happens |
| --- | --- |
| The same words at the same time | Nothing |
| The same words at another time | The clip is timed again |
| A word that someone corrected with `churchkit transcript correct` | It's corrected in the clip too, and the clip is made again, also if its flow is finished. If it had its yes already, it's held, and whoever the step's `approval` line names [is asked](lists.md#clip-changed) whether it's still okay, with as many yeses as it says. Without such a line, it's whoever approved it, or an admin. One that's posted isn't changed by itself |
| Other words, and nobody corrected them on purpose | It isn't posted. The same people [are asked to look at it](lists.md#clip-changed) |
| Another title, passage or speaker of the sermon | The closing screen and the words of its posts are made again, also if the flow is finished and the clip only waits for its day. If it had its yes already, it's held, and the same people [are asked](lists.md#clip-changed). One that's posted isn't changed by itself |
| Someone hid the sermon | What's still on its way is held, and that person is asked whether it should go out. The ones that are up stay up until someone takes them down |
