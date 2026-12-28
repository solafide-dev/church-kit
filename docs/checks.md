# Checks

> "Never put a sermon online without the passage."

You can give ChurchKit rules that every sermon has to follow. Tell your agent:

> Don't let a sermon go on the website without a passage and a speaker.

> Warn me if a sermon made it to YouTube but not to our podcast.

A rule can stop the website from updating until the problem is fixed, or it can just warn you. These rules are for sermons. For anything else, add a step where someone
[approves it](people.md).

---

The rest of this page is for your agent, or for you at a command line.

`uv run kit check` reads everything in the church's folder and changes nothing. `kit save` runs it before it sends
anything, and GitHub before it makes the website, and neither goes on while there is an error. It holds the church to
the kit's own rules: every record is well formed, a transcript is where its record says, the flows and settings make
sense, and no key or password is written in a file that is saved.

A **check** is one more rule every sermon is held to. There are two kinds:

- **Checks that come with the kit.** They are in `checks/`, and each is off until the
  church turns it on. This guide lists them.
- **Checks of the church's own**, in `custom/checks/`.
  [Build your own](custom.md#a-check) says how to write one.

`uv run kit checks` lists both, and says which are off.

## Turning one on

A check that comes with the kit is turned on in a small file named for it in `config/`.
For the check `posted-everywhere`:

```toml
# config/posted-everywhere.toml
on = true
since = "2026-01-04"
places = ["youtube", "spotify"]
```

| Key | What it holds |
| --- | --- |
| `on` | `true` turns the check on. Leave the file out, or write `false`, and it is off. |
| `since` | Only sermons dated on or after this day. Leave it out for every sermon. Set it to the day the church began the work the check is about, so that older sermons are not held to it. |
| `level` | `"warning"`: what the check finds is reported and nothing is stopped. `"error"`: the website is not published until it is put right. Each check comes with one; write this to have the other. |
| `sermons` | `"public"`: sermons that are on the website. `"all"`: every record. |
| `needs` | The pieces each sermon must have, in place of the ones the check came with. |
| `places` | The places each sermon must be posted to, by the names the church's flows give them. |

What a check finds is reported with the sermon and the rule:

```
warning: data/sermons/2026-03-08-the-good-shepherd.json: is not posted to spotify (posted-everywhere: Every sermon is posted everywhere)
```

A check only reads. Putting a sermon right is a person's or a tool's work
([Fixing things](fixing-things.md)).

## The checks that come with the kit

### `posted-everywhere`: every sermon is posted everywhere

For a church that posts each sermon to more than one place. A sermon on the website
must have its passage and its speaker, and must be posted to every place named in
`places`. It catches a week that was only half done: the video went up and the podcast
did not, or the passage was never filled in.

- It comes as a warning. Leave it one until the church trusts it, then set
  `level = "error"` if a half-posted sermon should hold the website back.
- `places` has no default, because only the church knows where it posts. The names are
  the ones the church's flows post to, as they stand in `posts`:
  `uv run kit show SERMON` shows them for one sermon.
- Set `since` to the first Sunday the church posted everywhere. Without it, every older
  sermon that was only ever posted to one place is reported.
- To ask for other pieces, write `needs`. `needs = ["passage", "speaker", "summary"]`
  also asks for a summary.

## When no check here says it

Write the church's own: a few lines in `custom/checks/`, with `needs`, `places`, a shape
a piece must fit, or a short piece of code for anything else.
[Build your own](custom.md#a-check) has each.
