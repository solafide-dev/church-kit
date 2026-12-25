# A podcast's feed

Any podcast, read through its feed. Every podcast host publishes one: a public address
that lists each episode with its title, date, words and audio file. The kit reads it to
bring sermons the church has already posted into its data, and the website plays each
sermon's sound from the audio file's address there.

To post an episode, go through the host ([Spotify](spotify.md) has a provider).

## Which way in to choose

There is one, **`feed`**, a program, and it needs no choosing. The feed and its audio
files are public, so there is no account, no key and nothing to sign in to.

## What to have ready

The feed's address. A podcast host shows it in the show's settings, as the RSS feed. On
Spotify for Creators it exists only once the show's first episode is published.

## What to ask your agent to do

> Find our podcast's feed address and bring our past sermons in from it, as the page for
> the `podcast` provider says (https://solafide.dev/church-kit/providers/podcast/).

For the agent:

1. Find the address in the host's settings, or ask the person which host it is and look
   there with them.
2. Write it as `feed` in `config/podcast.toml`. It is held once: Spotify's `also_feed`
   and `import-podcast` both read it from there.
3. Bring one sermon in first, as [A website from what you already post](../website-from-posts.md)
   says, and look at it with the person before the rest.

```toml
# config/podcast.toml
way = "feed"
feed = "https://example.org/the-shows-feed.xml"
```

## What only a person can do

Nothing, once the address is known. Finding it may need the person signed in to the
podcast host.

## Traps

- **A show page is not a feed.** An address on Spotify or Apple Podcasts that opens a
  page for people is not the feed. The feed is a page of XML, and usually ends in `.xml`,
  `/rss` or `/feed`.
- **A new episode is not in the feed yet.** Hosts can take up to an hour. The next import
  picks it up.
- **Moving host.** A new host gives a new feed address. Change `feed`, and the sermons
  already brought in keep their records.

## Reference

This part is written from `providers/podcast/provider.toml` by `uv run kit reference`. `uv run kit provider podcast` prints the same, with the way in this church chose and what is still to set up.

The provider is `podcast`. Any podcast, read through its feed: the public address every podcast host publishes, which lists each episode with its audio file. It is how sermons that are already posted to a podcast are brought in, whichever host the church uses. Nothing can be posted through a feed; posting is the host's own provider (Spotify has one).

### What it gives

**Importing** (`importing`). Bringing in sermons that are already posted somewhere: the list of what is there, and each one's recording.

- **`importing.list`:** Fetch the feed (`feed`) as it stands now. Hands back: The feed itself, for a tool to read the episodes from.
- **`importing.fetch`:** Download one episode's audio file to this machine. Hands back: The path of the downloaded file.

### Ways in

In the order they are preferred. The church chooses one, as `way` in `config/podcast.toml`, and may list others it has set up and checked as `fallback`.

- **`feed`** (a program). The kit fetches the feed's address, and an episode's audio file from the address the feed gives. Both are public, so there is nothing to sign in to. *Needs:* The feed's address, for listing. A podcast host shows it in the show's settings, as the RSS feed.

### Settings

In `config/podcast.toml`, beside `way` and `fallback`:

| Setting | What it is | Unless the church says otherwise |
| --- | --- | --- |
| `feed` | The address of the podcast's feed. A podcast host shows it in the show's settings, as the RSS feed. Spotify's `also_feed` reads the same address. | `""` |
