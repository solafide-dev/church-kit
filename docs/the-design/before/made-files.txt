<!-- Made by spec/make.py. Change what it's made from in spec/, and not this page. -->

# Smaller files, field by field

What some tools take or make that's too long for a table of settings: the blocks of a bulletin, two settings of the website, two files on the website, and what was heard in a clip.

A field with a star has to be there. Where a field is open, it links to the question.

## A block of the bulletin

One thing that's printed on the bulletin. They're printed in the order they're listed.

> **Carried over.** This is how it is today, apart from what's named as new. We haven't gone over it for The Design yet. Open: [What's still missing about services, songs, bulletins and slides?](open-questions.md#services)

**Where it is:** in the setting `blocks` of `make-bulletin`. **Who writes it:** The church. **Its schema:** `spec/schemas/bulletin-block.schema.json`

```yaml
block: text
title: This week
page: new
text:
  file: news.md
```

| Field | What it's for | What you can write | If left out |
| --- | --- | --- | --- |
| `block` * | Which one. | `cover`, `order`, `text`, `serving`, `notes`, `field`, `records`, or `own.` and the name of one of the church's own |  |
| `title` | The heading over it. | Text |  |
| `page` | Where it goes. `new` begins a page with it. `back` puts it on the last page of all. `side` puts it in a panel down the side. Without it, it follows what's before it. | One of `new`, `back`, `side` |  |
| `columns` | How many columns its page has. Without it, it's what the look says. | A whole number from 1 to 4 |  |
| `across` | On a page with columns, whether it goes across all of them, at the top. | `true` or `false` | `false` |
| `box` | Whether it's in a tinted box. | `true` or `false` | `false` |
| `cover` | Only for `cover`. | [Fields of its own](#a-block-of-the-bulletin-cover) |  |
| `order` | Only for `order`. | [Fields of its own](#a-block-of-the-bulletin-order) |  |
| `text` | Only for `text`. | [Fields of its own](#a-block-of-the-bulletin-text) |  |
| `notes` | Only for `notes`. | [Fields of its own](#a-block-of-the-bulletin-notes) |  |
| `field` | Only for `field`. | [Fields of its own](#a-block-of-the-bulletin-field) |  |
| `records` | Only for `records`. | [Fields of its own](#a-block-of-the-bulletin-records) |  |
| `own` | Only for one of the church's own blocks: whatever that one takes. It gets this, and the service. | Its settings, by name |  |

<a id="a-block-of-the-bulletin-cover"></a>

### A block of the bulletin: `cover`

Only for `cover`.

| Field | What it's for | What you can write | If left out |
| --- | --- | --- | --- |
| `size` | `head`: at the top of the first page. `page`: a page of its own. | One of `head`, `page` | `head` |
| `logo` | Whether the church's logo is on it. | `true` or `false` | `true` |
| `picture` | A picture for it: a file in `resources/churchkit/`. | Text |  |
| `picture_place` | Where the picture is: under the words, across the whole page, or in the upper half. | One of `under`, `across`, `top` | `under` |
| `text` | Words of the church's own under the rest. | Text |  |
| `qr` | An address to print as a code to scan. | Text |  |

<a id="a-block-of-the-bulletin-order"></a>

### A block of the bulletin: `order`

Only for `order`.

| Field | What it's for | What you can write | If left out |
| --- | --- | --- | --- |
| `songs` | How songs are printed in this block, if not like the tool's setting `songs`. | One of `title`, `number`, `first-line`, `words` |  |
| `readings` | The same for readings. | One of `reference`, `words` |  |
| `before` | The heading over the lines that come before the service. | Text | `Before the service` |
| `after` | The heading over the lines that come after it. | Text | `After the service` |
| `outside` | Whether what comes before and after the service is printed. | `true` or `false` | `true` |

<a id="a-block-of-the-bulletin-text"></a>

### A block of the bulletin: `text`

Only for `text`.

| Field | What it's for | What you can write | If left out |
| --- | --- | --- | --- |
| `text` | The words. An empty line begins a paragraph, `**two stars**` are bold, `*one*` is italic, `- ` begins an item of a list, and `# ` a small heading. | Text |  |
| `file` | The words, in a file in `resources/churchkit/`, like `news.md`. A change to the file takes no yes. | Text |  |
| `picture` | A picture under the words: a file in `resources/churchkit/`. | Text |  |
| `picture_width` | How wide the picture is, from 0.1 to 1. | A number from 0.1 to 1 | `0.7` |
| `qr` | An address to print as a code to scan. | Text |  |
| `qr_words` | What's next to the code, like "Scan to give". | Text |  |

<a id="a-block-of-the-bulletin-notes"></a>

### A block of the bulletin: `notes`

Only for `notes`.

| Field | What it's for | What you can write | If left out |
| --- | --- | --- | --- |
| `sermon` | Whether the sermon's title, passage and preacher are over the lines. | `true` or `false` | `true` |
| `lines` | How many lines. Without it, as many as the page has room for. | A whole number, 1 or more |  |

<a id="a-block-of-the-bulletin-field"></a>

### A block of the bulletin: `field`

Only for `field`.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `field` | Which field it shows, of the service or of its sermon, like `service.theme` or `sermon.own.handout`. | The kind of record, a dot and the field, like `sermon.passage` |
| `label` | For a list: what's on the left of each line, with its fields in braces, like `{does}`. | Text |
| `detail` | What's next to that, like `{names}`. | Text |

<a id="a-block-of-the-bulletin-records"></a>

### A block of the bulletin: `records`

Only for `records`.

| Field | What it's for | What you can write | If left out |
| --- | --- | --- | --- |
| `kind` | Which kind of record it lists, like `event`. | Text |  |
| `label` | What's on the left of each, with its fields in braces, like `{title}`. | Text |  |
| `detail` | What's next to that, like `{date}, {where}`. | Text |  |
| `words` | What's printed under it, like `{description}`. | Text |  |
| `by` | Which field they're in order by. | Text | `date` |
| `days` | How many days from the service's day are looked at. 7 is the week after, and -7 the week before. Without it, all of them. | A whole number |  |
| `many` | How many are printed at most. | A whole number, 1 or more |  |

## A section on each sermon's page

A section of the church's own on the website. A sermon that doesn't have the field has no such section.

> **Carried over.** This is how it is today, apart from what's named as new. We haven't gone over it for The Design yet.

**Where it is:** in the setting `blocks` of `make-website`. **Who writes it:** The church. **Its schema:** `spec/schemas/website-block.schema.json`

```yaml
title: About this sermon
field: sermon.description
after: summary
```

| Field | What it's for | What you can write | If left out |
| --- | --- | --- | --- |
| `title` * | The heading. | Text, up to 120 characters |  |
| `field` * | Which field it shows. Text, a list, a link or a list of links, and always as plain text. | The kind of record, a dot and the field, like `sermon.passage` |  |
| `after` | Which part of the page it comes after. | `player`: The player<br>`scripture`: The passage<br>`summary`: The summary<br>`transcript`: The transcript | `summary` |

## The Bible on the website

Which Bible is shown there, and which ones are used to notice Scripture that's read aloud.

> **Carried over.** This is how it is today, apart from what's named as new. We haven't gone over it for The Design yet.

**Where it is:** in the setting `bible` of `make-website`. **Who writes it:** The church. **Its schema:** `spec/schemas/website-bible.schema.json`

```yaml
display: bsb
match:
  - bsb
  - kjv
  - asv
link:
  label: Read it in the ESV
  url: https://www.esv.org/{ref}
```

| Field | What it's for | What you can write | If left out |
| --- | --- | --- | --- |
| `display` | Which translation is shown. `bsb`, `kjv` and `asv` come with ChurchKit. Any other one is a file that the church has the right to publish. It's never the ESV. | Text, up to 40 characters | `bsb` |
| `display_name` | Its name. | Text, up to 120 characters | `Berean Standard Bible` |
| `display_abbreviation` | Its short name. | Text, up to 20 characters | `BSB` |
| `display_url` | Where it's from. | An address that starts with `https://` | `https://berean.bible` |
| `display_license` | Its license. | Text, up to 200 characters | `public domain` |
| `match` | Translations that are compared with the transcript. They aren't shown. | A list. Each one: one of `bsb`, `kjv`, `asv` | `["bsb", "kjv", "asv"]` |
| `link` | A link to read the passage somewhere else, for a church that reads another translation. Never to YouVersion or bible.com. | [Fields of its own](#the-bible-on-the-website-link) |  |

<a id="the-bible-on-the-website-link"></a>

### The Bible on the website: `link`

A link to read the passage somewhere else, for a church that reads another translation. Never to YouVersion or bible.com.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `label` | What the link says. | Text, up to 80 characters |
| `url` | The address, with `{ref}` where the passage goes, like `John+3:16`. | Text, up to 300 characters |
| `note` | A line next to it. | Text, up to 200 characters |

## The newest sermon

One card for the church's main website: the newest sermon that's on the sermon website. Another program reads this, so its fields only change together with a version.

> **Carried over.** This is how it is today, apart from what's named as new. We haven't gone over it for The Design yet.

**Where it is:** on the website, `latest.json`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/website-latest.schema.json`

```json
{
  "id": "6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6",
  "title": "The Good Shepherd",
  "speaker": "John Carter",
  "passage": "John 10:1-18",
  "date": "March 8, 2026",
  "minutes": 40,
  "summary": "John shows how Jesus knows, leads and lays down his life for his sheep.",
  "topics": ["Who Jesus Is"],
  "url": "https://sermons.example.org/sermon/2026-03-08-the-good-shepherd/",
  "plays": "video",
  "action": "Watch",
  "count": 212
}
```

| Field | What it's for | What you can write |
| --- | --- | --- |
| `id` * | The sermon's id. | Small letters, digits and hyphens, like `main-channel` |
| `title` * | The title. | Text, up to 200 characters |
| `speaker` | Who preached, or nothing. | Text, up to 120 characters |
| `passage` | The passage, or nothing. | Text, up to 200 characters |
| `date` * | The day, written out, like `March 8, 2026`. | Text, up to 40 characters |
| `minutes` | How long it is, in minutes. | A whole number, 0 or more |
| `summary` | The summary, or nothing. | Text, up to 5,000 characters |
| `topics` | Its topics. | A list. Each one: text, up to 80 characters |
| `url` * | Its page. | An address that starts with `https://` |
| `plays` * | What can be played there. | One of `video`, `audio`, an empty text |
| `action` * | The word for a button. | One of `Watch`, `Listen`, `Read` |
| `count` * | How many sermons the website has. | A whole number, 0 or more |

## What the website was made from

How ChurchKit knows which version of each page is up. It's written last, so a website that broke off doesn't have it.

> **Carried over.** This is how it is today, apart from what's named as new. We haven't gone over it for The Design yet.

**Where it is:** on the website, `made.json`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/website-made.schema.json`

```json
{
  "churchkit": "0.12.0",
  "at": "2026-03-08T22:41:00Z",
  "of": "https://sermons.example.org",
  "sermons": {
    "6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6": {"as": "b7f0c2", "since": "2026-03-08T22:44:10Z"}
  }
}
```

| Field | What it's for | What you can write |
| --- | --- | --- |
| `churchkit` * | The version of ChurchKit that made it. | Text, up to 20 characters |
| `at` * | When it was made. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `of` * | The address it was made for. | An address that starts with `https://` |
| `inside` | A few letters that change whenever anything in [the pages without a frame](website-form.md) does. | Text, up to 20 characters |
| `sermons` * | Every sermon that's on it. | A table: the sermon's id, with [fields of its own](#what-the-website-was-made-from-sermons) |

<a id="what-the-website-was-made-from-sermons"></a>

### What the website was made from: `sermons`

One sermon.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `as` * | A mark of everything that its page shows. | Text, up to 80 characters |
| `since` | Since when the page has been there like that. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |

## What was heard in a clip

What a transcriber hears when it listens to a clip by itself. One tool writes it, and another one reads it.

> **Carried over.** This is how it is today, apart from what's named as new. We haven't gone over it for The Design yet.

**Where it is:** `work/clip/<id>/heard.json`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/heard.schema.json`

```json
{
  "words": [[0.15, 0.42, "The"], [0.42, 0.9, "shepherd"]],
  "quiet": [[0, 0.15]],
  "differ": [],
  "transcript": "The shepherd",
  "stretch": [1412, 1455.5]
}
```

| Field | What it's for | What you can write |
| --- | --- | --- |
| `words` * | Each word. | A list. Each word is `[start, end, "word"]`, in seconds from the start of the clip |
| `quiet` * | Each silence. | A list. Each one is `[start, end]` |
| `differ` * | Each place where it isn't what the transcript says. | A list. [Each line has fields of its own](#what-was-heard-in-a-clip-differ) |
| `transcript` * | What the transcript says for the whole clip. | Text, up to 20,000 characters |
| `stretch` * | Which part of the sermon was listened to. | `[start, end]`, in seconds of the sermon's transcript |

<a id="what-was-heard-in-a-clip-differ"></a>

### What was heard in a clip: `differ`

One place.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `at` * | Where. | A number of seconds, like `591.4` |
| `heard` * | What was heard. | Text, up to 500 characters |
| `transcript` * | What the transcript says. | Text, up to 500 characters |
