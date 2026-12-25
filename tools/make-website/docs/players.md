# Listening and watching

A sermon's page plays the sermon from wherever the church posted it. The site stays small and free
to host, and the church's podcast host and YouTube channel still count every play.

## What a page can play from

Each sermon's data lists where its recording exists (`media`). A page can play one that is:

- **a sound file with an address of its own,** which is what a podcast feed gives each episode. The
  page shows an audio player, with a link to open the episode where the church posted it;
- **a YouTube video.** The page shows the YouTube player.

A sermon with neither can still be there to read, by its transcript.

When a post was taken down or made private, tell the page not to play it:

```sh
uv run kit set SERMON media '{"at": "youtube", "play": false}'
```

## Audio first, or video first

A sermon posted as audio and as video can be both listened to and watched:

```toml
# config/make-website.toml
player = "audio"      # which the page shows first: "audio" or "video"
switch = true         # offer a button for the other
```

A visitor's choice is remembered by their browser for the next sermon they open. With
`switch = false` the page shows only the first.

Clicking a sentence of the transcript, a topic's section or a Scripture reference plays
from that moment in whichever player is showing.

## When the video is of the whole service

Some churches post the sermon by itself as audio, and leave the video as the live stream
of the whole service. Each copy in the sermon's data says where the sermon is in it
(`sermon_bounds`), so a click on a sentence lands on the same words in either player. ChurchKit writes
this down when it cuts the sermon from the stream
([A sermon video out of the live stream](../../../docs/from-a-live-stream.md)). For a video of a whole
service that somebody else put up, say it yourself, in seconds:

```sh
uv run kit set SERMON media '{"at": "youtube", "url": "https://www.youtube.com/watch?v=abc123XYZ_0", "sermon_bounds": {"start": 1680, "end": 4370}}'
```

## Where people follow your sermons

```toml
# config/make-website.toml
listen_label = "Spotify"
listen_url = "https://open.spotify.com/show/your-show-id"
```

The footer of every page then says "Listen on Spotify", with that link, and a sermon's
audio player says "Open on Spotify" beside its link. Leave `listen_url` empty to hide the
footer link.
