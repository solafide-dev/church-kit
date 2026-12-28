# Early in the week

> "We know on Tuesday who's preaching. Why wait until Sunday?"

You can start on a sermon before anyone preaches it. Give your agent the date, and it asks for the rest: the title,
the passage, the preacher. When the title comes in on Thursday, it makes the artwork, and you can have it on the screen Sunday
morning. When the recording comes in, it does everything else.

## What to say to your agent

> Start next Sunday's sermon now. Ask the preacher for the title and passage, and show me the artwork when it's ready.

> Every Saturday, find out who's preaching and ask them for the title and passage. If you don't hear back in three hours, ask
> whoever is running media that day.

> Pastor John changed the title to Grace Alone.

Your agent can ask each person by email or in a chat ([People](people.md)). If your order of service already lists the title and the
passage, it can [get them from there](orders-of-service.md#the-sermons-details-from-the-service) and not ask anyone.

**If something changes,** your agent redoes the artwork and the video, and asks you to approve them again.

**Want to see where things stand?** Ask for a picture. This one is waiting for the passage and the recording:

![The flow for one Sunday, part-way through the week: the sermon is planned, the card waits for the passage, the recording step waits for the recording, and the rest come later](pictures/sermon.png)

---

The rest of this page is for your agent, or for you at a command line.

## What happens, and who does it

This uses the example flow `sunday`.

| When you have | ChurchKit can do | Who does it |
| --- | --- | --- |
| The date | `plan`: start the sermon | Anyone who knows the date |
| Its title, passage and speaker | `slide`: the sermon's card | The agent, or code from the church's own design |
| The recording | `level`, `transcribe`, then `subtitles` | Code |
| The transcript | `read`: the summary, topics and sections. Then `posts`: the words for each place. | The agent |
| The card and the leveled recording | `video` | Code |
| Everything above | `approve`: someone approves it all at once | A person |
| Approval | Post it everywhere: `youtube`, `spotify`, `facebook`. Then `publish` it on the website. | The agent, or code |

These can come in any order.

## Doing it

Copy the example into your own flows, once:

```sh
cp flows/examples/sunday.toml flows/sunday.toml
uv run kit flows write
```

**Start the sermon** as soon as you know the date:

```sh
uv run kit start sunday --date 2027-01-03
```

**See what to ask for:**

```sh
uv run kit next
```

```
2027-01-03-sermon  (flow: sunday)
  ask     For the sermon on Sunday 3 January, please send the title, the passage, the speaker and the recording.
```

You can send that sentence as it is. `uv run kit ask --missing 2027-01-03` tells the agent who to ask and
how. Below it, `next` lists what's waiting for each detail, and
the command to enter the answer.

**Enter each detail when you get it:**

```sh
uv run kit set 2027-01-03 title "Saved by Grace"
uv run kit set 2027-01-03 speaker "John Smith"
uv run kit do 2027-01-03 recording --file "C:\Recordings\sunday.mp3"
```

**Then do whatever is ready:**

```sh
uv run kit go
```

Nothing shows up on the website until someone approves it at `approve` ([Flows](flows.md#pauses)).

**If a recording has no date,** in its name or from you, ChurchKit doesn't guess. If any sermon is waiting for its recording, it asks
which one this is. Answer with `--for SERMON`.

**To see where things stand,** make a picture for your phone:

```sh
uv run kit map 2027-01-03
```

## When something changes

If the preacher changes the title on Saturday, after the card is done, enter the new one:

```sh
uv run kit set 2027-01-03 title "Grace Alone"
```

ChurchKit tells you what it has to redo. It makes the card again, and the video if there is one. If someone already approved
the sermon, or is still looking at it, they're asked again with the new card. It doesn't change anything that's already posted, but it
tells you which place still has the old title ([Flows](flows.md#when-something-changes)).

## Ways to use it early

**Send the details in one message.** Tell your agent, "Sunday is Ephesians 2, Saved
by Grace." It starts the sermon, or fills in the one you've started, and sends you the
card.

**Show the artwork during the service.** The card is ready as soon as the details are, so you can put it on the
screen on Sunday. The video uses the same one.

**Plan a whole series.** Start every Sunday of the series at once, with
the passages. `uv run kit next` then lists what each one still needs.

**Have a guest preacher?** Start the sermon with the date.
`uv run kit ask --missing SERMON` tells the agent what to ask the guest for.

**Two sermons on the same day?** Start the second one with `--another`. If both are still waiting for a recording when one comes in, ChurchKit
asks which sermon it belongs to.

**Use your order of service.** If it lists the
preacher, the title and the passage, you don't have to ask anyone. Add the step `details-from-service`
([Orders of service](orders-of-service.md#the-sermons-details-from-the-service)).

**Pick up recordings automatically.** You can keep the flow that takes in recordings, from Google Drive
or by hand. If you've already started a sermon for that day, the recording goes with that sermon, and it continues in the flow that
took in the recording.

## Make it yours

- **What the card needs:** change `needs` on the `slide` step. The example
  waits for the passage and the speaker. If your sermons don't name a speaker, take that out.
- **What to ask people for:** change `ask` at the top of the flow.
- **Where to post:** add or remove a step for each place, and change the list in the `posts` step.
- **Anything else:** [Your own flow](your-own-flow.md).

## Traps

- **Two flows that start the same Sunday.** A recording goes with the sermon you've already started for
  that day. A sermon you import from a podcast or YouTube doesn't. It becomes a second record, so don't import what this flow
  posts.
- **A recording with no date.** ChurchKit matches recordings to sermons by date. If the
  file name doesn't have one, use `--date`.
- **Two computers.** The card may be on one and the recording on
  the other. See [A sermon's files on another machine](fixing-things.md#a-sermons-files-on-another-machine).
