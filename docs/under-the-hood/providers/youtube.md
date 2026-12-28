# The provider youtube

Posts sermons and clips by the agent, and reads a channel or a playlist by a program.

<!-- church: outside, git -->
```console
$ churchkit provider youtube | grep -E '^  [a-z-]+ \((a program|instr)'
  built-in (instructions for the agent, providers/youtube/built-in.md)
  website (instructions for the agent, providers/youtube/website.md)
  yt-dlp (a program)  <- THE WAY THIS CHURCH USES for importing
```

| Way | Serves |
| --- | --- |
| `built-in`, `website` | `posting`: by the agent |
| `yt-dlp` | `importing`: by a program |

So one `way` in the settings is for posting, and importing goes by `yt-dlp` without being chosen (`providers.chosen`).

## Posting

There is no program that posts. Before the job, `cautions` in `providers/youtube/provider.py` looks at what YouTube refuses a channel that is not verified: more than 15 minutes, and a picture of its own. It goes by the line `verified` under `[setup]`, and by the length of the recording. If the line is not there, **the job begins with
"Do not upload this sermon yet"**. The step is not stopped by it: an answer is taken all the same.

Who can see the video, the playlist, and whether it is marked as altered are settings whose values stand in the text. Nobody looks afterwards whether they were set.

## Importing

1. `sources` turns the setting `import_from` into addresses: a playlist, a channel's videos and streams, or one video.
2. The list is one request. Each video that is not known yet is one more, with `pause` seconds between.
3. What is private, deleted, for members, or still to come is counted and left out.
4. When YouTube refuses a machine, it stops, keeps what it has, and says how many are left. YouTube often refuses the addresses of data centers, by the text at the head of `provider.py`. That was not tried here.

`python:yt_dlp` in its set-up is fetched by the kit when it is first needed (`start.need`), if there is a network.

## Who makes sure

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| A video that is known is not asked about again (`yt_dlp_importing_list`) | To look in Studio before it posts | Who can see the video that was posted |
| The job warns before a long video, where the channel is not verified (`cautions`) | To mark what AI made | Whether `verified = true` is so |
|  | Never to create a channel |  |
