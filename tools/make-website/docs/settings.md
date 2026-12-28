<!-- Written by `uv run kit reference` from this tool's tool.toml. Do not edit this page: change tool.toml and run that again. -->

# Every setting

The settings of `make-website`. Each has a default. A church changes one by writing it in `config/make-website.toml` at the top of its copy of ChurchKit. `uv run kit tool make-website` shows the settings in force, and `uv run kit check` refuses a setting that is misspelt or has the wrong kind of value.

| Setting | What it is | Default |
| --- | --- | --- |
| `title` | The website's name, shown in the browser tab and in link previews. | none: the church gives it |
| `url` | The website's full address, such as https://sermons.example.org. | none: the church gives it |
| `inside` | The address in your church's main website where the sermon pages go, such as https://yourchurch.org/sermons. Use this if your main website adds its own header, menu, footer, colors and fonts to them. ChurchKit then also makes the pages without a frame, in the folder `inside/` (docs/inside.md). Leave it empty if you don't need this. | `""` |
| `moved` | Set this to true when the sermon pages are in your main website, at `inside`, and you want people to find them there. Each old page at `url` then sends people to the new one. Only turn it on once the pages are there. ChurchKit checks first, and doesn't move anything until they are. | `false` |
| `looked` | If your main website blocks ChurchKit from checking it, open the address in `inside` in a browser. If the sermon pages are there, write the same address here, and `moved` can go ahead. It only counts for that one address, and only if ChurchKit can't check for itself. | `""` |
| `made_by` | Who builds and publishes the website. "github": a GitHub Action in your church's own repository does it whenever you save something the website shows. "agent": your agent does it, with the steps `make-website` and `send` in a flow, or with `uv run kit make website` and `uv run kit send website`. Only one of them does it, so they don't overwrite each other. | `"github"` |
| `readable` | Whether to show a sermon that has a title, a date and a transcript, but nowhere to play it yet. People can read the transcript, the Scripture, the summary and the topics, and find it in the lists and the search. If your flow has a pause, it has to be approved first. When you post the sermon, its page gets a player and keeps its address. Set it to false to only show sermons people can play. | `true` |
| `player` | Which one to show first if a sermon has both audio and video: "audio" or "video". | `"audio"` |
| `switch` | Whether to show a button to switch between audio and video. | `true` |
| `listen_label` | The name of the place where people can follow your sermons, such as "Spotify" or "YouTube". It shows up as "Listen on ..." at the bottom of the page, and as "Open on ..." next to the audio player. | `""` |
| `listen_url` | The address for listen_label. Leave it empty to hide the link at the bottom of the page. | `""` |
| `credit` | Whether to show "Created with the Sermon Indexer tool from solafide.dev" at the bottom of the page. | `true` |
| `bible` | The Bible shown on the site, and the ones used to spot Scripture read aloud. 'display' names a file in tools/make-website/bible/ and must be public domain or licensed for this use (never the ESV); 'display_name', 'display_abbreviation', 'display_url' and 'display_license' credit it; 'match' lists the translations compared with the transcript, which are never shown; 'link' is an optional link to read a passage elsewhere, with 'label', 'url' ({ref} becomes the reference, like "John+3:16") and 'note'. | see `uv run kit tool make-website` |
| `blocks` | Your own sections on each sermon's page. Each one shows one piece of the sermon's data, and needs a 'title' (the heading), a 'piece' (what to show: text, a list, a link as {url, label}, or a list of links) and 'after' (which part of the page it follows: "player", "scripture", "summary" or "transcript"; "summary" if you leave it out). If a sermon doesn't have that piece, its page doesn't show the section. | `[]` |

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
