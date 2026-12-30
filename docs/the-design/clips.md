# Clips

A clip is a short part of a sermon that goes out by itself, upright, with the words on the screen. It's a record of its own, because one sermon can have several, and each one has its own words, its own yes and its own day.

> **Carried over.** This is how it is today, with the names of this design. We haven't gone over it for The Design yet.
>
> **Open:** [What's still missing about recordings and clips?](open-questions.md#recordings)

## From the sermon to the clip

```mermaid
flowchart TD
  find["<b>find-clips</b><br>picks up to 3 parts"]
  yes1{"Should these<br>be made?"}
  time["<b>time-words</b><br>cuts the sound, and finds<br>when each word is said"]
  lines["<b>words-in-lines</b><br>puts them in short lines"]
  film{"Is there a video?"}
  who["<b>find-preacher</b><br>finds who's preaching"]
  crop["<b>clip-from-video</b><br>crops it, and adds the words"]
  draw["<b>make-clip</b><br>draws it from the sound"]
  posts["<b>write-clip-posts</b>"]
  yes2{"Is this clip okay?"}
  out["<b>post-short</b>, <b>post-story</b>"]

  find --> yes1
  yes1 -->|yes| time
  time --> lines
  lines --> film
  film -->|yes| who
  who --> crop
  film -->|no| draw
  crop --> yes2
  draw --> yes2
  lines --> posts
  posts --> yes2
  yes2 -->|yes| out
```

As two flows, that's one for sermons with the step `find-clips`, and one with `works_on: clip` and `starts: { new: clip }`.

## Choosing a part

- **It's one stretch, and never two joined together.** Otherwise, someone could say something that the preacher never said.
- **It has to make sense by itself:** a whole thought, a first sentence that needs nothing before it, and a last one that ends.
- **It isn't chosen to make the preacher say something else.** `clip.misheard` says what someone who didn't hear the sermon could take the wrong way. If there's nothing, it says that it looked.
- **It's 20 to 60 seconds long,** with the closing screen of about 3 seconds. A person can choose a longer one. Facebook takes 90 seconds from a program at most.
- **A person can give the part themselves,** with a start and an end. Then nobody reads the transcript.
- **The same part never becomes a clip twice,** even under another name.

## The words on the screen

**Every word that was said, in order, and no other.** That's the rule that keeps a preacher from being misquoted in large letters.

1. The clip's sound is heard again by itself. The transcript's times aren't exact enough to light up a word.
2. The start and the end move into the quiet next to the first and last word.
3. Where the two hearings agree, that's the word. Where they don't, the agent takes one of the two, and whoever approves the clip hears about each place.
4. A word that's in neither isn't allowed. If both are wrong, like with a name, [the transcript is corrected](recordings.md#correcting-a-word) first.

## A clip from the video

The frame is upright, 1080 by 1920. That's a third of a wide picture. ChurchKit takes one picture of each shot and puts a number on every person in it. The agent says which one is preaching. After that, a program follows that person.

It says so if the face is too small to see on a phone, if it leaves the frame, or if the picture had to be made more than three times larger. The picture is only cropped and enlarged. Nothing in it is changed.

**Two things no program finds:** children or other people who didn't come to be filmed, and music that someone owns. A person has to look for both.

## A clip from the sound

If there's no video, the clip is drawn: the words light up as they're said, with the church's colors and a closing screen. The agent can design each clip, or the church approves [one design for all of them](look.md#made-new-each-time-or-designed-once).

**Neither the agent nor ChurchKit can hear a clip.** Both say so, and ask the person to play it once with sound.

## Its words, its day, and where it goes

- **`write-clip-posts`** writes a title and one or two lines for each post. Links under a clip don't work on YouTube or Instagram, so it says in words where the whole sermon is.
- **`goes_out` and `goes_to`** say [when and where](flows.md#when-it-goes-out-and-where-it-goes).
- **For Instagram,** ChurchKit has no provider. The clip, its cover and its words are sent to someone's phone with `send-message` or `put-file`, and they post it. When they say so, it's saved.
- **A story has no words and is gone after a day.** Facebook doesn't show stories to people who aren't signed in, so ChurchKit can't look whether one is there.

**A clip doesn't go out before its sermon has its own yes,** even if its day has come. If the pastor still says no to the sermon, a clip of it can't be the first thing that people see.

> **Open:** [Does a clip wait for its sermon?](open-questions.md#clip-waits)

## When the sermon changes

A clip keeps the words that it was chosen with. Each time something is done with it, ChurchKit compares them with the transcript:

| What it finds | What happens |
| --- | --- |
| The same words at the same time | Nothing |
| The same words at another time | The clip is timed again |
| Other words | It isn't posted. A person looks at it |
| The sermon is hidden | Nothing more is done with its clips, and none is posted. The ones that are up stay up until someone takes them down |
