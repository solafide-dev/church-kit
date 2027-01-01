<!-- Made by spec/make.py. Change what it's made from in spec/, and not this page. -->

# The list of tools

> **Proposed.** What a contract is, is decided. Which tools there are, and what's in each contract, isn't. Open: [Which tools are there, and what are they called?](open-questions.md#tool-names)

Every tool that comes with ChurchKit, 57 of them, each with its contract. A provider that offers one of these names keeps to what's written here. [Tools and providers](tools.md) explains what a contract is, and [how it names a field](tools.md#how-a-contract-names-a-field).

**Getting a recording**

| Tool | What it does | Offered by |
| --- | --- | --- |
| [`ingest-recording`](#ingest-recording) | Bring in a recording | [`churchkit`](provider-list.md#churchkit), [`drive-agent`](provider-list.md#drive-agent), [`drive-browser`](provider-list.md#drive-browser), [`drive-script`](provider-list.md#drive-script), [`folder`](provider-list.md#folder), [`podcast-feed`](provider-list.md#podcast-feed), [`youtube-public`](provider-list.md#youtube-public) |
| [`cut-recording`](#cut-recording) | Cut the recording to the sermon | [`churchkit`](provider-list.md#churchkit) |
| [`find-sermon`](#find-sermon) | Find the sermon in a whole service | [`churchkit`](provider-list.md#churchkit) |
| [`level-audio`](#level-audio) | Even out the volume | [`churchkit`](provider-list.md#churchkit) |
| [`file-recording`](#file-recording) | Put the recording away | [`drive-agent`](provider-list.md#drive-agent), [`drive-browser`](provider-list.md#drive-browser), [`drive-script`](provider-list.md#drive-script), [`folder`](provider-list.md#folder) |

**Words and pictures for a sermon**

| Tool | What it does | Offered by |
| --- | --- | --- |
| [`transcribe`](#transcribe) | Transcribe the recording | [`cohere`](provider-list.md#cohere), [`whisper`](provider-list.md#whisper) |
| [`make-subtitles`](#make-subtitles) | Make subtitles | [`churchkit`](provider-list.md#churchkit) |
| [`write-summary`](#write-summary) | Read the transcript and write a summary | [`churchkit`](provider-list.md#churchkit) |
| [`write-posts`](#write-posts) | Write the words for posts | [`churchkit`](provider-list.md#churchkit) |
| [`make-title-card`](#make-title-card) | Make the Sermon Title Card | [`churchkit`](provider-list.md#churchkit) |
| [`read-picture`](#read-picture) | Read the details from a picture | [`churchkit`](provider-list.md#churchkit) |
| [`grab-frame`](#grab-frame) | Take a picture from the video | [`churchkit`](provider-list.md#churchkit) |
| [`make-video`](#make-video) | Make the video | [`churchkit`](provider-list.md#churchkit) |

**Clips**

| Tool | What it does | Offered by |
| --- | --- | --- |
| [`find-clips`](#find-clips) | Find clips | [`churchkit`](provider-list.md#churchkit) |
| [`time-words`](#time-words) | Time a clip's words | [`cohere`](provider-list.md#cohere), [`whisper`](provider-list.md#whisper) |
| [`words-in-lines`](#words-in-lines) | Put a clip's words in lines | [`churchkit`](provider-list.md#churchkit) |
| [`find-preacher`](#find-preacher) | Find the preacher in the video | [`churchkit`](provider-list.md#churchkit) |
| [`make-clip`](#make-clip) | Make the clip | [`churchkit`](provider-list.md#churchkit) |
| [`write-clip-posts`](#write-clip-posts) | Write the words for a clip's posts | [`churchkit`](provider-list.md#churchkit) |

**Services and songs**

| Tool | What it does | Offered by |
| --- | --- | --- |
| [`read-service`](#read-service) | Read the order of service | [`churchtrac-browser`](provider-list.md#churchtrac-browser) |
| [`read-songs`](#read-songs) | Read the words of the service's songs | [`churchtrac-browser`](provider-list.md#churchtrac-browser) |
| [`import-songs`](#import-songs) | Bring in songs | [`churchtrac-browser`](provider-list.md#churchtrac-browser), [`openlp`](provider-list.md#openlp) |
| [`find-songs`](#find-songs) | Find the songs in the library | [`churchkit`](provider-list.md#churchkit) |
| [`add-readings`](#add-readings) | Add the words of the readings | [`churchkit`](provider-list.md#churchkit) |
| [`make-bulletin`](#make-bulletin) | Make the bulletin | [`churchkit`](provider-list.md#churchkit) |
| [`make-slides`](#make-slides) | Make the slides | [`churchkit`](provider-list.md#churchkit) |
| [`make-openlp`](#make-openlp) | Make a song file for OpenLP | [`churchkit`](provider-list.md#churchkit) |

**Posts**

| Tool | What it does | Offered by |
| --- | --- | --- |
| [`post-video`](#post-video) | Post a video | [`facebook-agent`](provider-list.md#facebook-agent), [`facebook-browser`](provider-list.md#facebook-browser), [`facebook-token`](provider-list.md#facebook-token), [`youtube-agent`](provider-list.md#youtube-agent), [`youtube-browser`](provider-list.md#youtube-browser) |
| [`post-audio`](#post-audio) | Post the sound | [`spotify-browser`](provider-list.md#spotify-browser) |
| [`post-message`](#post-message) | Post a message | [`facebook-browser`](provider-list.md#facebook-browser) |
| [`post-short`](#post-short) | Post a clip | [`by-hand`](provider-list.md#by-hand), [`facebook-agent`](provider-list.md#facebook-agent), [`facebook-browser`](provider-list.md#facebook-browser), [`facebook-token`](provider-list.md#facebook-token), [`youtube-agent`](provider-list.md#youtube-agent), [`youtube-browser`](provider-list.md#youtube-browser) |
| [`post-story`](#post-story) | Post a clip as a story | [`facebook-agent`](provider-list.md#facebook-agent), [`facebook-browser`](provider-list.md#facebook-browser), [`facebook-token`](provider-list.md#facebook-token) |
| [`find-post`](#find-post) | Find a post | [`facebook-agent`](provider-list.md#facebook-agent), [`facebook-browser`](provider-list.md#facebook-browser), [`facebook-token`](provider-list.md#facebook-token), [`podcast-feed`](provider-list.md#podcast-feed), [`spotify-browser`](provider-list.md#spotify-browser), [`youtube-agent`](provider-list.md#youtube-agent), [`youtube-browser`](provider-list.md#youtube-browser), [`youtube-public`](provider-list.md#youtube-public) |
| [`read-post`](#read-post) | Read a post | [`facebook-browser`](provider-list.md#facebook-browser), [`podcast-feed`](provider-list.md#podcast-feed), [`spotify-browser`](provider-list.md#spotify-browser), [`youtube-agent`](provider-list.md#youtube-agent), [`youtube-browser`](provider-list.md#youtube-browser), [`youtube-public`](provider-list.md#youtube-public) |
| [`change-post`](#change-post) | Change a post | [`facebook-browser`](provider-list.md#facebook-browser), [`youtube-browser`](provider-list.md#youtube-browser) |
| [`hide-post`](#hide-post) | Hide a post | [`facebook-browser`](provider-list.md#facebook-browser), [`youtube-browser`](provider-list.md#youtube-browser) |

**The website**

| Tool | What it does | Offered by |
| --- | --- | --- |
| [`make-website`](#make-website) | Make the website | [`churchkit`](provider-list.md#churchkit) |
| [`publish-website`](#publish-website) | Publish the website | [`folder`](provider-list.md#folder), [`github-pages-action`](provider-list.md#github-pages-action), [`github-pages-token`](provider-list.md#github-pages-token), [`github-pages`](provider-list.md#github-pages) |
| [`rebuild-website`](#rebuild-website) | Have the church's main website built again | [`church-website-hook`](provider-list.md#church-website-hook), [`church-website-key`](provider-list.md#church-website-key) |

**Files and messages**

| Tool | What it does | Offered by |
| --- | --- | --- |
| [`put-file`](#put-file) | Put a file somewhere | [`drive-agent`](provider-list.md#drive-agent), [`drive-browser`](provider-list.md#drive-browser), [`folder`](provider-list.md#folder) |
| [`list-files`](#list-files) | List the files in a folder | [`drive-agent`](provider-list.md#drive-agent), [`drive-browser`](provider-list.md#drive-browser), [`drive-script`](provider-list.md#drive-script), [`folder`](provider-list.md#folder) |
| [`get-file`](#get-file) | Get a file | [`drive-agent`](provider-list.md#drive-agent), [`drive-browser`](provider-list.md#drive-browser), [`drive-script`](provider-list.md#drive-script), [`folder`](provider-list.md#folder) |
| [`notify`](#notify) | Tell people something | [`churchkit`](provider-list.md#churchkit) |
| [`send-message`](#send-message) | Carry a message | [`chat`](provider-list.md#chat), [`gmail`](provider-list.md#gmail), [`mail-server`](provider-list.md#mail-server), [`muse-mail`](provider-list.md#muse-mail), [`muse-network`](provider-list.md#muse-network) |
| [`ask`](#ask) | Ask people something | [`churchkit`](provider-list.md#churchkit) |
| [`ask-agent`](#ask-agent) | Ask the agent for something | [`churchkit`](provider-list.md#churchkit) |
| [`read-replies`](#read-replies) | Read the replies | [`chat`](provider-list.md#chat), [`gmail`](provider-list.md#gmail), [`muse-mail`](provider-list.md#muse-mail), [`muse-network`](provider-list.md#muse-network) |
| [`list-people`](#list-people) | Read a list of people | [`churchkit`](provider-list.md#churchkit) |
| [`post-report`](#post-report) | Tell the people who make ChurchKit | [`github-reports`](provider-list.md#github-reports) |
| [`find-report`](#find-report) | Find a report | [`github-reports`](provider-list.md#github-reports) |
| [`remove-report`](#remove-report) | Take a report down | [`github-reports`](provider-list.md#github-reports) |

**The church's work**

| Tool | What it does | Offered by |
| --- | --- | --- |
| [`save-work`](#save-work) | Save the work | [`github-agent`](provider-list.md#github-agent), [`github-token`](provider-list.md#github-token), [`github`](provider-list.md#github) |
| [`get-work`](#get-work) | Get the work | [`github-agent`](provider-list.md#github-agent), [`github-token`](provider-list.md#github-token), [`github`](provider-list.md#github) |

**What a helper can offer**

| Tool | What it does | Offered by |
| --- | --- | --- |
| [`think`](#think) | Think | [`gemini`](provider-list.md#gemini) |
| [`use-files`](#use-files) | Work with files |  |
| [`use-a-browser`](#use-a-browser) | Use a browser |  |
| [`use-a-connection`](#use-a-connection) | Use one of the agent's connections |  |

## Getting a recording

### ingest-recording

Brings in recordings from one source, like a folder, Google Drive or a podcast. In a flow for sermons, it looks for the recording of that sermon, or takes the oldest new one if the flow began with `--record new`. For a whole folder, the agent uses it once for each file, and asks if it gets stuck. If ChurchKit can't tell which sermon a recording belongs to, it asks. [Recordings](recordings.md#which-sermon-it-goes-to) has the rules, the same for every source.

| | |
| --- | --- |
| **Works on** | `sermon` |
| **Begins** | `sermon` |
| **Makes** | `record.recording` |
| **Makes if it can** | `record.date`, `record.title`, `record.speaker`, `record.passage`, `record.description`, `record.title_card` |
| **Adds a line to** | `record.media` |
| **What the provider does** | `list`: Says what's there. It hands back `found`: each one: its id there and its name. And whatever else the source says: how big it is, when it was put there or posted, its title, its description, its speaker, its passage, the address of its picture, its link, and how long it is.<br>`get`: Gets one of them. It's only used when a step needs the file. It hands back `file`: the path of the file on this computer. |
| **Also reads** | every sermon |
| **Made again if one of these changes** | Never by itself |
| **What people are asked** | "Is this the right recording?" |
| **Offered by** | [`churchkit`](provider-list.md#churchkit), [`drive-agent`](provider-list.md#drive-agent), [`drive-browser`](provider-list.md#drive-browser), [`drive-script`](provider-list.md#drive-script), [`folder`](provider-list.md#folder), [`podcast-feed`](provider-list.md#podcast-feed), [`youtube-public`](provider-list.md#youtube-public) |
| **Before 0.12** | `take-from-storage`, `import-archive`, `import-podcast`, `import-youtube`, `fetch-recording` |

**What always holds for whoever does it:**

- What the source itself says, like an episode's title and its description, is taken without any setting. Of a file's name, only the date counts, unless `name_pattern` says more.
- What the step names under `exclude` isn't taken, and doesn't have to fit. That's for the stream of a whole service, whose title, description and picture are the service's.
- The date of something that was posted, like an episode, is the day it was posted. If its own name or description says on which day it was preached, it's that one.
- If a sermon with the same title is there already, within a week of that day, ask whether it's the same one.

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `name_pattern` | If the names of the files say more than the date: how they're put together, with `{date}`, `{title}`, `{speaker}` and `{passage}`. Without it, only a date is read from a name. | Text | Nothing |
| `date_format` | How the dates in the names are written, in the letters that Python uses. `%m-%d-%y` is 04-21-19. | Text | `%Y-%m-%d` |
| `speaker` | The preacher, if nobody names one. Without it, the sermon has no speaker. | Text, up to 120 characters | Nothing |
| `kinds` | Which kinds of file are recordings. Anything else is left alone. | A list. Each one: text | `["mp3", "m4a", "wav", "aac", "flac", "ogg", "wma", "mp4", "mov", "m4v", "mkv", "avi", "webm"]` |
| `want` | What to get if there's a choice. Sound is enough for a transcript. | One of `audio`, `video` | `audio` |
| `since` | Leave out everything from before this day. Without it, nothing is left out. | A date, like `2026-01-01` | Nothing |
| `limit` | If the tool is used by itself, or in a flow for the church as a whole: the most new sermons at one time. Files come in with the oldest first, and what's posted already with the newest first. A flow that began with `--record new` always takes one, and that's the oldest new one, whatever this says. | A whole number, 1 or more | `1` |

| It hands back | What that is |
| --- | --- |
| `skipped` | What wasn't brought in, each with the reason, like that it's here already or that it's still live. |

### cut-recording

Cuts away what comes before and after the sermon, and moves every time that was based on the longer recording. If the copy's start and end are the whole recording, it has nothing to do. The longer one is kept, so that it can be cut again.

| | |
| --- | --- |
| **Works on** | `sermon` |
| **Needs** | `record.recording`, `record.media.timed_on.sermon_bounds` |
| **Uses, if it's there** | `record.transcript`, `record.sections` |
| **Changes** | `record.recording`, `record.media.timed_on.sermon_bounds`, `record.transcript`, `record.sections` |
| **Done again if one of these changes** | `record.media.timed_on.sermon_bounds` |
| **What people are asked** | "Is the recording cut in the right places?" |
| **Offered by** | [`churchkit`](provider-list.md#churchkit) |
| **Before 0.12** | `cut-recording` |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `lead_in` | How many seconds to keep before the sermon starts. | A number, 0 or more | `0` |
| `lead_out` | How many seconds to keep after it ends. | A number, 0 or more | `0` |
| `quick` | For a video: cut without converting it again. It's much faster, but the video can start a few seconds early. | `true` or `false` | `false` |

### find-sermon

Reads the transcript of a whole service, and says where the sermon starts and ends. It changes the start and the end of the copy that the transcript was made from. If they look wrong, the agent says so.

| | |
| --- | --- |
| **Works on** | `sermon` |
| **Needs** | `record.transcript` |
| **Uses, if it's there** | `record.speaker`, `record.passage` |
| **Changes** | `record.media.timed_on.sermon_bounds` |
| **Done again if one of these changes** | `record.recording.fingerprint` |
| **What people are asked** | "Is this where the sermon starts and ends?" The skill for writing flows asks who should approve it |
| **Offered by** | [`churchkit`](provider-list.md#churchkit) |
| **Before 0.12** | `read-transcript` |

### level-audio

Makes a copy of the recording's sound with the volume evened out, at a set loudness.

| | |
| --- | --- |
| **Works on** | `sermon` |
| **Needs** | `record.recording` |
| **Makes** | `record.leveled` |
| **Made again if one of these changes** | `record.recording` |
| **Offered by** | [`churchkit`](provider-list.md#churchkit) |
| **Before 0.12** | `level-audio` |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `target` | How loud to make it, in LUFS. -16 is usual for speech, and YouTube plays at about -14. | A number from -40 to -5 | `-16` |
| `peak` | The loudest moment, in dBTP. | A number from -9 to 0 | `-1.5` |
| `range` | How much the volume can go up and down, in LU. | A number from 1 to 20 | `11` |
| `bitrate` | The quality of the file. | Text like `160k` | `160k` |

### file-recording

Moves the original from the folder for new recordings to the folder for finished ones. Its name there [begins with the date](outbox.md#what-a-file-is-called). It never copies or deletes it. If it's in neither folder, or two have its name, it says so and moves nothing.

| | |
| --- | --- |
| **Works on** | `sermon` |
| **Needs** | `record.recording` |
| **Makes** | `record.filed` |
| **Made again if one of these changes** | Never by itself |
| **If it's late** | `send`: Send it when the provider is back. If its words are about a day that has passed, it's held, and someone is asked |
| **If it's there already** | `once`: Never send it twice |
| **To look whether it's there** | [`list-files`](#list-files) |
| **Offered by** | [`drive-agent`](provider-list.md#drive-agent), [`drive-browser`](provider-list.md#drive-browser), [`drive-script`](provider-list.md#drive-script), [`folder`](provider-list.md#folder) |
| **Before 0.12** | `file-in-storage` |

## Words and pictures for a sermon

### transcribe

Writes down what was said, sentence by sentence, with the time of each one.

| | |
| --- | --- |
| **Works on** | `sermon` |
| **Needs** | `record.recording` |
| **Makes** | `record.transcript` |
| **Makes if it can** | `record.loudness` |
| **Made again if one of these changes** | `record.recording.fingerprint` |
| **What people are asked** | "Is this transcript okay?" |
| **Offered by** | [`cohere`](provider-list.md#cohere), [`whisper`](provider-list.md#whisper) |
| **Before 0.12** | `transcribe` |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `language` | The language that's spoken. Without it, it's the church's. | A language code, like `en` | Nothing |
| `much` | If a sermon is transcribed again: how many words in 100 have to be different before what was written from the transcript is written again. 100 different words in one place are always enough. | A number from 0 to 100 | `5` |

### make-subtitles

Makes a file with subtitles from the transcript.

| | |
| --- | --- |
| **Works on** | `sermon` |
| **Needs** | `record.transcript` |
| **Makes** | `record.subtitles` |
| **Made again if one of these changes** | `record.transcript` |
| **What people are asked** | "Are these subtitles okay?" |
| **Offered by** | [`churchkit`](provider-list.md#churchkit) |
| **Before 0.12** | `make-subtitles` |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `format` | The kind of file. Almost every website takes `srt`. | One of `srt`, `vtt` | `srt` |
| `line_length` | The most characters on a line. | A whole number from 20 to 80 | `42` |
| `lines` | The most lines at one time. | A whole number from 1 to 3 | `2` |

### write-summary

Reads the whole transcript once, and writes a short summary. It also picks topics from the church's list, marks which parts are about which topic, and finds the passage.

| | |
| --- | --- |
| **Works on** | `sermon` |
| **Needs** | `record.transcript` |
| **Uses, if it's there** | `record.title`, `record.speaker`, `record.passage` |
| **Makes** | `record.summary` |
| **Makes if it can** | `record.topics`, `record.sections`, `record.passage`, `record.topical`, `record.title` |
| **Only with a setting** | `record.title` with `title_when_missing: write` |
| **Also reads** | the church's list of topics |
| **Made again if one of these changes** | `record.recording.fingerprint` |
| **What people are asked** | "Is this summary okay?" The skill for writing flows asks who should approve it |
| **Offered by** | [`churchkit`](provider-list.md#churchkit) |
| **Before 0.12** | `read-transcript` |

**What always holds for whoever does it:**

- Only what's in the transcript. No teaching, quote or detail that the preacher didn't say.
- What was taught is said as it was taught. Don't correct it, soften it or remark on it.
- What isn't there is left out, and never guessed.
- Announcements, greetings and prayers aren't in the summary.
- Unless the church says something else, 1 to 3 topics, and at most 4 sections, each about 2 minutes or longer, on something that isn't a main topic.
- If nobody is named as the preacher, nobody is named.

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `preacher` | How the summary speaks of the preacher, in the church's words. The agent asks for it at setup, and shows an example. | Text, up to 300 characters | Nothing |
| `shortest` | If the church wants a certain length: about the fewest words. The agent is told, and no program counts them. | A whole number, 10 or more | Nothing |
| `longest` | The same for the most words. | A whole number from 20 to 800 | Nothing |
| `title_when_missing` | What to do if there's no title: wait for someone to give one, or write one from the sermon. | One of `leave`, `write` | `leave` |
| `new_topics` | Whether it can add a topic to the church's list if none of them fits. A new one goes into the group "Other". | `true` or `false` | `true` |

| It hands back | What that is |
| --- | --- |
| `new_topics` | Which of the topics aren't on the church's list yet. |

### write-posts

Writes the words for each post, and a title for each one that has a title, all of them at one time. It says nothing that the preacher didn't say.

| | |
| --- | --- |
| **Works on** | `sermon` |
| **Needs** | `record.title` |
| **Uses, if it's there** | `record.summary`, `record.transcript`, `record.speaker`, `record.passage`, `record.sections` |
| **Makes** | `record.posts.{for}.words` |
| **Makes if it can** | `record.posts.{for}.title` |
| **Made again if one of these changes** | `record.title`, `record.passage`, `record.speaker`, `record.summary`, `record.recording.fingerprint` |
| **What people are asked** | "Are these posts okay?" The skill for writing flows asks who should approve it |
| **Offered by** | [`churchkit`](provider-list.md#churchkit) |
| **Before 0.12** | `write-posts` |

**What always holds for whoever does it:**

- Only what's in the transcript. No teaching, quote or detail that the preacher didn't say.
- What was taught is said as it was taught. Don't correct it, soften it or remark on it.
- The passage is named and not quoted.
- If nobody is named as the preacher, nobody is named.
- The address of the sermon's page on the website can be in the words as `{sermon.page}`. Then the post waits until the page is up, whether the step that sends it requires `step.website` or not. It's filled in as the whole address when the post is sent, and it's never made up.
- If no flow of the church puts sermons on the website, the words don't have that address.

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `for` | Which posts to write for, by the tool that posts them, like `main-channel.post-video`. | A list. Each one: the id of a configured provider, a dot and one of its tools, like `whisper.transcribe` | It has to be given |
| `voice` | How the posts sound, in the church's words. The agent asks for it at setup, and shows an example. | Text, up to 1,000 characters | Nothing |
| `title` | The pattern for a title, with `{title}`, `{speaker}`, `{passage}` and `{date}`. What a sermon doesn't have is left out, with the sign next to it. | Text, up to 200 characters | `{title} \| {passage}` |
| `per_post` | For a post that needs a `voice` or a `title` of its own: which ones, by the tool that posts it. | A table: the tool that posts it, like `main-channel.post-video`, with `voice`, `title` | Nothing |
| `from_transcript` | Whether to read the whole transcript and not only the summary. The posts get better, and it reads about fifty times as much. | `true` or `false` | `false` |

### make-title-card

Makes the Sermon Title Card from the sermon's details, in the church's look. Each church says what its card shows, and not every church has one. What else has to be there before it's made, like the passage, a church writes under `requires` on the step.

| | |
| --- | --- |
| **Works on** | `sermon` |
| **Needs** | `record.title` |
| **Uses, if it's there** | `record.passage`, `record.speaker`, `record.date` |
| **Makes** | `record.title_card` |
| **Also reads** | the church's look, the church's settings, like its name and its time zone |
| **Made again if one of these changes** | `record.title`, the fields that it says it showed |
| **What people are asked** | "Is this Sermon Title Card okay?" The skill for writing flows asks who should approve it |
| **Offered by** | [`churchkit`](provider-list.md#churchkit) |
| **Before 0.12** | `make-card` |

**What always holds for whoever does it:**

- No picture shows Christ.

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `way` | Whether the agent makes a new one each time, or ChurchKit fills in one design that the church approved. Without it, the church's look says. | One of `new`, `template` | Nothing |
| `choices` | How many to make, so that people can choose one. Choosing it is the yes to it. | A whole number from 1 to 3 | `1` |

| It hands back | What that is |
| --- | --- |
| `shown` | Which fields of the sermon are on this card. |

### read-picture

Reads the title, speaker and passage from the Sermon Title Card, like a title slide that someone at the church made. What it doesn't show is left out.

| | |
| --- | --- |
| **Works on** | `sermon` |
| **Needs** | `record.title_card` |
| **Makes if it can** | `record.title`, `record.speaker`, `record.passage` |
| **Made again if one of these changes** | `record.title_card` |
| **Offered by** | [`churchkit`](provider-list.md#churchkit) |
| **Before 0.12** | `read-picture` |

### grab-frame

Saves one frame of the recording as the Sermon Title Card. It's for a church whose video always shows a title slide at the same time.

| | |
| --- | --- |
| **Works on** | `sermon` |
| **Needs** | `record.recording` |
| **Makes** | `record.title_card` |
| **Made again if one of these changes** | `record.recording.fingerprint` |
| **What people are asked** | "Is this picture okay as the Sermon Title Card?" |
| **Offered by** | [`churchkit`](provider-list.md#churchkit) |
| **Before 0.12** | `grab-frame` |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `at` | How many seconds into the video. | A number, 0 or more | `3` |

### make-video

Makes the video that goes out. For a sermon that was filmed, it puts the evened-out sound with the film. For a sound recording, it puts the sound with the Sermon Title Card, or with one fixed picture that the church has saved. If a flow would make such a video and has neither, ChurchKit says so before it runs.

| | |
| --- | --- |
| **Works on** | `sermon` |
| **Needs** | `record.recording` |
| **Needs in one case** | `record.title_card`, if `record.recording.kind` is `audio` and `picture` is left out |
| **Uses, if it's there** | `record.leveled`, `record.title_card` |
| **Makes** | `record.video` |
| **Also reads** | the files that the church keeps for this provider, in `resources/` |
| **Made again if one of these changes** | `record.recording`, `record.leveled`, `record.title_card` |
| **What people are asked** | "Is this video okay?" The skill for writing flows asks who should approve it |
| **Offered by** | [`churchkit`](provider-list.md#churchkit) |
| **Before 0.12** | `make-video` |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `picture` | For a sound recording: one fixed picture that the church has saved, a file in `resources/churchkit/`. Every video from sound then shows it, in the place of the Sermon Title Card. | Text, up to 300 characters | Nothing |
| `width` | How wide, in pixels. | A whole number from 640 to 3840 | `1920` |
| `height` | How high, in pixels. | A whole number from 360 to 2160 | `1080` |
| `rate` | Frames a second. | A whole number from 1 to 60 | `30` |
| `keyframe_seconds` | How many seconds there can be between two full frames. Spotify refuses 15 and more. | A whole number from 1 to 14 | `10` |

## Clips

> **In development.** This isn't the core. It's gone over when its turn comes, and until then, it says what this is for. It comes from how it is today, and what a decision has changed is in it already.

### find-clips

Reads the whole transcript and picks short parts that make sense by themselves. Each one begins a clip. After a plain no to one of them, it picks [another part in its place](clips.md#when-someone-says-no-to-a-clip), and the message that asks about a clip says so.

| | |
| --- | --- |
| **Works on** | `sermon` |
| **Begins** | `clip` |
| **Needs** | `record.transcript` |
| **Uses, if it's there** | `record.title`, `record.media.timed_on.sermon_bounds`, `record.recording`, `record.passed_over` |
| **Makes** | `new.sermon`, `new.title`, `new.stretch` |
| **Makes if it can** | `new.why`, `new.misheard`, `record.passed_over` |
| **Made again if one of these changes** | Never by itself |
| **After a plain no to one of them** | Another one is picked in its place |
| **What people are asked** | "Should this clip be made?" The skill for writing flows asks who should approve it |
| **Offered by** | [`churchkit`](provider-list.md#churchkit) |
| **Before 0.12** | `find-clips` |

**What always holds for whoever does it:**

- Each one is one stretch, and never two joined together.
- If there are several, they come from different parts of the sermon.
- Never choose a part to make the preacher say something else. If someone who didn't hear the sermon could take it the wrong way, say so in `misheard`.

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `look_for` | What makes a good clip, in the church's words. Without it, a part that says one thing and makes sense by itself. | Text, up to 1,000 characters | Nothing |
| `how_many` | The most clips from one sermon. It picks fewer if there aren't that many good ones. | A whole number from 1 to 20 | `3` |
| `shortest` | The shortest one, in seconds. | A whole number from 5 to 180 | `20` |
| `longest` | The longest one, in seconds, with the closing screen. | A whole number from 10 to 180 | `60` |
| `start` | If someone knows which part they want: where it starts, in seconds. It's one clip then, and nobody has to look. | A number, 0 or more | Nothing |
| `end` | Where it ends. | A number, 0 or more | Nothing |
| `title` | And its title. Without it, it has the first words that are said. | Text, up to 200 characters | Nothing |

### time-words

Cuts the clip's sound out of the sermon and listens to it by itself, to find when each word is said. It also moves the start and the end to the nearest quiet moment. If the recording isn't on this computer, it's gotten from where the sermon is posted. If it isn't posted anywhere either, the step stops there and [asks for the recording](approvals.md#when-a-step-needs-help), as for anything that's missing.

| | |
| --- | --- |
| **Works on** | `clip` |
| **Needs** | `record.stretch` |
| **Uses, if it's there** | `record.sermon.recording`, `record.sermon.leveled`, `record.sermon.media` |
| **Makes** | `record.sound`, `record.heard` |
| **Changes** | `record.stretch` |
| **Made again if one of these changes** | `record.stretch` |
| **Offered by** | [`cohere`](provider-list.md#cohere), [`whisper`](provider-list.md#whisper) |
| **Before 0.12** | `time-words` |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `loudness` | How loud to make the clip, in LUFS. | A number from -40 to -5 | `-14` |

### words-in-lines

Compares what was heard with the transcript, decides what was really said, and breaks it into short lines for the screen.

| | |
| --- | --- |
| **Works on** | `clip` |
| **Needs** | `record.stretch`, `record.heard` |
| **Uses, if it's there** | `record.title`, `record.sound` |
| **Makes** | `record.timed_words` |
| **Made again if one of these changes** | `record.stretch`, `record.heard` |
| **Offered by** | [`churchkit`](provider-list.md#churchkit) |
| **Before 0.12** | `words-in-lines` |

**What always holds for whoever does it:**

- Every word that was said, in order, and no other.
- Where what was heard and the transcript differ, take one of the two. If it isn't clear which, bring it up.

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `longest_line` | About how many characters fit on a line. | A whole number from 10 to 60 | `24` |
| `most_lines` | About how many lines to show at one time. | A whole number from 1 to 8 | `4` |

### find-preacher

Takes one picture of each shot in the clip's part of the video, and asks which person is preaching. The frame can then follow them. If there's no video of the sermon, it says so and is done.

| | |
| --- | --- |
| **Works on** | `clip` |
| **Needs** | `record.stretch` |
| **Uses, if it's there** | `record.sermon.recording`, `record.sermon.media` |
| **Makes if it can** | `record.preacher` |
| **Made again if one of these changes** | `record.stretch` |
| **Offered by** | [`churchkit`](provider-list.md#churchkit) |
| **Before 0.12** | `who-is-preaching` |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `height` | If the video isn't on this computer, it's downloaded from where the sermon is posted: the most lines. | A whole number, 240 or more | `1080` |

### make-clip

Makes an upright video with the words lighting up as they're said, the church's look, and a closing screen. If the sermon was filmed, it's cropped around the preacher. Otherwise, it's made from the sound, with a picture of its own in 9:16 or something that moves. It works without making an image.

| | |
| --- | --- |
| **Works on** | `clip` |
| **Needs** | `record.title`, `record.stretch`, `record.timed_words`, `record.sound` |
| **Uses, if it's there** | `record.preacher`, `record.sermon.recording`, `record.sermon.media`, `record.sermon.title`, `record.sermon.speaker`, `record.sermon.passage` |
| **Makes** | `record.video` |
| **Makes if it can** | `record.cover` |
| **Also reads** | the church's look, the church's settings, like its name and its time zone |
| **Made again if one of these changes** | `record.title`, `record.stretch`, `record.timed_words`, `record.sound`, `record.preacher`, `record.sermon.title`, `record.sermon.speaker`, `record.sermon.passage` |
| **What people are asked** | "Is this clip okay?" The skill for writing flows asks who should approve it |
| **Offered by** | [`churchkit`](provider-list.md#churchkit) |
| **Before 0.12** | `make-clip`, `clip-from-video` |

**What always holds for whoever does it:**

- No picture shows Christ.

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `from` | Whether to use the film if there is one, or always the sound. | One of `film-if-there`, `sound` | `film-if-there` |
| `way` | For one from the sound: whether the agent makes a new design each time, or ChurchKit fills in one that the church approved. Without it, the church's look says. | One of `new`, `template` | Nothing |
| `camera` | For one from the film: whether the frame moves with a preacher who walks, or never moves. | One of `follow`, `still` | `follow` |
| `closer` | For one from the film: how far to zoom in. 1 is the full height. | A number from 1 to 4 | `1` |
| `height` | If the film isn't on this computer: the most lines to download. | A whole number, 240 or more | `1080` |

### write-clip-posts

Writes a few words for each post of a clip, and a title for each one that has a title, from what's said in it. It says nothing that the preacher didn't say.

| | |
| --- | --- |
| **Works on** | `clip` |
| **Needs** | `record.title`, `record.timed_words` |
| **Uses, if it's there** | `record.why`, `record.misheard`, `record.sermon.title`, `record.sermon.speaker`, `record.sermon.passage` |
| **Makes** | `record.posts.{for}.words` |
| **Makes if it can** | `record.posts.{for}.title` |
| **Made again if one of these changes** | `record.title`, `record.timed_words`, `record.sermon.title`, `record.sermon.speaker`, `record.sermon.passage` |
| **What people are asked** | "Are these posts okay?" The skill for writing flows asks who should approve it |
| **Offered by** | [`churchkit`](provider-list.md#churchkit) |
| **Before 0.12** | `write-clip-posts` |

**What always holds for whoever does it:**

- Only what's in the transcript. No teaching, quote or detail that the preacher didn't say.
- What was taught is said as it was taught. Don't correct it, soften it or remark on it.
- The passage is named and not quoted.
- If nobody is named as the preacher, nobody is named.
- The words promise no more than the clip says.

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `for` | Which posts to write for, by the tool that posts them, like `main-channel.post-short`. | A list. Each one: the id of a configured provider, a dot and one of its tools, like `whisper.transcribe` | It has to be given |
| `voice` | How the posts sound, in the church's words. The agent asks for it at setup, and shows an example. | Text, up to 1,000 characters | Nothing |
| `title` | The pattern for a title, with `{clip}` for the clip's own title, and `{title}`, `{speaker}` and `{passage}` of the sermon. | Text, up to 200 characters | `{clip}` |
| `whole_sermon` | A sentence that says where the whole sermon is. Links under a clip don't work, so it's in words. Without it, nothing is said about it. | Text, up to 300 characters | Nothing |
| `per_post` | For a post that needs a `voice` or a `title` of its own: which ones, by the tool that posts it. | A table: the tool that posts it, like `main-channel.post-video`, with `voice`, `title` | Nothing |

## Services and songs

> **In development.** This isn't the core. It's gone over when its turn comes, and until then, it says what this is for. It comes from how it is today, and what a decision has changed is in it already.

### read-service

Reads an order of service from the church's planning program. If ChurchKit has that service already, it brings in what changed, and keeps what a person corrected here. If the program has a second one that day, that one begins too. The words of a protected translation are only kept if the church has the right to use them.

| | |
| --- | --- |
| **Works on** | `service` |
| **Begins** | `service` |
| **Makes** | `record.lines`, `record.from` |
| **Makes if it can** | `record.name`, `record.time`, `record.also_at`, `record.place`, `record.season`, `record.theme`, `record.serving`, `record.notes` |
| **Made again if one of these changes** | Never by itself |
| **Offered by** | [`churchtrac-browser`](provider-list.md#churchtrac-browser) |
| **Before 0.12** | `service-from-planner` |

**What always holds for whoever does it:**

- A line's label is the church's own words, exactly. Its kind is only given if it's clear.

| It hands back | What that is |
| --- | --- |
| `kept` | Where the program says something else than a person who corrected it here. |

### read-songs

Finds the words of each song in the service, wherever the church keeps them.

| | |
| --- | --- |
| **Works on** | `service` |
| **Needs** | `record.lines` |
| **Makes if it can** | `record.song_words` |
| **Made again if one of these changes** | `record.lines` |
| **Offered by** | [`churchtrac-browser`](provider-list.md#churchtrac-browser) |
| **Before 0.12** | `songs-from-planner` |

### import-songs

Brings songs into the church's library.

| | |
| --- | --- |
| **Begins** | `song` |
| **Makes** | `new.title` |
| **Makes if it can** | `new.other_titles`, `new.authors`, `new.performers`, `new.copyright`, `new.ccli`, `new.hymnals`, `new.tune`, `new.themes`, `new.scripture`, `new.language`, `new.parts`, `new.arrangements`, `new.links`, `new.files`, `new.notes`, `new.copies` |
| **Also reads** | the library of songs |
| **Made again if one of these changes** | Never by itself |
| **Offered by** | [`churchtrac-browser`](provider-list.md#churchtrac-browser), [`openlp`](provider-list.md#openlp) |
| **Before 0.12** | `library-from-planner`, `library-from-openlp` |

### find-songs

Finds each song of the service in the church's library.

| | |
| --- | --- |
| **Works on** | `service` |
| **Needs** | `record.lines` |
| **Makes if it can** | `record.songs` |
| **Also reads** | the library of songs |
| **Made again if one of these changes** | `record.lines` |
| **Offered by** | [`churchkit`](provider-list.md#churchkit) |
| **Before 0.12** | `songs-from-library` |

### add-readings

Fills in the words of each Bible reading in the service, from a free translation that's on this computer.

| | |
| --- | --- |
| **Works on** | `service` |
| **Needs** | `record.lines` |
| **Makes if it can** | `record.passage_words` |
| **Made again if one of these changes** | `record.lines` |
| **Offered by** | [`churchkit`](provider-list.md#churchkit) |
| **Before 0.12** | `words-for-service` |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `version` | `bsb` is the Berean Standard Bible, `kjv` the King James Version, and `asv` the American Standard Version. Without it, it's the church's `bible` if that's one of these three. Otherwise, the agent asks. | One of `bsb`, `kjv`, `asv` | Nothing |

### make-bulletin

Makes the printed order of service as a PDF, flat or folded, in the church's look.

| | |
| --- | --- |
| **Works on** | `service` |
| **Needs** | `record.date`, `record.lines` |
| **Uses, if it's there** | `record.name`, `record.time`, `record.also_at`, `record.place`, `record.season`, `record.theme`, `record.serving`, `record.passage_words`, `record.songs`, `record.song_words`, `record.songs.*.song.title`, `record.songs.*.song.parts`, `record.songs.*.song.arrangements`, `record.songs.*.song.authors`, `record.songs.*.song.copyright` |
| **Makes** | `record.bulletin` |
| **Also reads** | the church's look, the church's settings, like its name and its time zone, the files that the church keeps for this provider, in `resources/`, every sermon, records of the church's own kinds |
| **Made again if one of these changes** | `record.date`, `record.name`, `record.time`, `record.also_at`, `record.place`, `record.season`, `record.theme`, `record.serving`, `record.lines`, `record.passage_words`, `record.songs`, `record.song_words`, `record.songs.*.song.title`, `record.songs.*.song.parts`, `record.songs.*.song.arrangements`, `record.songs.*.song.authors`, `record.songs.*.song.copyright`, the church's look, the church's settings, like its name and its time zone, the files that the church keeps for this provider, in `resources/`, whatever its settings name |
| **What people are asked** | "Is this bulletin okay?" The skill for writing flows asks who should approve it |
| **Offered by** | [`churchkit`](provider-list.md#churchkit) |
| **Before 0.12** | `make-bulletin` |

**What always holds for whoever does it:**

- No picture shows Christ.

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `way` | Whether the agent designs it, or ChurchKit fills in one design that the church approved. Without it, the church's look says. | One of `new`, `template` | Nothing |
| `layout` | `flat`: full pages. `folded`: a booklet, two pages on each side. `threefold`: one sheet folded in thirds. `half`: the same small page twice on a sheet, to cut in two. | One of `flat`, `folded`, `threefold`, `half` | `flat` |
| `blocks` | What to print, in order. | A list. [Each line has fields of its own](made-files.md#a-block-of-the-bulletin) | `[{"block": "cover"}, {"block": "order"}]` |
| `songs` | How much of each song to print. The words need a license for songs that aren't in the public domain. If nobody has said, the agent asks. | One of `title`, `first-line`, `words` | Nothing |

### make-slides

Makes the slides for a service from its order, in whatever form the tool gives.

| | |
| --- | --- |
| **Works on** | `service` |
| **Needs** | `record.date`, `record.lines` |
| **Uses, if it's there** | `record.name`, `record.time`, `record.also_at`, `record.season`, `record.theme`, `record.passage_words`, `record.songs`, `record.song_words`, `record.songs.*.song.title`, `record.songs.*.song.parts`, `record.songs.*.song.arrangements`, `record.songs.*.song.authors`, `record.songs.*.song.copyright` |
| **Makes** | `record.presentation` |
| **Also reads** | the church's look, the church's settings, like its name and its time zone |
| **Made again if one of these changes** | `record.date`, `record.name`, `record.time`, `record.also_at`, `record.season`, `record.theme`, `record.lines`, `record.passage_words`, `record.songs`, `record.song_words`, `record.songs.*.song.title`, `record.songs.*.song.parts`, `record.songs.*.song.arrangements`, `record.songs.*.song.authors`, `record.songs.*.song.copyright`, the church's look, the church's settings, like its name and its time zone |
| **What people are asked** | "Are these slides okay?" The skill for writing flows asks who should approve it |
| **Offered by** | [`churchkit`](provider-list.md#churchkit) |
| **Before 0.12** | `make-presentation` |

**What always holds for whoever does it:**

- No picture shows Christ.

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `way` | Whether the agent designs them, or ChurchKit fills in one design that the church approved. Without it, the church's look says. | One of `new`, `template` | Nothing |

### make-openlp

Makes a file of a song that OpenLP can bring in, or any other program that reads OpenLyrics.

| | |
| --- | --- |
| **Works on** | `song` |
| **Needs** | `record.title` |
| **Uses, if it's there** | `record.other_titles`, `record.authors`, `record.copyright`, `record.ccli`, `record.hymnals`, `record.themes`, `record.language`, `record.parts`, `record.arrangements`, `record.notes` |
| **Makes** | `record.openlp` |
| **Made again if one of these changes** | `record.title`, `record.other_titles`, `record.authors`, `record.copyright`, `record.ccli`, `record.hymnals`, `record.themes`, `record.language`, `record.parts`, `record.arrangements`, `record.notes` |
| **Offered by** | [`churchkit`](provider-list.md#churchkit) |
| **Before 0.12** | `make-openlp` |

## Posts

### post-video

Posts a video. A title is enough: the one that was written for this post, or else the record's own. If a church wants the words or the subtitles first, it writes them under `requires` on the step. A clip can go out this way too, as an ordinary video.

| | |
| --- | --- |
| **Works on** | `sermon`, `clip` |
| **Needs** | `record.video`, `record.title` |
| **Uses, if it's there** | `record.posts.this.title`, `record.posts.this.words`, `sermon.title_card`, `sermon.subtitles`, `sermon.date`, `sermon.ai_content`, `clip.cover`, `clip.sermon.ai_content`, `record.goes_out` |
| **Makes** | `record.posts.this.link`, `record.posts.this.id_there`, `record.posts.this.went_out` |
| **Adds a line to** | `sermon.media` |
| **Made again if one of these changes** | Never by itself |
| **If it's late** | `send`: Send it when the provider is back. If its words are about a day that has passed, it's held, and someone is asked |
| **If it's there already** | `once`: Never send it twice |
| **To look whether it's there** | [`find-post`](#find-post) |
| **What people are asked** | "Can this video go out?" |
| **Offered by** | [`facebook-agent`](provider-list.md#facebook-agent), [`facebook-browser`](provider-list.md#facebook-browser), [`facebook-token`](provider-list.md#facebook-token), [`youtube-agent`](provider-list.md#youtube-agent), [`youtube-browser`](provider-list.md#youtube-browser) |
| **Before 0.12** | `post` |

### post-audio

Posts the sermon as an episode of a podcast. A title is enough: the one that was written for this post, or else the sermon's own.

| | |
| --- | --- |
| **Works on** | `sermon` |
| **Needs** | `record.recording`, `record.title` |
| **Uses, if it's there** | `record.posts.this.title`, `record.posts.this.words`, `record.leveled`, `record.video`, `record.title_card`, `record.date`, `record.goes_out` |
| **Makes** | `record.posts.this.link`, `record.posts.this.id_there`, `record.posts.this.went_out` |
| **Adds a line to** | `record.media` |
| **Made again if one of these changes** | Never by itself |
| **If it's late** | `send`: Send it when the provider is back. If its words are about a day that has passed, it's held, and someone is asked |
| **If it's there already** | `once`: Never send it twice |
| **To look whether it's there** | [`find-post`](#find-post) |
| **What people are asked** | "Can this episode go out?" |
| **Offered by** | [`spotify-browser`](provider-list.md#spotify-browser) |
| **Before 0.12** | `post` |

### post-message

Posts words, with a picture and a link if there are any.

| | |
| --- | --- |
| **Works on** | Any kind of record that has these fields |
| **Needs** | `record.posts.this.words`, `record.posts.{links_to}.link` |
| **Uses, if it's there** | `record.title_card`, `record.goes_out` |
| **Makes** | `record.posts.this.link`, `record.posts.this.id_there`, `record.posts.this.went_out` |
| **Made again if one of these changes** | Never by itself |
| **If it's late** | `send`: Send it when the provider is back. If its words are about a day that has passed, it's held, and someone is asked |
| **If it's there already** | `once`: Never send it twice |
| **To look whether it's there** | [`find-post`](#find-post) |
| **What people are asked** | "Can this go out?" |
| **Offered by** | [`facebook-browser`](provider-list.md#facebook-browser) |
| **Before 0.12** | New |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `links_to` | Which post to link to, by the tool that posts it, like `main-channel.post-video`. Without it, there's no link. With it, the message waits in the outbox until that post is up. | The id of a configured provider, a dot and one of its tools, like `whisper.transcribe` | Nothing |

### post-short

Posts a clip as a short upright video. A title is enough: the one that was written for this post, or else the clip's own.

| | |
| --- | --- |
| **Works on** | `clip` |
| **Needs** | `record.video`, `record.title` |
| **Uses, if it's there** | `record.posts.this.title`, `record.posts.this.words`, `record.cover`, `record.goes_out`, `record.sermon.ai_content` |
| **Makes** | `record.posts.this.went_out` |
| **Makes if it can** | `record.posts.this.link`, `record.posts.this.id_there` |
| **Made again if one of these changes** | Never by itself |
| **If it's late** | `send`: Send it when the provider is back. If its words are about a day that has passed, it's held, and someone is asked |
| **If it's there already** | `once`: Never send it twice |
| **To look whether it's there** | [`find-post`](#find-post) |
| **What people are asked** | "Can this clip go out?" |
| **Offered by** | [`by-hand`](provider-list.md#by-hand), [`facebook-agent`](provider-list.md#facebook-agent), [`facebook-browser`](provider-list.md#facebook-browser), [`facebook-token`](provider-list.md#facebook-token), [`youtube-agent`](provider-list.md#youtube-agent), [`youtube-browser`](provider-list.md#youtube-browser) |
| **Before 0.12** | `post-clip` |

### post-story

Posts a clip as a story. It has no words, and it's gone after a day.

| | |
| --- | --- |
| **Works on** | `clip` |
| **Needs** | `record.video` |
| **Uses, if it's there** | `record.goes_out`, `record.sermon.ai_content` |
| **Makes** | `record.posts.this.went_out` |
| **Makes if it can** | `record.posts.this.link`, `record.posts.this.id_there` |
| **Made again if one of these changes** | Never by itself |
| **If it's late** | `send`: Send it when the provider is back. If its words are about a day that has passed, it's held, and someone is asked |
| **If it's there already** | `once`: Never send it twice |
| **What people are asked** | "Can this clip go out as a story?" |
| **Offered by** | [`facebook-agent`](provider-list.md#facebook-agent), [`facebook-browser`](provider-list.md#facebook-browser), [`facebook-token`](provider-list.md#facebook-token) |
| **Before 0.12** | `post-story` |

### find-post

Looks whether a post is up, and saves its link. It never posts anything. A post that ChurchKit knows as something else, like the livestream or a clip, isn't this one.

| | |
| --- | --- |
| **Works on** | Any kind of record that has these fields |
| **Uses, if it's there** | `record.title`, `record.posts.{of}.title`, `record.posts.{of}.words`, `record.posts.{of}.id_there`, `sermon.date`, `sermon.media` |
| **Makes if it can** | `record.posts.{of}.link`, `record.posts.{of}.id_there`, `record.posts.{of}.went_out` |
| **Adds a line to** | `sermon.media` |
| **Made again if one of these changes** | Never by itself |
| **Offered by** | [`facebook-agent`](provider-list.md#facebook-agent), [`facebook-browser`](provider-list.md#facebook-browser), [`facebook-token`](provider-list.md#facebook-token), [`podcast-feed`](provider-list.md#podcast-feed), [`spotify-browser`](provider-list.md#spotify-browser), [`youtube-agent`](provider-list.md#youtube-agent), [`youtube-browser`](provider-list.md#youtube-browser), [`youtube-public`](provider-list.md#youtube-public) |
| **Before 0.12** | `find-post` |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `of` | Whose post to look for: the tool that would have posted it, like `main-channel.post-video`. | The id of a configured provider, a dot and one of its tools, like `whisper.transcribe` | It has to be given |

| It hands back | What that is |
| --- | --- |
| `there` | `true` if it's there, `false` if it isn't, and empty if nobody could look, or not far enough back. |
| `several` | If more than one fits: each one's address, so that a person can say which one it is. |
| `seen_by` | Who can see it. A draft is `only-the-church`. Empty if that can't be told. |

### read-post

Reads what a post says right now.

| | |
| --- | --- |
| **Works on** | Any kind of record that has these fields |
| **Needs** | `record.posts.{of}.id_there` |
| **Done again if one of these changes** | Never by itself |
| **Offered by** | [`facebook-browser`](provider-list.md#facebook-browser), [`podcast-feed`](provider-list.md#podcast-feed), [`spotify-browser`](provider-list.md#spotify-browser), [`youtube-agent`](provider-list.md#youtube-agent), [`youtube-browser`](provider-list.md#youtube-browser), [`youtube-public`](provider-list.md#youtube-public) |
| **Before 0.12** | New |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `of` | Whose post: the tool that posted it. | The id of a configured provider, a dot and one of its tools, like `whisper.transcribe` | It has to be given |

| It hands back | What that is |
| --- | --- |
| `title` | Its title. |
| `words` | Its words. |
| `seen_by` | Who can see it. Empty if that can't be told. |

### change-post

Changes the title, words, picture or subtitles of a post that's up, or who can see it. It's used when a person picked that, or when a flow has it as a step, like subtitles for a video that's up already. If it changes who can see it, that's kept with the post, under `seen_by`.

| | |
| --- | --- |
| **Works on** | Any kind of record that has these fields |
| **Needs** | `record.posts.{of}.id_there` |
| **Uses, if it's there** | `record.posts.{of}.title`, `record.posts.{of}.words`, `sermon.title_card`, `sermon.subtitles`, `clip.cover` |
| **Done again if one of these changes** | Never by itself |
| **If it's late** | `send`: Send it when the provider is back. If its words are about a day that has passed, it's held, and someone is asked |
| **If it's there already** | `replace`: Put the new one in its place |
| **To look whether it's there** | [`read-post`](#read-post) |
| **What people are asked** | "Can this change go out?" |
| **Offered by** | [`facebook-browser`](provider-list.md#facebook-browser), [`youtube-browser`](provider-list.md#youtube-browser) |
| **Before 0.12** | New |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `of` | Whose post: the tool that posted it. | The id of a configured provider, a dot and one of its tools, like `whisper.transcribe` | It has to be given |
| `change` | What to change. The rest stays. | A list. Each one: one of `title`, `words`, `picture`, `subtitles`, `seen_by` | It has to be given |
| `title` | The new title. It's kept with the entry in the outbox, and it's in the record once the change is up. Without it, the post gets the title that the record has. | Text, up to 300 characters | Nothing |
| `words` | The same for the words. | Text, up to 20,000 characters | Nothing |
| `seen_by` | Who can see it from now on, if that's what changes. | One of `everyone`, `people-with-the-link`, `only-the-church` | Nothing |

### hide-post

Hides a post, or takes it down. One of `of` and `copy` says which one. Who can see it from then on is kept under `seen_by`, with the post, or with that copy in `sermon.media`. If it's deleted, its link is taken off the record, or its copy off `sermon.media`, and the log keeps it. For a post, that's [a no that stays](approvals.md#where-a-no-is-kept): nothing posts it again.

| | |
| --- | --- |
| **Works on** | Any kind of record that has these fields |
| **Uses, if it's there** | `sermon.media`, `record.posts.{of}.id_there` |
| **Adds a line to** | `sermon.media` |
| **Done again if one of these changes** | Never by itself |
| **If it's late** | `send`: Send it when the provider is back. If its words are about a day that has passed, it's held, and someone is asked |
| **If it's there already** | `once`: Never send it twice |
| **To look whether it's there** | [`read-post`](#read-post) |
| **What people are asked** | "Can this be hidden?" |
| **Offered by** | [`facebook-browser`](provider-list.md#facebook-browser), [`youtube-browser`](provider-list.md#youtube-browser) |
| **Before 0.12** | `hide-stream` |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `of` | Whose post: the tool that posted it. | The id of a configured provider, a dot and one of its tools, like `whisper.transcribe` | Nothing |
| `copy` | For a livestream, or anything else that ChurchKit didn't post: which one, by its id in `sermon.media`. That's the id of the provider that brought it in, like `youtube-public`. | Text | Nothing |
| `action` | `unlist`: people with the link can still open it. `private`: only the church can. `delete`: it's gone for good. An admin can ask for that, and the agent asks once more before it does it. | One of `unlist`, `private`, `delete` | `unlist` |
| `last_one` | Whether it may hide the last place where the sermon can be played. | `true` or `false` | `false` |

## The website

> **In development.** This isn't the core. It's gone over when its turn comes, and until then, it says what this is for. It comes from how it is today, and what a decision has changed is in it already.

### make-website

Makes the church's sermon website from everything that may be on it. Of a recording of a whole service, it shows only the sermon. It changes nothing online.

| | |
| --- | --- |
| **Works on** | `church` |
| **Makes** | `record.sermon_website` |
| **Also reads** | every sermon, the church's list of topics, the church's look, the church's settings, like its name and its time zone |
| **Made again if one of these changes** | every sermon, the church's list of topics, the church's look, the church's settings, like its name and its time zone, whatever its settings name |
| **What people are asked** | "Is the website okay?" The skill for writing flows asks who should approve it |
| **Offered by** | [`churchkit`](provider-list.md#churchkit) |
| **Before 0.12** | `make-website` |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `title` | The website's name. | Text, up to 120 characters | It has to be given |
| `url` | Its full address, like `https://sermons.example.org`. | An address that starts with `https://` | It has to be given |
| `inside` | If the sermon pages are part of the church's main website: where they are there. ChurchKit then makes them without a frame too. | An address that starts with `https://` | Nothing |
| `moved` | Whether each page at `url` sends people to the one at `inside`. | `true` or `false` | `false` |
| `looked` | If ChurchKit can't open the main website: the address in `inside`, once a person has seen the pages there. | An address that starts with `https://` | Nothing |
| `readable` | Whether to show a sermon that can be read, but not played yet. | `true` or `false` | `true` |
| `player` | Which player comes first if a sermon has both. | One of `audio`, `video` | `audio` |
| `switch` | Whether people can switch between the two. | `true` or `false` | `true` |
| `listen_label` | Where people can follow the sermons, like "Spotify". Without it, nothing is said about it. | Text, up to 60 characters | Nothing |
| `listen_url` | The address for `listen_label`. | An address that starts with `https://` | Nothing |
| `credit` | Whether the bottom of the page says what made it. | `true` or `false` | `true` |
| `bible` | Which Bible is shown, and which ones are used to notice Scripture that's read aloud. Without it, the church's `bible` is shown if ChurchKit has it. Otherwise, the agent asks. | [Fields of its own](made-files.md#the-bible-on-the-website) | Nothing |
| `blocks` | Sections of the church's own on each sermon's page. | A list. [Each line has fields of its own](made-files.md#a-section-on-each-sermons-page) | Nothing |
| `quick` | Make it without the search, for a quick look on this computer. Such a website is never published. | `true` or `false` | `false` |

### publish-website

Makes the website if something on it changed, and puts it online in place of the old one. In a sermon's flow, this is the step that shows the sermon. In a flow for the church as a whole, no sermon is named, so it needs no title and no date. If the flow has a step that makes the website, it puts that one online. If something that it shows is corrected later, it goes out again by itself, also after the flow is finished. A change to the church's look isn't put online by itself.

| | |
| --- | --- |
| **Works on** | `sermon`, `church` |
| **Needs** | `sermon.title`, `sermon.date` |
| **Uses, if it's there** | `sermon.summary`, `sermon.topics`, `sermon.sections`, `sermon.transcript`, `sermon.media`, `sermon.title_card`, `sermon.speaker`, `sermon.passage`, `sermon.topical`, `sermon.description`, `sermon.note`, `church.sermon_website` |
| **Makes** | `sermon.public`, `sermon.page` |
| **Changes** | `church.sermon_website` |
| **Made again if one of these changes** | `sermon.title`, `sermon.date`, `sermon.summary`, `sermon.topics`, `sermon.sections`, `sermon.transcript`, `sermon.media`, `sermon.title_card`, `sermon.speaker`, `sermon.passage`, `sermon.topical`, `sermon.description`, `sermon.note`, `sermon.public`, the church's list of topics, the church's settings, like its name and its time zone, whatever its settings name |
| **If it's late** | `newest`: Send only the newest version of the same thing, like of one bulletin that was corrected, and close that thing's older versions with it. Another week's file is another thing, and is never closed by it |
| **If it's there already** | `replace`: Put the new one in its place |
| **What people are asked** | "Can this go on the website?" |
| **Offered by** | [`folder`](provider-list.md#folder), [`github-pages-action`](provider-list.md#github-pages-action), [`github-pages-token`](provider-list.md#github-pages-token), [`github-pages`](provider-list.md#github-pages) |
| **Before 0.12** | `send`, `make-website` |

**What always holds for whoever does it:**

- A sermon is on the website [once its own entry has gone out, and not before](website.md#which-sermons-are-on-it). That's when `sermon.public` is set.

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `fewer` | Whether to publish even if the new website has far fewer sermons than the one that's up. It's for one time, when that's on purpose. | `true` or `false` | `false` |

### rebuild-website

Tells the program that makes the church's main website to run again, so that new and corrected sermon pages show up there. It's there when the main website serves the same `made.json`.

| | |
| --- | --- |
| **Works on** | `sermon`, `church` |
| **Needs** | `sermon.page`, `church.sermon_website` |
| **Done again if one of these changes** | `church.sermon_website` |
| **If it's late** | `newest`: Send only the newest version of the same thing, like of one bulletin that was corrected, and close that thing's older versions with it. Another week's file is another thing, and is never closed by it |
| **If it's there already** | `replace`: Put the new one in its place |
| **Offered by** | [`church-website-hook`](provider-list.md#church-website-hook), [`church-website-key`](provider-list.md#church-website-key) |
| **Before 0.12** | New |

## Files and messages

### put-file

Puts something that ChurchKit made where people need it, like a bulletin in a shared folder. The file's name [begins with the date and says what it's of](outbox.md#what-a-file-is-called), like `2026-03-08-bulletin.pdf`. If what it put there is corrected later, the new version takes its place by itself. If it's late, only the newest version of that one file is sent. Another week's file is sent too.

| | |
| --- | --- |
| **Works on** | Any kind of record that has these fields |
| **Needs** | `{what}` |
| **Done again if one of these changes** | `{what}` |
| **If it's late** | `newest`: Send only the newest version of the same thing, like of one bulletin that was corrected, and close that thing's older versions with it. Another week's file is another thing, and is never closed by it |
| **If it's there already** | `replace`: Put the new one in its place |
| **To look whether it's there** | [`list-files`](#list-files) |
| **What people are asked** | "Can this file go out?" |
| **Offered by** | [`drive-agent`](provider-list.md#drive-agent), [`drive-browser`](provider-list.md#drive-browser), [`folder`](provider-list.md#folder) |
| **Before 0.12** | `send` |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `what` | Which file, by its field, like `service.bulletin`. | The kind of record, a dot and the field, like `sermon.passage` | It has to be given |

| It hands back | What that is |
| --- | --- |
| `name` | The file's name there. |

### list-files

Says which files are in one of the folders that this provider is set up for.

| | |
| --- | --- |
| **Offered by** | [`drive-agent`](provider-list.md#drive-agent), [`drive-browser`](provider-list.md#drive-browser), [`drive-script`](provider-list.md#drive-script), [`folder`](provider-list.md#folder) |
| **Before 0.12** | New |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `folder` | Which folder: for new recordings, for finished ones, or for what ChurchKit made. | One of `new`, `finished`, `made` | `new` |

| It hands back | What that is |
| --- | --- |
| `files` | Each file, with its name, its id there, how big it is, and when it was last changed. |

### get-file

Copies one file to this computer.

| | |
| --- | --- |
| **Offered by** | [`drive-agent`](provider-list.md#drive-agent), [`drive-browser`](provider-list.md#drive-browser), [`drive-script`](provider-list.md#drive-script), [`folder`](provider-list.md#folder) |
| **Before 0.12** | New |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `id_there` | The file's id, from `list-files`. | Text | It has to be given |

| It hands back | What that is |
| --- | --- |
| `file` | The path of the copy on this computer. |

### notify

Tells people something, like that a sermon is online. Nobody has to answer. Each person gets a message of their own, in the way that they're reached. The step is done when every message is sent.

| | |
| --- | --- |
| **Works on** | Any kind of record that has these fields |
| **Needs** | `{files}` |
| **Done again if one of these changes** | Never by itself |
| **If it's late** | `send`: Send it when the provider is back. If its words are about a day that has passed, it's held, and someone is asked |
| **If it's there already** | `once`: Never send it twice |
| **What people are asked** | "Can this message go out?" |
| **Offered by** | [`churchkit`](provider-list.md#churchkit) |
| **Before 0.12** | `remind` |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `to` | Who hears it. | A list like `[role.elder]` or `[role.elder, person.ada-vale]` | It has to be given |
| `words` | What it says. `{name}`, `{service}`, `{day}` and `{time}` are filled in, and so is any field of the record, like `{sermon.title}`. Each field that it names, like the link of a video, also has to be under `requires` on the step, and the step waits for it there. `{sermon.page}` is filled in as the whole address of the sermon's page on the website, and the step requires `step.website` for it. If one is missing, ChurchKit refuses the flow before it runs, and says which one. If a field can't come because a provider is down, they hear now that it's late, and get this message when it's there. It waits in the outbox for that, also if what the step requires is a step. | Text, up to 20,000 characters | It has to be given |
| `subject` | The subject, for a mailbox. Where there's none, like in a chat, it's left out. Without it, a mailbox gets the first words. | Text, up to 200 characters | Nothing |
| `files` | Files that go with it. The message waits for each field that's named. | A list. Each one: a field like `service.bulletin`, or a path in the church's folder | Nothing |

### send-message

Carries one message to one person: a question, or something that they should hear. No flow uses it. ChurchKit does, for `notify`, for `ask`, and for every `approval`. If it takes the agent's own connection, the agent gets [a message to send](approvals.md#how-a-message-goes-out), and not an agent task.

| | |
| --- | --- |
| **If it's late** | `send`: Send it when the provider is back. If its words are about a day that has passed, it's held, and someone is asked |
| **If it's there already** | `once`: Never send it twice |
| **Offered by** | [`chat`](provider-list.md#chat), [`gmail`](provider-list.md#gmail), [`mail-server`](provider-list.md#mail-server), [`muse-mail`](provider-list.md#muse-mail), [`muse-network`](provider-list.md#muse-network) |
| **Before 0.12** | `send` |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `to` | Who gets it. | `person.` and their id, like `person.john-carter` | It has to be given |
| `words` | What it has to say. The agent can put it in its own words, as long as everything to approve is in it. What a preacher, a hymn or a person said stays exact. | Text, up to 20,000 characters | It has to be given |
| `subject` | The subject, for a mailbox. | Text, up to 200 characters | Nothing |
| `files` | The paths of files that go with it. | A list. Each one: text | Nothing |

| It hands back | What that is |
| --- | --- |
| `message_id` | The id that the message has there, if there is one, so that a reply to it can be found. |

### ask

Asks someone for something, like the title or the recording, and saves it with the record. It's never a yes to something that goes out. For that, a step has an `approval` line.

| | |
| --- | --- |
| **Works on** | Any kind of record that has these fields |
| **Makes if it can** | `{for}` |
| **Made again if one of these changes** | Never by itself |
| **Offered by** | [`churchkit`](provider-list.md#churchkit) |
| **Before 0.12** | New |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `who` | Who is asked. | A list like `[role.elder]` or `[role.elder, person.ada-vale]` | It has to be given |
| `words` | The question. | Text, up to 20,000 characters | It has to be given |
| `for` | The fields that the answer fills in. What comes back is saved as given by that person. If a field is there already, nobody is asked for it. This has to be given. | Fields like `sermon.title` or `sermon.recording` | It has to be given |
| `choose_from` | If there's something to choose from: the choices. | A list. Each one: text | Nothing |

| It hands back | What that is |
| --- | --- |
| `answers` | Who answered, and exactly what they said. |

### ask-agent

Gives the agent instructions in the church's own words, and saves what comes back in the fields that are named. It's for something that takes judgment and that belongs on the record.

| | |
| --- | --- |
| **Works on** | Any kind of record that has these fields |
| **Needs** | `{from}` |
| **Makes** | `{for}` |
| **Made again if one of these changes** | `{from}` |
| **What people are asked** | "Is this okay?" |
| **Offered by** | [`churchkit`](provider-list.md#churchkit) |
| **Before 0.12** | New |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `instructions` | What the agent is asked to do, in the church's own words. | Text, up to 5,000 characters | It has to be given |
| `from` | The fields that it works from. They're sent along, and the step waits until they're there. | Fields like `sermon.transcript` | It has to be given |
| `for` | The fields that the answer fills in. Each one is checked against its schema. If it doesn't fit, it goes back to the agent. | Fields like `sermon.own.sign` | It has to be given |

### read-replies

Reads what came in since the last time, all at once: the replies to ChurchKit's own messages, and what people whom ChurchKit knows wrote without being asked. A file that came along is saved in `work/`. If a stranger sent a recording, it says only that one came. Everything else from an address that nobody knows is left where it is, and nothing of it is kept.

| | |
| --- | --- |
| **Offered by** | [`chat`](provider-list.md#chat), [`gmail`](provider-list.md#gmail), [`muse-mail`](provider-list.md#muse-mail), [`muse-network`](provider-list.md#muse-network) |
| **Before 0.12** | New |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `since` | From when on. Without it, since the last time. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` | Nothing |

| It hands back | What that is |
| --- | --- |
| `replies` | Each one: the address it came from, the words exactly as they are, when it came, its id, which message it answers, if that can be told, and the paths of the files that came along. |
| `strangers` | Each address that nobody knows and that a recording came from. An admin hears that. |

### list-people

Reads a list of people that the church keeps somewhere else, to look someone up. Nothing of it is kept.

| | |
| --- | --- |
| **Offered by** | [`churchkit`](provider-list.md#churchkit) |
| **Before 0.12** | New |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `words` | Part of a name. Without it, everyone. | Text, up to 200 characters | Nothing |

| It hands back | What that is |
| --- | --- |
| `people` | Each one: the name, and the roles and the email address if they're there. |

### post-report

Posts a report on GitHub, from the church's own account. It looks first whether this one is up already, by its code.

| | |
| --- | --- |
| **If it's late** | `send`: Send it when the provider is back. If its words are about a day that has passed, it's held, and someone is asked |
| **If it's there already** | `once`: Never send it twice |
| **To look whether it's there** | [`find-report`](#find-report) |
| **Offered by** | [`github-reports`](provider-list.md#github-reports) |
| **Before 0.12** | New |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `report` | Which report, by its code. | Four of the characters `0` to `9` and `a` to `f`, like `4f2a` | It has to be given |

| It hands back | What that is |
| --- | --- |
| `link` | Where it is. |

### find-report

Looks whether a report is up, by its code, or searches what others wrote.

| | |
| --- | --- |
| **Offered by** | [`github-reports`](provider-list.md#github-reports) |
| **Before 0.12** | New |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `report` | Which report, by its code. | Four of the characters `0` to `9` and `a` to `f`, like `4f2a` | Nothing |
| `words` | To look for what others wrote: the words to look for. | Text, up to 200 characters | Nothing |

| It hands back | What that is |
| --- | --- |
| `there` | `true` if it's up, `false` if it isn't, and empty if nobody could look. |
| `links` | Where it is, or what others wrote. |

### remove-report

Takes a report down that the church doesn't want up anymore: it's closed, and its words are taken out.

| | |
| --- | --- |
| **If it's late** | `send`: Send it when the provider is back. If its words are about a day that has passed, it's held, and someone is asked |
| **If it's there already** | `once`: Never send it twice |
| **To look whether it's there** | [`find-report`](#find-report) |
| **Offered by** | [`github-reports`](provider-list.md#github-reports) |
| **Before 0.12** | New |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `report` | Which report, by its code. | Four of the characters `0` to `9` and `a` to `f`, like `4f2a` | It has to be given |

## The church's work

### save-work

Saves what changed in the church's folder to its private repository.

| | |
| --- | --- |
| **Offered by** | [`github-agent`](provider-list.md#github-agent), [`github-token`](provider-list.md#github-token), [`github`](provider-list.md#github) |
| **Before 0.12** | `save` |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `note` | The note that's saved with it. ChurchKit writes one if it's left out. | Text, up to 200 characters | Nothing |

| It hands back | What that is |
| --- | --- |
| `saved` | The files that were saved. |

### get-work

Brings in what others saved, like someone who changed something on GitHub, or big work that was done elsewhere. What isn't saved here yet is kept.

| | |
| --- | --- |
| **Offered by** | [`github-agent`](provider-list.md#github-agent), [`github-token`](provider-list.md#github-token), [`github`](provider-list.md#github) |
| **Before 0.12** | New |

| It hands back | What that is |
| --- | --- |
| `came` | The files that changed here. |
| `clash` | Files that were changed in both places. Nothing is changed here until someone settles them. |

## What a helper can offer

### think

Does an agent task that takes only words. Whatever has to be read is sent along.

| | |
| --- | --- |
| **Offered by** | [`gemini`](provider-list.md#gemini) |
| **Before 0.12** | New |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `task` | The agent task. | Four of the characters `0` to `9` and `a` to `f`, like `4f2a` | It has to be given |

| It hands back | What that is |
| --- | --- |
| `answer` | The filled-in answer. |

### use-files

Does an agent task that takes files on this computer.

| | |
| --- | --- |
| **Offered by** | Nobody yet |
| **Before 0.12** | New |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `task` | The agent task. | Four of the characters `0` to `9` and `a` to `f`, like `4f2a` | It has to be given |

| It hands back | What that is |
| --- | --- |
| `answer` | The filled-in answer. |

### use-a-browser

Does an agent task that takes a website and a browser that's signed in there.

| | |
| --- | --- |
| **Offered by** | Nobody yet |
| **Before 0.12** | New |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `task` | The agent task. | Four of the characters `0` to `9` and `a` to `f`, like `4f2a` | It has to be given |

| It hands back | What that is |
| --- | --- |
| `answer` | The filled-in answer. |

### use-a-connection

Does an agent task that takes a connection of the agent's own, like its mailbox. Whoever has that connection can offer this.

| | |
| --- | --- |
| **Offered by** | Nobody yet |
| **Before 0.12** | New |

| Setting | What it does | What you can write | If left out |
| --- | --- | --- | --- |
| `task` | The agent task. | Four of the characters `0` to `9` and `a` to `f`, like `4f2a` | It has to be given |

| It hands back | What that is |
| --- | --- |
| `answer` | The filled-in answer. |

## What became of the old tools

These have no tool in their place:

| Before 0.12 | Why |
| --- | --- |
| `take-in` | `folder.ingest-recording`, with the setting `file`. |
| `hand-over` | The same. A step that needs the recording goes on as soon as it's there. |
| `plan` | A sermon can begin with only a date. It's a record like any other, and needs no tool. |
| `service-from-a-person` | For now, it's only [an idea](services.md#ideas-for-later). What someone gives is saved with `churchkit record new service` and `churchkit record set`. |
| `service-from-saved-order` | For now, it's only [an idea](services.md#ideas-for-later). |
| `details-from-service` | For now, it's only [an idea](services.md#ideas-for-later). The flow says who gives the title. |
| `keep-what-was-sung` | For now, it's only [an idea](services.md#ideas-for-later). |
