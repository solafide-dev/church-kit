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
