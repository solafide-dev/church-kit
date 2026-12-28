# Facebook

The church's Facebook Page, where each sermon's video goes up as a post with its title,
its words, its picture as the cover and its subtitles as captions, and a [clip](../clips.md) of one as a
Reel, as a story, or as both. The kit looks on the Page first, so nothing is posted twice.

This page is for the church and for its agent. The church can hand the agent the
section "What to ask your agent to do" as it stands.

## Which way in to choose

There are three ways in.

- **`token`, set up with a Meta system user.** A program posts with a token for the
  Page. The token belongs to the church's Business portfolio, not to anyone's own
  Facebook account: it never expires, it does not stop when someone changes their
  password or leaves the church, and nobody is asked to approve each post. It takes
  about an hour to set up once, and a person is needed for three small things on the
  way. **This is the way to choose for a church whose agent works with nobody
  watching.**
- **`website`.** The agent posts in a browser, signed in as someone who manages the
  Page. Nothing to set up but a sign-in, but it depends on that sign-in lasting, and
  Facebook often asks the account's owner to approve a sign-in from a machine it has
  not seen.
- **`built-in`.** The agent's own product's connection to Facebook. Some post a sermon
  as a short Reel with the words cut short, and some ask a person to approve every
  post. Try it before choosing it.

The rest of this page sets up `token` with a system user. A shorter, older route to a
Page token, from one person's own profile, is at the end; use it only where a Business
portfolio cannot be made.

## What to have ready

- **A person with full control of the church's Page,** signed in to their own Facebook
  in the browser the work is done in. They will type their Facebook password once.
- **The church's own mailbox,** one the church owns and the agent or the person can
  read. Meta sends a confirmation code there.
