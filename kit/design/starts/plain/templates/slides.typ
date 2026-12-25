// slides.typ: the slides for one service, each 1920 by 1080 (one point is one pixel).
// This is the kit's plain deck: what a church has until it has designed its own, and what
// is drawn in its place when its own cannot be. In design/templates/ it is yours: change anything.
#import "/kit.typ": *
#show: screen.with(fill: plain("ground"))
#set text(font: font("body"), fill: plain("words"), size: 76pt)

// How a slide's words are set. The kit measures this to decide how much goes on a slide,
// so everything that changes the words' size or spacing belongs in here.
// A unit is one sung line, one verse of a reading, or one thing said. It has: text; who
// (who says it); all (true when everyone says it); verse (its number); direction ("All
// stand.", in place of text). A text may have line breaks of its own in it (a creed, a prayer
// set in lines): they are kept.
#let words(slide) = {
  set par(leading: 0.42em, spacing: 0.85em)
  if slide.kind == "song" {
    slide.units.map(u => u.text).join(linebreak())
  } else {
    for u in slide.units {
      if has(u.direction) {
        text(size: 0.6em, style: "italic", fill: plain("quiet"), u.direction)
      } else {
        if has(u.who) and not u.all {
          text(size: 0.5em, fill: plain("accent"), upper(u.who))
          linebreak()
        }
        if has(u.verse) {
          text(size: 0.55em, fill: plain("accent"), baseline: -0.5em, u.verse)
          h(0.25em)
        }
        if u.all { strong(u.text) } else { u.text }
      }
      parbreak()
    }
  }
}

// One slide. `body` is its words, already set. A "title" slide is the opening one, or a line of
// the order with nothing to show (it has a label, and its name is the title). A slide has: kind ("title", "song",
// "reading", "words", "sermon"); label (the line's name in the order of service); title
// (the song's, or the passage); part ("Verse 2"); first, last, number, of (where it is
// among the slides of its song or reading); credits (whose the song is: show them once).
#let draw(slide, body) = {
  if slide.kind == "title" {
    place(center + horizon, align(center, {
      // The opening slide (it has no line of the order) names the church.
      if not has(slide.label) and has(church.name) {
        text(size: 36pt, fill: plain("quiet"), church.name)
        v(24pt)
      }
      fit(width: 1600pt, height: 500pt, sizes: (110pt, 90pt, 72pt), s => text(size: s, weight: "bold", slide.title))
      if has(slide.detail) {
        v(10pt)
        text(size: 48pt, fill: plain("quiet"), slide.detail)
      }
    }))
  } else if slide.kind == "sermon" {
    place(left + horizon, dx: 110pt, block(width: 1700pt, {
      text(size: 40pt, fill: plain("accent"), upper(slide.label))
      v(20pt)
      fit(width: 1700pt, height: 420pt, sizes: (120pt, 96pt, 80pt, 64pt), s => text(size: s, weight: "bold", slide.title))
      if has(slide.detail) {
        v(20pt)
        text(size: 48pt, fill: plain("quiet"), slide.detail)
      }
    }))
  } else {
    let head = (slide.title, slide.part).filter(has).join("  ·  ")
    place(top + left, dx: 110pt, dy: 64pt, text(size: 34pt, fill: plain("quiet"), head))
    place(left + horizon, dx: 110pt, dy: 24pt, body)
    if slide.last and slide.credits.len() > 0 {
      place(bottom + left, dx: 110pt, dy: -64pt, block(width: 1700pt, text(size: 26pt, fill: plain("quiet"), slide.credits.join("  ·  "))))
    }
  }
}

// The room the words have: the kit puts no more on a slide than fits in it.
#deck(room: (width: 1700pt, height: 740pt), words: words, draw: draw)
