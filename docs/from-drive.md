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

It is the `weekly` flow with a different first step and one more at the end.

| Step | What it does | Who |
| --- | --- | --- |
| `take-in` | Takes in the newest recording in the arrivals folder that has not been taken in, and begins the sermon's record with it. | Code, or the agent, by the way in to Drive the church chose |
| `level` to `facebook` | As in [Automate the whole week](automate-the-week.md#what-happens-and-who-does-it). | |
| `publish` | Saves the church's work, and the website shows the sermon some minutes later. | Code |
| `file` | Moves the recording from the arrivals folder to the done folder, once it is posted everywhere. Moved, never copied or deleted. | Code, or the agent |

The first step is the tool `take-from-storage` and the last is `file-in-storage`. Both
work through the church's **storage** provider, which the kit has for Google Drive,
`drive` ([The providers](providers.md)). Running `take-in` twice never begins the same
recording twice: a recording already taken in is left out by its name.

## What you need

- Everything [Automate the whole week](automate-the-week.md#what-you-need) needs.
- **Two folders in the church's Google Drive:** one recordings arrive in ("Sermon
  uploads"), and one inside it or beside it for those that are done ("Done"). They
  belong to the church's Google account, and the person who records can add files to
  the first.
- **A way in to Drive**, chosen with the church (below).

## Choosing the way in to Drive

`uv run kit provider drive` describes each. In short:

| Way | How it works | Choose it when |
| --- | --- | --- |
| `built-in` | The agent uses the connection to Google Drive that its own product gives it. | The agent's connection can download a full-length recording and move a file without asking a person each time. |
| `website` | The agent works in drive.google.com in a browser, signed in as the church. | The agent has a browser that stays signed in to the church's Google account. |
| `apps-script` | A small script in the church's own Google account lists, downloads and moves the files, and the kit asks it. Nobody watches, and nobody approves each move. | The week should run with nobody there, or the agent's own connection asks a person to approve every move. |

The script needs no key made in Google Cloud and no change to how the church signs in.
It can touch the two folders and nothing else: list what is in the arrivals folder,
hand over a file from it, and move a file from it to the done folder. Its web address
is the only key.

Write the choice and the two folders, by their names, in `config/drive.toml`:

```toml
# config/drive.toml
way = "apps-script"
inbox = "Sermon uploads"
done = "Sermon uploads/Done"
```

Name the folders in words. A folder's address or id is the way into it, so it stays in the script and never goes
in the repository.

### Setting up the script

The agent can do all of this in a browser signed in as the church, with the person
there for the one approval Google asks for.

1. Signed in to the church's Google account, open script.google.com and make a new
   project. Name it "ChurchKit Drive".
2. Paste in `providers/drive/apps-script.gs` from the kit, the whole file, in place of
   what is there. Nothing else will do: a script written afresh can move a test file
   but cannot answer the kit's requests.
3. Put the two folders' ids at the top, where it says `ARRIVALS_FOLDER_ID` and
   `DONE_FOLDER_ID`. Each is the last part of the folder's address in Drive, after
   `/folders/`. They stay in the script, in the church's account.
4. **Prove the move.** Put a small file named `kit-test.txt` in the arrivals folder.
   In the editor, choose the function `testMove` and **Run**. Google asks to approve the
   script the first time: to see and move files in Drive, and to reach Drive's own web
   address. This is the person's approval: an agent asks for it in a word in the chat,
   and with the person's yes it can click through itself in its browser signed in as the
   church. Google then shows **Google hasn't verified this app**, because the script is
   the church's own and has never been sent to Google for review. That is expected:
   **Advanced**, then **Go to ChurchKit Drive (unsafe)**, then **Allow**. Google may also
   ask the church's account to sign in again ("Verify it's you"); that needs the person,
   in the agent's browser, and the agent waits until they are done. Then look in the done
   folder: the test file is there. Put it in the bin.
5. **Deploy**, **New deployment**, type **Web app**. Execute as: the church's account.
   Who has access: anyone. Deploy.
6. Copy the web app's address and keep it on the machine that runs the kit as
   `DRIVE_SCRIPT_URL`, in `.env` or the machine's environment ([Settings](settings.md),
   "Keys"). Write how it was made in `agent/setup.md`, and never the address itself.
   Never put the address in the chat: it is a key. An agent whose browser cannot hand
   text to its own machine can carry it in a private file in the church's Drive (named,
   say, "ChurchKit Drive address", shared with no one), read it there with its own Drive
   connection, and write it into `.env`. Every other machine that runs the work gets it
   the same way.
7. Run `uv run kit provider drive --check`. It asks the script which folders it knows
   and how many recordings are waiting, and changes nothing. Then confirm it:

   ```toml
   # config/drive.toml
   [setup]
   script_works = true
   ```

Anyone who has the address can do what the script does and nothing more, so keep it as a
key. If it ever leaks, deploy again for a new address, and change `DRIVE_SCRIPT_URL`.

A file is handed over in parts of 8 MB, one after another, so a full recording takes a
few minutes to arrive.

### With the agent's connection or a browser

Choose `built-in` or `website`, and do the check its instructions describe with a person
watching: fetch a recording, and move a test file to the done folder. Then confirm it,
and write what was learned in `resources/drive/notes.md`:

```toml
# config/drive.toml
[setup]
trial = true
```

A connection that asks a person to approve every move will stop the week at the `file`
step until someone does. If that is not what the church wants, choose `apps-script`.

## Set it up

```sh
cp flows/examples/from-drive.toml flows/weekly.toml
uv sync --extra transcribe --extra services      # add --extra gpu on a machine with an NVIDIA card
uv run kit flows write
```

Make the posting steps fit the church as
[Automate the whole week](automate-the-week.md#set-it-up) says. The first step takes a
sermon's date from the file's name when it holds one (`2026-03-08 Sunday.mp3`), and
otherwise from `date_when_missing`, which the example sets to the Sunday just gone. The kit then says
that the date is a guess. When a sermon is already begun and waiting for its recording, on
that Sunday or another day, it asks which sermon this is. For a church with one regular preacher, `speaker` in `config/take-from-storage.toml` names
them on every recording taken in; a person can still give another with `uv run kit set`.

A recording taken in and not yet filed away is left out of the next look in the folder.
Once it is filed it is no longer there, so next week's file may have the same name
("Sunday service.mp3"): the kit tells recordings apart by what is in them, and the same
file uploaded twice is never begun twice. When several are waiting, the newest is taken
first; files uploaded together are taken by the date in their names, then by name.

Then `uv run kit check`, and the week:

```sh
uv run kit start weekly      # takes in the newest recording waiting in the folder
uv run kit go                # every step code can do
uv run kit next              # what is waiting, and for whom
```

`start` with nothing new in the folder takes nothing in and says so. A schedule can run
it each Sunday afternoon ([Running it on a schedule](on-a-schedule.md)).

## When something goes wrong

- **The script answers 404, or a page instead of an answer.** It was deployed again at a
  new address, or needs approving again: open it in the script editor and run it once.
  The step becomes the agent's, with the repair and any other way the church set up to
  fall back on ([Providers and ways in](providers-and-ways-in.md#when-a-way-in-fails)).
- **"It may have been filed already."** The recording is not in the arrivals folder.
  Look in the done folder; if it is there, say so, with the time: `uv run kit set SERMON filed '{"at": "2026-03-08T14:05:00-06:00"}'`.
- **A recording dropped twice under two names** is two recordings to the kit. Delete
  the second from the folder before `start`, or hide the second sermon afterwards
  ([Fixing things](fixing-things.md)).
