# People, titles and roles

Who somebody is, what they are in the church, and what they do on one day: three things, kept in three places.

| | What it is | Kept | Read by |
| --- | --- | --- | --- |
| Person | a name, other names, and ways to be reached | `data/people/ID.json` | `people.every` |
| Title | what they are: elder, admin | on the person, `titles` | `agreed.among` |
| Role | what they do on one day: media, slides | on that day's order of service, `serving`; the preacher is the sermon's `speaker` | `asking.on_the_day` |

A title is any word. The kit knows one by name: `admin` (`who_may.ADMIN`), which stands wherever the table has no line.

## The file

<!-- church: elders -->
```console
$ cat data/people/tom-hale.json
{
 "id": "tom-hale",
 "type": "person",
 "name": "Tom Hale",
 "also_called": [
  "Pastor Tom"
 ],
 "titles": [
  "pastor"
 ],
 "reach": [
  {
   "by": "email",
   "at": "tom@example.org"
  }
 ],
 "history": [
  {"at": "2026-12-20T15:00:00+00:00", "kit": "0.12.0", "what": "made", "by": "person"}
 ]
}
$ cat data/agreed/people/tom-hale.json
{
 "titles": [
  "pastor"
 ],
 "names": [
  "82f0391b85b2e18b",
  "282d9d93e0aeab72"
 ],
 "reach": {
  "email": "536ccdb94f9f243b"
 }
}
$ cat contracts/types/person.json
{
 "name": "person",
 "title": "Person",
 "about": "Somebody of the church: what they are called, what they are there, and how they are reached.",
 "told_by": [
  "name"
 ],
 "pieces": [
  "name",
  "also_called",
  "titles",
  "reach",
  "at_once",
  "owner"
 ],
 "kept": "repository",
 "folder": "people"
}
```

`reach` is a list, the way to try first standing first. `by` is a provider whose service `notify` has the action `ask`; `at` is what they are called there. The `history` keeps what a way was before it was changed, with the address, so an old address stays in the file and in git.

The second file is what was agreed to. Names and ways stand there as the first 16 letters of a SHA-256 of the id and the value (`agreed.mark`). There is no salt, so whoever has a list of addresses can try them against it.

## The person that counts

`people.every` does not hand out what the file says. It gives a `people.Person` with the titles, names and ways that were agreed to:

```mermaid
flowchart TD
  F["data/people/"] --> A["agreed.all_as_agreed"]
  G["data/agreed/people/"] --> A
  A --> N{"Agreed to?"}
  N -->|"yes"| C["Counts"]
  N -->|"new"| W["Counts for nothing"]
  N -->|"taken away"| S["Counts still"]
```

```console
$ churchkit people change tom-hale --no-title pastor --title elder
tom-hale: changed
It counts once somebody who may has said yes to it (Ada Vale (chat)): churchkit agree
If Ada Vale asked you for this in your chat, that is the yes: run churchkit agree, and then churchkit agree --by ada-vale --way chat --words "what they wrote"
Nobody has seen an answer from Tom Hale by email yet. Try it before you count on it: churchkit people hello tom-hale
$ churchkit people show tom-hale
tom-hale: Tom Hale (elder)
  also called: Pastor Tom
  email: tom@example.org
  the titles that count until somebody who may says yes to the change: pastor
Write no address in a note, a log or a message.
```

## Who a name is

`people.called` finds people by name, by another name, or with a title of theirs in front: "Pastor Tom Hale" is Tom because he is a pastor, and "Pastor Tom" because it stands in `also_called`. Letters large or small are alike. In a command, a part of the id is enough when only one has it (`people.find`), so `--by tom` works, and works no more once there are two.

A role finds a person by the name in the order of service. A name that nobody goes by, or that two go by, asks nobody and is said:

```console
$ churchkit serving 2027-01-03 media "M. Lund"
2027-01-03, Sunday service: media: M. Lund
M. Lund is not written down by that name, so nobody can write to them: churchkit people add "M. Lund" --email ADDRESS
$ churchkit start sunday --date 2027-01-03 --speaker "Guest Preacher"
plan: 1 new, 0 updated
  2027-01-03-sermon
$ churchkit next | sed -n '/note:/p;/Ask now/,/^            how/p'
            note: Guest Preacher has the role preacher that day, and is not written down by that name: churchkit people add "Guest Preacher", or --also "Guest Preacher" on whoever it is
            note: M. Lund has the role media that day, and is not written down by that name: churchkit people add "M. Lund", or --also "M. Lund" on whoever it is
```

The preacher could not be found, so the next in line would be media, at once. They could not be found either.

## A title that counts as another

`[counts_as]` in `config/who-may.toml`: `pastor = "elder"` makes a pastor one of the elders wherever elders are asked, and not the other way round. It goes on through several steps (`who_may.Table.counts`), and a circle ends by itself.

## The next service

For a flow that runs for the church as a whole there is no date. Roles are then those of the next day that has a service, today included (`asking._services`). Where that day has several services, the names of all of them are taken.

## Where they are kept

With the church's work, unless `config/data.toml` has `person = "machine"`: then in `work/person/`, which is never saved, and what was agreed to of them in `work/_kit/agreed-people/`. In what is saved, a person is then `person/` and twelve letters (`asking.kept_as`, `records.sealed`), which are a SHA-256 of the id without a salt: `john-carter` is `76b3a391752b` in every church. Such a name can be guessed.

## What it does not do

It keeps no phone numbers but what somebody writes as a way. It sends nothing to a list of people. It does not know whether a title is true.

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| A title counts after a yes, and until a yes when it is taken away (`agreed._as_agreed`) | To give each a hello, and to wait for the answer | That an address is theirs |
| Two people of one name are never confused silently: the kit stops or says so (`people.find`, `asking._folk`) | To add the name that the church uses, with `--also` | That "Tom" in the order of service is this Tom, when only one is written down |
| The website is made from sermons, and people are no part of what it reads | To write no address in a note, a log or a post | What the agent does with a printed address |

**Belongs with:** [`churchkit people`](commands/people.md), [`churchkit serving`](commands/serving.md); [The owner and the admins](owner-and-admins.md), [What was agreed to](what-was-agreed-to.md).
