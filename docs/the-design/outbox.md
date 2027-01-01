# The outbox

Everything that ChurchKit sends goes through the outbox: a video to YouTube, a post to Facebook, a file to Drive, the bulletin by email, a page to the website, a message that tells someone something.

Most of the time, nobody notices it. Something goes in, and a moment later it's sent. The outbox matters on the day that a website can't be reached.

**Decided on this page:**

- The agent's schedule empties it. Who does the work is chosen the way a flow does it: a helper that can, and otherwise the agent.
- There's one entry for each thing and each configured provider that it goes to, with where it stands: waiting, sent, seen there, failed, or not sure.
- A flow can finish while an entry is open, and says so.
- What needs the link of a post that's still waiting waits for it. Everything else goes on.
- If someone should hear of a post that's late, they're told now that it's late, and again when it's up.
- **Nothing goes out twice without an approval.** If it isn't clear whether something went out, ChurchKit looks before it sends anything again. If the agent can't tell, a person decides.
- While a flow is on hold, nothing of it goes out.
- A yes stays good while an entry waits, unless something changed.
- Each tool that sends says two things: what to do if it's late, and what to do if it's there already. A church can change the first one.
- **Nothing is dropped by itself.** What's too late is held, and someone is asked whether it should still go out.
- No post is changed by itself. A person picks that, or a flow has a step for it.
- A question for a yes doesn't go through it, and neither does saving to the church's own repository.
- **The date is in every file name.** It comes first, and then what the file is of.

**These follow from that, or rest on a line that the maintainer was shown and didn't name. They can still be turned down:**

