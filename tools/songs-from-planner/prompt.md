The order of service below names the songs of one service at $church. Read the words of
each song from the church's own song library.

- Hand back a table, `song_words`, with an entry for each song: its name is the line's
  `title` exactly as the order of service has it (the `label`, when the line has no title).
  A line whose `song` has its `verses` already needs no entry.
- In each entry, `verses` holds a `name` for each part and its `text`, one sung line to a
  line. Write each part once.
- Write the names of the parts one way, whatever the library's capitals or short forms:
  "VERSE 1" and "V1" are "Verse 1", "C" is "Chorus", "PC" or "Pre-C" is "Pre-Chorus", "B" is
  "Bridge".
- If the library says the order they are sung in, put it in `order`, by those names, with a
  part named again each time it comes back. If it names a part the library has no words
  for, leave `order` out and tell the person.
- Copy the composers, the copyright and the CCLI number as the library has them.
- **Never write a song's words from memory or from anywhere but the church's library.** A
  song that has none there still has its entry, with its composers, copyright and CCLI
  number and no `verses`. Leave it out only when the library has none of these either.
