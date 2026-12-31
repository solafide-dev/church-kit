# The whole picture

ChurchKit is a toolkit that an AI agent uses to do things in a church. The agent drives. ChurchKit does what's code, and keeps track of the rest. People approve what the church wants approved. <!-- d110 d126 -->

What gets done is up to each church. It's written down in **flows**: lists of steps, each with a tool. ChurchKit comes with none of its own. Here are three examples, for three different churches. None of them is a default. <!-- d33 d67 d127 -->

Each one is made from a flow of the ChurchKit before this one. A program has played them through: it goes from step to step, and checks that everything a step needs is there by then. It goes by what each tool says about itself, and it runs none of them. <!-- d60 needs: the maintainer asked for flows that really are how it is, and a reader has to know what was checked and what wasn't -->

## Example 1: a sermon goes on YouTube, Spotify and Facebook

This church records its sermons as sound, and puts the file in a folder in Google Drive. One elder, John, approves the texts, the title card and the posts before they're used. <!-- example -->

<!-- fits: flow -->
```yaml
works_on: sermon
steps:
  - name: recording
    tool: drive.ingest-recording
    try_again_after: 10m
    help_after: 3h
  - name: sound
    tool: churchkit.level-audio
  - name: transcript
    tool: whisper.transcribe
  - name: texts
    tool: churchkit.write-summary
    settings:
      title_when_missing: write
    approval:
      who: [person.john-carter]
  - name: card
    tool: churchkit.make-title-card
    approval:
      who: [person.john-carter]
  - name: subtitles
    tool: churchkit.make-subtitles
  - name: video
    tool: churchkit.make-video
    requires: [sermon.leveled]
  - name: posts
    tool: churchkit.write-posts
    settings:
      for: [youtube.post-video, spotify.post-audio, facebook.post-video]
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

**What the agent is told,** by its own schedule, Sundays at 1 PM: "Begin a sermon for today, start the flow post-sermon for it, and see it through." <!-- d87 d105 d76 -->

**What it sees.** The first steps are code, so they've run in the background by themselves. Now `churchkit flow status 7c31` says: <!-- d155 d128 -->

<!-- fits: status -->
```json
{"runs": [{
  "id": "7c31", "flow": "post-sermon", "state": "running",
  "record": "sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6",
  "done": ["recording", "sound", "transcript", "subtitles"],
  "waiting": [
    {"step": "card", "for": "sermon.title"},
    {"step": "video", "for": "sermon.title_card"},
    {"step": "posts", "for": "sermon.title"},
    {"step": "youtube", "for": "sermon.video"},
    {"step": "spotify", "for": "sermon.title_card"},
    {"step": "facebook", "for": "sermon.video"},
    {"step": "page", "for": "step.youtube"},
    {"step": "tell-ada", "for": "sermon.posts.youtube.post-video.link"}],
  "watch": "data/runs/7c31.json"
}],
"needs_you": {
  "steps": [{"run": "7c31", "step": "texts",
             "command": "churchkit flow do 7c31 --step texts"}]
}}
```

`needs_you` has everything that the agent has to do now: steps, messages to send, and providers to sign in to again. ChurchKit changes the file in `watch` whenever a step is done or someone's answer is handed in, so the agent knows when to look again. <!-- d128 -->

**What it does.** It runs the command in `needs_you` and gets a task: read the transcript, write a summary and a title, and fill in the passage if there is one. It hands in its answer with `churchkit task finished 4f2a`. ChurchKit checks that the summary and the title are there. Then the message for John is in `needs_you`, and the agent emails it to him: <!-- d61 d50 d132 d128 -->

> Hi John, this is the church's AI agent. Are these texts okay for Sunday's sermon?
>
> **Title:** The Good Shepherd<br>**Passage:** John 1:1-18<br>**Summary:** Jesus knows his sheep by name, and lays down his life for them.
>
> Reply with a number, or in your own words:<br>1 - Yes<br>2 - No, change it. Tell me what should be different<br>3 - No, and don't post this sermon
<!-- d82 d92 d93 -->

John answers: "2, it was John 10." His words are kept with that version, and the agent does the step again with them. The new message has the right passage. John answers "1", and that's his yes to exactly what he saw. <!-- d112 d45 -->

Now the title is there, so the agent makes the title card and writes the posts. John gets a message for each of the two, because each step has its own `approval`. <!-- d71 d92 -->

After his yes to the title card, the video is made. After his yes to the posts, everything goes up, and the sermon gets its page on the website. Ada hears: "The sermon The Good Shepherd is on YouTube: https://youtu.be/example" The flow is done. <!-- d111 d125 -->

## Example 2: new podcast episodes get a page on the website

This church already has a podcast. It wants a page on its website for each episode, and it doesn't want anyone to be asked. <!-- example -->

<!-- fits: flow -->
```yaml
works_on: church
steps:
  - name: episodes
    tool: podcast.ingest-recording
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

**What it does.** The first step looks for new episodes, and begins a sermon for each one. The other steps do their work once for each of these sermons. The agent only writes the texts. If an episode has no title, it writes one. No step has an `approval` line, so nobody gets a message, and each page goes online as soon as it can. <!-- d77 d104 d71 d125 -->

## Example 3: a bulletin and slides for a service

There's no sermon in this one. The church plans its services in ChurchTrac, and keeps its songs in ChurchKit's library. Services, songs, bulletins and slides are still in development. <!-- d150 d151 d164 -->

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

> Hi Ada, this is the church's AI agent. Sunday's sermon is stuck. There's still no recording in the folder, and everything else is waiting for it. You can put it there, send it to me, or tell me to stop for this week. How do we proceed?
<!-- d79 d133 -->

**YouTube or another website is down.** What's finished waits in the **outbox**, and the flow goes on. If YouTube is down, Ada hears that the sermon is ready and that YouTube is down. The agent looks at the outbox a few times a day. When YouTube is back, the video goes up, and Ada hears that too. <!-- d53 d156 d131 d81 -->

**It isn't clear whether something was posted.** The agent looks first. If it can't tell, it says what it doesn't know, and a person picks: post it again, or leave it. <!-- d160 -->

**The agent notices that something is wrong,** like a transcript that stops halfway. No rule tells it to look for that. It says so, and if it's bad enough, it runs `churchkit flow hold 7c31 --reason "The transcript stops after 12 minutes."` Until someone lets the flow go on, nothing of it goes out. <!-- d159 -->

[Every field](fields.md) and [the lists](lists.md) have the details.
<!-- example -->
