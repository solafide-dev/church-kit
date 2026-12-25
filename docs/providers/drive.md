# Google Drive

The church's Google Drive. Recordings arrive there: whoever records the service drops the file into a folder
("Sermon uploads"); the kit takes in the newest one it has not seen, and once the sermon is posted moves it to a second
folder ("Done"). Your recordings are moved, never deleted. [The week from a Drive folder](../from-drive.md) is the whole
week built on it. What the kit makes can go there too: `uv run kit send bulletin SERVICE --to drive` puts it in the folder named
as `made`.

## Which way in to choose

- **`apps-script`.** A small script in the church's own Google account lists, hands over
  and moves the recordings, and the kit asks it over the web. It can touch the two
  folders and nothing else, needs no key made in Google Cloud, and nobody approves each
  move. **Choose it for a week that runs with nobody watching.**
- **`built-in`.** The agent's own product's connection to Google Drive. Some cannot
  download a full-length recording, and some ask a person to approve every move.
- **`website`.** The agent works at drive.google.com in a browser signed in to the
  church's Google account.

## What to have ready

- **The church's Google account,** and a person who can sign in to it.
- **Two folders** in its Drive: one recordings arrive in, and one for those that are
  done. The person who records can add files to the first.
- **For `apps-script`:** somewhere to keep the script's web address on the machine that
  runs the work (`.env`, or the machine's environment), since the address is the key.

## What to ask your agent to do

> Set up taking our recordings from Google Drive, as the page for the `drive` provider
> says (https://solafide.dev/church-kit/providers/drive/), with the `apps-script` way.
> Make the folders if they are not there, and show me the test file moving.

For the agent: follow [The week from a Drive folder](../from-drive.md), "Setting up the
script", step by step. In short: a new project at script.google.com signed in as the
church, `providers/drive/apps-script.gs` pasted in, the two folders' ids at its top,
`testMove` run once with the person there to approve, deployed as a web app run as the
church's account, its address kept as `DRIVE_SCRIPT_URL`, and
`uv run kit provider drive --check`. Write the folders by name in `config/drive.toml`:

```toml
# config/drive.toml
way = "apps-script"
inbox = "Sermon uploads"
done = "Sermon uploads/Done"
```

Write how the script was made in `agent/setup.md`, never its address or the folders'
ids.

## What only a person can do

- Sign in to the church's Google account.
- Approve the script the first time it runs: Google asks the account's owner to let it
  see and move files in Drive. The person's yes in the chat is enough for an agent signed
  in as the church to click through itself.
- Sign in again when Google asks the church's account to ("Verify it's you"), in the
  agent's browser. The agent waits, and does nothing else in that window, until they
  are done.

## Traps

- **"Google hasn't verified this app".** Shown on the first run of the church's own
  script, which Google has never reviewed. Expected: **Advanced**, then **Go to ChurchKit
  Drive (unsafe)**, then **Allow**.
- **A script that is not the kit's.** Paste `providers/drive/apps-script.gs` whole. A
  script written afresh may move the test file and still not answer the kit.
- **Getting the address to the machine.** Never through the chat. An agent whose browser
  cannot hand text to its machine can keep it in a private file in the church's Drive,
  read it with its own Drive connection, and write it into `.env`.
- **A folder's address or id in the repository.** Both are the way into the folder. Name
  folders in words; the ids stay in the script, in the church's account.
- **The script's address in the repository or the chat.** Anyone who has it can do what
  the script does. If it leaks, deploy again for a new address.
- **A new deployment has a new address.** After changing the script, deploy the same
  deployment again (**Manage deployments**, edit, **New version**), or change
  `DRIVE_SCRIPT_URL`.
- **An agent's secure store that cannot put a secret into an address.** The script's
  address is the secret, so keep it in `.env` on the machine, and write in
  `agent/setup.md` how to deploy again for a new one.
- **A connection that asks every time.** The week stops at the step that files the
  recording until someone presses approve.

## Reference

This part is written from `providers/drive/provider.toml` by `uv run kit reference`. `uv run kit provider drive` prints the same, with the way in this church chose and what is still to set up.

The provider is `drive`. The church's Google Drive, where recordings are dropped into a folder to be taken in, and moved to another folder once the sermon is done.

### What it gives

**Storage** (`storage`). Folders of the church's own where recordings are kept: one they arrive in, and one they are moved to when the work on them is done.

- **`storage.fetch`:** Get the newest recording in the folder recordings arrive in, leaving out any the church has already taken in, and download it to this machine. Hands back: `file` (where it was downloaded to on this machine) and `original` (its name in the folder), or nothing when there is no recording waiting.
- **`storage.file`:** Move a recording, by its name, from the folder recordings arrive in to the folder for those that are done. It is moved, never copied or deleted. Hands back: `at`: when the move was confirmed, as an ISO time with its zone.

**Sending what was made** (`delivery`). Taking something the kit made to where it is needed.

- **`delivery.send`:** Put a file the kit made in a folder of the church's Drive.

### Ways in

In the order they are preferred. The church chooses one, as `way` in `config/drive.toml`, and may list others it has set up and checked as `fallback`.

- **`built-in`** (instructions for the agent, in `providers/drive/built-in.md`). The agent finds, downloads and moves the files through a connection to Google Drive that its own product gives it. *Needs:* An agent whose product has a connection to the church's Drive that can download a full-length recording and move a file. Some ask a person to approve every move; try the check before choosing it.
  - Set-up: The agent has fetched a recording and filed one through its built-in connection, and the church has seen the file land in the done folder. Follow "Check" in providers/drive/built-in.md with a person watching, then write what you learned in resources/drive/notes.md.
- **`website`** (instructions for the agent, in `providers/drive/website.md`). The agent works in a browser, at drive.google.com, signed in to the church's Google account. *Needs:* A browser the agent can use that stays signed in to the church's Google account, and that can save a downloaded file where the kit can read it.
  - Set-up: The agent has fetched a recording and filed one in the browser, and the church has seen the file land in the done folder. Follow "Check" in providers/drive/website.md with a person watching, then write what you learned in resources/drive/notes.md.
- **`apps-script`** (a program; for storage only). A small script in the church's own Google account lists, downloads and moves recordings, and the kit asks it over the web. It can touch the two folders and nothing else. Nobody makes a key in Google Cloud: the script's address is the only key. *Needs:* The script in providers/drive/apps-script.gs, put in the church's Google account and deployed as a web app (the agent can do this in a browser), and its address kept as DRIVE_SCRIPT_URL in .env or the machine's environment.
  - Set-up: The script's address is available to this machine as DRIVE_SCRIPT_URL. Deploy the script as docs/from-drive.md says, and put its address in .env as DRIVE_SCRIPT_URL. Never write it in the repository.
  - Set-up: The script answers, and has moved a test file from the arrivals folder to the done folder. Run the script's testMove once from the script editor with a file named kit-test.txt in the arrivals folder, and see it land in the done folder (docs/from-drive.md). Then run `uv run kit provider drive --check`, which asks the deployed script which folders it knows and changes nothing.

### Settings

In `config/drive.toml`, beside `way` and `fallback`:

| Setting | What it is | Unless the church says otherwise |
| --- | --- | --- |
| `inbox` | The folder recordings arrive in, by its name as the church sees it in Drive ("Sermon uploads"). Never its address or id: those are private. | `""` |
| `done` | The folder recordings are moved to once the sermon is done, by its name ("Sermon uploads/Done"). Never its address or id. | `""` |
| `kinds` | What counts as a recording in the arrivals folder: the endings of the files' names. Anything else there is left alone. | `["mp3", "m4a", "wav", "aac", "flac", "ogg", "mp4", "mov", "m4v", "mkv", "webm"]` |
| `made` | The folder that what the kit makes is put in (a bulletin, a presentation), by its name. Never its address or id. | `""` |
