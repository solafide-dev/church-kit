# Sermon Indexer

The Sermon Indexer builds a free website for your church's sermons. People can search every sermon, read along while
they listen, and browse by book of the Bible, topic or speaker.

It plays each sermon from the place you already post it, like your podcast or YouTube, so you don't have to move any recordings.
There's no server to run and nothing to pay for.

It comes with [ChurchKit](../../README.md), free software that helps an AI agent take on your church's weekly work. ChurchKit transcribes your
sermons and writes the summaries, and the Sermon Indexer turns them into a website. You don't have to use the rest of
ChurchKit. If you already post your sermons and just want the website, read
[Add it beside what your church already does](docs/beside-what-you-have.md).

## What people can do on it

- **Find a sermon.** The home page shows your newest sermons and a search box that searches every word of every
  transcript.
- **Listen and read along.** Each sermon has a player, a summary, topics and the full transcript. Click a sentence to play the sermon from
  there, or save the transcript as a PDF.
- **Look up a passage.** Click any Scripture reference to read it. The Scripture index lists the sermons from each book of
  the Bible, and every time a passage is mentioned.
- **Browse** by year, topic or speaker. A topic's page links straight to the part of a sermon that covers it.

You can also [add your own sections](docs/sections.md) to each sermon, like small group questions or a link to the handout, and
[show your newest sermon](docs/data.md#latestjson) on your church's main website.

## What you need

- **Sermons that are already online,** as a podcast or on YouTube.
- **A free GitHub organization** for your church. GitHub stores your church's private files and puts the
  website online.
- **ChurchKit.** An AI agent can set it up for you, or you can do it yourself at a command line.

## Getting started

| If you | Read |
| --- | --- |
| Want an AI agent to set it up | [Start here](../../docs/start.md), in ChurchKit's guides. Tell the agent you want the sermon website. |
| Only want the website, and don't want to change how your church posts | [Add it beside what your church already does](docs/beside-what-you-have.md) |
| Already use ChurchKit | Ask your agent to put your sermon website online. `uv run kit make website` builds it, and `uv run kit setup website` publishes it. |

## The documentation

The same guides are published at
[solafide.dev/sermon-indexer](https://solafide.dev/sermon-indexer/).

### Getting started

| Guide | What it covers |
| --- | --- |
| [Add it beside what your church already does](docs/beside-what-you-have.md) | Add the website without changing how anyone posts or asking for passwords. |
| [Putting it online](docs/online.md) | Publish the website, choose its address, keep it up to date, and take a sermon down. |

### Making it yours

| Guide | What it covers |
| --- | --- |
| [Making it look like your church](docs/look.md) | Set the theme, name, logo, colors, fonts and layout. |
| [Inside the church's own website](docs/inside.md) | Put your sermon pages in your main website, at an address like `yourchurch.org/sermons`, without breaking old links. |
| [Listening and watching](docs/players.md) | Choose between audio and video, and link to your podcast. |
| [Scripture on the site](docs/scripture.md) | Choose which Bible the website shows, and link to another translation. |
| [Sections of your own](docs/sections.md) | Add small group questions, a handout link or anything else to each sermon's page. |

### Reference

| Guide | What it covers |
| --- | --- |
| [The data it reads](docs/data.md) | Which sermons show up, what each piece of information adds, and `latest.json`. |
| [The pages without a frame](docs/form.md) | For the developer or agent who builds your church's main website. |
| [Every setting](docs/settings.md) | Each setting in `config/make-website.toml`, with its default. |

## What it costs

Nothing. The website is free on GitHub Pages. ChurchKit makes the transcripts and summaries on a computer you already have,
and it's free too.

## Scripture text

The website shows passages from the [Berean Standard Bible](https://berean.bible), which is
in the public domain. You can use the King James Version or the American Standard Version instead, and you can
link to another translation. The Sermon Indexer doesn't store, show or process copyrighted
translations such as the ESV.

## License

MIT, as ChurchKit is. Made by [solafide.dev](https://solafide.dev). If something does
not work as a guide says, please
[open an issue](https://github.com/solafide-dev/church-kit/issues).
