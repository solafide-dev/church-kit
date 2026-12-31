# Clips

A clip is a short part of a sermon that goes out by itself, upright, with the words on the screen. It's a record of its own, because one sermon can have several, and each one has its own words and its own yes.

> **Carried over.** This is how it is today, with the names of this design. We haven't gone over it for The Design yet. New in it: one flow makes all the clips of a sermon, each one is approved by itself, `make-clip` works from the film and from the sound, Instagram has a provider, and a corrected word is corrected in the clip.
>
> **Open:** [What's still missing about recordings and clips?](open-questions.md#recordings)

## From the sermon to the clip

```mermaid
flowchart TD
  find["<b>find-clips</b><br>picks up to 3 parts,<br>and begins a clip for each"]
  time["<b>time-words</b><br>cuts the sound, and finds<br>when each word is said"]
  lines["<b>words-in-lines</b><br>puts them in short lines"]
  who["<b>find-preacher</b><br>finds who's preaching,<br>if the sermon was filmed"]
  make["<b>make-clip</b><br>crops the film, or draws<br>the clip from the sound"]
  yes2{"Is this clip okay?"}
  posts["<b>write-clip-posts</b>"]
  yes3{"Are these posts okay?"}
  out["<b>post-short</b>, <b>post-story</b>"]

  find --> time
  time --> lines
  lines --> make
  time --> who
  who --> make
  make --> yes2
  lines --> posts
  posts --> yes3
  yes2 -->|yes| out
  yes3 -->|yes| out
```

**One flow makes all the clips of a sermon.** It works on the sermon, and there's no flow for each clip:

```yaml as=flow
title: Clips
works_on: sermon
max_copies: 1
when_full: wait
give_up_after: P1W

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
    approval:
      who: [role.elder]

  - name: posts
    tool: churchkit.write-clip-posts
    settings:
      for: [main-channel.post-short, church-page.post-short]
    approval:
      who: [role.elder]
```

These steps can also be part of Sunday's flow. `make-clip` works on clips, and the flow works on a sermon. So that step [does its work once for each clip of the sermon](flows.md#a-step-that-works-on-several-records). The run keeps track of each one by itself. This is the step `clip` when one is done and an elder is looking at the other:

```json as=run.steps.clip
{
  "state": "waiting",
  "since": "2026-03-09T15:20:11Z",
  "each": {
    "clip/0b7d52c1-6a0e-4f3b-8c55-21e9d4a7f680": { "state": "done", "since": "2026-03-09T15:41:02Z", "tries": 1, "made": { "clip.video": 1 } },
    "clip/c93e1f04-57ab-4d28-b1d6-8f0a3e62b719": { "state": "waiting", "since": "2026-03-09T15:20:11Z", "codes": ["d04b"], "made": { "clip.video": 1 }, "why": "Waiting for a yes from an elder" }
  }
}
```

**Each clip is asked about by itself.** With three clips, an elder gets three messages, one as soon as each clip is ready. One can have its yes while another one is made again. [One question is never about several clips](approvals.md#the-question).

**A church can also ask before a clip is made,** with an `approval` line on the step `find`. Then people see the words of each part first, before a video is made, and say yes, ask for another part, or drop it. What was dropped is remembered in `sermon.passed_over`, and isn't proposed again.

**If someone cancels the words for one page,** only that post is canceled. "Not on Facebook" doesn't stop the clip on YouTube. The whole clip is canceled if someone cancels its video, or all of its posts. Then no step works on it anymore, an open question about it is closed, and everyone who was asked hears that. The other clips go on. [It can be taken up again](approvals.md#after-a-no).

**If the recording isn't on this computer anymore,** ChurchKit gets the part that it needs from wherever the sermon is posted. It asks nobody.

## Choosing a part

- **It's one stretch, and never two joined together.** Otherwise, someone could say something that the preacher never said.
- **It has to make sense by itself:** a whole thought, a first sentence that needs nothing before it, and a last one that ends.
- **It isn't chosen to make the preacher say something else.** `clip.misheard` says what someone who didn't hear the sermon could take the wrong way. If there's nothing, it says that it looked.
- **It's 20 to 60 seconds long,** with the closing screen of about 3 seconds. A person can choose a longer one. Facebook takes 90 seconds from a program at most.
- **A person can give the part themselves,** with a start, an end and a title. Then nobody reads the transcript.
- **The same part never becomes a clip twice,** even under another name.

## The words on the screen

**Every word that was said, in order, and no other.** That's the rule that keeps a preacher from being misquoted in large letters.

1. The clip's sound is heard again by itself. The transcript's times aren't exact enough to light up a word.
2. The start and the end move into the quiet next to the first and last word.
3. Where the two hearings agree, that's the word. Where they don't, the agent takes one of the two, and whoever approves the clip hears about each place.
4. A word that's in neither isn't allowed. If both are wrong, like with a name, [the transcript is corrected](recordings.md#correcting-a-word) first.

## A clip from the film

The frame is upright, 1080 by 1920. That's a third of a wide picture. ChurchKit takes one picture of each shot and puts a number on every person in it. The agent says which one is preaching. After that, a program follows that person.

It says so if the face is too small to see on a phone, if it leaves the frame, or if the picture had to be made more than three times larger. The picture is only cropped and enlarged. Nothing in it is changed.

**Two things no program finds:** children or other people who didn't come to be filmed, and music that someone owns. A person has to look for both.

## A clip from the sound

If there's no film, the clip is drawn: the words light up as they're said, with the church's colors and a closing screen. The agent can design each clip, or the church approves [one design for all of them](look.md#made-new-each-time-or-designed-once). A design is a small Python file that only draws. It runs with no keys and no internet.

**Neither the agent nor ChurchKit can hear a clip.** Both say so, and ask the person to play it once with sound.

## Its words, and where it goes

- **`write-clip-posts`** writes a title and one or two lines for each post. Links under a clip don't work on YouTube or Instagram, so it says in words where the whole sermon is.
- **`goes_out` and `goes_to`** are for a clip that a person wants [on a certain day, or only in one place](flows.md#when-it-goes-out-and-where-it-goes).
- **For Instagram,** a person posts it. That was decided. The provider for it is [`by-hand`](provider-list.md#by-hand). Set up with the id `instagram`, it has `instagram.post-short` like any other. It sends the clip, its cover and its words to someone's phone, and reminds them like with any question. When they say that it's up, it's saved, with the link if they send one.
- **A story has no words and is gone after a day.** Facebook doesn't show stories to people who aren't signed in, so ChurchKit can't look whether one is there.

**If it's time for a clip and its sermon is still waiting for a yes,** the clip is held, and [someone is asked](approvals.md#when-something-looks-off) whether to post it anyway. It's one question for all the clips of that sermon. Otherwise, a clip could be the first thing that people see of a sermon that the pastor hasn't approved.

**Clips that invite people for Sunday** go out before the sermon is finished. The flow that makes them says `ahead: true`, and each clip that it begins gets that as a field of its own. When a clip is posted, ChurchKit looks only at the clip: with `ahead`, it isn't held, and nobody is asked. A person can change it for one clip, like any field. The agent can't set it by itself.

### Posting them on their days

**Posting a clip on Monday, Wednesday and Friday isn't a step of the flow.** It's a task on [the agent's schedule](agent.md#the-schedule):

```yaml as=schedule
tasks:
  - name: post-a-clip
    cron: "0 12 * * 1,3,5"
    prompt: Post the next clip that's ready on the church's Facebook page, church-page. If there's none, tell Ada Vale. Use the skill churchkit-using-tools.
```

The agent looks for the clips that have every yes they need, and the oldest comes first. Left out are the ones that are posted there already, that are in the outbox for that page, that someone hid, or that are canceled, as a whole or for that page. Then it posts the first one, and says that [the schedule started it](agent.md#when-the-schedule-starts-something):

```text
churchkit record find clip --ready-to-post church-page
churchkit tool use church-page.post-short --record clip/0b7d52c1-6a0e-4f3b-8c55-21e9d4a7f680 --from schedule.post-a-clip
```

- **If Facebook is down on Monday,** Monday's clip waits in the outbox, and Wednesday takes the next one. When Facebook works again, both go out.
- **No clip needs a day.** One that isn't approved in time simply isn't the next one.
- **If there's none,** the agent tells the admin, with `churchkit message new`.
- **Another task can pick an older sermon** and start this flow for it. [A skill of the church's own](agent.md#a-churchs-own-skills) says how to choose.

## When the sermon changes

A clip keeps the words that it was chosen with. Each time something is done with it, ChurchKit compares them with the transcript:

| What it finds | What happens |
| --- | --- |
| The same words at the same time | Nothing |
| The same words at another time | The clip is timed again |
| A word that someone corrected with `churchkit transcript correct` | It's corrected in the clip too. The clip is made again, and needs its yes again |
| Other words, and nobody corrected them on purpose | It isn't posted. Whoever approved it, or an admin, [is asked to look at it](lists.md#clip-changed) |
| Another title, passage or speaker of the sermon | The closing screen and the words of its posts are made again |
| Someone hid the sermon | What's still on its way is held, and that person is asked whether it should go out. The ones that are up stay up until someone takes them down |
