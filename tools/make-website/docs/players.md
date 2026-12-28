# Listening and watching

Your sermon website plays each sermon from the place you posted it, like your podcast or YouTube. That keeps the website free to run, and your podcast and
YouTube channel still count every play.

## What a page can play from

A page can play a sermon from:

- **your podcast,** or any other audio file with its own web address. The
  page shows an audio player and a link to the episode;
- **a YouTube video.** The page shows the YouTube player.

If a sermon has neither one, people can still read the transcript.

If you take a post down or make it private, tell the page not to play it:

```sh
uv run kit set SERMON media '{"at": "youtube", "play": false}'
```

## Audio first, or video first

If you post both audio and video, you choose which one people see first:

```toml
# config/make-website.toml
player = "audio"      # which the page shows first: "audio" or "video"
switch = true         # offer a button for the other
```

Each visitor's own browser remembers which one they picked. With
`switch = false`, the page only shows the first.

When someone clicks a sentence in the transcript, a topic or a Scripture reference, the player jumps to
that moment.

## When the video is of the whole service

Maybe your podcast has just the sermon, but your YouTube video has the whole service. ChurchKit keeps track of where the sermon is in each recording
(`sermon_bounds`), so a click on a sentence goes to the right place in either one. It
knows this when it cuts the sermon from your livestream
([A sermon video from your live stream](../../../docs/from-a-live-stream.md)). If you put up the video of the whole
service yourself, tell ChurchKit where the sermon starts and ends, in seconds:

```sh
uv run kit set SERMON media '{"at": "youtube", "url": "https://www.youtube.com/watch?v=abc123XYZ_0", "sermon_bounds": {"start": 1680, "end": 4370}}'
```

## Where people follow your sermons

```toml
# config/make-website.toml
listen_label = "Spotify"
listen_url = "https://open.spotify.com/show/your-show-id"
```

This adds a "Listen on Spotify" link at the bottom of every page, and an "Open on Spotify" link next to each
audio player. Leave `listen_url` empty to hide the
link at the bottom.
