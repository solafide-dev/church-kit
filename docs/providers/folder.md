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

When ChurchKit sends a new version, it replaces the file it put there before. It never replaces a file that someone else added or
changed. It stops and tells you which file it is.

## What to have ready

A folder that already exists, and that the computer doing the work can open.

## What to ask your agent to do

> Put our bulletin in the folder the office prints from every week.

For the agent: write `path` as above, run `uv run kit provider folder --check`, and add a step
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

This part is written from `providers/folder/provider.toml` by `uv run kit reference`. `uv run kit provider folder` prints the same, with the way in this church chose and what is still to set up.

The provider is `folder`. A folder this machine can reach: one on the church's own computer, on its network, or one that a program keeps level with a shared drive.

### What it gives

**Sending what was made** (`delivery`). Taking something the kit made to where it is needed.

- **`delivery.send`:** Copy it into the folder. A file of the same name that the kit put there is replaced; anything else there is left alone. Hands back: Where it was put.

### Ways in

In the order they are preferred. The church chooses one, as `way` in `config/folder.toml`, and may list others it has set up and checked as `fallback`.

- **`copy`** (a program). The kit copies it there. *Needs:* The folder, there and open to this machine.

### Settings

In `config/folder.toml`, beside `way` and `fallback`:

| Setting | What it is | Unless the church says otherwise |
| --- | --- | --- |
| `path` | The folder, as this machine finds it: "/srv/church/bulletins", or "~/Dropbox/Church". It is the church's setting and may be in another place on another machine: there, set FOLDER_PATH in .env, which goes first. | `""` |
