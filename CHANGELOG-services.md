<!-- The services part of the 0.7.0 entry, to be folded into CHANGELOG.md. Delete this file then. -->

### What a church has to do

Nothing, unless it wants orders of service. Nothing it has is changed, and there is
nothing to migrate.

To have the kit make its bulletin and its slides, a church sets up the flow `service`
with its agent: [Orders of service](docs/orders-of-service.md). It needs
`uv sync --extra services`, with the other extras the church uses in the same command.

### For the church's agent

Do now:

1. **If the church has a provider of its own that offers `service-planning`** (in
   `custom/providers/`), run `uv run kit check`. The kit now has one too, ChurchTrac. The
   service's title must be "Service planning" in both, and a tool of the church's that goes
   through `service-planning` must name its provider: `provider = "custom-..."` in
   `config/<tool>.toml`.
2. **If the church's recordings are whole services** (`whole_service = true` on the `read`
   step), read the job as it is now written: every sentence has its time, and the
   `Sermon:` line takes the sermon's first sentence and its last, the "Amen" of the prayer
   that closes it. Before, the second time was the start of what came after.

Offer the church:

- **A bulletin and slides from its order of service,** when it prints or shows one. Ask
  where it plans its services: in ChurchTrac the agent reads them, and otherwise someone
  hands you the order in any form. Show the church both before it relies on them.
- **The sermon's title, passage and speaker from the service,** with the step
  `details-from-service`, when its Sermon line has them. Then nobody is asked for them.

Know:

- An order of service names volunteers and holds the words of songs. It stays in `work/`,
  on this machine, and is never sent to the repository. Do not copy one elsewhere.
- A service read from ChurchTrac is a copy. Change it there and read it again.
- Never write a song's words from memory, and never use the ESV's words. The kit refuses
  a line marked as ESV that has its words.

Leave alone: sermons already cut out of a whole service. They do not need doing again.

### What changed

- **Orders of service.** A new type of thing beside a sermon: a service, told by its date
  and its name, with its lines in order. The example flow `service` takes one in, adds the
  words of its songs and passages, makes a bulletin and a presentation, and asks for one
  approval. When the plan changes, both are made and approved again.
- **`make-bulletin`** makes a PDF, flat or as a folded booklet. What everyone says is in
  bold. A creed, confession or prayer said together is kept on one page when it fits on
  one.
- **`make-presentation`** makes a PowerPoint file in the church's colours: a slide or more
  for each verse, reading and response, with each song's writers and copyright.
- **`words-for-service`** finds the words of passages in the Berean Standard Bible, or the
  King James or American Standard Version.
- **`service-from-planner`, `songs-from-planner` and the provider `churchtrac`** read a
  service and its songs' words from ChurchTrac through its website, and change nothing
  there. **`service-from-a-person`** takes an order of service in any form.
- **`details-from-service`** gives a sermon its title, passage and speaker from the service
  on its date, and gives them again when the service's Sermon line changes. A person's word
  stands, and a sermon that is posted or finished is left as it is.
- **`uv run kit next` mentions a service still to come** that has a sermon in it, when no
  sermon is begun for its date.
- **A sermon is cut out of a whole service at the sentence.** The reader could only mark
  the start of a paragraph, up to a minute away, so the closing prayer could be cut short
  or the notices left in.
- **The website divides a whole service at the sentence too,** when a sermon begins or
  ends in the middle of a paragraph.
- **New libraries,** only with the extra `services`: ReportLab (BSD) and python-pptx (MIT).
