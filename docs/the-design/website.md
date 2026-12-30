# The website

ChurchKit makes a website of the church's sermons. People can play them, read along, search every word that was preached, look up a passage, and browse by topic.

> **Carried over.** This is how it is today, with the names of this design. We haven't gone over it for The Design yet.

## One website, made from everything

The website is one thing. It's made whole each time, from every sermon that may be on it. It isn't made page by page. Two tools do that:

- **`churchkit.make-website`** makes it on this computer. Nothing is online yet.
- **`publish-website`** makes it if something changed, and puts it online in place of the old one.

```mermaid
flowchart TD
  step["A step with <b>publish-website</b><br>in Sunday's flow"]
  mark["This sermon may be shown"]
  make["The website is made<br>from every sermon that may be shown"]
  guard{"Is it safe<br>to publish?"}
  send["It's put online"]
  look["ChurchKit asks the website<br>which version is up"]
  stop["It isn't published,<br>and the admin hears why"]

  step --> mark
  mark --> make
  make --> guard
  guard -->|yes| send
  send --> look
  guard -->|no| stop
```

> **Open:** [Who publishes the website: the church's computer, or GitHub?](open-questions.md#website-who)

## Which sermons are on it

A sermon has a page when all of these are true:

1. **`sermon.public` is true.** The step that publishes it sets that. A person can set it too, and theirs stays.
2. **It has a title and a date.**
3. **There's something to play, or a transcript to read.**

- **To take one down,** someone says so: `churchkit set sermon/2026-03-08-the-good-shepherd public false`. The page is gone after the next time it's published. Nothing is deleted. What was posted elsewhere stays, and ChurchKit says where.
- **Once a sermon has a page, it keeps it,** so that links go on working, even if a new summary is waiting for a yes. The page shows the last version that was approved.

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
| `latest.json` | The newest sermons, for the church's main website |
| `made.json` | What the website was made from. That's how ChurchKit knows which version is up |

**The address of a sermon never changes.** Its last part is `sermon.page`.

### What each field does there

| Field | On the page | If it's missing |
| --- | --- | --- |
| `title`, `date` | The heading, and its place in every list | No page |
| `media` | The players, and links to where it was posted | It can only be read |
| `speaker` | On the page and in lists | Nobody is named |
| `passage` | Shown at the top. The sermon is listed under its book | It's listed under none |
| `summary` | Under the player, and when the link is shared | `description` is used, the church's own words |
| `topics`, `sections` | Labels, the pages by topic, and links into the sermon | Nothing |
| `transcript` | All of it, with times, and Scripture that was read aloud marked | Nothing to read or search |
| `sermon_bounds` | The rest of the service is folded away, and isn't searched | The whole recording counts as the sermon |
| `picture` | In lists, and when the link is shared | The website's own picture |
| `note` | A line under the transcript | Nothing |

When one of these changes, the page is out of date, and the website is made again.

**A church can add sections of its own** to each sermon's page with the setting `blocks`, like questions for small groups. It says which field to show, under what heading, and after which part of the page.

### What a page plays

At most one with sound and one with video. The sound has to be a file with its own address, like the one from a podcast's feed. The video has to be on YouTube. The pages of Spotify and Facebook can't be played on another website, so they're only links. If there are two copies, the one of only the sermon comes before the one of the whole service.

## Before it's published

The website isn't put online if:

- it has no sermons, or fewer than half as many as the one that's up, and at least three fewer. Someone can say that it's on purpose, with `fewer`,
- what's in the website's repository isn't a website that ChurchKit made. It could be the church's own files, saved there by mistake, and the only copy,
- the repository is the church's own private one,
- it was made without its search, for a quick look.

**It's up when the website says so.** ChurchKit reads `made.json` there and compares it. "It was sent" isn't enough.

## Its address

Without a choice, it's `https://OWNER.github.io/sermons`. A church can use its own, like `sermons.example.org`. It should choose that before it shares the first link.

## Inside the church's own website

A church whose main website is built by a program can have the sermon pages in it, with its own header and colors. ChurchKit then makes the pages a second time, without a frame. [The pages without a frame](website-form.md) says exactly what's in them.

After each new version, the main website has to be built again. That's what the tool `rebuild-website` is for.

It goes in three stages, and each one can be taken back: only the sermon website, both, and then every old page sends people to the new one.

> **Open:** [What's still missing about the website?](open-questions.md#website)
