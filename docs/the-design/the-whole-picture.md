# The whole picture

ChurchKit is a toolkit that an AI agent uses to do things in a church. The agent drives. ChurchKit does what's code, and keeps track of the rest. People say yes to what the church wants to see first. <!-- d110 d126 -->

What gets done is up to each church. It's written down in **flows**: lists of steps, each with a tool. ChurchKit comes with none of its own. Here are three that churches could write. They have little in common, and none is how it should be. <!-- d33 d67 d127 -->

## Example 1: a recording from a folder becomes a video

This church wants one elder, John, to see the texts before they're used. <!-- example -->

<!-- fits: flow -->
```yaml
works_on: sermon
steps:
  - name: recording
    tool: sundays-folder.ingest-recording
    try_again_after: PT10M
    help_after: PT3H
  - name: transcript
    tool: whisper.transcribe
  - name: sound
    tool: churchkit.level-audio
  - name: texts
    tool: churchkit.write-summary
    approval:
      who: [person.john-carter]
  - name: video
    tool: churchkit.make-video
    requires: [sermon.leveled]
  - name: youtube
    tool: youtube.post-video
    requires: [sermon.summary]
  - name: tell-ada
    tool: churchkit.notify
    settings:
      who: [person.ada-vale]
    requires: [step.youtube]
```

**What the agent is told,** by its own schedule, Sundays at 1 PM: "Start the flow post-sermon for today's sermon, and see it through. If it isn't done by Wednesday, tell an admin." <!-- d87 d105 d78 -->

**What it sees.** The recording, the transcript and the sound are code, so they've run in the background, one after another or side by side. Now `churchkit flow status 7c31` says: <!-- d155 d128 -->

<!-- fits: status -->
```json
{
  "runs": [{
    "id": "7c31", "flow": "post-sermon", "record": "sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6", "state": "running",
    "done": ["recording", "transcript", "sound"],
    "working": ["video"],
    "waiting": {"youtube": "sermon.summary, sermon.title", "tell-ada": "step.youtube"},
    "can_do": [{"step": "texts", "command": "churchkit flow do 7c31 --step texts"}]
  }]
}
```

**What it does.** It runs that command and gets a task: read the transcript, write a summary, and fill in the title and the passage if they're there. It hands in its answer with `churchkit task finished 4f2a`. ChurchKit checks that everything is filled in, and gives it the message for John. The agent emails it to him: <!-- d61 d50 d132 -->

> Hi John, this is the church's AI agent. Are these texts okay for Sunday's sermon?
>
> **Title:** The Good Shepherd<br>**Passage:** John 1:1-18<br>**Summary:** Jesus knows his sheep by name, and lays down his life for them.
>
> Reply with a number, or in your own words:<br>1 - Yes<br>2 - No, change it. Tell me what should be different<br>3 - No, and don't post this sermon
<!-- d82 d92 d93 -->

John answers: "2, it was John 10." His words are kept with that version, and the agent does the step again with them. The new message has the right passage. John answers "1", and that's his yes to exactly what he saw. <!-- d112 d45 -->

The video goes to YouTube, and Ada hears: "Sunday's sermon, The Good Shepherd, is on YouTube: https://youtu.be/example" The flow is done. <!-- d111 -->

## Example 2: a page for each podcast episode

This church's podcast is somewhere else. It wants a page for each episode, and nobody wants to be asked. <!-- example -->

<!-- fits: flow -->
```yaml
works_on: sermon
steps:
  - name: transcript
    tool: whisper.transcribe
  - name: summary
    tool: churchkit.write-summary
  - name: page
    tool: website.publish-website
    requires: [sermon.summary]
```

**What the agent is told,** every morning at 7: "Bring in new podcast episodes, and run the flow new-episode for each one." <!-- d87 d104 -->

**What it does.** `churchkit tool use podcast.ingest-recording` begins a sermon for each new episode. The agent starts the flow for each of them and writes the summaries. No step has an `approval` line, so the pages go online as soon as they can. <!-- d42 d104 d71 d125 -->

**Who gets a message:** nobody. <!-- d71 -->

## Example 3: a reminder about a retreat

This one is about no sermon at all. The church has made a kind of record of its own, `retreat`, with fields like its date, its place and its cost. <!-- d9 d85 -->

<!-- fits: flow -->
```yaml
works_on: retreat
steps:
  - name: details
    tool: churchkit.ask
    settings:
      who: [person.mark-jones]
      fields: [retreat.place, retreat.cost]
  - name: words
    tool: churchkit.ask-agent
    settings:
      instructions: Write a short, friendly reminder to sign up. Say when, where and what it costs.
      fields: [retreat.reminder]
    requires: [retreat.place, retreat.cost]
    approval:
      who: [person.mark-jones]
  - name: send
    tool: churchkit.notify
    settings:
      who: [role.group-leader]
      field: retreat.reminder
    requires: [retreat.reminder]
```

**What the agent is told,** once, on May 1 at 9 AM: "Start the flow remind-leaders for the spring retreat." If someone changes the retreat's date, ChurchKit tells the agent to look at this task too. <!-- d88 -->

**What Mark gets first:** "Hi Mark, this is the church's AI agent. For the spring retreat, I still need the place and the cost. Can you send me that?" He writes back: "Cedar Lodge, $80." The agent saves it. Since Mark said it himself, nobody asks him whether it's right. <!-- d79 d44 d80 -->

**Then the agent writes the reminder,** and Mark gets it with the same three answers as John. He says yes. Each group leader gets: "The spring retreat is May 29 to 31 at Cedar Lodge. It's $80. Please remind your group to sign up." <!-- d108 d82 d133 -->

## What's the same in all of them

**A step runs when what it needs is there.** Nobody writes down the order. A step only waits for more if the church says so with `requires`. <!-- d68 -->

**What was put to someone and has no yes goes nowhere,** whether a flow would send it or someone asks for it in a chat. Silence is never a yes. <!-- d125 -->

**Something is late, or nobody answers.** After the time in `help_after`, the admins get one message, and the flow stays open. What happens next is up to them and the agent. A yes that comes late still counts. For the first flow, Ada would get: <!-- d79 d133 d78 d103 -->

> Hi Ada, this is the church's AI agent. Sunday's sermon is stuck.
>
> **What's wrong:** there's still no recording in the folder.<br>**What's waiting:** everything else.<br>**What you can do:** put it there, send it to me, or tell me to stop for this week.
>
> How do we proceed?
<!-- d79 d133 -->

**A place is down.** What's finished waits in the **outbox**, and the flow goes on. If YouTube is down, Ada hears that the sermon is ready and that YouTube is down. The flow is done. The agent's schedule has it look at the outbox a few times a day, so the video goes up when YouTube is back, and Ada hears that too. <!-- d53 d156 d131 d81 -->

**Nobody can tell whether something went out.** The agent looks first. If it can't tell, it says what it doesn't know, and a person picks: post it again, or leave it. <!-- d160 -->

**The agent sees that something is wrong.** Say a transcript breaks off halfway. No rule tells it to look for that. It says so, and if it's bad enough, it runs `churchkit flow hold 7c31 --reason "The transcript stops after 12 minutes."` Until someone lets the flow go on, nothing of it goes out. <!-- d159 -->

**Someone wants something else.** They tell the agent, in the chat or by email. It shows what would change and asks if that's right, and then does it. <!-- d42 d80 -->

[Every field](fields.md) and [the lists](lists.md) have the details: each file, command, message and tool that this page uses.
<!-- example -->
