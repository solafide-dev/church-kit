<!-- Made by spec/make.py. Change what it's made from in spec/, and not this page. -->

# The list of providers

Every provider that comes with ChurchKit, 33 of them. Each one is one way to do certain tools. [Tools and providers](tools.md#one-provider-is-one-way) explains how a church sets one up.

> **Proposed.** What a provider is, is decided. This list isn't. Open: [Which providers should ChurchKit come with?](open-questions.md#helper-tools)

**On this computer**

| Provider | Its tools | Who does the work | Works with |
| --- | --- | --- | --- |
| [ChurchKit itself](#churchkit) | All that need nothing from outside | Code and the agent | Anywhere |
| [Whisper](#whisper) | [`transcribe`](tool-list.md#transcribe), [`time-words`](tool-list.md#time-words) | Code | Anywhere |
| [Cohere Transcribe](#cohere) | [`transcribe`](tool-list.md#transcribe), [`time-words`](tool-list.md#time-words) | Code | Anywhere |
| [A folder on this computer](#folder) | [`ingest-recording`](tool-list.md#ingest-recording), [`file-recording`](tool-list.md#file-recording), [`put-file`](tool-list.md#put-file), [`list-files`](tool-list.md#list-files), [`get-file`](tool-list.md#get-file), [`publish-website`](tool-list.md#publish-website) | Code | Anywhere |
| [OpenLP](#openlp) | [`import-songs`](tool-list.md#import-songs) | Code | Anywhere |

**Where sermons are posted**

| Provider | Its tools | Who does the work | Works with |
| --- | --- | --- | --- |
| [YouTube by browser](#youtube-browser) | [`post-video`](tool-list.md#post-video), [`post-short`](tool-list.md#post-short), [`find-post`](tool-list.md#find-post), [`read-post`](tool-list.md#read-post), [`change-post`](tool-list.md#change-post), [`hide-post`](tool-list.md#hide-post) | The agent | An agent with a browser that can upload files |
| [YouTube through the agent's own connection](#youtube-agent) | [`post-video`](tool-list.md#post-video), [`post-short`](tool-list.md#post-short), [`find-post`](tool-list.md#find-post), [`read-post`](tool-list.md#read-post) | The agent | An agent that's connected to YouTube |
| [YouTube's public pages](#youtube-public) | [`ingest-recording`](tool-list.md#ingest-recording), [`find-post`](tool-list.md#find-post), [`read-post`](tool-list.md#read-post) | Code | Anywhere |
| [Facebook by browser](#facebook-browser) | [`post-video`](tool-list.md#post-video), [`post-message`](tool-list.md#post-message), [`post-short`](tool-list.md#post-short), [`post-story`](tool-list.md#post-story), [`find-post`](tool-list.md#find-post), [`read-post`](tool-list.md#read-post), [`change-post`](tool-list.md#change-post), [`hide-post`](tool-list.md#hide-post) | The agent | An agent with a browser that can upload files |
| [Facebook through the agent's own connection](#facebook-agent) | [`post-video`](tool-list.md#post-video), [`post-short`](tool-list.md#post-short), [`post-story`](tool-list.md#post-story), [`find-post`](tool-list.md#find-post) | The agent | An agent that's connected to Facebook |
| [Facebook with a token](#facebook-token) | [`post-video`](tool-list.md#post-video), [`post-short`](tool-list.md#post-short), [`post-story`](tool-list.md#post-story), [`find-post`](tool-list.md#find-post) | Code | Anywhere |
| [Spotify by browser](#spotify-browser) | [`post-audio`](tool-list.md#post-audio), [`find-post`](tool-list.md#find-post), [`read-post`](tool-list.md#read-post) | Code and the agent | An agent with a browser that can upload files |
| [A podcast's feed](#podcast-feed) | [`ingest-recording`](tool-list.md#ingest-recording), [`find-post`](tool-list.md#find-post), [`read-post`](tool-list.md#read-post) | Code | Anywhere |
| [A person posts it](#by-hand) | [`post-short`](tool-list.md#post-short) | Code and the agent | Anywhere |

**Where files are**

| Provider | Its tools | Who does the work | Works with |
| --- | --- | --- | --- |
| [Google Drive by browser](#drive-browser) | [`ingest-recording`](tool-list.md#ingest-recording), [`file-recording`](tool-list.md#file-recording), [`put-file`](tool-list.md#put-file), [`list-files`](tool-list.md#list-files), [`get-file`](tool-list.md#get-file) | The agent | An agent with a browser that can upload and download files |
| [Google Drive through the agent's own connection](#drive-agent) | [`ingest-recording`](tool-list.md#ingest-recording), [`file-recording`](tool-list.md#file-recording), [`put-file`](tool-list.md#put-file), [`list-files`](tool-list.md#list-files), [`get-file`](tool-list.md#get-file) | The agent | An agent that's connected to Google Drive |
| [Google Drive with a script](#drive-script) | [`ingest-recording`](tool-list.md#ingest-recording), [`file-recording`](tool-list.md#file-recording), [`list-files`](tool-list.md#list-files), [`get-file`](tool-list.md#get-file) | Code | Anywhere |

**How people are reached**

| Provider | Its tools | Who does the work | Works with |
| --- | --- | --- | --- |
| [The agent's main chat](#chat) | [`send-message`](tool-list.md#send-message), [`read-replies`](tool-list.md#read-replies) | The agent | Anywhere |
| [Muse Network](#muse-network) | [`send-message`](tool-list.md#send-message), [`read-replies`](tool-list.md#read-replies) | The agent | Only Muse. An agent that's connected to Muse Network |
| [Muse's own mailbox](#muse-mail) | [`send-message`](tool-list.md#send-message), [`read-replies`](tool-list.md#read-replies) | The agent | Only Muse. An agent that's connected to its own mailbox |
| [Gmail through the agent's own connection](#gmail) | [`send-message`](tool-list.md#send-message), [`read-replies`](tool-list.md#read-replies) | The agent | An agent that's connected to a Gmail account |
| [A mail server](#mail-server) | [`send-message`](tool-list.md#send-message) | Code | Anywhere |

**Where services and songs are planned**

| Provider | Its tools | Who does the work | Works with |
| --- | --- | --- | --- |
| [ChurchTrac by browser](#churchtrac-browser) | [`read-service`](tool-list.md#read-service), [`read-songs`](tool-list.md#read-songs), [`import-songs`](tool-list.md#import-songs) | The agent | An agent with a browser |

**Where the church's work is saved**

| Provider | Its tools | Who does the work | Works with |
| --- | --- | --- | --- |
| [GitHub](#github) | [`save-work`](tool-list.md#save-work), [`get-work`](tool-list.md#get-work) | Code | Anywhere |
| [GitHub with a token](#github-token) | [`save-work`](tool-list.md#save-work), [`get-work`](tool-list.md#get-work) | Code | Anywhere |
| [GitHub through the agent's own connection](#github-agent) | [`save-work`](tool-list.md#save-work), [`get-work`](tool-list.md#get-work) | Code and the agent | An agent that's connected to GitHub |

**Where the website is**

| Provider | Its tools | Who does the work | Works with |
| --- | --- | --- | --- |
| [GitHub Pages](#github-pages) | [`publish-website`](tool-list.md#publish-website) | Code | Anywhere |
| [GitHub Pages with a token](#github-pages-token) | [`publish-website`](tool-list.md#publish-website) | Code | Anywhere |
| [GitHub Pages, made by GitHub](#github-pages-action) | [`publish-website`](tool-list.md#publish-website) | Code | Anywhere |
| [The church's main website, built at GitHub](#church-website-key) | [`rebuild-website`](tool-list.md#rebuild-website) | Code | Anywhere |
| [The church's main website, built at a web host](#church-website-hook) | [`rebuild-website`](tool-list.md#rebuild-website) | Code | Anywhere |

**Helpers**

Two kinds are still missing here: a new session of the agent itself, and an AI on the command line, like Claude Code. A church can use those, too.

| Provider | Its tools | Who does the work | Works with |
| --- | --- | --- | --- |
| [Gemini](#gemini) | [`think`](tool-list.md#think) | Code | Anywhere |

**The people who make ChurchKit**

| Provider | Its tools | Who does the work | Works with |
| --- | --- | --- | --- |
| [Reports on GitHub](#github-reports) | [`post-report`](tool-list.md#post-report), [`find-report`](tool-list.md#find-report), [`remove-report`](tool-list.md#remove-report) | Code and the agent | An agent with a browser |

## churchkit

**ChurchKit itself.** ChurchKit's own tools. It's always there, and there's nothing to set up.

| | |
| --- | --- |
| **Works with** | Anywhere |
| **More than once** | No |
| **What it costs** | It depends. Where the agent does the work, it counts toward what the church pays for its agent. |
| **Before 0.12** | its own tools |

| Tool | Who does it | What it can't take |
| --- | --- | --- |
| [`ingest-recording`](tool-list.md#ingest-recording) | Code |  |
| [`cut-recording`](tool-list.md#cut-recording) | Code. Needs ffmpeg; heavy |  |
| [`level-audio`](tool-list.md#level-audio) | Code. Needs ffmpeg; heavy |  |
| [`make-subtitles`](tool-list.md#make-subtitles) | Code |  |
| [`find-sermon`](tool-list.md#find-sermon) | The agent, with only words |  |
| [`write-summary`](tool-list.md#write-summary) | The agent, with only words |  |
| [`write-posts`](tool-list.md#write-posts) | The agent, with only words |  |
| [`make-title-card`](tool-list.md#make-title-card) | Code and the agent. Needs typst |  |
| ↳ `design` | The agent, with files | Designs this week's Sermon Title Card. It's skipped if the church uses one design. It hands on `design`: the design, a Typst file in `files/`. It hands on `shown`: which fields of the sermon are on it. |
| ↳ `draw` | Code | Draws it, and checks that every word is there and can be read. |
| [`read-picture`](tool-list.md#read-picture) | The agent, with files |  |
| [`grab-frame`](tool-list.md#grab-frame) | Code. Needs ffmpeg |  |
| [`make-video`](tool-list.md#make-video) | Code. Needs ffmpeg; heavy |  |
| [`find-clips`](tool-list.md#find-clips) | Code and the agent. Needs onnxruntime |  |
| ↳ `measure` | Code | If there's a video: finds where the camera changes, and how large the preacher's face is. |
| ↳ `choose` | The agent, with only words | Reads the transcript and picks the parts. It hands on `parts`: each part: its title, where it starts and ends, why it was chosen, and what could be taken the wrong way. |
| ↳ `begin` | Code | Begins a clip for each part that isn't one already. |
| [`words-in-lines`](tool-list.md#words-in-lines) | The agent, with only words |  |
| [`find-preacher`](tool-list.md#find-preacher) | Code and the agent. Needs ffmpeg and onnxruntime |  |
| ↳ `shots` | Code | Finds each camera change, takes one picture of each shot, and puts a number on every person in it. |
| ↳ `look` | The agent, with files | Says which number is the preacher. It hands on `preacher`: for each shot, in order: the number of the person who's preaching, or 0 if nobody is. |
| ↳ `follow` | Code | Finds where that person is during the whole clip. |
| [`make-clip`](tool-list.md#make-clip) | Code and the agent. Needs ffmpeg and typst; heavy |  |
| ↳ `design` | The agent, with files | Designs this clip. It's skipped for one from the film, and if the church uses one design. It hands on `design`: the design, a Python file in `files/` that only draws. |
| ↳ `draw` | Code | Crops the film, or makes the clip from the sound, and checks that the words can be read. |
| [`write-clip-posts`](tool-list.md#write-clip-posts) | The agent, with only words |  |
| [`find-songs`](tool-list.md#find-songs) | Code |  |
| [`add-readings`](tool-list.md#add-readings) | Code |  |
| [`make-bulletin`](tool-list.md#make-bulletin) | Code and the agent. Needs typst |  |
| ↳ `design` | The agent, with files | Designs it. It's skipped if the church uses one design. It hands on `design`: the design, a Typst file in `files/`. |
| ↳ `draw` | Code | Makes the PDF, and checks that every line of the service is on it. |
| [`make-slides`](tool-list.md#make-slides) | Code and the agent |  |
| ↳ `design` | The agent, with files | Designs them. It's skipped if the church uses one design. It hands on `design`: the design, a file in `files/`. |
| ↳ `draw` | Code | Makes the slides, in the form that the tool gives, and checks that no slide has more words than people can read. |
| [`make-openlp`](tool-list.md#make-openlp) | Code |  |
| [`make-website`](tool-list.md#make-website) | Code |  |
| [`notify`](tool-list.md#notify) | Code |  |
| [`list-people`](tool-list.md#list-people) | Code | `people`: `csv`. A table with a column for the name. Columns for a role and an email address are read too, and no others. |
| [`ask-agent`](tool-list.md#ask-agent) | The agent, with only words |  |
| [`ask`](tool-list.md#ask) | Code and the agent |  |
| ↳ `send` | Code | Makes a question of it. It goes to each person in the way that they're reached. |
| ↳ `answer` | A person | Answers it. |
| ↳ `understand` | The agent, with only words | Hands the answer in: the person's own words, what they mean, and each thing that was asked for. |

**Programs:** `ffmpeg`: `winget install ffmpeg`, `brew install ffmpeg` or `apt install ffmpeg` `typst`: ChurchKit gets it by itself. `onnxruntime`: ChurchKit gets it by itself.

Only for `ingest-recording` with this provider:

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `link` | The address of the file itself, like of a recording on the church's own website. | An address that starts with `https://` | Nothing |

**How it's checked:** code looks. Which of the programs that its tools need are there, and which version is each? If one is missing, only the tools that need it wait.

**What else to know:**

- ffmpeg 9.1 can search forever while it writes AAC sound. Give it `-aac_coder fast`.
- `churchkit.notify` picks the way for each person: the first one in their `reach`. That provider's `send-message` carries it.

## whisper

**Whisper.** A transcriber that runs on the church's own computer. Nothing is sent anywhere. It knows about 100 languages.

| | |
| --- | --- |
| **Works with** | Anywhere |
| **More than once** | Yes |
| **What it costs** | Nothing. An hour of sound takes a few minutes with a graphics card. On a small online server it can take hours. |
| **What it has to reach** | `huggingface.co`, `*.hf.co` |
| **Before 0.12** | the tool `transcribe` |

| Tool | Who does it | What it can't take |
| --- | --- | --- |
| [`transcribe`](tool-list.md#transcribe) | Code. Needs faster-whisper and ffmpeg; heavy |  |
| [`time-words`](tool-list.md#time-words) | Code. Needs faster-whisper and ffmpeg; heavy |  |

**Programs:** `faster-whisper`: ChurchKit gets it by itself. `ffmpeg`: `winget install ffmpeg`, `brew install ffmpeg` or `apt install ffmpeg`

| To set it up | What has to be true | How |
| --- | --- | --- |
| `model` | The model is on this computer | It's downloaded by itself the first time, about 1.6 GB from huggingface.co. |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `model` | Which of Whisper's models to use. | Text | `large-v3-turbo` |
| `device` | What it runs on. `auto` takes a graphics card if there's one that works, and otherwise the processor. | One of `auto`, `cuda`, `cpu` | `auto` |
| `batch_size` | Only for a graphics card: how many parts of the recording to do at one time. 0 goes through it in order. With more, it's faster, and it loses some words where two parts meet. | A whole number, 0 or more | `0` |

Only for `transcribe` with this provider:

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `hint` | A word that it gets wrong every week, like a name. It makes Whisper more likely to skip a sentence, so try it on one sermon first. | Text, up to 200 characters | Nothing |

**How it's checked:** code looks. Is the program there, and the model, and what would it run on?

**What else to know:**

- A very quiet recording is made louder first, for the transcriber alone.
- It says so if the recording has long silences, is very quiet, has an empty channel, or has two channels that cancel each other out.
- Whisper often skips a part, like a reading from Scripture. Those parts are found and transcribed again. The transcript's `heard_again` says which.
- Whisper makes up lines over silence. They're taken out. The transcript's `invented` says which.

## cohere

**Cohere Transcribe.** A second transcriber that runs on the church's own computer. It made clearly fewer mistakes than Whisper when the two were compared. Nothing is sent anywhere.

| | |
| --- | --- |
| **Works with** | Anywhere |
| **More than once** | Yes |
| **What it costs** | Nothing. |
| **What it has to reach** | `huggingface.co`, `*.hf.co` |
| **Before 0.12** | New |

| Tool | Who does it | What it can't take |
| --- | --- | --- |
| [`transcribe`](tool-list.md#transcribe) | Code. Needs transcribe-cpp and ffmpeg; heavy |  |
| [`time-words`](tool-list.md#time-words) | Code. Needs transcribe-cpp and ffmpeg; heavy |  |

**Programs:** `transcribe-cpp`: ChurchKit gets it by itself. `ffmpeg`: `winget install ffmpeg`, `brew install ffmpeg` or `apt install ffmpeg`

| To set it up | What has to be true | How |
| --- | --- | --- |
| `model` | The model is on this computer | It's downloaded by itself the first time, 2.35 GB. |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `device` | What it runs on. `auto` takes a graphics card if there's one that works. An old one is enough. | One of `auto`, `gpu`, `cpu` | `auto` |

**How it's checked:** code looks. Is the program there, and the model, and what would it run on?

**What else to know:**

- It writes down the words of songs, partly wrong. In a recording of a whole service, those have to be left out.
- It keeps "uh" and "um". ChurchKit takes them out.
- It takes no `hint`.
- It knows 14 languages.

## folder

**A folder on this computer.** Any folder that this computer can open: on its own disk, on the office network, or one that a program like Dropbox keeps up to date.

| | |
| --- | --- |
| **Works with** | Anywhere |
| **More than once** | Yes |
| **What it costs** | Nothing. |
| **Its `account`** | What the church calls the folder, like "The office drive". |
| **Before 0.12** | `folder/copy` |

| Tool | Who does it | What it can't take |
| --- | --- | --- |
| [`ingest-recording`](tool-list.md#ingest-recording) | Code |  |
| [`file-recording`](tool-list.md#file-recording) | Code |  |
| [`put-file`](tool-list.md#put-file) | Code |  |
| [`list-files`](tool-list.md#list-files) | Code |  |
| [`get-file`](tool-list.md#get-file) | Code |  |
| [`publish-website`](tool-list.md#publish-website) | Code |  |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `inbox` | The folder for new recordings, as this computer sees it. | Text, up to 500 characters | Nothing |
| `done` | The folder for finished recordings. | Text, up to 500 characters | Nothing |
| `made` | The folder for what ChurchKit makes, like `~/Dropbox/Church`. The website goes here too, if another program puts it online from there. | Text, up to 500 characters | Nothing |

Only for `ingest-recording` with this provider:

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `file` | One certain file, like one that someone handed over. It can be anywhere on this computer. Without it, it looks in `inbox`. | Text, up to 500 characters | Nothing |
| `folder` | Another folder, like one with old recordings. Folders inside it are searched too. | Text, up to 500 characters | Nothing |

**How it's checked:** code looks. Is each folder there, and can a small file be written into it and taken out again?

**What else to know:**

- It's set up from the start, without any folders. So a file that someone hands over can always be brought in.
- ChurchKit never makes the folder. If it isn't there, like a drive that isn't plugged in, the provider isn't working, and the file waits in the outbox.
- ChurchKit keeps a mark of each file that it put there, with the entry in the outbox. The mark is saved before the file is copied. A file with another mark was put there or changed by someone else, and is never written over.
- If the website goes here, the pages of sermons that were taken down are removed too.

## openlp

**OpenLP.** Brings in songs that were exported from OpenLP, or from any other program that writes OpenLyrics files.

| | |
| --- | --- |
| **Works with** | Anywhere |
| **More than once** | No |
| **What it costs** | Nothing. |
| **Before 0.12** | the tool `library-from-openlp` |

| Tool | Who does it | What it can't take |
| --- | --- | --- |
| [`import-songs`](tool-list.md#import-songs) | Code |  |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `folder` | The folder that the songs were exported to. In OpenLP, it's File, Export, Song. | Text | It has to be given |

**How it's checked:** code looks. How many song files are in the folder?

## youtube-browser

**YouTube by browser.** The agent posts videos in YouTube Studio, the way a person would.

| | |
| --- | --- |
| **Works with** | An agent with a browser that can upload files |
| **More than once** | Yes |
| **What it costs** | Nothing. |
| **Its `account`** | The channel's name, as Studio shows it at the top right. |
| **What it has to reach** | `studio.youtube.com`, `youtube.com`, `accounts.google.com` |
| **Before 0.12** | `youtube/website` |

| Tool | Who does it | What it can't take |
| --- | --- | --- |
| [`post-video`](tool-list.md#post-video) | The agent, with a browser | `title`: 100 characters<br>`words`: 5,000 characters<br>`video`: 12 hours long at most. A channel whose phone number isn't verified takes 15 minutes at most, and no picture of your own.<br>`subtitles`: `srt`, `vtt` |
| ↳ its own check | The agent | If a playlist is set: is it there, under that name? |
| [`post-short`](tool-list.md#post-short) | The agent, with a browser | `title`: 100 characters<br>`words`: 5,000 characters<br>`video`: 3 minutes long at most. It has to be upright. That's what makes it a Short. |
| [`find-post`](tool-list.md#find-post) | The agent, with a browser |  |
| [`read-post`](tool-list.md#read-post) | The agent, with a browser |  |
| [`change-post`](tool-list.md#change-post) | The agent, with a browser |  |
| [`hide-post`](tool-list.md#hide-post) | The agent, with a browser |  |

| To set it up | What has to be true | How |
| --- | --- | --- |
| `signed-in` | The browser is signed in to the church's own channel | Open studio.youtube.com. A person types the password, and approves it on their phone if Google wants that. If a code is asked for, the agent gets it itself if it can, best by email, or asks an admin for it. |
| `verified` | The channel's phone number is verified (for `post-video`) | Open youtube.com/verify. YouTube sends a code to a phone. The agent asks an admin for it, and it can be given in the chat or by email. |
| `test-video` | A short test video went up, and was deleted (for `post-video`) | Post a short video that's made for this, so that only people with the link can see it. Look whether it's there with its title, words and subtitles, and delete it. |
| `test-clip` | A short upright test video went up, and was deleted (for `post-short`) | The same way as the video. |
| `may-hide` | The church has said that its livestreams may be hidden once the sermon is posted (for `hide-post`) | Ask the church. Some keep the whole service up on purpose. |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `visibility` | Who can see a new video. With `unlisted`, it's people who have the link. | One of `public`, `unlisted`, `private` | `public` |
| `playlist` | A playlist to add each new sermon to, by its name or address. Clips never go into it. | Text, up to 300 characters | Nothing |
| `made_for_kids` | What to answer when YouTube asks whether the video is made for kids. | `true` or `false` | `false` |

**How it's checked:** the agent is asked. Open studio.youtube.com. Are we still connected, and which channel is it, by the name at the top right? It passes if `channel` is the `account`.

**What else to know:**

- YouTube asks two things about every video: whether it's made for kids, and whether it was altered or made with AI. The second answer is `sermon.ai_content`.
- Who can see the video can't be saved before the question about kids is answered.
- The link works right away. YouTube works on the video for some minutes after that, and its checks can take ten more.
- Subtitles can't be added while the video is still going up. After that, they're added on the video's own page.
- The day it was preached goes in YouTube's field for the recording date. So a video that waited three weeks still has its own date.
- If YouTube says that something is copyrighted, the agent tells the church and doesn't argue with YouTube.
- Studio can open as someone who has no channel, and then offers to make one. The agent never does.
- A video that nobody knows is left alone. It can be made private if the church says so. It's never deleted.
- Links in the words of a Short don't open. The one link that works is "Related video", if the channel has it: the whole sermon goes there.
- Subtitles can be added to a video that's up. That's done if a flow has a step for it, or if someone asks.

## youtube-agent

**YouTube through the agent's own connection.** The agent posts videos with the connection to YouTube that its own app has. Few agents have one that can do all of this.

| | |
| --- | --- |
| **Works with** | An agent that's connected to YouTube |
| **More than once** | No |
| **What it costs** | Nothing. |
| **Its `account`** | The channel's name. |
| **Before 0.12** | `youtube/built-in` |

| Tool | Who does it | What it can't take |
| --- | --- | --- |
| [`post-video`](tool-list.md#post-video) | The agent, with its own connection | `title`: 100 characters<br>`words`: 5,000 characters<br>`video`: 12 hours long at most. A channel whose phone number isn't verified takes 15 minutes at most. |
| [`post-short`](tool-list.md#post-short) | The agent, with its own connection | `title`: 100 characters<br>`words`: 5,000 characters<br>`video`: 3 minutes long at most. It has to be upright. |
| [`find-post`](tool-list.md#find-post) | The agent, with its own connection |  |
| [`read-post`](tool-list.md#read-post) | The agent, with its own connection |  |

| To set it up | What has to be true | How |
| --- | --- | --- |
| `connected` | The agent's connection acts for the church's own channel | Connect it in the agent's app, signed in as the church. |
| `verified` | The channel's phone number is verified (for `post-video`) | Open youtube.com/verify. YouTube sends a code to a phone. The agent asks an admin for it, and it can be given in the chat or by email. |
| `test-video` | A short test video went up, and was deleted (for `post-video`) | Post a short video that's made for this, so that only people with the link can see it. Look whether it's there with its title, words and subtitles. Then it's deleted, by a person if the connection can't. |
| `test-clip` | A short upright test video went up, and was deleted (for `post-short`) | The same way as the video. |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `visibility` | Who can see a new video. | One of `public`, `unlisted`, `private` | `public` |
| `playlist` | A playlist to add each new sermon to. | Text, up to 300 characters | Nothing |
| `made_for_kids` | What to answer when YouTube asks whether the video is made for kids. | `true` or `false` | `false` |

**How it's checked:** the agent is asked. Are we still connected, and which channel does the connection act for? It passes if `channel` is the `account`.

## youtube-public

**YouTube's public pages.** Reads what anyone can see on YouTube, with no account. It can bring in sermons, download them, and see whether a video is up.

| | |
| --- | --- |
| **Works with** | Anywhere |
| **More than once** | Yes |
| **What it costs** | Nothing. |
| **Its `account`** | The channel's name. It's the same as at the provider that posts there. |
| **What it has to reach** | `youtube.com`, `*.googlevideo.com`, `i.ytimg.com` |
| **Before 0.12** | `youtube/yt-dlp` |

| Tool | Who does it | What it can't take |
| --- | --- | --- |
| [`ingest-recording`](tool-list.md#ingest-recording) | Code. Needs yt-dlp, deno and ffmpeg; needs a home or office connection |  |
| [`find-post`](tool-list.md#find-post) | Code. Needs yt-dlp and deno |  |
| [`read-post`](tool-list.md#read-post) | Code. Needs yt-dlp and deno; needs a home or office connection |  |

**Programs:** `yt-dlp`: ChurchKit gets it by itself. `deno`: ChurchKit gets it by itself. `ffmpeg`: `winget install ffmpeg`, `brew install ffmpeg` or `apt install ffmpeg`

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `import_from` | The address of the playlist or channel to look at. With a channel, that's its videos and its past livestreams. | Text, up to 300 characters | It has to be given |
| `pause` | How many seconds to wait between two videos, so that YouTube doesn't turn this computer away. | A number, 0 or more | `2` |

Only for `ingest-recording` with this provider:

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `video` | One certain video, by its address. Without it, it looks at `import_from`. | An address that starts with `https://` | Nothing |
| `height` | For a video: the most lines. | A whole number, 240 or more | `1080` |

**How it's checked:** code looks. How many videos are listed at `import_from`, and what's the newest one?

**What else to know:**

- It sees public videos only. Drafts and videos that only people with the link can see are looked for by the provider that posts.
- The list of a channel's videos can be read from anywhere. YouTube shows a video's words, length and date, and lets it be downloaded, only over a home or office connection.
- "Sign in to confirm you're not a bot", "try again later" and the number 429 mean that YouTube turned this computer away. Asking again doesn't help.
- Private, deleted, upcoming and live videos are left out, and looked at again the next time.

## facebook-browser

**Facebook by browser.** The agent posts to the church's page in Meta Business Suite, the way a person would.

| | |
| --- | --- |
| **Works with** | An agent with a browser that can upload files |
| **More than once** | Yes |
| **What it costs** | Nothing. |
| **Its `account`** | The page's name, as Business Suite shows it at the top left. |
| **What it has to reach** | `business.facebook.com`, `facebook.com` |
| **Before 0.12** | `facebook/website` |

| Tool | Who does it | What it can't take |
| --- | --- | --- |
| [`post-video`](tool-list.md#post-video) | The agent, with a browser. Shows up within 1 hour | `subtitles`: `srt`. The language has to be in the file's name, like `2026-03-08-the-good-shepherd.en_US.srt`. ChurchKit names it that way. |
| [`post-message`](tool-list.md#post-message) | The agent, with a browser. Shows up within 1 hour |  |
| [`post-short`](tool-list.md#post-short) | The agent, with a browser. Shows up within 1 hour | `video`: It has to be upright. |
| [`post-story`](tool-list.md#post-story) | The agent, with a browser | `video`: 1 minute long at most. Facebook cuts a longer one into pieces. |
| [`find-post`](tool-list.md#find-post) | The agent, with a browser |  |
| [`read-post`](tool-list.md#read-post) | The agent, with a browser |  |
| [`change-post`](tool-list.md#change-post) | The agent, with a browser |  |
| [`hide-post`](tool-list.md#hide-post) | The agent, with a browser |  |

| To set it up | What has to be true | How |
| --- | --- | --- |
| `signed-in` | The browser is signed in to an account that manages the church's page | Open business.facebook.com. A person types the password. Facebook also asks the person whose account it is to approve a computer that it hasn't seen. If a code is asked for, the agent gets it itself if it can, best by email, or asks an admin for it. |
| `test-video` | A short test video went up on the page, and was deleted (for `post-video`) | Post a short video that's made for this. Look at it while signed out, and delete it right away, since Facebook has no way to hide it. |
| `test-message` | A short test message went up on the page, and was deleted (for `post-message`) | Post one that's made for this. Look at it while signed out, and delete it right away. |
| `test-clip` | A short test clip went up on the page, and was deleted (for `post-short`) | Post a short upright video that's made for this. Look at it while signed out, and delete it right away. |
| `test-story` | A short test story went up, and was deleted (for `post-story`) | Post one that's made for this. Look at it while signed in, because Facebook doesn't show stories to people who are signed out. Then delete it. |
| `may-hide` | The church has said that its livestreams may be hidden once the sermon is posted (for `hide-post`) | Ask the church. Some keep the whole service up on purpose. |

**How it's checked:** the agent is asked. Open business.facebook.com. Are we still connected, and which page is it, by the name at the top left? It passes if `page` is the `account`.

**What else to know:**

- A sermon goes through Create post and Add video. Create reel cuts off the words.
- A clip goes through Create reel.
- The church's Instagram stays off, unless the church asked for it.
- A long video is worked on for some minutes, and the post exists already.
- Facebook can list an ordinary video among the reels by itself.
- How long a title or the words can be isn't in Facebook's own documentation. Nobody has found the limit yet.

## facebook-agent

**Facebook through the agent's own connection.** The agent posts with the connection to Facebook that its own app has. Some of them turn every video into a short reel and cut the words.

| | |
| --- | --- |
| **Works with** | An agent that's connected to Facebook |
| **More than once** | No |
| **What it costs** | Nothing. |
| **Its `account`** | The page's name. |
| **Before 0.12** | `facebook/built-in` |

| Tool | Who does it | What it can't take |
| --- | --- | --- |
| [`post-video`](tool-list.md#post-video) | The agent, with its own connection. Shows up within 1 hour |  |
| [`post-short`](tool-list.md#post-short) | The agent, with its own connection. Shows up within 1 hour | `video`: It has to be upright. |
| [`post-story`](tool-list.md#post-story) | The agent, with its own connection | `video`: 1 minute long at most |
| [`find-post`](tool-list.md#find-post) | The agent, with its own connection |  |

| To set it up | What has to be true | How |
| --- | --- | --- |
| `connected` | The connected account has full control of the page | Give it that control in Meta's business settings. Managing the page in a browser isn't enough. |
| `test-video` | A short test video went up on the page, and was deleted (for `post-video`) | Post a short video that's made for this. Look at it while signed out, and delete it right away, since Facebook has no way to hide it. |
| `test-clip` | A short test clip went up on the page, and was deleted (for `post-short`) | Post a short upright video that's made for this. Look at it while signed out, and delete it right away. |
| `test-story` | A short test story went up, and was deleted (for `post-story`) | Post one that's made for this. Look at it while signed in, because Facebook doesn't show stories to people who are signed out. Then delete it. |

**How it's checked:** the agent is asked. Are we still connected, and what's the page's name? It passes if `page` is the `account`.

## facebook-token

**Facebook with a token.** A program posts to the church's page with a key that belongs to the church. It works with nobody watching. Setting it up takes about an hour.

| | |
| --- | --- |
| **Works with** | Anywhere |
| **More than once** | Yes |
| **What it costs** | Nothing. |
| **Its `account`** | The page's name. The check compares it with the page that the key opens. |
| **What it has to reach** | `graph.facebook.com`, `rupload.facebook.com` |
| **Before 0.12** | `facebook/token` |

| Tool | Who does it | What it can't take |
| --- | --- | --- |
| [`post-video`](tool-list.md#post-video) | Code. Shows up within 1 hour | `subtitles`: `srt` |
| [`post-short`](tool-list.md#post-short) | Code. Shows up within 1 hour | `video`: `mp4`. From 3 to 90 seconds long, upright, 9 by 16, and at least 540 by 960 pixels. |
| [`post-story`](tool-list.md#post-story) | Code | `video`: `mp4`. From 3 to 60 seconds long. If only the closing screen runs over, it's cut there. |
| [`find-post`](tool-list.md#find-post) | Code |  |

| To set it up | What has to be true | How |
| --- | --- | --- |
| `token`, the key `FACEBOOK_PAGE_TOKEN` | The page's own token is on this computer, and it doesn't end | Make a system user in Meta's business settings, with `pages_manage_posts`, `pages_read_engagement` and `pages_show_list`. With that user's token, ask once for the page's own: `PAGE_ID?fields=access_token`. One made from a person's profile ends within hours, or when that person changes the password. All the steps are in `set-up.md`. |
| `published` | The church's app at Meta is published, and its privacy page can be opened by anyone | If it isn't published, only the people who made it can see its posts, and a test looks fine to them. The privacy page can't be in the church's own repository, because that's private. It's in a small public repository of its own, called `policy`, with just that page. |
| `test-video` | A short test video went up on the page, and was deleted (for `post-video`) | Post a short video that's made for this. Look at it while signed out, and delete it right away, since Facebook has no way to hide it. |
| `test-clip` | A short test clip went up on the page, and was deleted (for `post-short`) | Post a short upright video that's made for this. Look at it while signed out, and delete it right away. |
| `test-story` | A short test story went up, and was deleted (for `post-story`) | Post one that's made for this. Look at it while signed in, because Facebook doesn't show stories to people who are signed out. Then delete it. |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `page_id` | The page's number, from Meta's business settings under Pages. It can be another one than in the page's address. | Digits, in quotes | It has to be given |
| `captions_locale` | The language of the subtitles, the way Facebook writes it. | Text like `en_US` | `en_US` |

**How it's checked:** code looks. Which page does the key open, and what are its five newest videos? That it can post is only shown by posting. It passes if `page` is the `account`.

**What else to know:**

- Facebook gives a video its id before the last request, the one that puts it out. ChurchKit saves that id first, so that a post that broke off can be asked about.
- Facebook works on a video for up to 30 minutes. The program looks every 15 seconds, and each look counts as progress. The subtitles are added after that. If they fail, the post stands, and the entry stays at `sent` until they're on. They're tried again at the agent's next look.
- If the last request never arrived, only that one is made again, for the same upload. For that, the program keeps the number of the upload with the entry.
- A post can take an hour to show up in the page's list. Until then, "it isn't there" doesn't count.
- To find a post, it looks at the page's 25 newest videos for the same title or exactly the same words. If the list doesn't reach back to the sermon's date, the answer is that it couldn't look far enough. A clip is found by its words alone, since Facebook gives back no title for a reel.
- No connection, a number in the 500s, 408, 400 with subcode 33, Facebook's codes 1 and 2, and whatever Facebook itself calls passing mean "not clear". 401 and code 190 mean that the key has ended. 403 means that it isn't allowed to do this. Anything else in the 400s is a no.
- The label for AI is put on right after the post is up. Nobody can check whether people see it.
- A program can change only what the same app posted.

## spotify-browser

**Spotify by browser.** The agent posts episodes of the church's podcast in Spotify for Creators. Spotify lets no program do it.

| | |
| --- | --- |
| **Works with** | An agent with a browser that can upload files |
| **More than once** | Yes |
| **What it costs** | Nothing. |
| **Its `account`** | The podcast's name. |
| **What it has to reach** | `creators.spotify.com`, `accounts.spotify.com` |
| **Before 0.12** | `spotify/website` |

| Tool | Who does it | What it can't take |
| --- | --- | --- |
| [`post-audio`](tool-list.md#post-audio) | Code and the agent. Shows up within 1 hour | `recording`: `mp3`, `m4a`, `wav`<br>`title_card`: Spotify cuts it to a square. ChurchKit gives the agent a square copy, 1400 by 1400.<br>`video`: It's refused if there are 15 seconds or more between two full frames. `make-video` puts one every 10. |
| ↳ `prepare` | Code | Makes a square copy of the Sermon Title Card, 1400 by 1400. If the sermon has none, this part is skipped, and the episode shows the picture of the podcast. |
| ↳ `post` | The agent, with a browser | Posts the episode. |
| [`find-post`](tool-list.md#find-post) | The agent, with a browser |  |
| [`read-post`](tool-list.md#read-post) | The agent, with a browser |  |

| To set it up | What has to be true | How |
| --- | --- | --- |
| `signed-in` | The browser is signed in to the church's Spotify account | Open creators.spotify.com. A person types the password. The codes that Spotify sends by email often come too late. |
| `confirmed` | The account's email address is confirmed | Open the email that Spotify sent. Until then, nothing is published. |
| `test-episode` | A short test episode was there as a draft, and was deleted (for `post-audio`) | Save a short one that's made for this as a draft. Look whether it's there, and delete it. |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `send` | What to send. With `video`, Spotify shows it where it can, and plays only the sound everywhere else. | One of `audio`, `video` | `audio` |

**How it's checked:** the agent is asked. Open creators.spotify.com. Are we still connected, and which podcast is it? It passes if `show` is the `account`.

**What else to know:**

- An episode is published only after Spotify has worked on the file.
- Spotify takes a day that has passed only after the episode is published, in its details.
- Spotify's page can't be played on the church's website. The sound file's own address can, and it's in the podcast's feed, up to an hour later. So `looks_with` should name a `podcast-feed`. What the feed has becomes a line of its own in `sermon.media`, and the post keeps Spotify's link.
- How long a title or the words can be isn't in Spotify's own documentation. Nobody has found the limit yet.
- A show has no feed until its first episode is out.

## podcast-feed

**A podcast's feed.** Reads the public list of a podcast's episodes, from any podcast company. It can only read.

| | |
| --- | --- |
| **Works with** | Anywhere |
| **More than once** | Yes |
| **What it costs** | Nothing. |
| **Its `account`** | The podcast's name. It's the same as at the provider that posts there. |
| **What it has to reach** | the address in its setting `feed` |
| **Before 0.12** | `podcast/feed` |

| Tool | Who does it | What it can't take |
| --- | --- | --- |
| [`ingest-recording`](tool-list.md#ingest-recording) | Code |  |
| [`find-post`](tool-list.md#find-post) | Code |  |
| [`read-post`](tool-list.md#read-post) | Code |  |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `feed` | The feed's address. It's in the podcast's settings as "RSS feed". | An address that starts with `https://` | It has to be given |

Only for `ingest-recording` with this provider:

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `feed_file` | Read the feed from this file, and not from its address. It's for trying something out. | Text | Nothing |

**How it's checked:** code looks. What's the podcast called, how many episodes are in the feed, and what's the newest one? It passes if `show` is the `account`.

**What else to know:**

- An episode is found by its title and its date. If two fit, ChurchKit asks which one it is.
- It shows no drafts.
- It's the only place where the address of the sound file is. The website plays the sermon from there.

## by-hand

**A person posts it.** For a website that nothing else here can post to, like Instagram. Someone gets the clip, its cover and its words on their phone, posts it, and says so.

| | |
| --- | --- |
| **Works with** | Anywhere |
| **More than once** | Yes |
| **What it costs** | Nothing. |
| **Its `account`** | What it's for, like "Instagram". |
| **Before 0.12** | New |

| Tool | Who does it | What it can't take |
| --- | --- | --- |
| [`post-short`](tool-list.md#post-short) | Code and the agent |  |
| ↳ `send` | Code | Makes a question of it, with the video, the cover and the words. ChurchKit sends it to the person. |
| ↳ `post` | A person | Posts it, and answers with the link or that it's up. |
| ↳ `understand` | The agent, with only words | Hands the answer in: is it up, and is there a link? |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `who` | Who posts it. Each of them is asked, and one who says that it's up is enough. The others hear that it's done, because it's still in their hands. | A list like `[role.elder]` or `[role.elder, person.ada-vale]` | It has to be given |

**How it's checked:** code looks. Can everyone under `who` be reached in a way that brings an answer back?

**What else to know:**

- The person is asked like with any other question. If they don't answer, the admins hear once that it's stuck. Until then, the entry in the outbox is at `sending`.

## drive-browser

**Google Drive by browser.** The agent uses the church's Google Drive in a browser, the way a person would.

| | |
| --- | --- |
| **Works with** | An agent with a browser that can upload and download files |
| **More than once** | Yes |
| **What it costs** | Nothing. |
| **Its `account`** | The Google account, by its name or its address. |
| **What it has to reach** | `drive.google.com`, `accounts.google.com` |
| **Before 0.12** | `drive/website` |

| Tool | Who does it | What it can't take |
| --- | --- | --- |
| [`ingest-recording`](tool-list.md#ingest-recording) | The agent, with a browser |  |
| [`file-recording`](tool-list.md#file-recording) | The agent, with a browser |  |
| ↳ its own check | The agent | Is the folder for finished recordings there? |
| [`put-file`](tool-list.md#put-file) | The agent, with a browser |  |
| ↳ its own check | The agent | Is the folder for what ChurchKit makes there? |
| [`list-files`](tool-list.md#list-files) | The agent, with a browser |  |
| [`get-file`](tool-list.md#get-file) | The agent, with a browser |  |

| To set it up | What has to be true | How |
| --- | --- | --- |
| `signed-in` | The browser is signed in to the church's own Google account | Open drive.google.com. A person types the password, and approves it on their phone if Google wants that. If a code is asked for, the agent gets it itself if it can, best by email, or asks an admin for it. |
| `moved` | The church has seen a file arrive on this computer and then land in the folder for finished recordings (for `ingest-recording`, `file-recording`) | Put a small file in the folder for new recordings, and use both tools with it. |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `inbox` | The folder for new recordings, by its name, like "Sermon uploads", or by its address. | Text, up to 200 characters | Nothing |
| `done` | The folder for finished recordings, by its name. | Text, up to 200 characters | Nothing |
| `made` | The folder for what ChurchKit makes, like bulletins, by its name. | Text, up to 200 characters | Nothing |

**How it's checked:** the agent is asked. Open drive.google.com. Are we still connected, and whose account is it, by the picture at the top right? It passes if `account` is the `account`.

**What else to know:**

- For a big file, Drive says that it can't look for viruses. "Download anyway" is right.
- A file that ChurchKit puts there again goes in as a new version of the same file, so that a link people have still works.
- To show someone something, the agent can put it there and share a link. After the yes, it deletes it again if it doesn't belong there. Who can see the church's other files and folders isn't changed.
- ChurchKit keeps the name, the size and the time of each file that it took, so that the same one isn't downloaded again.
- A file that someone else changed isn't replaced. ChurchKit can tell from the time it was last changed.
- A file's id and a folder's address can stand in the church's private repository, since nobody gets in without signing in. A link that opens a file for anyone who has it is like a key: it stays out. None of them is ever on a public page.

## drive-agent

**Google Drive through the agent's own connection.** The agent uses the connection to Google Drive that its own app has. Some can't load a file as big as a sermon, and some ask a person each time.

| | |
| --- | --- |
| **Works with** | An agent that's connected to Google Drive |
| **More than once** | No |
| **What it costs** | Nothing. |
| **Its `account`** | The Google account, by its name or its address. |
| **Before 0.12** | `drive/built-in` |

| Tool | Who does it | What it can't take |
| --- | --- | --- |
| [`ingest-recording`](tool-list.md#ingest-recording) | The agent, with its own connection |  |
| [`file-recording`](tool-list.md#file-recording) | The agent, with its own connection |  |
| ↳ its own check | The agent | Is the folder for finished recordings there? |
| [`put-file`](tool-list.md#put-file) | The agent, with its own connection |  |
| ↳ its own check | The agent | Is the folder for what ChurchKit makes there? |
| [`list-files`](tool-list.md#list-files) | The agent, with its own connection |  |
| [`get-file`](tool-list.md#get-file) | The agent, with its own connection |  |

| To set it up | What has to be true | How |
| --- | --- | --- |
| `connected` | The agent's connection acts for the church's own Google account | Connect it in the agent's app. |
| `moved` | The church has seen a whole sermon arrive on this computer and then land in the folder for finished recordings (for `ingest-recording`, `file-recording`) | Use both tools with a recording that's as long as a sermon. |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `inbox` | The folder for new recordings, by its name or its address. | Text, up to 200 characters | Nothing |
| `done` | The folder for finished recordings, by its name. | Text, up to 200 characters | Nothing |
| `made` | The folder for what ChurchKit makes, by its name. | Text, up to 200 characters | Nothing |

**How it's checked:** the agent is asked. Are we still connected, and whose account does the connection act for? It passes if `account` is the `account`.

**What else to know:**

- 33 minutes of sound as a WAV file is about 280 MB. That's more than many connections can load.

## drive-script

**Google Drive with a script.** A small script in the church's own Google account hands recordings to ChurchKit, and puts them away. It knows two folders and nothing else. It works with nobody watching.

| | |
| --- | --- |
| **Works with** | Anywhere |
| **More than once** | Yes |
| **What it costs** | Nothing. |
| **Its `account`** | The Google account, by its name or its address. |
| **What it has to reach** | `script.google.com`, `script.googleusercontent.com` |
| **Before 0.12** | `drive/apps-script` |

| Tool | Who does it | What it can't take |
| --- | --- | --- |
| [`ingest-recording`](tool-list.md#ingest-recording) | Code |  |
| [`file-recording`](tool-list.md#file-recording) | Code |  |
| [`list-files`](tool-list.md#list-files) | Code |  |
| [`get-file`](tool-list.md#get-file) | Code |  |

| To set it up | What has to be true | How |
| --- | --- | --- |
| `script` | The script is in the church's Google account, and someone has approved it | Copy `apps-script.gs` into a new project at script.google.com, fill in the two folders, and publish it as a web app. Google warns once that it hasn't looked at the script. |
| `address`, the key `DRIVE_SCRIPT_URL`, an address that is itself the key | The script's address is on this computer | The address is itself the key: whoever has it can use the two folders. Keep it in `.env`. If it gets out, publish the script again. That makes a new address. |
| `moved` | The church has seen a file land in the folder for finished recordings (for `ingest-recording`, `file-recording`) | Put a small file in the folder for new recordings, and use both tools with it. |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `inbox` | The folder for new recordings, by its name. The check compares it with the one that the script knows. | Text, up to 200 characters | It has to be given |
| `done` | The folder for finished recordings, by its name. | Text, up to 200 characters | It has to be given |

**How it's checked:** code looks. Which two folders does the script know, and how many recordings are waiting?

**What else to know:**

- It can't put a file into a folder, so it has no `put-file`.
- It sends a file in parts of 8 MB. One that broke off begins again.
- 404 means that the address is old or wrong. A web page in place of an answer means that someone has to approve the script again.

## chat

**The agent's main chat.** The chat that people write to the agent in. Whoever writes there counts as an admin, and is written down as `system` if nobody has said who it is.

| | |
| --- | --- |
| **Works with** | Anywhere |
| **More than once** | No |
| **What it costs** | Nothing. |
| **Before 0.12** | `chat/chat` |

| Tool | Who does it | What it can't take |
| --- | --- | --- |
| [`send-message`](tool-list.md#send-message) | The agent, with its own connection. Its messages have no id |  |
| [`read-replies`](tool-list.md#read-replies) | The agent, with its own connection |  |

**How it's checked:** code looks. Nothing has to be checked. The chat is there whenever the agent is.

**What else to know:**

- Some agents can't show an admin that something new is in the chat. `reach-admin` in `config/agent.yaml` says what came out at setup. Without it, a question goes the next way that the admin can be reached, unless they're writing with the agent right now.

## muse-network

**Muse Network.** Messages from the church's Muse to someone else's Muse. That person sees them in their own chat and answers there.

| | |
| --- | --- |
| **Works with** | Only Muse. An agent that's connected to Muse Network |
| **More than once** | No |
| **What it costs** | Nothing. |
| **A person's `at`** | The name that their connection has in the church's Muse. |
| **Before 0.12** | `muse-network/built-in` |

| Tool | Who does it | What it can't take |
| --- | --- | --- |
| [`send-message`](tool-list.md#send-message) | The agent, with its own connection. Its messages have no id |  |
| [`read-replies`](tool-list.md#read-replies) | The agent, with its own connection |  |

| To set it up | What has to be true | How |
| --- | --- | --- |
| `said` | An admin has told the church's Muse whose answers count, and for what | They say it in that Muse's own chat, with the person's name. A Muse doesn't take another Muse's word for it otherwise. |
| `connected` | The two are connected | Muse sends an invitation, and both people confirm it. It's done once for each person. |
| `round-trip` | Someone answered a test message, and the agent read the answer (for `send-message`, `read-replies`) | Send one, and read the reply back in the main chat. |

**How it's checked:** the agent is asked. Are we still connected to Muse Network, and who's connected to this Muse? It passes if the answer is filled in.

**What else to know:**

- The other Muse knows nothing about it. So the message begins by asking it to show the whole message to its owner, not to answer for them, and to send back what they say word for word.
- What counts is what the person wrote. If their Muse only says "Approved", or tells it in its own words, the agent asks once more.
- Two people can have the same first name. The connection says who it is.
- An invitation works once, for a few days, for whoever has it. So it's never written in a file.

## muse-mail

**Muse's own mailbox.** Email from the mailbox that Muse has. It's only for Muse.

| | |
| --- | --- |
| **Works with** | Only Muse. An agent that's connected to its own mailbox |
| **More than once** | No |
| **What it costs** | Nothing. |
| **A person's `at`** | Their email address. |
| **Before 0.12** | `email/built-in` |

| Tool | Who does it | What it can't take |
| --- | --- | --- |
| [`send-message`](tool-list.md#send-message) | The agent, with its own connection. Its messages have an id |  |
| [`read-replies`](tool-list.md#read-replies) | The agent, with its own connection |  |

| To set it up | What has to be true | How |
| --- | --- | --- |
| `round-trip` | Someone at the church answered a test message, and the agent read the answer (for `send-message`, `read-replies`) | Send one, ask the person to reply, and read the reply back to them in the chat. |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `subject` | How the subject of each message starts, so that people find them, with a colon after it: `Sermons: Is this okay? The Good Shepherd, March 8`. | Text, up to 60 characters | `Sermons` |

**How it's checked:** the agent is asked. Are we still connected to the mailbox? It passes if the answer is filled in.

**What else to know:**

- Muse has a list of its own of verified senders. Whoever is on it can order anything in that Muse, whatever the church's settings say. So only an admin's address should be on it.

## gmail

**Gmail through the agent's own connection.** Email from a Gmail account that's connected in the agent's app.

| | |
| --- | --- |
| **Works with** | An agent that's connected to a Gmail account |
| **More than once** | No |
| **What it costs** | Nothing. |
| **Its `account`** | What the church calls the mailbox, or its address. |
| **A person's `at`** | Their email address. |
| **Before 0.12** | `email/built-in` |

| Tool | Who does it | What it can't take |
| --- | --- | --- |
| [`send-message`](tool-list.md#send-message) | The agent, with its own connection. Its messages have an id |  |
| [`read-replies`](tool-list.md#read-replies) | The agent, with its own connection |  |

| To set it up | What has to be true | How |
| --- | --- | --- |
| `connected` | The agent's connection acts for the church's own Gmail account | Connect it in the agent's app. |
| `round-trip` | Someone at the church answered a test message, and the agent read the answer (for `send-message`, `read-replies`) | Send one, ask the person to reply, and read the reply back to them in the chat. |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `subject` | How the subject of each message starts, so that people find them, with a colon after it: `Sermons: Is this okay? The Good Shepherd, March 8`. | Text, up to 60 characters | `Sermons` |

**How it's checked:** the agent is asked. Are we still connected, and which account is it? It passes if `account` is the `account`.

## mail-server

**A mail server.** A program sends email through the church's mail server. It can't read answers, so nobody can be asked anything this way.

| | |
| --- | --- |
| **Works with** | Anywhere |
| **More than once** | Yes |
| **What it costs** | Nothing. |
| **Its `account`** | What the church calls the mailbox, or its address. |
| **A person's `at`** | Their email address. |
| **What it has to reach** | the address in its setting `server` |
| **Before 0.12** | New |

| Tool | Who does it | What it can't take |
| --- | --- | --- |
| [`send-message`](tool-list.md#send-message) | Code. Its messages have an id |  |

| To set it up | What has to be true | How |
| --- | --- | --- |
| `password`, the key `MAIL_PASSWORD`, for signing in to a mail server | The password for that address is on this computer | Most mail companies make a separate password for a program. Keep it in `.env`. |
| `test-message` | Someone at the church got a test message (for `send-message`) | Send one, and ask them in the chat. |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `address` | The address that it sends from, like `office@example.org`. | Text, up to 200 characters | It has to be given |
| `server` | The server's name, like `smtp.example.org`. | Text, up to 200 characters | It has to be given |
| `port` | The server's port. | A whole number from 1 to 65535 | `587` |
| `subject` | How the subject of each message starts, with a colon after it: `Sermons: Is this okay? The Good Shepherd, March 8`. | Text, up to 60 characters | `Sermons` |

**How it's checked:** code looks. Does the server take the address and the password? Nothing is sent.

## churchtrac-browser

**ChurchTrac by browser.** The agent reads services and songs in ChurchTrac. It never changes anything there. ChurchTrac lets no program in.

| | |
| --- | --- |
| **Works with** | An agent with a browser |
| **More than once** | Yes |
| **What it costs** | Nothing. |
| **Its `account`** | The church's name, as ChurchTrac shows it at the top. |
| **What it has to reach** | `churchtrac.com` |
| **Before 0.12** | `churchtrac/website` |

| Tool | Who does it | What it can't take |
| --- | --- | --- |
| [`read-service`](tool-list.md#read-service) | The agent, with a browser |  |
| [`read-songs`](tool-list.md#read-songs) | The agent, with a browser |  |
| [`import-songs`](tool-list.md#import-songs) | The agent, with a browser |  |

| To set it up | What has to be true | How |
| --- | --- | --- |
| `account` | The agent has an account of its own in ChurchTrac, with access to Worship and nothing else | Someone who manages ChurchTrac makes it. |
| `signed-in` | The browser is signed in with that account | Open ChurchTrac. A person types the password. |
| `compared` | Someone has compared one service with ChurchTrac, line by line, and found it right (for `read-service`) | Read the next service, and show each line. |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `services` | Which entries in ChurchTrac's list are services, by their names. Without it, the agent looks for songs or readings in them, because the list has the cleaning and the nursery in it too. | A list. Each one: text | Nothing |

**How it's checked:** the agent is asked. Open Worship. Are we still connected, and what's the church's name at the top? It passes if `church` is the `account`.

**What else to know:**

- Nothing in ChurchTrac has a Save button, and closing a box can save. So a line of a service is never opened. A song has to be opened to be read. After that, the page is loaded again, and Close is never pressed.
- If something was changed by accident, a person hears about it right away.
- A service has a number there. It's saved in `service.from`, so that the same service is found again after its name or day changed.
- A song's first line can be its order, like "V1, C, V2, C, B".
- The names of people who serve are given back, and written down nowhere else.

## github

**GitHub.** Saves the church's work to its private repository, from a computer where git is signed in.

| | |
| --- | --- |
| **Works with** | Anywhere |
| **More than once** | No |
| **What it costs** | Nothing. |
| **What it has to reach** | `github.com`, `api.github.com` |
| **Before 0.12** | `github/git-push` |

| Tool | Who does it | What it can't take |
| --- | --- | --- |
| [`save-work`](tool-list.md#save-work) | Code. Needs git and gh |  |
| [`get-work`](tool-list.md#get-work) | Code. Needs git and gh |  |

**Programs:** `git`: Install it from git-scm.com. `gh`: Install it from cli.github.com.

| To set it up | What has to be true | How |
| --- | --- | --- |
| `signed-in` | `git push` works here without asking for anything | Run `gh auth login` once. |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `repository` | The church's repository, as owner and name. Without it, it's the one that this folder came from. | The owner, a slash and the name, like `grace-church/sermons` | Nothing |
| `branch` | Which branch the church's files are on. | Text | `main` |
| `paths` | Which of the church's folders are saved. | A list. Each one: text | `["data", "flows", "config", "custom", "resources", "design", "agent", ".github/workflows"]` |

**How it's checked:** code looks. Can this computer save to the repository, and is it private?

**What else to know:**

- What others saved is brought in first. If both changed the same lines, nothing is lost, and the agent hears which file it is.

## github-token

**GitHub with a token.** Saves the church's work with a key that opens only its repository. It's for an agent that keeps the key in its own safe storage. ChurchKit sends each request through that storage, so git isn't used for saving, only for seeing what changed.

| | |
| --- | --- |
| **Works with** | Anywhere |
| **More than once** | No |
| **What it costs** | Nothing. |
| **What it has to reach** | `github.com`, `api.github.com` |
| **Before 0.12** | `github/token` |

| Tool | Who does it | What it can't take |
| --- | --- | --- |
| [`save-work`](tool-list.md#save-work) | Code. Needs git |  |
| [`get-work`](tool-list.md#get-work) | Code. Needs git |  |

**Programs:** `git`: Install it from git-scm.com.

| To set it up | What has to be true | How |
| --- | --- | --- |
| `token`, the key `GITHUB_TOKEN` | The key can read and write the church's repository | Make a fine-grained token at GitHub for this one repository, with Contents set to read and write. For a version of ChurchKit that changes a workflow, it needs Workflows too. Write down the day it ends. |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `repository` | The church's repository, as owner and name. Without it, it's the one that this folder came from. | The owner, a slash and the name, like `grace-church/sermons` | Nothing |
| `branch` | Which branch the church's files are on. | Text | `main` |
| `paths` | Which of the church's folders are saved. | A list. Each one: text | `["data", "flows", "config", "custom", "resources", "design", "agent", ".github/workflows"]` |

**How it's checked:** code looks. Can the key write to the repository, and is it private?

**What else to know:**

- 401 means that the key was refused. 403 means that it can't write here. 404 means that it doesn't see the repository, or that the repository has another name. 422 means that someone else saved at the same moment: ChurchKit brings that in and saves again.
- The save is put together at GitHub, and the branch is moved last. If it stops before that, nothing has changed there.
- GitHub doesn't tell a token when it ends.

## github-agent

**GitHub through the agent's own connection.** The agent saves the church's work with the connection to GitHub that its own app has. Many of them can't save pictures or remove files.

| | |
| --- | --- |
| **Works with** | An agent that's connected to GitHub |
| **More than once** | No |
| **What it costs** | Nothing. |
| **What it has to reach** | `github.com`, `api.github.com` |
| **Before 0.12** | `github/built-in` |

| Tool | Who does it | What it can't take |
| --- | --- | --- |
| [`save-work`](tool-list.md#save-work) | Code and the agent. Needs git |  |
| ↳ `gather` | Code | Lists what changed. |
| ↳ `save` | The agent, with its own connection | Saves it as one change. It hands on `change`: the id of the change, as GitHub shows it. |
| ↳ `look` | Code | Looks whether all of it arrived. |
| [`get-work`](tool-list.md#get-work) | The agent, with its own connection. Needs git |  |

**Programs:** `git`: Install it from git-scm.com.

| To set it up | What has to be true | How |
| --- | --- | --- |
| `connected` | The connection can write to the church's repository | Install it for the church's organization on GitHub, for this one repository. |
| `all-kinds` | A changed line, a new picture and a removed file were all saved in one change (for `save-work`) | Save a change that has all three, look at GitHub, and take it back. |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `repository` | The church's repository, as owner and name. | The owner, a slash and the name, like `grace-church/sermons` | Nothing |
| `branch` | Which branch the church's files are on. | Text | `main` |
| `paths` | Which of the church's folders are saved. | A list. Each one: text | `["data", "flows", "config", "custom", "resources", "design", "agent", ".github/workflows"]` |

**How it's checked:** the agent is asked. Are we still connected to the church's repository? Open its page where nobody is signed in: what do you see? It passes if the answer is filled in.

## github-pages

**GitHub Pages.** Puts the website online for free, from this computer, where git is signed in.

| | |
| --- | --- |
| **Works with** | Anywhere |
| **More than once** | Yes |
| **What it costs** | Nothing. |
| **Its `account`** | The website's name. |
| **What it has to reach** | `github.com`, `api.github.com` |
| **Before 0.12** | `github-pages/git-push` |

| Tool | Who does it | What it can't take |
| --- | --- | --- |
| [`publish-website`](tool-list.md#publish-website) | Code. Needs git; shows up within 10 minutes |  |

**Programs:** `git`: Install it from git-scm.com.

| To set it up | What has to be true | How |
| --- | --- | --- |
| `signed-in` | `git push` works here for the website's repository without asking for anything | Run `gh auth login` once. |
| `made` | The website's public repository is there | Someone who owns the church's organization on GitHub runs `churchkit setup run website`. It says what it will do, and does it only after a yes, because it makes something public. |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `repository` | The website's public repository, as owner and name. It's never the church's own. | The owner, a slash and the name, like `grace-church/sermons` | It has to be given |
| `branch` | Which branch the website is on. It can't be `main` or `master`, so that a computer with an old setting can't save the church's own files there. | Text like `site` | `site` |

**How it's checked:** code looks. Can this computer save to the website's repository, and is what's there a website that ChurchKit made?

**What else to know:**

- The repository holds only finished pages. Each new website replaces the last one, so there's no history of it.
- GitHub shows a new website within a few minutes. ChurchKit asks the website itself which version is up.

## github-pages-token

**GitHub Pages with a token.** Puts the website online for free, from a computer where git isn't signed in, with a key for the website's repository.

| | |
| --- | --- |
| **Works with** | Anywhere |
| **More than once** | Yes |
| **What it costs** | Nothing. |
| **Its `account`** | The website's name. |
| **What it has to reach** | `github.com`, `api.github.com` |
| **Before 0.12** | `github-pages/token` |

| Tool | Who does it | What it can't take |
| --- | --- | --- |
| [`publish-website`](tool-list.md#publish-website) | Code. Needs git; shows up within 10 minutes |  |

**Programs:** `git`: Install it from git-scm.com.

| To set it up | What has to be true | How |
| --- | --- | --- |
| `token`, the key `WEBSITE_TOKEN`, for `git` | The key can write to the website's repository | Make a fine-grained token at GitHub for this one repository, with Contents set to read and write. |
| `made` | The website's public repository is there | Someone who owns the church's organization on GitHub runs `churchkit setup run website`. |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `repository` | The website's public repository, as owner and name. It's never the church's own. | The owner, a slash and the name, like `grace-church/sermons` | It has to be given |
| `branch` | Which branch the website is on. It can't be `main` or `master`. | Text like `site` | `site` |

**How it's checked:** code looks. Can the key write to the website's repository, and is what's there a website that ChurchKit made?

## github-pages-action

**GitHub Pages, made by GitHub.** GitHub makes the website and puts it online whenever something it shows is saved. The key is at GitHub, so the church's computer needs none.

| | |
| --- | --- |
| **Works with** | Anywhere |
| **More than once** | Yes |
| **What it costs** | It depends. It's free for a normal week. GitHub counts the minutes of a private repository. |
| **Its `account`** | The website's name. |
| **What it has to reach** | `github.com`, `api.github.com` |
| **Before 0.12** | `github-pages/key` |

| Tool | Who does it | What it can't take |
| --- | --- | --- |
| [`publish-website`](tool-list.md#publish-website) | Code. Shows up within 30 minutes |  |

| To set it up | What has to be true | How |
| --- | --- | --- |
| `made` | The website's public repository is there, and its key is a secret of the church's own repository | Someone who owns the church's organization on GitHub runs `churchkit setup run website`. |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `repository` | The website's public repository, as owner and name. | The owner, a slash and the name, like `grace-church/sermons` | It has to be given |
| `branch` | Which branch the website is on. | Text like `site` | `site` |

**How it's checked:** code looks. Did GitHub's last run go well, and which version of the website is up?

**What else to know:**

- For the key, `churchkit setup run website` has to allow deploy keys in the whole organization. That turns every older one there on again, so it lists them first.
- The step saves the work, and that starts GitHub's run. Then ChurchKit looks at the website until the new one is up, and keeps what its `made.json` says in `church.sermon_website`: when it was made, how many sermons are on it, and a mark of it. It has no `folder`, because nothing is made on this computer.
- If GitHub's run fails, the old website stays up, and GitHub's email about it goes to whoever saved. `sermon.public` is what it was before, and that's saved, too.
- With this one, saving is publishing. Nobody looks at exactly that website before it's online. GitHub makes it from the agreed look, in `data/agreed/look/`. So a new look that has no yes yet can be saved, and isn't online. A sermon that wasn't online before and whose entry is held isn't online either, because `sermon.public` isn't set yet.
- GitHub's run doesn't put a website online that has far fewer sermons than the one that's up. Someone is asked first. How GitHub's run says that to ChurchKit, and hears of the answer, [isn't settled](open-questions.md#website-who).
- Nobody can read the key back, so it can't be tried from the church's computer.

## church-website-key

**The church's main website, built at GitHub.** Has the church's main website built again, if GitHub Actions builds it. It moves one tag there, and touches nothing else.

| | |
| --- | --- |
| **Works with** | Anywhere |
| **More than once** | Yes |
| **What it costs** | Nothing. |
| **Its `account`** | The main website's name. |
| **What it has to reach** | `github.com` |
| **Before 0.12** | `church-website/key` |

| Tool | Who does it | What it can't take |
| --- | --- | --- |
| [`rebuild-website`](tool-list.md#rebuild-website) | Code. Needs git and ssh |  |

**Programs:** `git`: Install it from git-scm.com. `ssh`: It comes with nearly every system. Otherwise, install OpenSSH.

| To set it up | What has to be true | How |
| --- | --- | --- |
| `listens` | A workflow in that repository starts when the tag `sermon-pages` is moved | Whoever looks after the website adds the tag under `on`, `push`, `tags`. |
| `key`, the key `CHURCH_WEBSITE_KEY`, a key file for `ssh` | The key file is on this computer, and the key can write to that repository | `churchkit setup run website` makes a deploy key for it, and puts the file where only its owner can read it. What's kept under this name is the path. |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `repository` | The repository of the church's main website, as owner and name. | The owner, a slash and the name, like `grace-church/sermons` | It has to be given |

**How it's checked:** code looks. Does a workflow there listen for the tag, and could the tag be moved? Nothing is moved.

**What else to know:**

- Whether that build went well isn't known here. ChurchKit looks at the main website afterward. If the new pages aren't there after an hour, the admins hear, and first of all if a sermon that was taken down is still up.

## church-website-hook

**The church's main website, built at a web host.** Has the church's main website built again at a company like Cloudflare Pages or Netlify, by calling an address that the company gave.

| | |
| --- | --- |
| **Works with** | Anywhere |
| **More than once** | Yes |
| **What it costs** | Nothing. |
| **Its `account`** | The main website's name. |
| **What it has to reach** | the address that its key `hook` holds |
| **Before 0.12** | `church-website/hook` |

| Tool | Who does it | What it can't take |
| --- | --- | --- |
| [`rebuild-website`](tool-list.md#rebuild-website) | Code |  |

| To set it up | What has to be true | How |
| --- | --- | --- |
| `hook`, the key `CHURCH_WEBSITE_HOOK`, an address that is itself the key | The address is on this computer | Make a build hook at the web host. The address is itself the key: whoever has it can start a build, and nothing else. |

**How it's checked:** code looks. Is there an address? It can't be tried, because calling it starts a build.

**What else to know:**

- 401, 403, 404 and 410 mean that the hook may be gone.
- Whether the build went well isn't known here. ChurchKit looks at the website afterward.

## gemini

**Gemini.** A helper from Google that reads and writes, like a transcript and its summary. It can't use files or a browser.

| | |
| --- | --- |
| **Works with** | Anywhere |
| **More than once** | Yes |
| **What it costs** | It depends. Google's free allowance is enough for a normal week. The whole transcript of a sermon goes to Google. |
| **Where the church's words go** | Google |
| **What it has to reach** | `generativelanguage.googleapis.com` |
| **Before 0.12** | `gemini/key` |

| Tool | Who does it | What it can't take |
| --- | --- | --- |
| [`think`](tool-list.md#think) | Code |  |

| To set it up | What has to be true | How |
| --- | --- | --- |
| `key`, the key `GEMINI_API_KEY` | The key is on this computer | Make a free key at aistudio.google.com. If it asks for a card, stop. |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `model` | Which of Google's models to use. | Text | `gemini-4-hydrogen` |

**How it's checked:** code looks. Does Google know the key and the model? Nothing is sent to be worked on.

**What else to know:**

- 429, 500 and 503 mean that it's busy. The agent sees that, and decides whether to try again or to do it itself. 400 means that the key can be wrong. 403 means that the key was taken back. 404 means that there's no such model.

## github-reports

**Reports on GitHub.** The agent posts reports to the people who make ChurchKit, in a browser that's signed in to GitHub as the church.

| | |
| --- | --- |
| **Works with** | An agent with a browser |
| **More than once** | No |
| **What it costs** | Nothing. |
| **Its `account`** | The church's name on GitHub. Everyone who reads a report can see it. |
| **What it has to reach** | `github.com`, `api.github.com` |
| **Before 0.12** | New |

| Tool | Who does it | What it can't take |
| --- | --- | --- |
| [`post-report`](tool-list.md#post-report) | The agent, with a browser |  |
| [`find-report`](tool-list.md#find-report) | Code |  |
| [`remove-report`](tool-list.md#remove-report) | The agent, with a browser |  |

| To set it up | What has to be true | How |
| --- | --- | --- |
| `agreed` | The church has said yes to reports | It's asked once, at setup, in the words on the page about reports. |
| `signed-in` | The browser is signed in to GitHub as the church | Open github.com. A person types the password. |

**How it's checked:** the agent is asked. Open github.com. Are we still connected, and which account is signed in? It passes if `account` is the `account`.

**What else to know:**

- A weakness goes to GitHub's private reports.
- If nobody can sign in, the person gets a link that opens GitHub with the report filled in, and only presses the button.
- The agent uses whatever sign-in it has. Posting with the church's key is another way, and would be a provider of its own.
- Looking for a report needs no sign-in, except for a weakness. Only the ones who look after ChurchKit and the church itself see that one.
