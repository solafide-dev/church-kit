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
- **There may be videos on the channel you don't recognize.** Look through them before you change anything. Only change one if the church says so, and make it private instead of deleting it.
- **Importing doesn't work from an online server.** YouTube blocks it. Import from a computer at home or
  in the church office.
- **A certificate error** from `yt-dlp` on an agent's machine behind a proxy: yt-dlp
  does not read `SSL_CERT_FILE`, so the machine's proxy certificate has to be added to
  the certificate bundle inside the kit's `.venv`. `uv sync` makes the `.venv` again and
  undoes it: write the fix in `agent/setup.md`, where the repair job sends the agent, and
  what the error looks like in `resources/youtube/notes.md`.
- **Don't mix up `playlist` and `import_from`.** New sermons get added to `playlist`. Past sermons come in from `import_from`.
