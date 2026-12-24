// records.typ, version 1
#import "/kit.typ": *

// A list from the church's data, as `shown` has it: paragraphs, a list, links, or rows.
#let draw(service, settings, church) = if settings.shown.len() > 0 {
  headline(settings.title)
  for part in settings.shown { shown(part) }
}
