# Checks

> "Never put a sermon online without the passage."

You can give ChurchKit rules that every sermon has to follow. Tell your agent:

> Don't let a sermon go on the website without a passage and a speaker.

> Warn me if a sermon made it to YouTube but not to our podcast.

A rule can stop the website from updating until the problem is fixed, or it can just warn you. These rules are for sermons. For anything else, add a step where someone
[approves it](people.md).

---

The rest of this page is for your agent, or for you at a command line.

`uv run kit check` looks at everything in your church's folder and doesn't change anything. ChurchKit runs it before it saves
your work, and GitHub runs it before it builds the website. If there's an error, both of them stop. It makes sure your files are
complete, your flows and settings make sense, and nobody saved a password or a key by accident.

You can add your own rules for sermons, called **checks**. There are two kinds:

- **Checks that come with ChurchKit.** They're listed below, and they're off until you turn them on.
- **Checks you write yourself**, in `custom/checks/`.
  [Build your own](custom.md#a-check) shows how.

`uv run kit checks` lists both kinds, and shows which ones are off.

## Turning one on

To turn on a check that comes with ChurchKit, make a small file with its name in `config/`.
For example, for `posted-everywhere`:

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

When a sermon breaks the rule, you see something like this:

```
warning: data/sermons/2026-03-08-the-good-shepherd.json: is not posted to spotify (posted-everywhere: Every sermon is posted everywhere)
```

A check never changes a sermon. You or your agent fix it
([Fixing things](fixing-things.md)).

## The checks that come with the kit

### `posted-everywhere`: every sermon is posted everywhere

Use this if you post each sermon in more than one place. It makes sure that every sermon on the website
has a passage and a speaker, and that it's posted everywhere you list in
`places`. It catches weeks that only got half done, like when the video went up but the podcast
didn't.

- It starts as a warning. Once you trust it, you can set
  `level = "error"`, so the website doesn't update until every sermon is posted.
- You have to fill in `places`, because only you know where you post. Use the names from your flows.
  `uv run kit show SERMON` shows them for one sermon, under `posts`.
- Set `since` to the first Sunday you started posting everywhere. Otherwise, you'll get a warning for every older
  sermon.
- To require something else, use `needs`. `needs = ["passage", "speaker", "summary"]`
  also requires a summary.

## When no check here says it

Write your own. It's a few lines in `custom/checks/`. You can require certain details or places, limit something like the length of a
title, or use a little code for anything else.
[Build your own](custom.md#a-check) shows each kind.
