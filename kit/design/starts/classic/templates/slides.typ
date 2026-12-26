// slides.typ: the slides for one service, each 1920 by 1080 (one point is one pixel).
// Classic: a book's letters, centred, light on dark, a fine line under each slide's head.
// It is yours: change anything.
#import "/kit.typ": *
#show: screen.with(fill: color("band"))
#set text(font: font("body"), fill: ink("band-text"), size: 80pt)

// How a slide's words are set. The kit measures this to decide how much goes on a slide,
// so everything that changes the words' size or spacing belongs in here.
// A unit is one sung line, one verse of a reading, or one thing said. It has: text; who
// (who says it); all (true when everyone says it); verse (its number); direction ("All
// stand.", in place of text).
#let words(slide) = {
  set align(center)
  set par(leading: 0.4em, spacing: 0.8em)
  if slide.kind == "song" {
    slide.units.map(u => u.text).join(linebreak())
  } else {
    for u in slide.units {
      if has(u.direction) {
        text(size: 0.62em, style: "italic", fill: ink("band-muted"), u.direction)
      } else {
        if has(u.who) and not u.all {
          text(size: 0.46em, tracking: 0.18em, fill: ink("band-muted"), upper(u.who))
          linebreak()
        }
        if has(u.verse) {
          text(size: 0.5em, fill: ink("band-muted"), baseline: -0.55em, u.verse)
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
#let rule = line(length: 220pt, stroke: 1.5pt + color("band-muted"))
#let draw(slide, body) = {
  if slide.kind == "title" or slide.kind == "sermon" {
    place(center + horizon, block(width: 1600pt, align(center, {
      set block(spacing: 34pt)
      if slide.kind == "sermon" {
        block(text(size: 36pt, tracking: 0.24em, fill: ink("band-muted"), upper(slide.label)))
      }
      // The room under it is for the tail of a y or a g, which hangs below the line the letters stand on.
      fit(width: 1600pt, height: 460pt, sizes: (130pt, 108pt, 88pt, 72pt), s => block(width: 100%, inset: (bottom: 0.2 * s), align(center, text(size: s, font: font("display"), slide.title))))
      block(rule)
      if has(slide.detail) {
        block(text(size: 48pt, style: "italic", slide.detail))
      }
    })))
  } else {
    let head = (slide.title, slide.part).filter(has).join("  ·  ")
    place(top + center, dy: 62pt, text(size: 32pt, tracking: 0.2em, fill: ink("band-muted"), upper(head)))
    place(top + center, dy: 122pt, rule)
    place(center + horizon, dy: 30pt, body)
    if slide.last and slide.credits.len() > 0 {
      place(bottom + center, dy: -80pt, block(width: 1640pt, align(center, text(size: 26pt, fill: ink("band-muted"), slide.credits.join("  ·  ")))))
    }
  }
}

// The room the words have: the kit puts no more on a slide than fits in it.
#deck(room: (width: 1640pt, height: 730pt), words: words, draw: draw)
