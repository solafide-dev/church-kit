Work in a browser, signed in to the church's ChurchTrac account at
https://www.churchtrac.com. If you are asked to sign in, stop and tell a person. Do not
ask anyone to type a password or a sign-in code into the chat.

**You are only reading.** Four rules hold the whole time:

- **Never click a line of an outline to open it.** The box that opens has no Save, only
  Close, and closing it may save. Everything you need is on the page without opening one.
- **Never click Close in a song's box.** In the song library a song has to be opened to be
  read, and its box has no Save either, only Close, and closing it may save. Type nothing in
  it, and leave it by reloading the page. Do the same if any other box opens by accident.
- **Stay in Worship.** Do not open people, giving, messages or any other part.
- **Add, move, rename and delete nothing.** If something changed by accident, stop and
  tell a person at once, saying what.

What you read holds the names of people who serve. Hand it back as your answer, and
write none of it anywhere else: not in `agent/`, not in your notes.

## service-planning.read

1. Open **Worship**. It lists what is planned, by date.
2. Find the service. The list holds rotas as well (cleaning, nursery, hospitality), each
   with a date and a time. The names of this church's services there: $services. Where none
   is named, a service is an entry whose outline has songs or parts of worship in it. If
   two could be the one asked for, stop and ask a person which.
3. Read its **Worship Outline** from top to bottom, on the page, opening no line. Each
   line shows its name, and may show a song's key, who leads it, a time and a memo.
4. Note the service's own number in ChurchTrac (its `event_id`), if the page's address or
   code shows it. Hand it back as the `id` in `source`. It is how the kit knows the
   same service again after it is renamed or moved to another day. If you cannot see it,
   leave it out.
5. Hand back each line, in order:

   | In ChurchTrac | In your answer |
   | --- | --- |
   | The line's name, or the label shown in its place | `label`, exactly as written |
   | A song | `kind`: `song`, the song's title as both `label` and `title`, its key under `song` |
   | Led by | `led_by`, exactly as written: "Ana / Tom" stays so |
   | A memo that is a Scripture reference | `passage` |
   | A memo that is anything else | `notes` |
   | The Sermon line's memo | the sermon's `title`, and its `passage` if one is there |
   | How long it takes | `minutes` |

   ChurchTrac shows a heading and an item alike. A line is a `section` only when it plainly
   names a part of the service that the lines after it belong to. Where it could be either
   ("Response", "Thanksgiving"), leave its `kind` out.

If your browser lets you read the page's code, each line is an element with `data-type`
(`song` or `element`), and inside it `.element-title`, `.key-signature`, `.led-by` and
`.memo`. Read them there; run nothing that sends anything.

## service-planning.songs

1. Open **Worship**, then its song library.
2. Find each song by its name in the service. If two share the name, use the one with the
   key or leader the service shows; if you still cannot tell, leave that song's words out
   and say so.
3. Open the song and read its lyrics, its composers, its copyright and its CCLI number.
   The lyrics are plain text under headings such as "Verse 1" and "Chorus": each heading
   and what is under it is one of the song's `verses`.
4. **Leave the song by reloading the page, never by Close.** Then find the next one.
5. The lyrics may begin with lines that are not sung:
   - the order the parts are sung in, in short: "V1, C, V2, C, B". It is the song's
     `order`, written out.
   - the song's title, or who recorded it. Leave both out. Who recorded a song is not who
     wrote it, so it does not go in `composers`.
6. A song with no lyrics there has no `verses` in your answer, and still has its composers,
   copyright and CCLI number.

## service-planning.library

1. Open **Worship**, then its song library. The job says which songs are asked for.
2. Open one song and copy its fields as they stand: the title, the lyrics exactly as they are
   typed (headings, blank lines, and an order such as "V1, C, V2" at the top), the key, the
   tempo, the composers, the copyright, the CCLI number, the memo, the tags, the links, and the
   name of each attached file. Do not download the files, and leave its list of past dates.
3. Note the song's own number in ChurchTrac, which the page's code has as `song_id`. It is how
   the kit knows the same song again after it is renamed.
4. **Leave the song by reloading the page, never by Close.** Then open the next one.
5. If your browser lets you read the page's code, read the fields there: `song-title`,
   `song-lyrics`, `song-key`, `bpm`, `song-composers`, `song-copyright`, `song-ccli-number`,
   `song-tags` and `song-memo`. Run nothing that sends anything.

## Check

Open **Worship**. You are in if you see the church's name and its list of planned
services. Change nothing.
