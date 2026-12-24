# ChurchTrac

ChurchTrac is where some churches plan their services: the order of each one, who leads
each line, and a library of songs with their words. The kit reads services from there, to make the bulletin and the
slides ([Orders of service](../orders-of-service.md)), and the songs, for the church's own library ([Songs](../songs.md)).
Nothing in ChurchTrac is touched by it. What changes there is read again; what a person changes here stays.

## Which way in to choose

There is one: **`website`**. ChurchTrac says its API is closed, so a program has no way
in to a service's outline. The agent reads it in a browser signed in to the church's
account. (The calendar feed ChurchTrac offers holds published events only, with no order
of service.)

## What to have ready

- **An account in ChurchTrac for the agent,** made by whoever runs the church's
  ChurchTrac, with access to Worship and to nothing else. The agent has no need to see
  people or giving.
- **A browser the agent can use** that stays signed in to that account.
- **The preacher, title and passage on the Sermon line.** The line has room for them and
  many churches leave it empty. With the preacher in **Led by** and the title and passage
  in the **memo** ("The Good Shepherd, John 10:1-18"), the sermon's own details come from
  the service, and nobody is asked for them.
- **The words in the song library,** with each song's copyright, or "Public domain". A song
  with no lyrics there has none on the screen, and one with no copyright line shows none.

## What to ask your agent to do

> Set up ChurchTrac for our orders of service, as the page for the `churchtrac` provider
> says (https://solafide.dev/church-kit/providers/churchtrac/). Read this Sunday's service
> with me watching, and show me each line so I can compare it.

For the agent:

1. **Sign in** with the person at the browser. They type the password.
2. **Name the services.** ChurchTrac's list holds rotas beside the services. Ask which
   names are services, and write them as `services` in `config/churchtrac.toml`.
3. **Read one service** by `providers/churchtrac/website.md`, and show the person each
   line. When they say it is right, write `read_once = true` under `[setup]`.
4. **Suggest the Sermon line** if it is empty, as above.

5. **Read the songs,** if the church wants its library here: the flow `songs`, with the tool `library-from-planner`.
   It takes about a page of reading for each song, once. Read again, only what changed is taken.

```toml
# config/churchtrac.toml
way = "website"
services = ["Sunday Worship", "Christmas Eve"]
```

## What only a person can do

- Make the agent's account and choose what it may see.
- Type the password into the sign-in page.
- Say the service that was read is right.

## Traps

- **A line's box has no Save, only Close,** and closing it may save. The agent never opens
  one.
- **A song's box is the same.** The agent has to open it to read the song, and leaves it by
  reloading the page, never by Close.
- **Rotas look like services** in the list. The outline tells them apart.
- **A copy goes stale.** Read the service again after it is changed in ChurchTrac, before
  the bulletin is printed.

## Reference

This part is written from `providers/churchtrac/provider.toml` by `uv run kit reference`. `uv run kit provider churchtrac` prints the same, with the way in this church chose and what is still to set up.

The provider is `churchtrac`. The church management system where the church plans its services: the order of service, who leads each line, and the song library with the words of the songs. The kit only reads it.

### What it gives

**Service planning** (`service-planning`). Where the church plans its services: the order of each one, and the words of its songs.

- **`service-planning.read`:** Read one service's order: its date, time and name, and each line as the church wrote it. Nothing is changed. Hands back: `date`, `time`, `name` and `lines`, in the shape of an order of service, with whatever is not there left out, and `source` with the service's own number in ChurchTrac.
- **`service-planning.songs`:** Read the words of the songs in a service from the song library, with their composers, copyright and CCLI number. Nothing is changed. Hands back: `song_words`: for each song, by its title in the service, its `verses`, and `key`, `tempo`, `order`, `composers`, `copyright` and `ccli` where the library has them.
- **`service-planning.library`:** Read songs from the song library, each as it is typed there, for the church's own library here. Nothing is changed. Hands back: A list with an object for each song: its `id` there, `title` and `lyrics` exactly as typed, and `key`, `tempo`, `composers`, `copyright`, `ccli`, `notes`, `tags`, `links` and `files` where the library has them.

### Ways in

In the order they are preferred. The church chooses one, as `way` in `config/churchtrac.toml`, and may list others it has set up and checked as `fallback`.

- **`website`** (instructions for the agent, in `providers/churchtrac/website.md`). The agent reads the service in a browser, signed in to the church's ChurchTrac account. ChurchTrac offers programs no way in, so this is the way. *Needs:* A browser the agent can use that stays signed in to the church's ChurchTrac account, with access to Worship and nothing more.
  - Set-up: The agent has read one service, and a person has compared it with ChurchTrac and found it right. Read the coming service with a person watching, show them each line, and write what you learned in resources/churchtrac/notes.md.

### Settings

In `config/churchtrac.toml`, beside `way` and `fallback`:

| Setting | What it is | Unless the church says otherwise |
| --- | --- | --- |
| `services` | Which entries in ChurchTrac's list are services, by their names there ("Sunday Worship"). The list also holds rotas, such as cleaning and nursery. Leave empty to have the agent tell them apart by their outlines. | `[]` |
