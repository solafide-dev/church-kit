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
