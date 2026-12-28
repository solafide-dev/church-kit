# Make and send

Two verbs that are kept apart: making reads the church's data and leaves files on this machine; sending takes them somewhere. Saving and posting are neither.

| Verb | Begins with | Ends with | Command | As a step |
| --- | --- | --- | --- | --- |
| Make | records | a file in `work/`, or `dist/` | [churchkit make](commands/make.md) | a tool called `make-…` |
| Send | a file that was made | the file at a place | [churchkit send](commands/send.md) | the tool `send` |
| Save | what changed in the folder | a commit in the private repository | [churchkit save](commands/save.md) | the tool `save` |
| Post | a sermon and its words | something people watch, and a `posts` entry | none of its own | `post`, `post-clip`, `post-story` |

```mermaid
flowchart TD
  R[records in data/] --> M[make]
  M --> W[work/ID/file]
  M --> D[dist/]
  W --> S[send]
  D --> S
  S --> P[folder, Drive,<br>email, Pages]
  W --> O[post]
  O --> R
```

## Where what was made lies

- **For one sermon or service:** in `work/ID/`, and its name on the record's work. `work/` is in no repository. On another machine the record names a file that is not there, and a step that needs it says `made on another machine` (`records.elsewhere`).
- **The website:** in `dist/`, whole each time.

A file that is kept with the church's data, such as a card, is copied to `data/pictures/` and is saved.

## Sending, as a step

The tool `send` takes `what` and `to`. Its task is `send-what-was-made`. The provider is the one named in `to`, and has to offer `delivery.send`: `folder`, `drive`, `email`, `github-pages`, or one of the church's own.

- `files` in `tools/send/tool.py` finds the files. One that is not on this machine stops the step.
- A clip goes with its cover and its words, under the clip's own name.
- When what was made is made again, the step is open again (`flows._sent_before`), so the new one goes too.
- **That something was sent is on the step alone.** The record has no piece for it. Outside a flow it is nowhere.

## A yes to a website

In a flow of a church whose agent sends the website, a pause can stand between making it and sending it. The yes is then to **that** website: the pause keeps a digest of it (`live.made`). If anything else changed in the meantime, `seen_as_it_is` in `tools/send/tool.py` makes it again, sends nothing, and the
question is put anew.

`churchkit send website` outside a flow makes it again and sends it, with no question.

## Asked and answered: is it there?

| Place | How the kit knows that it arrived |
| --- | --- |
| A folder | it copied it, and keeps a list in `.churchkit.json` there |
| GitHub Pages | git took the push. Whether it is served, `churchkit show` asks the website |
| Drive, email | the agent says so |

<!-- church: outside, git -->
<!-- hidden:
mkdir -p work/2026-12-27-the-good-shepherd
printf x > work/2026-12-27-the-good-shepherd/recording.mp3
printf 'made_to = "the church office"\n' > config/email.toml
-->
```console
$ churchkit send recording 2026-12-27-the-good-shepherd --to email > sent.txt; echo "exit $?"
exit 0
$ head -12 sent.txt
# Send what was made

Send something the kit made for this church to where it is needed.

- **What:** recording
- **To:** email

Its files are named under "The material". Send those, as they are, and nothing else. Do not
change, rename or convert a file. Look at the place first: if what is there already is the
same, it was sent earlier, and that counts. Never send it twice.

If a file is not on this machine, stop and say so.
```

It printed a job and ended with 0. No email was written.

## Who makes sure

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| Making changes no record that it reads for the website (`build` in `tools/make-website/build.py`) | To look what was sent before, by email and Drive | Whether an email was sent, or sent twice |
| A file that is not here is not sent (`files` in `tools/send/tool.py`) | To send to nobody else | Who reads what is sent |
| In a flow, a website that is not the one of the yes is not sent (`seen_as_it_is` in `tools/send/tool.py`) | | A website sent by hand, without a yes |
