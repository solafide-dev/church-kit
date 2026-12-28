# Under the hood

What ChurchKit does, by its code: every concept, every command and every provider. These pages are for a technical reader who wants to know what
happens, and not how to use it. For that, begin with [How it fits together](how-it-works.md).

- **What a command prints on these pages was printed by that command,** in a made-up church, and a test runs it again. The folder is shown as
  `/home/you/church`, and `./churchkit` as `churchkit`.
- **The names of files, functions and options** are held to the code by the same test.
- **Each page has a table with three columns.** What the code makes sure of happens whatever an agent does. What the kit only asks of the agent is a sentence in a
  job, a message or a guide: an agent can ignore it. What nobody checks is just that.

## Concepts

- [A step's states and order](under-the-hood/a-steps-states.md): How the kit decides, for one record and one flow, what state each step is in. `flows.state` does it, and every command that shows or does something asks it.
- [What is done again when something changes](under-the-hood/done-again.md): When a title is corrected, whatever shows the old one is made again, and a yes to it stops counting. This page says exactly when, and when not.
- [What every command does](under-the-hood/every-command.md): What happens around each `churchkit` command, before and after its own work: the notices, the exit codes, and what goes to which stream.
- [Work for the church as a whole](under-the-hood/for-the-church-as-a-whole.md): A flow that is about no record: a reminder, a check of something, a decision several people make together.
- [How work moves](under-the-hood/how-work-moves.md): What starts ChurchKit, what it does from `churchkit start` to a finished flow, where it stops, and who has to go on from there.
- [Looking after flows](under-the-hood/looking-after-flows.md): What happens to records that are under way when a flow is changed, how a flow is found to be left over, and what putting it away does.
- [The flow file](under-the-hood/the-flow-file.md): A flow is one file, `flows/NAME.toml`. This page has every key it may hold, how the order is worked out, and what is refused.
- [Two at once, and one that dies](under-the-hood/two-at-once-and-dying.md): What happens when two commands run at the same time, on one machine or on two, and when one ends in the middle.

## Commands

- [`churchkit do`](under-the-hood/commands/do.md): Does one step of one record: runs the program, writes the agent its job, or takes in the agent's answer or a person's file.
- [`churchkit flows`](under-the-hood/commands/flows.md): Lists the church's flows and whether each can run, writes their pages, and keeps, puts away or takes back one.
- [`churchkit go`](under-the-hood/commands/go.md): Does every step that is ready and that a program can do, on every record of every flow, until nothing is left for a program.
- [`churchkit join`](under-the-hood/commands/join.md): Puts records that are there already on a flow, beside any they are on.
- [`churchkit leave`](under-the-hood/commands/leave.md): Takes a record off a flow that it has not finished.
- [`churchkit map`](under-the-hood/commands/map.md): Draws a picture: of all flows, of one, of where a record is in it, of a change to one, or of who is asked what.
- [`churchkit next`](under-the-hood/commands/next.md): Says for each record on a flow what is ready, what waits and for what, with the command for each step that is ready.
- [`churchkit note`](under-the-hood/commands/note.md): Adds a remark to a record's history.
- [`churchkit pass`](under-the-hood/commands/pass.md): Writes down that a pause has happened: that somebody said yes, or that the agent looked and it is so.
- [`churchkit place`](under-the-hood/commands/place.md): Lists everything in the church's files that names a place it posts to.
- [`churchkit plan`](under-the-hood/commands/plan.md): Drafts a flow for sermons from what is wanted at the end.
- [`churchkit run`](under-the-hood/commands/run.md): Begins a run of a flow that is about no record: a reminder, a check of something, a question to several people.
- [`churchkit set`](under-the-hood/commands/set.md): Writes a person's word for one piece of a record: a title, a passage, a day to go out.
- [`churchkit show`](under-the-hood/commands/show.md): Prints everything a record holds, who gave each part, where its steps stand, and its history.
- [`churchkit start`](under-the-hood/commands/start.md): Begins a record on a flow: a sermon, or whatever the flow is for.
- [`churchkit unset`](under-the-hood/commands/unset.md): Takes a piece off a record, with the note of who gave it, so that a tool can give it again.
- [`churchkit use`](under-the-hood/commands/use.md): Runs one tool on one record, outside any flow.

## Providers
