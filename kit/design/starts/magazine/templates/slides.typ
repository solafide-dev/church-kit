// slides.typ: the slides for one service, each 1920 by 1080 (one point is one pixel).
// Magazine: dark words on a light page, a serif for what is sung and read, a line across
// the top with the head hung from it. It is yours: change anything.
#import "/kit.typ": *
#show: screen.with(fill: color("bg"))
#set text(font: font("display"), fill: color("text"), size: 86pt)

// How a slide's words are set. The kit measures this to decide how much goes on a slide,
// so everything that changes the words' size or spacing belongs in here.
// A unit is one sung line, one verse of a reading, or one thing said. It has: text; who
// (who says it); all (true when everyone says it); verse (its number); direction ("All
// stand.", in place of text).
#let words(slide) = {
  set par(leading: 0.34em, spacing: 0.75em)
  if slide.kind == "song" {
    slide.units.map(u => u.text).join(linebreak())
  } else {
    for u in slide.units {
      if has(u.direction) {
        text(size: 0.6em, style: "italic", fill: color("muted"), u.direction)
      } else {
        if has(u.who) and not u.all {
          text(size: 0.36em, font: font("body"), weight: "bold", tracking: 0.14em, fill: color("muted"), upper(u.who))
          linebreak()
        }
        if has(u.verse) {
          text(size: 0.42em, font: font("body"), weight: "bold", fill: color("muted"), baseline: -0.7em, u.verse)
          h(0.2em)
        }
        if u.all { strong(u.text) } else { u.text }
      }
      parbreak()
    }
  }
}

// One slide. `body` is its words, already set. A slide has: kind ("title", "song",
// "reading", "words", "sermon"); label (the line's name in the order of service); title
// (the song's, or the passage); part ("Verse 2"); first, last, number, of (where it is
// among the slides of its song or reading); credits (whose the song is: show them once).
#let draw(slide, body) = {
  // A line across the top, with a block of the church's colour at its left end.
  place(top + left, dx: 110pt, dy: 70pt, line(length: 1700pt, stroke: 2pt + color("text")))
  place(top + left, dx: 110pt, dy: 58pt, rect(width: 120pt, height: 14pt, fill: color("accent")))
  if slide.kind == "title" or slide.kind == "sermon" {
    place(left + bottom, dx: 110pt, dy: -110pt, block(width: 1700pt, {
      set block(spacing: 30pt)
      if slide.kind == "sermon" {
        block(text(size: 30pt, font: font("body"), weight: "bold", tracking: 0.14em, fill: color("muted"), upper(slide.label)))
      }
      fit(width: 1700pt, height: 560pt, sizes: (190pt, 156pt, 128pt, 104pt, 86pt), s => par(leading: 0.06em, text(size: s, top-edge: "ascender", bottom-edge: "descender", slide.title)))
      if has(slide.detail) {
        block(text(size: 50pt, style: "italic", fill: color("muted"), slide.detail))
      }
    }))
  } else {
    let head = (slide.title, slide.part).filter(has).join("  ·  ")
    place(top + left, dx: 110pt, dy: 96pt, text(size: 30pt, font: font("body"), weight: "bold", tracking: 0.14em, fill: color("muted"), upper(head)))
    place(left + horizon, dx: 110pt, dy: 50pt, body)
    if slide.last and slide.credits.len() > 0 {
      place(bottom + left, dx: 110pt, dy: -80pt, block(width: 1700pt, text(size: 26pt, font: font("body"), fill: color("muted"), slide.credits.join("  ·  "))))
    }
  }
}

// The room the words have: the kit puts no more on a slide than fits in it.
#deck(room: (width: 1700pt, height: 690pt), words: words, draw: draw)
