# What a report leaves out

How a text that anybody will read is searched for what is the church's: what is taken out, what stops it, what is asked, and what is missed.

<!-- church: small -->
<!-- hidden:
churchkit report answer yes --by "the pastor"
mkdir -p data/people
printf '{\n "id": "john-carter",\n "name": "John Carter",\n "titles": ["elder"],\n "reach": [{"by": "email", "at": "j.carter@hollowcreek.org"}]\n}\n' > data/people/john-carter.json
-->

One function does it, `cleaned.clean`, on each part of a report before any of it is kept, and once more on the finished text before it is handed out (`reports._changed`).

## What it knows

`cleaned.known` gathers what is the church's, afresh for each report, from the files as they stand:

| From | What |
| --- | --- |
| `church.toml`, `config/make-website.toml`, `design/design.toml` | The church's name, town, and website |
| `config/github.toml`, git's remotes | Its repositories |
| `data/people/` | Names, other names, addresses |
| `data/` | Speakers, titles, ids of records, the words of sermons, songs and services |
| `.env`, and variables with a name such as `TOKEN` | Values of keys |
| The machine | Its name, the user's name, git's `user.name` |

A person who stands in none of these is not known. Where the church's people are kept on another machine, nothing can be reported from this one (`reports._cleaned`).

## Three answers

```mermaid
flowchart TD
  A[A word, a line] --> B{Surely the<br/>church's?}
  B -->|yes| C[Taken out]
  B -->|no| D{A key, or<br/>may it be?}
  D -->|yes| E[Stops all of it]
  D -->|not found| F[Goes out]
```

| Answer | For | In the text |
| --- | --- | --- |
| Taken out | Names that are known, the church's name, email addresses, phone numbers in the usual form, links, paths, machine names, six words in a row from a sermon, five from a song | `[a person]`, `[the church]`, `[a path]` and so on |
| Stops it, whatever is said | A key or password; "Pastor" and the like with a name; what sounds like a weakness | Nothing is kept |
| Stops it, until `--fine` | A capitalized word the kit's guides and its Bibles do not have; a name that is a word too; a number that may be a phone's; a website | Nothing is kept |

In a file that is shared by `churchkit report built` nothing is taken out: all of it stops the report, with the line.

## Run

John Carter, an elder, is in `data/people/`. The kit had asked for a look at GitHub before, which is why `--looked` is there:

<!-- hidden:
churchkit report idea "A list for the doors" --wanted "John Carter of Grace Chapel wants it. Write to j.carter@hollowcreek.org or 555-201-3344, see https://hollowcreek.org/doors and /home/john/list.txt."
-->

```console
$ churchkit report idea "A list for the doors" --wanted "John Carter of Grace Chapel wants it. Write to j.carter@hollowcreek.org or 555-201-3344, see https://hollowcreek.org/doors and /home/john/list.txt." --new --looked "Nothing there." | sed -n '1,/^~/p;/wants it/p'
Taken out, since anybody could read it: wanted: a path, a link, the church's website, a phone number, a person (2x), the church
# Read this once before it is posted (in Discussions, under "Ideas")

Title: A list for the doors

~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
[a person] of [the church] wants it. Write to [a person]@[the church's website] or [a phone number], see [a link] and [a path]
```

What stops it:

```console
$ churchkit report idea "A list for the doors" --wanted "Elder Brandt wants it."
Nothing was posted. Anybody could read these words.

They have to go:
  wanted: "Elder Brandt" looks like somebody
Put each another way ("an elder", "the church", "the town"), and run the command again.

They may be private:
  wanted: "Brandt" may be somebody's name, or a place's
Put each another way as well. Only where it is nobody's and tells nothing of the church, the same command with --fine "those words", once for each. What you say is fine is kept with the report. When you are not sure, leave it out.
[exit 1]
$ churchkit report idea "A list for the doors" --wanted "Philippa Brandt wants it."
Nothing was posted. Anybody could read these words.

They may be private:
  wanted: "Philippa" may be somebody's name, or a place's
  wanted: "Brandt" may be somebody's name, or a place's
Put each another way as well. Only where it is nobody's and tells nothing of the church, the same command with --fine "those words", once for each. What you say is fine is kept with the report. When you are not sure, leave it out.
[exit 1]
$ churchkit report idea "A list for the doors" --wanted "The password is Xk29-pLmq-77."
Nothing was posted. Anybody could read these words.

They have to go:
  wanted: "line 1" has what looks like a password, key or sign-in code. Take it out there. If it was ever shown to anybody, it is to be made anew
Put each another way ("an elder", "the church", "the town"), and run the command again.
[exit 1]
```

## What it misses

A name in small letters that nobody wrote down goes through, and so does one that is an ordinary word at the same time, with a capital:

<!-- hidden:
churchkit report idea "A list for the doors" --wanted "Hope and Mark want it. ask brandt." --new
-->

```console
$ churchkit report idea "A list for the doors" --wanted "Hope and Mark want it. ask brandt." --new --looked "Nothing there." | grep 'want it'
Hope and Mark want it. ask brandt.
```

Hope and Mark are asked about only where somebody of that name is written down. The kit does not say here that it was unsure. What stands against it is the sentence that asks the agent to read the finished text.

Nor does it find what tells who is meant without a name: "the elder whose wife is ill". And the account that posts it is the church's, which its name shows.

## `--fine`

It counts only for words that may be the church's, and never for those that have to go (`cleaned.Cleaned.never`). What was called fine is kept in the report's file. Nobody but the agent says it.

## The finished text

1. It is printed whole, and a digest of it is kept.
2. `churchkit report post` compares the digest. Another text is shown again, and not handed out.
3. It searches the text once more, since the church may have written somebody down in the meantime. If something is found that was not found before, it is refused.

## Who makes sure of what

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| What is written down as the church's is out of the text, in any case and glued together (`cleaned.clean`) | To write "an elder" and no name from the start (`docs/reports.md`) | People who are written down nowhere, with a name that is a word or in small letters |
| Known forms of keys stop it (`keys.find`), and are not repeated | To read the finished text for what no program knows | That it did |
| A doubt keeps the text from being kept (`reports.Unsure`) | To say `--fine` only of what is nobody's | Whether that was so |
| The text handed out is the one that was shown (`reports._seen`) | To post nothing beside it | What is written at GitHub by hand |
