# Songs, services and what is made of them

How an order of service is kept, where the words of its songs and readings come from, and what is made again when one changes.

```mermaid
flowchart TD
  O[order of service] --> S[its songs are found]
  L[library of songs] --> S
  S --> P[passages get their words]
  P --> B[bulletin]
  P --> D[slides]
  B --> Y[a person says yes]
  D --> Y
```

## A service

A service is a date, a name and `lines`. A line needs only a label. It comes from a planning system, from a saved order, or from the agent, who writes it down from what a person sent.

<!-- church: data -->

```console
$ churchkit start service --date 2027-01-10
service-from-saved-order: 1 new, 0 updated
  service/2027-01-10-morning-worship
$ churchkit go service/2027-01-10
service/2027-01-10-morning-worship: Find the songs in the library
  songs: Morning Field: morning-field
  songs: The Harbor Lamp: the-harbor-lamp
  songs: songs from the library: saved
service/2027-01-10-morning-worship: Add the words of the passages
  passages: found: Psalm 23:1-3
  passages: words of the passages: saved

ran 2 steps
waiting:
  service/2027-01-10-morning-worship  approve: a person (`churchkit next service/2027-01-10-morning-worship` says what to ask them)
$ churchkit show service/2027-01-10 | head -8
service/2027-01-10-morning-worship: Morning worship
  date          2027-01-10   [tool, service-from-saved-order, kit 0.12.0]
  name          Morning worship   [tool, service-from-saved-order, kit 0.12.0]
  time          10:00   [tool, service-from-saved-order, kit 0.12.0]
  lines         [{"label": "Welcome", "led_by": "Sam Reed"}, {"label": "Opening song", "kind": "song", "title": "Morning Field"}, {"label": "Scripture reading", "kind": "scripture", "passage": "Psalm 23:1-3"}, {"label": "Sermon", "kind": "sermon"}, {"label": "Closing song", "kind": "song", "title": "The Harbor Lamp"}]   [tool, service-from-saved-order, kit 0.12.0]
  passage_words {"Psalm 23:1-3": {"version": "BSB", "words": [{"verse": "1", "text": "A Psalm of David. The LORD is my shepherd; I shall not want."}, {"verse": "2", "text": "He makes me lie down in green pastures; He leads me beside quiet waters."}, {"verse": "3", "text": "He restores my soul; He guides me in the paths of righteousness for the sake of His name."}]}}   [tool, words-for-service, kit 0.12.0]
  songs         {"Morning Field": {"song": "morning-field"}, "The Harbor Lamp": {"song": "the-harbor-lamp"}}   [tool, songs-from-library, kit 0.12.0]
  ready   approve: a pause for a person. Is this the order for the day?
```

The words are not put into the lines. They stand beside them (`songs`, `passage_words`), so the order stays as the church wrote it. `services.whole` puts them together when something is made.

## A song

A song holds its words once, in parts, and each way it is sung as an order of those parts. A service points to it by id.

- **Read again**, it is known by where it came from and its id there (`library.take_in`), never by title alone. What changed there is taken; what a person changed here stays, and the difference is said.
- **For a service** it is found by title (`library.find_for`). With two of one title nobody is guessed at:

```console
$ sed -i 's/"title": "Morning Field"/"title": "The Harbor Lamp"/' data/songs/morning-field.json
$ churchkit go service/2027-01-10

ran 0 steps
waiting:
  service/2027-01-10-morning-worship  approve: a person. The songs from the library changed since the question was put, so it must be asked afresh, about what is there now. A yes to the old one does not count. (`churchkit next service/2027-01-10-morning-worship` says what to ask them)
$ churchkit start service --date 2027-01-17
service-from-saved-order: 1 new, 0 updated
  service/2027-01-17-morning-worship
$ churchkit go service/2027-01-17
service/2027-01-17-morning-worship: Find the songs in the library
  songs: The song 'Morning Field' is not in the library, so only what the order says of it is used. To add it, read it in (churchkit start songs), or say which song it is, if it has another title there: churchkit songs --for service/2027-01-17-morning-worship "Morning Field" ID
  songs: The library has 3 songs called 'The Harbor Lamp': harbor-lamp, morning-field, the-harbor-lamp. Ask which is sung, then: churchkit songs --for service/2027-01-17-morning-worship "The Harbor Lamp" ID
  songs: songs from the library: not found
service/2027-01-17-morning-worship: Add the words of the passages
  passages: found: Psalm 23:1-3
  passages: words of the passages: saved

ran 2 steps
waiting:
  service/2027-01-17-morning-worship  approve: a person (`churchkit next service/2027-01-17-morning-worship` says what to ask them)
```

(A second song was given the same title, in its file. For the service that had it already, that is a change to one of its songs, and the question is put afresh. Of the new service nothing is guessed.) The step is done all the same, and the question is said at the next pause.

- **What was sung** is written into the service the day after (`keep-what-was-sung`), if the flow has that step.

## The words of a passage

They come from a free translation in the kit (`bible.passage_words`), with no network. The words of the ESV are refused on a line (`services.problems`), by the name of the version alone: the text itself is not recognized.

```console
$ churchkit set service/2027-01-10 lines '[{"label": "Reading", "passage": "John 1:1", "version": "ESV", "words": [{"text": "x"}]}]'
line 1 (Reading): holds the words of the ESV, which its publisher does not allow. Take the words out and keep the passage: the tool words-for-service finds it in a free translation.
[exit 1]
```

## What is made again

The bulletin and the slides show the lines and the words of the songs. When one of these changes, also in the song's own record, they are out of date, are made again and asked about again (`flows.changed`, `runner.take_up_changed`), until the service's day is over (`flows.day_is_over`). A yes at a pause goes by the same:

<!-- hidden: churchkit next service/2027-01-10 -->

```console
$ churchkit pass service/2027-01-10 approve --by "the pastor"
service/2027-01-10-morning-worship approve: passed
$ churchkit set service/2027-01-10 time 11:00
service/2027-01-10-morning-worship: time set
  to be asked again, since what was approved has changed: approve. The yes that was given does not count for it.
$ churchkit set song/the-harbor-lamp copyright "Public domain, 1890"
song/the-harbor-lamp: copyright set
$ churchkit next service/2027-01-10
service/2027-01-10-morning-worship  (flow: service)
  ready   approve: a pause for a person. Is this the order for the day?
            It was passed before, and the songs from the library and time changed since. That yes does not count: ask again.
            when it has happened: churchkit pass service/2027-01-10-morning-worship approve --by WHO
  later   sung: Keep what was sung (code), after approve
```

What was printed or loaded on a computer at church is not changed by it, and nothing says that to whoever has it.

## Whose words they are

A song without a copyright line, and songs shown with no licence number set, are said to the person who approves (`services.rights`). Nothing is stopped by it.

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| A song is never joined with another or chosen among several of one title by the kit. A yes does not hold for a service that changed. | To ask which song is meant; to write no song's words from memory. | Whether the words are right, or may be shown. Whether the version named on a line is the one its words are from. |

Belongs with: [songs](commands/songs.md), [save-order](commands/save-order.md), [Cards and designs](designs.md).
