# `churchkit check`

Looks through everything the church keeps, says what is wrong, and changes nothing.

## When to reach for it

After anything was written by hand (a setting, a flow, a record), before a save, and whenever another command falls over: it is the one command that reads each file by itself and names the one that is broken.
For what is next with a sermon, `churchkit next`.

Afterwards you know every error and warning, each with its file. Errors stop a save and the making of the website; warnings stop nothing.

## What it does

`check.main` runs `check.check` and prints notes, warnings, errors and a line of numbers. In this order it looks at:

1. `church.toml`. Where that cannot be read, nothing else is looked at.
2. The contracts and `config/data.toml`; then the data's format. Another format ends it there.
3. `data/topics.json`; tools, providers and their settings (`check.check_tools`); flows, the examples too (`check.check_flows`).
4. Each sermon and the work on it (`check.check_record`); then whether two sermons share a recording or an id somewhere.
5. The church's own rules (`check.check_rules`); every other type (`check.check_things`); people.
6. Files that nothing points to; transcripts (`check.check_transcript`); pictures over 400 KB.
7. Private things in `agent/`, `config/`, `custom/`, `design/`, `flows/` and `resources/` (`check.check_private`). **`data/` is not among them.**
8. The website's settings and the design; then what is known of older transcripts.

<!-- church: data -->
<!-- hidden: churchkit flows write -->

```console
$ churchkit check
warning: flows/clips.toml: step 'times' does this by itself on its first run (time-words): The transcriber's model is on this machine. It is downloaded once, the first time it is needed: about 1.6 GB for the default model, from huggingface.co.
warning: church.toml: The name at the top of the website is still the starter's example, "Grace Community Church" (`wordmark_bold` and `wordmark_plain` under [website] in design/design.toml); and the colours are still the starter's example (the classic theme: black, with a blue accent). The website and the slides would look like the example, not the church. Choose the church's look with the person: docs/start.md, Stage 6, "The church's look".
checked 2 sermons (1 on the website), 2 transcripts, 5 flows, 49 tools, 1 check in force: 0 errors, 2 warnings
$ written
~ flows/README.md
+ flows/clips.md
+ flows/cut.md
+ flows/lesson.md
+ flows/service.md
+ flows/songs.md
```

(`written` lists files that changed since it was last asked, here also the flows' pages that were written before the page began. The check wrote none.)

```console
$ sed -i 's/"John 10:11-18"/"Hezekiah 3"/; s/"title": "The Good Shepherd"/"title": ""/' data/sermons/2026-12-20-the-good-shepherd.json
$ echo 'Call the office at 555-123-4567.' > agent/notes.md
$ churchkit check | grep -v '^warning: church.toml\|^warning: flows'
note: No sermon is ready for the website yet. A sermon is shown once it has a title, a date, and somewhere to play or a transcript to read, and has been approved where its flow has a pause. `churchkit next` says what each one is waiting for. The website is still built, with a home page that says sermons will appear there.
warning: data/sermons/2026-12-20-the-good-shepherd.json: passage is not read as a Scripture reference: 'Hezekiah 3' does not begin with a book of the Bible the kit knows.
error: data/sermons/2026-12-20-the-good-shepherd.json: title: is empty.
error: agent/notes.md: line 1 has a phone number. This folder is saved to the church's repository, and stays in its history. Take it out and describe it in words ("the church mailbox", "the upload folder").
checked 2 sermons, 2 transcripts, 5 flows, 49 tools, 1 check in force: 2 errors, 3 warnings
```

The value of a private thing is never repeated in the message, only its kind and line.

It has no options. It ends with 1 when there is an error and with 0 otherwise, whatever the warnings.

## When it stops early

A settings file that is not TOML ends the whole check with one line, and nothing else is looked at.

```console
$ echo '[slides' >> design/design.toml
$ churchkit check
design/design.toml: cannot be read: Cannot declare ('slides',) twice (at line 106, column 8)
[exit 1]
```

It needs no yes and no network. The extra `services` is needed to look at a design; without it that part is passed over in silence (`design.can_draw`). It can be run any number of times, and by several at once.

## What an agent is told to do next

Most lines name the command that puts them right, or the file. "is empty" and "should be ..." name only the file and the piece. With errors, nothing says that a save will be refused.

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| No save from the kit and no website with an error in the check (`check.before_sending`). A sermon's pieces fit their schemas. Two records of one thing are found by recording, id and place. | To run it after a change and before a save. | `data/` for addresses, numbers and keys. Whether a sentence is true, a name is spelled right, or a passage is the one that was preached. |

Belongs with: [checks](checks.md), [migrate](migrate.md), [The checks](../checks.md).
