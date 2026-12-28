# Spotify

ChurchKit can post each sermon to your podcast on Spotify for Creators. Spotify also publishes your podcast's feed, which other podcast apps use. Your sermon
website uses that feed to play the audio.

## Which way in to choose

There's only one, **`website`**. Spotify doesn't let outside programs upload episodes, so your agent uploads them in a browser, signed in to your
church's account.

## What to have ready

- **A Spotify account that belongs to the church.** Use the church's email address or
  Google account, not somebody's personal one.
- **A podcast on https://creators.spotify.com,** with a name, a picture and a
  short description. Your agent can set it up with you.
- **A browser your agent can use** that stays signed in and can upload files.

## What to ask your agent to do

> Set up Spotify for our sermons, the way https://solafide.dev/church-kit/providers/spotify/ describes. If we don't have a podcast yet,
> help me start one. Do a test episode while I watch, and turn on the feed after our first episode is out.

For the agent:

1. **Sign in** at https://creators.spotify.com with the church's account. If they use the
   church's Google account, choose "Continue with Google", and the person types the password on
   Google's page. If the browser has the church's Spotify password
   saved, choose **Log in with a password**. A code sent by email
   often doesn't arrive in time.
2. **Confirm the account's email.** When the account is made, Spotify sends a "Confirm your email address" message
   to its mailbox. Until someone clicks it, Spotify won't
   publish episodes or send the show to other podcast apps. Open it from the
   church's mailbox, or ask the person to.
3. **Make the show** if there isn't one, and write its name as `show` in
   `config/spotify.toml`.
4. **Ask what they want to post:** `send = "audio"` (sound only) or
   `"video"`.
5. **Do the trial episode.** Post one sermon with the person watching
   (`providers/spotify/website.md` has every screen). Keep it as a draft or an unpublished episode
   so the public doesn't see it. When the church has seen it, write `trial_post = true` under
   `[setup]` in `config/spotify.toml`.
6. **Turn on the feed.** Spotify only makes the RSS feed after the show's first episode is
   published. Then find the feed's address in the show's settings, and write it as
   `feed` in `config/podcast.toml` ([A podcast's feed](podcast.md)). With
   `also_feed = true` (the default), you read the feed after each post and bring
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

One sermon can have two entries in its `media`: `spotify`, the episode's page, and `podcast`, the feed's entry with the audio file. If the feed isn't up to date yet
when the episode is posted, the step hands back `spotify` alone, and the next run of
`import-podcast` adds the rest. The steps after it don't have to wait.

## What only a person can do

- Type the password for the church's Spotify or Google account on the sign-in page.
- Click the confirmation email, if the agent can't read the church's mailbox.
- Approve the test episode.

## Traps

- **There's no feed address yet.** A new podcast doesn't get one until its first episode is
  published. Publish the first sermon, then turn on the feed and write down its address.
- **The email address isn't confirmed.** Spotify won't publish anything until it is.
- **Someone signed in with a personal Google account.** That opens that person's podcasts, not the
  church's.
- **Spotify refuses the video.** Its key frames have to be less than 15 seconds apart. ChurchKit's
  own `make-video` puts one every 10 seconds, but a video made some other way may have to be made
  again.
- **The new episode isn't in the feed yet.** It can take up to an hour. The next import picks it up.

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
