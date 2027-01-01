# The website

ChurchKit makes a website of the church's sermons. People can play them, read along, search every word that was preached, look up a passage, and browse by topic.

> **In development.** This isn't the core. It's gone over when its turn comes, and until then, this page says what it's for. It comes from how it is today. These parts of it were changed, so don't take them for how the program works now:
>
> - Only the sermon's words are on its page. What was said before and after it isn't there, not even folded away.
> - If the new website has far fewer sermons, it's held, and an admin is asked.
> - GitHub makes the website from the look that has its yes, and never from one that's still waiting for it.
> - If nobody has said which Bible to show, the agent asks.
> - A copy that only the church can see isn't on the page.
> - A sermon is on it only once its own entry has gone out, and not when it's put into the outbox.
>
> **Open:** [What's still missing about the website?](open-questions.md#website)

## One website, made from everything

The website is one thing. It's made whole each time, from every sermon that may be on it. It isn't made page by page. Two tools do that:

- **`churchkit.make-website`** makes it on this computer. Nothing is online yet.
- **`publish-website`** makes it if something changed, and puts it online in place of the old one.

If a flow has a step for each, someone can look at the whole website first and say yes to it. They get pictures of the first page, of one sermon and of a list, and the agent can show them more. Then `publish-website` puts exactly that one online. If something has changed since the yes, it's made again, and they're asked again. That's for a provider with which ChurchKit does the publishing itself.

```mermaid
flowchart TD
  step["A step with <b>publish-website</b><br>in Sunday's flow"]
  held{"Does anything<br>hold it?"}
  waits(["It waits in the outbox.<br>The website stays as it is"])
  make["The website is made<br>from every sermon that<br>may be shown, and this one"]
  guard{"Is anything wrong<br>with it?"}
  send["It's put online, and this<br>sermon may be shown now"]
  look["ChurchKit asks the website<br>which version is up"]
  fewer["It's held, and an admin<br>is asked whether that's right"]
  stays(["The one that's up<br>stays as it is"])
  stop["It's refused, and the admins<br>hear what to put right"]

  step --> held
  held -->|yes| waits
  waits -.->|it's settled| held
  held -->|no| make
  make --> guard
  guard -->|no| send
  send --> look
  guard -->|"it has far fewer sermons<br>than the one that's up"| fewer
  fewer -->|yes| send
  fewer -->|"no, not this version"| stays
  guard -->|"anything else, like files there<br>that ChurchKit didn't make"| stop
  stop --> stays
```

**For now, GitHub does the publishing,** as it does today. The step saves the work, and that starts GitHub. Then ChurchKit looks at the website until the new version is up. The provider for that is [`github-pages-action`](provider-list.md#github-pages-action). The ones where the church's computer does it are on the list, and nothing on these pages picks them.

**With GitHub, saving is publishing.** Nobody looks at exactly that website before it's online. But GitHub makes it from [the look that has its yes](look.md#whats-in-the-folder), and never from one that's still waiting for it, even if that's saved already. And a sermon that wasn't online before and whose entry is held [isn't on it](#which-sermons-are-on-it), whatever else is saved.

**People can change the website without the agent.** How that goes together with a website that's made whole each time isn't settled. It belongs to the same question:

> **Open:** [Who publishes the website: the church's computer, or GitHub?](open-questions.md#website-who)

## Which sermons are on it

A sermon has a page when all of these are true:

1. **`sermon.public` is true.** ChurchKit sets that when the website's entry for this sermon really goes out, and not when it's put into the outbox.
2. **It has a title and a date.**
3. **There's something to play, or a transcript to read.**

**So a sermon that isn't online yet stays off as long as its entry waits in the outbox,** [whatever it waits for](outbox.md#before-anything-is-sent). Another sermon that's published doesn't change that, and neither does a save, or whoever makes the website: GitHub or this computer. If the flow is stopped first, the entry is taken out, and `public` is never set.

- **What's online stays online,** also while a flow is on hold. A correction that needs no yes, to a sermon that's online already, can show at the next save or when another sermon is published, even while its flow is on hold, or its own entry still waits or was taken out.
- **If it doesn't get online,** `public` is what it was before, and that's saved, too. That's so if the save or the website's repository doesn't work, if GitHub's run fails, or if the computer stopped in the middle and ChurchKit then sees that the page isn't there. The entry waits, or [has failed](outbox.md#the-life-of-an-entry). So no later save puts the page online.
- **To take one down,** someone says so: `churchkit record set sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6 --field public --value false`. That takes the permission [`post`](people.md#permissions), like for everything that's published, and so does bringing it back. The website is published again right away, and the page is gone. **The sermon counts as hidden then.** What's still on its way, like a clip, is held, and [whoever hid it is asked](approvals.md#when-something-looks-off). Nothing is deleted. What was posted elsewhere stays, and ChurchKit says where.
- **If someone wants only the page left out,** that's [a no to the page](approvals.md#where-a-no-is-kept), and they can say it before the page is made. The sermon isn't hidden then, and everything else of it goes out.
- **If a person says `true`,** like to bring one back, that puts its entry into the outbox, and no more. It's checked like every other, and `public` is true once it has gone out. If someone had hidden the sermon, that check [is settled by this word](outbox.md#when-a-person-says-go-ahead). If someone said not to post the sermon, they're asked. If someone said no to the page, or had this entry taken out of the outbox, [that's a no](approvals.md#where-a-no-is-kept), and only they or an admin can say `true`.
- **Once a sermon has a page, it keeps it,** so that links go on working, even if a new summary is waiting for a yes. The page shows the last version that was approved. So a changed value whose yes is missing isn't shown.

> **Open:** [Which sermons are on the website, and how much of each one?](open-questions.md#when-shown)

## Its pages

| Page | What's on it |
| --- | --- |
| `/` | The 12 newest sermons, and the search |
| `/sermon/2026-03-08-the-good-shepherd/` | One sermon. `?t=754` plays it from that second |
| `/all/` | Every sermon, by year |
| `/speakers/` | Who has preached, if it's more than one |
| `/scripture/`, `/scripture/john/` | Which sermons are from a book, and each time it's mentioned |
| `/topics/`, `/topics/who-jesus-is/` | Sermons by topic |
| `/assets/` | What's in the church's `design/website/` |
| [`latest.json`](made-files.md#the-newest-sermon) | The newest sermon, for a card on the church's main website |
| [`made.json`](made-files.md#what-the-website-was-made-from) | What the website was made from. That's how ChurchKit knows which version is up |

**The address of a sermon never changes.** Its last part is `sermon.page`.

### What each field does there

| Field | On the page | If it's missing |
| --- | --- | --- |
| `title`, `date` | The heading, and its place in every list | No page |
| `media` | The players, and links to where it was posted | It can only be read |
| `speaker` | On the page and in lists | Nobody is named |
| `passage` | Shown at the top. The sermon is listed under its book | It's listed under none |
| `topical` | Keeps the sermon from being listed under one book | It counts as preached from its passage |
| `summary` | Under the player, and when the link is shared | `description` is used, the church's own words |
| `topics`, `sections` | Labels, the pages by topic, and links into the sermon | Nothing |
| `transcript` | All of the sermon's, with times, and Scripture that was read aloud marked | Nothing to read or search |
| `sermon_bounds` of the copy that the transcript was made from | Only the sermon is on the page. What was said before and after it isn't | It's always there. If nothing is cut, it's the whole recording |
| `title_card` | In lists. When the link is shared, it's only used if ChurchKit has the file itself | The website's own picture |
| `note` | A line under the transcript | Nothing |

**A church can add sections of its own** to each sermon's page with the setting [`blocks`](made-files.md#a-section-on-each-sermons-page), like a link to the handout. It says which field to show, under what heading, and after which part of the page. The words are always shown as plain text.

**Which Bible is shown** is the setting [`bible`](made-files.md#the-bible-on-the-website). If nobody has said which one, the agent asks. The setting also says which translations are compared with the transcript, to notice Scripture that was read aloud, and where a link to another translation goes.

### What a page plays

At most one with sound and one with video. The sound has to be a file with its own address, like the one from a podcast's feed. The video has to be on YouTube. The pages of Spotify and Facebook can't be played on another website, so they're only links. If there are two copies, the one of only the sermon comes before the one of the whole service. A copy that only the church can see, by its [`seen_by`](records.md#sermon), is neither played nor linked.

## When it's published

- **In a sermon's flow,** the step with `publish-website` does it.
- **When something changes that a page on it shows,** or someone hides a sermon, it goes into the outbox right away, whether a flow is running or not. Changes that come close together go out as one. A sermon that has no page yet doesn't get one that way.
- **When the church's look changes,** nothing goes online by itself. [A flow for the church](flows.md#other-flows) does it, and someone looks at it first. They say yes to the design, and from then on, GitHub goes by that.

## Before it's published

The website isn't put online if:

- it has no sermons, or fewer than half as many as the one that's up, and at least three fewer. It's held, and [an admin is asked](approvals.md#when-something-looks-off) whether that's right. If they say no, that's [a no to this version](approvals.md#where-a-no-is-kept), and not to the sermon that was to go online with it. Say half of the sermons were missing because a folder wasn't there. When it's back, the website is made again with all of them, and that sermon is on it. The very first time, a website with no sermons is fine: it says that they'll be here soon,
- what's in the website's repository isn't a website that ChurchKit made. It could be the church's own files, saved there by mistake, and the only copy,
- the repository is the church's own private one,
- it was made without its search, with `quick`, for a look on this computer.

With GitHub, its own run holds a website that has far fewer sermons. How ChurchKit hears that and asks [isn't settled](open-questions.md#website-who).

For the last three, nobody is asked whether it should go out anyway. It's refused, and the admins hear [what to put right](lists.md#trouble).

If one sermon's file can't be read, the website is made with that sermon's last version that could be, and the admin hears which file it is.

**It's up when the website says so.** ChurchKit reads `made.json` there and compares it. "It was sent" isn't enough.

## Its address

The church says it at setup. Without an address of its own, it's `https://OWNER.github.io/sermons`. For one like `sermons.example.org`, it takes one line at whoever the church has its address from: `CNAME` to `OWNER.github.io`. It can take an hour until `https` works there. A church should choose that before it shares the first link.

## Inside the church's own website

A church whose main website is built by a program can have the sermon pages in it, with its own header and colors. ChurchKit then makes the pages a second time, without a frame. [The pages without a frame](website-form.md) says exactly what's in them.

After each new version, the main website has to be built again. That's what the tool `rebuild-website` is for. It waits for the step that publishes. It's `there` when the main website serves the same `made.json`. If it doesn't after an hour, the admin hears, and first of all if a sermon that was taken down is still on it.

It goes in three stages, and each one can be taken back: only the sermon website, both, and then every old page sends people to the new one.
