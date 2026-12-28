# The provider drive

Takes the newest recording from a folder in Google Drive, moves it when the sermon is done, and takes files that were made.

<!-- church: outside, git -->
```console
$ churchkit provider drive | grep -E '^  [a-z-]+ \((a program|instr)|^      \['
  built-in (instructions for the agent, providers/drive/built-in.md)
      [TO CONFIRM] The agent has fetched a recording and filed one through its built-in connection, and the church has seen the file land in the done folder
  website (instructions for the agent, providers/drive/website.md)
      [TO CONFIRM] The agent has fetched a recording and filed one in the browser, and the church has seen the file land in the done folder
  apps-script (a program)
      [TO DO] The script's address is available to this machine as DRIVE_SCRIPT_URL
      [TO CONFIRM] The script answers, and has moved a test file from the arrivals folder to the done folder
$ churchkit provider drive --check
No way in to Google Drive is chosen yet. Write `way = "..."` in config/drive.toml.
[exit 1]
```

| Action | Tool | `apps-script` | `built-in`, `website` |
| --- | --- | --- | --- |
| `storage.fetch` | `take-from-storage` | program | the agent |
| `storage.file` | `file-in-storage` | program | the agent |
| `delivery.send` | `send` | not served | the agent |

With `way = "apps-script"` nobody is chosen for `delivery.send`, since two ways are left for it. A step that sends to Drive then says that a way has to be chosen, and `way` holds only one.

## The way `apps-script`

`providers/drive/apps-script.gs` runs in the church's Google account. It knows two folders by their ids, which stand in the script and nowhere here. It lists the first, hands over a file from it in parts of 8 MB, and moves a file from it to the second. Anything else it refuses (`inArrivals`). **Whoever has its address can do these
things**: there is no other key.

1. `apps_script_storage_fetch` asks for the list, leaves out what was taken in and not filed yet, and takes the newest by its time, then by the date in its name.
2. It downloads the parts to `work/from-storage/`, and compares the size. A file that is short is deleted, and nothing is taken in. Broken off, it begins from the first byte again.
3. `take-from-storage` measures the file. The same recording twice is known by its fingerprint.
4. `apps_script_storage_file` moves by name. Two files of one name stop it.

One recording is taken at a time: the newest. Others that wait are not spoken of.

By the agent's ways, the file is to be at the place that the job names, with a note in `fetched.json`. The kit measures it in the same way.

## Who makes sure

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| A download that is not whole is not taken in (`apps_script_storage_fetch`) | To leave ids and links out of every file | Whether the script's address got to somebody else |
| The same recording begins no second sermon (`runner.same_recording`) | By its own ways: to move a file and never copy it | Whether more than one recording waits |
