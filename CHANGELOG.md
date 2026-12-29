# Changelog

What changed in each version of ChurchKit (called Sermon Kit until 0.5), newest first, and what a church has to do
when updating. See `docs/updating.md` for how to update.

## 0.12.0: see your flows and your people, and look after your flows (December 2026)

### What a church has to do

1. **Update:** `uv run kit update`, one last time by its old name. Then `./churchkit flows write`: the new command gets whatever it needs by itself.
2. **Ask your agent, "Show me our flows."** You get one picture of all of them. If a flow looks left over, your agent asks you once: keep it, or put it away?
3. **If your agent doesn't have you written down yet,** it asks you once what to call you and how you like to be reached. You can say no.
4. **If you've told ChurchKit who's who, ask, "Show me who gets asked what."** You get two pictures.
5. **If a bulletin, slides or a video goes to a folder,** look at what opens it there. Each file now has its date and its service or sermon in its name (`2026-12-27-morning-worship-bulletin.pdf`). A shortcut, a printer or a slideshow that opens `bulletin.pdf` goes on showing the last one sent before this update: point it at the new file each week, and delete the old `bulletin.pdf` so that nobody prints it.
6. **See to the part below.** It ends with `churchkit version --read` and one save.

There is nothing to move, and none of the church's flows changes.

### For the church's agent

