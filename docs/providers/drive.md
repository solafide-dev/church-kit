# Google Drive

Your agent can pick up sermon recordings from a Google Drive folder. Whoever records the service drops the file in the folder, and ChurchKit takes it from
there. After the sermon is posted, it moves the recording to a "Done" folder. It never deletes your recordings.
[The week from a Drive folder](../from-drive.md) explains the whole week.

ChurchKit can also put what it makes in Drive, like a bulletin. `uv run kit send bulletin SERVICE --to drive` saves it in the folder you name
as `made`.

## Which way in to choose

- **`apps-script`.** A small script in your church's Google account finds, downloads
  and moves the recordings. It can only use those two
  folders, and nobody has to approve each move. **Choose this if you want it to run by itself every week.**
- **`built-in`.** Your agent's own connection to Google Drive. Some can't
  download a full-length recording, and some ask you to approve every move.
- **`website`.** Your agent uses drive.google.com in a browser, signed in to the
  church's Google account.

## What to have ready

- **Your church's Google account,** and someone who can sign in to it.
- **Two folders** in Drive: one for new recordings, and one for finished ones. The person who records needs permission to add files to the first.
- **For `apps-script`:** a private place to keep the script's web address on the computer that
  does the work (`.env`, or the computer's environment). Treat that address like a password.

## What to ask your agent to do

> Set up Google Drive so you can pick up our recordings, the way https://solafide.dev/church-kit/providers/drive/ describes. Use the
> `apps-script` way. Make the folders if we don't have them, and show me that a test file moves.

For the agent: follow [The week from a Drive folder](../from-drive.md), "Setting up the
script", step by step. In short: make a new project at script.google.com signed in as the
church, paste in `providers/drive/apps-script.gs`, and put the two folders' ids at its top. Run
`testMove` once with the person there to approve it. Deploy it as a web app that runs as the
church's account, keep its address as `DRIVE_SCRIPT_URL`, and run
`uv run kit provider drive --check`. Write the folders by name in `config/drive.toml`:

```toml
# config/drive.toml
way = "apps-script"
inbox = "Sermon uploads"
done = "Sermon uploads/Done"
```

In `agent/setup.md`, write how you made the script. Never write its address or the folders'
ids.

## What only a person can do

- Sign in to the church's Google account.
- Approve the script the first time it runs. Google asks the account's owner to let it
  see and move files in Drive. If the agent is signed in as the church, your yes in the chat is enough, and it can click through the screens itself.
- Sign in again if Google asks ("Verify it's you"). The agent leaves that screen open for you and waits.

## Traps

- **"Google hasn't verified this app."** You'll see this the first time, because it's your church's own
  script and Google hasn't reviewed it. Click **Advanced**, then **Go to ChurchKit
  Drive (unsafe)**, then **Allow**.
- **Use ChurchKit's script, not a new one.** Paste in all of `providers/drive/apps-script.gs`. A
  script the agent writes itself may move the test file and still not work with ChurchKit.
- **Keep the script's address out of the chat and out of your church's files.** Anyone who has it can do what
  the script does. If it gets out, deploy the script again to get a new address. If the agent can't copy it from its browser to its own computer, it can save it in a private file in the church's Drive,
  read it with its Drive connection, and write it into `.env`.
- **Don't save a folder's web address or id either.** Use the folder's name. The ids stay in the script.
- **A new deployment has a new address.** After changing the script, update the same
  deployment (**Manage deployments**, edit, **New version**), or change
  `DRIVE_SCRIPT_URL`.
- **Some agents' secure storage can't hold this address,** because the address itself is the secret. Keep it in `.env`, and write in
  `agent/setup.md` how to make a new one.
- **A connection that asks every time** stops the week at the last step until someone presses approve.

## Reference

This part is written from `providers/drive/provider.toml` by `uv run kit reference`. `uv run kit provider drive` prints the same, with the way in this church chose and what is still to set up.

The provider is `drive`. Your church's Google Drive. ChurchKit picks up new recordings from one folder, and moves them to another when the sermon is done.

### What it gives

**Storage** (`storage`). Your church's folders for recordings: one for new ones, and one for finished ones.

- **`storage.fetch`:** Get the newest recording in the folder recordings arrive in, leaving out any the church has already taken in, and download it to this machine. Hands back: `file` (where it was downloaded to on this machine) and `original` (its name in the folder), or nothing when there is no recording waiting.
- **`storage.file`:** Move a recording, by its name, from the folder recordings arrive in to the folder for those that are done. It is moved, never copied or deleted. Hands back: `at`: when the move was confirmed, as an ISO time with its zone.

**Sending what was made** (`delivery`). Sending something ChurchKit made to where you need it.

- **`delivery.send`:** Put a file the kit made in a folder of the church's Drive.

### Ways in

In the order they are preferred. The church chooses one, as `way` in `config/drive.toml`, and may list others it has set up and checked as `fallback`.

- **`built-in`** (instructions for the agent, in `providers/drive/built-in.md`). Your agent finds, downloads and moves the files with its own connection to Google Drive. *Needs:* An agent with a connection to your church's Drive that can download a full-length recording and move a file. Some ask you to approve every move, so run the check before you choose this.
  - Set-up: The agent has fetched a recording and filed one through its built-in connection, and the church has seen the file land in the done folder. Follow "Check" in providers/drive/built-in.md with a person watching, then write what you learned in resources/drive/notes.md.
- **`website`** (instructions for the agent, in `providers/drive/website.md`). Your agent uses drive.google.com in a browser, signed in to your church's Google account. *Needs:* A browser your agent can use that stays signed in to your church's Google account, and that can save a downloaded file where ChurchKit can read it.
  - Set-up: The agent has fetched a recording and filed one in the browser, and the church has seen the file land in the done folder. Follow "Check" in providers/drive/website.md with a person watching, then write what you learned in resources/drive/notes.md.
- **`apps-script`** (a program; for storage only). A small script in your church's own Google account finds, downloads and moves recordings for ChurchKit. It can only use the two folders. You don't have to make a key in Google Cloud. The script's web address works as the key. *Needs:* The script in providers/drive/apps-script.gs, added to your church's Google account and deployed as a web app (your agent can do this in a browser), and its address saved as DRIVE_SCRIPT_URL in .env or the computer's environment.
  - Set-up: The script's address is available to this machine as DRIVE_SCRIPT_URL. Deploy the script as docs/from-drive.md says, and put its address in .env as DRIVE_SCRIPT_URL. Never write it in the repository.
  - Set-up: The script answers, and has moved a test file from the arrivals folder to the done folder. Run the script's testMove once from the script editor with a file named kit-test.txt in the arrivals folder, and see it land in the done folder (docs/from-drive.md). Then run `uv run kit provider drive --check`, which asks the deployed script which folders it knows and changes nothing.

### Settings

In `config/drive.toml`, beside `way` and `fallback`:

| Setting | What it is | Unless the church says otherwise |
| --- | --- | --- |
| `inbox` | The folder for new recordings, by its name in Drive ("Sermon uploads"). Never write its address or id, because those are private. | `""` |
| `done` | The folder for finished recordings, by its name ("Sermon uploads/Done"). Never write its address or id. | `""` |
| `kinds` | Which kinds of files count as recordings. ChurchKit leaves everything else in the folder alone. | `["mp3", "m4a", "wav", "aac", "flac", "ogg", "mp4", "mov", "m4v", "mkv", "webm"]` |
| `made` | The folder for things ChurchKit makes, like bulletins and slides, by its name. Never write its address or id. | `""` |
