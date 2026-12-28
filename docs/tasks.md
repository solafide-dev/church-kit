<!-- Written by `uv run kit reference` from contracts/. Do not edit this page: change the contracts and run that again. -->

# Pieces and tasks

Everything the kit knows about a sermon is a **piece**: its title, its transcript, its picture, where it is posted. So is everything it knows about an order of service. Each piece has one fixed shape. A **task** is one job done on one of them, and its **contract** says which pieces it needs before it can run, which it uses when they are there, and which it hands back. A **tool** does a task ([the tools](tools.md)), and a **flow** puts tools in order ([flows](flows.md)).

Three rules hold for every task:

- **It never guesses.** A piece it cannot find comes back empty, and the sermon waits for another tool or a person.
- **What it hands back is checked** against the piece's shape before it is saved. An answer that does not fit is refused, with the reason.
- **A person's word stands.** A piece a person gave is not replaced by a tool's, unless changing that piece is the task's whole purpose (a levelled recording).

This page is written from the files in `contracts/`. `uv run kit pieces` and `uv run kit tasks` print the same lists, with any pieces and tasks the church has made for itself: [make your own](custom.md).

## The pieces

A sermon and an order of service are two [types of data](data-types.md). Each has its own pieces, and some belong to both.

| Piece | Its name | Kept about | What it is | Where it is kept |
| --- | --- | --- | --- | --- |
| <a id="ai_content"></a>Altered or AI-made | `ai_content` | a sermon | True when the recording is AI-generated or altered: a voice, a face or a scene made or changed so that it seems real. A real sermon, recorded as it was preached, does not have it. Posting answers YouTube's question about altered or synthetic content from it. | In the sermon's record. |
| <a id="also_at"></a>Also at | `also_at` | a saved order and an order of service | Other times the same order is used that day, in 24-hour time. | In the sermon's record. |
| <a id="also_called"></a>Other names | `also_called` | a person | Other names the church uses for a person, so they're recognized as a sermon's speaker or in a list of who serves. | In the sermon's record. |
| <a id="apart"></a>Not the same song as | `apart` | a song | Songs that look like this one, but that a person has said are different, so nobody is asked again. | In the sermon's record. |
| <a id="arrangements"></a>Arrangements | `arrangements` | a song | The ways the church sings the song. If there are none, its parts are sung once each, in the order written. | In the sermon's record. |
| <a id="at_once"></a>Asked by all their ways at once | `at_once` | a person | Whether a person is asked by every one of their ways at the same time, and answers by whichever suits them. Without it, one way is tried after the other. | In the sermon's record. |
| <a id="authors"></a>Authors | `authors` | a song | Who wrote the song, and what each person did. `unknown` means the source names somebody but doesn't say what they did. | In the sermon's record. |
| <a id="bulletin"></a>Bulletin | `bulletin` | an order of service | The printed order of service, as a PDF ready to print. | On the working machine only, in `work/<sermon>/`. Never in the repository. |
| <a id="ccli"></a>CCLI number | `ccli` | a song | The song's own CCLI number. The church's licence number is a setting of what prints it. | In the sermon's record. |
| <a id="copies"></a>Copies | `copies` | a song | Where the song was read from, and its id there. Reading again finds the same song by it, and a tool that sends the song back knows which one it is. | In the sermon's record. |
| <a id="copyright"></a>Copyright | `copyright` | a song | The copyright line as its owner words it, or "Public domain". | In the sermon's record. |
| <a id="cover"></a>Cover | `cover` | a clip | The picture a clip is shown by before it plays: upright, 1080 by 1920, usually a moment of the clip itself. | On the working machine only, in `work/<sermon>/`. Never in the repository. |
| <a id="date"></a>Date | `date` | a sermon and an order of service | The day it was preached or held, in the church's time zone. | In the sermon's record. |
| <a id="description"></a>Description | `description` | a sermon | The church's own words about the sermon, as it was posted. | In the sermon's record. |
| <a id="filed"></a>Filed | `filed` | a sermon | When the original recording was moved into the folder for recordings that are done, in the church's storage. | In the work's file, `data/progress/`, while the work goes on. |
| <a id="files"></a>Files | `files` | a song | Files that go with the song where it came from, such as a chord chart or sheet music. The kit keeps their names, not the files. | In the sermon's record. |
| <a id="goes_out"></a>The day it goes out | `goes_out` | a clip and a sermon | The day on which it is put out in the places it goes to, by the church's clock, with an hour from which on where one is given. The steps that post it wait for it. Left out, they wait for nothing. | In the sermon's record. |
| <a id="goes_to"></a>Where it goes | `goes_to` | a clip and a sermon | The places it is put out in, by the names its flow's steps have for them. The steps that post it to another place are settled without doing anything. Left out, it goes wherever its flow takes it. | In the sermon's record. |
| <a id="heard"></a>What was heard | `heard` | a clip | What the transcriber hears in a clip's stretch when it is played by itself, pause by pause: each word with its times, the silences, and where it differs from the sermon's transcript. | On the working machine only, in `work/<sermon>/`. Never in the repository. |
| <a id="hymnals"></a>In hymnals | `hymnals` | a song | The hymnals the song is in, with its number in each. | In the sermon's record. |
| <a id="language"></a>Language | `language` | a song | The language the song is in, as its short code, such as "en". | In the sermon's record. |
| <a id="lines"></a>Lines | `lines` | a saved order and an order of service | The order of service: each line, in order. Only a line's label is required. What is not known is left out, never guessed. | In the sermon's record. |
| <a id="links"></a>Links | `links` | a song | Web addresses that go with the song, such as a recording to learn it from. | In the sermon's record. |
| <a id="loudness"></a>Loudness | `loudness` | a sermon | The measured loudness of the recording, in LUFS. | In the work's file, `data/progress/`, while the work goes on. |
| <a id="media"></a>Media | `media` | a sermon | Everywhere the recording exists: a livestream, an episode, the original in a folder. Each says how long the whole file is and where the sermon is in it. | In the sermon's record. |
| <a id="misheard"></a>What could be misheard | `misheard` | a clip | What somebody who did not hear the sermon could take from this stretch that the preacher did not mean, one line each. The person who says yes needs it most. | In the sermon's record. |
| <a id="name"></a>Name | `name` | a person and a saved order and an order of service | What a service is called, as the church words it: "Morning worship", "Christmas Eve hymn sing". | In the sermon's record. |
| <a id="notes"></a>Notes | `notes` | a clip and a saved order and an order of service and a song | Notes on the service for those who prepare it. Never printed or shown. | In the sermon's record. |
| <a id="openlp"></a>File for OpenLP | `openlp` | a song | The song as a file in OpenLyrics, which OpenLP takes in. | On the working machine only, in `work/<sermon>/`. Never in the repository. |
| <a id="other_titles"></a>Other titles | `other_titles` | a song | Other names the song goes by. | In the sermon's record. |
| <a id="owner"></a>The owner | `owner` | a person | Whether this is the person the agent works for: whoever writes in the agent's own chat. One person has it, or, where the church has one admin alone, it is that admin without saying so. | In the sermon's record. |
| <a id="parts"></a>Parts | `parts` | a song | The words of the song, in parts, each written once. An arrangement says which are sung and in what order. | In the sermon's record. |
| <a id="passage"></a>Passage | `passage` | a sermon | The Scripture passage the sermon is preached from. | In the sermon's record. |
| <a id="passage_words"></a>Words of the passages | `passage_words` | an order of service | The words of the service's Scripture passages, by the passage as its line has it. They stand beside the lines, which stay as the church wrote them. | In the sermon's record. |
| <a id="performers"></a>Performers | `performers` | a song | Who recorded or performs the song. That isn't always who wrote it. | In the sermon's record. |
| <a id="picture"></a>Picture | `picture` | a sermon | The sermon's picture: a slide or a thumbnail. | In a file of its own in `data/`, which the record points to. |
| <a id="place"></a>Place | `place` | a saved order and an order of service | Where the service is held, if it's worth mentioning. | In the sermon's record. |
| <a id="posts"></a>Posts | `posts` | a clip and a sermon | What was put out, and where: one entry for each post. Whether a sermon is posted to a place is read here, so that nothing is posted twice. | In the sermon's record. |
| <a id="preacher"></a>Where the preacher is | `preacher` | a clip | Who is preaching in each shot of a clip from video, as a point on that person: how far across the picture and how far down it, each from 0 to 1. The picture is cut upright around them. | In the sermon's record. |
| <a id="presentation"></a>Presentation | `presentation` | an order of service | The slides shown during the service, as a PowerPoint file. | On the working machine only, in `work/<sermon>/`. Never in the repository. |
| <a id="reach"></a>Ways to reach them | `reach` | a person | How to reach a person, with the way to try first listed first: a provider that can notify, and their name or address there. | In the sermon's record. |
| <a id="recording"></a>Recording | `recording` | a sermon | The audio or video file of the sermon that the runner holds. | On the working machine only, in `work/<sermon>/`. Never in the repository. |
| <a id="scripture"></a>Scripture | `scripture` | a song | The passages the song is drawn from, each as a reference. | In the sermon's record. |
| <a id="season"></a>Season | `season` | an order of service | The season or day of the church year, in the church's own words, such as "Second Sunday of Advent". | In the sermon's record. |
| <a id="sections"></a>Sections | `sections` | a sermon | Stretches of the sermon that teach on a topic, with their times. | In the sermon's record. |
| <a id="sermon"></a>Sermon | `sermon` | a clip | The sermon a clip is a piece of, by its id. | In the sermon's record. |
| <a id="sermon_bounds"></a>Where the sermon is | `sermon_bounds` | a sermon | Where the sermon starts and stops in the recording, in seconds of the transcript. `of` is written by the kit alone. | In the sermon's record. |
| <a id="serving"></a>Serving | `serving` | an order of service | Who serves at the service, by what they do. | In the sermon's record. |
| <a id="song_words"></a>Words of the songs | `song_words` | an order of service | The words of the service's songs and whose they are, by the song's title as its line has it (its label, when it has no title). They stand beside the lines, which stay as the church wrote them. | In the sermon's record. |
| <a id="songs"></a>Songs from the library | `songs` | an order of service | Which song of the church's library each song in the service is, by its title as its line has it (its label, when it has no title), how it is sung that day, and, once the day is past, what was really sung. They stand beside the lines, which stay as the church wrote them. | In the sermon's record. |
| <a id="sound"></a>Sound | `sound` | a clip | The sound of a clip: its stretch of the recording, evened to a usual loudness, as a WAV file of 48000 samples a second and two channels. It begins where the clip's timed words begin to count. | On the working machine only, in `work/<sermon>/`. Never in the repository. |
| <a id="speaker"></a>Speaker | `speaker` | a sermon | Who preached. | In the sermon's record. |
| <a id="stretch"></a>Stretch | `stretch` | a clip | Where a clip begins and ends, in seconds of its sermon's transcript: one stretch, never two joined. `said` is what the transcript has there, by which the kit notices that the sermon changed under the clip, and finds the words again when they have moved. | In the sermon's record. |
| <a id="subtitles"></a>Subtitles | `subtitles` | a sermon | A subtitle file made from the transcript. | On the working machine only, in `work/<sermon>/`. Never in the repository. |
| <a id="summary"></a>Summary | `summary` | a sermon | A short general write-up of what the sermon teaches, from the transcript only. | In the sermon's record. |
| <a id="theme"></a>Theme | `theme` | an order of service | What the service is about, in the church's own words. | In the sermon's record. |
| <a id="themes"></a>Themes | `themes` | a song | What the song is about. | In the sermon's record. |
| <a id="time"></a>Time | `time` | a saved order and an order of service | When the service begins, by the clock where the church is, as 24-hour time. | In the sermon's record. |
| <a id="timed_words"></a>Timed words | `timed_words` | a clip | The words of a clip as they are shown, each with when it begins and ends, in seconds from the clip's own beginning. They are in phrases, and each phrase in lines: a phrase is what is on the screen at one time, and a line is one line of it. | In the sermon's record. |
| <a id="title"></a>Title | `title` | a clip and a sermon and a song | The sermon's title, as the church words it. | In the sermon's record. |
| <a id="titles"></a>Titles | `titles` | a person | What a person is in the church, in the church's own words: "elder", "deacon", "admin". What someone does on a certain day is a role, and it's kept with that day. | In the sermon's record. |
| <a id="topical"></a>Topical | `topical` | a sermon | True when the sermon draws on several passages and is not preached from one. | In the sermon's record. |
| <a id="topics"></a>Topics | `topics` | a sermon | What the sermon as a whole is about, from the church's topic list. | In the sermon's record. |
| <a id="transcript"></a>Transcript | `transcript` | a sermon | What was said, as timed sentences. | In a file of its own in `data/`, which the record points to. |
| <a id="tune"></a>Tune | `tune` | a song | The tune the song is sung to. | In the sermon's record. |
| <a id="video"></a>Video | `video` | a clip and a sermon | A video made of the sermon for places that only take video: the sermon's picture over its audio. For a sermon recorded on video it is the recording itself. A clip's is upright, 1080 by 1920, with its words on it. | On the working machine only, in `work/<sermon>/`. Never in the repository. |
| <a id="why"></a>Why | `why` | a clip | Why this part was chosen, in a sentence or two, for the person who approves it. | In the sermon's record. |
| <a id="wording"></a>Wording | `wording` | a clip and a sermon | The title and words to post in each place, written from the transcript. | In the work's file, `data/progress/`, while the work goes on. |

