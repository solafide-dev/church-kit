# Fill the gaps

> "Some of our older sermons don't have a transcript, and some don't have a summary."

If your sermons are already in ChurchKit but some are missing a transcript, a summary, topics or artwork, your agent can fill in what's missing.
It leaves everything else alone.

## What to say to your agent

> Go through our older sermons and add any missing transcripts, summaries and artwork. Do ten at a time.

> How many of our sermons don't have a summary?

---

The rest of this page is for your agent, or for you at a command line.

This is the example flow `fill-gaps`. Its page, with a picture, is
[flows/examples/fill-gaps.md](../flows/examples/fill-gaps.md).

## What happens, and who does it

| Step | What it does | Skipped when | Who |
| --- | --- | --- | --- |
| `fetch` | Downloads the recording from where the sermon is posted. | The sermon already has its transcript, so nothing needs the recording. | Code |
| `transcribe` | Turns the recording into a transcript. | The sermon has a transcript. | Code |
| `read` | Reads the transcript: a summary, topics, the passage. | The sermon has a summary. | The agent, or Gemini |
| `slide` | Draws the sermon's card, the picture that stands for it. | The sermon has a picture. | Code |
| `publish` | Saves the church's work, and the website follows. | | Code |

Unlike the other examples, this flow has no step that begins sermons. It works on
sermons that exist, and expects each to have a title, a date and somewhere it plays.

## What you need

- **Sermons already in `data/`:** brought in by another flow, written by another tool,
  or carried over from an earlier version of the kit.
- **A machine to transcribe on,** if transcripts are among what is missing.
- **Something to do the reading,** if summaries are: an agent, or a free Gemini key
  ([Settings](settings.md), "Who answers a thinking step").

## Set it up

```sh
cp flows/examples/fill-gaps.toml flows/fill-gaps.toml
uv sync --extra services --extra transcribe      # the second only if transcripts are missing
uv run kit flows write
uv run kit check
```

Add `--extra youtube` if the sermons play from YouTube. Those can only be fetched on a
home or office connection.

## Run it

**Put the sermons that need something on the flow:**

```sh
uv run kit join fill-gaps --missing transcript summary picture
```

That picks every sermon lacking any of the three. Name only the pieces you care about:
`--missing summary` leaves sermons without pictures alone. `uv run kit pieces` lists
every piece. To pick by hand instead, name the sermons:
`uv run kit join fill-gaps 2019-04-21-he-is-risen 2019-04-28-the-road-to-emmaus`.

**See what each needs:**

```sh
uv run kit next
```

**Do it:**

```sh
uv run kit go --limit 10       # ten sermons at a time, newest first
```

`go` does every step a program can do. The agent then does each `read` step that is
waiting, or `go` does those too when `read-transcript` is set to Gemini. A last `go`
saves.

A sermon that is still on another flow goes on there as well: this one gives it what it lacks meanwhile. To take
one off again: `uv run kit leave fill-gaps SERMON`.

## Doing a piece over

This flow leaves what a sermon has. To make a summary again because the first was poor:

```sh
uv run kit do SERMON read --again
```

[Fixing things](fixing-things.md) has the rest.

To find what an older version of the kit made, and a newer one makes better:
`uv run kit find --part transcript --before 0.7.1`.

## Make it yours

- **Only transcripts and summaries:** delete the `slide` step and take it out of
  `publish`'s `after`.
- **Pictures with their own artwork:** take `with = { way = "template" }` off the `slide` step, and the card is made as the church chose for its weekly one ([Your church's look](design-language.md#which-way-for-each-item)).
- **Subtitles or videos for old sermons:** add `make-subtitles` or `make-video` steps,
  and a posting step for wherever they go.
- **Anything else:** [Your own flow](your-own-flow.md).
