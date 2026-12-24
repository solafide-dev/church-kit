// order.typ, version 1
#import "/kit.typ": *

// The order of service, line by line.
#let draw(service, settings, church) = {
  headline(settings.title)
  let lines = service.lines.filter(l => settings.outside or l.when == "")
  let now = ""
  for (n, l) in lines.enumerate() {
    if l.when != now {
      if l.when != "" { section(settings.at(l.when)) } else if now == "before" and settings.before != "" and l.kind != "section" { ornament() }
      now = l.when
    }
    if l.kind == "section" {
      section(l.label, detail: l.detail)
      direction(l.direction)
      continue
    }
    // What is said together stays on one page, and the small print never stands alone on one.
    let last = n == lines.len() - 1 and service.small.len() > 0
    item(l.label, detail: l.detail, note: l.note, beside: l.beside, whole: l.together or last, sticky: last,
      direction(l.direction), spoken(l.words), spoken(l.after), sung(l.parts), small(l.credits))
  }
  small(service.small, above: 1.6 * size)
}
