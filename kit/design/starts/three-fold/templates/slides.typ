// slides.typ: the slides for one service, each 1920 by 1080 (one point is one pixel).
// Three-fold: centred letters on the church's colour, inside a fine line, with what the
// people say set off in bold and marked. It is yours: change anything.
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
  set par(leading: 0.38em, spacing: 0.75em)
  if slide.kind == "song" {
    slide.units.map(u => u.text).join(linebreak())
  } else {
    for u in slide.units {
      if has(u.direction) {
        // A rubric: what to do, small and in italics.
        text(size: 0.58em, style: "italic", fill: ink("band-muted"), u.direction)
      } else {
        if has(u.who) and not u.all {
          text(size: 0.44em, style: "italic", fill: ink("band-muted"), u.who)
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

#let cross(high, paint) = box(width: high * 0.66, height: high, {
  place(center + top, rect(width: high * 0.13, height: high, fill: paint))
  place(center + top, dy: high * 0.27, rect(width: high * 0.66, height: high * 0.13, fill: paint))
})

// One slide. `body` is its words, already set. A slide has: kind ("title", "song",
// "reading", "words", "sermon"); label (the line's name in the order of service); title
// (the song's, or the passage); part ("Verse 2"); first, last, number, of (where it is
// among the slides of its song or reading); credits (whose the song is: show them once).
#let draw(slide, body) = {
  place(center + horizon, rect(width: 1840pt, height: 1000pt, stroke: 1.5pt + color("band-muted")))
  if slide.kind == "title" or slide.kind == "sermon" {
    place(center + horizon, block(width: 1560pt, align(center, {
      set block(spacing: 36pt)
      block(cross(120pt, color("band-text")))
      if slide.kind == "sermon" {
        block(text(size: 34pt, tracking: 0.2em, fill: ink("band-muted"), upper(slide.label)))
      }
      // The room under it is for the tail of a y or a g, which hangs below the line the letters stand on.
      fit(width: 1560pt, height: 400pt, sizes: (130pt, 108pt, 88pt, 72pt), s => block(width: 100%, inset: (bottom: 0.2 * s), align(center, text(size: s, font: font("display"), slide.title))))
      if has(slide.detail) {
        block(text(size: 46pt, style: "italic", slide.detail))
      }
    })))
  } else {
    let head = (slide.title, slide.part).filter(has).join("  ·  ")
    place(top + center, dy: 76pt, text(size: 34pt, style: "italic", fill: ink("band-muted"), head))
    place(center + horizon, dy: 24pt, body)
    if slide.last and slide.credits.len() > 0 {
      place(bottom + center, dy: -70pt, block(width: 1600pt, align(center, text(size: 24pt, fill: ink("band-muted"), slide.credits.join("  ·  ")))))
    }
  }
}

// The room the words have: the kit puts no more on a slide than fits in it.
#deck(room: (width: 1600pt, height: 720pt), words: words, draw: draw)