- The newest sermon goes out first, and within one sermon, what has waited the longest. So old sermons never hold up this Sunday's.
- Something is too late only if its words are about a day that has passed. The agent judges that.
- If someone said not to post a sermon, nothing of it goes out from any flow. What has its yes already, or comes from another flow, is held, and they're asked whether it should go out anyway. That's how it is for a sermon that someone hid. A hidden one stays that way until they or an admin take it off, and for one that isn't to be posted, it's [everyone who may take a cancel back](flows.md#a-flow-that-was-stopped-stays-stopped).
- It's the same for one clip, one post or one file: if someone says not to send it, or has it taken out, that's kept with it, and nothing picks it up again. Only whoever said it, or an admin, takes that back.
- If someone who may not decide it asks that something isn't posted, that alone holds nothing. The agent offers to pass it on.
- If a flow is stopped, what it made and hasn't gone out doesn't go out, whatever it was stopped for. It stays stopped until whoever stopped it, someone else with the same role, anyone who may run flows, or an admin has it go on. An admin can also have only one clip of it go out.
- A clip's sermon is out once it's on the website or posted anywhere that people can see it. The livestream of that Sunday doesn't count. Where no flow posts sermons, nobody is asked about a clip because of that.
- A sermon that isn't on the website yet stays off as long as its entry waits. If it's online already, a correction that needs no yes can show there at the next save, even while its flow is on hold.
- What a run from before a gap would send is held, too, even if its video was only finished after that.
- Something is late only if it has a day of its own, or if its words are about one. Where a church has set `late: ask`, it's also late if it couldn't go out on the day that it was put in.
- After a gap, each thing is let go by the answer about it. If there's a second gap before that, everything from before it is held that nobody has let go.
- A yes to a clip that was held is for every page that its flow names. If several things hold it, one message names all of them, and whoever hid the sermon or said not to post it is asked. If those are two people, both are, and it goes out when both have said so. An admin's word is enough in the place of both.
- If a file in a folder should be taken away again, the agent does that itself, and it's a no to that file.
- The agent reads the words of a post before it goes out, if they were written on an earlier day.
- If something is held that people were asked to post by hand, they hear that they don't have to, and are asked again if it may go out after all.

Everything else here is [a proposal](the-whole-picture.md#how-to-read-the-design).

## When a provider is down

Say YouTube signs the church out, and nobody fixes it for three weeks. The Sunday flow still runs every week. The video is made, Facebook gets its post, and the website is updated. Only the YouTube video waits.

```mermaid
flowchart LR
  s1["March 8"]
  s2["March 15"]
  s3["March 22"]
  box["<b>The outbox</b><br>3 videos waiting<br>for YouTube"]
  fixed["YouTube is<br>signed in again"]
  sent["All 3 are posted,<br>newest first"]

  s1 --> box
  s2 --> box
  s3 --> box
  box --> fixed
  fixed --> sent
```

- **The flow goes on, and finishes.** It says what's still on its way. A post that needs the video's link [waits here too](flows.md#steps-after-one-that-sends), next to the video, and goes out after it.
- **The admins hear about it** when YouTube stops working, in [one message](lists.md#trouble): what broke, what's waiting, and what to do. The agent decides when to bring it up again.
- **Whoever a flow tells about the video** hears now [that it's ready, and that it's late](approvals.md#telling-someone). When it's up, they hear that, too.
- **The website shows the sermon without the video.** When the video is up, the page gets it.
- **Each video keeps its own date,** the day the sermon was preached, if the website has a field for that.
- **Nobody has to run the old flows again.** When YouTube works, the outbox sends what's there.

## The life of an entry

A sermon that goes to YouTube and Facebook has two entries, and each one goes its own way. A message to five people is five entries.

```mermaid
flowchart TD
  waiting["<b>waiting</b>"]
  sending["<b>sending</b>"]
  sent["<b>sent</b>"]
  there(["<b>there</b>"])
  unchecked(["<b>unchecked</b>"])
  unsure["<b>not-sure</b>"]
  failed["<b>failed</b>"]
  dropped(["<b>dropped</b>"])

  waiting -->|it's its turn| sending
  sending -->|the provider took it| sent
  sending -->|the provider can't be reached,<br>or it's held before a person<br>has posted it by hand| waiting
  sent -->|ChurchKit looked, and it's there| there
  sent -->|nobody can look| unchecked
  sent -->|it never shows up| failed
  sending -->|it broke off partway| unsure
  unsure -->|it's there| there
  unsure -->|it isn't there, or a person says<br>to post it again| waiting
  unsure -->|a person says to leave it| unchecked
  sending -->|the provider refused it| failed
  failed -->|it's fixed| waiting
  waiting -->|someone took it out| dropped
```

| State | What it means | What happens next |
| --- | --- | --- |
| `waiting` | It hasn't been sent: the provider can't be reached, [its day](flows.md#when-it-goes-out-and-where-it-goes) isn't there yet, it needs the link of another post that isn't up yet, it's a message about a post that isn't up yet, something in it is being made again or lacks a yes again, the agent hasn't [read its words](#when-its-late-and-when-its-there-already) yet, a flow that it belongs to is on hold, it's [from before a gap](#if-there-was-a-gap), or someone has been asked about it | It's sent as soon as nothing is in the way |
| `sending` | A worker or the agent is doing it now | If it ends without an answer, or [its time is up](agent-tasks.md#where-a-task-can-be), it's `not-sure` |
| `sent` | The provider said it took it | ChurchKit looks for it there, and for everything that belongs to it. If the video is up and its subtitles couldn't be added, it stays at `sent`, and they're tried again at [the agent's next look](agent.md#a-few-looks-a-day) |
| `there` | ChurchKit found it, with everything on it, and those who are meant to can see it | It's finished. The link is saved. If something about it is wrong and can't be corrected, the admins hear what |
| `unchecked` | Nobody can tell whether it's there. The provider took it and nobody can look, like with an email, or the sending broke off and a person said to leave it | It's finished, and ChurchKit says that it couldn't check. A post that would have linked to it is held, and [someone is asked](approvals.md#when-something-looks-off) |
| `not-sure` | The sending broke off, so it could have gone out or not | ChurchKit looks before it does anything else. If it can't tell, the agent says [what it tried and what it doesn't know](lists.md#not-sure), and a person picks. "Post it again" makes it `waiting` again. "Leave it" makes it `unchecked`, or `there` if they give the link. Without an answer, nothing happens |
| `failed` | The provider refused it, like a video that's too long, or took it and never showed it | The admins hear why. A sermon's page that never got online [isn't marked as online](website.md#which-sermons-are-on-it). When it's fixed, `churchkit outbox send CODE` sends this same entry again |
| `dropped` | It was taken out | Nothing. Only if it was taken out because its flow was stopped, and [that flow goes on after all](flows.md#a-flow-that-was-stopped-stays-stopped), it's put in again. The log says who did that, and why. If someone said not to send it, [that's a no, and it stays](approvals.md#where-a-no-is-kept) |

**What's waiting keeps its files.** The video stays on the computer as long as its entry is open. On a new computer, it's made again from the same versions, and the yes still counts. If that isn't possible, because the recording is gone, the entry has failed, and the admins hear why.

**A finished entry stays for 30 days.** So ChurchKit still knows which file in a folder it put there, and can replace it with a corrected one. After that, the log has the rest. Only the entry of a file that someone said not to send stays longer: [as long as that no counts](approvals.md#where-a-no-is-kept). `churchkit outbox list` shows it apart from what waits, because nothing about it is stuck.

## What an entry looks like

```json as=outbox-entry
{
  "entry": "c2d8",
  "tool": "main-channel.post-video",
  "settings": { "visibility": "public", "playlist": "Sermons" },
  "about": "sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6",
  "run": "7c31",
  "step": "youtube",
  "sends": { "sermon.posts.main-channel.post-video.title": 1, "sermon.posts.main-channel.post-video.words": 1, "sermon.video": 1, "sermon.subtitles": 1 },
  "state": "waiting",
  "why": "YouTube is signed out",
  "tries": 0,
  "added": "2026-03-08T22:20:05Z",
  "late": "send",
  "there_already": "once"
}
```

It names the fields and their versions, and not the words themselves. It keeps the settings as they were when it was put in, so a flow that's changed later doesn't change what's on its way. [Every field of an entry](work-files.md#outbox-entry) is in the details.

Entries are saved with the church's records, so a new computer knows what has gone out, too. Every change is also written in the log.

**What an entry still waits for is in `waits_for`:** the link of another post, like `sermon.posts.main-channel.post-video.link`, or a step like `step.website`. A step counts as there when everything that it sends is there. So [a message about a website that's down](approvals.md#telling-someone), or a post with the address of the sermon's page, goes out when the website is up again, even if its flow has long been finished. If the post has that address and its step doesn't require `step.website`, it waits for `sermon.page`, and that counts as there when the page is up.

A message to a person is an entry as well, and the entry's code is the id of the message. So the agent says `churchkit message sent` with it, like for every message. While the agent has it, the entry is `sending`, and `handed_over` says since when. After 15 minutes, it's handed over again, and [the agent looks first](approvals.md#how-a-message-goes-out). The entry says who gets it, and the exact words, also if the agent used its own. It has no address, because that's looked up when the message is sent. If a message is about a record that stays on this computer, its entry stays here too, in `private/`.

**If the step has an `approval` line,** [the step waits for the yes](approvals.md#on-a-step-that-sends), and nothing of it is in the outbox before that. The entry comes with its yes, for exactly the versions that it sends.

## Before anything is sent

**Everything that leaves the church's computer for people goes through this one list:** a post, a clip, a sermon's page on the website, a file in somebody else's folder, a message about something that was posted. It makes no difference whether a step of a flow sends it, a task on the schedule, or the agent with `churchkit tool use` because someone asked in a chat. Other pages say what a part of it means for them. What may go out is decided here.

ChurchKit checks all of it every time, even if the entry has been waiting for weeks.

**The thing itself**

1. **Is anything in it waiting for a yes, or did someone say no?** That goes all the way down: a no to the Sermon Title Card also holds the video that was made with it. A yes stays good while an entry waits. If a field was changed since then and its step has an `approval` line, it needs a new yes, and then the new version goes out. If a field is being made again, the entry waits for it. **If someone said not to send it, or had it taken out of the outbox, [that no is kept with it](approvals.md#where-a-no-is-kept), and nothing sends it, not even as a new entry.** For a clip, that's also a no on its sermon to everything that goes to that page. It stays held [if the flow or the step is gone](approvals.md#what-cant-be-sent). What nobody was asked about goes out.
2. **For a clip: was it changed after its yes?** That's so if a word in it was corrected in the transcript, or the sermon's title, passage or speaker. Then [the clip is made again](clips.md#when-the-sermon-changes) and held, and people [are asked](lists.md#clip-changed) whether it's still okay. If the step that asked about it has an `approval` line, that's whoever the line names, and it takes as many yeses as the line says. Without one, it's whoever approved it, or an admin. Their answer is the new yes. If the transcript says something else there and nobody corrected that on purpose, the clip is always held and asked about, also if it never needed a yes.
3. **For a clip: is it still supposed to go there?** If a person took this place out of the clip's [`goes_to`](records.md#clip), the post is taken out.

**Its sermon**

4. **Did someone say not to post this sermon?** That belongs to the sermon, and not to one run of a flow. It's kept there, in [`not_to_be_posted`](records.md#sermon), whoever said it and however: as [an answer](approvals.md#what-it-says), or [in a chat](flows.md#taking-a-sermon-off-a-flow). Then nothing of that sermon goes out from any flow. What only a flow that's stopped still had in the outbox is taken out, whether it was running or finished, like a video for YouTube: nobody is asked about that again. If several flows still have something of it there, [each one is stopped](flows.md#taking-a-sermon-off-a-flow). Everything else of it is held, like a clip that has its yes, or a post of a flow that wasn't stopped, and whoever said it [is asked](approvals.md#when-something-looks-off) about each one. A recording that comes in changes nothing. Whoever said it takes it off, and so can [everyone else who may take a cancel back](flows.md#a-flow-that-was-stopped-stays-stopped). Then the flows that were stopped with it go on. If something of it is up already, and [they're asked about that](lists.md#changed-their-mind) and pick "Change it there", that's their word for this change, and it isn't held because of this. **If someone asks for that who may not decide it,** [that alone holds nothing](approvals.md#whose-it-is-and-where-it-goes). That's also so for one clip or one post.
5. **Did someone hide it?** If a person set `public` to `false`, whatever is still on its way for that sermon or its clips is held, and [that person is asked](approvals.md#when-something-looks-off).
6. **For a clip: is its sermon out?** It's out once it's on the website or posted anywhere that people can see it, by ChurchKit or by a person. A post counts if its `seen_by` is `everyone`. So one that only the church can see doesn't count, and neither does one that was hidden since. If it's neither, the clip is held, and [someone is asked](approvals.md#when-something-looks-off), each time and whatever the reason is: the sermon still waits for a yes, it isn't made yet, or something holds it. The livestream of that Sunday doesn't count as the sermon being out. At a church where no flow posts sermons or puts them on the website, nobody is asked because of this. If something else on this list holds the clip, too, [one message names all the reasons](#when-a-person-says-go-ahead).

**The flows that work on it**

7. **Is a flow that it belongs to on hold, or was it stopped?** That's the flow that put it in, and every flow that made something that it sends. ChurchKit sees that in [the run](work-files.md#run), under `made`. For a clip, it's also every flow that works on its sermon. While one is on hold, it waits until [someone lets that flow go](approvals.md#when-a-flow-is-on-hold). Until then, people are asked for a yes that's missing (1 and 2), and about nothing else on this list. **If it was stopped,** whatever for, what it made doesn't go out, unless a flow that wasn't stopped has put it in. If someone asks for it, like for a clip, ChurchKit says that its flow was stopped, and why. It can go out once someone who may has [that flow go on](flows.md#a-flow-that-was-stopped-stays-stopped). The schedule and the agent don't do that by themselves. If an admin wants only one clip of it, that clip can go out, [and nothing else](#when-a-person-says-go-ahead). If it was on hold when it was stopped, it's on hold again once it goes on.
8. **Is it from [before a gap](#if-there-was-a-gap)?** Then it's held until someone has answered about it, or the agent has let the gap go.

**The moment, the rules and the way there**

9. **Is it the day?** A post can have [a day to go out](flows.md#when-it-goes-out-and-where-it-goes), and waits for it. If its words were written on an earlier day, the agent reads them first, whenever it was put into the outbox. If they're about a day that has passed, [it's held](#when-its-late-and-when-its-there-already), and someone is asked. If its tool says `late: ask`, it's held as soon as it's late.
10. **Does it break one of [the church's own rules](flows.md#a-churchs-own-rules)?** Then it's held, and someone is asked. For the website, there are [a few more](website.md#before-its-published).
11. **Is the provider working, and is every link there that it needs?** If a link will never come, because someone canceled that post, [a message about it is taken out](approvals.md#after-a-no). A post is held, and [someone is asked](approvals.md#when-something-looks-off) whether it should go out without the link. It's the same for a post with the address of the sermon's page, if someone canceled the page, or if no flow of the church puts sermons on the website. Then [the question shows the words without it](approvals.md#telling-someone).
12. **Is it there already?** [How ChurchKit looks](#is-it-there-already) is further down.

**A message about a post goes with that post.** As long as the post is held, the message waits, and nobody is asked about the message by itself. If the post is taken out, so is the message.

**What people were asked to [post by hand](provider-list.md#by-hand) isn't out until one of them says that it's up.** If something on this list holds it before that, like because someone said not to post the sermon, they hear [that they don't have to](lists.md#not-needed-anymore). If it may go out after all, they're asked again.

**The website is made whole, and a sermon that isn't online yet stays off as long as its entry waits here.** [`sermon.public`](website.md#which-sermons-are-on-it) is only set when that entry goes out, after all of these checks. So it isn't online because another sermon was published, or because something was saved.

### If there was a gap

If a flow on the schedule should have started and didn't, the agent was away. [Each command looks for that first](running.md#what-each-command-does), and so does a worker. Then everything that was in the outbox before that is held, and `churchkit outbox send` leaves it there and says so. It goes on in one of two ways:

- **A person says what still matters.** The agent [asks that once](agent.md#after-a-long-time), with one command. It makes the list, and a message of its own for each clip that waits. Each thing is let go by the answer about it, and what nobody has answered about stays held. The gap is over when nothing from before is held anymore.
- **The agent lets it go on purpose,** because the gap doesn't matter, like one day with the computer off: `churchkit outbox let-go --from agent --reason WORDS`. The reason is in the log, like when it lets go [a flow that it held itself](approvals.md#when-a-flow-is-on-hold).

[Since when, and what didn't start](work-files.md#whats-known-about-the-schedule), is in `data/schedule.json`. What's put in from now on isn't held, with one exception: **a run from before the gap.** Its code may finish its work, like a video that was being made. What it then would send is held like everything else from before, and what it would ask waits, too, until a person has said that this run still matters or the agent has let the gap go. If someone runs `churchkit flow start` for it again, it's not from before anymore.

**If there's a second gap while the first one isn't over,** `seen` moves to the last one. Everything from before that is held that nobody has let go: what's left from the first gap, and what came in between the two. What someone has let go stays let go. The agent asks again what still matters, with one list for all of it.

### When a person says "go ahead"

If one of these checks holds something back, [someone is asked](approvals.md#when-something-looks-off). When they say "Send it anyway," the entry keeps that in `go_ahead`: which check, who, when, and for which versions. From then on, that check is skipped. The others aren't, and if a version changes, it's asked about again. It counts for this one entry only. So if it's about a sermon that isn't to be posted, everything else of that sermon stays held.

- **For a clip, it's for the clip,** on every page that its flow names. Each of its entries keeps it, also one that's put in later. So nobody is asked once for Facebook and once for YouTube.
- **If several things hold it, one message names all of them,** and "Send it anyway" settles each one that it named. So whoever said "Post it anyway" about a hidden sermon isn't asked right after that whether the sermon is out. Whoever hid the sermon or said not to post it is the one who's asked, also if something else holds it on top of that, like that the sermon isn't out yet. An admin is asked only if that person can't be. If one person hid it and another one said not to post it, both are asked, and it goes out when both have said so. If an admin says to send it, that's enough, whoever was asked.
- **"Don't send it" is a no,** and [it stays](approvals.md#where-a-no-is-kept), also if the reason goes away.
- **For a website with far fewer sermons, it's a no to that version of the website,** and not to the sermon whose page was on its way. That one goes on waiting. It goes out with the next version that has nothing wrong with it, and nobody has to take anything back.

It's the same if nobody could tell whether something is there, and a person said: "Post it again." Then it's sent without another look. That's used up as soon as the sending begins. If it breaks off again, ChurchKit has to look again, or the video could be there twice.

**A yes can't be skipped like that.** For number 1, it takes the yes itself, or an override by an admin, and a no has to be taken back. For number 2, it takes the new yes. For number 7, someone has to let the flow go, or start it again if it was stopped. There's one exception: an admin can have one clip of a stopped flow go out. That's kept in `go_ahead`, like the others, for the clip on every page that its flow names, unless they name one. So is every other reason that the agent named before they confirmed, and nobody is asked about those again. For number 8, the answer after the gap is enough, and nothing about it is in `go_ahead`.

### What always goes ahead

**The first ten are only for what puts something out.** Hiding a post, taking one down, or publishing the website without a sermon always goes ahead. Otherwise, a sermon that was hidden couldn't be taken off YouTube. Before something is gone for good, the agent asks once.

**ChurchKit's own messages about how things stand go ahead, too,** like that a flow is on hold, or that a post is late. Otherwise, nobody would hear why something is held. Only the ones that were already waiting before a gap are held with everything else from then.

**The entry is taken before the sending begins.** If the agent has it, no program sends it at the same time, and the other way around. That's true for a flow, a second flow and a request in a chat.

## Is it there already?

ChurchKit asks the provider's `find-post`, or whatever tool the contract names in `finds`. It looks for the sermon's own post, whether ChurchKit put it there or a person did.

- **By its id,** if ChurchKit knows it. That's sure.
- **By its title,** within a week of the sermon's date, or at any time since it went into the outbox. Capital letters don't matter. A post without a title, like a message on Facebook, is found by exactly the same words. If two fit, ChurchKit asks.
- **What it knows as something else doesn't count:** another sermon's post, a clip, or the livestream of the same Sunday, even if the title is the same.
- **If the look didn't go back far enough,** like in a list of the 25 newest videos, the answer isn't "no". It's that nobody knows. The entry is `not-sure`, and [a person decides](#when-it-isnt-clear).

| What it finds | What happens |
| --- | --- |
| It's there, and everyone who's meant to can see it | The link is saved, and nothing is sent |
| It's there, and fewer people can see it than are meant to, like a draft that a broken connection left behind | It's finished: the last step is done again with that same post. Nothing is uploaded twice |
| It isn't there | It's sent |

The entry says who's meant to see it. If a church posts its videos so that only people with the link can see them, that's how it stays.

### When it isn't clear

A post can break off right at the end. ChurchKit doesn't know if it went out, and a website can take a while to show what it took. So "it isn't there" is only believed after some time. Each provider says how long, in `shows_within`: ten minutes for most, and an hour for Facebook and Spotify.

If code does the posting and the website gives a post its id before the last step, that id is saved first. Then ChurchKit can ask for exactly that one, and the next try goes on with it. An agent in a browser can't report that. So whoever takes up its task looks first.

Until it's clear, nobody sends it another way, and nobody does it by hand. If the time is up and it isn't there, it's sent again.

**If the agent can't tell, or nobody can look, like with an email, a person decides.** The agent doesn't ask them to go and look. It says [what it tried and what it doesn't know](lists.md#not-sure), and they pick: post it again, or leave it.

## When it's late, and when it's there already

The outbox doesn't know anything about YouTube or email. The contract of each tool that sends says two things.

**`late`: what to do if it's late**

| It says | Example |
| --- | --- |
| `send`: send it when the provider is back. If its words are about a day that has passed, it's held, and someone is asked | A sermon video, a message to someone |
| `newest`: send only the newest version of the same thing | The website, a bulletin in a folder |
| `ask`: hold it as soon as it's late, and ask whether it should still go out. Without a day of its own, it's late if it couldn't go out on the day that it was put into the outbox | Whatever a church wants to be asked about each time |

A church can change this for each tool, in the settings.

**Something is late** only if it has [a day of its own](flows.md#when-it-goes-out-and-where-it-goes), in `goes_out`, and couldn't go out on it, or if its words are about a day, like "Join us tomorrow." Sunday's video that waits for YouTube is never late in this sense, however long that takes. It goes out when YouTube is back. Only if the church has set `late: ask` for that tool, it's late from the next day on, and someone is asked. Whoever should hear of it is still told [that it isn't up yet](approvals.md#telling-someone).

**It's too late only if its words are about a day that has passed.** That the sermon was weeks ago doesn't make it too late. No program can tell what words are about, so the agent judges that, before it's sent. **It goes by the day that the words were written, and not by the age of the entry:** a post whose words had their yes on Saturday can be put in on Monday, and say "Join us tomorrow." So everything whose words were written on an earlier day is left for the agent first, whether a step puts it in, `churchkit tool use`, or `churchkit outbox send` finds it there. For a message, that's the day that it was put in. A page of the website and a file aren't read first: they go out in their newest version. ChurchKit lists what has to be read, and the agent reads it. If the words are about no day, or still hold, it sends that one, with `churchkit outbox send c2d8`. If they don't, it has someone asked, with `churchkit message new --kind looks-off --about outbox/c2d8`. If it still waits on another day, the agent reads them again.

**Nothing is dropped because it's late.** ChurchKit [holds it and asks](approvals.md#when-something-looks-off). Something with [a day of its own](flows.md#when-it-goes-out-and-where-it-goes), in `goes_out`, that couldn't go out on that day goes out when the provider is back, unless its words are about a day that has passed.

**When the newest version is up, the older ones of the same thing are closed with it,** as `there`. Everything in them is in it. Their steps are done, and nobody gets a message about it. Last Sunday's bulletin isn't an older version of this Sunday's. It's another file, and it's sent, too. On the website, it's the page of one sermon. An entry of another sermon isn't closed with it.

**`there_already`: what to do if it's there already**

| It says | Example |
| --- | --- |
| `once`: never send it twice | A video, a post, a message |
| `replace`: put the new one in its place | The website, a bulletin in a folder |

The website and a file in a folder are also sent again by themselves when they're out of date. That's for a page or a file that's there already. A sermon that has no page doesn't get one that way. A post never is, because people have already seen it and shared it.

If the same bulletin is made again, the new one takes its place. ChurchKit keeps a mark of each file that it put somewhere. If the one that's there has another mark, someone else changed it, and it's never replaced. ChurchKit says which one it is.

### What a file is called

**Every file that ChurchKit puts somewhere for people begins with the date, and says what it's of:** `2026-03-08-the-good-shepherd.mp4`, or `2026-03-08-bulletin.pdf`. That's so in a folder on this computer or in Google Drive, and for a file that goes along with a message. So this week's never replaces last week's, and a folder is in order by itself.

- **The date** is the day of the sermon or the service, and not the day that the file was made. Something without a day, like a song, has the day on which it was first put there.
- **What it's of** is a sermon's title, and otherwise what it is, like `bulletin`. It's in small letters, with hyphens.
- **If two would have the same name,** what tells them apart comes at the end: `2026-03-08-bulletin-evening-service.pdf`.
- **The name stays** if the same thing is put there again, even if the title was corrected in between. So a link that someone has still works, and nothing is there twice.

A recording that a person put into the folder keeps the name that they gave it there. If [`file-recording`](tool-list.md#file-recording) moves it to the folder for finished ones, the date comes in front of it.

### If it went out by email

An email can't be replaced. If a bulletin that went out by email is corrected on Saturday, whoever approves the new one [also hears who has the old one](lists.md#send-again), and says whether they should get the new one. If nobody approves it, an admin is asked. After a yes, it goes to the same people.

## Taking something back

- **To change a post that's up,** the agent uses `change-post`, with the new words. That's only done if a person picked it, or if a flow has it as a step. They're kept with the entry, and they're in the record once the change is up. If the old ones came from a step with an `approval` line, the new ones need that yes first.
- **To hide a post,** there's `hide-post`. Who can see it from then on is kept in `seen_by`, with the post or with that copy in `sermon.media`. ChurchKit goes by that, and doesn't hide the last place where a sermon can be played, unless someone says so. Then the agent sets `last_one`. An admin can also have a post deleted. Then it's gone for good, so the agent asks once before it does that.
- **If someone removed a post on the website itself,** ChurchKit notices the next time it looks, and asks what to do. It doesn't post it again by itself. If they say to leave it, or if someone had a post deleted, that's a no to that post, and [it stays](approvals.md#where-a-no-is-kept).
- **To take a file out of a folder again,** like the bulletin of a service that was canceled, there's no tool. The agent does it itself, after someone has said yes to [the question](lists.md#changed-their-mind). That's a no to that file, [kept with its entry](approvals.md#where-a-no-is-kept), so nothing puts it there again.
- **To send something again on purpose,** someone says so. The old post is taken off the record first, with `churchkit record unset`, and the log keeps it.
- **To take something out before it goes,** there's `churchkit outbox drop c2d8`, with a `--reason`. Its step is skipped, and [it stays out](approvals.md#where-a-no-is-kept): no flow, no task and no request in a chat puts it in again. If whoever said that, or an admin, wants it sent after all, it's `churchkit outbox send c2d8`, with `--from` and that person. For anybody else, the agent too, that's refused. A message that was to tell someone about it is taken out, too, and the command says [who now isn't told](approvals.md#after-a-no). A post that would have linked to it is held, and [someone is asked](approvals.md#when-something-looks-off) whether it should go out without the link. Taking a sermon off its flow does the same for everything that only this flow still has in the outbox.

> **Open:** [What if a post is changed or removed on the website?](open-questions.md#posts-changed-there)

## Who empties it

A flow sends what it can right away: code in the background, and the agent with what's in [`needs_you`](running.md#what-can-be-in-needs_you). It stays open until that's done. What can't go out now stays here, and [the flow finishes without it](flows.md#when-a-flow-is-finished).

**What's left is picked up in [a few looks a day](agent.md#a-few-looks-a-day),** at times that the church sets. The agent looks at whatever is open then, and the outbox is part of that.

```mermaid
flowchart TD
  wake["The schedule starts the agent.<br>It looks at everything that's open"]
  check{"Does the provider<br>work again?"}
  waits(["It goes on waiting"])
  who{"Who can<br>send it?"}
  code["ChurchKit sends it<br>in the background"]
  agent["It's in <b>needs_you</b>,<br>and the agent sends it"]
  look(["ChurchKit looks<br>whether it's there"])

  wake --> check
  check -->|no| waits
  check -->|yes| who
  who -->|code or a helper| code
  who -->|the agent| agent
  code --> look
  agent --> look
```

[Who does it](agent-tasks.md#who-does-it-the-agent-or-a-helper) is decided the same way as in a flow. In ChurchKit's examples, it's the agent itself or a new session of it. An outside helper can do it, too, if the church sets it up that way.

- **A provider that's broken is checked first,** if something waits for it. Otherwise, nobody would notice that YouTube is back. That's done in those looks, and always before something is sent.
- **If someone says that it's fixed,** nobody waits for the next look. The agent runs `churchkit provider check main-channel`, and if it passes, everything that waited for it goes out. If its words were written on an earlier day, the agent [reads them first](#when-its-late-and-when-its-there-already).
- **If something in the outbox has a time to go out,** like Wednesday at noon, the agent sets itself a reminder: a task on its schedule that runs once, a few minutes after noon, and sends it. ChurchKit says so in `needs_you` when it's put in, and again if someone moves it. It isn't in `config/schedule.yaml`.

When a link comes in late, whatever waited for it in the outbox is sent next. No flow has to be open for that. A page on the website gets its video then, even weeks later.

## A copy never sends

One church runs on one computer. If someone copies the church's folder, like to try something out, **the copy never sends anything.** So nobody posts a sermon or writes to the pastor by accident.

**Which folder is the one in use** can't be in the folder itself, because every copy of it would say the same. It's in [a small file outside of it](work-files.md#this-computer), `~/.churchkit/computer.json`, with the path of the church's folder. A folder with another path is only a copy.

**If that computer is lost,** the new one starts from what was last saved, and ChurchKit saves right after each thing it sends. Someone tells the agent that this is the church's computer now, and the agent notes that with `churchkit setup run send-from-here`. Until then, the folder there is a copy and sends nothing, too. After that, ChurchKit looks first before it sends anything that was waiting. If nobody can tell whether it went out, like with an email, [a person decides](#when-it-isnt-clear).

## What doesn't go through it

- **A question to someone,** like asking the pastor for a yes. [The question](approvals.md#the-question) keeps track of that itself. A message that doesn't need an answer does go through the outbox, like telling an admin that something broke.
- **Saving to the church's own repository.**
- **Anything that's only fetched or made,** like a transcript or a picture.

## What is always true

1. **Nothing goes out without an entry,** except a question and the church's own saved work.
2. **Nothing goes out twice without an approval,** and nothing is sent again on a guess.
3. **One provider that's down never holds up another.**
4. **Nothing disappears quietly.** What's too late or looks wrong is held, and someone is asked. Only a person takes something out, and then it stays out until someone who may says otherwise.
