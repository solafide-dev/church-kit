# A folder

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

When ChurchKit sends a new version, it replaces the file it put there before. `bulletin.pdf` is always the newest one, so the office can
print the same file every week. Last week's stays next to it, with its service's name in front: `2026-12-20-morning-worship-bulletin.pdf`. Delete
the old ones whenever you like.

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

## Reference

This part is written from `providers/folder/provider.toml` by `churchkit reference`. `churchkit provider folder` prints the same, with the way in this church chose and what is still to set up.

The provider is `folder`. A folder on your computer, on your church's network, or one that syncs with a shared drive.

### What it gives

**Sending what was made** (`delivery`). Sending something ChurchKit made to where you need it.

- **`delivery.send`:** Copy it into the folder. A new version takes the place of the one before it. What the kit put there for another sermon or service stays, under that one's name. Anything else there is left alone. Hands back: Where it was put.

### Ways in

In the order they are preferred. The church chooses one, as `way` in `config/folder.toml`, and may list others it has set up and checked as `fallback`.

- **`copy`** (a program). ChurchKit copies the file there. *Needs:* A folder that already exists and that this computer can open.

### Settings

In `config/folder.toml`, beside `way` and `fallback`:

| Setting | What it is | Unless the church says otherwise |
| --- | --- | --- |
| `path` | The folder, as this computer sees it: "/srv/church/bulletins", or "~/Dropbox/Church". If it's in a different place on another computer, set FOLDER_PATH in .env there, and that computer uses it instead. | `""` |
