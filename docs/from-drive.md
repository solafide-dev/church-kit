# The week from a Drive folder

> "Our sound guy drops the recording in Google Drive. Can you take it from there?"

Whoever records the service puts the file in a Google Drive folder, and that's all they have to do. Your agent picks up the new
recording and posts the sermon the same way as in [Automate the whole week](automate-the-week.md). When it's finished, it moves
the recording to a "Done" folder, so the first folder only has recordings that still need work.

## What to say to your agent

> Our recordings go in a Google Drive folder called Sermon Uploads. Each week, take the new one and post the sermon. Check with
> me before anything goes out.

Your agent will ask you to sign in to the church's Google account while it connects to the folder.

---

The rest of this page is for your agent, or for you at a command line.

This is the example flow `from-drive`. Its page, with a picture of every step, is
[flows/examples/from-drive.md](../flows/examples/from-drive.md).

## What happens, and who does it

This is the `weekly` flow with a different first step and one extra step at the end.

| Step | What it does | Who |
| --- | --- | --- |
| `take-in` | Takes in the newest recording in the arrivals folder that has not been taken in, and begins the sermon's record with it. | Code, or the agent, by the way in to Drive the church chose |
| `level` to `facebook` | As in [Automate the whole week](automate-the-week.md#what-happens-and-who-does-it). | |
| `publish` | Saves your files. The website updates a few minutes later. | Code |
| `file` | Moves the recording from the arrivals folder to the done folder, once it is posted everywhere. Moved, never copied or deleted. | Code, or the agent |

The first step is the tool `take-from-storage` and the last is `file-in-storage`. Both
work through the church's **storage** provider, which the kit has for Google Drive,
`drive` ([The providers](providers.md)). Running `take-in` twice never begins the same
recording twice: a recording already taken in is left out by its name.

## What you need

- Everything in [Automate the whole week](automate-the-week.md#what-you-need).
- **Two folders in your church's Google Drive:** one for new recordings ("Sermon
  uploads"), and one for finished ones ("Done"). They should
  belong to the church's Google account, and the person who records needs permission to add files to
  the first one.
- **A way in to Google Drive** (below).

## Choosing the way in to Drive

`uv run kit provider drive` describes each. In short:

| Way | How it works | Choose it when |
| --- | --- | --- |
| `built-in` | Your agent uses its own connection to Google Drive. | The connection can download a full-length recording and move a file without asking you each time. |
| `website` | Your agent uses drive.google.com in a browser, signed in as the church. | Your agent has a browser that stays signed in to the church's Google account. |
| `apps-script` | A small script in your church's Google account finds, downloads and moves the files for ChurchKit. Nobody has to approve each move. | You want it to run by itself, or your agent's own connection asks you to approve every move. |

For the script, you don't need a key from Google Cloud, and nothing changes about how your church signs in.
It can only use the two folders. It lists what's in the first one, downloads a file from it, and moves a file to the second one. Its web address
works like a password.

Write your choice and the names of the two folders in `config/drive.toml`:

```toml
# config/drive.toml
way = "apps-script"
inbox = "Sermon uploads"
done = "Sermon uploads/Done"
```

Use the folders' names. Don't save a folder's web address or id in the repository, because anyone who has it may be able to get in. Those stay in the script.

### Setting up the script

Your agent can do all of this in a browser, signed in as the church. You only have to approve it once, when Google asks.

1. Signed in to the church's Google account, open script.google.com and make a new
   project. Name it "ChurchKit Drive".
2. Replace what's there with the whole file `providers/drive/apps-script.gs` from ChurchKit. Don't have the agent write
   its own script. It might move a test file, but it won't work with ChurchKit.
3. Put the two folders' ids at the top, where it says `ARRIVALS_FOLDER_ID` and
   `DONE_FOLDER_ID`. Each one is the last part of the folder's address in Drive, after
   `/folders/`.
4. **Test it.** Put a small file named `kit-test.txt` in the first folder.
   In the editor, choose the function `testMove` and click **Run**. The first time, Google asks you to approve the
   script, so it can see and move files in Drive and connect to Drive's own web
   address. The agent asks you in the chat,
   and after you say yes, it can click through the screens itself. Google then shows **Google hasn't verified this app**, because this is
   your church's own script and Google hasn't reviewed it. That's normal. Click
   **Advanced**, then **Go to ChurchKit Drive (unsafe)**, then **Allow**. Google may also
   ask you to sign in again ("Verify it's you"). You have to do that yourself
   in the agent's browser, and the agent waits. Then check that the test file is in the second
   folder, and delete it.
5. **Deploy**, **New deployment**, type **Web app**. Execute as: the church's account.
   Who has access: anyone. Deploy.
6. Copy the web app's address and keep it on the machine that runs the kit as
   `DRIVE_SCRIPT_URL`, in `.env` or the machine's environment ([Settings](settings.md),
   "Keys"). In `agent/setup.md`, write how you made it, but never the address itself.
   Don't put it in the chat either. If the agent can't copy
   text from its browser to its own computer, it can save the address in a private file in the church's Drive (named
   "ChurchKit Drive address", for example, and not shared), read it with its own Drive
   connection, and write it into `.env`. Do the same for any other computer that does this
   work.
