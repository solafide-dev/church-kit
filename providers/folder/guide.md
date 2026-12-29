ChurchKit can save a bulletin, or anything else it makes, in a folder on your computer or your church's network. A folder that
syncs with Dropbox or Google Drive works too. There's no account to connect.

## Which way in to choose

There's only one, `copy`. Tell it which folder:

```toml
# config/folder.toml
path = "~/Dropbox/Church/Bulletins"
```

If the folder is in a different place on another computer, put `FOLDER_PATH` in `.env` there. That computer will use it
instead of the church's setting.

Every file has its date and its service or sermon in its name, like `2026-12-27-morning-worship-bulletin.pdf`. Last week's stays
where it is, so delete the old ones whenever you like. When ChurchKit sends a new version of the same one, it replaces the file it put there before.

**There's no `bulletin.pdf` that is always the newest.** If a shortcut, a printer or a slideshow opens a file by its name, somebody has to pick the new file each week.

ChurchKit never replaces a file that someone else added or changed. It stops and tells you which file it is.

## What to have ready

A folder that already exists, and that the computer doing the work can open.

## What to ask your agent to do

> Put our bulletin in the folder the office prints from every week.

For the agent: write `path` as above, run `churchkit provider folder --check`, and add a step
to the flow after the pause that approves the bulletin:

```toml
[steps.office]
tool = "send"
what = "bulletin"
to = "folder"
after = ["approve"]
```

## What only a person can do

Pick the folder, and share it if it's on another computer.

## Traps

- **The drive might be disconnected.** If ChurchKit can't open the folder, it doesn't send anything, and it tries again the next time it runs.
