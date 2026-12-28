If you plan your services in ChurchTrac, your agent can read them from there. ChurchKit uses the order of service to make your bulletin and slides
([Orders of service](../orders-of-service.md)), and it can bring in your songs for your song library ([Songs](../songs.md)).
It never changes anything in ChurchTrac.

## Which way in to choose

There's only one, **`website`**. ChurchTrac doesn't let outside programs connect, so your agent opens it in a web browser, signed in to
an account you give it. (ChurchTrac's calendar feed only has published events, not the order
of service.)

## What to have ready

- **A ChurchTrac account for your agent.** Whoever manages ChurchTrac at your church can make one. Give it access to Worship and nothing else. Your agent doesn't need to see
  your people or giving records.
- **A browser your agent can use** that stays signed in.
- **The preacher, title and passage on the Sermon line,** if you can. Put the preacher in **Led by** and the title and passage
  in the **memo** ("The Good Shepherd, John 10:1-18"). Then your agent doesn't have to ask anyone for them.
- **Lyrics and copyright for each song** in ChurchTrac's library. Write "Public domain" if it is. If a song has no lyrics there, your
  slides won't have any either.

## What to ask your agent to do

> Connect to ChurchTrac for our orders of service, the way https://solafide.dev/church-kit/providers/churchtrac/ describes.
> Read this Sunday's service while I watch, and show me each line so I can check it.

For the agent:

1. **Sign in** with the person at the browser. They type the password.
2. **Name the services.** ChurchTrac's list also has volunteer schedules in it. Ask which
   names are services, and write them as `services` in `config/churchtrac.toml`.
3. **Read one service** by `providers/churchtrac/website.md`, and show the person each
   line. When they say it's right, write `read_once = true` under `[setup]`.
4. **Suggest filling in the Sermon line** if it's empty, as above.
5. **Read the songs,** if the church wants its library here: the flow `songs`, with the tool `library-from-planner`.
   Each song is about a page of reading, once. When you read them again, only what changed comes in.

```toml
# config/churchtrac.toml
way = "website"
services = ["Sunday Worship", "Christmas Eve"]
```

## What only a person can do

- Make the agent's account and choose what it can see.
- Type the password on the sign-in page.
- Check that the service came in correctly.

## Traps

- **Don't open a line's box.** It has no Save button, only Close, and closing it may save a change. The agent never opens
  one.
- **Songs work the same way.** The agent has to open a song to read it, so it leaves by reloading the page and never presses
  Close.
- **Volunteer schedules look like services** in the list. A service has an order of service in it.
- **Read the service again before you print.** If someone changed it in ChurchTrac, ChurchKit still has the old one until your agent reads it
  again.
