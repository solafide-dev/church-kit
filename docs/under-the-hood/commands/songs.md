# `churchkit songs`

The church's library of songs: lists it, finds a song, says which two may be one, and writes down what a person answers.

## When to reach for it

When `start` or `next` says that two songs may be one, when a service's song was not found, or when it is asked what was sung when. To read songs in, `churchkit start` on a flow of songs. To change a word, `churchkit set song/ID parts '[...]'`.

Afterwards you know the song's id, which `set`, `show` and an order of service take.

## What it does

`library.command`. One thing at a time, by the first of these that is given: `--same`, `--apart`, `--alike`, `--for`, `--openlp`, words, nothing. What is given beside it is passed over without a word.

<!-- church: data -->

```console
$ churchkit songs
harbor-lamp                                  Harbor Lamp · Ann Example · 3 parts
the-harbor-lamp                              The Harbor Lamp · Ann Example · 3 parts
morning-field                                Morning Field · Ben Example · 2 parts
3 songs.
$ churchkit songs field
morning-field                                Morning Field · Ben Example · 2 parts
  2027-01-03  Morning worship
$ churchkit songs --alike
- Harbor Lamp (harbor-lamp) and The Harbor Lamp (the-harbor-lamp) may be one song: the same title and nearly the same words. They differ in title: 'Harbor Lamp', and 'The Harbor Lamp'; words: Verse 2 of harbor-lamp and Verse 2 of the-harbor-lamp are not the same in the other; the order they are sung in. If they are one: churchkit songs --same harbor-lamp the-harbor-lamp. If not: churchkit songs --apart harbor-lamp the-harbor-lamp
1 pair may be one song. A person says.
```

A search is for the words together, in a title, a writer's name, a hymnal's number or the text (`library.search`). When exactly one song is found, the services that have it are listed.

| Option | What it does | Writes |
| --- | --- | --- |
| `--alike` | The pairs that may be one, with the command for each answer. | nothing |
| `--same KEEP OTHER` | Makes them one (`library.join`). `--words SONG` says whose words are used, `--note` why. | `data/songs/KEEP.json`; every service and saved order that named OTHER; **deletes** `data/songs/OTHER.json` |
| `--apart SONG OTHER` | They are two: nobody is asked again. | both songs |
| `--for SERVICE TITLE SONG` | Which song a line of a service is; `--arrangement` how it is sung. | the service |
| `--openlp FOLDER` | Writes the songs found, or all, as OpenLyrics files. | that folder, anywhere on the machine |

```console
$ written
  work/_kit/locks/ (lock files)
$ churchkit songs --same harbor-lamp the-harbor-lamp
Their words are not the same (Verse 2 of harbor-lamp and Verse 2 of the-harbor-lamp are not the same in the other). Say whose are used, with --words harbor-lamp or --words the-harbor-lamp. `churchkit show song/harbor-lamp` shows one of them.
[exit 1]
$ churchkit songs --same harbor-lamp the-harbor-lamp --words harbor-lamp
Harbor Lamp (song/harbor-lamp) is now one song, and the-harbor-lamp is part of it. 1 order of service that had the-harbor-lamp now has harbor-lamp.
The words of harbor-lamp are used. Those of the-harbor-lamp that are not the same are not in the song any more; the repository's history has them.
The order of the-harbor-lamp's arrangement 'main' is not kept, because its words are not.
$ written
~ data/services/2027-01-03-morning-worship.json
~ data/songs/harbor-lamp.json
- data/songs/the-harbor-lamp.json
```

The words that are not used are in git, if they were saved there, and nowhere else.

## When it refuses

```console
$ churchkit songs --for 2027-01-03 "Opening song" morning-field
service/2027-01-03-morning-worship has no line called 'Opening song'. Its songs: 'Morning Field', 'The Harbor Lamp'.
[exit 1]
$ churchkit songs --for 2027-01-03 "Morning Field" harbor
service/2027-01-03-morning-worship: 'Morning Field' is Harbor Lamp (harbor-lamp). `churchkit go` makes again what shows it.
$ churchkit songs --apart harbor-lamp nothing
There is no song 'nothing' in the library. `churchkit songs` lists them.
[exit 1]
```

TITLE is the line's title, or its label where it has none. The second was no refusal: a part of a name is enough when one song alone has it, and by now one has. So the line "Morning Field" points to another song, as it was told to. A search that finds nothing ends with 0.

It needs no extra and no network. **It asks for no yes and no name:** `--same`, `--apart` and `--for` are written down as a person's word, whoever types them. The listing can be run any number of times. `--same` a second time says that there is no such song. It writes KEEP first, then the services, then deletes
OTHER; broken off between, both songs are there and it can be run again.

## What an agent is told to do next

`--alike` names both commands, and says that a person says. After `--same` nothing says that a service that was approved has to be asked about again; `churchkit next` does.

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| Two songs are never joined by likeness alone. With different words, `--same` stops until `--words` is given. A song read again is known by where it came from (`library.take_in`). | To ask a person which two are one. | That a person was asked. Whether the church may show a song's words. |

Belongs with: [save-order](save-order.md), [Songs and services](../songs-and-services.md).
