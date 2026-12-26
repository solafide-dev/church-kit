// card.typ: the picture for one sermon, 1920 by 1080 (one point is one pixel).
// This is the kit's plain card: what a church has until it has designed its own, and what
// is drawn in its place when its own cannot be. In design/templates/ it is yours: change anything.
//
// This card uses plain(...): four colours the kit works out from the church's, so that it can be
// read in any. A card of your own names the church's colours, and says what they stand on:
//   #let ground = color("bg")                    or color("bg", on: "dark"): the church's dark ground
//   #show: screen.with(fill: ground)
//   text(fill: ink("muted", on: ground), ...)    ink(...) for words: the nearest to the colour that can be read there
//   rect(fill: color("accent", on: ground))      color(...) for lines and shapes: the colour itself
#import "/kit.typ": *
#show: screen.with(fill: plain("ground"))

// This week's picture, when there is one, under a wash of the ground's colour, so that
// the words stand out whatever the picture is.
#if art != none {
  place(image(art, width: 100%, height: 100%, fit: "cover"))
  place(rect(width: 100%, height: 100%, fill: plain("ground").transparentize(15%)))
}

// Which of the sermon's details are under the title: [card] show in design/design.toml.
#let shown = design.card.at("show", default: ("passage", "speaker", "date"))

#place(left + horizon, dx: 140pt, block(width: 1640pt, {
  set text(font: font("display"), fill: plain("words"))
  set par(leading: 0.3em)
  set block(spacing: 26pt)
  // The title is as large as fits: a short one is large, a long one smaller.
  fit(width: 1640pt, height: 560pt, sizes: (132pt, 116pt, 100pt, 84pt, 72pt, 60pt), s => block(inset: (bottom: 0.14 * s), text(size: s, weight: "bold", sermon.title)))
  // A short bar of the church's colour.
  block(above: 30pt, below: 48pt, rect(width: 160pt, height: 8pt, fill: plain("accent")))
  if "passage" in shown and has(sermon.passage) {
    // Over a picture the accent may not be readable everywhere: the words' own colour always is.
    block(text(size: 58pt, font: font("body"), fill: if art != none { plain("words") } else { plain("accent") }, sermon.passage))
  }
  if "speaker" in shown and has(sermon.speaker) {
    block(text(size: 46pt, font: font("body"), sermon.speaker))
  }
  if "date" in shown and has(sermon.day) {
    block(text(size: 46pt, font: font("body"), sermon.day))
  }
}))

// The church's logo, small, in the corner, when it has one that can be drawn.
#if logo != none {
  place(bottom + right, dx: -140pt, dy: -90pt, image(logo, height: 90pt))
}
