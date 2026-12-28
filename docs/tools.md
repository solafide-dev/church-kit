<!-- Written by `uv run kit reference` from each tool's tool.toml. Do not edit this page: change the tool and run that again. -->

# The tools

A tool does one [task](tasks.md). Every tool has a name of its own, and a flow's step names the exact tool that does it. Each tool says what it does, where it works best, what it costs, the settings it has, and the set-up it needs before it can run. `uv run kit tools` lists them with whether each is set up here, and `uv run kit tool NAME` shows one with the settings in force.

A tool's settings have defaults. A church changes one by writing it in `config/<tool>.toml`, and a flow's step can change it again for that step alone with `with = { ... }`. Files a tool needs from the church (a logo, a font, a design) go in `resources/<tool>/`. [Settings](settings.md) explains all three.

Most tools change a sermon's data. One called `make-...` reads it and makes something, such as the website, and `send` takes what was made to where it is needed: `uv run kit make website` and `uv run kit send website` do the same by hand.

A church can make tools of its own in `custom/tools/`, called with `custom-` in front of their names: [make your own](custom.md).

| Tool | Does | Who does it |
| --- | --- | --- |
| [clip-from-video](#clip-from-video) | Make a clip from the sermon's video | code |
| [cut-recording](#cut-recording) | Cut the recording to the sermon | code |
| [details-from-service](#details-from-service) | Take the sermon's details from the order of service | code |
| [fetch-recording](#fetch-recording) | Fetch the recording | code or the agent, by the provider's way in |
| [file-in-storage](#file-in-storage) | File the recording in the church's storage | code or the agent, by the provider's way in |
| [find-clips](#find-clips) | Find clips in a sermon | the agent |
| [find-post](#find-post) | Find the sermon's post in a place | code or the agent, by the provider's way in |
| [grab-frame](#grab-frame) | Grab a frame from the video | code |
| [hand-over](#hand-over) | Hand over the recording | a person |
| [hide-stream](#hide-stream) | Hide the live stream | the agent |
| [import-archive](#import-archive) | Import a folder of old recordings | code |
| [import-podcast](#import-podcast) | Import from a podcast feed | code or the agent, by the provider's way in |
| [import-youtube](#import-youtube) | Import from YouTube | code or the agent, by the provider's way in |
| [keep-what-was-sung](#keep-what-was-sung) | Keep what was sung | code |
| [level-audio](#level-audio) | Level the audio | code |
| [library-from-openlp](#library-from-openlp) | Take in songs from OpenLP | code |
| [library-from-planner](#library-from-planner) | Take in songs from the planning system | code or the agent, by the provider's way in |
| [make-bulletin](#make-bulletin) | Make the bulletin | the agent |
| [make-card](#make-card) | Make the sermon's card | the agent |
| [make-clip](#make-clip) | Make a clip from its sound | the agent |
| [make-openlp](#make-openlp) | Make a song file for OpenLP | code |
| [make-presentation](#make-presentation) | Make the slides | the agent |
| [make-subtitles](#make-subtitles) | Make subtitles from the transcript | code |
| [make-video](#make-video) | Make a video from the audio and the picture | code |
| [make-website](#make-website) | Sermon Indexer: the website | code |
| [plan](#plan) | Plan a sermon | a person |
| [post](#post) | Post the sermon to a place | code or the agent, by the provider's way in |
| [post-clip](#post-clip) | Post a clip to a place | code or the agent, by the provider's way in |
| [post-story](#post-story) | Post a clip as a story | code or the agent, by the provider's way in |
| [read-picture](#read-picture) | Read the sermon's details from its picture | the agent |
| [read-transcript](#read-transcript) | Read the transcript | the agent |
| [save](#save) | Save the church's work to its repository | code or the agent, by the provider's way in |
| [send](#send) | Send what was made to where it is needed | code or the agent, by the provider's way in |
| [service-from-a-person](#service-from-a-person) | Take an order of service from a person | the agent |
| [service-from-planner](#service-from-planner) | Take an order of service from the church's planning system | code or the agent, by the provider's way in |
| [service-from-saved-order](#service-from-saved-order) | Begin a service from a saved order | code |
| [songs-from-library](#songs-from-library) | Find the songs in the library | code |
| [songs-from-planner](#songs-from-planner) | Add the words of the songs | code or the agent, by the provider's way in |
| [take-from-storage](#take-from-storage) | Take in the newest recording from the church's storage | code or the agent, by the provider's way in |
| [take-in](#take-in) | Take in a recording | a person |
| [time-words](#time-words) | Time a clip's words | code |
| [transcribe](#transcribe) | Transcribe with Whisper | code |
| [who-is-preaching](#who-is-preaching) | Say who is preaching in a clip's video | the agent |
| [words-for-service](#words-for-service) | Add the words of the passages | code |
| [words-in-lines](#words-in-lines) | Put a clip's words in lines | the agent |
| [write-clip-posts](#write-clip-posts) | Write a clip's posts | the agent |
| [write-posts](#write-posts) | Write the posts | the agent |

## Tools that are code

They run with no agent and no person: `uv run kit go` runs them.

### <a id="clip-from-video"></a>Make a clip from the sermon's video

`clip-from-video`. Cuts the sermon's own video upright around the person who is preaching, and lays the clip's words over it as they are said, with the closing card, in the church's look. The frame stands still, and goes gently after a preacher who leaves the middle of it. It measures how large the preacher's face comes out, and whether it stays in the frame, and tells the person who is asked when it is too small to be worth watching on a phone, is cut through by the edge, or was not found.

- **Task:** [Cut a clip from video](tasks.md#cut-a-clip-from-video).
- **Works best for:** A church that films its sermons with a camera that is framed on the preacher. From one at the back of the room the preacher comes out small and soft.
- **Cost:** Free. About two minutes for a one-minute clip on four processors, before the words are drawn over it.

Settings (the church's go in `config/clip-from-video.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `camera` | "follow": the frame stands still while the preacher is in the middle of it, and moves with one who walks. "still": it never moves; it stands where they are most of the time. | `"follow"` |
| `closer` | How much closer the frame is than the whole height of the picture: 1 is the whole height, 1.5 is half as close again. Closer is larger and softer: a 1080p recording is made 1.8 times larger already at 1. One shot alone comes closer by `closer` in the answer of who-is-preaching. | `1.0` |
| `height` | How many pixels high the video is at the most, when it is fetched from YouTube. | `1080` |

Set-up:

- ffmpeg is installed. Install ffmpeg from ffmpeg.org, or with the machine's package manager (`winget install ffmpeg`, `brew install ffmpeg`, `apt install ffmpeg`).
- The programs that draw the words are installed. Run `uv sync --extra services --extra transcribe`, with any other extra this machine uses.

### <a id="cut-recording"></a>Cut the recording to the sermon

`cut-recording`. Trims a recording of a whole service down to the sermon, using the start and stop that were found in the transcript. The transcript and the topic sections are moved to match, so nothing has to be transcribed again, and each place that still holds the whole service is given the offset that keeps the website's times right there.

- **Task:** [Cut the recording](tasks.md#cut-the-recording).
- **Works best for:** A church that records or streams whole services and wants the sermon by itself.
- **Cost:** Free. A video is encoded again, which takes a few minutes to half an hour for an hour of video, depending on the machine.

Settings (the church's go in `config/cut-recording.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `lead_in` | Seconds to keep before the sermon's start. | `0.0` |
| `lead_out` | Seconds to keep after the sermon's end. | `0.0` |
| `copy` | Cut without encoding again. Much faster, but a video then starts at the nearest key frame before the sermon, which can be several seconds early. | `false` |

Set-up:

- ffmpeg is installed. Install ffmpeg from ffmpeg.org, or with the machine's package manager (`winget install ffmpeg`, `brew install ffmpeg`, `apt install ffmpeg`).

### <a id="details-from-service"></a>Take the sermon's details from the order of service

`details-from-service`. Reads the sermon's title, passage and speaker from the Sermon line of the order of service on its date, so that nobody has to be asked for them. What a person gave the sermon is never replaced.

- **Task:** [Read sermon details from the service](tasks.md#read-sermon-details-from-the-service).
- **Works best for:** A church whose order of service says who preaches, on what passage, and under what title.
- **Cost:** Free. Instant.

Settings (the church's go in `config/details-from-service.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `service` | Which service the sermon is from, by its name, when two on one day have different sermons. A church whose sermons are always from one of them names it here; otherwise the kit asks each time. | `""` |

### <a id="grab-frame"></a>Grab a frame from the video

`grab-frame`. Saves one frame of the sermon's video as its picture. Useful when the video opens on a slide that shows the title, speaker and passage, for a step that reads them.

- **Task:** [Grab a frame](tasks.md#grab-a-frame).
- **Works best for:** A church whose video shows a title slide at a known moment.
- **Cost:** Free. Takes a second.

Settings (the church's go in `config/grab-frame.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `at` | How far into the video the frame is, in seconds. | `3.0` |

Set-up:

- ffmpeg is installed. Install ffmpeg from ffmpeg.org, or with the machine's package manager (`winget install ffmpeg`, `brew install ffmpeg`, `apt install ffmpeg`).

### <a id="import-archive"></a>Import a folder of old recordings

`import-archive`. Begins a record for each recording in a folder, reading the date, the title, and the speaker and passage where they are there, from each file's name. A file whose name holds no date is listed and left alone.

- **Task:** [Import an archive](tasks.md#import-an-archive).
- **Works best for:** Years of recordings on a disk, named in a regular way. Run it on the machine that holds them.
- **Cost:** Free. Each recording is copied into the working folder, so take in a batch at a time (`--limit`) on a disk that is nearly full.

Given when a sermon is begun (`uv run kit start FLOW --name value`):

- `--folder` (required): The folder that holds the recordings. Folders inside it are read too.
- `--limit`: Take in at most this many new recordings, the oldest first.

Settings (the church's go in `config/import-archive.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `name_pattern` | How the files are named, without the ending: the words {date}, {title}, {speaker} and {passage} with whatever is written between them. "{date} - {title}" reads "2019-04-21 - He Is Risen.mp3". Files that do not fit are still taken in if their name holds a date written year first. | `"{date} - {title}"` |
| `date_format` | How a date is written in the names, in Python's strptime letters. "%Y-%m-%d" is 2019-04-21, "%m-%d-%y" is 04-21-19, "%B %d, %Y" is April 21, 2019. | `"%Y-%m-%d"` |
| `speaker` | Who preached, for a file whose name names no one. Leave empty for none. | `""` |
| `endings` | The kinds of file that are recordings. | see `uv run kit tool import-archive` |

Set-up:

- ffmpeg is installed (it tells the kit what kind of file each recording is). Install ffmpeg from ffmpeg.org, or with the machine's package manager (`winget install ffmpeg`, `brew install ffmpeg`, `apt install ffmpeg`).

### <a id="keep-what-was-sung"></a>Keep what was sung

`keep-what-was-sung`. The day after a service, writes down what was sung at it: each song's parts in order, and its key, as they were planned by then. A song that is changed later does not change what was sung. If something else was sung on the day, say so first, or set it afterwards.

- **Task:** [Keep what was sung](tasks.md#keep-what-was-sung).
- **Works best for:** A church that wants to know what it sang, and when.
- **Cost:** Free. Instant.

### <a id="level-audio"></a>Level the audio

`level-audio`. Brings the recording's loudness to a steady, standard level, so quiet and loud sermons play alike. Measures first, then corrects in a second pass. A video keeps its picture untouched.

- **Task:** [Level the audio](tasks.md#level-the-audio).
- **Works best for:** Any recording that was not already mastered. Do it before making a video or posting.
- **Cost:** Free. A few minutes for an hour of sound.

Settings (the church's go in `config/level-audio.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `target` | The loudness to bring it to, in LUFS. -16 is the usual level for speech and podcasts; YouTube plays at about -14. | `-16.0` |
| `peak` | The loudest peak allowed, in dBTP. | `-1.5` |
| `range` | How much the loudness may vary within the recording, in LU. | `11.0` |
| `bitrate` | The quality the sound is saved at. | `"160k"` |

Set-up:

- ffmpeg is installed. Install ffmpeg from ffmpeg.org, or with the machine's package manager (`winget install ffmpeg`, `brew install ffmpeg`, `apt install ffmpeg`).

### <a id="library-from-openlp"></a>Take in songs from OpenLP

`library-from-openlp`. Reads songs from files that OpenLP exported (OpenLyrics), into the church's library: the words in their parts, the order, the chords, the authors, the hymnals. Read again, it finds the same songs and takes only what is new. A song that was made here and sent to OpenLP comes back to itself.

- **Task:** [Take in songs](tasks.md#take-in-songs).
- **Works best for:** A church whose songs are in OpenLP, or in any program that writes OpenLyrics.
- **Cost:** Free. Seconds for a few hundred songs.

Given when a sermon is begun (`uv run kit start FLOW --name value`):

- `--folder` (required): The folder the songs were exported to, or one file. In OpenLP: File, Export, Song.

### <a id="make-openlp"></a>Make a song file for OpenLP

`make-openlp`. Makes a file of a song that OpenLP takes in (File, Import, Song, OpenLyrics), with its words, order, chords, authors and hymnals. It carries the song's id in its comments, so that a file OpenLP exports later is known for the same song. What OpenLP has no place for is said.

- **Task:** [Make a song file for OpenLP](tasks.md#make-a-song-file-for-openlp).
- **Works best for:** A church that shows its songs with OpenLP, or any program that reads OpenLyrics.
- **Cost:** Free. Instant.

Settings (the church's go in `config/make-openlp.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `arrangement` | Which of the song's arrangements the file has, by its id. Empty: its first. `uv run kit songs --openlp FOLDER` writes a file for each. | `""` |

### <a id="make-subtitles"></a>Make subtitles from the transcript

`make-subtitles`. Writes a subtitle file from the transcript's timed sentences, with long sentences split into captions short enough to read.

- **Task:** [Make subtitles](tasks.md#make-subtitles).
- **Works best for:** Any sermon with a transcript that is going to a place that shows captions, such as YouTube or Facebook.
- **Cost:** Free. Instant.

Settings (the church's go in `config/make-subtitles.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `format` | The kind of subtitle file: "srt" (taken by nearly every place) or "vtt" (for web players). | `"srt"` |
| `line_length` | The most characters on one line of a caption. | `42` |
| `lines` | The most lines in one caption. | `2` |

### <a id="make-video"></a>Make a video from the audio and the picture

`make-video`. Makes a video that shows the sermon's picture for the length of its audio, for places that only take video. The audio recording is kept as it is. A recording that is already a video becomes the sermon's video as it stands.

- **Task:** [Make a video](tasks.md#make-a-video).
- **Works best for:** A church that records audio only and wants its sermons on YouTube or Facebook as well.
- **Cost:** Free. From about 10 to 40 minutes for an hour of audio, depending on the machine, and longer on a slow one.

Settings (the church's go in `config/make-video.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `width` | The video's width in pixels. | `1920` |
| `height` | The video's height in pixels. | `1080` |
| `rate` | Frames a second. The picture does not move, so this only matters to places that refuse unusual rates. | `30` |
| `keyframe_seconds` | The longest the video goes between whole frames (keyframes), in seconds. Some places refuse a video whose keyframes are far apart. | `10` |

Set-up:

- ffmpeg is installed. Install ffmpeg from ffmpeg.org, or with the machine's package manager (`winget install ffmpeg`, `brew install ffmpeg`, `apt install ffmpeg`).

### <a id="make-website"></a>Sermon Indexer: the website

`make-website`. Builds the church's sermon website from its sermon data: a page for every sermon with its player, summary, topics and full transcript, search across every word preached, a Scripture index of every passage preached from or mentioned, and pages by topic and speaker. Each sermon plays from where the church posted it.

- **Task:** [Make the website](tasks.md#make-the-website).
- **Works best for:** Every church. GitHub makes it and serves it for free each time what it is made from changes.
- **Cost:** Free. From a few seconds to a minute or two.

Settings (the church's go in `config/make-website.toml`):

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

### <a id="service-from-saved-order"></a>Begin a service from a saved order

`service-from-saved-order`. Begins an order of service from one the church has saved, with the lines that are the same every week. What is of the day (the songs, the readings, the sermon's title) is then put in. `uv run kit save-order` saves one from a service.

- **Task:** [Take an order of service](tasks.md#take-an-order-of-service).
- **Works best for:** A church whose services have the same order week after week, and that plans them here.
- **Cost:** Free. Instant.

Given when a sermon is begun (`uv run kit start FLOW --name value`):

- `--date` (required): The day of the service, as YYYY-MM-DD.
- `--order`: Which saved order, by its name. Not needed when the church has one.
- `--name`: What this service is called, when that is not the saved order's name.

### <a id="songs-from-library"></a>Find the songs in the library

`songs-from-library`. Says which song of the church's library each song in the order of service is, by its title, so that the bulletin and the presentation have its words, its writers and its place in the hymnal. A title that two songs have is asked about, never guessed.

- **Task:** [Find the songs of a service in the library](tasks.md#find-the-songs-of-a-service-in-the-library).
- **Works best for:** A church that keeps its songs in the library here.
- **Cost:** Free. Instant.

### <a id="time-words"></a>Time a clip's words

`time-words`. Cuts the clip's stretch out of the sermon's sound and hears it again by itself, one stretch of speech between two pauses at a time, so that each word can light up as it is said. Moves the clip's two ends into the quiet beside its first and last word, evens its loudness, and lists where what it hears differs from the transcript. Where the sermon's times have changed since the clip was begun, it finds the same words again and moves the clip there.

- **Task:** [Time the words](tasks.md#time-the-words).
- **Works best for:** Every clip. It works with the transcriber of the tool `transcribe` and its settings.
- **Cost:** Free. About five minutes for a clip of forty seconds on a machine with two processors, and about one where there are many.

Settings (the church's go in `config/time-words.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `loudness` | The loudness the clip's sound is brought to, in LUFS. -14 is about what the places for short videos play at. | `-14.0` |

Set-up:

- The transcriber is installed. Run `uv sync --extra transcribe`, with any other extra this machine uses.
- ffmpeg is installed. Install ffmpeg from ffmpeg.org, or with the machine's package manager (`winget install ffmpeg`, `brew install ffmpeg`, `apt install ffmpeg`).
- The transcriber's model is on this machine. It is downloaded once, the first time it is needed: about 1.6 GB for the default model, from huggingface.co.

### <a id="transcribe"></a>Transcribe with Whisper

`transcribe`. Turns the recording into a transcript of timed sentences, with the Whisper speech-to-text model running on this machine. Uses a graphics card when there is one, and the processor otherwise. It reads the recording in order, each part with the text before it. A very quiet recording is made louder first, in a copy, and a long silence, a recording far too quiet, an empty channel or two channels that cancel each other is said. Where Whisper leaves a stretch of sound without words, often a reading of Scripture, it transcribes that stretch again on its own, and a long one between songs once more for what is said there (docs/fixing-things.md, "Words missing from a transcript").

- **Task:** [Transcribe](tasks.md#transcribe).
- **Works best for:** Any machine with a few gigabytes of memory. It is much quicker with a graphics card, and slowest on a small hosted machine.
- **Cost:** Free. The first run downloads the model by itself (about 1.6 GB for the default), one file at a time, from huggingface.co and one Hugging Face download server.

Settings (the church's go in `config/transcribe.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `model` | The Whisper model. | `"large-v3-turbo"` |
| `hint` | Words the model should expect, such as a name it spells wrong in every sermon. Leave it empty unless one does: Whisper takes a hint as words it has already heard, and with one it is more likely to leave a sentence out. Try it before keeping it: `uv run kit transcripts --hint --words "..." SERMON` transcribes a sermon with it and without and says which is better. Left empty, nothing is sent. | `""` |
| `language` | The language spoken, as a two-letter code. | `"en"` |
| `device` | Where the model runs: "auto" uses a graphics card when this machine has one it can use, and the processor otherwise. The church's settings are the same on every machine its work is done on, so leave it "auto" unless every one of them is the same; "cuda" or "cpu" only forces it. | `"auto"` |
| `batch_size` | For a graphics card only: how many stretches of sound are worked on at once, such as 8. That is quicker there, but each stretch is read with nothing before it, so words are lost or misheard now and then where two meet, and full stops go astray. 0 reads the recording in order. A processor always does, since it gains no time the other way. | `0` |
| `much` | When a transcript is made again: how many words in 100 must have changed for the summary, topics and sections an agent wrote from the old one to be written again. With fewer they stay, unless 100 words or more changed in one place. What a person wrote always stays. | `5` |

Set-up:

- The Whisper program (faster-whisper) is installed. Run `uv sync --extra transcribe` in the church's folder. On a machine with an NVIDIA graphics card, run `uv sync --extra transcribe --extra gpu` instead. Other extras the church uses go in the same command (`--extra youtube`), since `uv sync` takes away what it is not told to keep.
- The Whisper model is on this machine. faster-whisper downloads the model (a CTranslate2 model, about 1.6 GB for the default) by itself the first time this tool runs: let it, and run the step. It comes one file at a time from huggingface.co and one Hugging Face download server (a name ending in hf.co), then loads from disk with no more requests. Do not download the model's files yourself. An agent whose machine asks its person to approve each network request asks them once, before the first run, to always allow huggingface.co and hf.co; a download that stopped carries on from where it stopped when the step is run again.

### <a id="words-for-service"></a>Add the words of the passages

`words-for-service`. Puts the words of each Scripture passage in the order of service, from a free translation the kit carries. Words that are there already are never written over. The sermon's passage is left as a reference.

- **Task:** [Add the words of the passages](tasks.md#add-the-words-of-the-passages).
- **Works best for:** Any church that prints or shows the passages it reads.
- **Cost:** Free. Instant.

Settings (the church's go in `config/words-for-service.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `version` | The translation: "bsb" (Berean Standard Bible), "kjv" (King James Version) or "asv" (American Standard Version). | `"bsb"` |

## Tools the agent does

The kit writes the job (what to do, with what, and what to hand back), the agent does it and writes its answer, and the kit checks the answer against the task's contract before anything is saved.

### <a id="find-clips"></a>Find clips in a sermon

`find-clips`. The agent reads a sermon's whole transcript and hands back the pieces that are good by themselves: where each begins and ends, why it is good, and what somebody who did not hear the sermon could take wrongly from it. Each becomes a clip of its own, on the flow that asked. A piece that is a clip already is not begun twice. In a flow that cuts its clips from video, the agent is shown where the cameras change and how large the faces are there. A person who knows which piece they want gives its two times, and nothing is read.

- **Task:** [Find clips](tasks.md#find-clips).
- **Works best for:** A church that puts short pieces of its sermons where people come across them. The sermon needs its transcript.
- **Cost:** The agent's own effort: about 15,000 words of reading for an hour's sermon.

Given when a sermon is begun (`uv run kit start FLOW --name value`):

- `--sermon` (required): The sermon to look in: its id, any part of the id that no other sermon shares, or "latest".
- `--start`: Where the piece begins, when a person has chosen it: 7:27, or seconds of the transcript.
- `--end`: Where it ends.
- `--title`: With 'start' and 'end': a short name for the clip.
- `--why`: With 'start' and 'end': why it was chosen.

Settings (the church's go in `config/find-clips.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `look_for` | What this church looks for in a clip, in its own words: who it is for, what it should do for them, what it would rather not put out. | `""` |
| `how_many` | The most clips to hand back for one sermon. Fewer, or none, when fewer are good. | `3` |
| `shortest` | The fewest seconds a clip is to last. | `20` |
| `longest` | The most seconds a clip is to last, its closing card of about 3 seconds with it: at 60, a piece takes no more than about 57 to say. Facebook's web address for programs takes no more than 90, and the kit finds none that would be longer. | `60` |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

### <a id="hide-stream"></a>Hide the live stream

`hide-stream`. Once the sermon is up by itself, the agent hides the live stream it was cut from, in the way this church has chosen, so people find the sermon and not the whole service. The record then notes that the stream is hidden, and the website stops playing from it.

- **Task:** [Retire a posting](tasks.md#retire-a-posting).
- **Works best for:** A church that streams its service live and then posts the sermon cut out of it.
- **Cost:** The agent's own effort.

Settings (the church's go in `config/hide-stream.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `place` | The name the live stream has in a sermon's record. | `"stream"` |
| `action` | What is done to the stream: "unlist" (still reachable by its link), "private" (only the church can see it) or "delete". | `"unlist"` |
| `how` | How this church's agent changes a video on the stream's site, written out when it was set up: which connection or tool is used, and on which account. | none: the church gives it |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

Set-up:

- The church has said that its live streams may be hidden once the sermon is posted. Ask the church. Some churches keep the whole service up on purpose.

### <a id="make-bulletin"></a>Make the bulletin

`make-bulletin`. Makes a PDF to print, flat or folded, from the blocks the church lists: a cover, its own standing words, the order of service, who serves, anything else it keeps, room for notes. Its look is the church's own, in its design folder (docs/design-language.md); this file says what is printed and on what paper. Notes for those who serve are never printed.

- **Task:** [Make a bulletin](tasks.md#make-a-bulletin).
- **Works best for:** Any church that hands out a printed order of service.
- **Cost:** Free. A few seconds.

Settings (the church's go in `config/make-bulletin.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `way` | Leave empty: the church's choice is in design/design.toml ([bulletin] way). "template" on a step has code make the bulletin there whatever the church chose. | `""` |
| `layout` | How the paper is used. "flat": full pages, one after another. "folded": a booklet, two pages to a side. "threefold": one sheet folded twice, with three panels to a side. "half": the same small page twice on each sheet, to be cut in two. The pages are put in the order that comes right when both sides are printed, flipped on the short edge. | `"flat"` |
| `paper` | The paper it is printed on: letter, legal, tabloid, half-letter, a3, a4, a5, or its two sides, such as "8.5in x 14in". | `"letter"` |
| `blocks` | What is printed, in order: each begins with [[blocks]] and says its `block`. "cover", "text" (the church's own words, as many as it wants), "order", "serving" and "notes" come with the kit; one of the church's own is a file in custom/blocks/. One that shows a piece of the data says `piece` instead, and one that lists records of a type, `type`. `title` puts a heading over any of them, and `page` = "new", "back" or "side" says where it goes. | `[{"block": "cover"}, {"block": "order"}]` |
| `songs` | How songs are printed: "title"; "number", the title with its place in the hymnal and its tune, where they are known; "first-line", as a hymn board has it, the song's number in the hymnal the people hold (name it in `hymnal`) and its first line, taken from its own words; or "words", with all its words as well. Printing the words of a song still in copyright needs a licence. | `"number"` |
| `hymnal` | The hymnal the people hold, for songs that are in several: "Trinity Hymnal". Leave empty to print every one that is known. | `""` |
| `readings` | How Scripture passages are printed: "words", or "reference" alone. A passage with a part for everyone is always printed whole. | `"words"` |
| `leaders` | Whether the name of who leads each line is printed. The preacher's name always is. | `false` |
| `posture` | How the people are asked to stand, sit or kneel: "words" after the line's name, a "star" at each line to stand for, with what it means at the end, or "none". | `"words"` |
| `postures` | The words for it, in the church's own language: `stand`, `sit`, `kneel`, and `star`, what the star means. | see `uv run kit tool make-bulletin` |
| `ccli_licence` | The church's CCLI licence number, printed when a song's words are and the song has a CCLI number. Leave empty for none. | `""` |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

Set-up:

- The program that prints the bulletin is installed. Run `uv sync --extra services`, with any other extra this machine uses (`uv sync --extra services --extra transcribe`).
- The program that draws codes to scan is installed. Run `uv sync --extra services`, with any other extra this machine uses (`uv sync --extra services --extra transcribe`).

### <a id="make-card"></a>Make the sermon's card

`make-card`. Makes the picture that stands for one sermon on the website, on its video and in a post: its title, passage, speaker and date, in the church's look (design/). The church chooses the way in design/design.toml. New each week (the way it comes): the agent makes the card for this sermon from what it and the church have agreed and the collection of approved cards, art and all; the kit checks that every word is there and can be read, and a person says yes to it; it then joins the collection. Designed once: code fills the church's card (design/templates/card.typ) each week, once a person has said yes to the design; when the design cannot be used the kit's plain card is made in its place, and the person who approves is told. `uv run kit design status` says which it is.

- **Task:** [Make a slide](tasks.md#make-a-slide).
- **Works best for:** Every church. A church with nobody to look at a card each week has it designed once: uv run kit design way card template.
- **Cost:** Free by code. New each week: whatever the agent's own tools cost, when it uses one for the art.

Settings (the church's go in `config/make-card.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `way` | Leave empty: the church's choice is in design/design.toml ([card] way). "template" on one step of a flow has code fill the church's card there whatever the church chose, with no picture of the week: for a flow that works through many old sermons. | `""` |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

Set-up:

- The programs that draw and check a card are installed. Run `uv sync --extra services`, with any other extra this machine uses (`uv sync --extra services --extra transcribe`).

### <a id="make-clip"></a>Make a clip from its sound

`make-clip`. Makes a short upright video from one piece of a sermon: a picture that moves with the voice, in the church's look (design/), with the words lit as they are said and a closing card. The church chooses the way in design/design.toml. New each time (the way it comes): the agent makes the design for this clip, from drawn light, shapes, a photograph, old art, or no picture at all; the kit draws it, checks what a program can measure, and a person says yes to it; it then joins the collection. Designed once: code fills the church's clip (design/templates/clip.py) each time, once a person has said yes to the design; when that cannot be used the kit's plain clip is made in its place, and the person who approves is told. `uv run kit design status` says which it is.

- **Task:** [Make a clip from sound](tasks.md#make-a-clip-from-sound).
- **Works best for:** A church whose sermons are kept as sound. It needs no graphics card: on two processors the drawing takes some minutes, and it says how many before it begins.
- **Cost:** Free by code. New each time: whatever the agent's own tools cost, when it uses one for a picture. A clip needs none.

Settings (the church's go in `config/make-clip.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `way` | Leave empty: the church's choice is in design/design.toml ([clip] way). "template" on one step of a flow has code fill the church's clip there whatever the church chose. | `""` |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

Set-up:

- The programs that draw a clip are installed. Run `uv sync --extra services`, with any other extra this machine uses (`uv sync --extra services --extra transcribe`).
- ffmpeg is installed. Install ffmpeg (ffmpeg.org), which the kit uses for every recording and video.

### <a id="make-presentation"></a>Make the slides

`make-presentation`. Makes the slides of a service in the church's look (design/): a slide for each verse of a song in the order it is sung, for each passage, and for each response with what everyone says standing out, with no more on a slide than can be read from the back of the room. Every slide is a picture, 16 wide to 9 high and as many pixels high as design/design.toml says ([slides] size: 1080, 1440 or 2160), and they are made in three forms beside each other: a folder of pictures, a PDF, and a PowerPoint file that holds the pictures, so that whatever the church shows them with takes one. The words are not in the slides to be changed: they stay with the order of service and the church's songs, so a word is put right there and the slides are made again in seconds. The church's slides (design/templates/slides.typ) are used once a person has said yes to them; until then, and whenever they cannot be used, the kit's plain slides are made, and the person who approves is told.

- **Task:** [Make a presentation](tasks.md#make-a-presentation).
- **Works best for:** Any church that shows words on a screen.
- **Cost:** Free. A few seconds.

Settings (the church's go in `config/make-presentation.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `way` | Leave empty: the church's choice is in design/design.toml ([slides] way). "template" on a step has code fill the church's slides there whatever the church chose. | `""` |
| `hand_on` | Which form is the presentation that the flow's later steps send or hand over: "powerpoint" (a PowerPoint file that holds the pictures; PowerPoint, Keynote, Google Slides, ProPresenter and OpenLP all take it), "pdf", or "pictures" (the folder of pictures, as one zip file). All three are made every time, beside each other in the step's folder. | `"powerpoint"` |
| `ccli_licence` | The church's CCLI licence number. A song that has a CCLI number may be shown only under a licence; with none written here the person who approves is told. Leave empty for none. | `""` |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

Set-up:

- The program that writes PowerPoint files is installed. Run `uv sync --extra services`, with any other extra this machine uses (`uv sync --extra services --extra transcribe`).

### <a id="read-picture"></a>Read the sermon's details from its picture

`read-picture`. Looks at the sermon's picture (a title slide, a thumbnail, a frame of the video) and reads the title, the speaker and the passage that are written on it. What the picture does not show is left empty.

- **Task:** [Read details from a picture](tasks.md#read-details-from-a-picture).
- **Works best for:** A church whose slide or thumbnail shows the sermon's details, when nobody types them in. Needs an agent or a service that can look at pictures.
- **Cost:** The agent's own effort for one picture, or nothing on Gemini's free tier.

Settings (the church's go in `config/read-picture.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `answered_by` | Who answers: a provider that offers the service `answering` (`uv run kit providers`). "agent", the default, is the church's own agent, which does the job itself; "gemini" is a model the kit asks in the agent's place. | `"agent"` |
| `model` | With a provider that answers, the model to ask; left empty, the provider's own `model` setting. With the agent, a label saved with the answer. | `""` |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

### <a id="read-transcript"></a>Read the transcript

`read-transcript`. Reads the sermon's transcript and writes a short summary, tags it with topics from the church's list, marks the stretches that teach on a topic, names the passage it is preached from, and tidies the title. For a recording of a whole service it also finds where the sermon starts and stops. Everything comes from the transcript; nothing is guessed.

- **Task:** [Read the transcript](tasks.md#read-the-transcript).
- **Works best for:** Every sermon with a transcript. The agent running the kit can do it itself, or the kit can ask Gemini, which is free at this size.
- **Cost:** The agent's own effort (about 15,000 words of reading for an hour's sermon), or nothing on Gemini's free tier.

Settings (the church's go in `config/read-transcript.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `answered_by` | Who answers: a provider that offers the service `answering` (`uv run kit providers`). "agent", the default, is the church's own agent, which does the job itself; "gemini" is a model the kit asks in the agent's place. | `"agent"` |
| `model` | With a provider that answers, the model to ask; left empty, the provider's own `model` setting. With the agent, a label saved with the answer. | `""` |
| `preacher` | How summaries refer to the preacher. It completes the sentence "Refer to the preacher ...". For a sermon with no speaker, the reader names no one, whatever this says. | see `uv run kit tool read-transcript` |
| `title_from` | Where the sermon's title comes from: "details" keeps the title it has, tidied. "picture" reads the title shown in the sermon's picture, for a church whose recordings are all named alike ("Sunday Service - June 14"); when the picture shows none, the title it has is kept. | `"details"` |
| `title_when_missing` | What to do when a sermon arrives with no title: "leave" gives none, and the sermon waits for a person to give one. "write" has the reader write one from the sermon (the preacher's own name for it when they say one). Use "write" only in a flow where someone from the church sees the title before it goes out. | `"leave"` |
| `whole_service` | The recording is a whole service, so find where the sermon itself starts and stops. | `false` |
| `new_topics` | When no topic on the church's list fits, a new one may be added to data/topics.json. | `true` |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

### <a id="service-from-a-person"></a>Take an order of service from a person

`service-from-a-person`. The agent writes down the order of service from whatever a person gives: words typed in the chat, a document, or a photo of a page.

- **Task:** [Take an order of service](tasks.md#take-an-order-of-service).
- **Works best for:** A church that does not plan its services in a system the kit can read.
- **Cost:** The agent's own effort for one page.

Given when a sermon is begun (`uv run kit start FLOW --name value`):

- `--date`: The day of the service, as YYYY-MM-DD.
- `--name`: What the church calls the service.
- `--file`: The document or photo that was given, as a path on this machine.
- `--text`: The order of service as it was typed.

Settings (the church's go in `config/service-from-a-person.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

### <a id="who-is-preaching"></a>Say who is preaching in a clip's video

`who-is-preaching`. The kit finds where the picture changes from one camera to another in the clip's stretch of the video, takes one picture of each shot and puts a number on every person it finds. The agent looks, and says which number is preaching, or points at them. From there a program keeps to that person. An agent that cannot see pictures sends them to a person, who answers with the numbers.

- **Task:** [Point out the preacher](tasks.md#point-out-the-preacher).
- **Works best for:** A clip from a sermon that was filmed. It needs the sermon's video, on this machine or on YouTube.
- **Cost:** The agent's own effort for a glance at one picture a shot; most clips are one or two shots.

Settings (the church's go in `config/who-is-preaching.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `height` | How many pixels high the video is at the most, when it is fetched from YouTube: 1080, or 2160 where there is one. An upright clip uses a third of its width, so more is better. | `1080` |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

Set-up:

- ffmpeg is installed. Install ffmpeg from ffmpeg.org, or with the machine's package manager (`winget install ffmpeg`, `brew install ffmpeg`, `apt install ffmpeg`).
- The program that runs the two finders of people is installed. Run `uv sync --extra transcribe`, with any other extra this machine uses.
- The two finders of people are on this machine. They are fetched once, the first time they are needed, from their own projects: YOLOX-tiny (20 MB, Apache 2.0, github.com/Megvii-BaseDetection/YOLOX) and YuNet (0.2 MB, MIT, github.com/opencv/opencv_zoo).

### <a id="words-in-lines"></a>Put a clip's words in lines

`words-in-lines`. The agent looks at the words that were heard beside the transcript, settles which were said, and breaks them into the phrases and lines they are shown in. It writes the words only: the kit puts the times to them, and refuses a word nobody said and one that was left out.

- **Task:** [Put the words in lines](tasks.md#put-the-words-in-lines).
- **Works best for:** Every clip whose words are shown. The words need their times first (time-words).
- **Cost:** The agent's own effort, for a hundred words or so.

Settings (the church's go in `config/words-in-lines.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `longest_line` | About the most letters in one line, spaces included. | `24` |
| `most_lines` | About the most lines on the screen at one time. | `4` |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

### <a id="write-clip-posts"></a>Write a clip's posts

`write-clip-posts`. Writes the title and the few words a clip is put out with, for each place it goes to, from what is said in the clip and the details of its sermon. The words are kept with the clip, under each place.

- **Task:** [Write the posts of a clip](tasks.md#write-the-posts-of-a-clip).
- **Works best for:** A church that puts out clips of its sermons.
- **Cost:** The agent's own effort for a few lines, or nothing on Gemini's free tier.

Settings (the church's go in `config/write-clip-posts.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `answered_by` | Who answers: a provider that offers the service `answering` (`uv run kit providers`). "agent", the default, is the church's own agent, which does the job itself; "gemini" is a model the kit asks in the agent's place. | `"agent"` |
| `model` | With a provider that answers, the model to ask; left empty, the provider's own `model` setting. With the agent, a label saved with the answer. | `""` |
| `places` | The places to write for, by the names they have in a clip's record, such as ["facebook", "youtube"]. A place where a person posts it by hand from a phone, such as "instagram", can be among them. | none: the church gives it |
| `voice` | How the church's words with a clip should sound, in a sentence or two. Written with the church. | see `uv run kit tool write-clip-posts` |
| `title` | How a clip's title is made up, using {clip} (the clip's own title), {title} (the sermon's), {speaker} and {passage}. A part the sermon does not have is left out with its punctuation. | `"{clip}"` |
| `whole_sermon` | What a clip says of where the whole sermon is, as the church would say it: "The whole sermon is on our YouTube channel and at sermons.example.org." Written out as words, since a link under a YouTube Short, or on Instagram, does not open. Left empty, nothing is said. | `""` |
| `per_place` | For a place whose words differ from the rest: a table for that place with its own 'voice', its own 'title' pattern, or both. | `{}` |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

### <a id="write-posts"></a>Write the posts

`write-posts`. Writes the title and the words to post with the sermon in each place the church posts to, from the sermon's summary and details. The words are kept with the sermon, under each place. A sermon with no speaker is posted naming no one.

- **Task:** [Write the posts](tasks.md#write-the-posts).
- **Works best for:** A church that posts sermons to places that each want a title and a description.
- **Cost:** The agent's own effort for a short piece of writing, or nothing on Gemini's free tier.

Settings (the church's go in `config/write-posts.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `answered_by` | Who answers: a provider that offers the service `answering` (`uv run kit providers`). "agent", the default, is the church's own agent, which does the job itself; "gemini" is a model the kit asks in the agent's place. | `"agent"` |
| `model` | With a provider that answers, the model to ask; left empty, the provider's own `model` setting. With the agent, a label saved with the answer. | `""` |
| `places` | The places to write for, by the names they have in a sermon's record, such as ["youtube", "facebook"]. | none: the church gives it |
| `voice` | How the church's posts should sound, in a sentence or two. Written with the church. | see `uv run kit tool write-posts` |
| `title` | How a post's title is made up, using {title}, {speaker}, {passage} and {date}. A part the sermon does not have is left out with its punctuation, so a sermon with no speaker names no one. | `"{title} \| {passage}"` |
| `per_place` | For a place whose posts differ from the rest: a table for that place with its own 'voice', its own 'title' pattern, or both. They stand in for the ones above for that place only. For example: per_place = { facebook = { voice = "Two short lines. No speaker, no link.", title = "{title}" } }. | `{}` |
| `from_transcript` | Give the writer the whole transcript as well as the summary. Better words, for about fifty times the reading. | `false` |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

## Tools a person does

Something only a person can hand over.

### <a id="hand-over"></a>Hand over the recording

`hand-over`. Takes the recording of a sermon that was planned before it was preached, and files it with that sermon. The steps that need a recording wait for this one.

- **Task:** [Receive the recording](tasks.md#receive-the-recording).
- **Works best for:** A flow that begins with plan. A flow that begins from the recording itself uses take-in.
- **Cost:** Free.

Given when it is run:

- `--file` (required): The recording: an audio or a video file on this machine. The kit keeps a copy of its own in work/, so the original can be moved or changed afterwards.

Set-up:

- ffmpeg is installed (it tells the kit what kind of file it was given). Install ffmpeg from ffmpeg.org, or with the machine's package manager (`winget install ffmpeg`, `brew install ffmpeg`, `apt install ffmpeg`).

### <a id="plan"></a>Plan a sermon

`plan`. Begins a sermon's record before the sermon is preached, from what a person says: the day, and the title, speaker and passage when they are known. Nothing is recorded yet. What is given here is a person's word, and no tool replaces it.

- **Task:** [Plan a sermon](tasks.md#plan-a-sermon).
- **Works best for:** A church that wants the slide, the wording or the service's set-up ready before Sunday. The recording is handed over afterwards with hand-over.
- **Cost:** Free.

Given when a sermon is begun (`uv run kit start FLOW --name value`):

- `--date` (required): The day it will be preached, written like 2026-03-08.
- `--title`: The sermon's title, when it is known.
- `--speaker`: Who will preach.
- `--passage`: The passage, written like "John 10:1-18".

### <a id="take-in"></a>Take in a recording

`take-in`. Someone hands over a recording, and the kit begins the sermon's record with it. Only the file is needed. The date, title, speaker and passage can be given at the same time, or found later by other steps.

- **Task:** [Take in a recording](tasks.md#take-in-a-recording).
- **Works best for:** A church whose sermon starts as a file: a camera's video, a sound desk's recording, a file dropped in a shared folder.
- **Cost:** Free.

Given when a sermon is begun (`uv run kit start FLOW --name value`):

- `--file` (required): The recording: an audio or video file on this machine. The kit keeps a copy of its own in work/, so the original can be moved or changed afterwards.
- `--date`: The day it was preached, such as 2026-03-08.
- `--title`: The sermon's title.
- `--speaker`: Who preached. Leave it out when nobody is to be named; the speaker setting stands in when it is set.
- `--passage`: The passage it was preached from, such as "Ephesians 6:10-20".

Settings (the church's go in `config/take-in.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `date_when_missing` | What the sermon's date is when none is given and the file's name holds none: "ask" leaves it empty for someone to give, "last-sunday" takes the Sunday on or before the day the file is handed over, "today" takes that day. | `"ask"` |
| `speaker` | Who preached, for a recording handed over with no speaker given. For a church with one regular preacher. Leave empty for none: the sermon then names no one, on the slide, in the posts or on the website. | `""` |

Set-up:

- ffmpeg is installed (it tells the kit what kind of file it was given). Install ffmpeg from ffmpeg.org, or with the machine's package manager (`winget install ffmpeg`, `brew install ffmpeg`, `apt install ffmpeg`).

## Tools that work through a provider

What they do is the same for every church; how they get in to the outside system is the provider's, by the way in the church chose. Where that way is a program, code runs the step. Where it is instructions, the agent does it. [Providers](providers.md) lists them.

### <a id="fetch-recording"></a>Fetch the recording

`fetch-recording`. Downloads a sermon's recording from a place it is already posted into the working folder, so other steps can work on it. A YouTube video is fetched through the provider `youtube` (by the program yt-dlp, with no account), a podcast episode's audio through `podcast`, and any other place through the provider named like it. An address that belongs to no provider, such as an audio file on the church's own site, is downloaded directly. It says which it did.

- **Task:** [Fetch the recording](tasks.md#fetch-the-recording).
- **Works best for:** A church whose sermons are already posted somewhere. Podcast audio downloads anywhere. YouTube needs a home or office connection: it refuses downloads from GitHub and other hosted servers.
- **Cost:** Free. Downloads one file: tens of megabytes for audio, up to a few gigabytes for a long video.

Settings (the church's go in `config/fetch-recording.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `provider` | The provider to fetch through. Left empty, it is chosen for each sermon from where it plays: the provider named like the place, `youtube` for a YouTube video, or none for an address that belongs to no provider. | `""` |
| `want` | What to fetch from a place that has both: "audio" (smaller, enough for a transcript) or "video" (needed to cut a sermon's video out of a stream). | `"audio"` |
| `place` | The place to fetch from, by the name it has in the record. Leave empty for the first place that plays. | `""` |
| `height` | For video, the tallest picture to fetch, in lines. | `1080` |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

### <a id="file-in-storage"></a>File the recording in the church's storage

`file-in-storage`. Moves the sermon's original recording out of the folder it arrived in, into the folder for recordings that are done, so the arrivals folder holds only what is still to do. It is moved, never copied or deleted. How the folder is reached is the storage provider's, by the way in the church chose.

- **Task:** [File the recording](tasks.md#file-the-recording).
- **Works best for:** A church whose recordings arrive in a shared folder (take-from-storage), as the last step of the week, once the sermon is posted everywhere.
- **Cost:** Free. The agent's own effort where the way in is the website or the agent's own connection.

Settings (the church's go in `config/file-in-storage.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `provider` | The provider this is done through. Left empty, it is the provider named like the place, or the only one that offers what the tool needs. | `""` |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

### <a id="find-post"></a>Find the sermon's post in a place

`find-post`. Looks in one place for this sermon's post and brings back its link, putting nothing up. For a place the church posts to by hand, so the website and the record still get the link; and for a post an earlier try made before it stopped. Until the post is there, the step waits. How the place is reached is the provider's, by the way in the church chose.

- **Task:** [Find a posting](tasks.md#find-a-posting).
- **Works best for:** A church that posts to a place itself, by hand, and wants the kit to pick the link up. The `post` tool already looks first before it puts anything up.
- **Cost:** Free. The agent's own effort where the way in is the website or the agent's own connection.

Settings (the church's go in `config/find-post.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `provider` | The provider the place is reached through. Left empty, it is the provider named like the place. | `""` |
| `place` | The place to look in, as it is named in a sermon's record: "youtube", "spotify", "facebook", or the name of another the church has a provider for. Each step says its own: with = { place = "facebook" }. | none: the church gives it |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

### <a id="import-podcast"></a>Import from a podcast feed

`import-podcast`. Reads the church's podcast feed and begins a record for each episode: its title, date, speaker and passage (read from the episode's description), its picture, and where it plays. It works with any podcast host, because every host publishes a feed. Run again, it adds what is new and fills in what the feed has since gained, such as the audio file of an episode the agent posted to Spotify. The feed's address is the `podcast` provider's setting `feed`, in config/podcast.toml.

- **Task:** [Import what is already posted](tasks.md#import-what-is-already-posted).
- **Works best for:** A church that already posts each sermon to a podcast. Runs anywhere, GitHub included.
- **Cost:** Free. One request to the feed each run.

Given when a sermon is begun (`uv run kit start FLOW --name value`):

- `--limit`: Add at most this many new sermons, the newest first. A way to start with part of a large back catalogue.
- `--feed_file`: Read the feed from a file on this machine instead of the address.

Settings (the church's go in `config/import-podcast.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `provider` | The provider the feed is read through. | `"podcast"` |
| `place` | The name this place has in a sermon's record. | `"podcast"` |
| `speaker` | Who preached, for an episode whose description names no one. For a church with one regular preacher. Leave empty for none. | `""` |
| `since` | Leave out anything posted before this day, written like "2026-12-01". For a church that wants this done only for what it posts from now on. Leave empty to bring in everything that is there. | `""` |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

### <a id="import-youtube"></a>Import from YouTube

`import-youtube`. Reads the church's YouTube playlist or channel and begins a record for each video: its title, date, the passage named in its title or description, its thumbnail, and where it plays. Private, deleted, upcoming and live videos are left for a later run. What it reads from is the `youtube` provider's setting `import_from`; reading YouTube is the provider's, by the program yt-dlp, with no account.

- **Task:** [Import what is already posted](tasks.md#import-what-is-already-posted).
- **Works best for:** A church that already posts each sermon, or streams each service, to YouTube. Needs a home or office connection: YouTube refuses requests for a video's details from GitHub and other hosted servers.
- **Cost:** Free. One request for the list, then one for each new video, two seconds apart.

Given when a sermon is begun (`uv run kit start FLOW --name value`):

- `--video`: One video alone, by its address, in place of what `import_from` names.
- `--limit`: Look up at most this many new videos, in the order they are listed.

Settings (the church's go in `config/import-youtube.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `provider` | The provider YouTube is read through. | `"youtube"` |
| `place` | The name this place has in a sermon's record. | `"youtube"` |
| `speaker` | Who preached, for a video whose description names no one. For a church with one regular preacher. Leave empty for none. | `""` |
| `since` | Leave out anything posted before this day, written like "2026-12-01". For a church that wants this done only for what it posts from now on. Leave empty to bring in everything that is there. | `""` |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

### <a id="library-from-planner"></a>Take in songs from the planning system

`library-from-planner`. Reads songs from the song library of the system the church plans its services in, such as ChurchTrac, into the church's library here. What is handed back is each song as it is typed there; the kit divides the words into their parts and reads the order. Read again, it finds the same songs and takes only what is new.

- **Task:** [Take in songs](tasks.md#take-in-songs).
- **Works best for:** A church that keeps its songs in its planning system.
- **Cost:** The agent's own effort where the way in is the website: about a page for each song.

Given when a sermon is begun (`uv run kit start FLOW --name value`):

- `--titles`: Only the songs with these titles, with "; " between. Every song in the library, when left out.
- `--file`: What was read, as a JSON file: how the agent hands the songs over.

Settings (the church's go in `config/library-from-planner.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `provider` | The provider this is done through. Left empty, it is the provider named like the place, or the only one that offers what the tool needs. | `""` |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

### <a id="post"></a>Post the sermon to a place

`post`. Puts the sermon up in one place with the title and words written for that place, and brings back the link. A flow uses it once for each place: YouTube, Spotify, Facebook, or any other the church has a provider for. How the place is reached is the provider's, by the way in the church chose.

- **Task:** [Post to a place](tasks.md#post-to-a-place).
- **Works best for:** A church that wants its sermons posted for it. Each place needs its provider set up, and a trial post the church has seen.
- **Cost:** The agent's own effort where the way in is the website or the agent's own connection. The places themselves are free to post to.

Settings (the church's go in `config/post.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `provider` | The provider the place is reached through. Left empty, it is the provider named like the place. | `""` |
| `place` | The place this step posts to, as it is named in a sermon's record: "youtube", "spotify", "facebook", or the name of another the church has a provider for. Each step that posts says its own: with = { place = "youtube" }. | none: the church gives it |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

### <a id="post-clip"></a>Post a clip to a place

`post-clip`. Puts a clip's upright video up in one place with the title and words written for that place, and brings back the link: a Reel on the church's Facebook Page, a Short on its YouTube channel. A flow uses it once for each place. It never posts a clip where it is already, nor another clip that is the same piece of the same sermon.

- **Task:** [Post a clip](tasks.md#post-a-clip).
- **Works best for:** A church that wants its clips posted for it. Each place needs its provider set up, and a trial clip the church has seen. For a place the kit does not post to, send the clip to a phone (`send`).
- **Cost:** The agent's own effort where the way in is the website or the agent's own connection. The places themselves are free to post to.

Settings (the church's go in `config/post-clip.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `provider` | The provider the place is reached through. Left empty, it is the provider named like the place. | `""` |
| `place` | The place this step posts to, as it is named in a clip's record: "facebook", "youtube", or another the church has a provider for. Each step that posts says its own: with = { place = "facebook" }. | none: the church gives it |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

### <a id="post-story"></a>Post a clip as a story

`post-story`. Puts a clip's upright video up as a story of the church's Facebook Page. A story has no words with it, lasts a minute at the most, and is gone after a day. It is a post of its own, beside the clip's Reel or without one, and the clip's record keeps that it was there, so that it is never a story twice. A clip that is longer by its closing card alone ends inside that card.

- **Task:** [Post a clip as a story](tasks.md#post-a-clip-as-a-story).
- **Works best for:** A church that wants its clips among its Page's stories. It needs its provider set up, and a trial story the church has seen.
- **Cost:** The agent's own effort where the way in is the website or the agent's own connection. Facebook is free to post to.

Settings (the church's go in `config/post-story.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `provider` | The provider the story is put up through. Left empty, it is the one named like the place, without "-story". | `""` |
| `place` | What the story is called in the clip's record. The place that has the stories, with "-story" behind it. | `"facebook-story"` |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

### <a id="save"></a>Save the church's work to its repository

`save`. Sends what has changed in the church's folder (the sermon data, flows, settings, resources, the church's look in design/, the agent's notes and everything in custom/) to the church's repository, as one saved change. The website is made from it afterwards, by GitHub or by the agent. How it gets there is the repository provider's: by `git push`, by a token, or by the agent's own connection.

- **Task:** [Save the work](tasks.md#save-the-work).
- **Works best for:** Every church. It is the last step of a flow.
- **Cost:** Free. Seconds to a minute.

Settings (the church's go in `config/save.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `provider` | The provider that holds the church's repository. | `"github"` |
| `message` | The note saved with the change. {title} stands for the sermon's title, or "12 sermons" when several go at once. | `"Sermon data: {title}"` |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

### <a id="send"></a>Send what was made to where it is needed

`send`. Takes one thing the kit made from the church's data (`what`: the website, a bulletin, a presentation, a video, any other piece that is a file) to one place (`to`). A clip's video goes with its cover and with the words of its posts in a text beside it, so that a person can post it from a phone. It changes nothing in the data. How it gets there is the place's own: its provider's way in.

- **Task:** [Send what was made](tasks.md#send-what-was-made).
- **Works best for:** The website, in a church whose agent sends it; and anything made each week that has to be somewhere else.
- **Cost:** Free. From a few seconds to a few minutes.

Settings (the church's go in `config/send.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `provider` | The provider this is done through. Left empty, it is the provider named like the place, or the only one that offers what the tool needs. | `""` |
| `what` | What is sent: "website" (what `uv run kit make website` made), or the name of a piece that is a file, such as "bulletin". `uv run kit pieces` lists them. | none: the church gives it |
| `to` | Where it is sent: a provider that takes what was made, such as "github-pages", "folder", "drive" or "email". `uv run kit providers` lists them. | none: the church gives it |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

### <a id="service-from-planner"></a>Take an order of service from the church's planning system

`service-from-planner`. Reads one service from the system the church plans its services in, such as ChurchTrac. What is kept here is a copy: a change is made there, and the service is read again.

- **Task:** [Take an order of service](tasks.md#take-an-order-of-service).
- **Works best for:** A church that plans its services in a system the kit has a provider for.
- **Cost:** The agent's own effort where the way in is the website.

Given when a sermon is begun (`uv run kit start FLOW --name value`):

- `--date` (required): The day of the service, as YYYY-MM-DD.
- `--name`: What the church calls the service, when there is more than one that day.

Settings (the church's go in `config/service-from-planner.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `provider` | The provider this is done through. Left empty, it is the provider named like the place, or the only one that offers what the tool needs. | `""` |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

### <a id="songs-from-planner"></a>Add the words of the songs

`songs-from-planner`. Reads the words of each song in the service, with its composers, copyright and CCLI number, from the song library of the system the church plans its services in.

- **Task:** [Add the words of the songs](tasks.md#add-the-words-of-the-songs).
- **Works best for:** A church that shows the words of its songs, and keeps them in its planning system.
- **Cost:** The agent's own effort where the way in is the website.

Settings (the church's go in `config/songs-from-planner.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `provider` | The provider this is done through. Left empty, it is the provider named like the place, or the only one that offers what the tool needs. | `""` |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

### <a id="take-from-storage"></a>Take in the newest recording from the church's storage

`take-from-storage`. Begins a sermon from the newest recording in the folder the church's recordings arrive in, such as a Google Drive folder the person who records drops each week's file into. A recording already taken in is left out, so running it twice begins nothing twice. How the folder is reached is the storage provider's, by the way in the church chose.

- **Task:** [Take in a recording](tasks.md#take-in-a-recording).
- **Works best for:** A church whose recording is dropped into a shared folder each week, so the week can start with nobody handing anything over.
- **Cost:** Free. The agent's own effort where the way in is the website or the agent's own connection.

Settings (the church's go in `config/take-from-storage.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `provider` | The provider this is done through. Left empty, it is the provider named like the place, or the only one that offers what the tool needs. | `""` |
| `date_when_missing` | What the sermon's date is when the file's name holds none: "ask" leaves it empty for someone to give, "last-sunday" takes the Sunday on or before the day it is taken in, "today" takes that day. | `"ask"` |
| `speaker` | Who preached, for every recording taken in. For a church with one regular preacher; a person can still give another with `uv run kit set`. Leave empty for none: the sermon then names no one, on the slide, in the posts or on the website. | `""` |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

Set-up:

- ffmpeg is installed (it tells the kit what kind of file arrived). Install ffmpeg from ffmpeg.org, or with the machine's package manager (`winget install ffmpeg`, `brew install ffmpeg`, `apt install ffmpeg`).
