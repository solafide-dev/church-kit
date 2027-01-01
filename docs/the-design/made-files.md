<!-- Made by spec/make.py. Change what it's made from in spec/, and not this page. -->

# Smaller files, field by field

What some tools take or make that's too long for a table of settings: the blocks of a bulletin, two settings of the website, the files on the website that other programs read, and what was heard in a clip.

A field with a star has to be there. Where a field is open, it links to the question.

## A block of the bulletin

One thing that's printed on the bulletin. They're printed in the order they're listed.

> **In development.** This isn't the core. It's gone over when its turn comes, and until then, it says what this is for. It comes from how it is today, and what a decision has changed is in it already. Open: [What's still missing about services, songs, bulletins and slides?](open-questions.md#services)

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
| `own` | Only for one of the church's own blocks: what that one takes. A schema next to the block says what can be written here. It gets this, and the service. | Its settings, by name |  |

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
| `songs` | How songs are printed in this block, if not like the tool's setting `songs`. | One of `title`, `first-line`, `words` |  |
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

> **In development.** This isn't the core. It's gone over when its turn comes, and until then, it says what this is for. It comes from how it is today, and what a decision has changed is in it already.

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

> **In development.** This isn't the core. It's gone over when its turn comes, and until then, it says what this is for. It comes from how it is today, and what a decision has changed is in it already.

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
| `display` | Which translation is shown. `bsb`, `kjv` and `asv` come with ChurchKit. Any other one is a file that the church has the right to publish. Without it, the agent asks which one. | Text, up to 40 characters |  |
| `display_name` | Its name. For the three that come with ChurchKit, this and the next three are known. | Text, up to 120 characters |  |
| `display_abbreviation` | Its short name. | Text, up to 20 characters |  |
| `display_url` | Where it's from. | An address that starts with `https://` |  |
| `display_license` | Its license. | Text, up to 200 characters |  |
| `match` | Translations that are compared with the transcript. They aren't shown. | A list. Each one: one of `bsb`, `kjv`, `asv` | `["bsb", "kjv", "asv"]` |
| `link` | A link to read the passage somewhere else, for a church that reads another translation. | [Fields of its own](#the-bible-on-the-website-link) |  |

<a id="the-bible-on-the-website-link"></a>

### The Bible on the website: `link`

A link to read the passage somewhere else, for a church that reads another translation.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `label` | What the link says. | Text, up to 80 characters |
| `url` | The address, with `{ref}` where the passage goes, like `John+3:16`. | Text, up to 300 characters |
| `note` | A line next to it. | Text, up to 200 characters |

## The newest sermon

One card for the church's main website: the newest sermon that's on the sermon website. Another program reads this, so its fields only change together with a version.

> **In development.** This isn't the core. It's gone over when its turn comes, and until then, it says what this is for. It comes from how it is today, and what a decision has changed is in it already.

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

> **In development.** This isn't the core. It's gone over when its turn comes, and until then, it says what this is for. It comes from how it is today, and what a decision has changed is in it already.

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

## The pages without a frame: all of them

`site.json`, the facts about all of the sermon pages that go inside a church's main website. Another program reads it. [The pages without a frame](website-form.md) says what that program does with it.

> **In development.** This isn't the core. It's gone over when its turn comes, and until then, it says what this is for. It comes from how it is today, and what a decision has changed is in it already.

**Where it is:** `in the folder `inside/` of the website, `site.json``. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/website-site.schema.json`

```json
{
  "form": 1,
  "kit": "0.12.0",
  "url": "https://example.org/sermons",
  "base": "/sermons/",
  "title": "Sermons",
  "church": "Grace Church",
  "language": "en",
  "count": 212,
  "styles": ["/sermons/assets/ck-pages.css"],
  "sections": [{"kind": "all", "label": "All sermons", "href": "/sermons/all/"}],
  "listen": null,
  "must_show": [],
  "topics": [
    {
      "name": "Who Jesus Is",
      "group": "Knowing God",
      "about": "",
      "href": "/sermons/topics/who-jesus-is/",
      "sermons": 14,
      "sections": 9
    }
  ]
}
```

| Field | What it's for | What you can write |
| --- | --- | --- |
| `form` * | The number of this form. | `1` |
| `kit` * | The version of ChurchKit that made it. | Text, up to 20 characters |
| `url` * | The full address of the sermon pages. | An address that starts with `https://` |
| `base` * | Its path, with a slash at both ends. | Text, up to 300 characters |
| `title` * | The name of the sermon pages. | Text, up to 300 characters |
| `church` * | The church's name. | Text, up to 300 characters |
| `language` * | The language of ChurchKit's own words. | Text, up to 3 characters |
| `count` * | How many sermons there are. | A whole number, 0 or more |
| `styles` * | The stylesheets, as addresses. | A list. Each one: text, up to 300 characters |
| `sections` * | The ways around the sermons, in order. | A list. [Each line has fields of its own](#the-pages-without-a-frame-all-of-them-sections) |
| `listen` * | Where people follow the sermons, or `null`. | A table with `label` and `href`, or `null` |
| `must_show` * | The lines that have to be on the page. | A list. [Each line has fields of its own](#the-pages-without-a-frame-all-of-them-must-show) |
| `topics` * | Every topic that was preached on. | A list. [Each line has fields of its own](#the-pages-without-a-frame-all-of-them-topics) |

<a id="the-pages-without-a-frame-all-of-them-sections"></a>

### The pages without a frame: all of them: `sections`

One of them.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `kind` * | Which one. | Text, up to 40 characters |
| `label` * | What it says. | Text, up to 80 characters |
| `href` * | Its address on the website. | Text, up to 300 characters |

<a id="the-pages-without-a-frame-all-of-them-listen"></a>

### The pages without a frame: all of them: `listen`

Where people follow the sermons, or `null`.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `label` * | What it says. | Text, up to 80 characters |
| `href` * | The address. | An address that starts with `https://` |

<a id="the-pages-without-a-frame-all-of-them-must-show"></a>

### The pages without a frame: all of them: `must_show`

One of them.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `about` * | What it's about. | One of `bible`, `transcripts`, `credit` |
| `html` * | The line, as HTML. | Text, up to 2,000 characters |
| `text` * | The same line, as plain text. | Text, up to 2,000 characters |

<a id="the-pages-without-a-frame-all-of-them-topics"></a>

### The pages without a frame: all of them: `topics`

One of them.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `name` * | Its name. | Text, up to 80 characters |
| `group` * | Its group. | Text, up to 80 characters |
| `about` * | What it means. | Text, up to 300 characters |
| `href` * | Its address on the website. | Text, up to 300 characters |
| `sermons` * | How many sermons are about it. | A whole number, 0 or more |
| `sections` * | How many parts of other sermons are. | A whole number, 0 or more |

## The pages without a frame: each page

`pages.json`, a line for every page.

> **In development.** This isn't the core. It's gone over when its turn comes, and until then, it says what this is for. It comes from how it is today, and what a decision has changed is in it already.

**Where it is:** `in the folder `inside/` of the website, `pages.json``. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/website-pages.schema.json`

```json
[
  {
    "path": "sermon/2026-03-08-the-good-shepherd/",
    "href": "/sermons/sermon/2026-03-08-the-good-shepherd/",
    "canonical": "https://example.org/sermons/sermon/2026-03-08-the-good-shepherd/",
    "kind": "sermon",
    "section": "all",
    "sermon": "6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6",
    "title": "The Good Shepherd",
    "description": "John shows how Jesus knows, leads and lays down his life for his sheep.",
    "picture": "",
    "scripts": []
  }
]
```

| Field | What it's for | What you can write |
| --- | --- | --- |
| `path` * | Its folder in `pages/`. Empty for the first one. | Text, up to 300 characters |
| `href` * | Its address on the website. | Text, up to 300 characters |
| `canonical` * | The full address for search engines. | Text, up to 300 characters |
| `kind` * | What kind of page it is. | One of `search`, `all`, `sermon`, `topics`, `topic`, `scripture`, `book`, `speakers` |
| `section` | The `kind` of the section that it belongs to. | Text, up to 40 characters |
| `sermon` | For a sermon's page: its id. | Text, up to 130 characters |
| `title` * | The title, without the website's name. | Text, up to 300 characters |
| `description` * | For the head of the page. | Text, up to 1,000 characters |
| `picture` * | The Sermon Title Card, or an empty text if there's none. The key is called `picture` because programs outside ChurchKit read it under that name. | Text, up to 300 characters |
| `scripts` * | What makes the player or the search work. | A list. Each one: text, up to 300 characters |

## The pages without a frame: each sermon

`sermons.json`, a line for every sermon, the newest first.

> **In development.** This isn't the core. It's gone over when its turn comes, and until then, it says what this is for. It comes from how it is today, and what a decision has changed is in it already.

**Where it is:** `in the folder `inside/` of the website, `sermons.json``. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/website-sermons.schema.json`

```json
[
  {
    "id": "6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6",
    "href": "/sermons/sermon/2026-03-08-the-good-shepherd/",
    "title": "The Good Shepherd",
    "date": "2026-03-08",
    "date_text": "March 8, 2026",
    "speaker": "John Carter",
    "passage": "John 10:1-18",
    "passage_href": "/sermons/scripture/john/",
    "summary": "",
    "topics": ["Who Jesus Is"],
    "picture": "",
    "minutes": 40,
    "plays": "video",
    "action": "Watch",
    "players": [
      {
        "kind": "youtube",
        "url": "https://www.youtube.com/watch?v=abc123XYZ_0",
        "id": "abc123XYZ_0",
        "offset": 0,
        "label": "YouTube"
      }
    ]
  }
]
```

| Field | What it's for | What you can write |
| --- | --- | --- |
| `id` * | The sermon's id. | Small letters, digits and hyphens, like `main-channel` |
| `href` * | Its page. | Text, up to 300 characters |
| `title` * | The title. | Text, up to 300 characters |
| `date` * | The day. | A date, like `2026-03-08` |
| `date_text` * | The day, written out. | Text, up to 40 characters |
| `speaker` * | Who preached, or an empty text. | Text, up to 300 characters |
| `passage` * | The passage, or an empty text. | Text, up to 300 characters |
| `passage_href` * | Its place in the list of passages, or an empty text. | Text, up to 300 characters |
| `summary` * | The summary, or an empty text. | Text, up to 5,000 characters |
| `topics` * | Its topics. | A list. Each one: text, up to 80 characters |
| `picture` * | The Sermon Title Card, or an empty text if there's none. The key is called `picture` because programs outside ChurchKit read it under that name. | Text, up to 300 characters |
| `minutes` * | How long it is, or `null`. | A whole number, or `null` |
| `plays` * | What can be played there. | One of `video`, `audio`, an empty text |
| `action` * | The word for a button. | One of `Watch`, `Listen`, `Read` |
| `players` * | How it can be played, the church's first choice first. | A list. [Each line has fields of its own](#the-pages-without-a-frame-each-sermon-players) |

<a id="the-pages-without-a-frame-each-sermon-players"></a>

### The pages without a frame: each sermon: `players`

One of them.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `kind` * | With what. | One of `audio`, `youtube` |
| `url` * | The address. | Text, up to 300 characters |
| `id` * | YouTube's id, or an empty text. | Text, up to 40 characters |
| `offset` * | Seconds to add to the times. | A number |
| `label` * | What it says. | Text, up to 80 characters |

## What was heard in a clip

What a transcriber hears when it listens to a clip by itself. One tool writes it, and another one reads it.

> **In development.** This isn't the core. It's gone over when its turn comes, and until then, it says what this is for. It comes from how it is today, and what a decision has changed is in it already.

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
