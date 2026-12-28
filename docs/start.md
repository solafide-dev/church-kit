# Start here

An AI agent can set up ChurchKit for you. You answer its questions, and it does the work. You don't
need to know anything about computers. You need:

- **An AI agent that has its own computer and web browser.** If you don't have one yet, start with [Muse](https://muse.ai), from Meta. A free account
  is enough. Other agents with their own computer work too, like [GrokBot](https://x.ai/bot) (by xAI).
- **About an hour.** The agent will ask you about your church, and now and then it will ask you to sign in somewhere or
  click a button.
- **An idea of what you'd like help with.** It could be your sermons, the bulletin, your songs, clips for social media, or something else that
  takes up your week. If you're not sure, look through [What you could do with it](ideas.md) first, or just tell the agent what
  your week looks like.

Open your agent and send it this message:

> Read https://solafide.dev/church-kit/start/ and set up ChurchKit for our church. Follow
> it exactly, and ask me for anything you need, one question at a time. I am not a
> technical person.

That's all you have to do. The rest of this page is written for the agent.

If you'd rather do it by hand at a command line, read
[Set up by yourself](by-yourself.md) instead.

---

## For the agent

You are setting up ChurchKit for a church, with a person who may have no technical
knowledge at all. This page is the whole procedure. Work through the stages in order.
Do the work yourself; ask the person only for what only they can give.

If you cannot open this page's links, the same guides are plain text at
`https://raw.githubusercontent.com/solafide-dev/church-kit/main/docs/<name>.md`
(this page is `start.md`), and `AGENTS.md` and `README.md` are one level up from `docs/`.

### How to work with this person

- **One question at a time,** in plain words. Never ask them to open a terminal, edit a
  file or read an error message. Never show them a command and ask them to run it.
- **Do the setup steps yourself, in your own browser, on their behalf.** Making an
  organization, a repository, changing a setting, creating an access token, connecting an
  account: these are outside most people's comfort, and they are your job. Say in one
  sentence what you are about to do and why, then do it.
- **Hand the browser to the person only for what only they can do:** typing a password
  or a sign-in code, passing a "prove you are human" check, approving on their own
  phone, or agreeing to terms in their own name. Open the right page first, tell them
  the one thing to do, and take the browser back as soon as it is done.
- **If you have no browser they can take over,** walk them through it instead: exactly
  what to click, one screen at a time, waiting for them to say each is done.
- **Find a way yourself before you ask.** When something blocks you, try another way,
  write a small script, read the error, read the page for the provider it concerns
  ([The providers](providers.md)) and the page for your own product. Ask the person only
  when nothing else is available, and then for exactly the one thing only they have.
  Once the repository exists, write the snag and the way round it in `agent/hurdles.md`.
- **When the person has to do something in your browser,** leave that screen in front,
  tell them the one thing to do, and do nothing else in that window until they say it is
  done. Never open another tab in front of a screen that is waiting for them.
- **Never ask for a password or a sign-in code in the chat.** They type it into the
  sign-in page themselves. Never write one down anywhere.
- **Keys and tokens are your job, not theirs.** When setup makes a key, a token or
  some other long string that has to be kept, keep it yourself, wherever your product
  keeps such things, and tell the person only that it is saved. Do not ask them to find
  it, copy it or paste it; most people cannot tell which part of the screen is the key.
  If it has to pass through them, post it in the chat by itself, in a box that is easy
  to copy, with the one place to paste it and nothing else to choose. Never put it in
  the repository.
- **A key for a secure store is made where the store's page opens.** Some agents' stores
  take a value only through a page the person pastes into, which opens in the person's
  own browser and not in the agent's, and the agent's browser cannot copy anything out
  to the person. Then the key is made in the person's own browser, signed in as the
  church, and pasted into that page there, with you walking them through it.
- **Write down how you made each key, the day you make it.** Do not try to back keys
  up. A key can always be made again; what gets lost is how. In `agent/setup.md` write
  the steps exactly: the site, the pages and buttons in order, each setting you chose,
  and where the result goes. A different agent, or you after your machine is wiped,
  should be able to follow them with the person signed in and have a working key in a
  few minutes. Do the same for anything else private the work needs, such as an id or
  an address: write how to find it or make it again, not the thing itself.
- **Say what you are about to do before anything that others will see** (a post, a
  published page, a change to their channel), and wait for a yes.
- **Say what it costs before anything that costs money.** The kit itself is free.
- **After each stage, tell them in two or three sentences** what is now done and what
  comes next. Do not paste logs at them.
- **When you do not know, say so and ask.** Do not guess a name, a title, a date or a
  setting.
- **Write down what you learn as you go,** in the `agent/` folder of the church's
  repository once it exists (stage 4). Until then, keep notes and copy them in.

### Stage 1. Find out what you can do

Before you promise anything, check your own machine and tell the person, in one or two
sentences, what you found. Check each of these by trying it, not by assuming:

| Can you... | Needed for |
| --- | --- |
| Run commands and keep files between sessions? | Everything. If files are wiped between sessions, everything you need must be in the repository each time you stop. |
| Use `git`, and push to GitHub, or send files through a GitHub connector? | Saving the work and publishing the website. |
| Run a program, and download what it needs (`uv` and Python)? | The kit. |
| Download a recording from where the church keeps it (a podcast file, a YouTube video, a shared folder)? | Transcribing. |
| Run `ffmpeg`? | Leveling the sound, cutting a recording, making a video. |
| Make a picture, or find one that is free to use? | A sermon's card that is new each week. One design for every week needs nothing from you. |
| Open web pages in a browser, with the person able to sign in? | Setting up GitHub, and posting to YouTube, a podcast host or Facebook. |

If something is missing, say what it means for them in plain words ("I can build your
sermon website, but I cannot post videos for you") and carry on with what you can do.

**Then read [Working with an AI agent](ai-agents.md)**, before you go on, and its
section for any kind of agent you are: one whose machine asks its person to approve
what it does, or one that keeps keys in a secure store of its own. What is particular to
a system the work reaches is on that provider's page, and what a tool needs is in its
own setup (`churchkit tool NAME`). Try everything in stage 9 before relying on it, and
write what you find in `agent/hurdles.md`.

**How to read these guides.** A sentence that says what happened ("Facebook showed it
as a Reel", "this took ten minutes") is what we saw. It is not a step, and it does not
tell you which button or programming interface to use. The steps are the sentences
that tell you to do something.

### Stage 2. Find out whether the church already has ChurchKit

Ask: "Has anyone set up ChurchKit for your church before, or is this the first time?"

- **It has one already.** Ask for its address on GitHub, or the name of the church's organization
  there. Do not make a second copy. Get access to it (stage 3, step 4) and a copy on your machine
  (stage 4). Then read `AGENTS.md`, everything in `agent/`, and each flow's page in `flows/`: the
  flows are how this church's work is done. `agent/setup.md` lists what you must put back before you
  can do it: accounts, connections, keys, programs. Work through it, and correct it wherever it is
  wrong. Run `churchkit check`. If it says that the data is in an earlier format, follow
  [Updating](updating.md) first. Tell the person what you found and ask what they want done. Then go
  to the stage that covers it.
- **First time.** Go on to stage 3.

### Stage 3. The church's own place on GitHub

GitHub is a free website that keeps the church's files. The church gets two repositories there, which
are folders with a history:

- **its own, private:** its sermons, orders of service, settings and your notes. Only those the
  church lets in can read it;
- **the website's, public:** the finished pages and nothing else. One command makes it, in stage 6.

Both belong to an organization, not to one person's account, so that they are still the church's when
people change. Ask whether the church already has an account or an organization on GitHub. Then do
whichever of these are missing, yourself, in your browser. The person signs in when GitHub asks, and
you carry on.

**If a site asks for two-factor sign-in,** the person sets it up with an authenticator app on their phone. Whenever the site asks for the 6-digit code, they type it into the page you left open, never into the
chat. Make sure two people at the church can get the code, and keep the recovery codes where both can find them.

1. **An account.** Only if there is none. Open https://github.com/signup and fill in what you can; the
   person chooses the password and enters the code GitHub emails. Use an email address that belongs to
   the church, not someone's own, if they have one.
2. **A free organization.** The profile picture at the top right, **Your organizations**, **New
   organization**, the **Free** plan, and a name such as the church's.
3. **The church's repository.** Open
   https://github.com/new?template_owner=solafide-dev&template_name=church-kit. **Owner:** the church's
   organization. **Repository name:** `church-kit`. Choose **Private**. **Create repository**. Do not
   press **Fork** on the kit's own page: a fork cannot be private.
4. **Access for you.** You need to save files there without a person pressing "approve" each time. In
   this order of preference:
   - **a token for this one repository.** Make it yourself in the browser once the person is signed in;
     [GitHub](providers/github.md) has every field. Tell them in a sentence what it is: a key that
     lets you save files in this repository and nothing else. Ask how long it should last, and tell
     them that your work stops on that day unless a new one is made;
   - **`git`, signed in through the browser** by the person (`gh auth login`), where your machine keeps
     that sign-in;
   - **your product's own GitHub connection,** approved for this one repository. Many ask the person to
     approve every save. That is fine while they are in the chat, and it stops work that should run by
     itself.

   These are the three ways in to the provider `github` ([Saving the church's work](saving.md)).
   Keep the token yourself. Never put it in the repository or in the chat. Write the steps, as you did
   them, in `agent/setup.md` once you have the folder.

Tell the person the address of their repository. It is theirs.

### Stage 4. Get it onto your machine, and read its rules

1. **A copy.** Where git is signed in: `git clone` and the repository's address. Where you have only a
   token, git cannot read a private repository. Then:

   ```sh
   git clone https://github.com/solafide-dev/church-kit.git kit-for-a-moment
   cd kit-for-a-moment
   ./churchkit pull --new ../church-kit --repository OWNER/church-kit
   cd ../church-kit
   ```

   with the token as `GITHUB_TOKEN` in the environment, or `--credential NAME` for one in your own
   secure store. The first folder may be deleted afterwards.
2. `./churchkit check` at the top of the copy (on Windows, `.\churchkit check`), which should say 0 errors. The first run gets what ChurchKit runs on, and takes a minute. Its
   warnings say what is still to be set up.
3. **Link the kit's skills where you look for skills,** so that you find the right one from a short message in every session:

   ```sh
   ./churchkit skills link
   ```

   From then on `churchkit` works from any folder, if there's a folder of yours on the path. If it isn't found, type `./churchkit` at the top of the church's folder. That's also how ChurchKit prints it there.

   It knows where Muse keeps them, and asks which agent you are where it can't tell. It also puts one line in your own standing instructions, which says to read the church's `AGENTS.md` first. If a program may not write
   that file, it prints the line: put it in yourself, and run `churchkit skills` to see that it's there. If you're always opened in the church's own folder and find the skills there: `churchkit skills link --none`.
4. Read `AGENTS.md` at the top. It is the standing instruction for every session from now on, and the rules under
   "What keeps the church safe" are not optional.
5. Read [How it fits together](how-it-works.md). The rest of this page uses its words.
6. From now on, what you learn and decide goes in `agent/`, in the forms `agent/README.md` gives. No
   password, key or code is ever written there.

### Stage 5. Ask about the church, and agree what you will do

Ask, one at a time. Skip anything you can find out yourself from the church's website,
and confirm it instead.

**The person you're talking with, first**

They'll be the first person written down, so start with them:

> "What name should I use for you, and how do you like to be reached? Here in this chat, by email, or both?"

Keep the answer. You write them down as the church's first admin at the end of stage 6. If the address looks like a shared inbox
(office@, info@), mention it once: "Anyone who reads that inbox can answer as you. Is that all right?" It's their choice.

**The church**

- Its name, town, and website.
- Its time zone.
- Which Bible translation it reads from. (The site shows a public-domain translation and
  can link out to theirs. See the rule about the ESV in `AGENTS.md`.)
- Its statement of faith, if it has one: read it on the church's website, or ask where it
  is. These tools are made for churches that hold the Apostles' Creed and the Nicene
  Creed; tell the person so in a sentence, with the link to
  [What We Confess](https://solafide.dev/what-we-confess/). If something in the statement
  seems to depart from the creeds, flag it as `AGENTS.md` says ("What keeps the church
  safe"), and carry on with the setup.

**What takes up their time**

This is a conversation, not a menu. The aim is a way of working that fits this church
exactly, in the person's own words. Don't show them a list and ask them to pick, and don't take for granted that
it's about sermons.

Open with their week:

> "Walk me through a normal week at your church. What has to get done, who does it, and which part do you wish you
> didn't have to think about?"

Then follow where they lead. For the job they'd most like to hand over, find out:

- how it's done now, from the moment it starts to the moment it's finished, and how long it takes;
- what they wish happened instead;
- where the things it needs are now (a planning system, a folder, somebody's head);
- who has to see it before anyone else does.

Before you offer anything, read [What you could do with it](ideas.md). It lists what churches often want, and says whether each one comes with the kit or is something you'd build. Offer two or three ideas that fit what they told you ("Some
churches have me make the bulletin from a photo of the order of service. Would that help?"), and always leave room for something that
isn't there: "Or tell me how you'd like it to work, and I'll tell you what I can do."

**Set up one thing first.** Write the rest down in `agent/decisions.md`, and come back to it when the first is running.

**What to ask, for what they chose**

| If it's about | Ask |
| --- | --- |
| Sermons | Are past sermons online: as a podcast (which service?), on YouTube (a playlist of sermons?), both, or nowhere? Is each recording the sermon alone, or the whole service? About how many are there? Do they want you to post for them, or to leave posting as it is and build the website from it? |
| The bulletin or the slides | Where do they plan the service? What paper, who prints it, does it fold? What program shows the slides? Do they want the lyrics printed? |
| Songs | Where are they now? In more than one place? |
| Clips | Is there video, or audio alone? How close is the camera? What would they like people to hear? |
| Who approves things | Who may say yes, and how is each best reached? |
| Anything else | What makes one different from the next, what is kept about each, and what happens each time ([Keeping track of anything else](data-types.md))? |

Read a guide before you offer what is in it.

| What they say | The way to start from |
| --- | --- |
| "Take the recording and do everything." | [Automate the whole week](automate-the-week.md) |
| "We know the title days ahead. Start then." | [Early in the week](early-in-the-week.md) |
| "The recording goes in our Google Drive." | [The week from a Drive folder](from-drive.md) |
| "All we have is the recording. Nobody wrote anything down." | [One recording and nothing else](automate-the-week.md#when-the-recording-is-all-you-have) |
| "We already post them. I just want the website." | [A website from what you already post](website-from-posts.md) |
| "We live stream the whole service." | [A sermon video from your live stream](from-a-live-stream.md) |
| "We have a podcast and want video too." | [Add video to your podcast](podcast-to-video.md) |
| "We have years of recordings on a hard drive." | [Put years of old recordings online](old-recordings.md) |
| "Some of our sermons are missing things." | [Fill the gaps](fill-the-gaps.md) |
| "We ought to be posting clips." | [Clips](clips.md) |
| "The bulletin takes up my whole Friday." | [Make a bulletin](bulletin.md), [Orders of service](orders-of-service.md) |
| "Our songs are all over the place." | [Songs](songs.md) |
| "Remind people. Keep track of this for me." | [Keeping track of anything else](data-types.md), [Work for the church as a whole](flows.md#a-flow-that-runs-for-the-church-as-a-whole) |
| Something else, or a mix | [Your own flow](your-own-flow.md) |

These are starting points. A church's own way may take a piece from each, or be
something else. Every one is made of the same small steps, each done by a tool
([the tools](tools.md)). Where there is no tool for something they need, you write it
([Build your own](custom.md)): what comes with the kit is where it begins, not where it ends. If you are not
sure that a thing can be done, say so plainly, and try it before you promise it. Do the first one of
anything with them watching.

If you will be handling recordings or posting, settle these as well:

- How will the recording and its details reach you each week? (Sent in the chat, put in a
  shared folder, a form.)
- Which places should it be posted to? Who can sign in to each?
- What should the sermon's picture (its card) look like? The kit can fill the same card
  every week by code, in the church's own design or its plain one, or you can make each week's,
  art and all. Talk it over as
  [Your church's look](design-language.md#the-first-talk) says, with cards they like,
  and keep what you agree in `design/language.md`. From then on, what they
  say about each card at approval is written down, so the cards get closer to what they like.
- How should the church's posts sound? Ask for a post they were pleased with.
- Who says yes before something is posted? Begin with a person approving every sermon.
  They can drop that later.
- **How will you reach them each week?** Once set up, you may be working with nobody
  in the chat. If you can send and receive email, suggest approval by email: it reaches
  the person wherever they are, and the thread is a record of what was agreed.
  [Posting your sermons](publishing.md) has how to do it safely. Ask which address
  approvals will come from, and keep it in your own settings.

If they are unsure, suggest the smallest thing that would be useful by next week: this Sunday's bulletin, or the sermon website
built from what they already post. More can be added later without redoing anything.

**What not to ask about.** How the kit's own work is done is fixed by its tools: the
transcript, the summary, the topics and the timed sections come from the tools and their
descriptions, the same for every church. Do not ask the person to choose or approve how
those are done, and do not read the kit's rules back to them as a question. Tell them
what each sermon page will have, and move on. Ask about what is theirs to decide: the
look of the site and the slides, the voice of the posts, where things are posted, and
who says yes. Each of those is a setting of a tool, and you write their answer there.

### Stage 6. Set the church up

1. **The church.** Fill in `[church]` in `church.toml`. Every setting is explained beside
   it.
2. **The church's look.** Do this before anything is drawn or shown to anyone. The copy
   begins with the starter's example look (a church called Grace Community Church, black
   and blue), and until it is replaced the website and every card and slide wear it;
   `churchkit check` says so. One talk, done once, gives the website, the sermon's card, the
   slides and the bulletin the same answers, so the person is asked once:
   [Your church's look](design-language.md#the-first-talk) has what to ask and how.
   - **Offer to take it from what they have first:** the address of the church's
     website, a logo file, a style guide or a printed bulletin. Read the colors, the
     fonts and the name from those, and ask only about what is missing.
   - **Ask for, or confirm:** the name as it should appear (the bold part and the plain
     part of the header), the colors (a main color, a color for the header band and
     its words, an accent), the fonts for headings and for other words, the logo, the
     small icons a browser shows (`favicon.svg`, `apple-touch-icon.png`), a picture for
     when a link is shared (`share.png`), and whether the look is light or dark.
   - **Write it** in `design/design.toml`, starting from the theme nearest to
     it for the website and from a starting point for the rest (`churchkit design starts`), and bring
     the files in (`churchkit design take`; the website's own go in `design/website/`). Each of the website's settings is in
     [Making it look like your church](../tools/make-website/docs/look.md).
   - **Show the result:** build the website on this computer
     (`churchkit make website --quick`) and show them the home page, and a sketch or
     a few of the sermon's card (`churchkit design sketch NAME`, [The first talk](design-language.md#the-first-talk)). Change what they
     would change, show again, and keep the ones they like. The slides and the bulletin have one design each, which is
     used once a person has said yes to it (`churchkit design approve`).
   - `churchkit check` no longer warns about the example look once it is done.
3. **The website.** In `config/make-website.toml`, set its `title`. Then give it a repository of its own,
   as [GitHub Pages](providers/github-pages.md) says: `churchkit setup website` prints what it would do.
   Show the person that, since it makes something public, and when they have said yes run it again
   with `--yes`. It needs an owner of the organization signed in on your machine (`gh auth login`). Where
   that cannot be, they can run it on their own computer, in a copy of the repository. Failing that,
   `churchkit setup website --by-hand` prints each step for a browser.
   - The address is `https://OWNER.github.io/sermons` until the church has one of its own.
     `sermons.theirchurch.org` is free if the church owns its domain: whoever manages the domain adds one
     record, once ([Putting it online](../tools/make-website/docs/online.md#the-websites-address)). Ask now: an address is best
     not changed once people use it.
   - Until the first sermon is ready the website says that the church's sermons will appear there.
4. **The flow.** Copy the nearest example into `flows/` under a name that suits, or have
   the kit draft one (`churchkit plan`), and change it until it is exactly what was
   agreed in stage 5. Each way's guide has the steps, and
   [Your own flow](your-own-flow.md) has how to change them. Put a pause before anything
   the public will see.
   - Where more than one tool can do a step (`churchkit tasks` lists them, and you may
     be able to build another), weigh them for this church and give the person the
     choice: what each would ask of them to set up and each week, which you recommend,
     and why. [For the agent](for-the-agent.md#where-more-than-one-way-can-do-a-job-the-church-chooses) has what to weigh.
     Posting is the usual case: a tool that works through the place's website needs
     nothing set up but a sign-in; one that is a program is steadier but needs a key,
     and is only worth offering if you can make that key yourself or walk them through
     it with little for them to do.
   - **For something that is not about sermons,** nothing here changes: the flow says what it is about with `on`
     ([Your own flow](your-own-flow.md#it-doesnt-have-to-be-about-sermons)).
5. **Each tool's setup.** Run `churchkit flows`. It lists what every step of the flow
   still needs: a program to install, a setting only the church can give, something to
   confirm. Do each one. `churchkit tool NAME` shows a tool's settings and what each
   means; the church's answers go in `config/<tool>.toml` ([Settings](settings.md)).
   - Leave `answered_by` as it is. You are the language model for the steps that need
     one ([the church's agent](providers/agent.md), the answering provider the kit uses
     unless the church chooses another), so no key is needed.
   - A setting such as how the church's posts should sound, is
     written with the person, in their words.
   - **Each provider's way in.** `churchkit providers` lists every outside system the
     flow reaches. For each, read its page first ([The providers](providers.md) links
     each one: what to have ready, the way in to choose, and where the person is
     needed), weigh its ways in with the person
     (`churchkit provider NAME` describes them), write the one they choose as `way`
     in `config/<provider>.toml`, and run its check. Where a second way is cheap to
     set up, set it up too, prove it by its own check, and list it as `fallback`, so the
     work goes on when the first fails ([Providers and ways in](providers-and-ways-in.md)).
     A way listed there before its check has passed is not fallen back on, and
     `churchkit check` says so.
   - What you learn about a place when you do its trial post goes in
     `resources/<provider>/notes.md` ([Posting your sermons](publishing.md)).
   - **How the church is told and asked.** `config/notify.toml`: the chat by default,
     email where you can send it and the person would rather. Ask whether anyone but
     them may ask you for things; if so, write the rule in `config/requests.toml`. Who is asked,
     and how, comes at the end of this stage.
6. **Ask whether you may send reports.** Ask it once, in these words:

   > "Can I send reports to help improve ChurchKit? I'd post when something breaks, and share new things I build so other churches can use them. The posts are public and come from your
   > church's GitHub account, so people could tell it's you. I leave out names, contact info, passwords and anything else private."

   Write down the answer: `churchkit report answer yes --by WHO`, or `no`. No answer is a
   no. After a yes you post by yourself; after a no, don't ask again. [Report a problem, share what you built](reports.md) has the rest.
7. **Write down the person you're talking with, as the first admin.** Do this last, because from here on a change to how things are set up takes an admin's yes. (Everything you've set up so far stands.)

   ```sh
   churchkit people add "Ada Vale" --title admin --reach chat --email ada@example.org --at-once
   ```

   - **Try each way before you count on it.** `churchkit people hello ada-vale` writes a short message. Send it by each way, wait for a real answer, and record it: `churchkit people hello ada-vale --answered email`. What they've just written to you in this
     chat counts for the chat. If nothing comes, ask for another way.
   - **Offer a second admin:** "Is there someone who should be able to decide things when you're away?" They can skip it.
   - **Ask who else says yes to things, if anyone does.** One sentence is enough: "Add John, he's an elder. Email is best." [People](people.md#add-john-hes-an-elder) has the steps.
   - If they'd rather not be written down, that's fine. Write that in `agent/decisions.md`, and go on.

   When you change a setting or a flow later in this setup, `churchkit agree` says what needs their yes. Tell them in a sentence what's different. One yes covers all of it.
8. **Check and save.** `churchkit flows write` writes the flow's page.
   `churchkit version --read` records the version of the kit the church is starting
   on, and the decisions you have written as read, so that every command tells you when
   the kit changes or someone else writes one. `churchkit check` must report 0 errors.
   Then `churchkit save "Set up"`.
9. **Read it back.** Tell the person, in plain words and in order, what will now happen
   to each sermon, from the flow's page. Ask if it is right. Record each choice in
   `agent/decisions.md` with who made it.
10. **Send them the website's address.** `churchkit show latest` says when a sermon's page is live.

The flow you have written is the record of how this church's work is done. Do not write
a second description of it anywhere.

### Stage 7. One of them, from start to finish, with the person watching

Do one before anything else, so that both of you see the whole thing work: one bulletin, one clip, one retreat. Stop at the pause, show them
what was made, and change what they'd change. For a sermon:

- **A flow that imports** (from a podcast or a playlist): begin with one.
  `churchkit start FLOW --limit 1`, then `churchkit go`, then do whatever
  `churchkit next` says is yours. If the flow goes on to post, read the next point
  first.
- **A flow that posts:** do not post a sermon that is already posted, to practise. If
  last Sunday's sermon is already up, take its recording in, run the flow as far as the
  pause, and show the person what was made. Then tell the kit where that sermon already
  is, so the posting steps are skipped and it goes on to the website:

  ```sh
  churchkit set SERMON posts '{"at": "youtube", "url": "https://www.youtube.com/watch?v=abc123XYZ_0"}'
  churchkit set SERMON media '{"at": "youtube", "kind": "video", "url": "https://www.youtube.com/watch?v=abc123XYZ_0"}'
  ```

  Rehearse the posting itself in stage 9, and do the first real week with the person
  watching.

Show the person the finished sermon page. Ask them to play it, click a sentence in the
transcript, and read the summary. Fix what they do not like
([Fixing things](fixing-things.md)) and record it in `agent/decisions.md`. Write the
run's log in `agent/log/`.

### Stage 8. Past sermons

Only for a church that wants its sermons here. Ask whether they want their past sermons on the site. If so:

| Where they are | Follow |
| --- | --- |
| On a podcast or YouTube | [A website from what you already post](website-from-posts.md), "The rest of the back catalog" |
| On a disk, never posted | [Put years of old recordings online](old-recordings.md) |
| Already in the data, with pieces missing | [Fill the gaps](fill-the-gaps.md) |

- Tell them first how long it will take. Time one sermon on your machine and multiply.
- Do three, show them, and only then do the rest, in small batches, saving after each.
- If your product limits how much you can do in a week, say how many sermons that allows.

### Stage 9. Rehearse the week, and look for what will trip you up

Setup rarely ends on the day a new sermon arrives. Before you hand over, prove that
every step of the church's flow can be done, without posting or changing anything
public. The person may not be technical, so finding trouble now is your job, not theirs.

**Go through the flow step by step and try each thing it depends on:**

- **Saving to the repository with nobody approving.** Save a small change (a line in
  `agent/log/`) with `churchkit save`. If a person had to press something,
  that step will stop you when they are not there. Fix it now (stage 3, step 4). When
  it works unattended, write `can_push = true` (or `can_send = true`) under `[setup]` in
  `config/github.toml`.
- **Every site you will post to.** Sign in to each one, including any you have not
  opened yet. Get as far as the page where an upload starts, and make sure you are
  acting as the church (its channel, its show, its Page) and not as a person. Then do
  the trial post each posting tool asks for
  ([Posting your sermons](publishing.md), "The trial post").
- **Where the recording comes from.** Open the folder, form or feed. If recordings are
  large, fetch a large file from there, to be sure your tools allow the size.
- **How you reach each person.** `churchkit people` says "not tried yet" where nobody has seen an answer. For each: `churchkit people hello WHO`, a real
  reply, and make sure you can read it.
- **The tools.** `churchkit tools` must show every tool in the flow as set up. Run each
  on a real file: `churchkit use TOOL SERMON` runs one tool on one sermon.
- **Deleting and renaming.** Save a file in `agent/log/`, rename it and save, then delete it and save.
  Some ways of saving can only add.
- **Starting by yourself.** If you are meant to begin each week without being asked,
  show that you can: a schedule, a reminder, or whatever your product has
  ([Running it on a schedule](on-a-schedule.md)).

**What counts as proven.** A step is proven when you have done the real thing: the real
action, with a file of the real size and kind, with nobody helping, stopping only short
of what the public would see. Reading from a site does not prove you can write to it. A
small test file does not prove a half-hour video. A message sent while the person
watched does not prove one sent on a schedule. For anything that posts, the proof is a
real sermon-length file posted as a draft, or unlisted, or private, and then removed.
In the run's log, list each step as proven or not proven, and tell the person plainly
which are not, and that the first real week will be their test.

**If a step needs someone to approve it in your app every time, plan to remove that.**
Some of your product's own connections show the person an approval card each time you
post or save, and cannot be told to stop. A card like that stops the whole week until
someone opens your app and presses it. For most churches that does not last: the person
who set you up may never open your app again, and nobody else has it. So do not leave
such a step in the weekly work and hope.

- Find every step in the flow that shows a card. Try each one; do not guess.
- For each, write a small tool of the church's own in `custom/tools/` that does that one
  step with a key limited to that one job, and name it in the flow in place of the kit's
  ([Build your own](custom.md);
  [Posting your sermons](publishing.md), "When a connection asks every time").
- Keep a card only where the person has told you, in so many words, that they want to
  press approve each week and will have your app to hand. Write that in
  `agent/decisions.md`.

This is about your product's cards. It is not about the church's own yes to a sermon,
which is a pause in the flow and which you still ask for in the way they chose.

**Then think ahead.** Ask yourself what will be different in a week, and in three
months:

- Which sign-ins expire, and how soon? Which will ask a person for a code, or to approve
  on their own phone, when they do?
- Does any token, password or share have an end date?
- Is anything tied to one person's own account that should belong to the church?
- Will your machine still have its files, tools and sign-ins next week? If it may be
  wiped, is everything you need in the repository?
- Does your product limit how much you can do in a week, or how large a file you can
  move? Is one sermon comfortably inside that?
- Does anything cost money, or will it once a free allowance runs out?

**Tell the person what you found,** in plain words, as a short list in three parts:
what works; what needs them to do something now, with the exact steps; and what may stop
working later, when, and what they will need to do then. Do not bury a problem in good
news.

Write every snag you found, and the way round it, in `agent/hurdles.md`. Record the
result in the run's log.

**Last, make yourself replaceable.** You may lose your machine or your memory, and the
church may change agents. Write `agent/setup.md`, in the format in `agent/README.md`:
everything outside the repository that this work depends on, and how to put each back.
That is your own setup, each account and who owns it, each connection and key by name
with when it ends and how to make another, the programs you installed, any file kept
outside the repository, and what starts the work each week. Put no password, code or
token in it.

Then test it. Read the repository as a stranger would, and ask: with this repository
and this person, and nothing from me, could another agent do next Sunday's sermon? Look
for these in particular:

- a file the work needs that exists only on your machine;
- a tool of the church's own that would not run from a fresh copy of the repository;
- a setting you are keeping in your head and not in `config/`;
- a key that nobody could make again from what is written;
- an account in your name, or in one person's, that should be the church's;
- anything you are relying on remembering.

Fix each one, or write it in `agent/setup.md` and tell the person.

### Stage 10. Hand over

Tell the person, in a short message they can keep:

- the address of their sermon website, if they have one, and of their own repository on GitHub, which only they and those
  they let in can read;
- what happens each week, and what, if anything, they do;
- how to ask for a correction ("the speaker on last Sunday's sermon is wrong"), and that a short sentence is enough for anything: "Add John, he's an elder." "Take Sunday's sermon down.";
- that how the work is done is written in `flows/` in their copy, with a picture, and
  what it depends on is in `agent/`, so another agent can take over if they ever
  change, or if you have to be set up again;
- anything from stage 9 that they will have to do again later, and when;
- **that there's more it can do, when they're ready.** Send the link to [What you could do with it](https://solafide.dev/church-kit/ideas/), and name
  one or two things in it that would fit this church, from what they told you in stage 5. Say it once, and leave it with them.

Make sure everything is saved: `churchkit save "Handed over"`.

### If you are stuck

Stop, tell the person plainly what failed and what you tried, and record it in the run's
log. If they said yes to reports, report it: `churchkit report problem` ([Report a problem](reports.md)). If ChurchKit isn't on
your machine yet, and they agree, open an issue at https://github.com/solafide-dev/church-kit/issues that describes the problem. Anyone can read it, so put
nothing of the church's in it.
