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
