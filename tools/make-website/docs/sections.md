# Sections of your own

Every sermon's page has a player, the passage, a summary, topics and the transcript.
You can add your own sections, like small group questions, a link to the
handout, or a summary in Spanish.

## What to say to your agent

> After each sermon, write five questions for our small groups, and put them on the sermon's page under the summary.

> Add a link to our printed handout on each sermon's page.

The rest of this page is for your agent, or for you at a command line.

A section is called a **block**. It only takes a few lines of settings. You don't have to write any
code or change a page template.

## A block shows one piece of sermon data

Everything ChurchKit knows about a sermon is a **piece**: its title, its summary, its
topics. A block names the piece it shows and the heading to put above it:

```toml
# config/make-website.toml
[[blocks]]
title = "For small groups"
piece = "custom-questions"
after = "summary"
```

That one shows the church's questions for small groups under the summary, on the page of
every sermon that has some. A sermon without the piece does not get the section.

| Key | What it holds |
| --- | --- |
| `title` | The section's heading. |
| `piece` | The piece of sermon data it shows. `uv run kit pieces` lists them. |
| `after` | The part of the page it comes after: `"player"`, `"scripture"`, `"summary"` or `"transcript"`. `"summary"` when left out. |

Blocks that follow the same part appear in the order they are written.

## What a block can show

How a block looks depends on the shape of the piece:

| The piece is | The section shows |
| --- | --- |
| Text | Paragraphs. A blank line in the text starts a new paragraph. |
| A list of text | A bulleted list. |
| A link: `{"url": "https://...", "label": "This week's handout"}` | The link. The address must begin `https://`. Without a `label`, the address is shown. |
| A list of links | A list of links. |

A piece of another shape (a table of several things, say) is not shown by a block. For
that, replace the sermon page's template
([Making it look like your church](look.md#going-further)).

Text is always shown as plain text. A block cannot put HTML or a script on the page.

## Showing something ChurchKit does not keep

A block can show any piece. Most of what a church wants here is its own, though: nothing
in the kit is called "small group questions". A church adds a piece of its own to its
sermon data, and a block shows it.

1. **Make the piece.** One small file says what it is and what shape it has:

   ```json
   {
     "title": "Questions",
     "about": "Questions for small groups to talk over after hearing the sermon.",
     "schema": {"type": "array", "items": {"type": "string"}, "minItems": 1}
   }
   ```

   Saved as `custom/pieces/questions.json`, it is the piece `custom-questions`. Everything
   a church makes for itself is called with `custom-` in front, so it can never be
   confused with something that comes with the kit
   ([Build your own](../../../docs/custom.md#a-piece-of-sermon-data)).

2. **Show it,** with the block at the top of this page.

3. **Give sermons the piece.** A person can:

   ```sh
   uv run kit set latest custom-questions '["What did you hear?", "What will you do about it?"]'
   ```

   Or a tool of the church's own can write them each week as a step of its flow, with
   the church's agent doing the writing
   ([Build your own](../../../docs/custom.md#a-tool)).

`uv run kit check` holds every sermon's questions to the shape the piece gives, exactly
as it does the kit's own pieces, so a page is never built from something malformed.

## Checking your work

```sh
uv run kit check
uv run kit make website --quick
uv run python -m http.server -d dist 8000      # then open http://localhost:8000
```

A block that names a piece that does not exist, or a part of the page that is not one
of the four, stops the build with a message that says which block and why.
