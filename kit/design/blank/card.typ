// A card begun from nothing: the church's colours, fonts and mark are at hand, and nothing is
// decided. Everything below is only there to be read once: put your own arrangement in its place.
#import "/kit.typ": *

// What the words stand on: "light", "dark", or a colour of the church's own.
#let ground = color("bg", on: "light")
#show: screen.with(fill: ground)

// This week's picture is `art`, and may be anywhere: whole, in a panel, in a shape, or not there.
// With words over it, put a wash of the ground between them.
#if art != none {
  place(image(art, width: 100%, height: 100%, fit: "cover"))
  place(rect(width: 100%, height: 100%, fill: ground.transparentize(10%)))
}

// The church's mark, where it has one.
#if logo != none { place(top + left, dx: 120pt, dy: 100pt, image(logo, height: 90pt)) }

#place(left + horizon, dx: 120pt, block(width: 1680pt, {
  set text(font: font("body"), size: 46pt, fill: ink("text", on: ground))
  set par(leading: 0.3em)
  set block(spacing: 48pt)
  // The title is as large as fits. ink(...) is for words, color(...) for lines and shapes.
  fit(width: 1680pt, height: 560pt, sizes: (150pt, 124pt, 100pt, 84pt, 70pt, 60pt), s => text(size: s, font: font("display"), sermon.title))
  if has(sermon.passage) { block(text(fill: ink("accent", on: ground), sermon.passage)) }
  if has(sermon.speaker) { block(text(fill: ink("muted", on: ground), sermon.speaker)) }
}))
