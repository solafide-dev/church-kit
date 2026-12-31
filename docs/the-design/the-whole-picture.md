# The whole picture

ChurchKit is a toolkit that an AI agent uses to do things in a church. The agent drives. ChurchKit does what's code, and keeps track of the rest. People approve what the church wants approved. <!-- d110 d126 -->

What gets done is up to each church. It's written down in **flows**: lists of steps, each with a tool. ChurchKit comes with none of its own. Here are three examples, for three different churches. None of them is a default. <!-- d33 d67 d127 -->

A program has played each of them through: it goes from step to step, and checks that everything a step needs is there by then. It goes by what each tool says about itself, and it runs none of them. Each example says which flow of the ChurchKit before this one it's made from, and whether that one has run. <!-- d60 d127 needs: a reader has to know what was checked and what has run -->

## Example 1: a sermon goes on YouTube, Spotify and Facebook

This church records its whole service as sound, and someone hands the file to the agent. One elder, John, gives the details. He approves the title card before Sunday, and the texts and the posts before they're used. <!-- example -->

It's made from two flows. One took a recording to all these places, and ran six times with test sermons. The other began with the title card, and cut the sermon out of the service. It ran on two Sundays in an earlier form. The two flows here have not run. <!-- example -->

### Before Sunday: the title card

<!-- fits: flow -->
```yaml
works_on: sermon
steps:
  - name: details
    tool: churchkit.ask
    settings:
      who: [person.john-carter]
      fields: [sermon.title, sermon.passage, sermon.preacher]
  - name: card
    tool: churchkit.make-title-card
    requires: [sermon.passage, sermon.preacher]
    approval:
      who: [person.john-carter]
```

**What the agent is told,** by its own schedule, Thursdays at 9 AM: "Begin a sermon for this Sunday, start the flow prepare-sermon for it, and see it through." <!-- d87 d105 d76 -->

John hears: "Hi John, this is the church's AI agent. For Sunday's sermon, I still need the title, the passage and the preacher. Can you send me that?" The agent saves what he answers, makes the card, and sends it to him for his yes. <!-- d79 d44 d71 -->

### On Sunday: everything else

This flow works on the same sermon. It has the first two steps again, for a Sunday on which nobody did them before. If the details are there, nobody is asked. If the card is there with its yes, and nothing on it has changed, it isn't made again. <!-- d78 d79 d102 -->

<!-- fits: flow -->
```yaml
works_on: sermon
steps:
  - name: details
    tool: churchkit.ask
    settings:
      who: [person.john-carter]
      fields: [sermon.title, sermon.passage, sermon.preacher]
  - name: card
    tool: churchkit.make-title-card
    requires: [sermon.passage, sermon.preacher]
    approval:
      who: [person.john-carter]
  - name: recording
    tool: churchkit.ask
    settings:
      who: [person.ada-vale]
      fields: [sermon.recording]
    help_after: 3h
  - name: transcript
    tool: whisper.transcribe
  - name: texts
    tool: churchkit.write-summary
    settings:
      whole_service: true
    requires: [sermon.title, sermon.passage, sermon.preacher]
    approval:
      who: [person.john-carter]
  - name: cut
    tool: churchkit.cut-recording
  - name: sound
    tool: churchkit.level-audio
    requires: [sermon.cut]
  - name: subtitles
    tool: churchkit.make-subtitles
    requires: [sermon.cut_transcript]
  - name: video
    tool: churchkit.make-video
    requires: [sermon.leveled]
  - name: posts
    tool: churchkit.write-posts
    settings:
      for: [youtube.post-video, spotify.post-audio, facebook.post-video]
    requires: [sermon.summary]
    approval:
      who: [person.john-carter]
  - name: youtube
    tool: youtube.post-video
    requires: [sermon.posts.youtube.post-video.words, sermon.subtitles]
  - name: spotify
    tool: spotify.post-audio
    requires: [sermon.leveled, sermon.title_card]
  - name: facebook
    tool: facebook.post-video
    requires: [sermon.posts.facebook.post-video.words, sermon.subtitles]
  - name: page
    tool: website.publish-website
    requires: [step.youtube, step.spotify, step.facebook]
  - name: tell-ada
    tool: churchkit.notify
    settings:
      who: [person.ada-vale]
      words: "The sermon {sermon.title} is on YouTube: {sermon.posts.youtube.post-video.link}"
```

