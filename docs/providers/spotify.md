# Spotify

Spotify for Creators, where the church's podcast is hosted and each sermon goes up as an
episode. Spotify also publishes the show's feed, the public list of episodes that every
other podcast app reads, and the sermon website plays a sermon's sound from the address
the feed gives its audio file.

## Which way in to choose

There is one: **`website`**. Spotify gives a program nothing to upload an episode
through, so the agent uploads at Spotify for Creators in a browser signed in to the
church's account. Nothing to set up but that sign-in.

## What to have ready

- **A Spotify account that belongs to the church,** made with the church's own mailbox or
  its Google account, not a person's own.
- **The show,** made at https://creators.spotify.com, with its name, a picture and a
  short description. The agent can make it with the person.
- **A browser the agent can use** that stays signed in to that account and can choose a
  file to upload.

## What to ask your agent to do

> Set up Spotify for our church's sermons, as the page for the `spotify` provider says
> (https://solafide.dev/church-kit/providers/spotify/). Make the show if there is none,
> do the trial episode with me watching, and turn on the feed once the first episode is
> out.

For the agent:

1. **Sign in** at https://creators.spotify.com with the church's account. With the
   church's Google account, "Continue with Google" and the person's password in the
   Google page is all it takes. Where the browser has the church's Spotify password
   saved, **Log in with a password** is the dependable choice: a code sent by email
   often does not arrive in time.
2. **Confirm the account's email.** Spotify sends a "Confirm your email address" message
   to the account's mailbox when the account is made. Until it is clicked, Spotify does
   not let the show publish episodes or be sent to other podcast apps. Open it from the
   church's mailbox, or ask the person to.
3. **Make the show** if there is none, and write its name as `show` in
   `config/spotify.toml`.
4. **Choose what goes up**, with the church: `send = "audio"` (the recording's sound) or
   `"video"`.
5. **The trial episode.** Post one sermon with the person watching
   (`providers/spotify/website.md` has every screen). A draft or an unpublished episode
   keeps it from the public. When the church has seen it, write `trial_post = true` under
   `[setup]` in `config/spotify.toml`.
6. **The feed.** Spotify turns the show's RSS feed on only after its first episode is
   published. Then, in the show's settings, find the RSS feed's address, and write it as
   `feed` in `config/podcast.toml` ([A podcast's feed](podcast.md)). With
   `also_feed = true` (the default) the agent reads the feed after each post and brings
   back the address of the sermon's audio file, which is what the website plays.

```toml
# config/spotify.toml
way = "website"
show = "Grace Chapel Sermons"
send = "audio"
also_feed = true
```

```toml
# config/podcast.toml
feed = "https://example.org/the-shows-feed.xml"
```

So one sermon can have two copies in its `media`: `spotify`, the episode's page, written when it is
posted; and `podcast`, the feed's entry with the audio file. If the feed has not caught
up when the episode is posted, the step hands back `spotify` alone, and the next run of
`import-podcast` adds the rest. The step is done either way: the feed never holds back
the steps after it.

## What only a person can do

- Type the church account's password, or the Google password, into the sign-in page.
- Click the email confirmation, if the agent cannot read the church's mailbox.
- Say the trial episode is right.

## Traps

- **No feed address yet.** A new show has no RSS feed until its first episode is
  published. Publish the first sermon, then turn the feed on and write its address.
- **The account's email not confirmed.** Spotify holds back publishing until it is.
- **Signing in with a person's own Google account** reaches that person's shows, not the
  church's.
- **A video Spotify refuses.** Its key frames must be less than 15 seconds apart. The
  kit's `make-video` puts one every 10 seconds; a video made another way may need making
  again.
- **The feed lags.** A new episode can take up to an hour to appear in it. That is
  expected; the next import fills it in.

## Reference

This part is written from `providers/spotify/provider.toml` by `uv run kit reference`. `uv run kit provider spotify` prints the same, with the way in this church chose and what is still to set up.

The provider is `spotify`. Spotify for Creators, where the church's podcast is hosted and each sermon is put up as an episode. Spotify also publishes the podcast's feed, which other podcast apps read.

### What it gives

**Publishing** (`posting`). Putting a sermon up where people watch or listen, or finding one put up already, and bringing back its link.

- **`posting.post`:** Put the sermon up as an episode of the church's show, with its title, words and art. Hands back: The post: `at` (the place), `id_there` (the episode's id), `url` (the episode's page) and `when` it went up, with its zone. With `also_feed`, a copy of the recording at `podcast` as well (`media`), once the feed shows the episode.
- **`posting.find`:** Look in the place for this sermon's post, made by hand or by an earlier try, and bring back its link. Nothing is put up. Hands back: The post that was found: `at` (the place), `id_there`, `url` and `when`, or nothing when it is not there.

### Ways in

In the order they are preferred. The church chooses one, as `way` in `config/spotify.toml`, and may list others it has set up and checked as `fallback`.

- **`website`** (instructions for the agent, in `providers/spotify/website.md`). The agent uploads in a browser, at Spotify for Creators, signed in to the church's account. Spotify offers a program no way to upload an episode, so this is the way in. *Needs:* A browser the agent can use that stays signed in to the church's Spotify account, and that can choose a file to upload.
  - Set-up: The agent has posted an episode once as a trial, and the church has seen it. Post one sermon as a trial, show the church, and write what you learned in resources/spotify/notes.md.

### Settings

In `config/spotify.toml`, beside `way` and `fallback`:

| Setting | What it is | Unless the church says otherwise |
| --- | --- | --- |
| `show` | The church's show, by its name, so the agent can tell it is in the right one. | `""` |
| `send` | What goes up as the episode: "audio" (the recording's sound) or "video" (Spotify shows video where it can and plays the sound elsewhere). | `"audio"` |
| `also_feed` | After posting, also read the show's own feed and bring back the episode's entry there (the address of its audio file), filed under the place `podcast`. The website plays a sermon's sound from that address. The feed's address is the `podcast` provider's setting `feed`, in config/podcast.toml. | `true` |
