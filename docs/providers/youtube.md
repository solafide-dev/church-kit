# YouTube

The church's YouTube channel. The kit does two things with it: it **publishes** each
sermon's video there, with its title, words, picture and subtitles, and [clips](../clips.md) of it as Shorts; and it **imports**
sermons the church has already posted, from a playlist or the whole channel, so they
get transcripts, summaries and a page on the website.

## Which way in to choose

**For publishing,** there are two:

- **`website`.** The agent uploads in YouTube Studio, in a browser signed in to the
  church's Google account. Nothing to set up but that sign-in. This is the usual choice.
- **`built-in`.** The agent's own product's connection to YouTube. Few can upload a
  video and set its title, description, thumbnail, captions and who can see it; check
  before choosing it.

**For importing,** there is one, **`yt-dlp`**, a free program the kit installs. It sees
only what anyone could see, so there is no account and nothing to sign in to, and it
needs no choosing: a church that publishes by the website still imports by `yt-dlp`.

## What to have ready

- **The church's Google account,** and a person who can sign in to it. A Google account
  already has a YouTube channel of its own, named after the account. If the church has
  no channel yet, that one can become the church's: rename it, and give it a handle
  (`@yourchurch`) in YouTube Studio, **Customization**, **Profile**. No second channel
  needs making.
- **A browser the agent can use** that stays signed in to that account and can choose a
  file to upload.
- **A verified channel,** for most churches. A channel that has not verified a phone
  number cannot put up a video longer than 15 minutes, and cannot set a custom
  thumbnail. Most sermons are longer. Verifying is a code YouTube sends to a phone, so a
  person at the church does it, once: YouTube Studio, **Settings**, **Channel**,
  **Feature eligibility**, **Intermediate features**, **Verify phone number**. Then write
  `verified = true` under `[setup]` in `config/youtube.toml`.
- **For importing:** the address of the playlist of sermons, or of the channel. A
  channel's address brings in its videos and its past live streams. And a home or office
  connection: YouTube refuses requests for a video's details, and downloads, from GitHub
  and other hosted servers.

## What to ask your agent to do

> Set up YouTube for our church, as the page for the `youtube` provider says
> (https://solafide.dev/church-kit/providers/youtube/). Look at the channel first and
> tell me what is there before you change anything.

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

A clip of a sermon ([Clips](../clips.md)) is an upright video of three minutes or less, and YouTube makes that a
**Short** by itself. It is uploaded like any video, by the same way in; nothing more is set up, and the channel need not
be verified for it.

- **A link in its words does not open.** The one that does is **Related video**, which can lead to the whole
  sermon. YouTube offers it to a channel that has its advanced features.
- **A trial of its own:** one clip that only people with the link can see. When the church has seen it, write
  `trial_clip = true` under `[setup]` in `config/youtube.toml`.

## What only a person can do

- Type the Google password, and approve the sign-in on their phone if Google asks.
- Verify the channel's phone number with the code YouTube sends.
- Say yes to any change to the channel itself: its name, handle, picture or banner.
- Look at the trial post.

## Traps

- **"Processing abandoned: Video is too long".** The channel is not verified and the
  video is over 15 minutes. The upload stays in Studio as a draft; it is not posted.
  Verify the channel, delete nothing without the person's word, and post again.
- **"To add custom thumbnails, verify your phone number".** The same: an unverified
  channel. The video can go up without it.
- **"Is this video made for kids?"** YouTube will not save a video's visibility until
  this is answered. A sermon is not (`made_for_kids = false`).
- **Subtitles grayed out** while a video is still uploading. Finish, then add them on the
  video's own **Subtitles** page.
- **A video the church did not post.** Before changing a channel, look at every video on
  it. Make one private rather than delete it, and only on the person's word.
- **Importing from a server.** `yt-dlp` lists a playlist anywhere, but YouTube refuses a
  video's details and downloads from hosted servers. Import from a computer at home or
  in the church office.
- **A certificate error** from `yt-dlp` on an agent's machine behind a proxy: yt-dlp
  does not read `SSL_CERT_FILE`, so the machine's proxy certificate has to be added to
  the certificate bundle inside the kit's `.venv`. `uv sync` makes the `.venv` again and
  undoes it: write the fix in `agent/setup.md`, where the repair job sends the agent, and
  what the error looks like in `resources/youtube/notes.md`.
- **`playlist` and `import_from` are different.** `playlist` is where a posted video is
  added; `import_from` is where past sermons are read from.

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