**What the agent is told,** Sundays at 1 PM: "Start the flow post-sermon for today's sermon, and see it through." <!-- d87 d105 -->

**What it sees.** Ada has sent the recording. The transcript is code, so it was made in the background. Now `churchkit flow status 7c31` says: <!-- d155 d128 -->

<!-- fits: status -->
```json
{"runs": [{
  "id": "7c31", "flow": "post-sermon", "state": "running",
  "record": "sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6",
  "done": ["details", "card", "recording", "transcript"],
  "waiting": [
    {"step": "cut", "for": "sermon.bounds"},
    {"step": "sound", "for": "sermon.cut"},
    {"step": "subtitles", "for": "sermon.cut_transcript"},
    {"step": "video", "for": "sermon.leveled"},
    {"step": "posts", "for": "sermon.summary"},
    {"step": "youtube", "for": "sermon.video"},
    {"step": "spotify", "for": "sermon.leveled"},
    {"step": "facebook", "for": "sermon.video"},
    {"step": "page", "for": "step.youtube"},
    {"step": "tell-ada", "for": "step.youtube"}],
  "watch": "data/runs/7c31.json"
}],
"needs_you": {
  "steps": [{"run": "7c31", "step": "texts",
             "command": "churchkit flow do 7c31 --step texts"}]
}}
```

`needs_you` has everything that the agent has to do now: steps, messages to send, and providers to sign in to again. ChurchKit changes the file in `watch` whenever a step is done or someone's answer is handed in, so the agent knows when to look again. <!-- d128 -->

**What it does.** It runs the command in `needs_you` and gets a task: read the transcript, write a summary, and find where the sermon begins and ends. It hands in its answer with `churchkit task finished 4f2a`. ChurchKit checks that all of it is there. Then the message for John is in `needs_you`, and the agent emails it to him: <!-- d61 d50 d132 d128 -->

> Hi John, this is the church's AI agent. Is this okay for Sunday's sermon?
>
> **Summary:** Jesus knows his sheep by name, and lays down his life for them.<br>**The sermon begins at:** 28:04<br>**It ends at:** 1:12:53
>
> Reply with a number, or in your own words:<br>1 - Yes<br>2 - No, change it. Tell me what should be different<br>3 - No, and don't post this sermon
<!-- d82 d92 d93 -->

John answers: "2, it ends after the prayer." His words are kept with that version, and the agent does the step again with them. The new message has the later end. John answers "1", and that's his yes to exactly what he saw. <!-- d112 d45 -->

Now ChurchKit cuts the sermon out, and makes the subtitles and the video. The agent writes the posts, and John gets a message for them too. After his yes to the posts, everything goes up, and the sermon gets its page on the website. <!-- d71 d92 d125 -->

**Ada hears:** "The sermon The Good Shepherd is on YouTube: https://youtu.be/example" The message doesn't wait until the video is up. If YouTube is late, it says so, and Ada gets a second one when the video is there. <!-- d111 d156 -->

## Example 2: new podcast episodes get a page on the website

This church already has a podcast. It wants a page on its website for each episode, and it doesn't want anyone to be asked. <!-- example -->

It's made from a flow that did the same with a list of videos on YouTube. For a podcast, nothing like it has run as one flow. <!-- example -->

<!-- fits: flow -->
```yaml
works_on: church
steps:
  - name: episodes
    tool: podcast.ingest-recording
    settings:
      since: 2026-03-01
  - name: transcript
    tool: whisper.transcribe
  - name: texts
    tool: churchkit.write-summary
    settings:
      title_when_missing: write
  - name: page
    tool: website.publish-website
```