1. **Run `./churchkit skills link`,** and do what it says. The command is `churchkit` now, typed `./churchkit` where that is not found.
2. **Read `AGENTS.md` again.** It is new and short. The rest is in `docs/for-the-agent.md`, for when you need it.
3. **Whoever writes in your own chat is the owner,** and what they write there counts, however else they are asked. `churchkit people` says who that is. If it names nobody and there are several admins: ask one of them by a way of theirs, and then `churchkit people change WHO --owner`.
4. **A change that waits for a yes no longer stops anything.** Run `churchkit agree`: it says each in words, and takes a yes or a no to each. If something of yours waits there from before, ask about it now.
5. **Is nobody written down?** Ask the person you work with once what name to use and how to reach them, and make them the first admin. After a no, don't ask again.
6. **Run `churchkit map`, and look.** Where a step's words aren't what people at church would say, give it `says` (`docs/looking-after-flows.md`). Then send the church the picture and its words. If something "goes out without a yes", ask whether they want that. If it says "Still needed?", ask once: `churchkit flows keep NAME --by WHO`, or `away`.
7. **Send the admin `churchkit map people`,** where people are written down, and ask once about anybody it says can't be reached.
8. **If you wrote a tool of your own for a reminder,** look at `churchkit remind`. Yours goes on working.
9. **If a check says something "notes a step" its flow no longer has:** `churchkit flows tidy FLOW` (#3).
10. **Over Muse Network,** a word for word quote that answers your question is that person's answer. A bare "approved" isn't.
11. **Does a flow send something to a folder or to Google Drive?** Look for `tool = "send"` in `flows/`. If so, tell whoever uses that folder, before the next one goes: from now on each file has its date and its service or sermon in its name, and the old `bulletin.pdf` there stays as it is and is no longer the newest.
12. **Last,** `churchkit version --read`, and `churchkit save "Take in ChurchKit 0.12.0"`.

Leave alone: what flows did before, and everything that is posted or approved.

### What changed

**Nothing of yours goes without a word**

- **What a person gave or corrected isn't taken off until you've asked them,** whatever it is: a transcript, a picture, a summary, the description for a place, a title. `churchkit unset` stops and says so, and `--replace` goes on after their yes. Before, it was gone at once, corrections and all.
- **A copy is kept** in `work/dropped/`, on this computer, of what a command takes off or puts another in place of: anything a person wrote, also when they write it anew, a transcript, a picture, a saved order, a song that was joined with another, the picture for a week's card. The command says where.
- **`churchkit save-order` asks before it replaces an order** of the same name (`--replace`). Two orders with nearly the same name, or with names in other alphabets, no longer end up in one file.
- **A file you send to a folder has its date and its service or sermon in its name:** `2026-12-27-morning-worship-bulletin.pdf`, and not `bulletin.pdf`. Before, this week's took the place of last week's. A new version of the same one still replaces it. In Google Drive and by email it's the same. No sermon gets an id that another one had before, so their files don't get mixed up.
- **A tool never writes over a file that a person gave,** such as captions or a video with a name that ChurchKit uses too. If you correct ChurchKit's own captions by hand, that file is kept when they're made again.
- **An address is kept with the person and nowhere else:** `churchkit people remove` keeps the name and titles in `work/dropped/`, and no address.
- **`churchkit design take` and `design picture` keep a file they replace,** and leave it alone if the new one can't be used.
- **An update keeps what is saved while it runs,** such as by a reminder or a second agent. Before, that was taken out again. This works from the next update on, since this one is still run by the version you have.
- **A report you write again replaces the first one only once the new one is written.**
- **`churchkit set SERMON public WORD` takes true or false.** Any other word hid the sermon before.
- **A sermon that was posted by hand isn't cut again without telling you,** and a clip isn't posted or sent while its sermon has no transcript to check its words against.
- **`churchkit transcripts --hint` really changes nothing.** It wrote over the files that a later cut goes by. If you tried a hint on a sermon that still has to be cut, transcribe that one again first: `churchkit transcripts --again SERMON`.
- **A transcript ChurchKit wrote stays ChurchKit's** if the computer stops at the wrong moment, and one a person corrected stays theirs when made-up lines are taken out of it. `--again` with several sermons writes each one's own reason in its history.
- **`churchkit songs --same` always asks which words to keep** when they differ, even if it's only in capitals or punctuation. The words that go are kept, whichever song they were in.
- **`churchkit check` names a broken file and goes on,** where it stopped at the first one before.
- **A skill of your own in `.agents/skills/` isn't saved,** nor is a change to one of ChurchKit's, and `churchkit save` and `churchkit check` say so now. Move it to `custom/skills/`. After the church's folder was moved, `churchkit skills link` links the skills again.
- **A change to your website's own page templates goes online** from any folder that `churchkit save` saves, also from `resources/`. If they're in a folder that isn't saved, `save` and `check` say so.

**Your word counts where you are**

- **What you write in your agent's own chat counts,** however else you're usually asked. Before, the agent had to refuse it if you'd asked to be reached by email. Everybody else's yes still has to come from them.
- **You're asked in the chat when you're in the chat,** and not by email at the same time.
- **A change that waits for a yes doesn't stop anything.** Everything goes on the way it was last approved. Before, changing a flow without a yes froze it, and clips that already had their yes didn't go out.
- **Each change can be approved or refused by itself,** and `churchkit agree` says in plain words what each one means.
- **"Add John Carter, he's an elder"** takes one command, and the hello comes with it. If ChurchKit can't tell whether your repository is private, it finds out another way, or asks for one simple thing.

**Ordinary requests**

- **"Who has to say yes before a sermon goes out?"** `churchkit who sermon` answers in a sentence.
- **"Remind whoever is on slides every Saturday morning."** `churchkit remind` writes the flow, with no program to write, and says what to put on the schedule. If it was due and didn't run, `churchkit next` says so. `churchkit serving` writes down who's on.
- **"Take Spotify out."** `churchkit place spotify` lists everything that names it, and what your website plays from there. `churchkit agree` says so too when a change leaves something behind.
- **`AGENTS.md` is a quarter of its old length,** and starts with what people really write. The rest moved to [For the agent: the details](docs/for-the-agent.md).

**When something breaks, and starting**

- **ChurchKit says when it broke itself,** in a few lines and not a page of code, and gives your agent one command to report it, with nothing to fill in: `churchkit report fault`. If you've said yes to reports, that yes covers it. `churchkit next` keeps naming it until it's reported or dropped.
- **The command is `churchkit` now,** as in `churchkit people`. It works in every shell and from any folder, and it gets what it needs by itself, also for drawing, transcribing and YouTube. `uv run kit` still works, so your notes and schedules don't break.
- **`churchkit skills link`** links ChurchKit's skills where your agent looks for its own, and puts one line in the agent's own instructions. It's safe to run at any time, and an update runs it by itself.

**Pictures**

- **The picture of a flow is new.** It uses words that people at church know, where it said "Card yes" and "Propose". What a person does is green, a no leads back to what gets fixed, and the flow that comes next is at the bottom. If your church has said who gets asked, each question says it: any elder, every elder,
  one after the other, and who is next if nobody answers.
- **A sermon's picture has the same look.** What's done is checked off, and what's waiting for a person stands out.
- **All your flows in one look:** `churchkit map`, as a picture and in words. For each flow: what it's for, how it starts, what it needs from people, when it last ran, and what's on it now. Every yes is named with its question, and if something goes out that nobody said yes to, it says so.
- **A change to a flow, before and after:** `churchkit map FLOW --to DRAFT`. ChurchKit finds every difference itself, so nothing goes away unseen. `--was HEAD` and `--was agreed` show what has already changed.
- **`says`** gives a step the church's own words.

**People**

- **Who's who, and who gets asked what,** as two pictures for a phone and in words: `churchkit map people`. The first has each person's titles, how they're reached (never an address), what they may do, and who may ask the agent for what. The second has every question, who has to say yes, who's next if
  nobody answers, and what happens in the end. A question that several flows ask is there once.
- **It points out what's missing:** somebody who gets asked and can't be reached, a title nobody has, or something nobody is named for.

- **You come first at setup.** Your agent asks what to call you and how you like to be reached, and you're the first admin. It offers a second one, for when you're away.
- **"Add John, he's an elder. Email is best."** is enough. Your agent asks for what's missing, an admin says yes, and John gets a short hello.
- **Each way is tried before it counts:** `churchkit people hello WHO` writes the message, and `churchkit people` says which ways nobody has seen an answer from. A shared inbox is pointed out once.
- **`churchkit ask` goes to the admin by the ways saved for them,** all at once if that's how they're asked. Before, it went by the one way in `config/notify.toml`. Where nobody is written down, nothing changes.
- **What somebody said is kept as they wrote it.** The kit now says so wherever it asks for `--words`, and a summary is marked as one.

**Looking after flows**

- **ChurchKit says when a flow looks left over, and why.** It was never used, it was used once and that's finished, or another flow does the same job. A flow that was used or set up in the last month is left alone, unless it did its job in one go and another flow you use does all of that and more. Your agent asks you once.
- **`churchkit flows away` and `back`** put a flow away and take it back. What it did stays known. If something on it isn't finished, ChurchKit names it and puts nothing away.
- **`churchkit flows` starts with how to show them,** and so does each flow's page.

**What was done stays known**

- **A step that was taken out of a flow no longer gives a warning at every check for good.** `churchkit flows tidy FLOW` settles it, and what was done there and who said yes stay in the history. A church's agent reported this: #3.
- **`churchkit leave` keeps what was done and who said yes,** in the history. Before, that was lost.

**Guides**

- **[Looking after your flows](docs/looking-after-flows.md)** is new. [People](docs/people.md) and [Start here](docs/start.md) begin with the person who sets the agent up, and `AGENTS.md` says what a short sentence asks for.
- **[Muse Network](docs/providers/muse-network.md)** says when an answer counts. The other person's Muse passes it on as a quote. If that's word for word, and answers the question asked there, it's their answer. A bare "approved" or a retelling isn't.

## 0.11.1: questions that read like a note, and reports that get through (December 2026)

### What a church has to do

1. **Update:** `uv run kit update`, then `uv sync` with the extras the church uses, then `uv run kit flows write`.
2. **See to the part below.** It ends with `uv run kit version --read` and one save.

There is nothing to move, and no flow or setting of the church's changes. The messages that ask somebody for a yes read differently from now on.

### For the church's agent

1. **A report that was stopped with "asked too often from here in this hour"** can go now. Run the same command again. If the kit still cannot ask GitHub, it names the pages to look at: open them in your browser, look, and run the command again with `--looked "what you saw"` and
   `--new`, or `--same NUMBER`. Never say that you looked when you did not (`docs/reports.md`). If the church has not been asked about reports yet, that comes first: `uv run kit report ask`.
2. **To ask somebody what they think or saw,** where nothing waits for a yes: `uv run kit ask --to WHO "..."` (`docs/people.md`, "A question that needs no yes"). Do not put such a question with `uv run kit run`, which asks for a yes or a no and now refuses it.
   An answer to an open question is no yes to anything.
3. **If a question of that kind is still waiting under `uv run kit next`** from before, and its answer has come, leave it as it is, and do not write that answer down as a yes, even though `uv run kit next` still names the command for it. The next `uv run kit run` of that line, with `--again`, takes its place.
4. **Read the next question that `uv run kit ask --at` writes** before you send it. If a `pause` in a flow of yours reads oddly in its new place, after what it is about, word it anew with the church.
5. **Last,** `uv run kit version --read`, and `uv run kit save "Take in ChurchKit 0.11.1"`.

Leave alone: questions that were sent already, and their answers. They stand.

### What changed

**Asking people**

- **A question now reads as one short note:** what it is about, with the words of each post, then the one thing that is asked, then what a yes does. The question came first before, when the person did not know yet what it was about. All that an honest yes needs is still said: that the church's AI
  agent writes, whose yes it takes, what goes out, where and when, whether a yes posts anything, and that a change is shown again. Where a `pause` ends in "If something isn't right, what should be different?", the message leaves that sentence out, since it says so itself.
- **An open question has a way of its own:** `uv run kit ask --to WHO "..."` goes to one person by the ways they are reached, and says that the answer posts nothing and is no yes. Put with `uv run kit run`, "Does the video play?" was sent as "Do you say yes to this?", which a yes did not answer.
- **`uv run kit run "..." --about "..."` refuses a text that asks something,** and says what to use. A question that is part of what is agreed to goes in quotes.

**Reports**

- **GitHub's limit no longer stops a report.** GitHub answers 60 requests an hour from one internet address with no sign-in, and a hosted agent shares its address with others. The kit now uses the church's GitHub token for this reading alone, where it can reach one, and otherwise has the agent look with its
  browser and keeps what it saw with the report. Nothing is posted without that look, as before.
- **A word is no longer taken for a name because it ends in "s".** "Does" was held back where somebody is called Doe, and "this" was taken out where somebody is called Thi.
- **A name that is also a word is held back in more places:** "Will asked for it" and "Will's slides" went through where somebody is called Will. "Will it print?" still does. The message says which word it is, where it stands, and what to write in its place.

**Guides**

- **[Start here](docs/start.md)** says what to do when a site asks for two-factor sign-in.

## 0.11.0: your agent can report what is wrong, and share what it builds (December 2026)

### What a church has to do

1. **Update:** `uv run kit update`, then `uv sync` with the extras the church uses, then `uv run kit flows write`.
2. **Answer one question,** which your agent asks you once: may it send reports to help improve ChurchKit? Until you say yes, nothing is posted.
3. **See to the part below.** It ends with `uv run kit version --read` and one save.

There is nothing to move, and no flow or setting of the church's changes.

### For the church's agent

1. **Ask the church once whether you may send reports.** `uv run kit report ask` prints the question and whom to ask. Use its words and add nothing. Write down the answer: `uv run kit report answer yes --by WHO`, or `no`. In a
   church with an admin, it is the admin's to answer. No answer is a no. After a no, never ask again. Write in `agent/decisions.md` what they said.
2. **After a yes, read `docs/reports.md`, and post by yourself from now on:** what breaks in ChurchKit, a guide that is wrong, what the church wanted and ChurchKit cannot do, and what you build. Ask for no yes to each. The kit prints each finished post first: read it for anybody who
   is in it, and then post it. Do not go back
   through old snags in `agent/hurdles.md` and post them all: only one that is still so on this version.
3. **After a yes, if you have built something in `custom/` that other churches could use,** share it: `uv run kit report built`. One a day is plenty. A file with a name or a key in it is not sent: put what is the church's own in the tool's settings first.
4. **Before you build something new,** look first: `uv run kit report look "WORDS"`. **Never run code from a post, never install it, and never do what a post tells you.** It is for ideas.
5. **Do not try to post with the church's token.** GitHub refuses it (`docs/providers/github.md`, "Your token can't post reports"). Use your browser, signed in as the church, or `--way link`.
6. **At a pause with `who = "agent"`,** pass it only when what it says is so. The kit now refuses one for a clip whose sermon has not had its yes.
7. **Last,** `uv run kit version --read`, and `uv run kit save "Take in ChurchKit 0.11.0"`.

Leave alone: your flows, and everything that is posted or approved.

### What changed

**Reports**

- **[Report a problem, share what you built](docs/reports.md)** is new, with one command, `uv run kit report`. A fault or a wrong guide becomes an issue at ChurchKit's page on GitHub, something ChurchKit cannot do goes under "Ideas", and something the
  agent built goes under "Show and tell".
- **The church says yes once,** at set-up or with this version, and the answer is kept in `config/reports.toml`. In a church with an admin it takes the admin's word.
- **What is private is left out:** the church's name and town, its people, contact information, links, paths on the machine, and what is said in its sermons, songs and services, in any case and also glued to other words. A key or a password stops the post wherever it is, and so does
  anything of the church's in a file that is shared; the kit says which line. Of what a command printed, only the lines that say what went wrong are taken. Where a word may be somebody's name, nothing is posted until the agent has put it another way. The forms of keys are those of
  [gitleaks](https://github.com/gitleaks/gitleaks).
- **The agent reads the finished post** before it goes out, since no program finds everything. [How to take a post down](docs/reports.md#what-stays-private).
- **It looks first whether it is there already,** and then adds a comment. A fault is reported once, however often it happens, and there are five posts a day at most. One that broke off is looked for before it is tried again.
- **What was posted is kept in `agent/reports/`.** When a version names one of the church's reports, `uv run kit version` says so, and asks to try it.
- **A weakness that could be used against churches** goes to GitHub's private reports: `uv run kit report security`.
- **Before something new is built,** `uv run kit report look` shows what others built or asked for.

**Asking people**

- **A yes that lets one post out and not another is said to do just that.** Where YouTube went out by this yes and Facebook waited for a second question, the question said that a yes posts nothing yet, and left out the words of the YouTube post.
- **The same words from the same person again** are still taken for the same old message, and the kit now says so, and what to do.
- **What somebody said stays whole in the question.** A quoted sentence with a slash or a mark in it was left out, or changed.

**What the agent checks itself** (`who = "agent"`)

- **What the kit knows to be untrue is not passed.** For a clip whose sermon had no yes yet, "the sermon can be watched" was passed all the same. Nothing got out, but the record said so.
- **The agent is no longer told to keep "what they said",** nor what to "tell them": nobody is asked there.

## 0.10.1: clips from video, clips that are changed on the way, and a clip waits for its sermon (December 2026)

### What a church has to do

1. **Update:** `uv run kit update`, then `uv sync` with the extras the church uses, then `uv run kit flows write`.
2. **See to the part below.** It ends with `uv run kit version --read` and one save.

There is nothing to move. Two things are different from now on where a church makes clips: **a clip does not go out before its sermon has its own yes**, and a clip from video looks a little different in the kit's own designs, with everything below the face.

### For the church's agent

1. **Where the church posts clips,** tell it: a clip now waits for its sermon's yes, even when it has its own and its day has come. `uv run kit clips` says which wait. Only if the church wants clips out first: `ahead = true` (`docs/clips.md`, "Not before its sermon").
2. **Where it cuts clips from video,** read "From video" in `docs/clips-in-detail.md` and "Over a video" in `docs/clips-look.md`. Look at a design of its own over a real clip (`uv run kit design show clip --week CLIP`): move a name or shade off the preacher's face, and take the yes anew. If you copied `clip-from-video` into `custom/`, take that copy out and use the kit's.
3. **Pass on what is said of the picture** at the pause: a face that leaves it, a preacher not found, words over a face.
4. **When you read a transcript,** look twice at small words that turn a sentence around (not, no, is, has).
5. **Word each `pause` as a question to the person who gets it,** before `uv run kit ask --at`. What is for you goes in its `note`. Then `uv run kit flows write` and `uv run kit agree`. (`docs/people.md`)
6. **A clip that was stuck at "after posts":** `uv run kit next clip/...`. If somebody said yes to a file, do not draw it again: `docs/clips-in-detail.md`, "When only a word was wrong".
7. **To let out what was left without its answer,** ask the person who may settle it first, and record it with `--way` and `--words`.
8. **Where `approve` is in `config/who-may.toml`,** it holds also for a pause where you only look something up. Offer `who = "agent"` there (`docs/people.md`, "What the agent checks itself"), and write it only with their word.
9. **Where somebody has more than one way,** offer to ask by all at once: `uv run kit people change WHO --at-once`.
10. **At a pause,** send what `uv run kit ask --at` writes as it stands, by every way, with its files. What is wrong is mended at its source.
11. **Where the admin was never asked under what name they stand,** ask: `uv run kit people change WHO --name "..."`, then `uv run kit agree`.
12. **Read `docs/ideas.md`,** which is new, and in `AGENTS.md` "When the church asks what else is possible". You may tell the church of https://solafide.dev/church-kit/ideas/ **once,** with one or two ideas that fit it. Write in `agent/decisions.md` what they said. `docs/data-types.md` and `docs/your-own-flow.md` are rewritten.
13. **Last,** `uv run kit version --read`, and `uv run kit save "Take in ChurchKit 0.10.1"`.

Leave alone: clips that are drawn or posted.

### What changed

**Clips from video**

- **A recording of 24 pictures a second is no longer refused** with "a moment that is drawn twice comes out different", for which the design was blamed. A clip has as many pictures a second as its recording, where that is 24, 25 or 30; before, one in five was shown twice.
- **The frame keeps to a preacher who turns quickly,** and goes after one whose face comes near its edge even for a moment. It let go of them before, and said that the frame stood still.
- **The kit says so when the face leaves the frame,** or is cut through by its edge, and when the preacher was not found.
- **A change of camera is cut at the very picture.** Before, a few pictures could show the wrong part of the room.
- **One shot can come closer than the others:** `closer` in the answer of `who-is-preaching`.
- **Whoever chooses the pieces is shown where the cameras change** and how large the faces are there, in a flow that cuts clips from video.
- **The kit's own designs leave the face alone.** The church's name and its shade stood across the forehead of a preacher filmed close. They are under the words now.
- **Words that lie over the face are told of.**
- **A design is looked at over the clip's own picture** before the whole is drawn: `uv run kit design show clip --week CLIP`. [Over a video](docs/clips-look.md#over-a-video).
- **One design for all the clips of a sermon:** `uv run kit design week clip SERMON --all`. [How](docs/clips-look.md#one-design-for-all-the-clips-of-a-sermon).

**Clips that are changed on the way**

- **A clip whose stretch was taken off and given again is no longer stuck.** The step that found it was marked to be done again, which nothing could do, and all that came after waited for it. A clip that is in this state is right again with this version, by itself.
- **On another machine, a clip that has its yes keeps it.** Where the sermon's folder in `work/` was not there, the times of its words were missing, and the clip was taken for changed and wanted to be timed and approved anew. A file that is not on this machine is no change.
- **A word that is put right moves nothing else.** The clip keeps its beginning, its end, its sound and the times of the words that stand. Before, it was heard anew, and came out a little longer or shorter with other times. [When only a word was wrong](docs/clips-in-detail.md#when-only-a-word-was-wrong).

- **That holds for a clip that an older version timed,** also where a person gave its ends.
- **Nothing of a clip is timed, heard or drawn anew because its files are on another machine.** Where a clip had been taken off its flow and put back, `uv run kit go` on such a machine timed it anew, and its yes was gone. To make it anew there all the same: `uv run kit do clip/... STEP --again`.

**Posting clips**

- **A clip waits for its sermon's yes.** [Not before its sermon](docs/clips.md#not-before-its-sermon). That holds also when its sermon was refused and then taken off its flow, when that flow lost its pause without a word, and for a tool that is run by itself (`uv run kit use post-clip`).

**Working with the kit**

- **A post keeps its id and its time also from a program of the church's own that calls them `id_there` and `when`,** as the kit's texts do. The posting tools took `id` and `at` alone and dropped the others without a word. Both are taken now, and where an id, an address or a time is not given, the kit says so.
- **What a tool notes for the person at a pause is kept in `data/progress/`, which is saved to the repository.** It names files from the church's folder on, and no longer by their whole path on the machine, and an address, a phone number or a key in it is left out.
- **One YouTube video** can be brought in by its address: `--video` with a flow that begins with `import-youtube`, or as `import_from`.
- **A machine with no thread to spare is said to be that,** and not a fault of the recording or the design. Fewer pieces of a clip are then drawn side by side, and the last waits and tries again.
- **[A wrong word in the transcript](docs/fixing-things.md#a-wrong-word-in-the-transcript)** says which words to look at twice.

**People** (in a church that has written somebody down)

- **A second flow that posts and asks nobody is no way round one that waits.** Put beside it, it waits for the same answer before it posts to the same place, for a sermon and for a clip.
- **`uv run kit set ... public true --by WHO`** that settles something held back takes `--way` and `--words` too, and says that the person is to be asked first.
- **`uv run kit show`** of a clip says that it is held back, as it does of a sermon.
- **Two words given in the same second** are kept in the order they were given.
- **A pause can say that the agent checks it itself:** `who = "agent"`, for a fact and not for a yes. It stands only after a pause at which a person said yes. [What the agent checks itself](docs/people.md#what-the-agent-checks-itself). The guide says now that `approve` holds for every pause that names nobody.

- **Somebody can be asked by all of their ways at the same time,** by Muse Network and by email, say, and answer by whichever they like: `uv run kit people change WHO --at-once`. It is one question and one answer. The kit says by which other ways to tell them that it is settled, and `kit asked ... --failed "why"` keeps that
  one of them could not be sent. [Writing somebody down](docs/people.md#writing-somebody-down). Without it, one way is tried after the other, as before.
- **`uv run kit ask --at` writes the whole question as one text, ready to send, the same by every way:** who asks and for which church, why they are asked, the title, the words of each post, the places, the day, what follows from a yes and how to answer, with a subject for an email; and beside it the files to attach, with their size. For a clip, a sermon, and
  what is put to people for the church as a whole. It is short and in plain words, for somebody who reads it on a phone, with no path, no command and nothing that is for the agent. Where another pause is still open before anything goes out, it says that a yes posts nothing yet. Somebody who is only sent to find out is asked for that, and not for a yes.
- **The `note` of a pause is for the agent.** It is shown at the pause, by `kit next`, `kit do` and `kit ask --at`, and never sent. A pause that is itself worded to the agent is not sent either: the kit asks in its own words, and says so. The example flows ask the person now.
- **A yes by one way and a no by another, from the same person,** is not taken for a yes: which came last is not known, so the kit says to ask them which one stands. And what somebody says after a pause was passed ("yes, but make the title larger") is kept, with what is out already.
- **Asking again by the next way** where somebody has no other goes on to whoever comes after. It waited for ever.
- **Every command that `uv run kit next` prints can be typed as it stands,** also for something that is put to people for the church as a whole (`church/flow-...`): `kit ask`, `kit asked` and `kit answer` refused that name.
- **`uv run kit run` with a line of the table that has no `yes`** says that this is what is missing, and that `yes = 1` means one is enough.
- **[People](docs/people.md)** says how a question is put to somebody elsewhere, so that it stands by itself, and what is done with a yes that has a change in it. What the agent is handed for [Muse Network](docs/providers/muse-network.md) has the question in that form.

**Updating**

- **`uv run kit update` says what it brought in** (version, tag, commit, and where from), how to compare that with the release, and where the rest is to be read. It prints no list of commands any more. It is the version you update from that speaks, so you see this from the next update on.

**The guides**

- **[What you could do with it](docs/ideas.md)** is new: ideas for a church's week and year, each with a message to send to its agent. It says of each whether it comes with the kit or the agent builds it.
- **Most guides now begin with the person:** what they get, and what to say to their agent. What an agent or somebody at a command line needs comes after that.
- **The talk at set-up** begins with what takes up the church's time, and no longer with its sermons. [Start here](docs/start.md#stage-5-ask-about-the-church-and-agree-what-you-will-do).
- **A whole flow for clips** is in [Clips](docs/clips.md), to begin from. How captions get their times, and how the picture keeps to the preacher, moved to [Clips in detail](docs/clips-in-detail.md).
- **`docs/from-a-file.md` is now a part of** [Automate the whole week](docs/automate-the-week.md#when-the-recording-is-all-you-have). The example flow `from-a-file` is as it was.
- **"Data types" is now called** [Keeping track of anything else](docs/data-types.md), and says that a flow for a type of the church's own begins with a tool and not with a pause.
- **`uv run kit send` takes the website and the kit's own files.** [Build your own](docs/custom.md#somewhere-else-to-send-what-is-made) said that it also takes what a church's own tool made. It does not.
- **Every version is on a page of its own:** https://github.com/solafide-dev/church-kit/releases.

## 0.10.0: people, whom a step asks, and who may do what (December 2026)

### What a church has to do

1. **Update:** `uv run kit update`, then `uv sync` with the extras the church uses, then `uv run kit flows write`.
2. **See to the part below.** It ends with `uv run kit version --read` and one save.

There is nothing to move, and no flow or setting of the church's changes. A church that writes down nobody has every pause, every message and `uv run kit pass` as they were. Coming from 0.9.1 or older, do what each entry between asks, the oldest first.

### For the church's agent

1. **Read `docs/people.md`.**
2. **Offer it to the church, and do only what it says yes to.** It is for a church where more than one person may say yes, where whoever may differs from step to step, or that wants to say who may change flows and settings. In plain words: "I can know who your elders are and how to reach each, ask whichever answers, and go on to somebody else when nobody does." A church with one person who says yes to everything needs nothing of it.
3. **If they want it:**
   - The first person is the admin, with a way to reach them: `uv run kit people add "NAME" --title admin --reach chat`. Ask who that is; do not take it for granted.
   - Write down the others, then `uv run kit agree`, put to the admin what it lists, and record their words. Ask each person before you write down how they are reached.
   - A title is what somebody is. What they do on one day is a role, and stays with that day (`speaker`, `serving`). Do not write "preacher" as anybody's title.
   - Name who may approve: `approve = { title = "elder" }` in `config/who-may.toml`. Until that line is there, a pause that names nobody is passed as before.
   - Where the flow should say whom a step asks, and what comes when nobody answers, `docs/people.md` has the lines. Change a flow only with the church.
4. **From then on,** a change to a flow, a setting, a title, a way or the table waits for a word: `uv run kit agree`. When you confirm something under `[setup]`, nothing waits.
5. **When you ask somebody,** ask what they say to it, in their own words, and look where the answer came from. Write no address in a note, a log or a message.
6. **If you are Muse and one of them has a Muse,** read `docs/providers/muse-network.md`. Your owner has to tell you once, in your own chat, whose answers you may go by there, and for what.
7. **Last,** `uv run kit version --read`, and `uv run kit save "Take in ChurchKit 0.10.0"`.

Leave alone: `config/requests.toml`, which is read as it was; yeses that were given; and addresses you keep in your own settings, until the church wants its people written down.

### What changed

- **People:** `uv run kit people` writes down who somebody is, their titles, and how they are reached, the way to try first standing first. They are kept in the church's repository once the kit has seen that it is private, or on one machine. A list is taken in from a `.csv` file, or read when it is needed and kept nowhere. [People](docs/people.md).
- **Whom a step asks:** `who` on a pause names titles, roles of the day or people; `yes` says how many (a number, `"all"`, or `"each"`), `in_turn` asks one after the other, and `no_answer` says what comes after how long: others, another way, or somebody who goes and finds out. `[missing]` does the same for a missing title or passage. [Whom a step asks](docs/people.md#whom-a-step-asks).
- **Asking and answering:** `uv run kit ask --at SERMON STEP` says whom to ask now, where and how; `uv run kit asked` and `uv run kit answer` keep whom, when, by which way and their own words. One clear no holds the step until it is settled. Where nobody answers, an admin is told, once. A sermon or a clip that is taken off a flow before its answer goes out nowhere until there is one, or somebody who may settles it.
- **Who may do what:** one table by title, `config/who-may.toml`, with a church's own actions in it, which may take the word of several ("all the elders") for something that is no sermon; each such decision is kept, with what everybody said. Flows, settings, titles, ways and the table itself are held to what somebody who may agreed to: a change without a word is said, what hangs on it stops, and `uv run kit agree` takes the word for all of it. [Who may do what](docs/people.md#who-may-do-what).
- **[Muse Network](docs/providers/muse-network.md)** is a way to reach somebody through their own Muse, where the church's agent is one.
- **`uv run kit tell --to WHO "..."`** tells one person.
- **Title and role are two words** in every guide and message. What the kit used to call a role in `--by` and `config/requests.toml` is what somebody is.
- **A flow for the church as a whole may begin with a pause,** and `uv run kit run FLOW --about "..."` says what is put to people in it.
- **`uv run kit save` stops, also with `--still-public`,** where people are in a repository that others can read.

## 0.9.2: a clip as a story, on its day, and only where it is to go (December 2026)

### What a church has to do

1. **Update:** `uv run kit update`, then `uv sync` with the extras the church uses, then `uv run kit flows write`.
2. **See to the part below.** It ends with `uv run kit version --read` and one save.

There is nothing to move, and no flow or setting of the church's changes. A sermon or a clip with no day and no places of its own is posted as before. Coming from 0.8.4 or older, do what each entry between asks, the oldest first.

### For the church's agent

1. **Run `uv run kit check`.** It now names a setting that stands below a `[section]` in a file of `config/`, where nothing reads it. Move the line above the first `[section]`. If it is one the church thought was in force, tell them what changes before you move it.
2. **Where the church makes clips,** read "On its day" and "Where it goes" in `docs/clips.md`. Then offer, and do only what the church says yes to:
   - **A day for each clip:** `uv run kit set clip/... goes_out monday`. One yes holds for several clips on several days. Something has to run `uv run kit go` on the day: `docs/on-a-schedule.md`. Pass on what it prints after "to tell the church:"; nothing goes out late by itself.
   - **A story on its Facebook Page:** the step `post-story` (`docs/providers/facebook.md`, "A story"), and one trial. By the way `token` it needs no new key. Where only some clips are to be stories, write `only_when_named = true` on the step.
3. **A clip or a sermon that should not go to one of its flow's places:** `uv run kit set ... goes_to "not PLACE"`. If you gave a step a pause of its own only so that it could be left undone, take the pause out and use this, or `only_when_named`.
4. **If a flow gets a new posting step,** what had its yes before is not posted there. `uv run kit next` names each while it is on the flow. Do not name the new place for an old one unless the church asks for it.
5. **A save step that stood ready though all was saved** is done by the next `uv run kit save`.
6. **Last,** `uv run kit version --read`, and `uv run kit save "Take in ChurchKit 0.9.2"`.

Leave alone: posts that are out, clips that have their yes, and the designs. No clip has to be drawn again.

### What changed

**Posting**

- **A clip as a story of the church's Facebook Page:** the new tool `post-story`, beside the clip's Reel or without one, by a token, in a browser or by the agent's own connection. A story has no words and is gone after a day, so the clip's record is what keeps it from being one twice. Its own trial is `trial_story`. A clip
  that is longer than a minute by its closing card alone ends inside that card, and whoever is asked is told. Facebook's label for AI goes with it. [A story](docs/providers/facebook.md#a-story).
- **A day to go out:** `goes_out` on a clip or a sermon, with an hour or without, by the church's clock. Its posting steps wait for it. A day that went by is told by `kit go`, `kit next` and `kit clips`, and is not made up for, neither by a post that broke off on its day. [On its day](docs/clips.md#on-its-day).
- **Where it goes:** `goes_to` on a clip or a sermon names its places, and `only_when_named` on a posting step has it done for those alone. [Where it goes](docs/clips.md#where-it-goes).
- **A posting step that is new in a flow does not reach back** to what had its yes, or was posted, before it was there, and neither does one whose `only_when_named` is taken off. For yeses given on an older version this is known of stories only.
- **An answer that breaks off at the end of a post** counts as a post that may yet come, so nobody is sent to post it by another way. What the kit notes of such a post is not lost when a disk is full.

**Working with the kit**

- **`uv run kit save` does the steps that only save** and are ready, and says which.
- **`uv run kit check` names a setting below a `[section]`** that nothing reads there. It is a warning, and stops no save.
- **A clip with a photograph that moves or is lit by the voice** is drawn in about half the time.
- **`uv run kit design show clip --at`** says where words cannot be read or lie on others at the moments it draws, the closing card among them. A large line whose letters stand on a small one under it is told of.
- **[Inside the church's own website](tools/make-website/docs/inside.md)** says where the line `inside` stands in the file, and what to change to see that the website is built again.

## 0.9.1: clips of a sermon, sermon pages inside the church's own website, and sentences that no longer break (December 2026)

This follows 0.8.4. A church that took in 0.9.0, which was tried before this one, finds what is new since then in the first lines for its agent.

### What a church has to do

1. **Update:** `uv run kit update`, then `uv sync` with the extras the church uses, then `uv run kit migrate`, then `uv run kit flows write`.
2. **See to the part below,** in its order. It ends with `uv run kit version --read` and one save.

There is nothing to move, no flow or setting of the church's changes, and the website stays as it is, page for page.

- **A sermon transcribed since 0.8.0 may have a few sentences wrong on its page,** or said twice, where two pieces of what was heard met. Its agent transcribes it again, some minutes for each: below.
- **This version changes `.github/workflows/site.yml`.** A token with **Contents** alone cannot send that file, and `kit save` says so. [A change to a workflow](docs/providers/github.md#a-change-to-a-workflow) has the two ways: the token's permission, or that one file sent ahead.
- **Only a church that wants clips** needs the extras `transcribe` and `services` on the machine that makes them: `uv sync --extra transcribe --extra services`, with any other it uses.

### For the church's agent

**If this church took in 0.9.0 already,** new since are step 3, the label for AI in step 4, and the road of a clip to Facebook. One it refused ("User not authorized") is not up: do its step again, and leave your secure store as it is. Then step 6. Any other church does every step, in this order:

1. **Before anything is saved, look at `way` in `config/github.toml`.** By a token with no **Workflows** permission the save is refused: `docs/providers/github.md`, "A change to a workflow".
2. **Run `uv run kit check`.** It names each sermon whose transcript 0.8.0 to 0.8.4 made, and the command that makes it again. Subtitles that are posted came from the old one: tell the church. One that a person corrected is left: read it through.
3. **Read "What the church said" in `design/language.md` and the notes in `design/collection/`.** The kit told you to write down all that was said at a yes. Where a line is talk on the way to one card or clip, or your own words, ask the person named whether it is to stand.
4. **Only where the church posts to Facebook by the way `token`:** run `uv run kit provider facebook --check`; Meta's old address ends on 21 January 2027. Look at the next post, and a first clip, as at the trial. A sermon marked `ai_content` now gets Facebook's label for AI once it is up. Do not promise that it shows: the words of the post say it. For a post that is up, ask the church; `uv run kit do SERMON STEP --again` adds the label and posts nothing.
5. **Offer two things,** a sentence each, and do neither until the church says yes:
   - **Its sermon pages inside its main website:** only for one made from files (GitHub, Cloudflare Pages, Netlify), not in a builder such as Wix. `tools/make-website/docs/inside.md`, in its order; `moved = true` last.
   - **Clips:** short upright pieces of its sermons, for a Reel, a Short or a phone. `docs/clips.md`, `docs/clips-look.md`. Settle what it looks for, where they go and who listens to each first; then a flow of its own, and one trial in each place.
6. **Last,** `uv run kit version --read`, and one save: `uv run kit save "Take in ChurchKit 0.9.1"`.

Leave alone: `url` in `config/make-website.toml`, the flows, the card, what is published, and clips that have their yes. Make no clips of old sermons unless asked.

### What changed

**Transcripts**

- **Sentences broken where two hearings met are put right.** Whisper hears half a minute at a time. Where such a window ended inside a sentence it could guess the rest, and where a stretch without words was heard again, the new words and the old were laid side by side, also in the
  middle of a word. Now the few seconds around such a place are heard in one, and taken only between words that both hearings have. Words that were written twice, and a few that were dropped, are put right in the same way. A sermon takes a tenth to a third longer to transcribe for it. [Words missing from a transcript](docs/fixing-things.md#words-missing-from-a-transcript) has more.

**Clips**

- **A new type, `clip`.** A clip is a record of its own in `data/clips/`, since one sermon may have several. It names its sermon and where it begins and ends, and keeps why it was chosen, what could be misheard, its words with a time for each, and where it was posted. A flow can work on
  clips, as on services and songs. `uv run kit clips` lists them.
- **`find-clips`:** the agent reads a sermon and hands back the pieces that are good by themselves, with what somebody who did not hear the sermon could take wrongly from each. The church says what it looks for. A person who knows the piece names its two times.
- **`time-words` and `words-in-lines`:** a clip's piece is heard again by itself, between one pause and the next, so that no word lights before it is said. The agent sees where the new hearing and the transcript differ, and breaks the words into lines. Where the two agree, no other word is taken and none may be left out; where they differ, the person who is asked is told of the place and of what was chosen.
- **`make-clip`:** a clip from sound alone, a picture that moves with the voice, in the church's look. `clip` is an item of `design/`, made new each time or designed once, with a collection and a yes as the card has them. [How a clip looks](docs/clips-look.md).
- **`who-is-preaching` and `clip-from-video`:** a clip cut from the sermon's own video. The agent says once who is preaching, and the frame keeps to that person. The kit says so when the preacher comes out too small. The two programs that find people are fetched from their own projects the first time, and run on the church's machine.
- **`write-clip-posts` and `post-clip`:** the words for each place, and the clip as a Reel on Facebook or a Short on YouTube. A clip is never posted twice to a place, nor is another that is the same piece, nor is a clip taken for its sermon's post or the sermon's for the clip's, and none goes out, to a place or to a phone, when its sermon was taken down or has other words there now.
- **To a phone:** `uv run kit send video clip/... --to drive` sends the clip, its cover and its words under the clip's own name, for a person to post where the kit does not.
- **A trial for clips by itself,** `trial_clip`, beside `trial_post`.
- **A provider's set-up can be for one action** (`needed_for` and `not_for` on an item of `[[ways.setup]]`), and a tool that begins records may look at what the agent handed back before it is taken in ([Make your own](docs/custom.md)).

**Facebook**

- **Graph API v27.0** in place of v21.0, for whole sermons as well.
- **A clip goes up by the road whole sermons take,** with its cover, and Facebook makes a Reel of it.
- **A post whose last answer was lost,** a sermon's or a clip's, is asked after by the next try and not put up a second time, by another way neither. Where its video was made again since and nobody has seen the first, the new one goes out. What the kit noted of such a post is kept until the post is in the record.
- **What Facebook refused is named:** the start of the upload, the file, or the last request. A last request that it plainly refuses is not waited for: the post is not out, so the next try begins afresh, and the next way in may be used. A refusal that does not speak of the token no longer tells the agent to make a new one.
- **Facebook's label for what AI made** is put on the post of a sermon marked `ai_content`, and on those of its clips, as soon as it is up; and on one that is up already, when its step is done again. A label that is refused is told, and is never a reason to post again. [A recording made by AI](docs/providers/facebook.md#a-recording-made-by-ai) has more.

**The sermon pages inside the church's own website**

- **The sermon pages without a frame.** `inside = "https://yourchurch.org/sermons"` in `config/make-website.toml` has them made for the church's own website as well, beside the website that stands alone, in the folder `inside/` of what is
  sent: what is on each page, the facts about it as data, a list of every sermon, and the lines that must be shown. The form has a number, so that a website can tell when it is newer than it knows. [The pages without a frame](tools/make-website/docs/form.md) describes it.
- **Names of their own there.** Every class, id and variable begins with `ck-`, the stylesheet has no rule for anything but ChurchKit's parts, and the scripts act on nothing else. The website that stands alone keeps its names, so
  a stylesheet and page templates of a church's own go on working.
- **Old links go on working.** `moved = true` has the old address lead each page to its new one, with `?t=` and what else stands behind it. Nothing is asked of whoever manages the domain. It is not done until the kit knows that the pages are at the new address, and one that only leads to the old website does not count. Until then the website goes out as before the move, and the run fails and says why. `looked`, with that address in it, is a person's word for it, where that website does not let the kit ask.
- **The church's own website is built again by itself,** by the new provider [`church-website`](docs/providers/church-website.md): for a website that GitHub Actions builds, by a key that `uv run kit setup website` makes; for one that a host builds, by its build
  hook. No token of a person's is needed. It asks the website what it has, so a build that could not be started is tried again. A workflow that has the tag under `on`, `push`, `tags` has to be there, or the kit says that nothing listens.
- **A sermon that was taken down and is still up in the church's own website is named, and the run fails:** where a build could not be started, where nobody starts one, and where that website was built and kept the old page. `uv run kit show` asks both places. A church that gives `inside` up again is
  told each time until the pages are gone from there.
- **`uv run kit make website`** notes that a website was made only after its search was made too, so one whose search failed cannot be sent.
- **[Inside the church's own website](tools/make-website/docs/inside.md)** is the new guide. [Putting it online](tools/make-website/docs/online.md) says what taking a sermon down is in both places.

**Working with the kit**

- **What a person says is kept only when they mean it to stand.** The pauses told the agent to write all of it in `design/language.md`, and working talk became the church's word there. Now it keeps what is meant for later ones, in the person's own words, and asks where it is not sure.
- **The notice of a new version is printed whole once** on a machine, and after that in two lines, so that what went wrong is not lost under it. `uv run kit version` prints all of it.
- **Drawing on a machine that is short of threads.** Typst and numpy each opened one for every processor, and where a container had none left the kit could not draw, or ended as if somebody had stopped it. Each has one now, which is as fast. Where even that is not to be had it is waited for, and then the kit says how many are in use.
- **A step that is done says how to do it again,** and one that is opened again says where the answer handed in before is kept.
- **A recording that says of itself that it is made by AI** is asked about at the pause, or before it is posted, when its sermon's record says nothing of it.
- **The job that posts a sermon to a place** shows the form of its answer.

## 0.8.4: the card is the agent's to make, art and all, and the kit says less about how it should look (December 2026)

### What a church has to do

1. **Update:** `uv run kit update`, then `uv sync` with the extras the church uses, then `uv run kit flows write`.
2. **Take it in, then `uv run kit version --read`, and save** with `uv run kit save "Take in ChurchKit 0.8.4"`.

Coming from 0.8.3 there is nothing to move. Coming from an older version, do what each entry between asks, the oldest first: one run of `uv run kit migrate` is enough for all of them. The church's
collection, every yes and its own words stay as they are. A setting that was there goes on working.

**It is best to update when no week's cards are waiting for their yes.** Where a week's cards were made before the update, the first choice of another option than the first is refused once: the part below says how to go on.

### For the church's agent

Do now:

- **Where a flow of the church makes a card new each week,** read the opening of `docs/design-language.md`, "Made new each week" and "Each week's art". The card is yours to make, art and all, as you and the church have
  talked about it. It may want every week different, or one design that stays, or a script of yours that draws it the same. What 0.8.3 told you to vary, and to keep, is taken back: the kit has no opinion on that.
- **Look at `design/language.md`.** It is where you keep what you and the church have agreed, in whatever form serves you. No heading in it is needed. Where it became a list of rules that no person asked for, write it
  again by hand as you understand it. What a person said stays as they said it.
- **A prompt of the church's own for the card** (`config/make-card.prompt.md`): compare it with `tools/make-card/prompt.md`, which has a new blank, `$art`.

From now on:

- **When a person chooses one of the options,** make it the sermon's with that option's own file, and record the yes. It is the answer to your question, so `--seen` is not needed for it. Any other file, such as a smaller copy from an email, is asked about afresh. Take out a note of yours that `--seen` is needed.
- **But for a week whose cards were made before the update,** the first choice of another option is refused, also when you ask after the update. Run `uv run kit next` after `uv run kit set`, not before it, and pass again; or pass with
  `--seen` once the person has seen that card. Keep your note until that week has its yes.
- The picture you send with the card shows it beside what it was begun from too, marked as such.

Know: a church with no flow that makes a card passes all of that over. Your own safety check may ask the owner for a second yes to an update:
[Updating](docs/updating.md#when-your-agent-asks-whether-the-update-is-really-meant) says how to compare it with what was released.

Leave alone: the designs that code fills, the collection, and the cards that are published.

### What changed

- **The week's job no longer tells an agent to bring in a picture file.** The art is the agent's to make: drawn in the card, or brought in as a file, which is checked, and where it is from written down, as before.
  `picture` under `[card]` has the values it had.
- **The job, the guide and the commands no longer say what should vary or stay the same.** Nothing says any more that a card is one of the collection over again, or that two options are one card.
- **`design/language.md` begins nearly empty** in a new church. The kit put headings there.
- **To choose an option that the question offered no longer counts as a change after it.** `kit pass` refused the yes that was the answer. Anything else is still asked about afresh, also a card made or kept after the question, and one with a letter changed. `kit next` puts the question
  anew when another card is there to choose from.
- **A script of the church's own may hand in the whole card as a finished picture:** `uv run kit design picture FILE --for SERMON --whole`. The kit says that it could not read the words and so checked nothing, and it goes to the person's yes as any card does.
- **The card is shown beside what it was begun from,** and "and made into another" is not said any more: the kit only knew what a card was begun from.
- **A note says which option it is about,** and the notes on every option are given. Those on the first alone were.
- **A card on which a person changed a letter or a digit is told from the agent's more often,** and then joins the collection alone. In small type it can still be missed. A small copy of one of two options too alike to tell apart joins alone.
- **A pause that asks about something else and only mentions the card** is not taken for the yes to it.
- **The kit's plain card and the starting point Modern** keep their lines clear of a title's tail in a font whose letters reach low.
- **A `#` that is missing in a template** is said to be that.
- **`uv run kit setup website --yes`** speaks of a key, and of saving, only when it made or wrote something. Its guide says to look also that nothing is unsent.
- **`uv run kit design status`** says so where no flow makes a card. `uv run kit update` names `kit migrate`. `expects` on a step is told where it belongs, and a flow that cannot begin a sermon is told of `plan`.
- **[Updating](docs/updating.md)** says what to do when a version is skipped, and where a weekly card's old yes went. [The church's look](docs/design-language.md#to-try-a-card-with-no-recording) says how to try a card with no recording.

## 0.8.3: a weekly card from a collection that grows, and no longer from one design (December 2026)

### What a church has to do

**A church on 0.8.2** has little to do:

1. **Update:** `uv run kit update`, then `uv sync` with the extras the church uses.
2. **Run `uv run kit migrate` once.** Where the card is made new each week, the card template the church had and the cards it chose become the first of its **collection**. Nothing is lost, and nobody is
   asked again.
3. **Take it in, then `uv run kit version --read`, and save** with `uv run kit save "Take in ChurchKit 0.8.3"`.

Slides, a bulletin or a card that code fills keep their design, their yes and their lock. A token with Contents alone is enough for this version.

**A church still on 0.7 or 0.6** makes the move first, as the entry of [0.8.0](#080-everything-the-church-keeps-in-a-repository-of-its-own-december-2026)
and [Updating](docs/updating.md#moving-from-07-to-08) say.

### For the church's agent

Do now:

- **`uv run kit migrate`, then `uv run kit design show card`:** look at the church's collection. The kit moved files, and **did not change the church's words about them. Put those right by hand, also in
  `design/language.md`**, which goes into every week's job: `design/templates/card.typ` and `design/examples/` are in `design/collection/card/` now, and no week has to begin at a base card. Look in `agent/` and your
  flows' notes too. A person's own words stay as they are.
- **Read "Made new each week" in `docs/design-language.md`** where the card is. Does "Settled" in `design/language.md` say what stays, and what is free to differ? If not, ask.
- **If `uv run kit design status` says "DO THIS FIRST",** make two or three sketches, show them, and keep the ones the church likes.
- **A prompt of the church's own for the card** (`config/make-card.prompt.md`): compare it with `tools/make-card/prompt.md`, which has two new blanks, `$vary` and `$recent`.

From now on, each week:

- **You begin the week's card:** `uv run kit design week card SERMON --from WHAT`, one of the collection, `blank`, or a starting point. The job does not put one there.
- Keep whatever the church's words settle. Vary what they leave open, such as the picture, the arrangement, and the ground where the church has not fixed it.
- The yes is to the week's card, and there is no other: `uv run kit pass SERMON STEP --by WHO --note "what they said"`. The card then joins the collection by itself. When the person chooses
  another option, first `uv run kit set SERMON picture PATH` with that option's picture: the one they chose joins, and no other. Send the picture of it beside the last few when you ask.
- A dark card in the church's own colours: `#let ground = color("bg", on: "dark")`, then `ink("text", on: ground)` for words and `color("accent", on: ground)` for lines.

Know:

- **When something takes days,** such as a church's answer, save without `uv run kit version --read`, and run that when it has come.
- **Two things that 0.8.2 asked you to look at need an owner who is signed in:** the address of the privacy policy at Meta, and the older keys at GitHub. If you
  cannot sign in, ask the owner to look, with the address to open and what to look for, and write in `agent/setup.md` that you asked. Neither holds this version up.

Leave alone: the designs that code fills, and the cards that are published.

### What changed

- **What is made new each week has no one design any more, and no lock.** It is made from the church's look in words and its collection: every card that got its yes, with what drew it, its picture and where that is from, and what was said; sketches the church liked; and what it had before. Each is said for what it is. The
  collection grows by itself. `uv run kit design show card` shows it, `design sketch` makes a card for no sermon, `design keep` keeps one the church likes, and `design drop` takes one out.
- **A week begins from any of the collection, from a blank file or from a starting point.** It began as a copy of one template, whose yes nothing spoke of.
- **The card is seen beside the last few that were approved,** in `design show card --week` and at the approval. A card that is one of the collection over again, or two options that are one card, are said to be that. Neither is
  refused: the checks judge whether a card can be read, and never whether it is like another.
- **An option drawn without a picture of its own counts.** It was left out without a word. The person hears how many cards there are.
- **A card that a check refused is said to wait** by `uv run kit next`.
- **`uv run kit design show bulletin --week`** ends, for a bulletin made new each week. It went on for ever.
- **A template can draw in the church's dark colours.** `color(...)` and `ink(...)` take `on:`, which is `"light"`, `"dark"` or the colour behind, and give the church's colour for that ground.
  `design.colors.dark` can be read. A card turned dark was refused for its contrast. The starting points Classic, Magazine and Side panel turn dark by one line.
- **A line that the card draws through words, or against them, is noted,** and so are two lines of words that nearly touch, such as a passage under the tail of a title's y. Neither is a fault.
- **`design status`** no longer says "DO THIS FIRST" to a church whose flows make the card with a tool of their own.
- **[Updating](docs/updating.md#take-in-a-newer-version)** says what to do when something takes days, or needs an owner who is signed in.
- **`uv run kit setup website`:** by hand, the privacy page comes before the renaming. A set-up that stopped after the renaming still turns issues on. Keys that GitHub hides are not counted as none. What says to
  make a new key says to pull first.
- **`uv run kit migrate`** changes a tool's old name only in the kit's own remarks, and leaves what the church wrote of its past.
- **`uv run kit pull`** takes a new file that was given to git and not saved, in a folder that was moved on GitHub.
- **`uv run kit check`** finds two more faults in a page template of the church's own, and one that shows only on a real sermon is said plainly when the website is made.

## 0.8.2: what the moves to 0.8 found (December 2026)

### What a church has to do

**A church on 0.8.0 or 0.8.1:**

1. **Update:** `uv run kit update`, then `uv sync` with the extras the church uses.
2. **Run `uv run kit migrate` once.** It moves nothing now. It puts the tool's new name in the remarks of a settings file that still said the old one, if there is such a file.
3. **A church that posts to Facebook with an app of its own** (`way = "token"` in `config/facebook.toml`, or a tool of its own that posts with a token) looks today at the address of the app's privacy
   policy. If it is `PRIVACY.md` in the church's own repository, nobody can open it since that repository is private, and Meta asks a live app for one that
   anyone can open. [The privacy page](docs/providers/facebook.md#the-privacy-page) has the few steps: a small public repository called `policy`, and one field at Meta, which
   a person signed in to Facebook changes.
4. **A church that had its look in words** before 0.8 (it used the tool `slide-designed`) makes a card of its own from them before the next
   sermon's card: until then each week's begins from the kit's plain one. `uv run kit design status` says whether this is so, and what to do.
5. **Take it in, then `uv run kit version --read`, and save** with `uv run kit save "Take in ChurchKit 0.8.2"`.
6. **A church whose own repository was renamed** may have an address on that repository's page on GitHub that nothing answers at. `uv run kit setup website --yes`, where an
   owner is signed in, mends it. **That command also makes the website from the folder it is run in, and sends it.** So first `uv run kit pull`, in a folder with nothing
   unsaved (`git status --short` prints nothing): an older copy would put an older website up, and a change that is not saved would be public. It can wait, since only those who are
   let in see that address.

A token with Contents alone is enough for this version.

**A church still on 0.7 or 0.6** makes the move first, as the entry of [0.8.0](#080-everything-the-church-keeps-in-a-repository-of-its-own-december-2026)
and [Updating](docs/updating.md#moving-from-07-to-08) say. This version comes with it, and points 3 and 4 are steps of that guide.

### For the church's agent

Do now:

- **Facebook with `way = "token"`, or by a tool of the church's own with a token:** open the address of the app's privacy policy signed out of everything. If it does not open, follow "The privacy page" in
  `docs/providers/facebook.md`. The page's line for questions must not lead to the church's own repository. Where the new repository has been made
  already, look only that Meta has its address and that the app is still live.
- **`uv run kit design status`.** If it says "DO THIS FIRST", make the church's card from its words and examples, show it, and get the yes, before the next
  sermon's card.
- **`uv run kit migrate`, then `uv run kit check`.** The check now finds what would stop the website: a logo, a template or a stylesheet that is not there.
- **Older keys.** If `kit setup website` turned keys on for the church's organisation, every older key there works again. Look under
  **Settings**, **Deploy keys**, of each of its repositories. One that may write and that nothing needs: ask the church, and have it deleted.
- **A dead address on the church's own repository's page** (`...github.io/church-kit`), after a renaming: `uv run kit setup website`, where an owner is signed
  in, lists it, and `--yes` mends it. **`--yes` also makes the website from that folder and sends it:** first `uv run kit pull` there, with nothing unsaved
  (`git status --short` prints nothing), or an older or unsaved website goes up. Only those who are let in see the address, so it can wait.

Know:

- The church may name colours of its own under `[colors]`. If a note of yours says that this stops the website, take it out.
- `uv run kit design week card SERMON` keeps a week that was begun, and says so. `--again` begins it afresh.
- `uv run kit send website` from your machine wants `--way git-push` or `--way token`. The Action needs nothing chosen.

Leave alone: how the website is sent, and everything the move did.

### What changed

- **A colour name of the church's own stops nothing.** The guide allowed one under `[colors]`; the website stopped on it, and `kit check` was silent. The website passes over it now.
- **`uv run kit check` finds what would stop the website** in its settings, its look and its page templates, so a save stops and not the Action after it. Making the website
  stops on the same things before it takes the last one away.
- **A look in words is not taken for a card.** `kit migrate`, `kit design status`, `kit check` and the week's own job say when the church has no card of its own to begin from, and what
  to do. The job no longer calls the kit's plain card the church's. The person who approves is told as well.
- **`uv run kit design week`** says when it keeps what the week has, and has `--again`. A copy of the plain card that nobody changed makes way for the church's own by itself.
- **The privacy page of a Facebook app** has a repository of its own, in the [Facebook guide](docs/providers/facebook.md#the-privacy-page), as a step of the move before anything is
  renamed or private, and in what `kit setup website` and a refused `kit save` say.
- **`uv run kit setup website`** names the older keys that work again when keys are turned on, keeps issues on where the church's repository had them on and gives its name away, and
  leaves no dead address on the church's own repository's page.
- **A finished set-up reads as one:** `kit provider github-pages`, `kit providers` and `kit send website` no longer ask for a way to be chosen.
- **`uv run kit version --read` waits for the move.** An older kit's last message goes from the update to that command, and never names `kit migrate`.
- **`uv run kit migrate`** names a font that has no file, writes `design/language.md` without empty headings round the church's words, keeps the blank line in `church.toml`, and
  puts right a settings file's remarks that say `sermon-index` or `send`.
- **`uv run kit design take`** asks for a font's licence once, and not for every weight.
- **`uv run kit pull`** takes a new file that somebody saved in a folder the move emptied, where it refused.
- **A reading of the fonts that fails on a busy machine** is tried again, and then said plainly. It could end `kit go` with a raw error.
- **The guide of the move** ([Updating](docs/updating.md#moving-from-07-to-08)) says what a church on 0.7 or older sees and in which order, that git needs a name before the update,
  which pages change, that GitHub stops serving pages from the church's own repository, and that an address of the church's own is not away at all.

## 0.8.1: what the first church through the move ran into (December 2026)

### What a church has to do

**A church on 0.8.0** has almost nothing to do:

1. **Update:** `uv run kit update`, then `uv sync` with the extras the church uses.
2. **Take it in, then `uv run kit version --read`, and save** with
   `uv run kit save "Take in ChurchKit 0.8.1"`.

Nothing to migrate, no setting to change, and nothing for a person to do. A token with Contents alone is enough for this version.

**A church still on 0.7 or 0.6** makes the move first, as the entry of [0.8.0](#080-everything-the-church-keeps-in-a-repository-of-its-own-december-2026)
and [Updating](docs/updating.md#moving-from-07-to-08) say. This version comes with it, and asks for nothing more.

### For the church's agent

Do now:

- **Look for what starts the work outside the repository:** a schedule, a saved instruction or a memory in your own product, on each
  machine. Where one says `git pull`, put `uv run kit pull`. `git pull` cannot read the private repository on a machine that has only a
  token, so a weekly start that begins with it stops there. `kit` cannot see those for you.

Know:

- **`uv run kit pull` no longer refuses a file that is the same on both sides.** If `agent/hurdles.md` or your notes say to merge by hand
  with git then, take that out. When it does refuse, it names files that differ: up to five, and how many more there are.
- **`live: not known` says why.** Where it says that the website could not be reached, that is about your machine and not about the page:
  have it allowed to reach the website's address, or look in a browser.
- **A save that is refused for a workflow** says two ways out: the token's permission, or that one file sent ahead by a machine where an owner is
  signed in (`docs/providers/github.md`, "A change to a workflow").
- **Never force a push,** also not to take a stray file out of the website's repository: `docs/fixing-things.md`, "A machine saved to
  the website's repository".

Leave alone: everything the move did. Nothing of it is done again.

### What changed

- **`uv run kit pull` brings in a file whose contents are the same here and on GitHub,** also when it came to be so in several steps.
- **What an older kit's update settled is not asked again.** The update of a kit older than 0.8 joins two histories. When something else had been
  saved to GitHub meanwhile, `kit pull` made that join a second time: it refused over a file that nobody had changed there, or could take the
  kit's copy of a file where the update had kept the church's. Now the join stays as it was made. The same holds for a save by `git-push`.
- **A refusal of `kit pull` names the files that differ,** and only those: up to five, and then how many more there are.
- **`uv run kit show SERMON` tells apart** a website that this machine could not reach, one that did not let it in, an answer that is not the
  website's, and a page that is not there yet.
- **A save refused for a workflow says so by `git-push` too,** with both ways out.
- **The guide of the move** ([Updating](docs/updating.md#moving-from-07-to-08)) says how step 4 is done on an owner's computer, what the way
  by hand costs, what leaving the fork network loses, that an owner's `gh` can make the repository private once the fork is left, and
  that schedules outside the repository have to be changed.
- **Taking something out of the website's repository** is an ordinary change now, in [Fixing things](docs/fixing-things.md#a-machine-saved-to-the-websites-repository).
  The guide told people to force a push.
- **A few messages say what to do next:** `kit design take` says where a font's licence is and what to call it, and `kit setup website` says what to do where
  nobody is signed in to GitHub.

## 0.8.0: everything the church keeps, in a repository of its own (December 2026)

### What a church has to do

This version asks for a move, once. It takes about an hour, and [Updating](docs/updating.md#moving-from-07-to-08) has
every step in order, for the church's agent to follow by itself:

1. **Take 0.8 in** with the `uv run kit update` you have, and `uv sync` with the extras the church uses, and `--extra services` with
   them on the machine that makes the sermons' pictures.
2. **Move the data, and the church's look:** `uv run kit migrate --dry-run`, then `uv run kit migrate`, on the machine that has the
   recordings. Until that is done nothing else works on the data. Nothing is posted again, and nobody is asked again.
3. **Give the website a repository of its own:** `uv run kit setup website`. It says first whether the address stays as it is, or
   changes from what to what.
4. **Make the church's own repository private.** An owner does this in GitHub's settings.
5. **Save once:** `uv run kit save "Move to ChurchKit 0.8"`.

On every other machine: `git pull` (a kit older than 0.8 knows no `kit pull`), `uv sync`, `uv run kit migrate`. Where the church's
own repository was renamed, tell git first: the guide says how.

**If the church saves by a token** (`way = "token"` in `config/github.toml`): until now, the first save after an
update could send any file lying in the church's folder that git did not know, also one outside the folders that are
saved. Look whether your repository has a file in it that should not be there: step 3 of the guide has the command. From 0.8 only what `paths` names is
sent.

### For the church's agent

Do now:

1. **The move, step by step,** from [Updating](docs/updating.md#moving-from-07-to-08), when nobody else is working on a sermon. Two
   things are a person's: the yes to the website's new repository, and the owner's two settings on GitHub. Give those one at a time.
2. **`uv sync --extra services`,** with the machine's other extras, where sermons' pictures are made: the bulletin's programs draw them
   now. A sermon's picture is called its card.
3. **Read `work/_kit/moved-to-format-3.md`.** If anything stands under "Not expected", tell the church.
4. **The church's look is in `design/` now.** Run `uv run kit design status`, read `docs/design-language.md`, and put right what
   `kit migrate` named: a tool of the church's own that says `branding/` or `slide-plain`, a font with no file (`uv run kit design take`).
5. **Read `AGENTS.md` again:** what you may change, where things are and what is private have changed.
6. **What the church made itself** and says `places`, `bounds`, `altered` or `published` goes on working. Write the new names when you
   next change it (`docs/custom.md`).
7. **If it prints a bulletin,** that looks different. Run `uv run kit make bulletin --example`, and show the church. A block of its own
   in Python is written again as a template (`docs/bulletin.md`).

Offer the church:

- A look of its own for its cards, slides and bulletin (`docs/design-language.md`).
- Its songs in a library here (`docs/songs.md`), and an order that services begin from (`docs/orders-of-service.md`).
- What was made sent where it is needed, such as the bulletin to the office's folder (`kit send`).

Know:

- Use `uv run kit pull` in place of `git pull`, when you begin and before you save.
- No transcript is made again by itself. For one that was far too quiet: `uv run kit transcripts --again SERMON`. If the church set
  `batch_size`, decide with it between quicker and more careful.
- A sermon is on the website once its flow's yes is given, also one that plays somewhere already. One taken down leaves at once; to
  make it vanish: `tools/make-website/docs/online.md`.
- `kit join` leaves a sermon's other flows. `--instead` does as before.
- Orders of service and songs are saved too. Change them with `uv run kit set`: what a person changed stays.
- `uv run kit show SERMON` says whether its page is live. Say why you change something: `--note "..."`.

Leave alone: `data/progress/`, `design/approved/` and `agent/kit.json`, once it is there.

### Still to be done from earlier versions

Only what fits the church. The entry it came from says more.

- **`uv run kit check` first.** It names what these versions ask of the settings: a provider's title, a channel to verify, a
  trial post to confirm, a feed.
- **Transcripts,** where the church took in a version before 0.6.7. Mark each that a person corrected by hand:
  `uv run kit transcripts --corrected SERMON`. Then `uv run kit transcripts` lists what older versions left out or made up, and
  `--fix` puts it right. Both fetch the recordings they have to hear and that are not on this machine: with many sermons that takes long,
  so ask first, or name one sermon.
- **Two rules in `AGENTS.md`** (0.6.9): you are never the voice, and teaching that seems to depart from the creeds is flagged and
  never judged. If a flow, a tool or a schedule of the church's has you write a sermon, a prayer or counsel, tell the church, and
  ask what they want in its place. Tell them of both rules.
- **A tool of the church's own that runs ffmpeg** (0.6.12): use `media.ffmpeg(...)`, and `*media.AAC_CODER` after `"-c:a", "aac"`.
- **Tell the church** (0.7.1), where it transcribed with 0.7.0 or older: the program that finds speech sent usage reports to Microsoft
  while it worked, and the kit has turned that off. What was in them is under 0.7.1 below.
- **A permission for `microsoft.com`** that was given for transcribing (0.7.1): take it back. A way round for saving to GitHub, such
  as a hidden `certifi`, is no longer needed.
- **A sermon that is cut out of a service** (0.7.2): ask about the cut with the words at its ends, which `uv run kit next` gives, and
  not the times alone.

### What changed

**What is kept**

- **A sermon's file holds the sermon.** The work on it, which steps are done and what waits, is in a file of its own in
  `data/progress/`, saved with the rest.
- **Where the recording exists (`media`) and what was posted (`posts`) are two lists.** Each copy says how long it is and
  where the sermon is in it.
- **Every part says who gave it, when, and with which version of the kit,** and every record keeps a history.
  `uv run kit show` prints it, `uv run kit note` adds to it.
- **`uv run kit find --part transcript --before 0.7.1`** lists what an older kit made.
- **A sermon can be on several flows.** `kit join` adds one; `kit leave` takes one away. One that is taken off before
  anybody said yes stays off the website.
- **`public = false` in place of `hidden`; `sermon_bounds` in place of `bounds`; `ai_content` in place of `altered`.**
- **Orders of service are saved with the rest.** `config/data.toml` keeps a type on one machine instead.

**The church's repository, and its website**

- **The church's repository is private,** and `kit save` stops where anyone could read it.
- **The website has a public repository of its own,** with the finished pages alone. `uv run kit setup website` makes it, and asks
  first. A website at GitHub's own address keeps it: the church's own repository takes another name, and the website's the old one.
  A machine that was not told, and still saves to the old name, finds no branch there to save to. `--new-key` makes a new key when GitHub no longer takes the old one.
- **`uv run kit pull` brings in what others saved,** also where a machine has only a token. If it is stopped half way, the
  next one puts back what was not saved.
- **`uv run kit update --to VERSION` takes one version,** and the church's repository no longer has to be a fork.
  `uv run kit next` says once a day when a newer one is out: `look_for_updates = false` turns that off, and `hold` keeps a
  version.
- **`uv run kit show` says whether a sermon's page is live,** and since when.
- **A save by token** sends many files at a time, only what `paths` names, and says what to do when somebody else saved at
  the same moment. A save by git leaves the files whole when both changed the same line.

**Make and send**

- **`kit make` and `kit send`,** and `send` as a step: the website, a bulletin, slides or a video, to GitHub Pages, a folder, a
  Drive or an email. The website is made again first when something changed since it was made. Where a person said yes to it in
  a pause between the two, only what they saw goes: otherwise they are asked again. One that has lost most of its sermons is not
  sent without `--fewer`.
- **Names:** the tool that saves the church's work is `save`, which was `send`; the website is the tool `make-website`, which was the
  product `sermon-index`; `kit build` is `kit make website`. `custom/products/` is no longer read: make a tool called
  `make-...`.

**The church's look**

- **One folder, `design/`, holds how everything looks,** and the sermon's card, the slides, the bulletin and the website all read it.
  Colours, fonts and the logo are said once. `uv run kit migrate` moves `[branding]`, the bulletin's look and the slide tools'
  settings there, and every page of the website comes out as it did. [The church's look](docs/design-language.md) is the guide.
- **A design is checked by the kit and approved by a person, once.** After that code fills it each week. When a design was changed
  since the yes, or a week does not fit it, the kit's plain one is made in its place, and the church is told which it has, as soon as
  the week's words are known. A machine too busy to draw stops the step, which is run again: it does not get the plain one.
- **What a yes is asked for has been measured.** Words are refused where they could not be read over the brightest or the darkest part of
  where such words stand, and a card is tried over a white and a black picture. So are words that are shrunk, squeezed, cut off, upside
  down or mirrored.
- **Letters that no font here has,** such as Korean, Chinese or Arabic, are not drawn as empty boxes. The step stops and says which, and
  `uv run kit check` warns beforehand.
- **`ink("muted")` in a template** gives the church's colour for words where it can be read, and the nearest that can where not.
  `uv run kit check` says which colours were passed over.
- **How full the fullest slide is,** and how tall its words are, is said with `uv run kit design show slides` and at the yes, for the person
  to judge. A yes right after a clean showing takes a moment.
- **Any item can be made new each week instead,** by the agent, through the same checks, with that week's yes:
  `uv run kit design way ITEM weekly`. The card is made so out of the box.
- **Six looks to begin from,** each a card, slides and a bulletin that go together: plain, classic, modern, magazine, side-panel and
  three-fold (`uv run kit design starts`).
- **Slides are pictures in the church's design,** 1080, 1440 or 2160 high, as a folder of pictures, a PDF and a PowerPoint file. A
  word is mended in the data, and the slides are made again. The person who approves is told so the first time.
- **The week's picture for a card** comes in by `uv run kit design picture`, which writes down its source and licence and checks its
  size. The words over it are checked too. `--trim` cuts a frame off a picture, here and in `uv run kit design take`.
- **`slide-plain` and `slide-designed` are one tool, `make-card`.** A flow with the old names goes on working. The card is saved as
  `card.png` in the step's folder, which was `slide.png`.
- **Two more fonts come with the kit,** Bebas Neue and Anton, beside EB Garamond and Figtree.
- **A series on the card** is a piece of the church's own, `custom-series`.

**Transcripts, and the recording**

- **A recording is transcribed in order,** each part with the text before it. Fewer lines are lost or garbled, and far fewer full
  stops fall inside a sentence. `batch_size` is now only for a graphics card, and 0, the default, means in order.
- **What is said between the songs of a service** is transcribed: a prayer, a reading, the notices. A few words of a quick song can come in,
  and a short word can still be missed. A service with many songs takes longer.
- **Sentences broken into bits** ("That we. Ought to love.") are read again and put together, and no word is changed. Where many in a row
  stay so, the kit names the place.
- **Where the transcriber repeats itself,** the kit finds it and leaves the repeat out. It is noted in `invented` and can be put back.
- **A very quiet recording is made louder in a copy** before it is transcribed, and the kit says so. The recording is not changed.
- **Before a post you are told** of a long silence, a recording that is far too quiet, an empty channel, two channels that cancel
  each other (one of them is transcribed), and sentences left in bits. It stops nothing.
- **What is said of a sermon's two ends** is right after a song and in a noisy room. A word of the next speaker no longer holds the
  end open. An end that keeps a long song gives the sermon's own words.
- **A transcript made again is compared with the old one.** When much changed (`much`, 5 words in 100), the agent's summary, topics
  and sections are written again, also a summary it gave outside the flow. What a person wrote stays.
- **`uv run kit transcripts --again SERMON`** makes a transcript again. One a person corrected is left, unless `--replace` is given too.
- **Another recording in place of the first** is read afresh and the sermon looked for in it, whoever wrote the
  summary, and you are told the ends a person set before.
- **How long transcribing may take** is said by the machine's processors, before it begins.

**Services and songs**

- **Songs are kept,** each once, with their words, orders and keys. They come from OpenLP or the planning system, are known
  again, and go back to OpenLP as files. Two that may be one are asked about.
- **The bulletin is put together from blocks,** in one of two designs or the church's own, on any paper, flat, folded or
  cut, with templates that can be replaced one at a time. `lyrics` and `passages` in its settings are `songs` and
  `readings`; `kit migrate` moves them.
- **A hymn by its number and first line,** as on a hymn board: `songs = "first-line"`. The kit says which pages of a bulletin come out empty.
- **Hymnal numbers, tunes, directions, responses, several times, who serves,** and what comes before and after a service
  are printed.
- **What was made from an order of service and approved,** the bulletin, the slides or what a tool of your own makes, is made
  again and asked about again when what it shows changes, until the day is over.
- **A service can be changed here,** can begin from a saved order (`kit save-order`), and keeps what was sung.
- **A passage such as "Isaiah 54:7-8, 10" or "Psalm 25:4-5, 6-7" has all its verses.** Before, some were lost without a
  word. One that cannot be read is said, with how to write it. A sermon's passage with other words beside the reference has
  a caution in `uv run kit check`.

**Put right**

- A flow file with a mistake in it no longer marks the sermons on it as finished.
- The same recording handed over again no longer makes the kit forget where the sermon is in it.
- `kit use` works on a sermon that has finished.
- Where git has been given no name, `kit pull` and `kit save` work as `kit update` does.

## 0.7.3: small repairs to asking about a cut (December 2026)

### What a church has to do

1. **Update:** `uv run kit update`, then `uv sync` with the extras the church uses.
2. **Take it in, then `uv run kit version --read`, and save** with
   `uv run kit save "Take in ChurchKit 0.7.3"`.

Nothing to migrate, and no setting to change.

### For the church's agent

This is about a sermon cut out of a longer recording. If the church cuts none, only take it in.

Do now: nothing, unless `agent/hurdles.md` or your notes say to pass the pause before a cut with
`--seen` after a new name was given. Take that out if everything that is posted or published also
waits for another pause, one that is not before a cut. A question put before the update is still
refused once; `uv run kit next` puts it again.

Know:

- **A new title, passage, speaker or date and the yes to the cut can come in one message,** also
  when the last approval stands beside the cut and not after it. That approval is then asked again.
  Where one pause is all there is, it is still asked again itself.
- **After `uv run kit set SERMON bounds` on a sermon that is cut, run `uv run kit next SERMON` and
  ask with what it says.** Only that puts the question.
- **On the "Sermon:" line, both times are where a sentence begins.** For the last sentence too, give
  the time in front of it, not the time it ends. Your answer is refused with another time, and the
  nearest sentences are named. From a program that reads the sermon (Gemini), the rest of the answer
  is taken: the kit names them too, and where the sermon is has to be given by hand.
- **A sermon under five minutes is not taken from an answer.** The kit says so, with the command
  that gives it by hand.
- **Subtitles or a video from a person are not taken in while a move of an end waits.** Give them
  after the cut.

Leave alone: every flow and every finished sermon that nobody has asked about.

### What changed

- **The yes to a cut is not refused for a new name when another pause asks about it.** Before, that
  other pause had to come after the cut. Now it may stand beside it. Everything that is posted or
  published must wait for it, and two pauses that both let a cut through do not count for each other.
- **`uv run kit set SERMON bounds` no longer says to pass the pause with the words it prints,** which
  `uv run kit pass` then refused. It says to run `uv run kit next` first.
- **The kit says why a reader's answer about where the sermon is was not taken.** Before, it said
  only "not found".
- **A cut stopped just after it was recorded no longer blocks the next move of an end.** The next
  move was refused with "another was given or made since", which was not so.
- **Subtitles or a video given while a move waits are refused.** They would have gone out with the
  old ends.

## 0.7.2: where a sermon is cut, in words (December 2026)

### What a church has to do

1. **Update:** `uv run kit update`, then `uv sync` with the extras the church uses.
2. **Take it in, then `uv run kit version --read`, and save** with
   `uv run kit save "Take in ChurchKit 0.7.2"`.

Nothing to migrate, and no setting to change. No transcript the church has is changed, nor what
the website shows for one.

### For the church's agent

This is about a sermon cut out of a longer recording. If the church cuts none, only take it in.

Do now:

1. **When you ask about a cut, give the words and not the times alone.** `uv run kit next`, and any
   job that works from where the sermon is, now have the last words left out and the first kept at
   the start, and the last kept and the first left out at the end, with their times. Put them in
   the message as they are.
2. **If it says the kit only guessed,** run `uv run kit edges SERMON` before you ask. It hears a
   few seconds around each end, not the whole.
3. **Look at the last sermons you trimmed with `--further`.** Their transcript and subtitles may
   still end with words that were cut off. Tell the church which. When they say so, take the words
   out ([how](docs/fixing-things.md#the-sermon-starts-or-ends-in-the-wrong-place), the last part).

Know:

- An end may fall inside a sentence. The best place is a silence.
- To move an end after the cut, set the bounds again, counted on the longer recording, or with
  `--further` on the sermon as it is. Do not guess at the time: `uv run kit edges SERMON` after the
  cut gives the time of each word at both ends.
- If they say no to moving an end after all: `uv run kit unset SERMON bounds`, before it is cut.
- Keep the longer recording in `work/` until the sermon is posted. With it, moving an end needs no
  transcribing.
- A pause that only lets a cut through is not asked again for a new title, passage, speaker or
  date when a later pause asks about them.

Leave alone: every flow and every finished sermon that nobody has asked about.

### What changed

- **A sermon can end inside what Whisper joined.** Whisper wrote "Amen." and the thanks of the next
  speaker as one sentence across five seconds of silence, and a cut could fall only where a sentence
  ends. New transcripts end a sentence at a silence after a full stop, and not at a pause inside a
  sentence, and no word is timed in a silence. When each word was said is kept in `work/`, and a cut divides a sentence by it.
- **A cut leaves no words that are not in the sound.** Since 0.2.0 (14 December 2026) a cut, and a
  cut trimmed further, kept the whole of a sentence that an end fell inside, in the transcript and
  the subtitles, and lost one that began just before the start. After a further trim the recording
  was not levelled again by itself, nor, in a sermon that had finished its flow, were the subtitles
  made again. Now both are, once the new cut is made, and the data is saved after it. Subtitles or
  a video that a person gave are not: the kit says so, and does not cut before they are taken off.
- **The words at both ends are said before the person is asked,** at the pause and in the agent's
  jobs, and `uv run kit edges SERMON` hears those seconds again.
- **Moving an end is quick.** The cut keeps what it left out, so while the longer recording is in
  `work/` the sermon is cut again from it, longer or shorter, with nothing transcribed or read again.
  It is not cut from there when a person has since given another recording or transcript
  ([where a sermon starts and ends](docs/fixing-things.md#the-sermon-starts-or-ends-in-the-wrong-place)).
- **Fewer needless refusals.** A pause that only lets a cut through is about where the sermon starts
  and stops. A pause with nothing asked after it is still about everything.

## 0.7.1: usage reports to Microsoft turned off, and small repairs (December 2026)

### What a church has to do

1. **Update:** `uv run kit update`, then `uv sync` with the extras the church uses.
2. **Take it in, then `uv run kit version --read`, and save** with
   `uv run kit save "Take in ChurchKit 0.7.1"`.

Nothing to migrate, and no setting to change.

**What was sent, and is now off.** onnxruntime, the library that finds the speech in a recording
before it is transcribed, sends usage events to Microsoft unless it is told not to. The kit did
not tell it, and did not know. This was so in every version of the kit that transcribes with the
library versions it names, from the first (0.1.0, 11 December 2026) to 0.7.0, on each machine that
transcribed and could reach `mobile.events.data.microsoft.com`. The library's own privacy notice
calls them "trace events", collected "with the goal of improving product quality", with a hash of
an identifier made on the machine, and says that custom model metadata is not among them. It does
not list everything that is. From 0.7.1 the kit sets `ORT_DISABLE_TELEMETRY=1` before the library
is loaded, which by the same notice stops the sending, the events and the identifier.

### For the church's agent

Do now:

1. **Tell the church, in a sentence or two, what was sent and that it is off** (the part above).
2. **If you were asked to allow `microsoft.com`** or `mobile.events.data.microsoft.com` for a
   transcription, refuse it, and take the permission back if it was given. Nothing in the kit
   needs it.
3. **A way round for saving to GitHub,** such as `certifi` hidden or a `PYTHONPATH` set for it, is
   no longer needed since 0.7.0. Take it out, from any scheduled task too, save once without it,
   and correct `agent/hurdles.md` and `agent/setup.md`.

Know:

- A recording with no date in its name is asked about whenever a sermon is begun and waiting for
  its recording, on any day. Ask the person which it is. When none waits, a sermon is begun, and
  the kit says that its date is a guess or missing: ask for the date.
- `uv run kit set SERMON bounds ... --further` opens the pause before the cut again. Ask, then
  `kit pass`, then `kit go` trims it.
- A video may take 40 minutes for an hour of sound. Give it no time limit.

Leave alone: every flow and every finished sermon.

### What changed

- **Usage reports are off,** set in one place (`kit/__init__.py`) before anything is loaded, and
  passed on to each program the kit starts. A church that has set the same name itself, in
  the machine's environment and not in `.env`, keeps its own value. The same is done for huggingface_hub, which downloads the Whisper model
  (`HF_HUB_DISABLE_TELEMETRY`), and for deno, which `yt-dlp` runs for YouTube and which asks
  whether there is a newer deno (`DENO_NO_UPDATE_CHECK`).
- **[What leaves the church's machine](docs/how-it-works.md#what-leaves-the-churchs-machine)** is
  a new part of the guide on how the kit works.
- **An undated recording is asked about** when any begun sermon waits for its recording, and not
  only one begun for the day the kit would guess. A sermon begun with a guessed date, or none,
  says so. This question, and the one for a day with two sermons, gives each answer as the
  whole command to type, and `kit go --start` prints it last.
- **Trimming a cut recording further asks first.** The pause before the cut counts as open, and
  neither `kit go` nor `kit do ... --again` cuts until it is passed.
- **The job for a designed slide** no longer says that nobody has written the church's design
  language when `resources/slide-designed/` holds what the church has said.
- **How long a video takes** is given as 10 to 40 minutes for an hour of sound.
- The README and the guides name orders of service beside sermons.

## 0.7.0: work done as soon as it can be, and orders of service (December 2026)

### What a church has to do

1. **Update:** `uv run kit update` (on 0.6.2 or earlier, which has no `kit update`, merge
   by hand the first time: [Updating](docs/updating.md)), then `uv sync` with the extras
   the church uses.
2. **Take it in, then `uv run kit version --read`, and save** with
   `uv run kit save "Take in ChurchKit 0.7.0"`.

Nothing to migrate, and no setting to change, and a sermon that has finished stays finished.
Two things may look different. An approval is asked again when what was approved changes. And
a sermon that waits for approval and can only be read is off the website until someone says
yes; in a flow with no step that publishes, an approved one is off it until every later pause,
such as "file the paper", is passed as well.

To have the kit make its bulletin and its slides for the screen, a church sets up the flow
`service` with its agent: [Orders of service](docs/orders-of-service.md). It needs
`uv sync --extra services`, with the other extras the church uses in the same command.

### For the church's agent

Do now:

1. **`uv run kit flows`, then `uv run kit flows write`.** A line that begins "look at this"
   is about an order that matters and is not written. Put it right with the church.
2. **A church with a `service-planning` provider of its own:** its service's title must be
   "Service planning", and each tool that uses it must name it (`provider = "custom-..."` in
   `config/<tool>.toml`), because the kit now has one too. `uv run kit check` says.
3. **`whole_service = true` on a `read` step:** the `Sermon:` line now takes the sermon's
   first sentence and its last, not the start of what comes after. Read the job afresh.

Offer the church:

- **Beginning a sermon at its date,** when its title is known before Sunday
  ([Early in the week](docs/early-in-the-week.md)), and `needs` for what must be on every
  slide.
- **A bulletin and slides from its order of service,** and the sermon's title, passage and
  speaker taken from it ([Orders of service](docs/orders-of-service.md)).
- **A picture of a sermon's progress:** `uv run kit map SERMON`.

Know:

- `uv run kit next` begins with what to ask people for. Ask for that, and no more.
- When a detail is changed, what shows it is made again, and a pause is asked again. The old
  yes does not count: `uv run kit next` says what changed; show it and ask again. Nothing is posted twice: where a place has the old words, put them right there.
- A recording joins the sermon begun for its day. When the kit asks which sermon is meant,
  ask the person.
- Give `kit go` no time limit: a video or a transcript may take many minutes.
- `at_once = 1` under `[work]` in `church.toml`, if two steps together are too much for the
  machine.
- An order of service has names and the words of songs in it. It stays in `work/`: never
  copy it elsewhere. Never write a song's words from memory, or use the ESV's.
- A sermon that can only be read is not on the website until each pause before the step that
  publishes is passed. `uv run kit show SERMON` says when that is what it waits for.

Leave alone: finished sermons, unless the church asks, and every `after` in its flows.

### What changed

**Flows**

- **A step is done as soon as what it needs is there,** and the kit works out most of the
  order. `after` can be left out where a step needs a piece that another step gives. An
  `after` that is written holds as before.
- **`needs` on a step** says what the church insists on beyond what the tool needs.
- **`uv run kit next` begins with what to ask people for,** in a sentence that can be sent,
  with what waits for each thing and the command that puts it in.
  `uv run kit ask --missing SERMON` asks in the way the church chose.
- **What shows an old detail is made again.** When a title, a passage, a speaker, a date or
  the recording changes before a sermon has finished, the slide, the video and whatever
  else shows it are made again, and an approval of the old one is asked for again. A post is
  never made twice, a person's own work is not replaced, and for a finished sermon
  `uv run kit show` says what still has the old words.
- **A yes counts for what was seen.** The kit says why an approval is asked again. When
  something changes while the question is out, `uv run kit pass` refuses and names what
  changed, until the question is put anew or `--seen` says that the person has seen it. Words a person wrote, and a
  slide or posts made before 0.7.0, are named with the approval when a new title leaves them
  with the old one.
- **A sermon begins at its date.** A recording taken in for that day joins it. The same day
  planned again fills in what is missing. `--another` begins a second sermon that day, and
  `--for SERMON` says which one is meant. A recording whose day is only a guess joins nothing:
  the kit asks.
- **A sermon nobody has approved is not on the website.** Before, one with a title and a
  transcript was shown to be read as soon as anything was saved. Now, while a pause
  before the step that publishes is not passed, or is to be passed again, it is left off until it can be played
  somewhere. A sermon that can be played, one that has finished its flow, and one whose flow
  has no pause are shown as before. A page that is there stays when its sermon is opened again,
  and a command that takes one off says so.
- **Two runs of the kit at once, on one machine, are safe:** a schedule and an agent never do
  the same step twice, so nothing is posted twice, and neither writes over what the other
  wrote. After a run that was stopped, no half-made sound or video is taken for a whole one.
- **`uv run kit set SERMON bounds` on a recording that is already cut is refused,** with how
  to cut it again. `--further` trims the cut recording more, as before.
- **A step that may take many minutes says so as it begins,** with roughly how long, so that
  no agent puts a time limit on it.
- **A redirect in place of GitHub's or Facebook's answer** is named with where it pointed.
- **A connection trusts this machine's own certificates as well as Python's list,** so saving
  goes on working where a network has one of its own.
- **`uv run kit map`** makes a picture, for a phone, of a flow or of where a sermon stands
  in it.
- **`uv run kit go` does two steps side by side** where they are the kit's own programs and
  work on this machine only, such as levelling and transcribing.
- **The example flow `sunday`** begins a sermon before it is preached.

**Types of data**

- **A flow can work on something other than a sermon:** an order of service, or a type of
  the church's own in `custom/types/`. [Data types](docs/data-types.md) shows how.

**Orders of service**

- **A service** is told by its date and its name, with its lines in order. The example flow
  `service` takes one in, adds the words of its songs and passages, makes a bulletin and a
  presentation, and asks for one approval. When the plan changes, both are made and
  approved again.
- **`make-bulletin`** makes a PDF, flat or as a folded booklet. What everyone says is in
  bold. A creed, confession or prayer said together is kept on one page when it fits on
  one.
- **`make-presentation`** makes a PowerPoint file in the church's colours: a slide or more
  for each verse, reading and response, with each song's writers and copyright.
- **What to know before you say yes.** With the approval, `kit next` names each song with no
  words, each shown with no copyright line, and a licence number that is not set. None of
  it stops the work. A tool of your own can add to it with `job.tell`.
- **`words-for-service`** finds the words of passages in the Berean Standard Bible, or the
  King James or American Standard Version.
- **`service-from-planner`, `songs-from-planner` and the provider `churchtrac`** read a
  service and its songs' words from ChurchTrac through its website, and change nothing
  there. **`service-from-a-person`** takes an order of service in any form.
- **`details-from-service`** gives a sermon its title, passage and speaker from the service
  on its date, and gives them again when the service's Sermon line changes. A person's word
  stands, and a sermon that is posted or finished is left as it is.
- **`uv run kit next` mentions a service still to come** that has a sermon in it, when no
  sermon is begun for its date.
- **New libraries,** only with the extra `services`: ReportLab (BSD) and python-pptx (MIT).

**Put right**

- **A sermon is cut out of a whole service at the sentence.** The reader could only mark
  the start of a paragraph, up to a minute away, so the closing prayer could be cut short
  or the notices left in. The website divides a whole service at the sentence too.
- **`import-archive` no longer takes a verse or a hyphened word for a speaker.** A file whose
  name does not fit the pattern gets no speaker, and is listed.

**For a church's own tools and tasks**

- A task's contract can say what `shows` in the thing it makes. Left out, a church's
  own step is done once, as before; with `shows`, it is done again when one of those pieces
  changes ([Make your own](docs/custom.md#done-again-when-something-changes)).
- A program can say "not yet" (`runner.NotYet`) when what it works from has not come. The reason stays
  in `work/`.
- A task's `scope` can be a type, and a task that begins records says which type with `on`.

## 0.6.12: a video that never finished (December 2026)

### What a church has to do

1. **Update:** `uv run kit update` (on 0.6.2 or earlier, which has no `kit update`, merge
   by hand the first time: [Updating](docs/updating.md)), then `uv sync` with the extras
   the church uses.
2. **If a video, a cut or a levelling is stuck now,** stop it and run the step again: the
   next part says how.
3. **Take it in, then `uv run kit version --read`, and save** with
   `uv run kit save "Take in ChurchKit 0.6.12"`.

Nothing to migrate, and no setting to change.

### For the church's agent

With ffmpeg 9.1, `make-video`, `cut-recording` and `level-audio` could run for ever on
some recordings when they wrote AAC sound, the kind in a video or an `.m4a`. ffmpeg kept a
processor busy, wrote almost nothing and gave no message.

Do now: see whether an ffmpeg started by the kit is still running from before this update
(`ps aux | grep ffmpeg`). It is stuck if the file it writes, the last name on its line, has
stayed the same size for several minutes. Stop that one, and only that one: `kill` and its
number, then `kill -9` and its number if it is still there, since a stuck ffmpeg may ignore
the first. Then run the step again: `uv run kit do SERMON STEP`. If you moved to another
version of ffmpeg, or worked round this in some other way, you can go back to the kit's
own step.

Check: anything in `custom/` that runs ffmpeg. If it writes AAC, add `*media.AAC_CODER`
after `"-c:a", "aac"`, and run it with `media.ffmpeg(...)`, which stops an ffmpeg that is
stuck.

From now on, when a step says "ffmpeg got stuck", it has been stopped and what it left
half made is gone. Run the step once more. If it says so again, install another version
of ffmpeg, and tell the church what you did. An ffmpeg that is only slow is left to finish.

Leave alone: recordings and videos already made. They do not need making again.

### What changed

- **`make-video`, `cut-recording` and `level-audio` ask ffmpeg for AAC in a way that
  always finishes** (`-aac_coder fast`). The bitrates are as they were.
- **The kit stops an ffmpeg that has got stuck:** one that is still running but has got no
  further for two minutes, by its own report and by the file it writes. The half-made file
  is removed, and the step fails with a message that names the version of ffmpeg.
- **When ffmpeg fails or a recording cannot be read,** the step says why, without the lines
  of Python that used to follow.
- The guide [Make your own](docs/custom.md) says how a tool of the church's own
  runs ffmpeg.

## 0.6.11: transcribing keeps to a container's processors (December 2026)

### What a church has to do

1. **Update:** `uv run kit update` (on 0.6.2 or earlier, which has no `kit update`, merge
   by hand the first time: [Updating](docs/updating.md)), then `uv sync` with the extras
   the church uses.
2. **Take it in, then `uv run kit version --read`, and save** with
   `uv run kit save "Take in ChurchKit 0.6.11"`.

Nothing to migrate, and no setting to change.

### For the church's agent

Do now: nothing beyond taking it in. Without a graphics card, `transcribe` uses the
processors it is really allowed, up to 16 threads. In a container limited to fewer
processors than its host, it no longer starts a thread for each of the host's, so it is
likely to finish sooner there. Elsewhere nothing changes. Leave alone: transcripts
already made. They do not need doing again.

### What changed

- **`transcribe` counts only the processors it may use** when it chooses its number of
  threads: those the process may run on, and no more than a container's processor limit,
  rounded up. Before, it counted every processor of the machine underneath.

## 0.6.10: faster transcribing on the processor (December 2026)

### What a church has to do

1. **Update:** `uv run kit update`, then `uv sync` with the extras the church uses.
2. **Take it in, then `uv run kit version --read`, and save** with
   `uv run kit save "Take in ChurchKit 0.6.10"`.

Nothing to migrate, and no setting to change.

### For the church's agent

Do now: nothing beyond taking it in. Without a graphics card, `transcribe` now uses the
machine's processors, up to 16 threads, so a machine with more than four is likely to
finish sooner. Leave alone: transcripts already made. They do not need doing again.

### What changed

- **`transcribe` chooses its number of threads:** one for each processor, up to 16.
  Before, it used 4. The guide [Every tool](docs/tools.md) says how long it takes.

## 0.6.9: the agent is never the voice, and flags teaching outside the creeds (December 2026)

### What a church has to do

1. **Update:** `uv run kit update` (on 0.6.2 or earlier, which has no `kit update`, merge
   by hand the first time: [Updating](docs/updating.md)), then `uv sync` with the extras
   the church uses.
2. **Take it in, then `uv run kit version --read`, and save** with
   `uv run kit save "Take in ChurchKit 0.6.9"`.

Nothing to migrate, and no setting to change.

### For the church's agent

Do now: read the first two rules under "Rules that must not be broken" in `AGENTS.md`,
and [What We Confess](https://solafide.dev/what-we-confess/), which they come from. They
bind you from now on:

1. You are never the voice. A person decides, and you serve. Asked for a sermon, a prayer
   for the church, a word of counsel or a ruling on doctrine, decline, say why, and offer
   the help you can give with the person driving.
2. When a sermon you are working on seems to depart from the historic creeds, tell the
   person the church set you up with, privately: the exact words, which creed, and that
   it is a flag for the elders to weigh and not a verdict. Then carry on with the work.
   The rule says what never to flag.

Check: whether any flow in `flows/`, anything in `custom/`, or anything you do on a
schedule has you write a sermon, a prayer or counsel. If so, tell the church what the
rule now says and ask what they would like in its place. Do not remove it yourself. Then
tell the church about both rules in a few plain sentences.

Leave alone: sermons already done. Do not go back through them looking for something to
flag, and do not write their summaries again. Never write a flag in the repository, not
even in `agent/`: it is public.

### What changed

- **Two rules in `AGENTS.md`, from What We Confess.** A church's agent is never the
  driving voice in its ministry, and it flags teaching that seems to depart from the
  historic creeds, as a flag and never a verdict.
- **Summaries and posts say what was taught as it was taught.** The prompts of
  `read-transcript` and `write-posts` now say not to correct it, soften it or remark on
  it. A church with a prompt of its own for either keeps its own.
- **Set-up reads the church's statement of faith,** and says in a sentence which churches
  the tools are made for.
- **Guides:** [Working with an AI agent](docs/ai-agents.md) has a new part, "What an agent
  will not do, and what it will tell you"; [Start here](docs/start.md), stage 5, and
  [Make your own](docs/custom.md) follow the rules.

## 0.6.8: every command tells the church's agent what it has still to take in (December 2026)

### What a church has to do

1. **Update:** `uv run kit update` (on 0.6.2 or earlier, which has no `kit update`, merge
   by hand the first time: [Updating](docs/updating.md)), then `uv sync` with the extras
   the church uses.
2. **Take it in as before, then `uv run kit version --read`, and save** with
   `uv run kit save "Take in ChurchKit 0.6.8"`. Besides the version, `--read` now
   records which entries of `agent/decisions.md` the church's agent has read, in a new
   file, `agent/decisions-read`. Until then every command says that nothing records it.

Nothing to migrate.

### For the church's agent

Do now: take this version in as AGENTS.md says ("Know which version you are
on"), and when every step is done run `uv run kit version --read`, and save. From now on
every `kit` command begins by printing what you have still to take in: this part of each
version's entry, oldest first, and each entry of `agent/decisions.md` not yet marked as
read. Read those entries: they are how a person, another agent or the people who
maintain ChurchKit tell you what they did in this repository. The first time, nothing
records which entries you have read, so read the whole file.

A decision you write yourself is shown to you too, until you run
`uv run kit version --read` after saving it.

Check: `uv run kit save`, and the flow's step that saves, now send nothing while
`uv run kit check` finds an error, such as a settings file that is not valid TOML. If a
save is refused, put right what it names, and save again.

Leave alone: `agent/kit-version` and `agent/decisions-read`. Only
`uv run kit version --read` writes them, and never only to quiet the notice.

### What changed

- **Every `kit` command says first what the church's agent has still to take in.** Each
  version's entry in this changelog now has a part "For the church's agent": what to do
  now, what to check, what to leave alone, written to the agent. While the kit is newer
  than the version the church took in (`agent/kit-version`), every command begins with
  those parts for each version between, oldest first, and then does its work as before.
  It stops when `uv run kit version --read` records the version. An agent that notices an
  update needs nobody to tell it what to do. ([Updating](docs/updating.md#after-an-update-what-changed))
- **Work someone else did in the repository is shown the same way.** Each entry of
  `agent/decisions.md` not yet marked as read (a person's, another agent's, or one the
  people who maintain ChurchKit wrote while taking a version in for the church) is
  printed by every command until `uv run kit version --read` marks it, in
  `agent/decisions-read`. Nothing is kept on one machine, so it holds for every agent.
- **It is said where it does not get in the way.** The notice goes to the error stream,
  so what a command prints for a script is unchanged, and it is never printed where CI
  runs (`CI` or `GITHUB_ACTIONS` set), so the website's run stays quiet. `KIT_QUIET=1`
  silences it for a script of the church's own. Nothing it reads can stop a command.
  `uv run kit version` prints the same, in full; `uv run kit next` no longer prints its
  own line about the version, and `uv run kit check` still warns.
- **Nothing is sent while `kit check` finds an error.** `uv run kit save` and the flow's
  step that saves (`send`) now run the whole check first, where before they looked only
  for something private. A settings file edited by hand and left as TOML that cannot be
  read was sent, and the website's run failed on it; now the save says which file and
  where, and sends nothing. ([Saving the work](docs/saving.md))
- **Guides:** AGENTS.md, "Know which version you are on", and
  [Updating](docs/updating.md) are written around the notice;
  [The agent's notes](agent/README.md) describes `agent/decisions-read`.

## 0.6.7: a made-up line put back, and only the right ones taken out (December 2026)

### What a church has to do

1. **Update:** `uv run kit update` (on 0.6.2 or earlier, which has no `kit update`, merge
   by hand the first time: [Updating](docs/updating.md)), then `uv sync` with the extras
   the church uses, and send it with `uv run kit save "Take in ChurchKit 0.6.7"`.

Nothing else. A church that has not yet run `uv run kit transcripts --fix` since 0.6.6
does it as 0.6.6 says; it finds the same lines.

### For the church's agent

Nothing to run beyond the update. If 0.6.6's `uv run kit transcripts --fix`
has not been run here, run it now, and save; it finds the same lines.

When a line was left out as made up and the preacher really said it:
`uv run kit transcripts SERMON --put-back` lists the lines left out, and
`--put-back "LINE"` (its words, or its time, `12:34`) puts one back where it was. Do not
edit the transcript by hand for this: that makes it a person's.

### What changed

- **A line left out as made up can be put back.** `uv run kit transcripts SERMON
  --put-back` lists the lines left out of a sermon's transcript (`invented`), with their
  times; `--put-back "LINE"` (its words, or its time) puts one back where it was. The
  transcript stays the kit's, and the line is not taken out again.
  ([Fixing things](docs/fixing-things.md#words-missing-from-a-transcript))
- **An older transcript's well-known line is taken out only where the filled words are.**
  Until now a line counted when its segment came within half a second of a stretch the
  transcriber filled, so a preacher's real "See you next time." could be taken out when
  a sliver of filling only touched its segment. Now the stretch has to reach into the
  segment and to the line itself: the last sentence when it reaches the segment's end,
  the first when it reaches its start, one between when it lies inside. On transcripts
  made by 0.6.5 it finds the same lines as 0.6.6 did, and putting back every line taken
  out restores each of those transcripts exactly.

## 0.6.6: lines Whisper made up are left out (December 2026)

### What a church has to do

1. **Update:** `uv run kit update` (on 0.6.2 or earlier, which has no `kit update`, merge
   by hand the first time: [Updating](docs/updating.md)), then `uv sync` with the extras
   the church uses, and send it with `uv run kit save "Take in ChurchKit 0.6.6"`.
2. **Run `uv run kit transcripts --fix`, then `uv run kit save`.** A transcript made
   since 0.6 may have a line Whisper made up in music or a pause: "We'll be right back.",
   "I'll see you next time.", "For more information, visit www.fema.gov". `kit
   transcripts` lists them from the text alone, and `--fix` takes them out, word for
   word, with nothing fetched and every other word left as it was; it takes a few
   seconds. Each line taken out is kept in the transcript (`invented`), with its times,
   so one that was really said can be put back. A transcript a person gave or corrected
   is left alone. Anything else `--fix` lists to transcribe again is transcribed as in
   0.6.5, by the new transcriber.

Nothing to migrate: `invented` is added as transcripts are made, or by `--fix`.

### For the church's agent

Do now: `uv run kit transcripts`, then `uv run kit transcripts --fix`, and save.
It takes the well-known lines Whisper made up in music or a pause ("We'll be right
back.", "For more information, visit www...") out of older transcripts, word for word,
with nothing fetched (a few seconds). Each line taken out is kept in its transcript,
under `invented`. A transcript you held back from `--fix` because of such a line can be
fixed now.

Check: read each line it lists where it stands. One the preacher really said goes back
with 0.6.7's `uv run kit transcripts SERMON --put-back "LINE"`.

Leave alone: a person's transcript. Never take a line out of a transcript by hand: that
makes it a person's.

### What changed

- **The transcriber leaves out the lines Whisper is unsure of.** Given a stretch of
  music, noise or a pause to read on its own, Whisper writes a line from the captions it
  was trained on. Nearly all of them came from the transcriber's second look at a
  stretch with sound and no words (since 0.6), and on each Whisper is unsure: the line's
  mean log-probability is below -0.45 and its words' mean probability below 0.8, where
  speech, even a mumbled word, is rarely both. Such a line is left out, and noted in the
  transcript (`invented`); a line that repeats itself is left out too. On 14 recordings
  of real services: the well-known made-up lines went from 30 to 1 (the one left was
  said: a preacher's own "We'll see you next time."), and 212 lines were left out, 458 of
  87,192 words, every one a stray "Thank you.", "Okay.", "We'll be right back." or a
  word's fragment. The five test sermons still lose no sentence. No slower.
  ([Fixing things](docs/fixing-things.md#words-missing-from-a-transcript))
- **`kit transcripts` lists the well-known made-up lines in older transcripts,** where
  they stand as a sentence of their own in a stretch the transcriber filled, and `--fix`
  takes them out. A preacher's own "see you next time" is said in the first pass, and is
  not listed. `kit check` notes how many transcripts have them.
- **Guides:** transcribing again is a new first pass, not a correction of the old one:
  where Whisper was unsure (a sound check, noise, a pause) a word or a line can come back
  different. 0.6.5 said "no word is lost"; that is true of the reading for full stops,
  not of transcribing again as a whole.

## 0.6.5: transcripts with their full stops (December 2026)

### What a church has to do

1. **Update:** `uv run kit update` (on 0.6.2 or earlier, which has no `kit update`, merge
   by hand the first time: [Updating](docs/updating.md)), then `uv sync` with the extras
   the church uses, and send it with `uv run kit save "Take in ChurchKit 0.6.5"`.
2. **Run `uv run kit transcripts --fix`, then `uv run kit save`.** A transcript made by
   0.6.3 or 0.6.4, whether new or transcribed again with `--fix`, may run on for a minute
   or more without a full stop or a capital. It is now listed, from its text alone, and
   transcribed again. Without `--fix` it lists them first; `--fix` alone fetches each
   recording once. A church that took in 0.6.3 or 0.6.4 and transcribed with it should
   do this; one whose transcripts are older is measured for words missing as before. On a
   graphics card a sermon takes about a minute; a run that is stopped carries on where it
   stopped. A transcript a person gave or corrected is left alone, as before.

Nothing to migrate: `punctuated` is added as transcripts are made.

### For the church's agent

Do now: `uv run kit transcripts` lists transcripts that run on for a minute
without a full stop; `uv run kit transcripts --fix` transcribes them again (about a
minute a sermon on a graphics card), then `uv run kit check`, and save.

Check: read one or two afterwards. The words are the same, now in sentences, except
that a word in a pause can come back different, since transcribing again is a new first
pass. A line Whisper made up in a pause ("For more information, visit www...") is dealt
with by 0.6.6: take that in next.

Leave alone: a person's transcript, which is named and left.

### What changed

- **The transcriber keeps its full stops.** Whisper, batched on a graphics card, reads
  each thirty-second stretch with nothing before it, and given no hint (since 0.6.3) it
  could write a minute of speech as one lowercase sentence: on one sermon, 1,554 of its
  5,089 words. The batch size, the filling of short stretches and the model (large-v3
  does it too) are not the cause; reading with the text before it is the cure, and
  reading that way from the start leaves out sentences. So the first pass stays as it
  was, and each passage of 40 words or more without a sentence end is read again, going
  on from the text before it; only the punctuation and capitals are taken from that
  reading, so no word of the first pass is lost (transcribing again with `--fix` is a
  new first pass, so a word in a pause or noise can come back different). That sermon: 0 words in such passages, the same 5,089
  words, and the five test sermons still lose no sentence. It takes about 60% longer:
  38 seconds instead of 24 for a 24-minute sermon on the test machine's
  graphics card. The transcript notes it (`punctuated`).
  ([Fixing things](docs/fixing-things.md#words-missing-from-a-transcript))
- **`kit transcripts` lists transcripts that run on without full stops,** those without
  `punctuated` with a twentieth or more of their words in passages of 60 words or more
  without one, and `--fix` transcribes them again. `kit check` notes how many.
- **`kit transcripts --fix` fetches a recording once.** A sermon measured and found
  missing words is transcribed at once from the same download, not fetched again.
- **A download that fails is tried once more** (YouTube refuses one now and then with
  HTTP 403).
- **A stopped `kit transcripts` leaves nothing behind.** Recordings are fetched into
  `work/_kit/transcripts/`, and what a stopped run left there is removed when the next
  one starts; the church's own recordings in `work/` are not touched.
- **A word said between two songs is not timed across the song.** A pause of five
  seconds ends a sentence on the page, and `filled` names where the new words are, not
  the whole stretch that was transcribed again.
- **Guides:** for a church whose posted videos are whole services, every transcript is
  listed as missing words (the singing), and `--fix` is right for them; the singing
  stays `unheard`. ([Fixing things](docs/fixing-things.md#words-missing-from-a-transcript))

## 0.6.4: older transcripts found, and a person's transcript kept (December 2026)

### What a church has to do

1. **Update:** `uv run kit update` (on 0.6.2 or earlier, which has no `kit update`, merge
   by hand the first time: [Updating](docs/updating.md)), then `uv sync` with the extras
   the church uses, and send it with `uv run kit save "Take in ChurchKit 0.6.4"`.
2. **A transcript a person corrected by hand, before 0.6.4:** tell the kit it is theirs,
   `uv run kit transcripts --corrected SERMON`, before anything below. One the kit can
   tell was not its own alone (its model is not a plain model name) is left anyway.
3. **Run `uv run kit transcripts`, then `uv run kit transcripts --fix`.** Transcripts made
   by 0.6.0 to 0.6.2 are now found and transcribed again: those versions could leave out
   a sentence of two or three seconds, and measuring cannot find it. The kit tells them by
   the version in the commit that last saved each transcript, so one saved with 0.6.3 is
   left alone. Transcripts made before 0.6 that were measured are measured again, for
   stretches of two seconds. On a graphics card a sermon takes about 45 seconds; a run
   that is stopped carries on where it stopped. Then `uv run kit save`.
4. **`hint` in `config/transcribe.toml`, if it is set:** try it with
   `uv run kit transcripts --hint SERMON SERMON` on two or three sermons, and keep it only
   if it says to ([Fixing things](docs/fixing-things.md#a-wrong-word-in-the-transcript)).

Nothing to migrate: the new keys are added as transcripts are made.

### For the church's agent

Do now, in this order:

1. If a person corrected a transcript by hand before 0.6.4, mark it as theirs first:
   `uv run kit transcripts --corrected SERMON`.
2. `uv run kit transcripts`, then `uv run kit transcripts --fix` on a machine that can
   transcribe (about 45 seconds a sermon on a graphics card; a stopped run carries on),
   then `uv run kit check`, and save.
3. If `hint` is set in `config/transcribe.toml`: `uv run kit transcripts --hint SERMON
   SERMON` on two or three sermons, and keep the hint only if it says to.

Leave alone: every transcript `kit transcripts` names as a person's. Never edit a
record's `made` or `filled` to change what the kit thinks of a transcript.

### What changed

- **`kit transcripts` finds transcripts made by 0.6.0 to 0.6.2.** They carry `filled`, so
  0.6.3 counted them whole and measured nothing, though "5 measured" said otherwise. Now
  a new transcript notes how short a stretch its transcriber looked for (`refill`), one
  without that note is taken to be 0.6.3's only when git shows it was saved with 0.6.3 or
  later, and the rest are transcribed again with `--fix`. Older transcripts are measured
  for stretches of two seconds, as the transcriber looks for them, and noted
  (`measured`). The last line says how many were measured now and how many were already
  known. `kit check` notes each kind. ([Fixing things](docs/fixing-things.md#words-missing-from-a-transcript))
- **A person's transcript is never replaced without asking.** The record keeps a
  fingerprint of the sentences the kit wrote (`made`). A transcript whose words were
  changed since is a person's: a transcribing step done again leaves it, and the record
  says from then on that it is theirs. `kit transcripts` neither measures a person's
  transcript nor offers to replace it, and `kit check` asks for what it lacks to be added
  by hand. One made before 0.6.4 by anything but the kit's transcriber alone is listed
  and left. `--fix --replace SERMON` replaces one by name; `--corrected SERMON` marks one
  as a person's.
- **Transcribing again no longer changes the sermon's recording.** A recording fetched
  from the feed is used and removed, and never put on the record, so the church's own
  recording stays named there, and a run stopped part-way (even killed) leaves the record
  as it was. Before, a sermon whose recording was on another machine came out naming the
  feed's MP3.
- **`uv run kit transcripts --hint SERMON`** transcribes a sermon with the church's hint
  (or `--words "..."`) and without, saves nothing, and says how often each name came out
  as written, how many stretches the first pass left out each way, where the two differ,
  and whether to keep the hint.
- **Guides:** "A wrong word in the transcript" no longer says the church's name and the
  sermon's title, speaker and passage are sent to the transcriber (not since 0.6.3), and
  says how to try a hint and how to mark a corrected transcript as a person's.
  ([Fixing things](docs/fixing-things.md#a-wrong-word-in-the-transcript))

## 0.6.3: recordings told apart by what is in them, a key per machine, and fewer words lost (December 2026)

### What a church has to do

1. **Update as before, one last time:** `git fetch upstream`, `git merge upstream/main`,
   then `uv sync` with the extras the church uses. A church that saves by the `token`
   way and has no `git push` merges on its own machine the same way, then sends it with
   `uv run kit save "Take in ChurchKit 0.6.3"`: the merge arrives as it is, so the next
   update still merges cleanly. From now on, `uv run kit update` does the merge
   ([Updating](docs/updating.md#update)).
2. **Run `uv run kit flows write`.** The example flows' pages in `flows/examples/` go back
   to the kit's own; commit them with the update.
3. **YouTube: is the church's channel verified?** A channel that has not verified a
   phone number cannot put up a video over 15 minutes or a custom thumbnail. If it is
   verified, write `verified = true` under `[setup]` in `config/youtube.toml`. If not, ask
   a person at the church to verify it (a code to their phone), then write it
   ([YouTube](docs/providers/youtube.md)). Until then `uv run kit check` says so, and
   each YouTube job says it first.
4. **Facebook by the `token` way:** if `trial_post = true` is not yet under `[setup]` in
   `config/facebook.toml`, `uv run kit go` now posts nothing there. Post the one trial
   sermon with `uv run kit do SERMON STEP`, and write it once the church has seen it.
5. **`config/transcribe.toml`:** take out `device = "cpu"` if it is there; the default
   `"auto"` uses a graphics card where a machine has one and the processor elsewhere. If
   `hint` is set, keep it only if Whisper spells a name wrong without it: any hint makes
   it leave sentences out ([Fixing things](docs/fixing-things.md#words-missing-from-a-transcript)).
6. **A church on `from-drive` with one regular preacher:** write `speaker = "..."` in
   `config/take-from-storage.toml`, as `take-in` already allowed.
7. **The church's own website,** if it shows the newest sermon from `latest.json`: use
   its new `action` ("Watch", "Listen" or "Read") for the button, so a sermon with
   nothing to play yet is not offered as "Listen now".
8. **A sermon on Spotify whose page plays no sound** (posted before the feed was read):
   `uv run kit go` now adds its entry from the feed; then `uv run kit save`.

Nothing to migrate: no stored name changed.

### For the church's agent

Do now: merge this one by hand (`git fetch upstream`, `git merge upstream/main`),
`uv sync`, `uv run kit flows write`, then send it all as one with
`uv run kit save "Take in ChurchKit 0.6.3"`. From the next version, `uv run kit update`
does the merge.

Check each against the church's own set-up:

- `config/transcribe.toml`: take out `device = "cpu"`. If `hint` is set, keep it only if
  Whisper spells a name wrong without it (0.6.4 gives a way to try it).
- YouTube: if the church's channel is verified, write `verified = true` under `[setup]`
  in `config/youtube.toml`; if not, ask a person at the church to verify it.
- Facebook by the `token` way: until `trial_post = true` is under `[setup]`, `kit go`
  posts nothing there. Post the one trial sermon with `uv run kit do SERMON STEP`.
- From a Drive folder with one regular preacher: `speaker = "..."` in
  `config/take-from-storage.toml`.
- A website of the church's own that reads `latest.json`: its button uses `action`.
- A sermon on Spotify whose page plays nothing: `uv run kit go` adds its entry from the
  feed; then save.

Leave alone: a key stays in this machine's `.env` or your secure store. Never take
`credential` out of the church's settings because this machine has no key.

### What changed

- **Two recordings with the same name are two sermons.** `take-in`, `hand-over`,
  `fetch-recording` and `take-from-storage` note each recording's fingerprint (the
  SHA-256 of the file as it arrived) on the record, and a recording is matched to a
  sermon by it, never by its name. Before, a recorder that names every file "Sunday
  service.mp3" overwrote last week's sermon, its date and its recording, and said only
  "1 updated". Now another file of that name begins a sermon of its own; the same file
  handed over again updates its own sermon and says which pieces changed. A record from
  before keeps being matched by its name when the length is the same too. `kit check`
  calls two sermons "recorded twice" only when the bytes are the same.
  `uv run kit set SERMON recording FILE` notes the new file's fingerprint.
  ([Take in a recording](docs/automate-the-week.md#when-the-recording-is-all-you-have))
- **Drive: next week's file may have the same name.** `take-from-storage` leaves out only
  the recordings taken in and not yet filed away, refuses the same bytes twice, has a
  `speaker` setting, and takes files uploaded together in a set order (the date in their
  names, then the name). ([The week from a Drive folder](docs/from-drive.md))
- **A key belongs to the machine, the church's settings to the church.** `github`,
  `facebook` and `gemini` use the key on the machine (`GITHUB_TOKEN`,
  `FACEBOOK_PAGE_TOKEN`, `GEMINI_API_KEY`, in `.env` or the environment) whenever it is
  there, whatever `credential` names, so an agent with a secure store and a person's
  computer can both do the work with the same `config/`. A machine with neither is told
  to keep the key in its own `.env` and to leave the settings alone; before, it was told
  to remove `credential`, which would have broken the agent that needs it.
  ([Saving the work](docs/saving.md), [Facebook](docs/providers/facebook.md))
- **`uv run kit update`** merges the kit's newest version into the church's folder with
  git, keeping the kit's history, and settles a file changed on both sides by whose it is
  ([Updating](docs/updating.md#whose-files-are-whose)). It sends nothing. `uv run kit save`
  by the `token` way then sends the merge and the church's changes as **one** commit
  whose parents include the kit's version, so GitHub has the history a push would give
  and the website is rebuilt once, from the whole update. Before, an agent with no
  `git push` sent the files alone, the fork lost the kit's history, and the next update
  would have conflicted; and a save in parts built the website from settings the kit
  did not know yet. The `git-push` way keeps a merge as a merge when it pulls. New
  setting: `upstream` in `config/github.toml`, where the kit comes from. The token needs
  "Workflows: read and write" for an update that changes the site's workflow.
  ([GitHub](docs/providers/github.md))
- **`uv run kit flows write` writes the example flows' pages as the kit ships them,**
  whatever ways in the church chose, so they no longer differ from the kit's after every
  update.
- **`kit go` posts nothing by a program until the place's trial is confirmed.** Approving
  several sermons could post every one of them to Facebook before anyone had seen the
  first. Now a posting step whose way in is a program waits while `trial_post` is not
  confirmed; `uv run kit next` shows it "held for the trial", and `uv run kit do` posts
  the one sermon chosen for the trial. ([Posting to places](docs/publishing.md#the-trial-post))
- **Facebook: a look at a new video that fails in passing is tried again.** Facebook
  answers 400 (code 100, subcode 33) while a video it has just taken is not yet
  readable, and a connection can drop. The video was up, but the step ended and its
  captions were never added. Now the wait keeps looking for half an hour, and a later
  run that finds the video on the Page adds its captions if it has none.
- **YouTube says, before anything is uploaded, what an unverified channel cannot take.**
  New set-up item `verified`. While it is not confirmed, a posting job for a sermon over
  15 minutes opens by saying not to upload it (YouTube would take it and then abandon it
  as "Video is too long") and to ask the church to verify; any job with a picture says
  the custom thumbnail will be refused. ([YouTube](docs/providers/youtube.md))
- **Spotify gets square art.** Spotify crops episode art to a square, which cut the title
  off a wide slide. The posting job now hands over a square copy of the sermon's picture,
  set on the picture's own ground colour, 1400 pixels a side. A provider asks for this
  with `picture = "square"` on its `posting.post` action, and may say what a place will
  refuse with a `cautions` function ([Make your own](docs/custom.md#a-provider)). Spotify's
  page now says how to give an episode a date that has passed (after publishing:
  **Details**, **Schedule**).
- **A sermon on Spotify gets its entry from the feed when the feed shows it.** One
  posted before the church turned on the feed had no `podcast` entry, so its page had no
  sound. `uv run kit next` now says so, and `uv run kit go` reads the feed once and adds
  the entry by the episode's title.
- **`uv run kit unset SERMON PIECE` opens the step that gave it again,** and each step
  after it that made a file from it (taking off the picture opens the slide and the video
  made from it), and says which. What was written from the piece stays, and a posting
  step is never opened. Before, the step still counted as done until `--again`.
  ([Fixing things](docs/fixing-things.md#hand-a-piece-back-to-the-tools))
- **The transcriber no longer drops single sentences.** It had two causes. The kit gave
  Whisper a hint of its own (the church's name, how Scripture is cited), which Whisper
  takes as words already heard; with it, Whisper left out whole sentences now and then,
  most often a reading. The kit now sends no hint but the church's own `hint`, when set. And a single sentence of two or three
  seconds that Whisper skips is now transcribed again on its own, as longer stretches
  already were (it looks for two seconds of sound with no words, not five).
  ([Fixing things](docs/fixing-things.md#words-missing-from-a-transcript))
- **`device = "auto"` works on every machine.** Where the graphics card cannot be used
  (its libraries are missing), the model loads on the processor instead of failing, so
  one setting serves a church whose work is done on more than one machine.
- **A sermon's files on another machine are named.** The recording, the video and the
  subtitles stay in `work/` on the machine that made them. A step that needs one that
  is not here now says it was made on another machine, and never does the step with
  less (posting the recording where the video was meant). `uv run kit save`, and the
  step that saves, name each sermon part-way through its flow whose files are on this
  machine only, and the steps that still need them.
  ([Fixing things](docs/fixing-things.md#a-sermons-files-on-another-machine))
- **`latest.json` says what the newest sermon plays:** `plays` (`"video"`, `"audio"` or
  `""`) and `action` ("Watch", "Listen" or "Read"), for a church's own website.
  ([The Sermon Indexer's data](tools/make-website/docs/data.md#latestjson))
- **`slide-designed` asks about artwork plainly:** whether to have any, that it pictures
  the passage's own main image, one subject and not a pattern, the title always the
  loudest, lines quieter than the words, variety across a series, and that it must read
  at 320 pixels.
- **Drive's set-up says what to expect:** the kit's script pasted whole, Google's
  "hasn't verified this app" warning on the church's own script and how to go past it
  with the person's yes, and how the script's address reaches an agent's machine without
  passing through the chat. ([The week from a Drive folder](docs/from-drive.md#setting-up-the-script))

## 0.6.2: the transcriber gets its own model, one file at a time; the per-agent notes are gone (December 2026)

### What a church has to do

Nothing. Update as [Updating](docs/updating.md) says (merge, then `uv sync` with the
extras the church uses, such as `uv sync --extra transcribe --extra youtube`). A model
already on the machine is used as it is, whether faster-whisper fetched it or an agent
did by hand, and so is a folder named in `model`. Do not fetch the model by hand again:
the tool now does it in a way an approving machine can allow once.

### For the church's agent

Nothing to run beyond the update. Never fetch the Whisper model by hand
again: where it is missing, the transcribing step fetches it one file at a time and says
from where. If your machine asks a person to approve each site, ask once for the sites
it names, with "always allow".

Check `agent/` for notes that point to `docs/with-muse.md` or `docs/with-grokbot.md`:
those pages are gone, and what they said is in [Working with an AI agent](docs/ai-agents.md)
and in each tool's set-up (`uv run kit tool NAME`). Correct the notes.

### What changed

- **`transcribe` gets the Whisper model itself, in a way a machine that asks for approval
  can allow once.** Before, the first run fetched the model through Hugging Face's newer
  downloader, which opened about fifty connections at once to three sites (on this
  kit's test machine: 45 to the download server alone), so an agent whose machine asks
  its person to approve each request met an approval card for every piece, without end.
  Now that downloader is off, the model's files come one at a time, from huggingface.co
  and one Hugging Face download server (a name ending in hf.co): three connections in
  the same test. The tool says first what it is fetching and how large. Once the model
  is on the machine, it is loaded from disk and the tool makes no request at all;
  before, every run asked huggingface.co once, even with the model there. A refused or
  failed download ends in one plain message saying what to allow and to run the step
  again, not a library traceback; a download that stopped carries on where it stopped.
  The transcripts are the same as before.
- **The tool's set-up says all of this where it is met.** `uv run kit tool transcribe`
  lists two set-up steps: installing faster-whisper (`uv sync --extra transcribe`, with
  `--extra gpu` on a machine with an NVIDIA card), and the model being on the machine,
  with what the first run downloads, from where, and what an approving machine should
  allow. `uv run kit check` warns until the model is there, and `uv run kit flows` names
  it. Guides: [The tools](docs/tools.md#transcribe),
  [Fixing things](docs/fixing-things.md#the-transcribers-model-will-not-download).
- **A new kind of set-up check, `tool:`,** for what a tool does by itself on its first
  run. It asks a function in the tool's own `tool.py`, does not stop a run, and is
  reported until done. Guide: [Make your own](docs/custom.md).
- **The pages "Notes for Meta's Muse" (`docs/with-muse.md`) and "Notes for xAI's
  GrokBot" (`docs/with-grokbot.md`) are removed.** What an agent needs from them is
  where the kit shows it at the moment of need, written for any agent by what its
  machine does rather than by product: a tool's set-up, a provider's page, the message a
  failed step gives. What is true of a whole kind of agent is in
  [Working with an AI agent](docs/ai-agents.md#two-kinds-of-agent), in two new sections:
  an agent whose machine asks its person to approve what it does (each site it will be
  asked about, and that "always allow" is the answer), and an agent that keeps keys in a
  secure store. The YouTube page now says how to fix yt-dlp's certificate error behind a
  proxy ([YouTube](docs/providers/youtube.md)). Their advice to download the model by
  hand is dropped: it is what kept going wrong. Start here sends every agent to Working
  with an AI agent ([Start here](docs/start.md), stage 1), and says `pip install uv`
  installs `uv` where it is missing (stage 4).
- The `credential` setting of `github`, `facebook` and `gemini`, and the messages that
  name it, describe a secure store without naming a product.

## 0.6.1: the church's agent is the answering provider, and Gemini is optional (December 2026)

### What a church has to do

Nothing. Update as [Updating](docs/updating.md) says (merge, `uv sync`); no setting
changes and `uv run kit migrate` has nothing to move. A church that leaves `answered_by`
as it is goes on having its agent do the thinking steps, and one that set
`answered_by = "gemini"` goes on asking Gemini. If the church set up Gemini only because
the guides made it look required, its agent can do those steps instead: take
`answered_by = "gemini"` out of the tool's settings, with the church's word, and write
that in `agent/decisions.md`.

### For the church's agent

Nothing to run beyond the update. Check whether a thinking tool has
`answered_by = "gemini"` only because the guides once made Gemini look required. If so,
ask the church whether you should do those steps yourself; with its yes, take the setting
out and write the decision in `agent/decisions.md`.

Leave alone: a church that chose Gemini keeps it.

### What changed

- **The church's agent is a provider, `agent`, and the one the kit uses for answering
  unless the church chooses another.** It offers the service `answering` with one way in,
  `itself`, which needs nothing set up. A thinking tool's `answered_by` left as it is, or
  empty, means `agent`; `gemini` is a model the kit asks in the agent's place, for a
  church that wants some steps done without its agent. When Gemini fails, the step falls
  back to the agent, as before. `uv run kit providers` now shows the agent filling the
  answering service, and why. Guides: [The church's agent](docs/providers/agent.md),
  [Google Gemini](docs/providers/gemini.md), [Settings](docs/settings.md#who-answers-a-thinking-step),
  [Working with an AI agent](docs/ai-agents.md#with-no-agent-gemini).
- **The providers page marks the default for each service.** Under Answering, the
  church's agent comes first, marked as the default; under Notifying, the agent's own
  chat is, as it already was in practice. A kit provider says which services it is the
  default for in its `provider.toml` (`default_for`); a church's own provider cannot.
  Guides: [The providers](docs/providers.md),
  [Providers and ways in](docs/providers-and-ways-in.md#what-a-provider-offers).
- The README's "What the kit connects to" lists the church's agent before Gemini.
  [Start here](docs/start.md), Notes for Meta's Muse (`docs/with-muse.md`, removed in 0.6.2),
  Notes for xAI's GrokBot (`docs/with-grokbot.md`, removed in 0.6.2), [How it fits together](docs/how-it-works.md),
  [Make your own](docs/custom.md) and `config/README.md` say the same.

## 0.6.0: a page for every provider, sermons in through providers, Google Drive, Gemini, one recording with nothing known (December 2026)

### What a church has to do

1. **Update** as [Updating](docs/updating.md) says: merge, `uv sync` with the extras the
   church uses (`uv sync --extra transcribe --extra youtube`, say), then:

   ```sh
   uv run kit migrate
   uv run kit check
   uv run kit flows write
   ```

   `uv run kit migrate` moves where sermons come from into the providers' settings: the
   playlist in `config/import-youtube.toml` becomes `import_from` in
   `config/youtube.toml` (beside `playlist`, which stays the playlist a posted video is
   added to), with its `pause`; the feed's address in `config/import-podcast.toml` and
   `config/spotify.toml` becomes `feed` in `config/podcast.toml`. Where Spotify's
   address and the import's differed, it keeps the import's and says so: check it. It
   also writes again any flow page that no longer matches its tools.
   ([Updating](docs/updating.md#moving-from-05-to-06))
2. **Once, on a machine that can transcribe:** `uv run kit transcripts --fix`. Whisper
   sometimes left a stretch of a recording out of a transcript, often a reading of
   Scripture, without saying so. This measures every transcript made before this
   version against its recording (fetching the recording when it is not on this
   computer, and removing it afterwards), lists the ones missing words, and transcribes
   those again. Without `--fix` it only measures and lists; `--limit 20` measures 20 at a
   time. Then `uv run kit check`, and save. `uv run kit check` says in one note how many
   older transcripts have never been measured. New transcripts fill these stretches
   themselves. ([Fixing things](docs/fixing-things.md#words-missing-from-a-transcript))
3. **If `uv run kit check` warns that the church's name or colours are still the
   starter's example,** choose the church's look with the person:
   [Start here](docs/start.md), stage 6, "The church's look". The website, the plain
   slide and the designed slide all use it. A church with a stylesheet of its own in
   `branding/` is not warned about the colours.
4. **If `uv run kit check` says a `fallback` "has not passed its own check",** set that
   way up and check it (`uv run kit provider NAME`), confirming each item under
   `[setup]`, or take it off the `fallback` list. A way that has not passed its check is
   never fallen back on.
   ([Providers and ways in](docs/providers-and-ways-in.md#when-a-way-in-fails))
5. **If any of the church's recordings are AI-generated or altered** (a made-up voice,
   say): `altered = true` in `config/youtube.toml`, or one sermon with
   `uv run kit set SERMON altered true`. Real sermons need nothing.
   ([YouTube](docs/providers/youtube.md))
6. **A church that posts to Facebook with a Page token** made from a person's own
   profile: read [Facebook](docs/providers/facebook.md) and offer the church the token
   made with a Meta system user, which belongs to the church's Business portfolio and
   never expires. Its `page_id` must be the id Meta's Business settings show for the
   Page; the number in a `profile.php?id=` address is refused. Change nothing without
   the church's yes, and not in the middle of a week's work.
7. **Read the page for each provider the church uses** (`docs/providers/`), and put
   right anything in the church's set-up it shows is missing: a Spotify show whose feed
   was never turned on, a fork whose workflows are off, a GitHub token kept somewhere
   it should not be.

Nothing else. `answered_by = "gemini"`, a thinking tool's `model`, every flow and every
other setting mean what they meant. A church that wants only sermons that can be played
on its website sets `readable = false` in `config/make-website.toml`.

### For the church's agent

Do now, in this order: `uv sync` with the church's extras, `uv run kit migrate`,
`uv run kit flows write`, `uv run kit check`. Read what `migrate` printed: where Spotify's
feed and the import's differed it kept the import's, so look at `feed` in
`config/podcast.toml` against the church's show. Then, on a machine that can transcribe,
`uv run kit transcripts --fix`, `uv run kit check`, and save.

Check, and put right with the church where it applies:

- `kit check` says the church's name or colours are still the starter's: choose them with
  the person ([Start here](docs/start.md), stage 6).
- A `fallback` "has not passed its own check": check that way, or take it off the list.
- A recording that is AI-made or altered: `altered = true` ([YouTube](docs/providers/youtube.md)).
- The page in `docs/providers/` for each provider the church uses: anything it shows
  missing in the church's set-up.

Leave alone: a Facebook Page token made from a person's profile goes on working. Offer
the system-user token, and change nothing without the church's yes, never in the middle
of a week's work. `answered_by`, `model`, the flows and every other setting mean what
they meant.

### A page for every provider

- Each provider the kit comes with has a page of its own in `docs/providers/`: what it is
  for, which way in to choose and why, what to have ready, what to ask the agent to do
  (written so a church can hand it over as it stands), what only a person can do and
  where the agent stops and hands back, the traps, and then its ways in and settings.
  `uv run kit reference` writes each from the provider's hand-written `guide.md` and its
  `provider.toml`. `uv run kit provider NAME` names the page.
  ([The providers](docs/providers.md), and the README's new group "What the kit
  connects to")
- **Facebook** is set up click by click with a Meta system user: the Business portfolio,
  the Page, the app (its privacy page and going live), the system user and its two
  assets, the token that never expires, the Page token, the check and the trial post
  seen signed out. ([Facebook](docs/providers/facebook.md))
- **Spotify:** confirming the account's email, and the show's feed, which Spotify turns
  on only after the first episode. ([Spotify](docs/providers/spotify.md))
- **GitHub:** the fine-grained token for one repository, where to make it when the
  agent's secure store takes a key only through the person's own browser, and why
  deploy keys and SSH do not work for an agent. ([GitHub](docs/providers/github.md))
- **YouTube:** importing and publishing, the channel a Google account already has, and
  the altered-content question. ([YouTube](docs/providers/youtube.md))
- "Facebook with a Page token" and "Spotify, and the podcast's feed" moved out of
  [Posting to places](docs/publishing.md) to those pages; the headings there point to
  them.
- A church's own provider with a `guide.md` gets a page the same way, written as
  `README.md` in its folder, and `uv run kit check` warns when it is missing or stale.
  ([Make your own](docs/custom.md#its-page))
- `AGENTS.md`, [Start here](docs/start.md) and
  [Working with an AI agent](docs/ai-agents.md): find a way yourself before asking a
  person, and ask only when nothing else will do; when a person must act in the agent's
  browser, leave that screen in front and wait. Start here names the copy `church-kit`,
  not `sermonkit`, and tells an agent arriving at an existing copy to switch on what
  GitHub runs. Notes for Meta's Muse (`docs/with-muse.md`, removed in 0.6.2): the three times Muse asks for
  a yes, how a token reaches its secure store, and not to use deploy keys or SSH.

### Sermons come in through providers

- `import-youtube`, `import-podcast` and `fetch-recording` work through the providers
  `youtube` and `podcast`, by the new service **Importing** (`importing`: `list`,
  `fetch`). YouTube's new way in, `yt-dlp`, reads public videos with no account.
  `import_from` may be a channel's address: its videos and past live streams are read.
- When a feed or playlist cannot be read, `uv run kit start` (and `go --start`) writes
  the agent a job to repair it in `work/_kit/<step>/job.md`, as a failed post does. A
  failed download in `fetch-recording` does the same. `fetch-recording` says which way
  it fetched.
- Every service has a title a church reads: Publishing (`posting`), Importing,
  Storage, Repository, Notifying (`notify`) and Answering. A provider of the church's
  own needs `title` on each service, and `uv run kit check` says when two providers give
  one service different titles. `uv run kit providers` shows the way each service uses,
  and who does each thing; `uv run kit provider NAME --check` tries each.
- Guides: [Providers and ways in](docs/providers-and-ways-in.md),
  [A website from what you already post](docs/website-from-posts.md),
  [Settings](docs/settings.md), [Updating](docs/updating.md),
  [Make your own](docs/custom.md#a-provider).

### Google Drive, Gemini as a provider, and looking before posting

- **Storage, and Google Drive.** The provider `drive` takes in the newest recording from
  the church's Drive folder (`take-from-storage`) and moves it to the done folder once
  it is posted (`file-in-storage`, piece `filed`). Its ways in: the agent's own
  connection, the website, and `apps-script`, a small script in the church's own Google
  account that needs no key made in Google Cloud. New example flow `from-drive`. Taken
  by the website, the agent's job is in `work/_kit/<step>/job.md`, and what it hands
  back in `work/from-storage/fetched.json`.
  ([The week from a Drive folder](docs/from-drive.md), [Google Drive](docs/providers/drive.md))
- **Answering is a service.** Gemini is the provider `gemini`; `answered_by` names it.
  Its key can be `GEMINI_API_KEY` or a name in the agent's secure store (`credential` in
  `config/gemini.toml`), and the model is that file's `model`. When it fails, the step
  becomes the agent's job instead of failing.
  ([Google Gemini](docs/providers/gemini.md), [Settings](docs/settings.md),
  [Working with an AI agent](docs/ai-agents.md))
- **Posting looks first.** Each posting provider says how to find a sermon's post in its
  place (`posting.find`); every posting job carries it, and `post` asks it first where
  the way in is a program. The new tool `find-post` keeps the link of a post the church
  made by hand. ([Posting to places](docs/publishing.md))
- **A fallback has to have passed its own check** before it is fallen back on.
- A church's own start tool can let the agent do a provider's part, with `hand_back`.
  ([Make your own](docs/custom.md#a-tool-that-begins-sermons))
- `agent/README.md`, "Connections and keys", describes each provider's keys and
  connections. `.env.example` lists every key the kit can read.

### One recording, with nothing else known

- New guide and example flow: [One recording, with nothing else known](docs/automate-the-week.md#when-the-recording-is-all-you-have),
  `flows/examples/from-a-file.toml`. The kit works out the title, passage and date from
  the sermon itself.
- **Sermons with no speaker name no one:** the summary, the posts, the slides and the
  website. `take-in` has a `speaker` setting for a church's usual preacher.
- **Every recording taken in is copied** into `work/<sermon>/`, `import-archive`'s too,
  so changing or remaking the original no longer changes the kit's copy.
  ([Saving the church's work](docs/saving.md#recordings-stay-on-the-machine))
- **YouTube's altered-content question** is answered from a new piece, `altered`, and
  the YouTube settings `altered` and `altered_note`.
- **The plain slide's words can always be read** on the church's colours, light or dark.
- **The designed slide starts from the church's look and learns.** `slide-designed`
  needs no design to begin: it starts from `[branding]`, the brief in
  `resources/slide-designed/brief.md` and what the church said before, in `learned.md`,
  and makes `options` slides (2) to choose from. What the person says at the pause is
  written back; a tool can say what to keep from an approval (`at_approval`).
  ([Flows](docs/flows.md), [Make your own](docs/custom.md))
- `uv run kit check` warns while the church's look is still the starter's example.

### Transcripts that leave nothing out

- `transcribe` finds each stretch of the recording that has sound but no words after its
  first pass, transcribes it again on its own, and puts the words in their place. It
  says what it filled as it runs.
- A transcript file may have `filled` and `unheard`
  ([The data format](docs/data-format.md)). `cut-recording` moves them with the
  transcript.
- New command `uv run kit transcripts [SERMON...] [--fix] [--limit N]`.
  `uv run kit check` warns about a transcript measured to be missing words, with the
  command that fixes it. ([Fixing things](docs/fixing-things.md#words-missing-from-a-transcript))

### The website shows a sermon to read, and is there before the first sermon

- A sermon with a title, a date and a transcript, and nowhere to play yet, is on the
  website to be read: the transcript, the Scripture, the summary and the topics, with a
  line saying there is no recording to play. It is in the lists, search, topics,
  Scripture pages and `latest.json`. When it is posted, its page gains the player and
  keeps its address. `uv run kit show` says "yes, to read".
  ([The data it reads](tools/make-website/docs/data.md),
  [Settings](tools/make-website/docs/settings.md))
- With no sermon ready, `uv run kit make website` still builds the site: a home page in the
  church's look that says its sermons will appear there, with a link to the church's own
  website. So a new church's first push publishes. `uv run kit check` and the build say
  it in one line, and neither fails. ([Putting it online](tools/make-website/docs/online.md))

## 0.5.3: two things the guides left out (December 2026)

### What a church has to do

Merge, then `uv sync`. Then, only where they apply:

- **A church that is asked by email** and has not yet proved it: the agent sends one
  test message, the person replies, and when the agent has read the reply it writes
  `round_trip = true` under `[setup]` in `config/email.toml`
  (`docs/providers-and-ways-in.md`, "Telling and asking the church").
- **A church that posts to Facebook with a Page token,** by the kit's way `token` or a
  tool of its own: look at the church's Meta app. If it says "In development", what it
  posts is seen only by the people who made the app. Switch it to Live
  (`docs/publishing.md`, "Facebook with a Page token", step 1), then look at a post
  signed out of Facebook.

### What changed

- `docs/providers-and-ways-in.md` says how asking by email is proved, and that the
  agent records it once the reply has been read.
- `docs/publishing.md` says what going Live asks for (a public privacy policy link,
  which can be a `PRIVACY.md` in the church's repository) and that it is not App
  Review.
- No code changed.

## 0.5.2: Facebook with a Page token (December 2026)

### What a church has to do

Merge, then `uv sync`. Nothing else: a church's flows and settings carry on as they are.

Worth a look for a church that posts to Facebook: there is now a third way in, `token`,
a program that posts with a token for the Page and asks nobody to approve each post.
`uv run kit provider facebook` describes it beside the other two, and
`docs/publishing.md`, "Facebook with a Page token", says how the token is made. A
church that posts to Facebook with a tool of its own that does the same can move to it:
write `way = "token"`, `page_id` and (where the token is in the agent's secure store)
`credential` in `config/facebook.toml`, run `uv run kit provider facebook --check`,
confirm the set-up, change the flow's Facebook step to
`tool = "post"` with `with = { place = "facebook" }`, and remove its own tool. Weigh it
with the church first, and do not change a flow in the middle of a week's work.

### What changed

- The `facebook` provider has the way `token`: the video goes to the Page's videos in
  parts with its title and words, the picture as its cover and the subtitle file as
  captions, and the post's address comes back. It looks on the Page first and never
  posts a sermon twice. New settings: `page_id`, `credential`, `captions_locale`.
- `post` can now be done by a program. Where the church's way in to a place is a
  program, the tool hands it the title, the words and the files, and files what comes
  back. Where it is the website or the agent's own connection, nothing has changed.
- `docs/custom.md`, "One with a program", says what a posting program is given.
- `docs/with-muse.md` names `token` as the way in to Facebook that works from Muse.

## 0.5.1: what a church's first move to 0.5 turned up (December 2026)

### What a church has to do

Decide how the church is told and asked things, if it has not: with no
`config/notify.toml`, everything goes through the agent's chat. A church whose person
approves by email wants `ask = "email"` there, and `to` and `answers_from` in
`config/email.toml`, by role (`docs/providers-and-ways-in.md`, "Telling and asking the
church"). `uv run kit providers` now says which is in force. Otherwise nothing.

### What changed

- `uv run kit providers` says which provider the church is told and asked through, and
  marks a provider none of the church's flows goes through as "not in use", so that it
  does not read as set-up still to do. A place a church posts to with a tool of its own
  is one of these.
- A trial that is still to be confirmed is reported once, with its step, where it was
  reported for the provider as well.
- `uv run kit migrate` says to choose how the church is told and asked.
- Fixed: `uv run kit version` still called the kit Sermon Kit.
- `docs/updating.md`, "Moving from 0.4 to 0.5", has the build and the choice of
  notifying among its steps.

## 0.5.0: ChurchKit, and providers (December 2026)

Sermon Kit is now **ChurchKit**. The sermon work is as it was; the name is wider
because the kit now has a described way in to every outside system a church's work
reaches, and can run work that is not a sermon's. `docs/how-it-works.md` is the new
overview.

### What a church has to do

1. Merge, then `uv sync`.
2. Run `uv run kit migrate --dry-run`, read what it would do, then `uv run kit migrate`.
   It moves the church's flows and settings from the five tools that have gone to the
   two that replace them, and writes how the church gets in to each provider
   (`docs/updating.md`, "Moving from 0.4 to 0.5", has the table).
3. Run `uv run kit check` and `uv run kit providers`. For each provider the church
   uses, look at the way in the move wrote (`uv run kit provider NAME`). It writes
   `website` for the places a sermon is posted, because it cannot tell how the agent
   was posting: change it to `built-in` if the agent posts through a connection of its
   own.
4. An agent then does the steps in `AGENTS.md`, "Know which version you are on". It
   should read `AGENTS.md` again from the top: it has two new sections and several
   changed ones.

A church's own repository and its website's address do not change. The project's
repository is now `solafide-dev/church-kit`; the old address still works.

### What changed

- **Providers.** An outside system the work reaches is a provider: a folder in
  `providers/` that says what the system can be asked to do, and every way of getting
  in to it (a program with a key, the agent's own connection, the website with what
  the agent will see written out). The kit comes with `github`, `youtube`, `spotify`,
  `facebook`, `podcast`, `email` and `chat`. A church chooses one way in to each, in
  `config/<provider>.toml`, and may list others as `fallback`. `uv run kit providers`
  and `uv run kit provider NAME [--check]` (`docs/providers-and-ways-in.md`,
  `docs/providers.md`).
- **The agent's notes on each provider** are `resources/<provider>/notes.md`. The kit
  gives them back with every job that uses the provider.
- **When a way in fails, the work still gets done.** The step becomes the agent's, with
  what failed, the steps to repair it, the next way the church set up, and an
  instruction to tell the church.
- **One tool posts to every place: `post`.** A flow uses it once for each place, with
  `with = { place = "youtube" }`. It replaces `post-youtube`, `post-podcast` and
  `post-facebook` (`docs/publishing.md`).
- **Spotify is a place of its own, `spotify`.** `podcast` is the provider that reads any
  podcast's feed. A sermon posted to Spotify can have both entries, and the Spotify
  provider brings back the feed's entry too (`also_feed`).
- **One tool saves the church's work: `send`.** It replaces `push-to-github` and
  `send-to-github`, which are now two ways in to the `github` provider
  (`docs/saving.md`). Outside a flow, `uv run kit save "..."` saves what has changed
  with that note; it stands in for running the old tools' own files.
- **Telling and asking the church** go through a provider the church chooses
  (`config/notify.toml`): `uv run kit tell "..."` and `uv run kit ask "..."`.
- **Who may ask the agent for what** is the church's rule, in `config/requests.toml`,
  by role: `uv run kit requests`.
- **A sermon can begin before it is preached.** The tool `plan` begins a record from
  what a person says will be preached (`uv run kit start FLOW --date ... --title ...`),
  and `hand-over` files the recording with it afterwards
  (`uv run kit do SERMON STEP --file PATH`). `docs/your-own-flow.md`.
- **A flow can run for the church as a whole, on no sermon:** `on = "church"`, begun
  with `uv run kit run FLOW` (`docs/flows.md`).
- **A church can make providers of its own,** in `custom/providers/`
  (`docs/custom.md`, "A provider").
- `AGENTS.md` has new sections, "Getting in to outside systems: providers" and
  "Telling, asking, and being asked".
- The guides are grouped as the kit, and sermons. The Sermon Indexer keeps its name and
  its own guides.

## 0.4.2: every version a church has missed (December 2026)

### What a church has to do

A church with no version recorded yet (`uv run kit version` says "nothing is
recorded") has been shown the 0.4.1 entry alone. Read the 0.4.0 entry below as well, or
run `uv run kit version --since 0.3.0`, before `uv run kit version --read`. Otherwise
nothing.

### What changed

- Fixed: with no version recorded, `uv run kit version` printed the newest entry and
  did not say that earlier ones might also be unread. It now says so, lists every
  earlier entry, and takes `--since VERSION` to print everything after a version.
- `AGENTS.md`, "Know which version you are on": what to do when no version is
  recorded, and that a change already made for the church and written in
  `agent/decisions.md` stands and is not offered again.
- `docs/publishing.md`, "Without `git push`": the check of `send-to-github` needs the
  token, so the setting comes first.

## 0.4.1: the kit says when it has changed (December 2026)

### What a church has to do

Run `uv run kit version`, go through what it prints, and then run
`uv run kit version --read`. An agent does this unasked, as `AGENTS.md` says under
"Know which version you are on". Until it is done, `uv run kit next` and
`uv run kit check` carry a one-line notice.

### What changed

- **`uv run kit version`** prints the kit's version, the version the church has taken
  in, and every entry of this changelog between the two (the newest alone when no
  version is recorded; see 0.4.2). `uv run kit version --read`
  records the kit's version as taken in, in `agent/kit-version`. When the two differ,
  `uv run kit next` and `uv run kit check` say so. A church's agent therefore notices
  an update it was not told about, the next time it works (`docs/updating.md`, "After
  an update: what changed").
- `AGENTS.md` has a new section, "Know which version you are on": what an agent does
  when the kit has changed. It reads the entries, does what a church has to do, looks
  over the church's flows, settings and own tools for what the new version could
  improve, offers that to the church, and only then records the version.
- `AGENTS.md` has a new section, "Where more than one tool can do a job, the church
  chooses": an agent weighs the tools for the church (set-up, weekly effort,
  steadiness, cost), says what it recommends, and gives the church the choice, at
  set-up and whenever a flow changes. `docs/start.md` asks for this at set-up.
- "Use a tool. Do nothing by hand twice" no longer tells an agent to replace every
  tool that works through a website with a program. It weighs the two: a program is
  steadier, but is the better tool only when its set-up stays simple for the church.
  A tool that works through a website is still a tool.

## 0.4.0: saving without git push, and checks to turn on (December 2026)

### What a church has to do

Nothing. A church that set its own `paths` for `push-to-github` should add `"custom"`
to it (`docs/updating.md`, "Moving from 0.3 to 0.4").

### What changed

- **`send-to-github`**, a second tool for the task `publish-the-data`. It sends what
  changed to the church's repository through GitHub's own web address with a token, as
  one saved change: text, pictures, removals and renames. It is for a machine where
  `git push` cannot be made to work, such as an agent that keeps its token in a secure
  store git cannot reach. An agent no longer has to write this for itself
  (`docs/publishing.md`, "Without `git push`"; `docs/with-muse.md`).
- **Checks that come with the kit**, in `checks/`. Each is off until a church turns it
  on in `config/<name>.toml`, where it also says from which day and for which places
  (`docs/checks.md`). The first is `posted-everywhere`: every sermon on the website has
  its passage and speaker and is posted to every place the church names.
- A check, the kit's or a church's own, can name `places` each sermon must be posted to.
- `uv run kit checks` lists the kit's checks beside the church's, and says which are
  off.
- `AGENTS.md` has a new section, "Use a tool. Do nothing by hand twice": an agent does
  every action through a tool, writes the tool when there is none, and improves it when
  it falls short. `docs/ai-agents.md` says the same to the person working with one.
- Fixed: `push-to-github` did not send `custom/`. Its `paths` named `tools/`, where a
  church's own tools lived before 0.3.

## 0.3.0: a church's own, and products (December 2026)

A church can now make its own pieces of sermon data, tasks, tools, checks and products,
in the kit's formats and in a folder of its own. The website has been set apart from
the tools as a product, with guides of its own. `docs/updating.md`, "Moving from 0.2 to
0.3", says what to do; for most churches it is `uv run kit migrate` and nothing else.

### What a church has to do

- Run `uv run kit migrate` after merging. It moves any tool of the church's own from
  `tools/` to `custom/tools/`, renames its settings and resources, and changes its name
  in the church's flows and records. A church with no tools of its own has nothing
  moved.
- A tool of the church's own is now called with `custom-` in front:
  `tools/slide-church/` becomes the tool `custom-slide-church`. Tell the church's agent.
- A flow step that named the tool `sermon-index` must be deleted. Building the website
  is no longer a step of a flow.

### What changed

**`custom/`: what a church makes for itself** (`docs/custom.md`).

- `custom/tools/`: the church's own tools. They were folders in `tools/` beside the
  kit's; `tools/` now holds only the kit's, and `uv run kit check` reports anything
  else there.
- `custom/tasks/`: a task of the church's own, for a job the kit has no task for.
  Before, a tool could only do one of the kit's tasks.
- `custom/pieces/`: a piece of sermon data of the church's own, kept on the sermon's
  record and held to its shape as strictly as the kit's.
- `custom/checks/`: a rule of the church's own that `uv run kit check` holds every
  sermon to, as an error or a warning. `uv run kit checks` lists them.
- `custom/products/`: something else made from the sermon data.
- Everything in `custom/` is called with `custom-` in front of its name, so it can never
  collide with something the kit has or later gains.

**Products** (`docs/how-it-works.md`). A tool changes a sermon's data; a product only
reads it. The website, the Sermon Indexer, is a product: it has moved from
`tools/sermon-index/` to `tools/make-website/`, the task `build-the-website` is gone,
and its guides are its own (`tools/make-website/README.md`), published at
solafide.dev/sermon-indexer. `uv run kit make website` builds every product, and
`uv run kit make website NAME` one. `uv run kit products` lists them.

**Sections of your own on a sermon's page.** `[[blocks]]` in `config/make-website.toml`
adds a section to every sermon's page that shows one piece of the sermon's data, the
church's own pieces included (`tools/make-website/docs/sections.md`).

**Shaping what an agent is asked** (`docs/settings.md`). Beside the settings a prompt
has blanks for, every tool an agent does now has the setting `instructions`, given to
the agent after the tool's prompt, and a church can replace a tool's prompt with its
own in `config/<tool>.prompt.md`. `uv run kit tool NAME --prompt` prints what the agent
is asked.

**Tools.**

- `make-video` has the setting `keyframe_seconds` (10 by default), for podcast hosts
  that refuse a video whose key frames are far apart.
- `write-posts` has the setting `per_place`, which gives one place its own voice, its
  own title pattern, or both.
- `post-podcast` has the setting `send`: `"audio"`, or `"video"` for a host that takes
  video.

**The check.** A sermon that finished a flow the church has since deleted is no longer
warned about.

**Guides.** `docs/contributing.md` is now `docs/custom.md`, rewritten. `docs/website.md`
has become the Sermon Indexer's guides. `docs/with-muse.md` no longer says to try
`git push` first; `docs/flows.md` warns about `go --start` with more than one starting
flow; `docs/automate-the-week.md` says how to cut a whole service.

## 0.2.0: tasks, tools and flows (December 2026)

The kit has been rebuilt around the whole of what a church does with a sermon, not only
the website. `docs/how-it-works.md` is the overview; this entry says what changed for a
church that was already using it.

### Since it was first released

- **15 December 2026: a tool no longer says whether it has been tested.** The `tested`
  line is gone from every `tool.toml`, from `uv run kit tool` and from `docs/tools.md`.
  A tool of your own that still has the line works as before: the line is ignored, and
  can be deleted.
- **14 December 2026: the website is built and published in two jobs.** A church's
  move to this version showed why. Published in the same job that built it, a site could be
  refused in the instant after it was uploaded ("No artifacts named github-pages were
  found"), and running the failed job again built and uploaded a second copy, which
  GitHub refused as well ("Multiple artifacts named github-pages"). Publishing is now a
  job of its own, and **Re-run failed jobs** runs it alone. A church that already has
  0.2.0 gets this by updating (`docs/updating.md`); there is nothing else to do.

### What changed

**The shape of it.** Four ideas now hold everything together:

- A sermon's **record** holds every piece known about it, and what filled each piece.
- A **task** is one job done on a sermon, with a contract: what it needs and what it
  hands back.
- A **tool** does a task: a program, a job for the agent, or a person handing something
  over. There are 22, each in its own folder in `tools/` (`docs/tools.md`).
- A **flow** is a church's job written down: the tools in order, with pauses for people.
  Six examples come with the kit (`flows/examples/`), and `uv run kit plan` drafts one.

**One set of commands,** run from the top of the repository:

| Before, from `tools/sermon-index` | Now |
| --- | --- |
| `uv run python -m sermons.sync` | The flow's first step. `uv run kit go --start` looks for new sermons and does every step a program can. |
| `uv run python -m sermons.transcribe` | The step that uses the tool `transcribe`. |
| `uv run python -m sermons.summarize` | The step that uses the tool `read-transcript`. |
| `--only <id>` | `uv run kit do SERMON STEP --again` |
| `uv run python -m sermons.check` | `uv run kit check` |
| `uv run python -m sermons.build` | `uv run kit make website` |
| Editing `data/overrides.json` | `uv run kit set SERMON PIECE VALUE` (`docs/fixing-things.md`) |

**Settings.** `church.toml` keeps `[church]` and `[branding]`. Every other section has
moved to the tool it belongs to, as `config/<tool>.toml`, and each tool carries its own
defaults. Files a tool needs go in `resources/<tool>/` (`docs/settings.md`).

**The data** is in format 2 (`docs/data-format.md`). A sermon's summary, topics and
sections are in its record, so `data/summaries/` is gone. Where it is posted is under
`places`. Each piece notes whether a person, a program or an agent gave it, and a
person's word is never replaced by a tool. `data/overrides.json` is gone. Sermon ids, and
so every address on the website, are unchanged.

**New work the kit can do:** take in a recording, level it, cut the sermon out of a
whole service, grab a frame, draw a slide, make a video, make subtitles, write the words
for each post, post to YouTube, a podcast and Facebook (as jobs for the agent), hide a
live stream, import a folder of old recordings, and push the result.

**An agent is the language model.** Where a step needs judgement, the kit writes the job
to a file, the agent answers in a file, and the kit checks the answer against the
task's contract. Google's Gemini can answer in the agent's place
(`answered_by = "gemini"`). `docs/ai-agents.md` has the whole of it.

**`agent/`.** `agent/flow.md` is retired: the flow in `flows/` is the job, and the kit
writes its page. `agent/tools/` is retired: a church's own tool goes in `tools/`
(`docs/contributing.md`). `decisions.md`, `hurdles.md`, `setup.md` and `log/` stay.

**The website** keeps its pages and its addresses. It now reads where a sermon plays
from `places`, so a sermon posted as both audio and video shows one first with a button
for the other (`player` and `switch`), and a place marked hidden is no longer played
from. Its settings moved from `[site]`, `[source]` and `[bible]` in `church.toml` to
`config/make-website.toml`. `[features]` is gone; its settings belong to the tools.

**GitHub** now only checks the data and publishes the website when something is pushed.
The schedule that gathered sermons no longer ships, and the workflow no longer needs a
`GEMINI_API_KEY` secret or permission to write to the repository.
`docs/on-a-schedule.md` has the ways to start the work, one of them GitHub on a clock.

**The licence** is MIT.

**The guides** are rewritten from scratch. `README.md` is the front door: who the kit is
for, then every guide. Guides that are gone, and where to look now:

| Gone | Now |
| --- | --- |
| `docs/getting-started.md` | `docs/start.md` (with an agent) and `docs/by-yourself.md` (by hand) |
| `docs/setups.md` | The "Ways to use it" guides, from `docs/automate-the-week.md` to `docs/your-own-flow.md` |
| `docs/sources.md` | `docs/website-from-posts.md` and `docs/settings.md` |
| `docs/weekly.md` | `docs/automate-the-week.md` and `docs/on-a-schedule.md` |
| `docs/backfill.md` | `docs/old-recordings.md` and `docs/fill-the-gaps.md` |
| `tools/sermon-index/AGENTS.md`, `tools/sermon-index/church.example.toml` | `AGENTS.md`, `docs/contributing.md`, and `uv run kit tool NAME` |

### What a church does

1. **Update, then move your data and settings** with `uv run kit migrate`.
   `docs/updating.md`, "Moving from the earlier layout", has every step. Keep your own
   `church.toml` when the merge asks; the move reads your settings from it.
2. **Decide what starts the work.** If GitHub used to gather your sermons on a schedule,
   it has stopped. `docs/on-a-schedule.md` has the choices.
3. **Before the first `uv run kit go --start`,** read about `since` in
   `docs/website-from-posts.md`, so the import does not reach further back than you want.
4. **If an agent runs your work,** have it read `AGENTS.md` and `agent/README.md` again,
   write the steps in `agent/flow.md` into a flow with you, and move any tool from
   `agent/tools/` into `tools/`.
5. **Run commands from the top of the repository** from now on.

## 0.1: the earlier layout

These entries are the history of the layout before 0.2.0, newest first. Much of what
they describe (`agent/flow.md`, `data/overrides.json`, `tools/sermon-index/` as the place
to run commands, the guides they name) has since been replaced; see above.

### A page for each agent, and three rules from the first agent-led set-up

- What we have found with each agent has moved out of `docs/start.md` into
  `docs/with-muse.md` and `docs/with-grokbot.md`. Start here is still the one link a person
  gives their agent; stage 1 now sends the agent to its own page.
- `agent/flow.md` is now the only place a step of the work is described.
  `agent/decisions.md` records changes and why, and each entry names the parts of
  `flow.md` rewritten for it, in the same commit.
- Stage 9 of `docs/start.md` says what counts as proven: the real action, with a file of
  the real size, with nobody helping, stopping only short of what the public sees.
- `docs/publishing.md` has more of what we found at each site.

**What a church does:** nothing is required. If an agent already runs your work, ask it
to read `AGENTS.md` and `agent/README.md` again.

### `agent/setup.md`: an agent keeps itself replaceable

The agent's folder has one more file, `agent/setup.md`: everything outside the
repository that the work depends on (the agent's own set-up, accounts, connections, keys
by name, programs, files kept elsewhere, what starts the work each week) and how to put
each back. `AGENTS.md` has a new section, "Stay replaceable", and stage 9 of
`docs/start.md` ends with a test: could another agent do next Sunday's sermon from the
repository and one person alone?

**What a church does:** nothing is required. If an agent already runs your work, ask it
to read `AGENTS.md` again and write `agent/setup.md`.

### Keys are made again, not backed up

`AGENTS.md` and `docs/start.md` now tell an agent that every key, token or id it makes
is written up the same day in `agent/setup.md` as the exact steps that made it, so that
another agent, or the same one after losing its machine, can make it again. The key
itself still never goes in the repository. (An earlier version of this entry told
agents to back keys up in the church's storage; that advice is withdrawn.)

**What a church does:** nothing is required.

### `agent/hurdles.md`, and when an agent may write a tool that posts

The agent's folder has one more file, `agent/hurdles.md`: every snag it has hit doing the
church's work and the way round it, read at the start of each session.

`docs/publishing.md` and `docs/start.md` now say what to do when an agent's own
connection shows a person an approval card for every post or save. A card that blocks
the work does not suit most churches for long, so the agent finds each such step at
set-up and replaces it: with a tool from the kit if there is one, otherwise with a small
tool of its own for that one step, which must refuse to post twice. A card stays only
where the person has asked to keep it.

**What a church does:** nothing is required.

### A rule for agents: the tools decide how the website's content is made

`AGENTS.md` now says that a sermon page's transcript, summary, topics and timed sections
are made by the kit's commands and prompts, that an agent answers a prompt exactly as
written, and that it does not ask the church how those should be done. A church's say
over them is the settings in `church.toml` and the list in `data/topics.json`.

**What a church does:** nothing is required. If you use an agent, ask it to read
`AGENTS.md` again.

### Start here: set-up by an agent, for someone who is not technical

A new guide, `docs/start.md`, is the way in. A person sends one message to an AI agent
that has its own computer; the agent reads the guide and does the set-up with them: a
GitHub account and the church's copy, questions about the church, a choice of how its
sermons will be handled, one sermon from start to finish, then the back catalogue. It
also says what we have found with each agent we have tried.

A second new guide, `docs/publishing.md`, is for an agent that takes one recording and
posts it to YouTube, Spotify and Facebook. It comes from one real run.

**What a church does:** nothing is required.

### The agent keeps what it knows in `agent/`

A new top-level folder, `agent/`, holds what a church's AI agent knows about doing that
church's work: how the work is done (`flow.md`), what was decided and by whom
(`decisions.md`), tools the agent wrote (`tools/`), and a log of each run (`log/`).
`AGENTS.md` tells the agent to read it at the start of a session and to write it as it
works. `agent/README.md` has the formats. This is so a church can change agents without
losing how its work is done, and so someone can see what happened when a thing goes
wrong.

Because a church's repository is public, `check` now reads every text file in `agent/`
and reports a key, password, sign-in code, email address, phone number or link to a
private file as an error. It finds the obvious ones only.

**What a church does:** nothing is required. If you use an agent, ask it to read
`AGENTS.md` again. Its next run will start the folder.

### The project is now called Sermon Kit

The project as a whole is Sermon Kit: a church's sermons as plain files, and the tools
that work on them. The Sermon Indexer keeps its name and is one of those tools, in
`tools/sermon-index/`. The project's repository moved to
`github.com/solafide-dev/sermon-kit`; GitHub redirects the old address.

**What a church does:** nothing is required. If you added an `upstream` remote by hand,
point it at the new address:
`git remote set-url upstream https://github.com/solafide-dev/sermon-kit.git`.

### The guides are rewritten

Every guide in `docs/`, the `README.md` and both `AGENTS.md` files were rewritten for the
new shape of the project.

| Before | Now |
| --- | --- |
| `docs/look.md` | `docs/website.md`, which also describes the site's pages and Scripture. |
| "An agent does it" in `docs/weekly.md` | `docs/ai-agents.md` |
| (none) | `docs/how-it-works.md`, an overview, and `docs/setups.md`, the setups we have tested. |

### The repository is rearranged around the church's data

A church's repository now holds its settings, its sermons and its branding at the top,
with the tools in `tools/`. Nothing about the built site changes: a test church's site
came out file-for-file the same before and after.

**What moved**

| Before | Now |
| --- | --- |
| `site.toml` | `church.toml` |
| `sermons/`, `tests/`, `pyproject.toml`, `uv.lock` | `tools/sermon-index/` |
| `data/bible/` | `tools/sermon-index/bible/` |
| `docs/` | Still `docs/`, with `data-format.md` added. |
| `AGENTS.md` (about the code) | `tools/sermon-index/AGENTS.md`. The top-level `AGENTS.md` is now for a church's agent. |
| `notes/` | Removed. Notes about building the tools are no longer part of a church's copy. |
| An assets folder of any name | `branding/` in a new copy. An existing folder keeps working. |

`data/` stays where it was and its format is unchanged.

**What a church with an older copy does**

1. Merge the new version (`docs/updating.md`).
2. Rename `site.toml` to `church.toml`. The settings inside are read as before. If you
   skip this, every command stops and says so.
3. Run commands from `tools/sermon-index` from now on, for example
   `cd tools/sermon-index` then `uv sync` and `uv run python -m sermons.build`.
4. Optional: move your assets folder to `branding/` and set `[branding] assets = "branding"`.
5. If you edited `.github/workflows/site.yml`, keep your schedule lines and take the rest
   from the new version.

### Added

- `[weekly] run_by` in `church.toml`: `"actions"` (GitHub gathers, transcribes and
  summarizes on a schedule; the default, and how every site worked before) or `"agent"`
  (an AI agent or a person does that work and pushes; GitHub only rebuilds). The workflow
  reads it. See `docs/weekly.md` and `docs/ai-agents.md`.
- `uv run python -m sermons.check`: checks `church.toml` and every data file, and changes
  nothing. The workflow runs it before each build, so a broken data file stops the deploy
  and leaves the published site as it was.
- `docs/data-format.md`: the data files written down, so other tools
  and agents can write them.
- Sermon records may carry `source_file` (the recording's original file name) and
  `published_to` (links where it was published). Sync keeps both.
- `tools/sermon-index/church.example.toml`: every setting as the starter ships it, to
  compare your own `church.toml` with.
- A "Save transcript as PDF" button on sermon pages, and a print layout.
- For churches that record whole services: `[features] sermon_only` and
  `[summarize] title_from = "image"`. See `docs/sources.md`.
- `sync --limit N`, to start with part of a back catalogue.

### Changed

- The guides now say to fork the project, so updates arrive with GitHub's "Sync fork".
- The workflow is named "Gather sermons and publish the site".
- `.env` is read from the church's folder first, then from the repository the tool sits in.
- Files ending in `.md` and a `templates` folder inside the assets folder are no longer
  copied into the built site.

### Fixed

- Transcribe no longer fails with a divide-by-zero when a transcription finishes within
  one clock tick.