7. Run `uv run kit provider drive --check`. It shows which folders the script uses
   and how many recordings are waiting, and doesn't change anything. Then confirm it:

   ```toml
   # config/drive.toml
   [setup]
   script_works = true
   ```

Anyone who has the address can do what the script does, so treat it like a
password. If it gets out, deploy the script again to get a new address, and change `DRIVE_SCRIPT_URL`.

The script sends a file in parts of 8 MB, so a full recording takes a
few minutes to download.

### With the agent's connection or a browser

Choose `built-in` or `website`, and run the check in its instructions while someone
watches: download a recording, and move a test file to the second folder. Then confirm it,
and write down what you learned in `resources/drive/notes.md`:

```toml
# config/drive.toml
[setup]
trial = true
```

If the connection asks you to approve every move, the work stops at the `file`
step until you do. If you don't want that, choose `apps-script`.

## Set it up

```sh
cp flows/examples/from-drive.toml flows/weekly.toml
uv sync --extra transcribe --extra services      # add --extra gpu on a machine with an NVIDIA card
uv run kit flows write
```

Change the posting steps to fit your church, as
[Automate the whole week](automate-the-week.md#set-it-up) explains.

**The date** comes from the file name, if there is one (`2026-03-08 Sunday.mp3`). If not, ChurchKit uses `date_when_missing`, which the example sets to the most recent Sunday, and tells you
it's guessing. If any sermon is already waiting for its recording, it asks which one this is.

**The speaker:** if you have one regular preacher, put the name in `speaker` in `config/take-from-storage.toml`. You can still change it for one sermon with `uv run kit set`.

**File names can repeat.** Next week's file can also be called
"Sunday service.mp3", because ChurchKit looks at what's in the recording. It never starts the same
file twice. If several are waiting, it takes the newest
first. If they were uploaded together, it goes by the date in the name, and then by name.

Then run `uv run kit check`. Each week:

```sh
uv run kit start weekly      # takes in the newest recording waiting in the folder
uv run kit go                # every step code can do
uv run kit next              # what is waiting, and for whom
```

If there's nothing new in the folder, `start` tells you. You can run
it on a schedule every Sunday afternoon ([Running it on a schedule](on-a-schedule.md)).

## When something goes wrong

- **The script answers 404, or with a web page.** Someone deployed it again at a
  new address, or it needs approval again. Open it in the script editor and run it once.
  ChurchKit gives your agent a job to fix it, or to use a backup if you've set one up ([Providers and ways in](providers-and-ways-in.md#when-a-way-in-fails)).
- **"It may have been filed already."** The recording isn't in the first folder.
  Look in the second one. If it's there, tell ChurchKit when it was moved: `uv run kit set SERMON filed '{"at": "2026-03-08T14:05:00-06:00"}'`.
- **Someone uploaded the same service twice with different files.** ChurchKit sees two recordings. Delete
  one from the folder before `start`, or hide the second sermon afterward
  ([Fixing things](fixing-things.md)).
