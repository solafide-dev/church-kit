# A folder

A folder this machine can reach: on the church's own computer, on its network, or one that a
program such as Dropbox or Google Drive keeps level with a shared one. It is the simplest place to
send what the kit makes, and needs no key.

## Which way in to choose

There is one, `copy`. Name the folder:

```toml
# config/folder.toml
path = "~/Dropbox/Church/Bulletins"
```

On a machine where the same folder is in another place, put `FOLDER_PATH` in `.env` there. It goes
before the church's setting, on that machine alone.

A file the kit put there is replaced when it is sent again. A file of the same name that somebody
else put there, or changed since, is never replaced: the kit stops and names it.

## What to have ready

The folder, made already, and open to the machine that runs the work.

## What to ask your agent to do

> Put our bulletin in the folder the office prints from, each week.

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

Say which folder, and open it to the machine where it is on another computer.

## Traps

- **A drive that is not always there.** When the folder cannot be opened, nothing is sent, and the
  step stays to be done.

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
