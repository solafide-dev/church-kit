Work in a browser, signed in to the church's ChurchTrac account at
https://www.churchtrac.com. If you are asked to sign in, stop and tell a person. Do not
ask anyone to type a password or a sign-in code into the chat.

**You are only reading.** Three rules hold the whole time:

- **Never click a line of an outline to open it.** The box that opens has no Save, only
  Close, and closing it may save. Everything you need is on the page without opening one.
- **Stay in Worship.** Do not open people, giving, messages or any other part.
- **Add, move, rename and delete nothing.** If something changed by accident, stop and
  tell a person at once, saying what.

What you read holds the names of people who serve. Hand it back as your answer, and
write none of it anywhere else: not in `agent/`, not in your notes.

## service-planning.read

1. Open **Worship**. It lists what is planned, by date.
2. Find the service. The list holds rotas as well (cleaning, nursery, hospitality), each
   with a date and a time. This church's services are called: $services. If that is
   empty, a service is an entry whose outline has songs or parts of worship in it. If two
   could be the one asked for, stop and ask a person which.
3. Read its **Worship Outline** from top to bottom, on the page, opening no line. Each
   line shows its name, and may show a song's key, who leads it, a time and a memo.
4. Note the service's own number in ChurchTrac (its `event_id`), if the page's address or
   code shows it. Hand it back as the `id` in `source`. It is how the kit knows the same service again after it is renamed or
   moved to another day. If you cannot see it, leave it out.
5. Hand back each line, in order:

   | In ChurchTrac | In your answer |
   | --- | --- |
   | The line's name, or the label shown in its place | `label`, exactly as written |
   | A song | `kind`: `song`, the song's name as `title`, its key under `song` |
   | Led by | `led_by`, exactly as written: "Ana / Tom" stays so |
   | A memo that is a Scripture reference | `passage` |
   | A memo that is anything else | `notes` |
   | The Sermon line's memo | the sermon's `title`, and its `passage` if one is there |
   | How long it takes | `minutes` |

If your browser lets you read the page's code, each line is an element with `data-type`
(`song` or `element`), and inside it `.element-title`, `.key-signature`, `.led-by` and
`.memo`. Read them there; run nothing that sends anything.

## service-planning.songs

1. Open **Worship**, then its song library.
2. Find each song by its name in the service. If two share the name, use the one with the
   key or leader the service shows; if you still cannot tell, leave that song's words out
   and say so.
3. Open the song and read its lyrics: plain text under headings such as "Verse 1" and
   "Chorus". Each heading and what is under it is one of the song's `verses`. Read the
   composers, the copyright and the CCLI number as well. Leave the song without changing
   or saving anything.
4. A song with no lyrics there has none in your answer. Never write them from memory or
   from another website.

## Check

Open **Worship**. You are in if you see the church's name and its list of planned
services. Change nothing.
