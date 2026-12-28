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
