// bulletin.typ: the printed order of service, one page after another.
// This is the kit's plain bulletin. It is yours now: change anything.
#import "/kit.typ": *
#show: paper.with(margin: (x: 0.5in, y: 0.5in), fill: color("paper"))
#set text(font: font("body"), fill: color("ink"))
#set par(leading: 0.55em, spacing: 0.7em)

#let quiet(words) = text(size: 0.85em, fill: color("ink-quiet"), words)

// A heading in the order of service.
#let heading(words) = block(above: 1.6em, below: 0.8em, sticky: true,
  text(tracking: 0.12em, weight: "bold", fill: color("ink-accent"), upper(words)))

// What is said: a leader's words plain, everyone's words bold.
#let spoken(words) = for w in words {
  if has(w.direction) {
    block(above: 0.5em, text(style: "italic", size: 0.9em, w.direction))
  } else {
    block(above: 0.5em, {
      if has(w.who) and not w.all { quiet(w.who + ": ") }
      if has(w.verse) { super(w.verse); h(0.2em) }
      if w.all { strong(w.text) } else { w.text }
    })
  }
}

// A song's words: each part kept on one page.
#let sung(parts) = for p in parts {
  block(above: 0.8em, breakable: false, {
    if has(p.name) { quiet(p.name) }
    if p.again { quiet(" (again)") } else {
      linebreak()
      p.lines.join(linebreak())
    }
  })
}

// The head of the first page.
#align(center, {
  text(size: 1.7em, font: font("display"), weight: "bold", church.name)
  v(0.2em)
  text(size: 1.2em, service.name)
  linebreak()
  quiet((service.day, service.times).filter(has).join("  ·  "))
  if has(service.season) { linebreak(); quiet(service.season) }
})
#v(0.6em)
#line(length: 100%, stroke: 0.5pt + color("ink-quiet"))

// The order of service: every line, in order.
#for l in service.lines {
  if l.kind == "section" {
    heading(l.label)
  } else {
    block(above: 1em, sticky: true, {
      strong(l.label)
      if has(l.note) { h(0.4em); text(style: "italic", size: 0.85em, l.note) }
      if has(l.detail) { h(1fr); l.detail }
      if has(l.beside) { linebreak(); text(fill: color("ink-quiet"), l.beside) }
    })
    if has(l.direction) { block(above: 0.4em, text(style: "italic", size: 0.9em, l.direction)) }
    spoken(l.words)
    sung(l.parts)
    spoken(l.after)
    if l.credits.len() > 0 { block(above: 0.4em, text(size: 0.7em, fill: color("ink-quiet"), l.credits.join("  ·  "))) }
  }
}

// Who serves, and the small print.
#if service.serving.len() > 0 {
  heading("Serving today")
  for s in service.serving [#quiet(s.role + ": ") #s.names.join(", ") \ ]
}
#v(1fr)
#for s in service.small { block(above: 0.4em, text(size: 0.75em, fill: color("ink-quiet"), s)) }

// A booklet's pages come in fours: what is left over is room for notes.
#if data.fold {
  pad-pages({
    heading("Notes")
    for i in range(16) { v(2.2em); line(length: 100%, stroke: 0.4pt + color("ink-quiet")) }
  })
}
