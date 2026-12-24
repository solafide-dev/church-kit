# The data it reads

The Sermon Indexer makes the website from the sermons in the church's [ChurchKit](../../../README.md): one small file for
each in `data/sermons/`, with its transcript and picture beside it. This page says what it does with each part, for someone
who decides what is worth making, or who feeds the website from a system of their own.

## Which sermons are on the website

A sermon has a page once it may be shown, and has a **title**, a **date**, and **something to play** or a **transcript** to
read.

**It may be shown** (`public` in its file) when somebody has said yes at the pause in its flow, or when its flow has no
pause. A person can say it too: `uv run kit set SERMON public false` keeps one off, and `true` puts it there.

So a sermon brought in from a podcast by a flow with no pause has a page at once, with its player, and gains its transcript
and summary when those are made. One that has been transcribed and is posted nowhere has a page to be read. It is in the
lists, the search, the topics and the Scripture pages like any other, and gains a player when it is posted. A church that
wants only sermons that can be played sets `readable = false` in `config/make-website.toml`.

`uv run kit show SERMON` says whether a sermon is on the website, why not when it is not, and since when its page is live.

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

Every build writes `latest.json` at the top of the site, for the church's main website
or anything else to read:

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

ChurchKit's tools make it. The shortest way is the flow `website`, which reads a podcast's feed or a YouTube playlist the
church already posts to ([Add it beside what your church already does](beside-what-you-have.md)). A church that has ChurchKit
do more of its week gets the same data as it goes.

A church with a system of its own can write the files itself. They are plain JSON, described in full in
[the data format](../../../docs/data-format.md), and `uv run kit check` checks every one. The least a sermon needs:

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

A sermon that nobody has approved, or that a person has said is not to be shown; a copy of the recording the church keeps to
itself; and the text of a copyrighted Bible translation. Orders of service, songs, notes and what has happened to a sermon are
not on the website.
