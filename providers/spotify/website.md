Work in a browser, at https://creators.spotify.com, signed in to the church's Spotify
account. The church's show is: $show. If the account has more than one show, check the
one named at the top is the church's before you do anything.

If you are asked to sign in, stop and tell a person. Do not ask anyone to type a
password or a sign-in code into the chat. Where the browser has the church's password
saved, "Log in with a password" is the dependable choice: a sign-in code sent by email
often does not arrive in time for an agent, and signing in with a person's own Google
account does not reach the church's show.

Spotify is unlike the other places a sermon goes. There is no connection or program
that can upload an episode: the website is the only way in. And what you post here also
appears, some minutes later, in the show's feed, which is where the sermon's audio file
gets an address of its own.

## posting.post

What goes up is the church's choice: `$send`. With `audio`, upload the recording's
sound: if the recording is a video, upload its sound only, and never a made-up video of
a still picture. With `video`, upload the sermon's video when it has one, and the
recording otherwise.

What you will see, in order. Names of buttons change; the order has not.

1. **New episode** (on the show's home, or under Episodes). A page asks for a file.
   Choose it. The upload starts at once.
2. **Details.** Title and description: paste them exactly as given. **Episode art** or
   cover: upload the sermon's picture when it has one. Spotify crops art to a square,
   so the kit gives you a square copy of the picture (named in the material); upload
   that one, never the wide slide, whose title would be cut off at both sides. Leave the season and episode
   numbers empty unless the church's notes say otherwise. Content: not explicit.
3. **Publish date.** Choose "now". The wizard offers only now or a time to come, not
   a day that has passed.
4. **Review**, then **Publish**. Spotify must finish processing the file before it
   will publish, so wait for that here. With one browser, do the next place after
   this one, not at the same time.
5. **The sermon's date.** For a sermon preached before today, open the episode
   again from **Episodes**, then its **Details**, then **Schedule**. There a day that
   has passed is accepted: set the sermon's date and save. That date then shows on
   the episode's page and in the feed.

A video is refused when its key frames are 15 seconds or more apart. The kit's
`make-video` puts one every 10 seconds; a video made another way may need making again.

The episode's page opens, or it is at the top of Episodes. Its address is the `url`.
The episode's id is the last part of that address. Processing a video takes some
minutes; the page already exists.

**The feed.** The setting `also_feed` is `$also_feed`. When it is true: the show's feed
is `$podcast_feed` (the `podcast` provider's `feed`, in config/podcast.toml). After publishing, fetch the feed and find the item with this title. Hand back a second entry
in `posts`, with `at` as `podcast`, `media` as `podcast` and `when` it went up; and
`media` beside `posts`, with one entry: `id` and `at` as `podcast`, `kind` as `audio`,
`id_there` (the item's guid), `url` (the item's link) and `file_url` (the address in its
enclosure, beginning https://). The feed can take up to an hour
to show a new episode. If it is not there after a few minutes, hand back the `spotify`
entry alone and say the feed had not caught up: the next sync from the feed adds it.

## posting.find

Open **Episodes** and look for this sermon: the title given, from about the sermon's
date. A draft or a scheduled episode counts. If it is there, that is the episode: hand
back its page's address as the `url`, the last part of that address as the `id_there`, and
when it went up as `at`, and put nothing up. If it is not there, say so.

## Check

Open https://creators.spotify.com. You are in if you see the church's show named, its
episodes listed, and a **New episode** button. Change nothing.
