// slides.typ: the slides for one service, each 1920 by 1080 (one point is one pixel).
// Modern: words large and bold from the left on a dark ground, a bar of the church's
// colour down the edge, the head in tall capitals. It is yours: change anything.
#import "/kit.typ": *
#show: screen.with(fill: color("band"))
#set text(font: font("body"), fill: color("band-text"), size: 78pt)

// How a slide's words are set. The kit measures this to decide how much goes on a slide,
// so everything that changes the words' size or spacing belongs in here.
// A unit is one sung line, one verse of a reading, or one thing said. It has: text; who
// (who says it); all (true when everyone says it); verse (its number); direction ("All
// stand.", in place of text).
#let words(slide) = {
  set par(leading: 0.36em, spacing: 0.8em)
  if slide.kind == "song" {
    strong(slide.units.map(u => u.text).join(linebreak()))
  } else {
    for u in slide.units {
      if has(u.direction) {
        text(size: 0.6em, fill: color("band-muted"), u.direction)
      } else {
        if has(u.who) and not u.all {
          text(size: 0.5em, font: font("display"), tracking: 0.06em, fill: color("band-muted"), upper(u.who))
          linebreak()
        }
        if has(u.verse) {
          text(size: 0.5em, weight: "bold", fill: color("band-muted"), baseline: -0.55em, u.verse)
          h(0.22em)
        }
        // What everyone says is bold; what one person says is not.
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
  place(top + left, rect(width: 28pt, height: 1080pt, fill: color("accent")))
  if slide.kind == "title" or slide.kind == "sermon" {
    place(left + horizon, dx: 110pt, block(width: 1700pt, {
      set block(spacing: 30pt)
      if slide.kind == "sermon" {
        block(text(size: 44pt, font: font("display"), tracking: 0.06em, fill: color("band-muted"), upper(slide.label)))
      }
      fit(width: 1700pt, height: 520pt, sizes: (220pt, 180pt, 150pt, 120pt, 96pt), s => par(leading: 0.16em, text(size: s, font: font("display"), upper(slide.title))))
      if has(slide.detail) {
        block(text(size: 46pt, fill: color("band-muted"), slide.detail))
      }
    }))
  } else {
    let head = (slide.title, slide.part).filter(has).join("   /   ")
    place(top + left, dx: 110pt, dy: 58pt, text(size: 44pt, font: font("display"), tracking: 0.05em, fill: color("band-muted"), upper(head)))
    place(left + horizon, dx: 110pt, dy: 30pt, body)
    if slide.last and slide.credits.len() > 0 {
      place(bottom + left, dx: 110pt, dy: -80pt, block(width: 1700pt, text(size: 26pt, fill: color("band-muted"), slide.credits.join("  ·  "))))
    }
  }
}

// The room the words have: the kit puts no more on a slide than fits in it.
#deck(room: (width: 1700pt, height: 740pt), words: words, draw: draw)
