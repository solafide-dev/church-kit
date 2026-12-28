# The data it reads

The Sermon Indexer builds your website from the sermons in [ChurchKit](../../../README.md). Each sermon has a small file
in `data/sermons/`, plus its transcript and artwork. This page explains what the website does with each piece. It helps if you're
deciding what's worth adding, or if you want to use the website with a system of your own.

## Which sermons are on the website

A sermon gets a page when it's approved and it has a **title**, a **date**, and either **something to play** or a **transcript** to
read.

**It's approved** (`public` in its file) when someone says yes at the pause in its flow, or right away if the flow doesn't have
a pause. You can also decide yourself: `uv run kit set SERMON public false` keeps a sermon off the website, and `true` puts it on.

If you import your podcast with a flow that has no pause, each sermon gets a page and a player right away. The transcript
and summary show up when they're ready. If a sermon has a transcript but isn't posted anywhere, people can still read it and find it in the
search. It gets a player once you post it. If you only
want sermons that people can play, set `readable = false` in `config/make-website.toml`.

`uv run kit show SERMON` tells you whether a sermon is on the website, why it isn't, or how long its page has been live.

## What each piece adds

| Piece of sermon data | What the website does with it |
| --- | --- |
| Title, date | Required. The page's heading and address, and where the sermon falls in every list. |
| Where the recording exists (`media`) | The players, and the links to open the sermon where it was posted ([Listening and watching](players.md)). A copy with `play: false` is left out. |
| Speaker | Shown on the page and in lists. The Speakers page, once more than one person has preached. |
| Passage | Shown in full at the top of the page. Puts the sermon under its book in the Scripture index. |
| Topical | Marks a sermon that draws on several passages, so that it is not filed under a single book. |
| Summary | The paragraph under the player, and the description shown when the page's link is shared. |
| Description | The words the church posted with the recording. Shown in the summary's place until the sermon has one. |
| Topics | The labels on the page, and the Topics pages. |
| Sections | The parts of a sermon that teach on a topic, with their times. A topic's page links to each part. |
| Transcript | The full text, with a time on every sentence to play from; search across every word; every Scripture reference mentioned, and Scripture read aloud ([Scripture on the site](scripture.md)); **Save transcript as PDF**. |
| Picture | The card for the sermon in lists, and the picture shown when its link is shared. |
| Where the sermon is in its recording (`sermon_bounds`) | For a recording of a whole service: the rest of the transcript is folded away, and a sentence plays the right moment. |
| Note | A line under the transcript, such as "The recording ends early." |
| Anything else, pieces of the church's own too | Shown when a [section of your own](sections.md) names it. |

[Every setting](settings.md#the-sermon-data-it-reads) lists the same pieces by the names they have in the data. The church's
list of topics, `data/topics.json`, gives the Topics page its groups and each topic its description.

## `latest.json`

Each time the website is built, it includes a small file called `latest.json` about your newest sermon. Your main website
can read it:

| Key | What it holds |
| --- | --- |
| `id` | The newest sermon's id. |
| `title`, `speaker`, `passage` | Its details. |
| `date` | Its date, written out: "March 8, 2026". |
| `minutes` | Its length, when that is known. |
| `summary`, `topics` | Its summary and topics. Until a summary has been written, the words the church posted with the recording stand in for it. |
| `url` | The address of its page. |
| `plays` | What its page plays: `"video"`, `"audio"`, or `""` when it has nothing to play yet and is only there to read. |
| `action` | The word for a button to it: "Watch", "Listen", or "Read" when there is nothing to play. A card that says "Listen now" over a sermon with nothing to play sends people to a page with no sound; use this instead. |
| `count` | How many sermons are on the site. |

## Where the data comes from

ChurchKit collects it. The easiest way is the flow `website`, which reads your podcast or YouTube playlist
([Add it beside what your church already does](beside-what-you-have.md)). If ChurchKit posts your sermons, you already have everything the website needs.

If you have your own system, it can write the files itself. They're plain JSON, described in
[the data format](../../../docs/data-format.md), and `uv run kit check` checks each one. This is the least a sermon needs:

```json
{
  "id": "2026-03-08-the-good-shepherd",
  "type": "sermon",
  "title": "The Good Shepherd",
  "date": "2026-03-08",
  "public": true,
  "media": [
    {"id": "podcast", "at": "podcast", "kind": "audio", "url": "https://example.org/41", "file_url": "https://example.org/41.mp3"}
  ]
}
```

## What is not shown

The website never shows a sermon that isn't approved, a recording you've kept private, or the text of a copyrighted Bible
translation. It doesn't show your orders of service, songs, notes, or a sermon's history either.