**What the agent is told,** every morning at 7: "Start the flow new-episodes for the church, and see it through." <!-- d87 d105 -->

**What it does.** The first step looks for new episodes, and begins a sermon for each one. `since` leaves out what came before that day. Without it, the first run would take in every episode that the podcast ever had. The other steps do their work once for each of these sermons. The agent only writes the texts. If an episode has no title, it writes one. No step has an `approval` line, so nobody gets a message, and each page goes online as soon as it can. <!-- d77 d104 d71 d125 -->

## Example 3: a bulletin and slides for a service

There's no sermon in this one. The church plans its services in ChurchTrac, and keeps its songs in ChurchKit's library. Services, songs, bulletins and slides are still in development. <!-- d150 d151 d164 -->

It's made from a flow that ran with two real services, as far as the approval. The last two steps are new, and nothing like them has run in a flow. <!-- example -->

<!-- fits: flow -->
```yaml
works_on: service
steps:
  - name: order
    tool: planner.read-service
  - name: songs
    tool: churchkit.find-songs
  - name: readings
    tool: churchkit.add-readings
  - name: bulletin
    tool: churchkit.make-bulletin
    requires: [step.songs, step.readings]
    approval:
      who: [person.mark-jones]
  - name: slides
    tool: churchkit.make-slides
    requires: [step.songs, step.readings]
    approval:
      who: [person.mark-jones]
  - name: share-bulletin
    tool: shared-folder.put-file
    settings:
      field: service.bulletin
  - name: share-slides
    tool: shared-folder.put-file
    settings:
      field: service.slides
```

**What the agent is told,** Thursdays at 9 AM: "Begin a service for this Sunday, start the flow prepare-service for it, and see it through." <!-- d87 d105 -->

**What it does.** It reads the order of service in ChurchTrac, in its browser. ChurchKit finds the songs in the library, and fills in the words of the readings. A step can also find nothing, for example if a song isn't in the library. So the bulletin and the slides wait for these two steps, and not for what they find. <!-- d150 d151 d68 -->

**Then Mark gets two messages,** one with the bulletin and one with the slides, each with the same three answers as John's. After his yes, each file goes into the shared folder, with the date in its name. <!-- d71 d82 d43 -->

## What's the same in all of them

**A step runs when what it needs is there.** It only waits for more if the church says so with `requires`. If someone was asked to approve something, it isn't used until they say yes. No answer is never a yes. <!-- d68 d125 -->

**Something is late, or nobody answers.** After the time in `help_after`, or when the agent thinks it has been too long, the admins get one message, and the flow stays open. What happens next is up to them and the agent. A yes that comes late still counts. For the first flow, Ada would get: <!-- d79 d133 d78 d103 -->

> Hi Ada, this is the church's AI agent. Sunday's sermon is stuck. There's still no recording, and everything else is waiting for it. You can send it to me, or tell me to stop for this week. How do we proceed?
<!-- d79 d133 -->

**YouTube or another website is down.** What's finished waits in the **outbox**, and the flow goes on. If YouTube is down, Ada hears that the sermon is ready and that YouTube is down. The agent looks at the outbox a few times a day. When YouTube is back, the video goes up, and Ada hears that too. <!-- d53 d156 d131 d81 -->

**It isn't clear whether something was posted.** The agent looks first. If it can't tell, it says what it doesn't know, and a person picks: post it again, or leave it. <!-- d160 -->

**The agent notices that something is wrong,** like a transcript that stops halfway. No rule tells it to look for that. It says so, and if it's bad enough, it runs `churchkit flow hold 7c31 --reason "The transcript stops after 12 minutes."` Until someone lets the flow go on, nothing of it goes out. <!-- d159 -->

[Every field](fields.md) and [the lists](lists.md) have the details.
<!-- example -->
