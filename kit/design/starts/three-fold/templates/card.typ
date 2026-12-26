// card.typ: the picture for one sermon, 1920 by 1080 (one point is one pixel).
// Three-fold: a window with an arched head, a small cross, and centred letters on the
// church's colour. It is yours: change anything.
#import "/kit.typ": *
#show: screen.with(fill: color("band"))
#set text(font: font("display"), fill: ink("band-text"))

#let cross(high, paint) = box(width: high * 0.66, height: high, {
  place(center + top, rect(width: high * 0.13, height: high, fill: paint))
  place(center + top, dy: high * 0.27, rect(width: high * 0.66, height: high * 0.13, fill: paint))
})

// The window, at the left: this week's picture looks through it. With no picture it is an
// outline with the cross in it.
#let (wide, high) = (600pt, 900pt)
#place(left + horizon, dx: 130pt, {
  if art != none {
    block(width: wide, height: high, radius: (top: wide / 2), clip: true, image(art, width: 100%, height: 100%, fit: "cover"))
  } else {
    block(width: wide, height: high, radius: (top: wide / 2), stroke: 2.5pt + color("band-text"), align(center + horizon, cross(230pt, color("band-text"))))
  }
})
// A second, finer line round the window.
#place(left + horizon, dx: 112pt, block(width: wide + 36pt, height: high + 36pt, radius: (top: wide / 2 + 18pt), stroke: 1pt + color("band-muted")))

#place(left + horizon, dx: 130pt + wide + 110pt, block(width: 1920pt - wide - 370pt, align(center, {
  set par(leading: 0.26em)
  set block(spacing: 36pt)
  block(text(size: 36pt, tracking: 0.2em, fill: ink("band-muted"), upper(church.name)))
  if has(sermon.series) {
    block(text(size: 36pt, style: "italic", sermon.series))
  }
  // The title is as large as fits: a short one is large, a long one smaller.
  // The room under it is for the tail of a y or a g, which hangs below the line the letters stand on.
  fit(width: 1920pt - wide - 370pt, height: 480pt, sizes: (140pt, 116pt, 96pt, 80pt, 66pt, 56pt), s => block(width: 100%, inset: (bottom: 0.2 * s), align(center, text(size: s, sermon.title))))
  block(line(length: 160pt, stroke: 1.5pt + color("band-muted")))
  if has(sermon.passage) {
    block(text(size: 52pt, style: "italic", sermon.passage))
  }
  let under = (sermon.speaker, sermon.day).filter(has).join("  ·  ")
  if has(under) {
    block(text(size: 38pt, fill: ink("band-muted"), under))
  }
})))
