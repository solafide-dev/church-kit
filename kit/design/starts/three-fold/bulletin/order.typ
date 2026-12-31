// order.typ, version 1
#import "/kit.typ": *

// Each line of the order in the middle of the panel, with who speaks in small red letters.
#let draw(service, settings, church) = {
  set align(center)
  for l in service.lines.filter(l => l.when == "") {
    if l.kind == "section" {
      block(above: 1.6 * size, sticky: true, text(fill: colors.accent, size: 1.25 * size, sym.dagger + " " + l.label))
      continue
    }
    block(above: 0.8 * size, breakable: false, {
      run("label", l.label)
      if l.detail != "" { linebreak(); run("detail", l.detail) }
      if l.beside != "" { linebreak(); text(size: 0.85 * size, l.beside) }
      if l.direction != "" { linebreak(); text(fill: colors.accent, style: "italic", size: 0.9 * size, l.direction) }
      for w in (..l.words, ..l.after) {
        block(above: 0.25 * size, width: 100%, if w.direction != "" { text(fill: colors.accent, style: "italic", size: 0.9 * size, w.direction) } else {
          if w.who != "" { text(fill: colors.accent, style: "italic", size: 0.85 * size, w.who) + h(0.5em) }
          text(weight: if w.all { "bold" } else { "regular" }, w.text)
        })
      }
    })
  }
}
