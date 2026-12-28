# Looking after your flows

> "What are all these flows, and do we still need them?"

A [flow](flows.md) is one of your church's jobs, written down step by step. After a while you may have several: one for the weekly sermon, one for clips,
one that somebody made for a single afternoon. Your agent can show you all of them, tell you which ones look left over, and put away the ones you don't need.

## What to say to your agent

> Show me our flows.

> Show me the weekly sermon, step by step.

> Before you change that, show me what it would look like.

> We don't need that one anymore. Put it away.

**What you get** is a picture you can read on your phone. What you do is green. What your agent does is white. An orange line shows what happens if you say no.

![A flow drawn from the top down: you give the title; the card is made and you hand over the recording, side by side; and so on down to the posts and the website](pictures/flow.png)

**You see a change before you say yes to it.** Your agent sends a picture of before and after, with what goes away, what's new, and what works differently.

**Nothing gets put away unless you say so.** If a flow looks left over, your agent asks you once: keep it, or put it away? If you keep it, it won't ask again. If you put
it away, you can always get it back, and everything you made with it stays.

---

The rest of this page is for your agent, or for you at a command line.

## Show the flows

```sh
uv run kit map                    # all of them in one picture, and in words
uv run kit map weekly             # one flow, step by step
uv run kit map latest             # where one sermon is in its flow
uv run kit map people             # who's who, and who gets asked what
uv run kit map examples/sunday    # one of the examples that come with ChurchKit
```

Each command makes a picture and prints where it is. **Send that picture. Never draw a flow yourself, and never describe one from memory.** ChurchKit draws it from the flow's file, so every step
and every arrow is right. A drawing you make up will leave something out, and people will say yes to something that isn't true.

`uv run kit map` also prints the same thing in words, ready to send: what each flow is for, how it starts, what it needs from people, when it last ran, and what's on it now. It names every yes with the
question it answers. If something goes out that nobody said yes to, it says that too.

### Use your church's own words

ChurchKit has a few plain words for each kind of step. To use your own, add `says` to the step. If you give two, the second goes on the line below:

```toml
[steps.propose]
tool = "custom-send-proposal"
says = ["You get one email", "the summary, and every post"]
```

Do this for each step that uses a tool of your own. Otherwise, the picture shows the tool's title. To give a tool's words once for every flow, add `says` to
[its task](custom.md) in `custom/tasks/`.

If your church [says who gets asked](people.md#whom-a-step-asks), the picture says it too: any elder, every elder, one after the other, and who's next if nobody answers. To see that for all your flows
at once, run `uv run kit map people` ([See who's who](people.md#see-whos-who-and-who-gets-asked-what)).

A short question in a `pause`, up to 60 characters, is shown the way your church wrote it. For a longer one, ChurchKit uses a few words of its own, so put the question first and keep it short. The picture doesn't show what a pause says after its question. It only tells you when there are more questions.

## Show a change before it's made

1. Copy the flow, and change the copy: `cp flows/weekly.toml work/weekly.toml`. The real flow keeps working the way it did.
2. Make the picture:

   ```sh
   uv run kit map weekly --to work/weekly.toml
   ```

   ChurchKit compares the two files and prints everything that's different, with the exact words. If a step's words changed, those words go in the picture as they are.
3. Say what the changed words mean for people, and make the picture again:

   ```sh
   uv run kit map weekly --to work/weekly.toml --means "approve: You got a reminder the next morning. | Nobody reminds you."
   ```

   Don't leave anything out that somebody would miss. If a reminder goes away, say so.
4. Send the picture and ask. When they say yes, copy the file over `flows/weekly.toml` and run `uv run kit flows write`. If your church has an admin, `uv run kit agree` comes next
   ([People](people.md#a-change-takes-a-word)).

A flow that doesn't exist yet works the same way: `--to` shows all of it.

If the file has already changed, `--was` shows what it was before: `--was HEAD` compares it with the last save, and `--was agreed` with what an admin last approved. Use this too after an update
or `uv run kit migrate`, if it changed one of your flows.

## Flows that look left over

`uv run kit flows` and `uv run kit map` tell you when a flow looks left over, and why:

- it's never been used;
- it was used once, and that's finished;
- another flow that you still use does everything it does. If it's a flow that brings in sermons, it could bring in one you already have a second time.

A flow is never on this list if something is still on it, or if it was used or set up in the last month. There's one exception to the month: a flow that did its whole job in one go, when another flow you use does all of that and more. A flow that brings in sermons is only on it if another flow you use does that job too. Ask the church once, with the reason. Then record what they said:

```sh
uv run kit flows keep website --by "the pastor"     # it stays, and you won't be told again
uv run kit flows away website --by "the pastor"     # it's put away
uv run kit flows back website --by "the pastor"     # it's back, the way it was
```

ChurchKit keeps the answers in `agent/flows.json`.

**Putting a flow away** moves its file to `flows/put-away/`. Nothing can start it there, and nothing warns you about it. What it did stays in each sermon's history.
If something on it isn't finished, ChurchKit puts nothing away. It lists each one, hidden sermons too, with what's left to do. Tell the church, and then finish each one or take it off with
`uv run kit leave FLOW SERMON`. If your own schedule starts the flow, take that out too.

## A job you only do once

Don't write a flow for it if you can help it. Use one you have:

- **Put it on that flow, and add what you already have.** ChurchKit skips a step when you've already given it what the step makes. If somebody hands you a finished clip, start it on your clips flow and add the video and
  the words with `uv run kit set`. It won't draw the clip again, and it still waits for a yes before it's posted.
  If you take something off a flow and put it back on, posts aren't made again. But a step that only sends something to somebody is done again. ChurchKit tells you when that's about to happen.
- **To run one tool on one sermon,** use `uv run kit use TOOL SERMON`. No flow is needed.

If you do need a flow of its own, ask the church when the job is done whether to put it away.

## A step that's gone

When you take a step out of a flow, sermons that already did it still have a note of it, and `uv run kit check` tells you. If you meant to take it out:

```sh
uv run kit flows tidy weekly
```

This moves the note to each sermon's history: what was done, who said yes, and what they said. `uv run kit show SERMON` shows it. If you only gave the step a new name, change it back.
Otherwise ChurchKit thinks it's a new step and does it again.
