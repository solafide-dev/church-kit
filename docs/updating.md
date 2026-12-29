# Updating

> "Is there a new version? What would it change for us?"

Updates don't install themselves. You decide when to get one, and it doesn't touch your church's files: your sermons, settings, flows and
branding stay the way they are. Tell your agent:

> Update ChurchKit the way https://solafide.dev/church-kit/updating/ says. Tell me what's new for us before you change how
> anything works.

**To see what's new,** look at the [releases page](https://github.com/solafide-dev/church-kit/releases). Each version is listed there with what changed and
what you need to do. Your agent can read the same thing with `churchkit version`.

---

The rest of this page is for your agent, or for you at a command line.

This page has two parts: taking in any newer version, and the one big upgrade so far,
[from 0.7 to 0.8](#moving-from-07-to-08). Both are written so that an AI agent can do them
with no other instructions.

<a id="update"></a>
## Take in a newer version

**Coming from a version before 0.12.0,** there's no `churchkit` command yet. Type `uv run kit` in place of `churchkit` for the first two commands. After them, `./churchkit` is there, at the top of the church's folder.

```sh
churchkit save "Before the update"    # the update is one change by itself
churchkit update
churchkit version
churchkit migrate                     # moves what a version keeps elsewhere now; nothing where there is nothing to move
```

`churchkit version` prints what changed in every version since the one you had, with what a
church has to do. Do what it says is yours, in the order it gives. **When you skip a version,** every entry between
yours and the newest is for you, the oldest first, whichever version an entry says it speaks to. One run of `churchkit migrate` is enough for all of them. Then:

```sh
churchkit flows write
churchkit check                       # until it says 0 errors
churchkit make website --quick        # and look at it: open dist/index.html
churchkit version --read
churchkit save "Take in the newest ChurchKit"
```

**When something it asks for takes days,** such as a person's yes, a choice, or somebody who has to sign in, do the rest and save:
`churchkit save "Take in the newest ChurchKit, but for ..."`. Leave `churchkit version --read` until that is done too, since it says
that everything was. Every command keeps reminding you what's left, so nobody forgets it. You can do the week's work in the meantime. Write what
is waited for, and for whom, in `agent/decisions.md`. If something doesn't have to wait, the changelog says so.

**When something needs an owner to be signed in and nobody is** (at GitHub, at Meta), do not sign in for them, and do not guess. Ask the owner for that one thing, with the
address to open and what to look for, or for a picture of what is there. If an entry only asks you to look at something, you don't have to wait for it: write in `agent/setup.md` that it has not been looked at and who was asked, and go on.

`churchkit update --to 0.8.0` takes that version and not the newest.

### When your agent asks whether the update is really meant

An update brings in many files at once, commands among them, and an agent's own safety check may stop at that and ask the owner for a second yes. That's the right thing for it to do. It can happen with any version, and it doesn't mean anything is wrong.
`churchkit update` says what it brought in: the version, its tag, its commit and where from. It doesn't tell the agent what to do. That's on this page. What a tool prints is no proof, so the agent
compares what came with what was released, without running any of it, and says so with the question:

```sh
cat agent/kit.json                                                    # the version, and its commit
git ls-remote https://github.com/solafide-dev/church-kit "v0.12.0^{}"  # the same commit, for that version's tag
git diff --stat COMMIT -- kit tools providers contracts checks docs   # with that commit: prints nothing when every file is as it was released
```

The owner then needs to say one thing: that this version, by its tag, is the one they meant. "Yes, ChurchKit 0.12.0, tag v0.12.0" is enough.

The last command also lists any ChurchKit file you changed yourself.

<a id="whose-files-are-whose"></a>
### What an update does

It fetches the kit from its own repository, works out what changed since the version you have,
and puts that into your folder as one ordinary change. If something is saved while it runs, like by a reminder or another agent, that stays too. It sends nothing: your next
`churchkit save` does. Your repository can be private and need not be a fork of the kit's.
`agent/kit.json` says which version you have; only `churchkit update` writes it. An update by a kit older than 0.8 writes none, and none has to be made by hand: the next
update finds the version by itself, and writes it.

- **Your files are never changed:** `church.toml`; everything in `config/`, `data/`,
  `resources/`, `design/`, `custom/` and `agent/`; your flows in `flows/`; and a workflow of
  your own in `.github/workflows/`.
- **The kit's files are replaced:** `kit/`, `tools/`, `providers/`, `contracts/`, `checks/`,
  `docs/`, `tests/`, `flows/examples/`, `.github/workflows/site.yml`, the files at the top (`AGENTS.md`,
  `README.md` and the rest) and the `README.md` in each of your folders. If you changed one of
  them, your change stays unless the new version changed the same lines. Then the kit's stands,
  and the command says which file it was and how to see yours.

Send the update and what it asked of you together, with one `churchkit save`. If it changes
`.github/workflows/site.yml`, GitHub takes that file only from somebody who may change workflows, and a token with **Contents**
alone is refused. Everything else goes with such a token. There are two ways, the token's permission or the one file sent ahead:
[A change to a workflow](providers/github.md#a-change-to-a-workflow).

### The kit's skills, and your agent

ChurchKit comes with skills for your agent, in `.agents/skills/`. Skills your agent writes for your church are in `custom/skills/`, and they're linked the same way. An agent that's always opened in the church's folder finds ChurchKit's there, and `AGENTS.md` tells it to look in `custom/skills/` too. One that has a folder of its own, like Muse, needs a link to each:

```sh
churchkit skills link            # links what's new, takes out what's gone, and checks the line in the agent's own instructions
churchkit skills                 # only looks
```

It's safe to run at any time, and it never touches the agent's own skills. `churchkit update` runs it once they've been linked, and `churchkit check` says if something is missing. If the agent has a skill of its own for the same work, `churchkit skills aside NAME` puts
it aside whole, and the agent uses ChurchKit's. If yours knew something ChurchKit's doesn't, tell us: `churchkit report gap`.

If you move the church's folder, run `churchkit skills link` once from the new place. It replaces the old links.

**Don't put your own skills in `.agents/skills/`.** That folder is ChurchKit's and isn't saved with your church's work. `churchkit save` and `churchkit check` tell you if there's one in it. Move it to `custom/skills/`.

### Hearing of a new version

Once a day `churchkit next` asks the kit's public list of versions, and says in one line when
there is a newer one. It sends nothing about the church. In `config/github.toml`:

```toml
# config/github.toml
look_for_updates = false    # do not ask
hold = "0.8.0"              # stay at this version until this line is taken out
```

<a id="after-an-update-what-changed"></a>
### So that your agent knows

`agent/kit-version` says which version your church has taken in, and `agent/decisions-read`
which entries of `agent/decisions.md` its agent has read. Until both are up to date, every `kit`
command begins with what is still to be read. So whoever updates the kit, or changes how the
work is done, the agent finds out the next time it runs anything.

`churchkit version --read` writes down that both are done. Run it when they are:

1. what each version asks for has been done. Where two of them disagree, the newer one holds;
2. each decision it showed has been read. It stands as it is written;
3. you have looked at what is new (`churchkit tools`, `churchkit providers`,
   `churchkit checks`, and the guides the entries name) and at whether any of it would serve the
   church: a tool for a step you do now by hand, a check to turn on;
4. the church has been told what changed and what you suggest, and has chosen.

`churchkit version --since 0.7.0` prints every entry after that version. `KIT_QUIET=1` leaves the
notice out for a script of your own.

### A weekly card, from 0.8.2 or older

Where the card is made new each week, `churchkit migrate` moves the design it was begun from into the church's collection, as `design/collection/card/first-card/`.

- **`design/approved/card.json` goes away, and the yes is kept:** the file is `approved.json` in that folder, and who said yes, when and what is in its `about.json`. An item that code fills keeps its yes in `design/approved/`.
- **The kit does not change what you wrote.** `design/language.md` may still name `design/templates/card.typ` or `design/examples/`. So may the remarks at the head of the member's own `card.typ`, such as "each week's
  card begins from this". Put both right by hand. A remark is no part of what is drawn.

If none of your flows makes a card, skip this, and anything else an entry says about the card.

### After an update, look at these

- **A prompt of your own** (`config/<tool>.prompt.md`). The kit's may be better now; yours does not
  follow it. Compare it with `tools/<tool>/prompt.md`.
- **A tool of your own** that does what one of the kit's now does. Yours goes on, since your flow
  names it. Try the kit's with `churchkit use`, and choose.

## Moving from 0.7 to 0.8

This is for the church's agent, or a person at a terminal. Everything you need is here, in order.
Each step can be done again if it is stopped.

**What changes for the church.** Its repository becomes private, and the website gets a public
repository of its own, which holds the finished pages and nothing else. Whether the website's address stays is
told in step 4, before anything is done: an address of the church's own does, and one of GitHub's own does as well when
the church's repository may take another name. Each sermon's file is split in two: what lasts (`data/sermons/`), and the
work still being done on it (`data/progress/`).

**What does not.** Nothing is posted again. Nobody is asked again for a yes they have given. A
week that is half done goes on where it was.

**Who does what.** You do every step but two: a person says yes to the website's new repository,
and an owner of the church's organisation on GitHub changes two settings there.

**A church still on 0.7 or older has this page in its folder only after step 2.** Read it first where it is always the newest:
https://solafide.dev/church-kit/updating/. The kit you have knows nothing of the move: what its `kit update` prints at the end goes from
`uv sync` straight to `churchkit version --read` and a save, and names no `kit migrate`. **Go by this page, and not by that list.**

**When.** Take an hour in which nobody else is working on the church's sermons, and stop whatever runs by itself on another
machine until step 7 is done there. Do it on the
machine that has the recordings (its `work/` folder), since that machine knows most. Between step 2
and step 6 nothing can be saved.

### 1. Save what is waiting

```sh
churchkit save "Before ChurchKit 0.8"
git status --short
```

The second should print nothing. If it lists a file, it is one the kit does not send: move it into
`work/`.

**git needs a name for what it saves.** The update of a kit older than 0.8 stops without one ("Committer identity unknown", or "unable to auto-detect email address").
If `git config user.email` prints nothing, [give it one](#a-name-for-git) now, and not one you made up.

**If you save by a token** (`way = "token"` in `config/github.toml`), look now at what it may do. 0.8.0 changes
`.github/workflows/site.yml`, and GitHub takes that file only from a token with **Workflows: Read and write** beside **Contents: Read
and write**. With Contents alone the one save in step 6 is refused. Choose one of two ways:

- **The token gets the permission.** A person signed in to GitHub adds it: the profile picture, **Settings**, **Developer settings**,
  **Personal access tokens**, **Fine-grained tokens**, the token, **Edit**.
- **The file goes ahead.** Leave the token as it is. Just before the save in step 6, a machine where an owner is signed in sends that one
  file ([A change to a workflow](providers/github.md#a-change-to-a-workflow)). Then `churchkit pull` here, and save.

**If the church has a workflow of its own** in `.github/workflows/` that sends the website somewhere, or uses the secret
`WEBSITE_DEPLOY_KEY`, delete that file and save again before you go on. Step 4 puts another key in that secret.

### 2. Take in 0.8

```sh
uv run kit update
```

From here on the command is `churchkit`, typed `./churchkit` at the top of the church's folder until step 6 is done. It gets what it needs by itself. Do nothing else that the
old kit's last message says: step 3 comes next, and `churchkit version --read` waits until step 6. From here until step 3 is done every command says that the data has not been
moved. That is expected. `design/design.toml` came with the update and is the kit's example for a new church. Leave it: step 3 puts the
church's own look in its place, and the website reads the old settings until then.

### 3. Move the data

If you know already that the church's repository cannot be made private today, read
[If it cannot be private yet](#if-it-cannot-be-private-yet) first.

```sh
churchkit migrate --dry-run
churchkit migrate
churchkit check
```

The first says what would be done and changes nothing. The second does it. Then:

- Read `work/_kit/moved-to-format-3.md`. It lists what was left out and why. Under "Not expected"
  it should say "Nothing." If it names something, tell the church, and keep the file.
- Run `churchkit next`. It should say what it said before the update.
- **If you save by a token,** look whether an earlier save sent a file that does not belong in the repository:

  ```sh
  git fetch -q https://github.com/solafide-dev/church-kit.git main
  git diff --name-only --no-renames --diff-filter=A FETCH_HEAD HEAD | grep -vE '^(agent|branding|config|custom|data|design|flows|resources)/'
  ```

  It lists what is saved in the church's repository, is not the kit's, and is outside the church's folders. A page or a workflow the church
  put there itself is in order. Show the person anything else. Deleting it does not take it out of the history: a password or a key in it must be changed.
- `churchkit check` should say 0 errors.
- **The church's look is in one folder now, `design/`:** its colours, fonts and logo, what the slide tools and the bulletin knew of it,
  and the website's own files. Run `churchkit design status`. Read what `churchkit migrate` printed, and put right what it named: a tool or
  a prompt of the church's own that still says `branding/`, `slide-plain` or `slide-designed`, or a setting that has no place any more.
  A font that `churchkit migrate` or `churchkit check` says has no file is brought in with `churchkit design take`. Nobody is asked again for a yes to
  a week that has one. [The church's look](design-language.md) is the guide.
- **A church that had its look in words** (it used the tool `slide-designed`, with a design language and examples) has no card yet that is drawn
  from them: the agent drew each one itself. The move carries over the words, and the cards the church chose are the first of its
  [collection](design-language.md#made-new-each-week). They are pictures alone, so there is nothing yet to begin a week from but the kit's own starting points. Before the next sermon's card, talk with the church about its cards over a sketch or a few,
  and keep the ones it likes ([The first talk](design-language.md#the-card-end-the-talk-with-a-few-sketches)). It can be done after the move, and does not hold it up.
- **Which pages change.** None, for most churches. One that has sermons cut out of whole services, and comes from a version before 0.7.2, will see those sermons' pages
  change a little: what was said before and after the sermon is folded away at the sentence now, and no longer at the paragraph, and some
  paragraphs and the passages named beside them fall differently. No word that was said is lost. A passage that a sermon's record gives twice stands once in the lists.
- **Look for the line about the website** near the end of what `churchkit migrate` printed. `Compared: the website reads the same look as
  before the move, setting for setting.` is what you want: the website looks as it did. **At `NOT THE SAME`, stop.** It names what
  differs. Save nothing, go no further, and tell the person, with that line. Where it says that the look could not be compared, run
  `churchkit make website` and look at the pages before you go on.

What `churchkit migrate` could not do itself, it says, with what to do:

- **`[branding]` stays in `church.toml`:** a design file of the church's own was there before the move. The website goes on as it was.
  Bring the two together as it says, and run `churchkit migrate` again.
- **A flow or `church.toml` that it could not rewrite safely:** write by hand the lines it gives.
- **A folder of the website's files that holds other things too** stays where it is, and `assets` under `[website]` in
  `design/design.toml` names it.

What the church had written in `[branding]`, with its remarks, is kept in `design/moved-in-0.8/branding-as-it-was.toml`. When
`branding/` holds nothing but its `README.md`, it may be deleted.

If `churchkit migrate` says "Nothing was moved", it names the file that stopped it and what is wrong.
Put that right and run it again.

<a id="before-step-4-facebook"></a>
### Before step 4, where the church posts to Facebook with an app of its own

Only for a church whose `config/facebook.toml` says `way = "token"`, or that posts there with a token by a tool of its own. Its app at Meta names the address of a privacy policy, and that is
often `PRIVACY.md` in the church's own repository. Nobody can open it once that repository takes another name (step 4) or turns private (step 5),
and Meta asks a live app for one that anyone can open. So change it **first**:

1. Put the page in a small public repository of the church's own, `policy`, as [The privacy page](providers/facebook.md#the-privacy-page) says.
   Its line for questions must not lead to the church's own repository.
2. Change the address at Meta, and see there that the app is still live. A person signed in to Facebook with a role on the app does this, if
   your browser is not.
3. Only then go on.

### 4. Give the website its own repository

```sh
./churchkit setup website
```

It says what it would do and does nothing. Read whether the address stays or changes, and send the owner the message that fits,
with the names it printed.

**"The address stays as it is", and nothing is renamed:**

> Our sermon website will be served from a new repository of its own, which anyone can read. It holds only the finished pages, the
> same ones people see now. The address stays the same, and the website goes on answering meanwhile. May I go ahead?

**"The address stays as it is", and the church's own repository is renamed:**

> Our sermon website will be served from a new repository of its own, which anyone can read. It holds only the finished pages, the
> same ones people see now. So that its address and every link to a sermon stay the same, the new repository takes the name of our
> present one, and ours is called OWNER/church-kit from then on. For some minutes the website may not answer. Before I begin: which
> other computers have a copy of our sermon folder, and does any of them save by itself? Each has to be told the new name. May I go
> ahead?

Wait for the answer about the computers too, and stop what runs by itself on them. One that is forgotten and still has 0.7 finds no
branch to save to and says `git pull failed`, or `GitHub answered 404`; its work stays there until step 7 is done on it.

**"THE ADDRESS CHANGES":**

> Our sermon website will be served from a new repository of its own, which anyone can read. Its address changes, from OLD to NEW.
> Links to sermons that people have now will stop working, and the link on our main website has to be changed. May I go ahead, or shall
> I look for a way to keep the address?

The name `church-kit` can be another: `churchkit setup website --own-name NAME`. When they have said yes:

```sh
churchkit setup website --yes
```

It needs an owner of the church's organisation to be signed in to GitHub on the machine it runs on, which
`gh auth login` does in a browser. An address of the church's own moves only when the new website is made
and served, so the website is not away at all. Where the church's repository is renamed, it can be away for some minutes, and often
nobody would notice.

**What it changes on GitHub besides,** which it says before you say yes:

- **Keys.** GitHub turns keys off in a new organisation, and the Action needs one. Turning them on makes every older key of every
  repository there work again. The command names those that may write. Ask the church which are still needed, and have the others deleted: in that repository's
  **Settings**, **Deploy keys**.
- **Issues.** The new repository has them off, unless the church's own had them on and gives it its name. A church that asks people to
  write at that page, on its profile or its website, looks that the link still leads somewhere: on in the new repository's **Settings**, under **Features**.
- **The address on the church's own repository's page.** GitHub writes there where it serves a repository, and after a renaming that address
  is dead. The command puts the website's in its place.

**If nobody can be signed in on your machine,** as when you work by a token alone, use the owner's own computer
([below](#step-4-on-the-owners-computer)). The command does not say what it would do there, on yours. `--by-hand` only prints, and does
nothing: it begins with whether the address stays, so read that for the message above. Only where no owner can run the command anywhere, go by hand:

```sh
churchkit setup website --by-hand
```

It prints each step with its address. Do in your browser what you can, and give the owner the rest one step at a time: send one,
wait until they say it is done, look for yourself where you can, and send the next.

- **By hand the website is away for a while.** The church's repository is made private in the middle, before the first save, since orders
  of service and notes are saved with it. From there (from the renaming, if there is one) until GitHub serves the new repository the website does not answer: about a quarter of
  an hour, if the steps are done one after another, and as long as it takes if the owner goes away in between. Tell the church so, and begin
  only when the owner has the time to finish.
- **GitHub asks the owner to confirm that it is them,** by a password or a code, before it takes a key. They type it on GitHub's page, and
  never in the chat.
- Steps 5 and 6 here are done with it. Go on with step 7 when the website answers.

**If the church's repository was renamed,** the folder the command ran in follows by itself (by hand: the two lines its step 0 gives; on the
owner's computer: as below). A token for that one repository goes on working, and so do its settings and secrets. The command names the church's own files that still say the
old name.

**Look before you go on.** Open the website at the address people use, and one sermon on it. Go on
only when both are there.

<a id="step-4-on-the-owners-computer"></a>
#### Step 4 on the owner's computer

Any computer will do where an owner can sign in to GitHub. It needs `git`, [uv](https://docs.astral.sh/uv/), GitHub's program
[gh](https://cli.github.com) and `ssh-keygen`, which Windows, a Mac and most Linux machines have. It needs no recordings and no keys of
yours. What you have done so far is not saved yet, so a fresh copy there takes in 0.8 and moves the data for itself.

<a id="a-name-for-git"></a>
git needs a name and an address to put on what it saves, and a computer that never saved with git has none: the update then stops with
"unable to auto-detect email address". If `git config user.email` prints nothing, give it both first:

```sh
git config --global user.name "NAME"
git config --global user.email "ADDRESS"
```

Anyone who can read a repository can read the address too. GitHub has one for each account that gives nothing away: **Settings**, **Emails**,
"Keep my email addresses private". Then:

```sh
gh auth login
git clone https://github.com/OWNER/REPOSITORY.git website-move
cd website-move
uv run kit update
./churchkit migrate
./churchkit setup website
```

The last says what it would do. Compare it with what the church said yes to, and then:

```sh
churchkit setup website --yes
```

**Nothing is saved from that copy.** It has served its purpose once the website answers, and the owner may delete it. What the command
wrote in its settings, you write in your own folder, with the names it printed:

```toml
# config/github-pages.toml
repository = "OWNER/sermons"
```

```toml
# config/make-website.toml
url = "https://sermons.yourchurch.org"
```

If it renamed the church's own repository, also run the `git remote set-url` command it printed, and where `config/github.toml` has a line
`repository`, write the new name there. All of it is saved in step 6 with the rest.

### 5. Make the church's repository private

This is for an owner, in GitHub's settings. (GitHub lets somebody with the role Admin on the repository make it private too, unless the
organisation keeps that for its owners.) The order matters: GitHub offers "Leave fork network" only while the repository is public.
Write down first what is under **Settings**, **Secrets and variables**, **Actions**, by name, and who has access.

Send these one at a time, and wait after each.
Put the church's own names in place of OWNER and REPOSITORY, the new one if it was renamed.
Where an owner is signed in with GitHub's program [gh](https://cli.github.com) on a machine you work on, only 1 and 2 are for a person: once the
fork is left, you do 3 there yourself, when the owner has said yes to it:

```sh
gh api -X PATCH repos/OWNER/REPOSITORY -F private=true
```

> 1. Please open https://github.com/OWNER/REPOSITORY/settings and scroll to the bottom, to "Danger
>    Zone". Is there a line "Leave fork network"? Tell me yes or no.

If yes:

> 2. Press "Leave fork network" and follow what it asks. This cuts the tie to the kit's own
>    repository, which we no longer need. It cannot be undone. Our files and all their history stay. Tell me
>    when it is done.

Then:

> 3. In the same place press "Change visibility", then "Change to private", and follow what it asks.
>    Tell me when it says Private beside the name.

**GitHub stops serving pages from this repository when it turns private.** That is meant: the website is served from its own repository by now. Nothing has to be
turned off, and the address `OWNER.github.io/church-kit`, if there was one, answers nobody from then on.

**What leaving the fork network loses.** Nothing that the kit needs. The repository stays the same one: its files and every saved change, its
secrets, its owners, the website's key and a token's access. GitHub does not keep issues, pull requests, the wiki,
comments, stars and watchers, "or other metadata". Say so before 2 if the church uses any of them. Look afterwards
whether what you wrote down is there. If the secret
`WEBSITE_DEPLOY_KEY` is gone, `churchkit setup website --new-key --yes` makes the key again, where an owner is signed in. It also sends the website as the folder has it, so run it
in the folder that step 4 was run in, and in no older copy. If your token
no longer opens the repository, a person chooses the repository again in the token's settings.

If "Leave fork network" is not offered though the page says that the repository is a fork, it is private already, larger than 1 GB, or
has forks of its own. GitHub's support can cut the tie then.

Then check it yourself:

```sh
churchkit provider github --check
```

It should say `(private)`. Where your way in is `git-push` it does not say; then the next step does.

### 6. Save it all, once

```sh
churchkit version --read
churchkit save "Move to ChurchKit 0.8"
churchkit show latest
```

**If the save has to wait,** because step 5 does, let `churchkit version --read` wait with it. It says that everything was done, and until it is, the
notice at each command is right.

If the save is refused for `.github/workflows/site.yml`, the token has Contents alone: step 1 has the two ways. Nothing was saved then, and
everything waits here as it was.

If the save says that anyone can read the repository, step 5 is not done. Where the owner cannot do it for some days, see
[If it cannot be private yet](#if-it-cannot-be-private-yet).

Some minutes later `churchkit show latest` says since when the sermon's page is live. When it says
`live: yes`, the website is made and sent by the new way. `live: not known` says why: a machine that may not reach the website's address
cannot tell, and the page may be live all the same.

### 7. Every other machine

On each other computer that has a copy of the church's folder. **If the church's repository was renamed, this comes before anything
else there,** since the old name now leads to the website's repository, which anyone can read:

```sh
git remote set-url origin https://github.com/OWNER/church-kit.git
git remote -v
```

The second prints the address twice. If the line that ends in `(push)` still has the old name, that folder has an address of its own to
push to: `git remote set-url --push origin https://github.com/OWNER/church-kit.git`. From 0.8 on, a save stops where the two differ.

Then:

```sh
git pull
./churchkit migrate
```

It is `git pull` this once, because the older kit there knows no `kit pull`. From now on use `churchkit pull`, which works also where
a machine has only a token. Where git cannot read the private repository there, make a fresh copy beside the old folder, as
[Start here](start.md#stage-4-get-it-onto-your-machine-and-read-its-rules) says, and move `.env` and `work/` into it.

`churchkit migrate` takes in what only that machine knew, and changes nothing
that has been moved. Where the machine has an older copy of something that was moved elsewhere, it
keeps both and says where each is.

### 8. Write it down, and tell the church

- In `agent/setup.md` (a church that has none gets one now: `agent/README.md` says what goes in it): that the repository is private, its name if that is new, where the website's repository is, and how
  its key is made again (first `churchkit pull`, in a folder with nothing unsaved, since the command also sends the website as that folder has it; then `churchkit setup website --new-key --yes`). Where the church posts to Facebook with an app of its own: the address of its privacy page.
- In `agent/decisions.md`: what was done, on which day, and who said yes.
- Anywhere in your notes that says `git pull`, `sermon-index`, `churchkit build`, or that the repository is
  public.
- **What starts the work by itself, outside the repository:** a schedule, a saved instruction or a memory in your own product, on each
  machine. `kit` cannot see those. Look for each one, and put `churchkit pull` where it says `git pull`. A weekly start that begins with
  `git pull --ff-only` stops at its first line on a machine that has only a token, since the repository is private now.

Then tell the church, in a few sentences: the website is as it was (or its new address); the repository with their
sermons, notes and orders of service can now be read only by the people they let in; and what 0.8
can do that they might want. `churchkit version --since 0.7.3` has the list.

<a id="if-it-cannot-be-private-yet"></a>
### If it cannot be private yet

Everything that is saved while the repository is public can be read by anyone, and stays in its history afterwards. Sermons are on
the website as they are. Orders of service, with the names of those who serve and the notes to them, and the words of songs are not.
So keep those on this machine until the owner has made the repository private. Write this before step 3:

```toml
# config/data.toml
[kept]
service = "machine"
song = "machine"
saved-order = "machine"
```

Add a line for a type of the church's own that nobody else should read. Then go on with the steps, use
`churchkit setup website --yes` in step 4 (where only the way by hand will do, leave out its step 4 and save with the command
below), and save in step 6 with
`churchkit save --still-public "Move to ChurchKit 0.8"`. The command stops, and names what would go that is on no website.

It will name the work files in `data/progress/`, which say what waits, and what people were told and asked, and the notes in the
sermons' histories. These go with the sermons: before 0.8 the first were in `work/`, on this machine only. Look through them, and show
the church what they say. If the church would not have them read by anyone, wait for the owner: the website goes on, and the
save can wait. If it does not mind, and the command names nothing else, give the flag twice:
`churchkit save --still-public --still-public "Move to ChurchKit 0.8"`.

Once the repository is private, take the three lines out, run `churchkit migrate`, which moves them into the folder that is saved, and
`churchkit save "Orders of service are saved too"`.

### If something goes wrong

- **The website does not answer after step 4.** GitHub takes up to an hour to make a certificate for
  an address of the church's own. Run `churchkit setup website` again, in the folder that step 4 was run in: it says what is still to be
  done. With `--yes` it does that, and sends the website as that folder has it. Once the move is saved, first `churchkit pull`, with nothing unsaved.
- **You have to stop half way.** Every step can be begun again. The website goes on as it was until
  step 4, and from the new repository after it.
- **Everything as it was before.** What was saved in step 1 is in git. Until step 6 nothing of the
  move has been saved.

### What has another name

`churchkit migrate` puts these right in your flows and settings. In your notes, and in the code of
a tool of your own, they are yours to change. A tool of your own that asks for the old pieces goes on
being given them.

| Before 0.8 | Since 0.8 |
| --- | --- |
| `places` | `media`, where the recording is, and `posts`, what was put out |
| `bounds` | `sermon_bounds` |
| `altered` | `ai_content` |
| `hidden = true` | `public = false` |
| The tool `send`, which saved the church's work | `save`. `send` now takes what was made to a place. |
| The product `sermon-index`, and `churchkit build` | The tool `make-website`, and `churchkit make website` |
| `products/sermon-index/` | `tools/make-website/` |
| `custom/products/` | A tool of your own called `make-...` ([Make your own](custom.md#a-tool-that-makes-something)) |
| `data/flows/` | `data/progress/church/` |
| `[branding]` in `church.toml`, and `branding/` | `design/design.toml`, and `design/website/` |
| The tools `slide-plain` and `slide-designed` | `make-card`. `churchkit design way card template` or `weekly` says how it is made. A flow with the old names goes on working. |
| `resources/slide-designed/` | `design/language.md` and `design/collection/card/` |
| `design`, `colors`, `fonts`, `style`, `looks`, `stylesheet`, `templates` and `logo` in `config/make-bulletin.toml`; `custom/designs/` | `design/bulletin.toml` and `design/bulletin/` ([Make a bulletin](bulletin.md)) |
| `background`, `text`, `accent`, `font` and `logo` in `config/make-presentation.toml` | `design/design.toml` ([The church's look](design-language.md#slides)) |
| Orders of service in `work/` | `data/services/`, saved with the rest. `config/data.toml` can keep them on the machine ([Settings](settings.md#where-each-kind-of-thing-is-kept)). |

<a id="moving-from-05-to-06"></a>
## Moving from a version before 0.7

`churchkit migrate` does every move there has been, one after another, so the steps above are the
same. A kit older than 0.6.3 has no `churchkit update`. Bring the new one in with git:

```sh
git remote add upstream https://github.com/solafide-dev/church-kit.git
git fetch upstream
git merge upstream/main
```

Where git asks about a file, keep yours if it is one of your files (the list under
[What an update does](#what-an-update-does)), and take the kit's if it is not. Then go on from
`churchkit` in step 2.

You need not go through the versions in between one by one: `churchkit version` says what is still to be done from them. `churchkit check` names anything of the church's own that the move could not
settle: most often a tool that now belongs in `custom/tools/`, or code that names a folder that has
moved.
