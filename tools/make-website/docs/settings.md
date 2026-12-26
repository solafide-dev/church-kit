<!-- Written by `uv run kit reference` from this tool's tool.toml. Do not edit this page: change tool.toml and run that again. -->

# Every setting

The settings of `make-website`. Each has a default. A church changes one by writing it in `config/make-website.toml` at the top of its copy of ChurchKit. `uv run kit tool make-website` shows the settings in force, and `uv run kit check` refuses a setting that is misspelt or has the wrong kind of value.

| Setting | What it is | Default |
| --- | --- | --- |
| `title` | The website's name, shown in the browser tab and in link previews. | none: the church gives it |
| `url` | The website's full address, such as https://sermons.example.org. | none: the church gives it |
| `inside` | The place in the church's own website where the sermon pages go, such as https://yourchurch.org/sermons, for a church whose website puts its own header, menu, footer, colours and fonts around them. The pages are then made for it as well, without a frame, in the folder `inside/` of what is made and sent (docs/inside.md). Leave it empty for none. | `""` |
| `moved` | The sermon pages are in the church's own website now, at `inside`, and people are to find them there. What is served at `url` then leads each old page to its new one. Turn it on only once the pages answer at `inside`: the kit asks first, and does not move while they are not there. | `false` |
| `looked` | The address in `inside`, written here as well once a person has opened it in a browser and seen the sermon pages there. It counts for that address alone. It is for a church whose own website does not let the kit ask, and lets `moved` go ahead then. Where the kit is told that the pages are not there, it changes nothing. | `""` |
| `made_by` | Who makes the website and sends it: "github" (a GitHub Action in the church's own repository, each time something the website is made from is saved) or "agent" (the church's agent, with the steps `make-website` and `send` in a flow, or the commands `uv run kit make website` and `uv run kit send website`). One of the two, so that they never overwrite each other: with "agent" the Action does nothing. | `"github"` |
| `readable` | Show a sermon that has a title, a date and a transcript but nowhere to play yet, as something to read: its page has the transcript, the Scripture, the summary and the topics, and no player, and it is in the lists, search, topics and Scripture pages like any other. It waits for any pause in its flow to be passed. When a place to play is added later, its page gains the player and keeps its address. Set it to false to show only sermons that can be played. | `true` |
| `player` | For a sermon that can be both listened to and watched, which the page shows first: "audio" or "video". | `"audio"` |
| `switch` | For a sermon that can be both listened to and watched, offer a button that changes to the other. | `true` |
| `listen_label` | The name of where people follow the church's sermons, such as "Spotify" or "YouTube". Shown as "Listen on ..." in the footer and "Open on ..." beside a sermon's audio player. | `""` |
| `listen_url` | The address that goes with listen_label. Leave empty to hide the footer link. | `""` |
| `credit` | Show the line "Created with the Sermon Indexer tool from solafide.dev" in the footer. | `true` |
| `bible` | The Bible shown on the site, and the ones used to spot Scripture read aloud. 'display' names a file in tools/make-website/bible/ and must be public domain or licensed for this use (never the ESV); 'display_name', 'display_abbreviation', 'display_url' and 'display_license' credit it; 'match' lists the translations compared with the transcript, which are never shown; 'link' is an optional link to read a passage elsewhere, with 'label', 'url' ({ref} becomes the reference, like "John+3:16") and 'note'. | see `uv run kit tool make-website` |
| `blocks` | Sections of the church's own on each sermon's page, each showing one piece of the sermon's data. Each is a table with 'title' (the heading), 'piece' (the piece it shows: text, a list, a link as {url, label}, or a list of links) and 'after' (the part of the page it follows: "player", "scripture", "summary" or "transcript"; "summary" when left out). A sermon without the piece does not get the section. | `[]` |

## The sermon data it reads

It reads these pieces of each sermon's data, and changes none of them.

| Piece | Its name | What it is |
| --- | --- | --- |
| Title | `title` | The sermon's title, as the church words it. |
| Date | `date` | The day it was preached or held, in the church's time zone. |
| Media | `media` | Everywhere the recording exists: a livestream, an episode, the original in a folder. Each says how long the whole file is and where the sermon is in it. |
| Speaker | `speaker` | Who preached. |
| Passage | `passage` | The Scripture passage the sermon is preached from. |
| Topical | `topical` | True when the sermon draws on several passages and is not preached from one. |
| Summary | `summary` | A short general write-up of what the sermon teaches, from the transcript only. |
| Description | `description` | The church's own words about the sermon, as it was posted. |
| Topics | `topics` | What the sermon as a whole is about, from the church's topic list. |
| Sections | `sections` | Stretches of the sermon that teach on a topic, with their times. |
| Transcript | `transcript` | What was said, as timed sentences. |
| Picture | `picture` | The sermon's picture: a slide or a thumbnail. |
| Where the sermon is | `sermon_bounds` | Where the sermon starts and stops in the recording, in seconds of the transcript. `of` is written by the kit alone. |
