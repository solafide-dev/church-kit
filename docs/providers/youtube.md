# YouTube

ChurchKit can post each sermon to your YouTube channel, with its title, description, thumbnail and captions. It can post
[clips](../clips.md) as Shorts, too. It can also **import** sermons you've already posted, so they
get transcripts, summaries and a page on your website.

## Which way in to choose

**To post,** there are two:

- **`website`.** Your agent uploads videos in YouTube Studio, in a browser signed in to the
  church's Google account. Most churches use this one, since all you have to do is sign in.
- **`built-in`.** Your agent's own connection to YouTube. Most of these can't upload a
  video and also set its title, description, thumbnail, captions and visibility, so check
  before you choose it.

**To import,** there's only one, **`yt-dlp`**, a free program that ChurchKit installs. It only sees
public videos, so you don't have to sign in. You don't need to choose it. It works no matter how you post.

## What to have ready

- **Your church's Google account,** and someone who can sign in to it. If you don't have a YouTube channel yet, you can use the one that comes with that
  account. Rename it, and give it a handle
  (`@yourchurch`) in YouTube Studio, **Customization**, **Profile**.
- **A browser your agent can use** that stays signed in and can upload files.
- **A verified channel.** Until you verify a phone
  number, YouTube won't accept videos longer than 15 minutes or custom
  thumbnails, and most sermons are longer than that. YouTube sends a code to a phone, so someone
  at your church has to do this once: YouTube Studio, **Settings**, **Channel**,
  **Feature eligibility**, **Intermediate features**, **Verify phone number**. Then write
  `verified = true` under `[setup]` in `config/youtube.toml`.
- **To import:** the address of your sermon playlist or your channel. If you use the
  channel, you get all its videos and past livestreams. You also need a home or office
  internet connection, because YouTube blocks downloads from GitHub
  and most online servers.

## What to ask your agent to do

> Set up YouTube for our church, the way https://solafide.dev/church-kit/providers/youtube/ describes. Look at our channel first, and
> tell me what's there before you change anything.

For the agent:

1. **Sign in** at https://studio.youtube.com with the church's Google account. The
   person types the password into Google's page.
2. **Look before you change.** Note the channel's name, handle, picture, banner and
   videos. YouTube Studio can open on an identity with no channel and offer to create
   one; never create one, switch to the church's. Rename or change nothing without the
   person's yes.
3. **Write the settings** with the person:

   ```toml
   # config/youtube.toml
   way = "website"
   channel = "Grace Chapel, youtube.com/@gracechapel"
   visibility = "public"          # "unlisted" or "private" for the trial
   playlist = ""                  # a playlist each new sermon is added to, by its address
   import_from = ""               # the playlist or channel past sermons come in from, or one video
   altered = false
   ```

4. **Altered or synthetic content.** YouTube asks of every upload whether a voice, a face
   or a scene was made or changed so that it seems real. A sermon recorded as it was
   preached is not: leave `altered` false. A church whose recordings are made with a
   made-up voice, such as test sermons, sets `altered = true`, and the agent answers yes
   and adds `altered_note` as the last line of the description. One sermon alone is
   marked with `uv run kit set SERMON ai_content true`.
