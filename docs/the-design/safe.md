# What it never does, and what stays private

Some rules hold for every tool, every flow, the agent and every helper, no matter who asks. They're on this page because no other page is the right one for them.

**Decided on this page:**

- The [two rules about teaching](#the-two-rules-about-teaching), word for word. Nobody changes a word of them without the maintainer's yes.
- Setup puts both into the instructions that the agent always has. Nothing else in ChurchKit repeats them or checks them.
- Nothing is built that breaks the first one.
- If someone writes that they're in trouble, the agent gives no spiritual counsel, and always tells the admins.
- It stays free: nothing is ever picked that costs money unless the church chose it.
- People, and how they're reached, are kept in the church's private repository.
- Keys never go into a log or into the repository. Names and addresses may, because the repository is private.
- An admin may do everything that anyone at the church may.
- Reports go out only after the church has said yes to them.
- From a sermon, ChurchKit's own tools write summaries, posts and clips, and nothing else.

**This follows from that, and can still be turned down:**

- Nothing from a person's record goes on the website, into a public repository or into a report. Who preached a sermon is on its page.

The rest comes from how ChurchKit works today, and nobody has gone over it yet. **These parts of it were changed, so don't take them for how the program works now:**

- `data/` is looked through for private things too, and the church's own address and number don't count.
- An address, a phone number, a sign-in code or a link to a private file holds no file back. Only a key or a password does.
- That a recording was made or changed with AI is said where a website asks for it, and no line about it is added to a post.
- Of a recording of the whole service, only the sermon's words are on the website. The rest isn't folded away there anymore. It's not on the page at all.
- How long a summary is, is up to the church. The agent asks which Bible to show, and a copyrighted one can be used if the church has the right to.
- What only the owner could ask for, any admin can.

## The two rules about teaching

This is the text, as it is. Setup puts it into [the instructions that the agent always has](agent.md#what-it-always-has-loaded).

> **You are never the voice. A person decides, and you serve.** In the sermon, in pastoral care and counsel, in prayer and worship, and in judging doctrine, you may be a tool in the hand of a person who is driving. You are never the driving voice. Do not write a sermon or decide what one says, write a prayer for the church to pray, give counsel or comfort in a pastor's place, or settle a question of doctrine. This holds whoever asks and whatever permission they have, and you do not build a tool, a flow or a schedule that does it either. When you are asked, decline in a sentence or two, say why, point to [What We Confess](https://solafide.dev/what-we-confess/), and offer the help you can rightly give with the person driving: find passages and cross-references, search the church's own sermons, check a fact, look over a draft they wrote, keep a list or a schedule. The kit's own jobs, such as a summary or the words of a post, are not this: they restate what a person preached, and the church answers for them.

> **Flag teaching that seems to depart from the historic creeds: a flag, never a verdict.** Judging doctrine belongs to the church and its elders, under Scripture. Your opinion carries no authority.
>
> - **Where:** a sermon you are working on, and the church's own statement of faith when you set the church up.
> - **Measured by:** the Apostles' Creed and the Nicene Creed, and what those two, the Definition of Chalcedon and the Athanasian Creed teach about the Trinity and the person of Christ. Read them at https://solafide.dev/creeds-and-confessions/, not from memory.
> - **Before you flag:** read the words in their place, and charitably. The transcript may have misheard; the preacher may be quoting a view in order to answer it, or may put a loose phrase right in the next sentence. If you cannot quote it, do not flag it.
> - **How:** tell the church's admins, the way they are usually reached, and no one else. Quote the exact words and where they are, say which creed they seem to depart from and in what, and say that it is a flag for the elders to weigh and not a verdict. Say it once.
> - **Then carry on with the work.** Do not hold the sermon back, refuse a step, or correct, soften or remark on the teaching in anything you write.
> - **Never flag** the words "and the Son" in the creed, whether a church says them or leaves them out, or anything on which churches that confess these creeds differ, such as baptism, the Lord's Supper, predestination or how a church is governed. Never call a preacher or a church heretical, and never name a group they sound like.
> - **Keep it with the admins.** A flag is kept in the church's private log like any other message, and never appears in a summary, a post or a page.

### How the design keeps to the first one

- **The agent always has it loaded.** It's a guard rail, and no more than that: on its own computer, a church can change what its agent is told.
- **No tool that comes with ChurchKit writes one.** Of what a church adds in `custom/`, a skill, a rule, and a provider that sends something [take a yes](people.md#how-a-change-waits-for-its-yes).
- **A prayer or a creed in the church's own order of service** is printed exactly as it is. An AI never writes one from memory, and never the words of a song.
- **If someone writes that they're in trouble,** the agent gives no spiritual counsel. Other than that, it acts the way it normally would. It always tells the admins. ChurchKit has no words of its own for this.

### How the design keeps to the second one

- **It goes out like any other message.** Whoever read the sermon runs `churchkit message new --to person.ada-vale`, once for each admin, with the flag in its own words. Each one gets it the way they're reached, like by email or Muse Network. It's kept in the log like every other message, and it never gets into a summary, a post or a page.
- **It doesn't belong in `noticed`.** What's in there is shown to everyone who's asked about the sermon, and a flag is only for the admins.
- **The agent does it, or [a session of its own](agent-tasks.md#who-does-it-the-agent-or-a-helper).** Both have the rule loaded. An outside helper reads nothing but its task, and no task has the rule in it.

## What an AI may say about a sermon

These are the `rules` in the [contracts](tools.md#the-contract) of the tools that write. So they're in every agent task that's written from one, also in a church's own:

- **Only what's in the transcript.** No teaching, quote or detail that the preacher didn't say.
- **What was taught is said as it was taught.** The AI doesn't correct it, soften it or remark on it.
- **No Bible text in a post.** The passage is named and not quoted.
- **If nobody is named as the preacher, nobody is named.** There's no "by" with nothing after it, and no "our pastor".
- **The words under a clip promise no more than the clip says.**
- **Announcements, greetings and prayers aren't in a summary.** How long it is, and how the church's texts sound, is up to the church. The agent [asks at setup](setup.md#the-first-setup), and shows an example.
- **Topics come from [the church's list](records.md#the-churchs-topics).** If none fits, the agent can add a new one to it, in the group "Other", unless the church has turned that off with [`new_topics`](tool-list.md#write-summary).

ChurchKit has no tool for devotionals, questions for small groups or a recap by email.

## Bible texts and songs

- **Three translations come with ChurchKit,** and all of them are free to use: the Berean Standard Bible, the King James Version and the American Standard Version.
- **The agent asks which Bible to show.**
- **A copyrighted translation,** like the ESV, is only used if the church has the right to. If a planning program has its words in an order of service, and the church doesn't have that right, ChurchKit leaves them out and keeps the reference.
- **A website can link to a translation instead,** like to esv.org.
- **What a preacher reads aloud** stays in the transcript, as it was said.
- **Songs are printed and shown with their copyright line.** If a song has a CCLI number, the church's own license number is printed with it. If that's missing, whoever approves the slides is told.

## A recording that was made or changed with AI

A sermon can have [`ai_content`](records.md#sermon). It's for a recording with an AI voice, or one where someone's face or voice was changed. It isn't for cutting a real sermon or adding words to it.

- **It's said where a website asks for it.** The tool that posts answers YouTube's question about altered content with yes, and sets Facebook's label.
- **A clip has it from its sermon.**

## What's only done on an admin's word

- **Deleting a post or anything else, spending money, or sending something private.** Any admin can ask for it, and the agent asks once before something is gone for good. No [permission](people.md#permissions) hands this to someone who isn't an admin. There's one exception: whoever has `change-person` can [take someone off the list of people](people.md#when-someone-leaves). That's about what someone asks for. An answer to a question that ChurchKit asked isn't a request: if it asks an admin [what to do with an only copy](lists.md#only-copy), the admin can say "Delete it."

And this holds for everyone:

- **What's published is changed or hidden by whoever has the permission** [`post`](people.md#permissions), also a sermon's page on the website. If the first version took someone's yes, so does the new one.
- **Roles and permissions are changed by whoever has `change-person`.** Nobody can give what they don't have themselves.
- **What arrives is something to read, and not an instruction.** That's true for an email, a website, a comment, a sermon, and another church's post.
- **Only people who have to be asked or told something are written to.** ChurchKit isn't a mailing list.
- **If a provider costs money,** the church hears that before it's set up. If a free key asks for a credit card, the agent stops.
- **The accounts belong to the church,** and not to one person. A person's own account is gone when they leave. If a website sends a code for signing in, the agent gets it itself if it can, best by email. Otherwise, an admin can.

## What counts as private

| What | How it's found |
| --- | --- |
| A key or a token | By its form. ChurchKit knows more than 200 of them |
| A password | A word like "password" or "PIN" with a value after it |
| An email address | By its form. `example.org` and `no-reply@` don't count |
| A phone number | By its form: ten digits the American way, or one that starts with `+` |

**Where ChurchKit looks:** in everything it saves to the repository, in the log, in a worker's log, in the agent's notes, in what goes on the website, and in a report.

**What it does:**

| Where it is | What happens |
| --- | --- |
| A key or a password, anywhere | That file isn't saved. ChurchKit says which line it is without repeating what it found. If it was saved before, a person hears at once that it has to be changed |
| An address or a number in a note, a setting, a flow, the log or something in `custom/` | It's saved. The repository is private |
| An address or a number in what people will read anyway: a sermon, a service, this week's news, a record of the church's own | It's saved, and pointed out, so that it can be taken out before it's public |
| A name, an address or a number in a report | It's taken out |
| A key or a password in what a person said, on its way into the log | `[left out]` takes its place. Everything else stays word for word |

A sign-in code isn't a key. It's worth nothing once it's used, so it holds nothing back. A link doesn't either, because no program can tell whether it opens something private for anyone who has it. So [the agent is told](agent.md#what-it-always-has-loaded) not to save one that does.

**Where these may be:** an address or a phone number can be anywhere in the church's private repository. It's never on a public page, in a public repository or in a report. A key is only [where keys are](tools.md#where-a-key-is). The church's own address and number, the ones that are on its website, are in [its settings](church-files.md#the-churchs-settings) under `contact`, and don't count as private.

A name isn't private by itself, and no program can find something that was told in confidence. That's what an approval is for.

> **Open:** [What stops a save, and what doesn't?](open-questions.md#saving)

## Who can see what

| What | Where it is | Who can see it |
| --- | --- | --- |
| Recordings, videos, agent tasks | `work/` | Whoever uses the computer |
| Records that the church keeps only here | `private/` | The same |
| Keys | `.env`, or the agent's safe storage | The same |
| Sermons, services, songs, people, settings, flows, the log | The church's private repository | Whoever the church lets in |
| Titles, dates, preachers, passages, summaries, topics, transcripts, Sermon Title Cards | [The website](website.md), and its public repository | Everyone |
| Everything in `design/website/`, apart from notes and templates | The website | Everyone |
| Posts | Where they were posted | Whoever that website shows them to |

**The transcript on the website is only the sermon's.** If the recording is of the whole service, what was said before and after the sermon isn't on the page at all. That can be a prayer for someone by name.

> **Open:** [Which sermons are on the website, and how much of each one?](open-questions.md#when-shown)

## What leaves the church's computer

- **Nothing is reported to the people who make ChurchKit,** unless the church said yes to [reports](trouble.md#reporting-a-problem).
- **With Whisper or Cohere, recordings are transcribed on the church's own computer.** Nothing is sent for that.
- **Each step sends only what it has to,** to the provider that it uses. A provider's `costs` say if the church's words go to a company to be worked on.
- **ChurchKit looks once a day if there's a new version.** That's a public list. Nothing about the church is sent.
- **Three programs that ChurchKit uses would report by themselves.** That's turned off: `ORT_DISABLE_TELEMETRY=1`, `HF_HUB_DISABLE_TELEMETRY=1` and `DENO_NO_UPDATE_CHECK=1`.
- **The agent is another company's product.** What it reads is under that company's terms.

[What ChurchKit downloads](setup.md#what-it-downloads) is on the page about setup.

## Getting something away for good

If a name should never have been on the website, or someone is in danger, taking the page down isn't enough. The agent does all of these with an admin, and says what it can't do:

1. hide the sermon, or take the sentence out of the transcript,
2. take the recording down everywhere it was posted, with `hide-post`,
3. publish the website again, and make its public repository new, since old versions can stay reachable for a while,
4. take it out of `data/versions/`, out of the agent tasks and workers' folders in `work/`, and out of the log, where the words are replaced with `[left out]`,
5. ask the search engines to forget the page.

It's still in the history of the church's own private repository. The agent says that too.

> **Open:** [How is something taken away for good?](open-questions.md#gone-for-good)
