// slides.typ: the slides for one service, each 1920 by 1080 (one point is one pixel).
// Side panel: a panel of the church's colour down the left says where the service is (the
// song, the part of it), and the words stand on a light page beside it.
// It is yours: change anything.
#import "/kit.typ": *
#show: screen.with(fill: color("bg"))
#set text(font: font("body"), fill: color("text"), size: 74pt)
#let panel = 440pt

// How a slide's words are set. The kit measures this to decide how much goes on a slide,
// so everything that changes the words' size or spacing belongs in here.
// A unit is one sung line, one verse of a reading, or one thing said. It has: text; who
// (who says it); all (true when everyone says it); verse (its number); direction ("All
// stand.", in place of text).
#let words(slide) = {
  set par(leading: 0.4em, spacing: 0.8em)
  if slide.kind == "song" {
    slide.units.map(u => u.text).join(linebreak())
  } else {
    for u in slide.units {
      if has(u.direction) {
        text(size: 0.6em, style: "italic", fill: color("muted"), u.direction)
      } else {
        if has(u.who) and not u.all {
          text(size: 0.42em, weight: "bold", tracking: 0.12em, fill: color("muted"), upper(u.who))
          linebreak()
        }
        if has(u.verse) {
          text(size: 0.5em, weight: "bold", fill: color("muted"), baseline: -0.55em, u.verse)
          h(0.22em)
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
  if slide.kind == "title" or slide.kind == "sermon" {
    // The whole slide in the church's colour, the name in the display face.
    place(top + left, rect(width: 1920pt, height: 1080pt, fill: color("band")))
    place(left + horizon, dx: 130pt, block(width: 1660pt, {
      set text(fill: color("band-text"))
      set block(spacing: 34pt)
      if slide.kind == "sermon" {
        block(text(size: 32pt, weight: "bold", tracking: 0.14em, fill: color("band-muted"), upper(slide.label)))
      }
      fit(width: 1660pt, height: 500pt, sizes: (150pt, 124pt, 100pt, 84pt, 70pt), s => par(leading: 0.06em, text(size: s, font: font("display"), top-edge: "ascender", bottom-edge: "descender", slide.title)))
      if has(slide.detail) {
        block(text(size: 46pt, fill: color("band-muted"), slide.detail))
      }
    }))
  } else {
    place(top + left, block(width: panel, height: 1080pt, fill: color("band"), inset: (x: 64pt, y: 84pt), {
      set text(fill: color("band-text"))
      set par(leading: 0.3em)
      text(size: 46pt, font: font("display"), top-edge: "ascender", bottom-edge: "descender", slide.title)
      if has(slide.part) {
        v(18pt)
        text(size: 30pt, weight: "bold", tracking: 0.12em, fill: color("band-muted"), upper(slide.part))
      }
      if slide.last and slide.credits.len() > 0 {
        place(bottom + left, text(size: 26pt, fill: color("band-muted"), slide.credits.join(linebreak())))
      }
    }))
    place(left + horizon, dx: panel + 90pt, body)
  }
}

// The room the words have: the kit puts no more on a slide than fits in it.
#deck(room: (width: 1290pt, height: 880pt), words: words, draw: draw)