- **The church's organisation on GitHub,** where a short privacy page will go, in a small
  public repository of its own ([The privacy page](#the-privacy-page)).
- **Where the token will be kept:** the agent's own secure store, or `.env` on the
  machine that runs the work ([Settings](../settings.md), "Keys").
- About an hour, with the person close by for the three moments below.

## What to ask your agent to do

Give the agent this:

> Set up Facebook posting for our church by the kit's `token` way, with a Meta system
> user, as the page for the `facebook` provider says
> (https://solafide.dev/church-kit/providers/facebook/). Do every step you can. When
> you need me, leave that screen in front, tell me the one thing to do, and do nothing
> else in that window until I say it is done.

What follows is for the agent. The words in bold are Meta's own labels. Meta changes
its pages; where a label differs, look for the nearest one and write what you found in
`resources/facebook/notes.md`.

**Before you begin.** Find a way to do each step yourself before you ask the person.
Ask only for what is theirs alone: their password, a check that only they can pass,
terms in their name. When you need them, leave that screen as the tab in front and do
nothing else in that window until they have done it. Never open another tab in front of
a screen that is waiting for them: they will not find it.

### 1. The Business portfolio

A Business portfolio is the church's own place in Meta's business settings. It will own
the Page's place there, the app and the system user.

1. Open **`https://business.facebook.com/select/`**. It is headed **Select business** and
   lists every portfolio the person already has, with a **Create business** button.
   Start here, not at business.facebook.com's settings: those open whichever portfolio
   the person used last, which may belong to someone else.
2. If the church already has a portfolio, open it and go to step 2. Otherwise press
   **Create business** and fill in:
   - **Your business and account name:** the church's name, as people know it. It cannot
     contain special characters.
   - **Your name:** filled in from the person's profile. Leave it.
   - **Your business email:** the church's own mailbox, not the person's.
3. **Submit**, then **Done** on "Confirm your email address". No card is asked for.
4. Note the portfolio's id: it is the number after `business_id=` in every address from
   here on.
5. **Confirm the email.** Open **Business info** (left menu,
   `https://business.facebook.com/latest/settings/business_info?business_id=...`). The
   email has a **Pending confirmation** label. Use the menu beside it, **Get
   confirmation code**. Meta sends a code to the church's mailbox (subject "Confirm your
   email address"); type it into **Confirmation code** and **Submit**. The code expires
   in 60 minutes. Meta also sends a "Confirm your business email" link when the portfolio
   is made; either one confirms it. If you can read the church's mailbox, read the code
   yourself. Search the mailbox for it: a list that is already open may not show new
   mail for some minutes.

### 2. The Page

1. **Settings**, then under **Accounts**, **Pages**
   (`https://business.facebook.com/latest/settings/pages?business_id=...`). Press
   **+ Add**, then **Add an existing Facebook Page**.
2. In **Facebook Page name or URL**, type the Page's name. The Page's address does not
   find it. Other Pages often share the church's name: choose by the picture, then check
   the address and the **ID** the dialog shows under the Page before you go on.
3. **Next** past **Review people with Page access**. On **Review and send request**,
   tick the box that agrees to Meta's terms for the portfolio (below, "The terms"), then
   **Add Page**. A person with full control of the Page is approved at once.
4. The Page's row now shows **ID: ...**. **That number is the Page's id for the kit.**
   Write it as `page_id` in `config/facebook.toml`. It is public. It is not the number in
   the Page's own address (`profile.php?id=...`): Facebook's web address for programs
   does not answer to that one.

### 3. The app

The token is made for an app, and the app must belong to the church's portfolio.

1. Open **`https://developers.facebook.com/apps/`**. Someone who has never made an app is
   asked to sign up as a Meta developer first; that is free.
2. **Create App**. A notice, "There's a new way to create apps with Meta": press
   **Create app** to close it. Then the five steps:
   - **App details:** **App name**, such as "<church> Sermons" (30 letters at most);
     **App contact email**, the church's mailbox in place of the person's.
   - **Use cases:** under **Content management**, **Manage everything on your Page**.
     Nothing else.
   - **Business:** the church's portfolio. An unverified one is fine.
   - **Requirements:** "No requirements identified".
   - **Overview:** **Create app**. This agrees to Meta's Platform Terms and Developer
     Policies.
3. **The person types their Facebook password.** A dialog, **Please re-enter your
   password**, comes up over the page. Leave it in front and ask the person to type
   their password and press **Submit**. The app is not made until they do. Then Meta
   opens the app's dashboard; close **Welcome to the app dashboard**. The app's id is in
   the address.
4. **The privacy page.** Meta will not let the app go live without a link to a privacy
   policy that anyone can open. Make it as [The privacy page](#the-privacy-page) says, and
   open its address signed out of GitHub before you give it to Meta.
5. **App settings**, **Basic**: put that address in **Privacy policy URL** and **Save
   changes**. Change nothing else.
6. **The permissions.** On the dashboard, open the use case (**Customize the Manage
   everything on your Page use case**, or **Use cases**, then the use case). In
   **Permissions and features**, `business_management`, `pages_show_list` and
   `public_profile` are there already. Press **Add** beside **`pages_manage_posts`** and
   beside **`pages_read_engagement`**. No review is asked for.
7. **Go live.** **Publish** in the left menu. It says "All required app settings are
   complete"; press **Publish**. Meta answers "Your app was successfully published". This
   is not App Review, which this app never needs. **An app left unpublished posts
   videos that only the people who made it can see,** and the trial post looks fine to
   them all the same.

### 4. The system user

A system user is a member of the portfolio that is not a person. The token is its.

1. **Settings**, then under **Users**, **System users**. The **+ Add** buttons are greyed
   out until the portfolio has an app, which is why the app comes first.
2. **+ Add**. Meta first asks the person to accept its Non-discrimination policy for
   advertising on behalf of the portfolio's system users: **I accept** (below, "The
   terms"). Then **Create system user**: a name such as `sermon-poster`, and leave the
   role at **Employee**, the lesser one.
3. **Assign assets**:
   - **Facebook Pages**, the church's Page, and under **Partial access** turn on
     **Content** alone ("Create, manage or delete posts..."). **Assign assets**, **Done**.
   - **Assign assets** again, **Apps**, the church's app, and turn on **Test app** alone.
     **Assign assets**, **Done**.
   - The panel behind does not update by itself; reload the page. It should say the
     system user can reach two assets: the Page with Content, and the app with Test app.

### 5. The token

1. On the system user's panel, **Generate token**.
2. **Select app:** the church's app. **Next**.
3. **Token expiration:** **Never**. **Next**.
4. **Select permissions:** tick `pages_manage_posts`, `pages_read_engagement` and
   `pages_show_list`, and `business_management` where the church will put up stories ([A story](#a-story)). Nothing else. **Generate token** (this installs the app for the
   system user).
5. The token is shown once, under **Token**, with **Copy**. Do not press **Done** until
   it is kept.

The lists under **Select app** and **Select permissions** do not always answer an agent
that drives the browser through its accessibility controls rather than the mouse. If
yours do not, type the name into the list's search box so it is the only row, and ask
the person to click it, or ask leave to use the mouse.

That token is the system user's. The kit posts with the **Page's** token, which you get
with it, once:

```sh
curl -s -H "Authorization: Bearer $SYSTEM_USER_TOKEN" "https://graph.facebook.com/v27.0/PAGE_ID?fields=id,name,access_token"
```

`access_token` in the answer is the Page's token. It never expires either. Do not print
either token where anyone can see it: write the answer straight to where it will be
kept.

Where the token has to be pasted by hand into a secure store, do this part in the same
browser as the store's page: for an agent that cannot copy text out of its own browser,
the person's own browser ([Working with an AI agent](../ai-agents.md#an-agent-that-keeps-keys-in-a-secure-store)). There, Meta's **Graph API
Explorer** (`https://developers.facebook.com/tools/explorer/`) asks the same question:
choose the church's app, paste the system user's token into **Access Token**, ask for
`PAGE_ID?fields=id,name,access_token`, and **Submit**. Copy the `access_token` it
answers with into the store.

### 6. Keep it, and try it

1. **Keep the Page token** as `FACEBOOK_PAGE_TOKEN` in `.env` or the machine's
   environment; or, on an agent with a secure store that puts it on each request itself,
   in that store for `graph.facebook.com`, with its name as `credential` in
   `config/facebook.toml`. Never in the repository, and never in the chat. Keep the
   system user's token the same way if you can: it makes another Page token without
   going through the steps again. The church's settings are the same on every machine,
   and a key is the machine's: a machine with `FACEBOOK_PAGE_TOKEN` of its own uses it
   whatever `credential` says, so a second machine needs only the token in its `.env`.
2. **Write the settings:**

   ```toml
   # config/facebook.toml
   way = "token"
   page = "Grace Chapel"
   page_id = "1234567890123456"             # from Business settings, Pages
   credential = ""                          # only on an agent with a secure store of its own
   ```

3. **Write the steps you took** in `agent/setup.md`: the portfolio, the Page, the app,
   the system user and its two assets, the token's permissions, and where the token is
   kept. Write names and ids, never the token.
4. **Check:** `uv run kit provider facebook --check`. It reads the Page back by its id and
   its newest videos, and changes nothing. When it passes, write `token_reads = true`
   under `[setup]` in `config/facebook.toml`.
5. **The trial post.** Post one sermon with the person watching. The token way posts it
   for everyone to see, so choose a sermon the church is glad to have there, or remove
   the post afterwards. Then **look at it signed out of Facebook**, or in a private
   window: a post the public cannot see means the app is still unpublished (step 3.7).
   When the church has seen it, write `trial_post = true` under `[setup]`. Until then
   `uv run kit go` posts nothing to Facebook, however many sermons are approved: the
   trial is posted on purpose, one sermon, with `uv run kit do SERMON STEP`.

## Clips

A clip of a sermon ([Clips](../clips.md)) goes up as a **Reel**. A token that posts sermons posts clips too: it needs
no other permission, and nothing in the app changes.

- By the way `token`, Meta takes a Reel of 3 to 90 seconds, upright, 9 wide to 16 high, and at least 540 by 960. The
  kit looks at the file first, and sends nothing that would be refused. Before the last request, the one that puts it out, the kit writes down the
  number Facebook gave it. When the answer is lost, or Facebook is still at work, the next try asks after that one, and posts no other.
- It goes up as a sermon does, with its title, its words and its own cover, and Facebook makes a Reel of it. So a token in a secure store is
  needed for `graph.facebook.com` alone, as before.
- **A trial of its own:** post one clip with `uv run kit do clip/... STEP`, look at it signed out, and write
  `trial_clip = true` under `[setup]` in `config/facebook.toml`. The trial of a sermon says nothing of a clip.
- By `website`, **Create reel** is the right button for a clip, and the wrong one for a whole sermon.

## A story

A sermon goes to the Page as a video, a clip as a Reel, and a clip as **a story** as well, or only as that. Each is a step of its own in
the church's flow, so one clip may have both, on one day or on two:

```toml
[steps.reel]
tool = "post-clip"
with = { place = "facebook" }

[steps.story]
tool = "post-story"
```

- **A story has no words with it, and is gone after a day.** So the Page cannot be asked later whether a clip was one. The clip's record keeps it, as a post at `facebook-story`,
  and that is what the kit goes by: a clip is a story once. To have it there again on purpose, `uv run kit unset clip/... posts.facebook-story`, and do the step again.
- **It lasts 3 to 60 seconds.** A clip of a minute that is longer by its closing card alone ends inside that card, and whoever is asked for the yes is told so. One in which more than
  a minute is said cannot be a story. A Reel may take 90 seconds.
- Facebook takes no file for a story that was in a post before, so the kit sends the file again.
- **A trial of its own:** one clip with `uv run kit do clip/... STEP`. Look at it on the same day, and write `trial_story = true` under `[setup]` in `config/facebook.toml`.
- For a clip made by AI, Facebook's own label goes with a story's last request.

**By the way `token`,** a story needs what a sermon needs, and two things may be asked for once:

- **A permission.** For a token made with a system user, Meta's page on stories names `business_management` as well. Where Facebook refuses *the start of the story* and speaks of a permission,
  generate the token again as in step 5, with `business_management` ticked beside the other three, and ask for the Page's token with it.
- **An address, for a key in a secure store.** The file of a story goes to `rupload.facebook.com`, and everything else to `graph.facebook.com`. The kit sends the file without a key first,
  as Meta shows it, and then with the stored one. Where both are refused, the message says so. Then the owner opens the entry of this key in the store, and beside `graph.facebook.com`, where the addresses it may go to are listed,
  adds `rupload.facebook.com`. The key and its header (`Authorization`, with `Bearer`) stay as they are. A token in `.env` needs nothing.

**By hand:** on the Page, or in Meta Business Suite, **Create story**, choose the clip's video, add nothing, **Share**. Then tell the kit, so that nobody does it again:

```sh
uv run kit set clip/... posts '[{"at": "facebook-story"}]'
```

## A recording made by AI

Where a sermon's record says `ai_content`, its post and the posts of its clips get Facebook's own label for that. By the way `token`:

- The label cannot be sent with a video. The kit puts it on as soon as the post is up. Facebook may refuse it, and then the kit says so and gives Facebook's reason. The post stands and
  is not made again; a person may be able to put the label on in the post's own settings.
- **That Facebook took the label does not say that people see it.** It may show only in Facebook's app, or not at all, and it may not show to somebody who is signed out. Facebook gives a program no sure way to read it back.
- So **the words of the post say it themselves,** near their beginning: the end of long words is hidden behind "See more". Whoever is asked for the yes is told whether the words say it.
- **A post that is up already,** whose sermon was marked only later: `uv run kit set SERMON ai_content true`, then `uv run kit do SERMON STEP --again` with the step that posts to Facebook. It puts the label on and posts
  nothing. Facebook lets a program change only the posts that the same app made.

<a id="the-privacy-page"></a>
## The privacy page

A live app has to have a privacy policy that anyone can open, for as long as it is live. The
church's own repository is private, so nothing in it will do. The page goes in **a small
public repository of the church's own, called `policy`, which holds this page and nothing
else.**

1. Make the repository. Where an owner is signed in with GitHub's program `gh`:

   ```sh
   gh repo create OWNER/policy --public --add-readme --description "The privacy policy of our sermon posting"
   ```

   In a browser: `https://github.com/organizations/OWNER/repositories/new`, the name `policy`,
   **Public**, **Add README**, **Create repository**.
2. In it, on GitHub, **Add file**, **Create new file**, called `PRIVACY.md`, with the church's
   own name in place of CHURCH and OWNER:

   ```md
   # Privacy

   CHURCH uses an app of its own to post its sermons to its own Facebook Page, and for nothing
   else. Only the church uses it.

   The app collects nothing about anyone, and keeps nothing from Facebook.

   A question about this: write at https://github.com/OWNER/policy/issues.
   ```

   **The line for questions must lead somewhere that anyone can reach:** this repository's own
   issues, which are on in a new one, or a page of the church's website. Never the issues of the
   church's own repository, which is private.
3. Its address is `https://github.com/OWNER/policy/blob/main/PRIVACY.md`. Open it in a private
   window, signed in to nothing.
4. Put it at Meta: **App settings**, **Basic**, **Privacy policy URL**, **Save changes**, and
   nothing else on that page. Reload it. The address should be there, and the app still live: the left menu
   has **Unpublish** then. Whoever does this is signed in to Facebook as somebody with a role
   on the app.
5. Write the address and the day in `agent/setup.md`.

**A church whose app names a `PRIVACY.md` in its own repository** does this before that repository is
made private or takes another name: from then on the old address answers nobody. Where that has happened already, do it now.
The old `PRIVACY.md` may then be deleted from the church's repository.

A file in `design/website/` is not the way: it lands in the website's `assets/` folder and not
at its top, and leaves the website whenever that folder is changed.

## What only a person can do

The agent does everything else, and stops at each of these with the screen left in
front:

| When | What the person does |
| --- | --- |
| Making the app (step 3.3) | Types their Facebook password into **Please re-enter your password** and presses **Submit**. |
| Confirming the portfolio's email (step 1.5) | Reads the code from the church's mailbox, if the agent cannot read that mailbox itself. |
| Generating the token (step 5) | Clicks the app, and each permission, in the two lists, if the agent's browser cannot. |
| The terms (below) | Agrees to them: they are agreed in the church's name, on the person's account. |
| The trial post | Looks at it, and says it is right. |

Nobody types a password or a code into the chat.

## The terms

Four things are agreed on the way, each by the person with full control of the Page:

- Adding the Page: **Meta Commercial Terms** and **Pages, groups and events policies**,
  on behalf of the portfolio, for every Page in it.
- Making the app: the **Meta Platform Terms** and **Developer Policies**.
- The first system user: Meta's **Non-discrimination policy** for advertising, on behalf
  of the portfolio's system users. The kit runs no adverts.
- Generating the token: installing the app for the system user.

Tell the person what each is before they agree.

## Traps

- **The wrong portfolio.** business.facebook.com's settings open the portfolio used
  last, which may be someone else's. Start at `business.facebook.com/select/`.
- **The wrong Page.** Many Pages share a church's name. Choose by the picture, then check
  the address and id.
- **The wrong Page id.** The number in the Page's address is not the one the kit needs.
  Use the **ID** in Business settings, **Pages**; the check says plainly if it is wrong.
- **"+ Add" greyed out under System users.** The portfolio has no app yet. Make the app
  first.
- **The password dialog lost behind another tab.** It stays open and waits. Leave it in
  front.
- **An unpublished app.** Its posts are seen only by the people who made it. Publish it,
  and look at the trial signed out.
- **The token closed before it was kept.** It is shown once. Generate another.
- **"Facebook answered 400 ... subcode 33", or a dropped connection, just after an
  upload.** The video is on the Page and not yet readable. The kit keeps looking for half
  an hour before it gives up; when a try did stop there, the next finds the video on the
  Page, posts nothing again, and adds the captions if it has none.
- **"An earlier try may have put this out, and Facebook does not say how it stands".** The last request was sent and its answer never came. Nothing new
  is posted until it is known, and it is not to be posted by another way or by hand either: it may still come. Look at the Page: when the post is there, note its address with `uv run kit set`; when it is not there after an
  hour, delete the file the message names, and do the step again.
- **What Facebook refused** is named in the message: the start of the upload, the file, or the last request, which puts the post out. A post whose last request was refused is not out, and the next try begins afresh.
- **A privacy page that nobody can open.** One in the church's own repository stops answering
  when that turns private, and so does a line for questions that leads to its issues
  ([The privacy page](#the-privacy-page)).

## The older route: a token from a person's own profile

Where a Business portfolio cannot be made, a Page token can come from one person's own
profile instead. It lasts only as long as that person keeps full control of the Page,
keeps their password and keeps the app.

1. Make an app as in step 3, publish it, and add the same two permissions.
2. In the app's **Graph API Explorer**, get a token for the person with
   `pages_manage_posts`, `pages_read_engagement` and `pages_show_list`, for this Page
   alone.
3. Make it long-lived in the **Access Token Tool** (**Extend Access Token**).
4. With the long-lived token, ask for the Page with `fields=access_token,name`. The
   `access_token` that comes back is the Page token. Keep it as in step 6.

Run `uv run kit provider facebook --check` again the next day: a token made without step
3 stops after an hour or two.

## Reference

This part is written from `providers/facebook/provider.toml` by `uv run kit reference`. `uv run kit provider facebook` prints the same, with the way in this church chose and what is still to set up.

The provider is `facebook`. The church's Facebook Page, where a sermon's video is put up as a post, and a clip of one as a Reel, as a story, or as both.

### What it gives

**Publishing** (`posting`). Putting a sermon up where people watch or listen, or finding one put up already, and bringing back its link.

- **`posting.post`:** Put the sermon's video up on the church's Page with its title, words, cover and captions. Hands back: The post: `at` (the place), `id_there` (the post's id), `url` (its address) and `when` it went up, with its zone.
- **`posting.find`:** Look in the place for this sermon's post, made by hand or by an earlier try, and bring back its link. Nothing is put up. Hands back: The post that was found: `at` (the place), `id_there`, `url` and `when`, or nothing when it is not there.
- **`posting.clip`:** Put a clip of a sermon, a short upright video, up on the church's Page as a Reel, with its title and words. Hands back: The post: `at` (the place), `id_there` (the Reel's id), `url` (its address) and `when` it went up, with its zone.
- **`posting.find-clip`:** Look in the place for this clip, put up by hand or by an earlier try, and bring back its link. Nothing is put up. Hands back: The post that was found: `at` (the place), `id_there`, `url` and `when`, or nothing when it is not there.
- **`posting.story`:** Put a clip of a sermon, an upright video of a minute at the most, up as a story of the church's Page. A story has no words with it, and is gone after a day. Hands back: The post: `at` (the place), `when` it went up, with its zone, and `id_there` and `url` where Facebook gives them.
- **`posting.label`:** Put the place's own label for what AI made on a post that is up already, a sermon's or a clip's. Nothing is posted. Hands back: `labelled`: whether the place took it.

### Ways in

In the order they are preferred. The church chooses one, as `way` in `config/facebook.toml`, and may list others it has set up and checked as `fallback`.

- **`built-in`** (instructions for the agent, in `providers/facebook/built-in.md`). The agent posts through a connection to Facebook that its own product gives it. *Needs:* An agent whose product has a connection to the church's Page that can post a full-length video. Some can post only a short Reel with little text, which will not do for a sermon; try the check before choosing it.
  - Set-up: The agent has posted to the Page once as a trial by its built-in connection, and the church has seen it. Post one sermon as a trial, show the church, and write what you learned in resources/facebook/notes.md.
  - Set-up: A clip has been posted to the Page once as a trial by the agent's built-in connection, and the church has seen it. Post one clip as a trial, show the church, and look at it signed out of Facebook as well.
  - Set-up: A clip has been a story of the Page once as a trial by the agent's built-in connection, and the church has seen it. Post one clip as a story as a trial, and show the church on the same day: a story is gone after a day.
- **`website`** (instructions for the agent, in `providers/facebook/website.md`). The agent posts in a browser, on the Page itself or in Meta Business Suite, signed in as someone who manages the Page. *Needs:* A browser the agent can use that stays signed in to an account that manages the church's Page, and that can choose a file to upload.
  - Set-up: The agent has posted to the Page once as a trial in the browser, and the church has seen it. Post one sermon as a trial, show the church, and write what you learned in resources/facebook/notes.md.
  - Set-up: A clip has been posted to the Page once as a trial in the browser, and the church has seen it. Post one clip as a trial, show the church, and look at it signed out of Facebook as well.
  - Set-up: A clip has been a story of the Page once as a trial in the browser, and the church has seen it. Post one clip as a story as a trial, and show the church on the same day: a story is gone after a day.
- **`token`** (a program). A program sends the video to Facebook's own web address with a token for the Page, waits while Facebook processes it, and brings back the link. Nobody is asked to approve each post. *Needs:* A Page token that can post to the church's Page, best made with a Meta system user so that it belongs to the church's Business portfolio and never expires (docs/providers/facebook.md), and the Page's id. For a church whose agent works with nobody watching, or whose agent's own connection asks a person to approve every post or cuts a sermon down to a Reel.
  - Set-up: The token reads the church's Page. Make the token and keep it as docs/providers/facebook.md says, write page_id in config/facebook.toml, and run `uv run kit provider facebook --check`. It reads the Page back and changes nothing.
  - Set-up: A sermon has been posted to the Page once as a trial with the token, and the church has seen it. Post one sermon as a trial and show the church. Look at the post signed out as well: a post only its makers can see means the Meta app is not yet live.
  - Set-up: A clip has been posted to the Page once as a trial with the token, and the church has seen it. Post one clip as a trial, show the church, and look at it signed out of Facebook as well.
  - Set-up: A clip has been a story of the Page once as a trial with the token, and the church has seen it. Post one clip as a story as a trial, and show the church on the same day: a story is gone after a day.

### Settings

In `config/facebook.toml`, beside `way` and `fallback`:

| Setting | What it is | Unless the church says otherwise |
| --- | --- | --- |
| `page` | The church's Page, by its name, so the agent can tell it is posting as the Page and not as a person. | `""` |
| `page_id` | For the way "token": the Page's id, as Meta's Business settings show it under Pages. It is public. It is not always the number in the Page's own address: a Page whose address is profile.php?id=... has another id, and Facebook's web address for programs answers only to that one. | `""` |
| `credential` | For the way "token", on an agent that keeps the token in a secure store of its own: the name the token has there. A store that puts the token on each request itself names it like custom.facebook-page. Left empty, the token is read from FACEBOOK_PAGE_TOKEN in the machine's environment. | `""` |
| `captions_locale` | For the way "token": the language the sermon's subtitle file is in, as Facebook names languages. | `"en_US"` |