5. **Verification.** Ask the person to verify the channel's phone number, as above, and
   write `verified = true` under `[setup]`. Until it is written, `uv run kit check` says
   what the channel cannot take, and each posting job opens by saying so: a sermon over 15
   minutes is not uploaded (YouTube would take it and then abandon it as "Video is too
   long", leaving a draft), and one that is shorter goes up with its own first frame in
   place of the picture.
6. **The trial post.** Set `visibility = "unlisted"`, post one sermon with the person
   watching, show them, and put `visibility` back. Write `trial_post = true` under
   `[setup]`. ([Posting your sermons](../publishing.md#the-trial-post))
7. **For importing,** run `uv sync --extra youtube`, write `import_from`, and bring one
   sermon in first ([A website from what you already post](../website-from-posts.md)).

## Clips

A [clip](../clips.md) is a vertical video of three minutes or less, so YouTube automatically makes it a
**Short**. There's nothing else to set up, and your channel doesn't have to be verified for it.

- **Links in a Short's description don't work.** Use **Related video** to send people to the full
  sermon. YouTube only offers it to channels with advanced features.
- **Try one first,** as an unlisted video that only people with the link can see. When the church has seen it, write
  `trial_clip = true` under `[setup]` in `config/youtube.toml`.

## What only a person can do

- Type the Google password, and approve the sign-in on their phone if Google asks.
- Verify the channel's phone number with the code YouTube sends.
- Approve any change to the channel itself, like its name, handle, picture or banner.
- Check the test post.

## Traps

- **"Processing abandoned: Video is too long".** Your channel isn't verified, and the
  video is over 15 minutes. It wasn't posted, but it's still in Studio as a draft.
  Verify the channel and post again. The agent asks before it deletes anything.
- **"To add custom thumbnails, verify your phone number".** Your channel isn't verified. The video can still go up without the thumbnail.
- **"Is this video made for kids?"** YouTube will not save a video's visibility until
  you answer this. For a sermon, the answer is no (`made_for_kids = false`).
- **You can't add captions while a video is still uploading.** Wait until it's done, and add them on the
  video's **Subtitles** page.
- **There may be videos on the channel you don't recognize.** Look through them before you change anything. Make a video private instead of deleting it.
- **Importing doesn't work from an online server.** YouTube blocks it. Import from a computer at home or
  in the church office.
- **A certificate error** from `yt-dlp` on an agent's machine behind a proxy: yt-dlp
  does not read `SSL_CERT_FILE`, so the machine's proxy certificate has to be added to
  the certificate bundle inside the kit's `.venv`. `uv sync` makes the `.venv` again and
  undoes it: write the fix in `agent/setup.md`, where the repair job sends the agent, and
  what the error looks like in `resources/youtube/notes.md`.
- **Don't mix up `playlist` and `import_from`.** New sermons get added to `playlist`. Past sermons come in from `import_from`.

## Reference

This part is written from `providers/youtube/provider.toml` by `uv run kit reference`. `uv run kit provider youtube` prints the same, with the way in this church chose and what is still to set up.

The provider is `youtube`. The church's YouTube channel, where a sermon's video is put up, and a clip of one as a Short.

### What it gives

**Publishing** (`posting`). Putting a sermon up where people watch or listen, or finding one put up already, and bringing back its link.

- **`posting.post`:** Put the sermon's video up on the church's channel with its title, words, picture and captions. Hands back: The post: `at` (the place), `id_there` (the video's id), `url` (its address) and `when` it went up, with its zone.
- **`posting.find`:** Look in the place for this sermon's post, made by hand or by an earlier try, and bring back its link. Nothing is put up. Hands back: The post that was found: `at` (the place), `id_there`, `url` and `when`, or nothing when it is not there.
- **`posting.clip`:** Put a clip of a sermon, a short upright video, up on the church's channel with its title and words. YouTube makes an upright video of three minutes or less a Short by itself. Hands back: The post: `at` (the place), `id_there` (the video's id), `url` (its address) and `when` it went up, with its zone.
- **`posting.find-clip`:** Look in the place for this clip, put up by hand or by an earlier try, and bring back its link. Nothing is put up. Hands back: The post that was found: `at` (the place), `id_there`, `url` and `when`, or nothing when it is not there.

**Importing** (`importing`). Bringing in sermons that are already posted somewhere: the list of what is there, and each one's recording.

- **`importing.list`:** List the videos in the playlist or channel the church imports from (`import_from`), with the details of each one not already known: its title, when it went up, its description, length and thumbnail. Private, deleted, members-only, upcoming and live videos are counted and left out. Hands back: `listed` (the id of every video there), `videos` (for each new one: `id`, `title`, `url`, `published` or only its `day`, `description`, `duration` in seconds, `picture`), `skipped` (how many, by reason), `left` (new videos not asked about because YouTube refused) and `held` (left for later by a limit).
- **`importing.fetch`:** Download one video to this machine: its sound alone, or its picture and sound. Hands back: The path of the downloaded file.

### Ways in

In the order they are preferred. The church chooses one, as `way` in `config/youtube.toml`, and may list others it has set up and checked as `fallback`.

- **`built-in`** (instructions for the agent, in `providers/youtube/built-in.md`; for publishing only). The agent uploads through a connection to YouTube that its own product gives it. *Needs:* An agent whose product has a connection to YouTube that can upload a video and set its title, description, thumbnail, captions and who can see it. Few do.
  - Set-up: The agent has posted to YouTube once as a trial by its built-in connection, and the church has seen it. Post one sermon as a trial, set so that only people with the link can see it, show the church, and write what you learned in resources/youtube/notes.md.
  - Set-up: The channel is verified, so it can put up a video longer than 15 minutes and a custom thumbnail. A channel that has not verified a phone number cannot put up a video longer than 15 minutes (YouTube takes it and then abandons it as "Video is too long") or set a custom thumbnail. In YouTube Studio: Settings, Channel, Feature eligibility, Intermediate features, Verify phone number. YouTube sends a code to the phone, so a person at the church does it. Then write verified = true under [setup] in config/youtube.toml.
  - Set-up: A clip has been posted to the channel once as a trial by the agent's built-in connection, and the church has seen it. Post one clip as a trial, set so that only people with the link can see it, and show the church. Then set who can see it as the church has it.
- **`website`** (instructions for the agent, in `providers/youtube/website.md`; for publishing only). The agent uploads in a browser, in YouTube Studio, signed in to the church's channel. *Needs:* A browser the agent can use that stays signed in to the church's Google account, and that can choose a file to upload. Nothing else to set up.
  - Set-up: The agent has posted to YouTube once as a trial in the browser, and the church has seen it. Post one sermon as a trial, set so that only people with the link can see it, show the church, and write what you learned in resources/youtube/notes.md.
  - Set-up: The channel is verified, so it can put up a video longer than 15 minutes and a custom thumbnail. A channel that has not verified a phone number cannot put up a video longer than 15 minutes (YouTube takes it and then abandons it as "Video is too long") or set a custom thumbnail. In YouTube Studio: Settings, Channel, Feature eligibility, Intermediate features, Verify phone number. YouTube sends a code to the phone, so a person at the church does it. Then write verified = true under [setup] in config/youtube.toml.
  - Set-up: A clip has been posted to the channel once as a trial in the browser, and the church has seen it. Post one clip as a trial, set so that only people with the link can see it, and show the church. Then set who can see it as the church has it.
- **`yt-dlp`** (a program; for importing only). The kit reads YouTube with yt-dlp, a free program. There is no account and nothing to sign in to: it sees only what anyone could see. It is the way in for bringing sermons in, and needs no choosing. *Needs:* yt-dlp, installed with `uv sync --extra youtube`, and a home or office connection: YouTube refuses requests for a video's details, and downloads, from GitHub and other hosted servers. Listing a playlist works anywhere.
  - Set-up: The program that reads YouTube (yt-dlp) is installed. Run `uv sync --extra youtube` in the church's folder.

### Settings

In `config/youtube.toml`, beside `way` and `fallback`:

| Setting | What it is | Unless the church says otherwise |
| --- | --- | --- |
| `import_from` | For importing: the playlist or channel sermons are brought in from, by its address (a playlist's id will do). A channel's address brings in its videos and its past live streams, and one video's address that video alone. This is not `playlist`, the playlist a posted video is added to. | `""` |
| `pause` | For importing: seconds to wait between requests for videos' details, so YouTube does not refuse them. | `2.0` |
| `channel` | The church's channel, in words or by its public address, so the agent can tell it is in the right one. | `""` |
| `visibility` | Who can see the video once it is up: "public", "unlisted" or "private". | `"public"` |
| `playlist` | A playlist to add the video to, by its address. Leave empty for none. | `""` |
| `made_for_kids` | What to answer when YouTube asks whether the video is made for children. A sermon is not. | `false` |
| `altered` | What to answer when YouTube asks whether the video is altered or synthetic content, for every sermon the church posts: true for a church whose recordings are all AI-generated or altered, such as test sermons with a made-up voice. Leave it false for real sermons; a single sermon is marked with `uv run kit set SERMON ai_content true`. | `false` |
| `altered_note` | The line added at the end of the description of a video marked as altered or synthetic, so viewers are told too. | `"This video contains AI-generated or altered content."` |
