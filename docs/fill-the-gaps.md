# Fill the gaps

> "Some of our older sermons don't have a transcript, and some don't have a summary."

If your sermons are already in ChurchKit but some are missing a transcript, a summary, topics or artwork, your agent can fill in what's missing.
It skips whatever a sermon already has.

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
| `fetch` | Downloads the recording from where the sermon is posted. | The sermon already has a transcript. | Code |
| `transcribe` | Transcribes the recording. | The sermon has a transcript. | Code |
| `read` | Reads the transcript, writes a summary, picks topics and finds the passage. | The sermon has a summary. | The agent, or Gemini |
| `slide` | Makes the sermon's card (its artwork). | The sermon has a picture. | Code |
| `publish` | Saves your files, and the website updates. | | Code |

This flow doesn't start new sermons. It works on
the ones you already have, and each one needs a title, a date and somewhere to play it.

## What you need

- **Sermons that are already in ChurchKit.**
- **A computer to transcribe on,** if you're missing transcripts.
- **An agent, or a free Gemini key,** if you're missing summaries
  ([Settings](settings.md), "Who answers a thinking step").

## Set it up

```sh
cp flows/examples/fill-gaps.toml flows/fill-gaps.toml
uv sync --extra services --extra transcribe      # the second only if transcripts are missing
uv run kit flows write
uv run kit check
```

If your sermons are on YouTube, add `--extra youtube`. You need a
home or office internet connection to download them.

## Run it

**Choose the sermons:**

```sh
uv run kit join fill-gaps --missing transcript summary picture
```

This picks every sermon that's missing any of the three. Only name what you want to add.
For example, `--missing summary` ignores missing pictures. `uv run kit pieces` lists
everything you can use. You can also name the sermons yourself:
`uv run kit join fill-gaps 2019-04-21-he-is-risen 2019-04-28-the-road-to-emmaus`.

**See what each needs:**

```sh
uv run kit next
```

**Do it:**

```sh
uv run kit go --limit 10       # ten sermons at a time, newest first
```

`go` does every step a program can do. Then the agent does each `read` step. If you've set `read-transcript` to Gemini, `go` does those too. Run `go` once more to
save.

If a sermon is also on another flow, it continues there. To take
one off this flow, use `uv run kit leave fill-gaps SERMON`.

## Doing a piece over

This flow skips any step whose result a sermon already has. When it writes a summary, it may also clean up the title, unless a person entered it. If you don't like a summary, make it again:

```sh
uv run kit do SERMON read --again
```

See [Fixing things](fixing-things.md) for more.

To find transcripts that an older version of ChurchKit made:
`uv run kit find --part transcript --before 0.7.1`.

## Make it yours

- **To only add transcripts and summaries,** delete the `slide` step and take it out of
  `publish`'s `after`.
- **For new artwork instead of your standard design,** take `with = { way = "template" }` off the `slide` step. It then uses the same choice as your weekly sermons ([Your church's look](design-language.md#which-way-for-each-item)).
- **To add captions or videos to old sermons,** add `make-subtitles` or `make-video` steps,
  and a posting step for wherever they go.
- **For anything else,** see [Your own flow](your-own-flow.md).
