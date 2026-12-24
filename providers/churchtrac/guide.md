ChurchTrac is where some churches plan their services: the order of each one, who leads
each line, and a library of songs with their words. The kit reads a service from there
and makes the bulletin and the presentation from it. It never changes anything in
ChurchTrac: a change to the service is made there, and read again.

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

```toml
# config/churchtrac.toml
way = "website"
services = ["Sunday Worship", "Christmas Eve"]
```

## What only a person can do

- Make the agent's account and choose what it may see.
- Type the password into the sign-in page.
- Say the service that was read is right.
- Change anything in ChurchTrac.

## Traps

- **A line's box has no Save, only Close,** and closing it may save. The agent never opens
  one.
- **A song's box is the same.** The agent has to open it to read the song, and leaves it by
  reloading the page, never by Close.
- **Rotas look like services** in the list. The outline tells them apart.
- **A copy goes stale.** Read the service again after it is changed in ChurchTrac, before
  the bulletin is printed.
