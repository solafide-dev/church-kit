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
| [remind](#remind) | Remind somebody | the agent |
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

`clip-from-video`. Crops the sermon's video to a vertical clip around the preacher, and adds the captions, the closing screen and your church's look. The frame stays still, and gently follows a preacher who moves away from the middle. It checks how large the preacher's face is and whether it stays in the frame. If the face is too small to watch on a phone, gets cut off, or can't be found, it tells the person who approves the clip.

- **Task:** [Cut a clip from video](tasks.md#cut-a-clip-from-video).
- **Works best for:** You film your sermons with a camera that's close to the preacher. If your camera is at the back of the room, the preacher will look small and blurry.
- **Cost:** Free. About two minutes for a one-minute clip on a computer with four processors, plus the time to draw the captions.

Settings (the church's go in `config/clip-from-video.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `camera` | "follow": the frame stays still while the preacher is in the middle, and moves when they walk. "still": the frame never moves. It stays where the preacher is most of the time. | `"follow"` |
| `closer` | How far to zoom in. 1 uses the full height of the video, and 1.5 is half again as close. Zooming in makes the preacher larger and blurrier: a 1080p video is already enlarged 1.8 times at 1. To zoom in on just one shot, use `closer` in the answer of who-is-preaching. | `1.0` |
| `height` | The tallest video to download from YouTube, in pixels. | `1080` |

Set-up:

- ffmpeg is installed. Install ffmpeg from ffmpeg.org, or with the machine's package manager (`winget install ffmpeg`, `brew install ffmpeg`, `apt install ffmpeg`).
- The programs that draw the words are installed. Run `uv sync --extra services --extra transcribe`, with any other extra this machine uses.

### <a id="cut-recording"></a>Cut the recording to the sermon

`cut-recording`. Trims a recording of the whole service down to the sermon, using the start and end found in the transcript. It adjusts the times in the transcript and the topic sections to match, so nothing has to be transcribed again. If the whole service is also posted somewhere, it saves where the sermon starts there, so the website still jumps to the right place.

- **Task:** [Cut the recording](tasks.md#cut-the-recording).
- **Works best for:** You record or livestream the whole service and want just the sermon.
- **Cost:** Free. If the recording is a video, it has to be converted again. An hour of video takes a few minutes to half an hour, depending on your computer.

Settings (the church's go in `config/cut-recording.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `lead_in` | Seconds to keep before the sermon's start. | `0.0` |
| `lead_out` | Seconds to keep after the sermon's end. | `0.0` |
| `copy` | Cut without converting the video again. It's much faster, but the video may start several seconds early. | `false` |

Set-up:

- ffmpeg is installed. Install ffmpeg from ffmpeg.org, or with the machine's package manager (`winget install ffmpeg`, `brew install ffmpeg`, `apt install ffmpeg`).

### <a id="details-from-service"></a>Take the sermon's details from the order of service

`details-from-service`. Gets the sermon's title, passage and speaker from the Sermon line in that day's order of service, so you don't have to ask anyone. It never replaces something a person entered.

- **Task:** [Read sermon details from the service](tasks.md#read-sermon-details-from-the-service).
- **Works best for:** Your order of service lists the preacher, the passage and the title.
- **Cost:** Free. Instant.

Settings (the church's go in `config/details-from-service.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `service` | Which service to use when two services on the same day have different sermons. If your sermon always comes from the same service, write its name here. Otherwise, ChurchKit asks each time. | `""` |

### <a id="grab-frame"></a>Grab a frame from the video

`grab-frame`. Saves one frame of the sermon's video as its picture. This helps when the video starts with a slide that shows the title, speaker and passage, because another step can read them from it.

- **Task:** [Grab a frame](tasks.md#grab-a-frame).
- **Works best for:** Your video always shows a title slide at the same point.
- **Cost:** Free. Takes a second.

Settings (the church's go in `config/grab-frame.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `at` | How many seconds into the video to grab the frame. | `3.0` |

Set-up:

- ffmpeg is installed. Install ffmpeg from ffmpeg.org, or with the machine's package manager (`winget install ffmpeg`, `brew install ffmpeg`, `apt install ffmpeg`).

### <a id="import-archive"></a>Import a folder of old recordings

`import-archive`. Starts a sermon for each recording in a folder. It reads the date and title from the file name, and the speaker and passage if they're there. If a file name has no date, it lists the file and skips it.

- **Task:** [Import an archive](tasks.md#import-an-archive).
- **Works best for:** You have years of recordings on a hard drive with consistent file names. Run it on the computer that has them.
- **Cost:** Free. It copies each recording, so do a few at a time (`--limit`) if your disk is almost full.

Given when a sermon is begun (`uv run kit start FLOW --name value`):

- `--folder` (required): The folder that holds the recordings. It also looks in the folders inside it.
- `--limit`: The most new recordings to bring in at once, starting with the oldest.

Settings (the church's go in `config/import-archive.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `name_pattern` | How your files are named, without the ending: the words {date}, {title}, {speaker} and {passage}, with whatever comes between them. "{date} - {title}" matches "2019-04-21 - He Is Risen.mp3". Files that don't match are still brought in if the name has a date that starts with the year. | `"{date} - {title}"` |
| `date_format` | How dates are written in the names, in Python's strptime letters. "%Y-%m-%d" is 2019-04-21, "%m-%d-%y" is 04-21-19, and "%B %d, %Y" is April 21, 2019. | `"%Y-%m-%d"` |
| `speaker` | The preacher's name, for files that don't have one. Leave it empty for none. | `""` |
| `endings` | Which kinds of files are recordings. | see `uv run kit tool import-archive` |

Set-up:

- ffmpeg is installed (it tells the kit what kind of file each recording is). Install ffmpeg from ffmpeg.org, or with the machine's package manager (`winget install ffmpeg`, `brew install ffmpeg`, `apt install ffmpeg`).

### <a id="keep-what-was-sung"></a>Keep what was sung

`keep-what-was-sung`. The day after a service, saves what you sang: each song, its key, and the order of its verses, as they were planned. If you change the song later, this record stays the same. If you sang something different that day, update the service first, or correct it afterward.

- **Task:** [Keep what was sung](tasks.md#keep-what-was-sung).
- **Works best for:** You want to look up what you sang and when.
- **Cost:** Free. Instant.

### <a id="level-audio"></a>Level the audio

`level-audio`. Evens out the volume, so quiet sermons and loud ones play at about the same level. If the recording is a video, the picture doesn't change.

- **Task:** [Level the audio](tasks.md#level-the-audio).
- **Works best for:** Any recording that hasn't been professionally mixed. Do it before you make a video or post the sermon.
- **Cost:** Free. A few minutes for an hour of audio.

Settings (the church's go in `config/level-audio.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `target` | How loud to make it, in LUFS. -16 is normal for speech and podcasts. YouTube plays at about -14. | `-16.0` |
| `peak` | The loudest peak to allow, in dBTP. | `-1.5` |
| `range` | How much the volume can vary within the recording, in LU. | `11.0` |
| `bitrate` | The audio quality of the saved file. | `"160k"` |

Set-up:

- ffmpeg is installed. Install ffmpeg from ffmpeg.org, or with the machine's package manager (`winget install ffmpeg`, `brew install ffmpeg`, `apt install ffmpeg`).

### <a id="library-from-openlp"></a>Take in songs from OpenLP

`library-from-openlp`. Brings songs from OpenLP into your song library, with their lyrics, verse order, chords, authors and hymnal numbers. When you do it again, it recognizes the songs you already have and only brings in what's new. If you sent a song to OpenLP from here, it recognizes that one too.

- **Task:** [Take in songs](tasks.md#take-in-songs).
- **Works best for:** Your songs are in OpenLP, or another program that can export OpenLyrics files.
- **Cost:** Free. A few hundred songs take seconds.

Given when a sermon is begun (`uv run kit start FLOW --name value`):

- `--folder` (required): The folder you exported the songs to, or one file. In OpenLP: File, Export, Song.

### <a id="make-openlp"></a>Make a song file for OpenLP

`make-openlp`. Makes a file of a song that you can import into OpenLP (File, Import, Song, OpenLyrics), with its lyrics, verse order, chords, authors and hymnal numbers. If you export the song from OpenLP later, ChurchKit still recognizes it. It tells you about anything OpenLP can't store.

- **Task:** [Make a song file for OpenLP](tasks.md#make-a-song-file-for-openlp).
- **Works best for:** You show your songs with OpenLP, or another program that reads OpenLyrics files.
- **Cost:** Free. Instant.

Settings (the church's go in `config/make-openlp.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `arrangement` | Which version of the song to use, by its id. Leave it empty for the first one. `uv run kit songs --openlp FOLDER` makes a file for every version. | `""` |

### <a id="make-subtitles"></a>Make subtitles from the transcript

`make-subtitles`. Makes captions from the transcript, and splits long sentences so they're easy to read.

- **Task:** [Make subtitles](tasks.md#make-subtitles).
- **Works best for:** You post sermons somewhere that shows captions, like YouTube or Facebook.
- **Cost:** Free. Instant.

Settings (the church's go in `config/make-subtitles.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `format` | The kind of caption file: "srt" (works almost everywhere) or "vtt" (for web players). | `"srt"` |
| `line_length` | The most characters on one line. | `42` |
| `lines` | The most lines to show at once. | `2` |

### <a id="make-video"></a>Make a video from the audio and the picture

`make-video`. Makes a video that shows the sermon's artwork while the audio plays, for places that only accept video. It doesn't change the audio. If your recording is already a video, it uses that.

- **Task:** [Make a video](tasks.md#make-a-video).
- **Works best for:** You only record audio, and you'd like your sermons on YouTube or Facebook.
- **Cost:** Free. About 10 to 40 minutes for an hour of audio, and longer on a slow computer.

Settings (the church's go in `config/make-video.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `width` | The video's width in pixels. | `1920` |
| `height` | The video's height in pixels. | `1080` |
| `rate` | Frames per second. The picture doesn't move, so this only matters if a website refuses unusual rates. | `30` |
| `keyframe_seconds` | The longest gap between full frames (keyframes), in seconds. Some websites refuse a video if they're too far apart. | `10` |

Set-up:

- ffmpeg is installed. Install ffmpeg from ffmpeg.org, or with the machine's package manager (`winget install ffmpeg`, `brew install ffmpeg`, `apt install ffmpeg`).

### <a id="make-website"></a>Sermon Indexer: the website

`make-website`. Builds your church's sermon website. Every sermon gets a page with its player, summary, topics and full transcript. People can search every word that's been preached, look up a Bible passage, and browse by topic or speaker. Each sermon plays from the place you posted it.

- **Task:** [Make the website](tasks.md#make-the-website).
- **Works best for:** Every church. GitHub hosts it for free, and rebuilds it whenever something it shows changes.
- **Cost:** Free. From a few seconds to a minute or two.

Settings (the church's go in `config/make-website.toml`):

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

### <a id="service-from-saved-order"></a>Begin a service from a saved order

`service-from-saved-order`. Starts an order of service from one you've saved, with everything that stays the same each week. Then you add that week's songs, readings and sermon. `uv run kit save-order` saves one from a service.

- **Task:** [Take an order of service](tasks.md#take-an-order-of-service).
- **Works best for:** Your services follow the same order every week, and you plan them in ChurchKit.
- **Cost:** Free. Instant.

Given when a sermon is begun (`uv run kit start FLOW --name value`):

- `--date` (required): The day of the service, as YYYY-MM-DD.
- `--order`: The name of the saved order. You can leave it out if you only have one.
- `--name`: What this service is called, if it's different from the saved order's name.

### <a id="songs-from-library"></a>Find the songs in the library

`songs-from-library`. Matches each song in the order of service to a song in your library by its title, so the bulletin and the slides have the lyrics, the authors and the hymnal number. If two songs have the same title, it asks you which one.

- **Task:** [Find the songs of a service in the library](tasks.md#find-the-songs-of-a-service-in-the-library).
- **Works best for:** You keep your songs in ChurchKit.
- **Cost:** Free. Instant.

### <a id="time-words"></a>Time a clip's words

`time-words`. Works out exactly when each word in a clip is spoken, so the captions light up at the right time. It cuts the clip's audio out of the sermon and listens to it again, one phrase at a time. It also moves the start and end to a quiet spot, evens out the volume, and lists any words that don't match the transcript. If the sermon was trimmed after you picked the clip, it finds the same words again.

- **Task:** [Time the words](tasks.md#time-the-words).
- **Works best for:** Every clip. It uses the same settings as the tool `transcribe`.
- **Cost:** Free. A forty-second clip takes about five minutes on a computer with two processors, and about one minute on a faster one.

Settings (the church's go in `config/time-words.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `loudness` | How loud to make the clip, in LUFS. Most short-video apps play at about -14. | `-14.0` |

Set-up:

- The transcriber is installed. Run `uv sync --extra transcribe`, with any other extra this machine uses.
- ffmpeg is installed. Install ffmpeg from ffmpeg.org, or with the machine's package manager (`winget install ffmpeg`, `brew install ffmpeg`, `apt install ffmpeg`).
- The transcriber's model is on this machine. It is downloaded once, the first time it is needed: about 1.6 GB for the default model, from huggingface.co.

### <a id="transcribe"></a>Transcribe with Whisper

`transcribe`. Turns the recording into a transcript, with the time of every sentence. It uses the Whisper speech-to-text model on this computer, with a graphics card if there is one. If the recording is very quiet, it makes a louder copy first. It tells you about long silences, very low volume, an empty channel, or two channels that cancel each other out. If Whisper skips a part, which often happens with a Scripture reading, it goes back and transcribes that part again (docs/fixing-things.md, "Words missing from a transcript").

- **Task:** [Transcribe](tasks.md#transcribe).
- **Works best for:** Any computer with a few gigabytes of memory. A graphics card makes it much faster. A small online server is the slowest.
- **Cost:** Free. The first time, it downloads the model by itself (about 1.6 GB) from huggingface.co and one other Hugging Face server.

Settings (the church's go in `config/transcribe.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `model` | The Whisper model. | `"large-v3-turbo"` |
| `hint` | A word that Whisper gets wrong in every sermon, like a name. Leave it empty unless you need it, because a hint makes Whisper more likely to skip a sentence. Test it first: `uv run kit transcripts --hint --words "..." SERMON` transcribes a sermon with and without the hint, and tells you which is better. | `""` |
| `language` | The language people speak in the recording, as a two-letter code. | `"en"` |
| `device` | What to run the model on. "auto" uses a graphics card if this computer has one that works, and the processor if not. All your computers share this setting, so leave it on "auto" unless they're all the same. "cuda" or "cpu" forces one. | `"auto"` |
| `batch_size` | Only for a graphics card: how many parts of the recording to transcribe at once, such as 8. It's faster, but some words get lost or misheard where two parts meet, and some periods end up in the wrong place. 0 goes through the recording in order. A computer without a graphics card always does that. | `0` |
| `much` | When you transcribe a sermon again, this decides whether the agent rewrites the summary, topics and sections. It's the number of words in 100 that have to change. If fewer change, they stay, unless 100 or more words changed in one place. Anything a person wrote always stays. | `5` |

Set-up:

- The Whisper program (faster-whisper) is installed. Run `uv sync --extra transcribe` in the church's folder. On a machine with an NVIDIA graphics card, run `uv sync --extra transcribe --extra gpu` instead. Other extras the church uses go in the same command (`--extra youtube`), since `uv sync` takes away what it is not told to keep.
- The Whisper model is on this machine. faster-whisper downloads the model (a CTranslate2 model, about 1.6 GB for the default) by itself the first time this tool runs: let it, and run the step. It comes one file at a time from huggingface.co and one Hugging Face download server (a name ending in hf.co), then loads from disk with no more requests. Do not download the model's files yourself. An agent whose machine asks its person to approve each network request asks them once, before the first run, to always allow huggingface.co and hf.co; a download that stopped carries on from where it stopped when the step is run again.

### <a id="words-for-service"></a>Add the words of the passages

`words-for-service`. Fills in the text of each Scripture reading in the order of service, from a free translation. It doesn't replace anything that's already there. For the sermon's passage, it leaves just the reference.

- **Task:** [Add the words of the passages](tasks.md#add-the-words-of-the-passages).
- **Works best for:** You print your readings or show them on a screen.
- **Cost:** Free. Instant.

Settings (the church's go in `config/words-for-service.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `version` | The translation: "bsb" (Berean Standard Bible), "kjv" (King James Version) or "asv" (American Standard Version). | `"bsb"` |

## Tools the agent does

The kit writes the job (what to do, with what, and what to hand back), the agent does it and writes its answer, and the kit checks the answer against the task's contract before anything is saved.

### <a id="find-clips"></a>Find clips in a sermon

`find-clips`. The agent reads the whole transcript and picks the parts that stand on their own. For each one, it says where it starts and ends, why it's good, and what someone who didn't hear the sermon might take the wrong way. Each part becomes its own clip. It doesn't start the same clip twice. If your clips come from video, the agent also sees where the camera changes and how large the preacher's face is. If you already know which part you want, give its start and end times, and the agent doesn't have to read anything.

- **Task:** [Find clips](tasks.md#find-clips).
- **Works best for:** You want short clips of your sermons for social media. The sermon needs a transcript first.
- **Cost:** The agent reads about 15,000 words for an hour-long sermon.

Given when a sermon is begun (`uv run kit start FLOW --name value`):

- `--sermon` (required): The sermon to look in: its id, any part of the id that no other sermon has, or "latest".
- `--start`: Where the clip starts, if you've already picked it: 7:27, or the number of seconds.
- `--end`: Where it ends.
- `--title`: With 'start' and 'end': a short name for the clip.
- `--why`: With 'start' and 'end': why you picked it.

Settings (the church's go in `config/find-clips.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `look_for` | What makes a good clip for your church, in your own words: who it's for, what it should do for them, and what you'd rather not post. | `""` |
| `how_many` | The most clips to pick from one sermon. The agent picks fewer if there aren't that many good ones. | `3` |
| `shortest` | The shortest a clip can be, in seconds. | `20` |
| `longest` | The longest a clip can be, in seconds. This includes the closing screen, which is about 3 seconds. At 60, the preacher speaks for about 57 seconds at most. A program can't post more than 90 seconds to Facebook, so ChurchKit doesn't pick anything longer than that. | `60` |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

### <a id="hide-stream"></a>Hide the live stream

`hide-stream`. After the sermon is posted by itself, the agent hides the livestream it came from, so people find the sermon instead of the whole service. ChurchKit saves that the livestream is hidden, and the website stops playing from it.

- **Task:** [Retire a posting](tasks.md#retire-a-posting).
- **Works best for:** You livestream the service and then post the sermon as its own video.
- **Cost:** Your agent does the work.

Settings (the church's go in `config/hide-stream.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `place` | The name the livestream has in a sermon's record. | `"stream"` |
| `action` | What to do with the livestream: "unlist" (people can still open it with the link), "private" (only the church can see it) or "delete". | `"unlist"` |
| `how` | How your agent changes a video on that site. Write this down during setup: which connection or tool to use, and which account. | none: the church gives it |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

Set-up:

- The church has said that its live streams may be hidden once the sermon is posted. Ask the church. Some churches keep the whole service up on purpose.

### <a id="make-bulletin"></a>Make the bulletin

`make-bulletin`. Makes a bulletin you can print, as a PDF, flat or folded. You choose what goes in it: a cover, the order of service, announcements, events, who's serving, room for notes, and more. The colors, fonts and layout come from your church's design (docs/design-language.md). It never prints notes meant for the people who serve.

- **Task:** [Make a bulletin](tasks.md#make-a-bulletin).
- **Works best for:** You hand out a printed bulletin.
- **Cost:** Free. A few seconds.

Settings (the church's go in `config/make-bulletin.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `way` | Leave this empty to use your church's choice in design/design.toml ([bulletin] way). Set "template" on a step to always use the approved design there. | `""` |
| `layout` | How to use the paper. "flat": full pages. "folded": a booklet, two pages on each side. "threefold": one sheet folded in thirds, with three panels on each side. "half": the same small page twice on each sheet, to cut in two. The pages come out in the right order when you print on both sides and flip on the short edge. | `"flat"` |
| `paper` | The paper size: letter, legal, tabloid, half-letter, a3, a4, a5, or the width and height, such as "8.5in x 14in". | `"letter"` |
| `blocks` | What to print, in order. Each one starts with [[blocks]] and names its `block`. ChurchKit comes with "cover", "text" (your own words, as many as you want), "order", "serving" and "notes". You can add your own in custom/blocks/. To show one piece of your data, use `piece` instead, and to list your own records, like events, use `type`. `title` adds a heading, and `page` = "new", "back" or "side" says where it goes. | `[{"block": "cover"}, {"block": "order"}]` |
| `songs` | How to print songs: "title"; "number", the title with its hymnal number and tune; "first-line", the hymnal number (name the hymnal in `hymnal`) and the first line of the song; or "words", with full lyrics. You need a license to print the lyrics of a song that's under copyright. | `"number"` |
| `hymnal` | The hymnal your church uses, for songs that are in more than one: "Trinity Hymnal". Leave it empty to print every number. | `""` |
| `readings` | How to print Scripture readings: "words" for the full text, or "reference" for just the reference. A responsive reading is always printed in full. | `"words"` |
| `leaders` | Whether to print who leads each part. The preacher's name is always printed. | `false` |
| `posture` | How to show when to stand, sit or kneel: "words" next to each part, a "star" where people stand, with a note at the end, or "none". | `"words"` |
| `postures` | Your church's own words for these: `stand`, `sit`, `kneel`, and `star`, for what the star means. | see `uv run kit tool make-bulletin` |
| `ccli_licence` | Your church's CCLI license number. It's printed with the lyrics of any song that has a CCLI number. Leave it empty for none. | `""` |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

Set-up:

- The program that prints the bulletin is installed. Run `uv sync --extra services`, with any other extra this machine uses (`uv sync --extra services --extra transcribe`).
- The program that draws codes to scan is installed. Run `uv sync --extra services`, with any other extra this machine uses (`uv sync --extra services --extra transcribe`).

### <a id="make-card"></a>Make the sermon's card

`make-card`. Makes the sermon's artwork, called its card. The website, the video and your posts all use it. It shows the title, passage, speaker and date in your church's look. Normally, the agent makes a new card each week, based on what you've told it and the cards you've approved before. ChurchKit checks that every word is there and easy to read, and you approve it. You can also approve one design, and ChurchKit fills it in every week by itself. If a week doesn't fit that design, it makes a plain card and tells the person who approves it. `uv run kit design status` shows which way you're using.

- **Task:** [Make a slide](tasks.md#make-a-slide).
- **Works best for:** Every church. If nobody has time to approve a card each week, use one design: uv run kit design way card template.
- **Cost:** Free with one design. For a new card each week, it depends on the tools your agent uses to make the art.

Settings (the church's go in `config/make-card.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `way` | Leave this empty to use your church's choice in design/design.toml ([card] way). Set "template" on a step to always use the approved design there, with no new art. That helps when you're working through a lot of old sermons. | `""` |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

Set-up:

- The programs that draw and check a card are installed. Run `uv sync --extra services`, with any other extra this machine uses (`uv sync --extra services --extra transcribe`).

### <a id="make-clip"></a>Make a clip from its sound

`make-clip`. Makes a short vertical video from the audio of a sermon, with graphics that move with the preacher's voice, captions that light up as they're spoken, and a closing screen. Normally, the agent designs each clip, using light, shapes, a photo or older artwork. ChurchKit draws it and checks it, and you approve it. You can also approve one design, and ChurchKit uses it for every clip. If it can't use that design, it makes a plain clip and tells the person who approves it. `uv run kit design status` shows which way you're using.

- **Task:** [Make a clip from sound](tasks.md#make-a-clip-from-sound).
- **Works best for:** You only have audio of your sermons. You don't need a graphics card. On a computer with two processors it takes several minutes, and it tells you how long before it starts.
- **Cost:** Free with one design. For a new design each time, it depends on the tools your agent uses. A clip doesn't need a picture.

Settings (the church's go in `config/make-clip.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `way` | Leave this empty to use your church's choice in design/design.toml ([clip] way). Set "template" on a step to always use the approved design there. | `""` |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

Set-up:

- The programs that draw a clip are installed. Run `uv sync --extra services`, with any other extra this machine uses (`uv sync --extra services --extra transcribe`).
- ffmpeg is installed. Install ffmpeg (ffmpeg.org), which the kit uses for every recording and video.

### <a id="make-presentation"></a>Make the slides

`make-presentation`. Makes the slides for a service in your church's look, with song lyrics in the order you sing them, Scripture readings, and responsive readings with the people's part easy to see. It never puts more on a slide than people can read from the back of the room. You get the slides three ways: a folder of pictures, a PDF and a PowerPoint file. Each slide is a picture (16:9; 1080, 1440 or 2160 pixels high, set in design/design.toml under [slides] size), so you can't edit the words on it. Fix a word in the order of service or the song, and ChurchKit makes the slides again in seconds. It uses your design once you've approved it. Until then, or if it can't use your design, it makes plain slides and tells the person who approves them.

- **Task:** [Make a presentation](tasks.md#make-a-presentation).
- **Works best for:** You show words on a screen.
- **Cost:** Free. A few seconds.

Settings (the church's go in `config/make-presentation.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `way` | Leave this empty to use your church's choice in design/design.toml ([slides] way). Set "template" on a step to always use the approved design there. | `""` |
| `hand_on` | Which version later steps send: "powerpoint" (works with PowerPoint, Keynote, Google Slides, ProPresenter and OpenLP), "pdf", or "pictures" (all the pictures in one zip file). ChurchKit always makes all three and keeps them in the step's folder. | `"powerpoint"` |
| `ccli_licence` | Your church's CCLI license number. You need a license to show a song that has a CCLI number. If this is empty, ChurchKit reminds the person who approves the slides. | `""` |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

Set-up:

- The program that writes PowerPoint files is installed. Run `uv sync --extra services`, with any other extra this machine uses (`uv sync --extra services --extra transcribe`).

### <a id="read-picture"></a>Read the sermon's details from its picture

`read-picture`. Reads the title, speaker and passage from the sermon's picture, like a title slide, a thumbnail or a frame of the video. If something isn't in the picture, it leaves it blank.

- **Task:** [Read details from a picture](tasks.md#read-details-from-a-picture).
- **Works best for:** Your slides or thumbnails show the sermon's details, and nobody types them in. Your agent has to be able to look at pictures.
- **Cost:** The agent looks at one picture. Free with Gemini's free tier.

Settings (the church's go in `config/read-picture.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `answered_by` | Who answers: a provider that offers the service `answering` (`uv run kit providers`). "agent", the default, is the church's own agent, which does the job itself; "gemini" is a model the kit asks in the agent's place. | `"agent"` |
| `model` | With a provider that answers, the model to ask; left empty, the provider's own `model` setting. With the agent, a label saved with the answer. | `""` |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

### <a id="read-transcript"></a>Read the transcript

`read-transcript`. Reads the sermon's transcript and writes a short summary. It also picks topics from your church's list, marks which parts of the sermon cover each topic, finds the main passage, and cleans up the title. If the recording is the whole service, it finds where the sermon starts and ends. Everything comes from the transcript. It never guesses.

- **Task:** [Read the transcript](tasks.md#read-the-transcript).
- **Works best for:** Every sermon with a transcript. Your agent can do it, or you can use Gemini, which is free for this.
- **Cost:** The agent reads about 15,000 words for an hour-long sermon. Free with Gemini's free tier.

Settings (the church's go in `config/read-transcript.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `answered_by` | Who answers: a provider that offers the service `answering` (`uv run kit providers`). "agent", the default, is the church's own agent, which does the job itself; "gemini" is a model the kit asks in the agent's place. | `"agent"` |
| `model` | With a provider that answers, the model to ask; left empty, the provider's own `model` setting. With the agent, a label saved with the answer. | `""` |
| `preacher` | How summaries should refer to the preacher. It completes the sentence "Refer to the preacher ...". If a sermon has no speaker, the summary doesn't name anyone. | see `uv run kit tool read-transcript` |
| `title_from` | Where the title comes from. "details" keeps the title the sermon already has and cleans it up. "picture" reads it from the sermon's picture, which helps if your recordings all have names like "Sunday Service - June 14". If the picture has no title, the sermon keeps the one it has. | `"details"` |
| `title_when_missing` | What to do if a sermon has no title. "leave" waits for someone to add one. "write" writes one from the sermon, using the preacher's own name for it if there is one. Only use "write" if someone checks the title before it goes out. | `"leave"` |
| `whole_service` | Set this to true if the recording is the whole service. It then finds where the sermon starts and ends. | `false` |
| `new_topics` | Whether it can add a new topic to data/topics.json when nothing on your list fits. | `true` |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

### <a id="remind"></a>Remind somebody

`remind`. Reminds a person, everyone with a title, or whoever has a role at the next service. ChurchKit looks up who that is and writes the message. Your agent sends it, in the way each person is reached.

- **Task:** [Remind somebody](tasks.md#remind-somebody).
- **Works best for:** A reminder that comes around, like telling whoever runs the slides on Saturday morning. `uv run kit remind` writes the flow for it.
- **Cost:** Free. Seconds.

Settings (the church's go in `config/remind.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `role` | Whoever does this at the next service, in the words your order of service uses for it, such as "slides". | `""` |
| `title` | Everyone with this title, such as "deacon". | `""` |
| `person` | One person, by the name you've saved. | `""` |
| `message` | What the reminder says. These blanks are filled in: {name}, {role}, {service}, {day} and {time}. Leave it empty for a short message about the role at the next service. | `""` |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

### <a id="service-from-a-person"></a>Take an order of service from a person

`service-from-a-person`. The agent enters the order of service from whatever you give it: a message in the chat, a document or a photo of a page.

- **Task:** [Take an order of service](tasks.md#take-an-order-of-service).
- **Works best for:** You don't plan your services in software ChurchKit can read.
- **Cost:** The agent reads one page.

Given when a sermon is begun (`uv run kit start FLOW --name value`):

- `--date`: The day of the service, as YYYY-MM-DD.
- `--name`: What the church calls the service.
- `--file`: The document or photo, as a path on this computer.
- `--text`: The order of service, typed out.

Settings (the church's go in `config/service-from-a-person.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

### <a id="who-is-preaching"></a>Say who is preaching in a clip's video

`who-is-preaching`. Finds each camera change in the clip's video, takes one picture of each shot, and puts a number on every person in it. The agent looks and says which number is the preacher. After that, a program keeps the frame on that person. If your agent can't look at pictures, it sends them to you, and you answer with the numbers.

- **Task:** [Point out the preacher](tasks.md#point-out-the-preacher).
- **Works best for:** You're making a clip from video. The video has to be on this computer or on YouTube.
- **Cost:** The agent looks at one picture for each shot. Most clips have one or two.

Settings (the church's go in `config/who-is-preaching.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `height` | The tallest video to download from YouTube, in pixels: 1080, or 2160 if there is one. A vertical clip only uses a third of the width, so higher is better. | `1080` |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

Set-up:

- ffmpeg is installed. Install ffmpeg from ffmpeg.org, or with the machine's package manager (`winget install ffmpeg`, `brew install ffmpeg`, `apt install ffmpeg`).
- The program that runs the two finders of people is installed. Run `uv sync --extra transcribe`, with any other extra this machine uses.
- The two finders of people are on this machine. They are fetched once, the first time they are needed, from their own projects: YOLOX-tiny (20 MB, Apache 2.0, github.com/Megvii-BaseDetection/YOLOX) and YuNet (0.2 MB, MIT, github.com/opencv/opencv_zoo).

### <a id="words-in-lines"></a>Put a clip's words in lines

`words-in-lines`. The agent compares what was heard with the transcript, decides which words are right, and splits them into short lines for the screen. ChurchKit adds the timing. It refuses a word that nobody said, or a line that leaves one out.

- **Task:** [Put the words in lines](tasks.md#put-the-words-in-lines).
- **Works best for:** Every clip with captions. Run time-words first.
- **Cost:** The agent reads about a hundred words.

Settings (the church's go in `config/words-in-lines.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `longest_line` | About how many characters fit on one line, including spaces. | `24` |
| `most_lines` | About how many lines to show at once. | `4` |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

### <a id="write-clip-posts"></a>Write a clip's posts

`write-clip-posts`. Writes a title and a short caption for a clip, for each place you post it, from what's said in the clip and the sermon's details.

- **Task:** [Write the posts of a clip](tasks.md#write-the-posts-of-a-clip).
- **Works best for:** You post clips of your sermons.
- **Cost:** The agent writes a few lines. Free with Gemini's free tier.

Settings (the church's go in `config/write-clip-posts.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `answered_by` | Who answers: a provider that offers the service `answering` (`uv run kit providers`). "agent", the default, is the church's own agent, which does the job itself; "gemini" is a model the kit asks in the agent's place. | `"agent"` |
| `model` | With a provider that answers, the model to ask; left empty, the provider's own `model` setting. With the agent, a label saved with the answer. | `""` |
| `places` | Where you post clips, such as ["facebook", "youtube"]. You can include a place where you post by hand from your phone, such as "instagram". | none: the church gives it |
| `voice` | How your captions should sound, in a sentence or two. Write it together with your church. | see `uv run kit tool write-clip-posts` |
| `title` | The pattern for a clip's title, using {clip} (the clip's own title), {title} (the sermon's), {speaker} and {passage}. If the sermon doesn't have one of these, it's left out, along with its punctuation. | `"{clip}"` |
| `whole_sermon` | A sentence that tells people where to find the full sermon, such as "The whole sermon is on our YouTube channel and at sermons.example.org." Write it in words, because links under a YouTube Short or on Instagram don't work. Leave it empty to say nothing. | `""` |
| `per_place` | For a place that needs its own style: a table with its own 'voice', its own 'title' pattern, or both. | `{}` |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

### <a id="write-posts"></a>Write the posts

`write-posts`. Writes a title and description for each place you post your sermon, from the summary and the sermon's details. If the sermon has no speaker, the posts don't name anyone.

- **Task:** [Write the posts](tasks.md#write-the-posts).
- **Works best for:** You post your sermons on YouTube, Facebook or your podcast.
- **Cost:** The agent writes a short piece for each place. Free with Gemini's free tier.

Settings (the church's go in `config/write-posts.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `answered_by` | Who answers: a provider that offers the service `answering` (`uv run kit providers`). "agent", the default, is the church's own agent, which does the job itself; "gemini" is a model the kit asks in the agent's place. | `"agent"` |
| `model` | With a provider that answers, the model to ask; left empty, the provider's own `model` setting. With the agent, a label saved with the answer. | `""` |
| `places` | Where you post sermons, such as ["youtube", "facebook"]. | none: the church gives it |
| `voice` | How your posts should sound, in a sentence or two. Write it together with your church. | see `uv run kit tool write-posts` |
| `title` | The pattern for a post's title, using {title}, {speaker}, {passage} and {date}. If the sermon doesn't have one of these, it's left out, along with its punctuation. | `"{title} \| {passage}"` |
| `per_place` | For a place that needs its own style: a table with its own 'voice', its own 'title' pattern, or both. It replaces the settings above for that place only. For example: per_place = { facebook = { voice = "Two short lines. No speaker, no link.", title = "{title}" } }. | `{}` |
| `from_transcript` | Give the writer the whole transcript instead of just the summary. The posts turn out better, but there's about fifty times as much to read. | `false` |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

## Tools a person does

Something only a person can hand over.

### <a id="hand-over"></a>Hand over the recording

`hand-over`. Adds the recording to a sermon that you started planning before it was preached. Any step that needs the recording waits for this one.

- **Task:** [Receive the recording](tasks.md#receive-the-recording).
- **Works best for:** Your flow starts with `plan`. If your flow starts with the recording, use take-in instead.
- **Cost:** Free.

Given when it is run:

- `--file` (required): The recording: an audio or video file on this computer. ChurchKit keeps its own copy in work/, so you can move or change the original afterward.

Set-up:

- ffmpeg is installed (it tells the kit what kind of file it was given). Install ffmpeg from ffmpeg.org, or with the machine's package manager (`winget install ffmpeg`, `brew install ffmpeg`, `apt install ffmpeg`).

### <a id="plan"></a>Plan a sermon

`plan`. Starts a sermon before it's preached. You only need the date. Add the title, speaker and passage if you know them. ChurchKit never replaces what you enter here.

- **Task:** [Plan a sermon](tasks.md#plan-a-sermon).
- **Works best for:** You want the artwork or the posts ready before Sunday. Add the recording later with hand-over.
- **Cost:** Free.

Given when a sermon is begun (`uv run kit start FLOW --name value`):

- `--date` (required): The day it will be preached, written like 2026-03-08.
- `--title`: The sermon's title, if you know it.
- `--speaker`: Who will preach.
- `--passage`: The passage, written like "John 10:1-18".

### <a id="take-in"></a>Take in a recording

`take-in`. Starts a sermon from a recording you send in. You only need the file. You can add the date, title, speaker and passage now, or let other steps find them later.

- **Task:** [Take in a recording](tasks.md#take-in-a-recording).
- **Works best for:** Your sermon starts as a file, like a video from a camera or a recording from the sound board.
- **Cost:** Free.

Given when a sermon is begun (`uv run kit start FLOW --name value`):

- `--file` (required): The recording: an audio or video file on this computer. ChurchKit keeps its own copy in work/, so you can move or change the original afterward.
- `--date`: The day it was preached, such as 2026-03-08.
- `--title`: The sermon's title.
- `--speaker`: Who preached. If you leave it out, the speaker setting is used. If that's empty too, the sermon doesn't name anyone.
- `--passage`: The passage it was preached from, such as "Ephesians 6:10-20".

Settings (the church's go in `config/take-in.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `date_when_missing` | What date to use when you don't give one and the file name doesn't have one: "ask" leaves it blank for someone to fill in, "last-sunday" uses the most recent Sunday, and "today" uses today. | `"ask"` |
| `speaker` | Your regular preacher's name, to use when nobody gives one. You can still change it for one sermon with `uv run kit set`. Leave it empty if you don't have one. The sermon then doesn't name anyone, on the card, in the posts or on the website. | `""` |

Set-up:

- ffmpeg is installed (it tells the kit what kind of file it was given). Install ffmpeg from ffmpeg.org, or with the machine's package manager (`winget install ffmpeg`, `brew install ffmpeg`, `apt install ffmpeg`).

## Tools that work through a provider

What they do is the same for every church; how they get in to the outside system is the provider's, by the way in the church chose. Where that way is a program, code runs the step. Where it is instructions, the agent does it. [Providers](providers.md) lists them.

### <a id="fetch-recording"></a>Fetch the recording

`fetch-recording`. Downloads a sermon's recording from where it's posted, so other steps can use it. YouTube videos come through the provider `youtube` (with the program yt-dlp, and no account), and podcast episodes come through `podcast`. If the recording is somewhere else, like an audio file on your church's website, it downloads the file directly. It tells you which one it used.

- **Task:** [Fetch the recording](tasks.md#fetch-the-recording).
- **Works best for:** Your sermons are already posted somewhere. Podcast audio downloads from anywhere. For YouTube, you need a home or office internet connection, because YouTube blocks downloads from GitHub and most online servers.
- **Cost:** Free. It downloads one file, from a few dozen megabytes for audio to a few gigabytes for a long video.

Settings (the church's go in `config/fetch-recording.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `provider` | The provider to download through. Leave it empty, and ChurchKit chooses based on where the sermon plays: the provider with the same name, `youtube` for a YouTube video, or none for a direct web address. | `""` |
| `want` | What to download when both are available: "audio" (smaller, and enough for a transcript) or "video" (needed to cut the sermon's video out of a livestream). | `"audio"` |
| `place` | Where to download from, using the name in the sermon's record. Leave it empty to use the first place that plays. | `""` |
| `height` | The tallest video to download, in pixels. | `1080` |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

### <a id="file-in-storage"></a>File the recording in the church's storage

`file-in-storage`. Moves the original recording from the folder it arrived in to the folder for finished recordings, so the first folder only has the ones that still need work. It never copies or deletes a recording.

- **Task:** [File the recording](tasks.md#file-the-recording).
- **Works best for:** Your recordings arrive in a shared folder (take-from-storage). Use this as the last step, after the sermon is posted everywhere.
- **Cost:** Free. Your agent does the work, unless the way in is a program.

Settings (the church's go in `config/file-in-storage.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `provider` | The provider this is done through. Left empty, it is the provider named like the place, or the only one that offers what the tool needs. | `""` |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

### <a id="find-post"></a>Find the sermon's post in a place

`find-post`. Looks for this sermon's post in one place and saves the link. It doesn't post anything. Use it when you post somewhere yourself and want the link on your website. If the post isn't there yet, the step waits and checks again next time.

- **Task:** [Find a posting](tasks.md#find-a-posting).
- **Works best for:** You post to a place by hand and want ChurchKit to find the link. You don't need this with the `post` tool, which already checks before it posts.
- **Cost:** Free. Your agent does the work, unless the way in is a program.

Settings (the church's go in `config/find-post.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `provider` | The provider to use. Leave it empty to use the one with the same name as the place. | `""` |
| `place` | Where to look, using the name in the sermon's record: "youtube", "spotify", "facebook", or another provider you've added. Set it on each step: with = { place = "facebook" }. | none: the church gives it |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

### <a id="import-podcast"></a>Import from a podcast feed

`import-podcast`. Reads your church's podcast feed and starts a sermon for each episode, with its title, date, picture and audio. It finds the speaker and passage in the episode's description. It works with any podcast service. When you run it again, it adds new episodes and fills in anything the feed didn't have before. The feed's address is the `podcast` provider's setting `feed`, in config/podcast.toml.

- **Task:** [Import what is already posted](tasks.md#import-what-is-already-posted).
- **Works best for:** You already post your sermons as a podcast. It runs anywhere, including on GitHub.
- **Cost:** Free. It checks the feed once each time it runs.

Given when a sermon is begun (`uv run kit start FLOW --name value`):

- `--limit`: The most new sermons to add at once, starting with the newest. Use it to try a few before you bring in the rest.
- `--feed_file`: Read the feed from a file on this computer instead of from the web.

Settings (the church's go in `config/import-podcast.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `provider` | The provider that reads the feed. | `"podcast"` |
| `place` | The name this podcast has in a sermon's record. | `"podcast"` |
| `speaker` | Your regular preacher's name, to use when an episode's description doesn't name the preacher. Leave it empty if you don't have one. The sermon then doesn't name anyone, on the card, in the posts or on the website. | `""` |
| `since` | Skip anything posted before this day, written like "2026-12-01". Use it if you only want new sermons. Leave it empty to bring in everything. | `""` |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

### <a id="import-youtube"></a>Import from YouTube

`import-youtube`. Reads your church's YouTube playlist or channel and starts a sermon for each video, with its title, date and thumbnail. It finds the passage in the title or description. It skips videos that are private, deleted, upcoming or live now, and checks them again next time. Set the playlist or channel in the `youtube` provider's setting `import_from`. It uses the program yt-dlp, so you don't need an account.

- **Task:** [Import what is already posted](tasks.md#import-what-is-already-posted).
- **Works best for:** You already post your sermons or livestreams on YouTube. You need a home or office internet connection, because YouTube blocks GitHub and most online servers.
- **Cost:** Free. It checks the list once, then looks up each new video, two seconds apart.

Given when a sermon is begun (`uv run kit start FLOW --name value`):

- `--video`: The address of one video to bring in, instead of what `import_from` names.
- `--limit`: The most new videos to look up at once, in the order they're listed.

Settings (the church's go in `config/import-youtube.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `provider` | The provider that reads YouTube. | `"youtube"` |
| `place` | The name YouTube has in a sermon's record. | `"youtube"` |
| `speaker` | Your regular preacher's name, to use when a video's description doesn't name the preacher. Leave it empty if you don't have one. The sermon then doesn't name anyone, on the card, in the posts or on the website. | `""` |
| `since` | Skip anything posted before this day, written like "2026-12-01". Use it if you only want new sermons. Leave it empty to bring in everything. | `""` |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

### <a id="library-from-planner"></a>Take in songs from the planning system

`library-from-planner`. Brings songs from your planning software, like ChurchTrac, into your song library. The agent copies each song just as it's typed there, and ChurchKit splits it into verses and works out the order. When you do it again, it recognizes the songs you already have and only brings in what's new.

- **Task:** [Take in songs](tasks.md#take-in-songs).
- **Works best for:** You keep your songs in your planning software.
- **Cost:** The agent reads about a page for each song.

Given when a sermon is begun (`uv run kit start FLOW --name value`):

- `--titles`: Only bring in songs with these titles, separated by "; ". Leave it out to bring in every song.
- `--file`: The songs the agent read, as a JSON file.

Settings (the church's go in `config/library-from-planner.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `provider` | The provider this is done through. Left empty, it is the provider named like the place, or the only one that offers what the tool needs. | `""` |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

### <a id="post"></a>Post the sermon to a place

`post`. Posts the sermon in one place, with the title and description written for it, and saves the link. Use one step for each place: YouTube, Spotify, Facebook, or another provider you've added.

- **Task:** [Post to a place](tasks.md#post-to-a-place).
- **Works best for:** You want your sermons posted for you. Set up each place first, and approve a test post.
- **Cost:** Free to post. Your agent does the work, unless the way in is a program.

Settings (the church's go in `config/post.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `provider` | The provider to use. Leave it empty to use the one with the same name as the place. | `""` |
| `place` | Where this step posts: "youtube", "spotify", "facebook", or another provider you've added. Set it on each step: with = { place = "youtube" }. | none: the church gives it |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

### <a id="post-clip"></a>Post a clip to a place

`post-clip`. Posts a clip in one place, with the title and caption written for it, and saves the link. On Facebook it's a Reel, and on YouTube it's a Short. Use one step for each place. It never posts the same clip twice, or another clip of the same part of the sermon.

- **Task:** [Post a clip](tasks.md#post-a-clip).
- **Works best for:** You want your clips posted for you. Set up each place first, and approve a test clip. For anywhere else, send the clip to your phone (`send`).
- **Cost:** Free to post. Your agent does the work, unless the way in is a program.

Settings (the church's go in `config/post-clip.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `provider` | The provider to use. Leave it empty to use the one with the same name as the place. | `""` |
| `place` | Where this step posts: "facebook", "youtube", or another provider you've added. Set it on each step: with = { place = "facebook" }. | none: the church gives it |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

### <a id="post-story"></a>Post a clip as a story

`post-story`. Posts a clip as a story on your church's Facebook page. A story has no caption, can't be longer than a minute, and disappears after a day. You can post a clip as a Reel, a story, or both. ChurchKit remembers each story, so it never posts the same one twice. If only the closing screen runs past a minute, it cuts it there.

- **Task:** [Post a clip as a story](tasks.md#post-a-clip-as-a-story).
- **Works best for:** You want your clips in your page's stories. Set up Facebook first, and approve a test story.
- **Cost:** Free to post. Your agent does the work, unless the way in is a program.

Settings (the church's go in `config/post-story.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `provider` | The provider to use. Leave it empty to use the one with the same name as the place, without "-story". | `""` |
| `place` | What the story is called in the clip's record: the place's name, followed by "-story". | `"facebook-story"` |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

### <a id="save"></a>Save the church's work to its repository

`save`. Saves your church's files to GitHub: sermons, services, songs, flows, settings, designs, your agent's notes, and anything in custom/. If the website needs to change, it's rebuilt afterward. It saves by `git push`, with a token, or through your agent's own connection.

- **Task:** [Save the work](tasks.md#save-the-work).
- **Works best for:** Every church. It's usually the last step of a flow.
- **Cost:** Free. Usually less than a minute.

Settings (the church's go in `config/save.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `provider` | The provider that stores your church's files. | `"github"` |
| `message` | The note saved with the change. {title} becomes the sermon's title, or "12 sermons" when several are saved at once. | `"Sermon data: {title}"` |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

### <a id="send"></a>Send what was made to where it is needed

`send`. Sends something ChurchKit made, like the website, a bulletin, slides or a video, to where you need it. When you send a clip, its cover and caption go with it, so you can post it from your phone.

- **Task:** [Send what was made](tasks.md#send-what-was-made).
- **Works best for:** A bulletin or slides that somebody needs every week. Also the website, if your agent publishes it.
- **Cost:** Free. From a few seconds to a few minutes.

Settings (the church's go in `config/send.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `provider` | The provider this is done through. Left empty, it is the provider named like the place, or the only one that offers what the tool needs. | `""` |
| `what` | What to send: "website" (what `uv run kit make website` built), or a piece that's a file, such as "bulletin". `uv run kit pieces` lists them. | none: the church gives it |
| `to` | Where to send it: "github-pages", "folder", "drive", "email", or another provider that accepts files. `uv run kit providers` lists them. | none: the church gives it |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

### <a id="service-from-planner"></a>Take an order of service from the church's planning system

`service-from-planner`. Reads one service from your planning software, like ChurchTrac. ChurchKit keeps a copy. When something changes, change it in your planning software and have ChurchKit read it again.

- **Task:** [Take an order of service](tasks.md#take-an-order-of-service).
- **Works best for:** You plan your services in software that ChurchKit has a provider for.
- **Cost:** Your agent reads the service in a web browser.

Given when a sermon is begun (`uv run kit start FLOW --name value`):

- `--date` (required): The day of the service, as YYYY-MM-DD.
- `--name`: What the church calls the service, when there is more than one that day.

Settings (the church's go in `config/service-from-planner.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `provider` | The provider this is done through. Left empty, it is the provider named like the place, or the only one that offers what the tool needs. | `""` |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

### <a id="songs-from-planner"></a>Add the words of the songs

`songs-from-planner`. Gets the lyrics for each song in the service from your planning software, with the composers, copyright and CCLI number.

- **Task:** [Add the words of the songs](tasks.md#add-the-words-of-the-songs).
- **Works best for:** You print or show lyrics, and keep them in your planning software.
- **Cost:** Your agent reads each song in a web browser.

Settings (the church's go in `config/songs-from-planner.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `provider` | The provider this is done through. Left empty, it is the provider named like the place, or the only one that offers what the tool needs. | `""` |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

### <a id="take-from-storage"></a>Take in the newest recording from the church's storage

`take-from-storage`. Starts a sermon from the newest recording in your church's shared folder, like a Google Drive folder. It skips recordings it has already used, so running it twice doesn't start the same sermon twice.

- **Task:** [Take in a recording](tasks.md#take-in-a-recording).
- **Works best for:** Someone drops the recording in a shared folder each week, and you want the work to start without anyone sending it in.
- **Cost:** Free. Your agent does the work, unless the way in is a program.

Settings (the church's go in `config/take-from-storage.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `provider` | The provider this is done through. Left empty, it is the provider named like the place, or the only one that offers what the tool needs. | `""` |
| `date_when_missing` | What date to use when the file name doesn't have a date: "ask" leaves it blank for someone to fill in, "last-sunday" uses the most recent Sunday, and "today" uses today. | `"ask"` |
| `speaker` | Your regular preacher's name, to use when nobody gives one. You can still change it for one sermon with `uv run kit set`. Leave it empty if you don't have one. The sermon then doesn't name anyone, on the card, in the posts or on the website. | `""` |
| `instructions` | More for the agent to follow, in the church's own words, given after the tool's own prompt. For what the tool's other settings cannot say. | `""` |

Set-up:

- ffmpeg is installed (it tells the kit what kind of file arrived). Install ffmpeg from ffmpeg.org, or with the machine's package manager (`winget install ffmpeg`, `brew install ffmpeg`, `apt install ffmpeg`).
