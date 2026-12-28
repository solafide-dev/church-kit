# A podcast's feed

ChurchKit can import sermons from any podcast. Every podcast has a feed, a public web address that lists the episodes with
their titles, dates and audio files. ChurchKit reads that feed to bring in your past sermons. Your website plays each one straight from your podcast.

A feed only works in one direction. To post new episodes, use your podcast's own service ([Spotify](spotify.md), for example).

## Which way in to choose

There's only one, **`feed`**. The feed is public, so you don't need an account, a password or a key.

## What to have ready

Your podcast's feed address. Look for "RSS feed" in your podcast service's settings. On
Spotify for Creators, you won't have one until you publish your first episode.

## What to ask your agent to do

> Find our podcast's feed and bring in our past sermons from it, the way
> https://solafide.dev/church-kit/providers/podcast/ describes. Start with one so I can see it.

For the agent:

1. Find the address in the podcast host's settings, or ask the person which host they use and look
   there together.
2. Write it as `feed` in `config/podcast.toml`. Spotify's `also_feed`
   and `import-podcast` both read it from there.
3. Bring in one sermon first, as [A website from what you already post](../website-from-posts.md)
   says, and look at it with the person before you do the rest.

```toml
# config/podcast.toml
way = "feed"
feed = "https://example.org/the-shows-feed.xml"
```

## What only a person can do

Someone may need to sign in to the podcast service so your agent can find the address. After that, nothing.

## Traps

- **Your show's page isn't the feed.** If the address opens a normal web page on Spotify or Apple Podcasts, it's the wrong one. A feed
  usually ends in `.xml`, `/rss` or `/feed`.
- **A new episode can take up to an hour to show up in the feed.** The next import picks it up.
- **If you change podcast services,** you get a new feed address. Change `feed`. The sermons you already brought in stay as they
  are.

## Reference

This part is written from `providers/podcast/provider.toml` by `uv run kit reference`. `uv run kit provider podcast` prints the same, with the way in this church chose and what is still to set up.

The provider is `podcast`. Your podcast's feed, the public web address that lists every episode with its audio file. ChurchKit uses it to bring in sermons you've already posted, from any podcast service. It can't post new episodes. For that, use your podcast's own service, like Spotify.

### What it gives

**Importing** (`importing`). Bringing in sermons you've already posted: the list of what's there, and each recording.

- **`importing.list`:** Fetch the feed (`feed`) as it stands now. Hands back: The feed itself, for a tool to read the episodes from.
- **`importing.fetch`:** Download one episode's audio file to this machine. Hands back: The path of the downloaded file.

### Ways in

In the order they are preferred. The church chooses one, as `way` in `config/podcast.toml`, and may list others it has set up and checked as `fallback`.

- **`feed`** (a program). ChurchKit reads the feed and downloads the audio from it. Both are public, so there's nothing to sign in to. *Needs:* The feed's address. Look for "RSS feed" in your podcast's settings.

### Settings

In `config/podcast.toml`, beside `way` and `fallback`:

| Setting | What it is | Unless the church says otherwise |
| --- | --- | --- |
| `feed` | The address of your podcast's feed. Look for "RSS feed" in your podcast's settings. Spotify's `also_feed` uses the same address. | `""` |
