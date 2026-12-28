# The provider folder

Copies what was made into a folder that this machine can open: a disk, the church's network, or one that a program keeps level with a drive.

<!-- church: outside, git -->
```console
$ churchkit provider folder | grep -E '^  [a-z-]+ \((a program|instr)|^      \['
  copy (a program)  <- THE WAY THIS CHURCH USES
$ churchkit provider folder --check
copy (the way chosen): FAILED
  No folder is named. Write `path` in config/folder.toml, or FOLDER_PATH in this machine's .env.
[exit 1]
```

With no `path` it is still `set up` in the list, since the setting is not marked as needed. The check and the sending stop:

```console
$ mkdir -p ../window && printf 'path = "%s"\n' "$(cd ../window && pwd)" > config/folder.toml
$ churchkit provider folder --check
copy (the way chosen):
  folder: /home/you/window
  files can be put there
$ mkdir -p work/2026-12-27-the-good-shepherd && printf x > work/2026-12-27-the-good-shepherd/recording.mp3
$ churchkit send recording 2026-12-27-the-good-shepherd --to folder
  The Good Shepherd is in /home/you/window: 1 file(s) new or changed
$ cat ../window/.churchkit.json
{
 "recording.mp3": {
  "what": "recording",
  "as": "2d711642b726b04401627ca9fbac32f5c8530fb1903cc4db02258717921a4881"
 }
}
$ echo mine > ../window/recording.mp3
$ churchkit send recording 2026-12-27-the-good-shepherd --to folder
/home/you/window has a file of the same name that the kit did not put there, or that was changed since: recording.mp3. Nothing was sent. Move it aside, and send again.
[exit 1]
```

`copy_delivery_send` keeps a list in the folder, `.churchkit.json`: each file that it put there, and a digest of it. A file that is there and is not as the list has it belongs to somebody else, and stops the sending. For the website, a page that is gone is deleted there, if nobody changed it.

**Files of two sermons can have one name.** They are called as in `work/`: `recording.mp3`, `video.mp4`. The second sermon's takes the place of the first's, since the kit put it there itself. A clip has a name of its own.

`FOLDER_PATH` in `.env` stands above `path`, for a machine that has the folder elsewhere. When the website is sent, the line at the end names `made.json` in place of the website. The files are the right ones.

## Who makes sure

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| A file that somebody else put there is not written over (`copy_delivery_send`) | Nothing: it is a program | Whether anybody sees the folder, or a program carries it on |
| What is the same is not copied again |  | That the next sermon's file takes the place of the last one's |