The exact shape of each piece is in `contracts/pieces/<name>.json`, and [the data format](data-format.md) shows a whole record.

## The tasks

### Add the words of the passages

`add-the-words-of-passages`. Fill in the text of each Scripture reading in the order of service, from a free translation.

- **Works on:** one order of service at a time.
- **Needs:** [lines](#lines).
- **Gives when it is there to be found:** [words of the passages](#passage_words).
- **Done again when these change:** [lines](#lines).
- **Tools that do it:** [words-for-service](tools.md#words-for-service).

### Add the words of the songs

`add-the-words-of-songs`. Find the lyrics for each song in the order of service, wherever the church keeps them.

- **Works on:** one order of service at a time.
- **Needs:** [date](#date), [name](#name), [lines](#lines).
- **Uses when the sermon has them:** [time](#time).
- **Gives when it is there to be found:** [words of the songs](#song_words).
- **Done again when these change:** [lines](#lines).
- **Tools that do it:** [songs-from-planner](tools.md#songs-from-planner).

### Cut a clip from video

`cut-a-clip`. Make a vertical clip from the sermon's video, cropped to the preacher, with captions.

- **Works on:** one clip at a time.
- **Needs:** [sermon](#sermon), [title](#title), [stretch](#stretch), [timed words](#timed_words), [sound](#sound), [where the preacher is](#preacher).
- **Gives:** [video](#video).
- **Gives when it is there to be found:** [cover](#cover).
- **Done again when these change:** [sermon](#sermon), [title](#title), [stretch](#stretch), [timed words](#timed_words), [sound](#sound), [where the preacher is](#preacher).
- **Tools that do it:** [clip-from-video](tools.md#clip-from-video).

### Cut the recording

`cut-the-recording`. Trim the recording to the sermon, and adjust every time that was based on the longer recording: in the transcript, in the sections, and for each place that still has the longer one.

- **Works on:** one sermon at a time.
- **Needs:** [recording](#recording), [where the sermon is](#sermon_bounds).
- **Uses when the sermon has them:** [transcript](#transcript), [sections](#sections).
- **Changes:** [recording](#recording), [transcript](#transcript), [where the sermon is](#sermon_bounds), [sections](#sections).
- **Done again when these change:** [recording](#recording) (another one, not the same one levelled or cut).
- **Tools that do it:** [cut-recording](tools.md#cut-recording).

### Fetch the recording

`fetch-the-recording`. Download the sermon from where it's posted, so other steps can use the file.

- **Works on:** one sermon at a time.
- **Needs:** [media](#media).
- **Gives:** [recording](#recording).
- **Tools that do it:** [fetch-recording](tools.md#fetch-recording).

### File the recording

`file-the-recording`. Move the original recording from the folder it arrived in to the folder for finished recordings. It's moved, never copied or deleted.

- **Works on:** one sermon at a time.
- **Needs:** [recording](#recording).
- **Uses when the sermon has them:** [title](#title), [posts](#posts), [media](#media).
- **Gives:** [filed](#filed).
- **Tools that do it:** [file-in-storage](tools.md#file-in-storage).

### Find a posting

`find-a-posting`. Look in one place for this sermon's post, whether a person or an earlier try put it there, and save its link. Don't post anything.

- **Works on:** one sermon at a time.
- **Needs:** [title](#title).
- **Uses when the sermon has them:** [wording](#wording), [date](#date), [posts](#posts).
- **Gives:** [posts](#posts).
- **The kit writes down with it:** [media](#media).
- **Tools that do it:** [find-post](tools.md#find-post).

### Find clips

`find-clips`. Read a sermon's whole transcript and start a clip for each part that stands on its own: where it is, why it's good, and what someone who didn't hear the sermon might take the wrong way.

- **Works on:** it begins sermons: each thing it finds gets a record.
- **Gives:** [sermon](#sermon), [title](#title), [stretch](#stretch).
- **Gives when it is there to be found:** [why](#why), [what could be misheard](#misheard).
- **Tools that do it:** [find-clips](tools.md#find-clips).

### Find the songs of a service in the library

`find-the-songs`. Match each song in the order of service to a song in the church's library.

- **Works on:** one order of service at a time.
- **Needs:** [date](#date), [name](#name), [lines](#lines).
- **Uses when the sermon has them:** [songs from the library](#songs).
- **Gives when it is there to be found:** [songs from the library](#songs).
- **Done again when these change:** [lines](#lines).
- **Tools that do it:** [songs-from-library](tools.md#songs-from-library).

### Grab a frame

`grab-a-frame`. Save one frame of a video as a picture.

- **Works on:** one sermon at a time.
- **Needs:** [recording](#recording).
- **Gives:** [picture](#picture).
- **Done again when these change:** [recording](#recording) (another one, not the same one levelled or cut).
- **Tools that do it:** [grab-frame](tools.md#grab-frame).

### Import an archive

`import-an-archive`. Start a sermon for each recording in a folder of old recordings.

- **Works on:** it begins sermons: each thing it finds gets a record.
- **Gives:** [recording](#recording), [date](#date), [title](#title).
- **Gives when it is there to be found:** [speaker](#speaker), [passage](#passage).
- **Tools that do it:** [import-archive](tools.md#import-archive).

### Import what is already posted

`import-posted-sermons`. Start a sermon for each one the church has already posted somewhere.

- **Works on:** it begins sermons: each thing it finds gets a record.
- **Gives:** [title](#title), [date](#date), [media](#media), [posts](#posts).
- **Gives when it is there to be found:** [speaker](#speaker), [passage](#passage), [description](#description), [picture](#picture).
- **Tools that do it:** [import-podcast](tools.md#import-podcast), [import-youtube](tools.md#import-youtube).

### Keep what was sung

`keep-what-was-sung`. After the service, save what was sung: each song, the order of its verses, and its key.

- **Works on:** one order of service at a time.
- **Needs:** [date](#date), [lines](#lines).
- **Uses when the sermon has them:** [songs from the library](#songs).
- **Changes:** [songs from the library](#songs).
- **Tools that do it:** [keep-what-was-sung](tools.md#keep-what-was-sung).

### Level the audio

`level-the-audio`. Bring the recording to a set volume, and report what was measured.

- **Works on:** one sermon at a time.
- **Needs:** [recording](#recording).
- **Gives:** [loudness](#loudness).
- **Changes:** [recording](#recording).
- **Done again when these change:** [recording](#recording) (another one, not the same one levelled or cut).
- **Tools that do it:** [level-audio](tools.md#level-audio).

### Make a bulletin

`make-a-bulletin`. Make the printed bulletin from the order of service.

- **Works on:** one order of service at a time.
- **Needs:** [date](#date), [name](#name), [lines](#lines).
- **Uses when the sermon has them:** [time](#time), [also at](#also_at), [place](#place), [season](#season), [theme](#theme), [serving](#serving), [words of the passages](#passage_words), [songs from the library](#songs), [words of the songs](#song_words).
- **Gives:** [bulletin](#bulletin).
- **Done again when these change:** [date](#date), [name](#name), [time](#time), [also at](#also_at), [place](#place), [season](#season), [theme](#theme), [serving](#serving), [lines](#lines), [words of the passages](#passage_words), [songs from the library](#songs), [words of the songs](#song_words).
- **Tools that do it:** [make-bulletin](tools.md#make-bulletin).

### Make a clip from sound

`make-a-clip`. Make a vertical clip from audio, with graphics that move with the preacher's voice, captions, and the church's look.

- **Works on:** one clip at a time.
- **Needs:** [sermon](#sermon), [title](#title), [stretch](#stretch), [timed words](#timed_words), [sound](#sound).
- **Gives:** [video](#video).
- **Gives when it is there to be found:** [cover](#cover).
- **Done again when these change:** [sermon](#sermon), [title](#title), [stretch](#stretch), [timed words](#timed_words), [sound](#sound).
- **Tools that do it:** [make-clip](tools.md#make-clip).

### Make a presentation

`make-a-presentation`. Make the slides for the service.

- **Works on:** one order of service at a time.
- **Needs:** [date](#date), [name](#name), [lines](#lines).
- **Uses when the sermon has them:** [time](#time), [also at](#also_at), [season](#season), [theme](#theme), [words of the passages](#passage_words), [songs from the library](#songs), [words of the songs](#song_words).
- **Gives:** [presentation](#presentation).
- **Done again when these change:** [date](#date), [name](#name), [time](#time), [also at](#also_at), [season](#season), [theme](#theme), [lines](#lines), [words of the passages](#passage_words), [songs from the library](#songs), [words of the songs](#song_words).
- **Tools that do it:** [make-presentation](tools.md#make-presentation).

### Make a slide

`make-a-slide`. Make the sermon's artwork from its details.

- **Works on:** one sermon at a time.
- **Needs:** [title](#title).
- **Uses when the sermon has them:** [passage](#passage), [speaker](#speaker), [date](#date).
- **Gives:** [picture](#picture).
- **Done again when these change:** [title](#title), [passage](#passage), [speaker](#speaker), [date](#date).
- **Tools that do it:** [make-card](tools.md#make-card).

### Make a video

`make-a-video`. Make a video from the sermon's audio and its artwork, for places that only accept video.

- **Works on:** one sermon at a time.
- **Needs:** [recording](#recording), [picture](#picture).
- **Gives:** [video](#video).
- **Done again when these change:** [recording](#recording), [picture](#picture).
- **Tools that do it:** [make-video](tools.md#make-video).

### Make a song file for OpenLP

`make-an-openlp-file`. Make a file of a song that OpenLP, or another program that reads OpenLyrics, can import.

- **Works on:** one song at a time.
- **Needs:** [title](#title).
- **Uses when the sermon has them:** [other titles](#other_titles), [authors](#authors), [copyright](#copyright), [ccli number](#ccli), [in hymnals](#hymnals), [themes](#themes), [language](#language), [parts](#parts), [arrangements](#arrangements), [notes](#notes).
- **Gives:** [file for openlp](#openlp).
- **Done again when these change:** [title](#title), [other titles](#other_titles), [authors](#authors), [copyright](#copyright), [ccli number](#ccli), [in hymnals](#hymnals), [themes](#themes), [language](#language), [parts](#parts), [arrangements](#arrangements), [notes](#notes).
- **Tools that do it:** [make-openlp](tools.md#make-openlp).

### Make subtitles

`make-subtitles`. Make a caption file from the transcript.

- **Works on:** one sermon at a time.
- **Needs:** [transcript](#transcript).
- **Gives:** [subtitles](#subtitles).
- **Done again when these change:** [transcript](#transcript).
- **Tools that do it:** [make-subtitles](tools.md#make-subtitles).

### Make the website

`make-the-website`. Build the church's sermon website from its data. It doesn't change the data.

- **Works on:** every sermon it is run for, at once.
- **Tools that do it:** [make-website](tools.md#make-website).

### Plan a sermon

`plan-a-sermon`. Start a sermon before it's preached, from the date and whatever else is known. The artwork and the posts can then be ready before the service.

- **Works on:** it begins sermons: each thing it finds gets a record.
- **Gives:** [date](#date).
- **Gives when it is there to be found:** [title](#title), [speaker](#speaker), [passage](#passage).
- **Tools that do it:** [plan](tools.md#plan).

### Take an order of service

`plan-a-service`. Take in an order of service, from a person or from the church's planning software. This starts its record, or updates it.

- **Works on:** it begins sermons: each thing it finds gets a record.
- **Gives:** [date](#date), [name](#name), [lines](#lines).
- **Gives when it is there to be found:** [time](#time), [also at](#also_at), [place](#place), [season](#season), [theme](#theme), [serving](#serving), [notes](#notes).
- **Tools that do it:** [service-from-a-person](tools.md#service-from-a-person), [service-from-planner](tools.md#service-from-planner), [service-from-saved-order](tools.md#service-from-saved-order).

### Point out the preacher

`point-out-the-preacher`. Look at one picture of each shot in a clip's video, and say which person is preaching.

- **Works on:** one clip at a time.
- **Needs:** [sermon](#sermon), [stretch](#stretch).
- **Gives:** [where the preacher is](#preacher).
- **Done again when these change:** [stretch](#stretch).
- **Tools that do it:** [who-is-preaching](tools.md#who-is-preaching).

### Post a clip

`post-a-clip`. Post a clip in one place with its title and caption, and save the link.

- **Works on:** one clip at a time.
- **Needs:** [sermon](#sermon), [title](#title), [stretch](#stretch), [video](#video), [wording](#wording).
- **Uses when the sermon has them:** [cover](#cover).
- **Gives:** [posts](#posts).
- **When these change,** the kit says the post is out of date, and does not post again: [title](#title), [wording](#wording), [video](#video).
- **Tools that do it:** [post-clip](tools.md#post-clip).

### Post a clip as a story

`post-a-story`. Post a clip as a story, which has no caption and disappears after a day, and save that it was posted.

- **Works on:** one clip at a time.
- **Needs:** [sermon](#sermon), [title](#title), [stretch](#stretch), [video](#video).
- **Gives:** [posts](#posts).
- **When these change,** the kit says the post is out of date, and does not post again: [video](#video).
- **Tools that do it:** [post-story](tools.md#post-story).

### Post to a place

`post-to-a-place`. Post the sermon in one place with its title and description, and save the link.

- **Works on:** one sermon at a time.
- **Needs:** [recording](#recording), [wording](#wording).
- **Uses when the sermon has them:** [video](#video), [picture](#picture), [subtitles](#subtitles), [title](#title), [date](#date), [altered or ai-made](#ai_content).
- **Gives:** [posts](#posts).
- **The kit writes down with it:** [media](#media).
- **When these change,** the kit says the post is out of date, and does not post again: [title](#title), [wording](#wording), [picture](#picture), [recording](#recording) (another one, not the same one levelled or cut).
- **Tools that do it:** [post](tools.md#post).

### Put the words in lines

`put-the-words-in-lines`. Compare what was heard with the transcript, decide which words were said, and split them into short lines for the screen.

- **Works on:** one clip at a time.
- **Needs:** [sermon](#sermon), [stretch](#stretch), [what was heard](#heard).
- **Uses when the sermon has them:** [title](#title), [sound](#sound).
- **Gives:** [timed words](#timed_words).
- **Done again when these change:** [stretch](#stretch), [what was heard](#heard).
- **Tools that do it:** [words-in-lines](tools.md#words-in-lines).

### Read details from a picture

`read-details-from-a-picture`. Read the title, speaker and passage from a picture. Anything it doesn't show is reported as not found.

- **Works on:** one sermon at a time.
- **Needs:** [picture](#picture).
- **Gives when it is there to be found:** [title](#title), [speaker](#speaker), [passage](#passage).
- **Done again when these change:** [recording](#recording) (another one, not the same one levelled or cut).
- **Tools that do it:** [read-picture](tools.md#read-picture).

### Read sermon details from the service

`read-details-from-the-service`. Get the sermon's title, passage and speaker from the Sermon line in that day's order of service.

- **Works on:** one sermon at a time.
- **Needs:** [date](#date).
- **Gives when it is there to be found:** [title](#title), [passage](#passage), [speaker](#speaker).
- **Done again when these change:** [date](#date).
- **Tools that do it:** [details-from-service](tools.md#details-from-service).

### Read the transcript

`read-the-transcript`. Read the transcript once and hand back a summary, topics, sections, the passage, a cleaned-up title, and where the sermon is in the recording. A step can ask for just some of these.

- **Works on:** one sermon at a time.
- **Needs:** [transcript](#transcript).
- **Uses when the sermon has them:** [title](#title), [speaker](#speaker), [passage](#passage), [picture](#picture).
- **Gives:** [summary](#summary).
- **Gives when it is there to be found:** [topics](#topics), [sections](#sections), [passage](#passage), [topical](#topical), [title](#title), [where the sermon is](#sermon_bounds).
- **Done again when these change:** [recording](#recording) (another one, not the same one levelled or cut).
- **Tools that do it:** [read-transcript](tools.md#read-transcript).

### Receive the recording

`receive-the-recording`. Add the recording to a sermon that was planned before it was preached.

- **Works on:** one sermon at a time.
- **Needs:** [date](#date).
- **Gives:** [recording](#recording).
- **Tools that do it:** [hand-over](tools.md#hand-over).

### Remind somebody

`remind-somebody`. Remind a person, or whoever has a role at the next service, of something.

- **Works on:** the church as a whole, on no record.
- **Tools that do it:** [remind](tools.md#remind).

### Retire a posting

`retire-a-posting`. Hide or take down an earlier post, such as a livestream that's been replaced by the sermon's own video.

- **Works on:** one sermon at a time.
- **Needs:** [media](#media).
- **Changes:** [media](#media).
- **Tools that do it:** [hide-stream](tools.md#hide-stream).

### Save the work

`save-the-work`. Save what has changed in the church's files to its own repository.

- **Works on:** every sermon it is run for, at once.
- **Uses when the sermon has them:** [title](#title).
- **Tools that do it:** [save](tools.md#save).

### Send what was made

`send-what-was-made`. Send something the kit made to where it's needed, such as the website to its host or a bulletin to a folder.

- **Works on:** every sermon it is run for, at once.
- **Uses when the sermon has them:** [title](#title).
- **Tools that do it:** [send](tools.md#send).

### Take in a recording

`take-in-a-recording`. Start a sermon from a new recording, which a person sends in or which arrives in the church's shared folder, along with any details that come with it.

- **Works on:** it begins sermons: each thing it finds gets a record.
- **Gives:** [recording](#recording).
- **Gives when it is there to be found:** [date](#date), [title](#title), [speaker](#speaker), [passage](#passage).
- **Tools that do it:** [take-from-storage](tools.md#take-from-storage), [take-in](tools.md#take-in).

### Take in songs

`take-in-songs`. Bring songs into the church's library from wherever the church keeps them. Songs that are already here are recognized, and only what's new comes in.

- **Works on:** it begins sermons: each thing it finds gets a record.
- **Gives:** [title](#title).
- **Gives when it is there to be found:** [other titles](#other_titles), [authors](#authors), [performers](#performers), [copyright](#copyright), [ccli number](#ccli), [in hymnals](#hymnals), [tune](#tune), [themes](#themes), [scripture](#scripture), [language](#language), [parts](#parts), [arrangements](#arrangements), [links](#links), [files](#files), [notes](#notes).
- **Tools that do it:** [library-from-openlp](tools.md#library-from-openlp), [library-from-planner](tools.md#library-from-planner).

### Time the words

`time-the-words`. Cut the clip's audio out of the sermon and listen to it again, phrase by phrase, to find when each word is spoken. The start and end are moved to a quiet spot next to the first and last words.

- **Works on:** one clip at a time.
- **Needs:** [sermon](#sermon), [stretch](#stretch).
- **Gives:** [sound](#sound), [what was heard](#heard).
- **Changes:** [stretch](#stretch).
- **Done again when these change:** [stretch](#stretch).
- **Tools that do it:** [time-words](tools.md#time-words).

### Transcribe

`transcribe`. Turn the recording into timed sentences.

- **Works on:** one sermon at a time.
- **Needs:** [recording](#recording).
- **Uses when the sermon has them:** [title](#title), [speaker](#speaker), [passage](#passage).
- **Gives:** [transcript](#transcript).
- **Done again when these change:** [recording](#recording) (another one, not the same one levelled or cut).
- **Tools that do it:** [transcribe](tools.md#transcribe).

### Write the posts of a clip

`write-the-clips-posts`. Write a title and caption for each place a clip will be posted, from what's said in it. Add nothing the preacher didn't say.

- **Works on:** one clip at a time.
- **Needs:** [sermon](#sermon), [title](#title), [stretch](#stretch), [timed words](#timed_words).
- **Uses when the sermon has them:** [why](#why), [what could be misheard](#misheard).
- **Gives:** [wording](#wording).
- **Done again when these change:** [sermon](#sermon), [title](#title), [timed words](#timed_words).
- **Tools that do it:** [write-clip-posts](tools.md#write-clip-posts).

### Write the posts

`write-the-posts`. Write a title and description for each place the sermon will be posted, from the transcript. Add nothing the preacher didn't say.

- **Works on:** one sermon at a time.
- **Needs:** [title](#title).
- **Uses when the sermon has them:** [summary](#summary), [transcript](#transcript), [speaker](#speaker), [passage](#passage), [sections](#sections).
- **Gives:** [wording](#wording).
- **Done again when these change:** [title](#title), [passage](#passage), [speaker](#speaker), [summary](#summary).
- **Tools that do it:** [write-posts](tools.md#write-posts).
