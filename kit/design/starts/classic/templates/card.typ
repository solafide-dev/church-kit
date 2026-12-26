// card.typ: the picture for one sermon, 1920 by 1080 (one point is one pixel).
// Classic: a book's title page. Everything centred, inside a fine double frame, on paper.
// It is yours: change anything.
#import "/kit.typ": *
// What the words stand on. For a dark card in the church's own colours: color("bg", on: "dark").
#let ground = color("bg")
#show: screen.with(fill: ground)
#set text(font: font("display"), fill: ink("text", on: ground))

// The frame: two fine lines, the inner one finer.
#place(center + horizon, rect(width: 1832pt, height: 992pt, stroke: 3pt + color("text", on: ground)))
#place(center + horizon, rect(width: 1800pt, height: 960pt, stroke: 1pt + color("text", on: ground)))

// This week's picture, when there is one: a plate across the top, inside the frame. The
// words never stand on it, so any picture will do.
#let plate = if art != none { 400pt } else { 0pt }
#if art != none {
  place(top + center, dy: 76pt, block(width: 1768pt, height: plate, clip: true, image(art, width: 100%, height: 100%, fit: "cover")))
}

#place(top + center, dy: 76pt + plate, block(width: 1640pt, height: 928pt - plate, align(center + horizon, {
  set par(leading: 0.28em)
  set block(spacing: 30pt)
  if has(sermon.series) {
    block(text(size: 36pt, tracking: 0.22em, fill: ink("muted", on: ground), upper(sermon.series)))
  }
  // The title is as large as fits the room it has: a short one is large, a long one smaller.
  // The room under it is for the tail of a y or a g, which hangs below the line the letters stand on.
  fit(width: 1640pt, height: if art != none { 250pt } else { 470pt }, sizes: (150pt, 124pt, 100pt, 84pt, 70pt, 58pt), s => block(width: 100%, inset: (bottom: 0.2 * s), align(center, text(size: s, sermon.title))))
  // A small ornament between the title and what is under it.
  block(box(width: 360pt, {
    place(left + horizon, line(length: 150pt, stroke: 1.5pt + color("accent", on: ground)))
    place(center + horizon, rotate(45deg, rect(width: 14pt, height: 14pt, fill: color("accent", on: ground))))
    place(right + horizon, line(length: 150pt, stroke: 1.5pt + color("accent", on: ground)))
  }))
  if has(sermon.passage) {
    block(text(size: 54pt, style: "italic", sermon.passage))
  }
  let under = (sermon.speaker, sermon.day).filter(has).join("  ·  ")
  if has(under) {
    block(text(size: 40pt, fill: ink("muted", on: ground), under))
  }
})))
