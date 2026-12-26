// card.typ: the picture for one sermon, 1920 by 1080 (one point is one pixel).
// Side panel: a panel of the church's colour down the left, with the church's name and the
// day in it, and the title on a light page beside it. It is yours: change anything.
#import "/kit.typ": *
// What the words stand on. For a dark card in the church's own colours: color("bg", on: "dark").
#let ground = color("bg")
#show: screen.with(fill: ground)
#let panel = 640pt

// The panel. With a picture, the picture fills it and the church's name moves beside it,
// so that no word stands on a picture.
#place(top + left, block(width: panel, height: 1080pt, fill: color("band"), clip: true, {
  if art != none {
    image(art, width: 100%, height: 100%, fit: "cover")
  } else {
    set text(font: font("body"), fill: ink("band-text"))
    place(top + left, dx: 70pt, dy: 84pt, block(width: panel - 140pt, text(size: 38pt, weight: "bold", tracking: 0.14em, upper(church.name))))
    place(bottom + left, dx: 70pt, dy: -84pt, block(width: panel - 140pt, {
      set par(leading: 0.5em)
      if has(sermon.day) { text(size: 40pt, sermon.day) }
    }))
  }
}))

#place(left + horizon, dx: panel + 100pt, block(width: 1920pt - panel - 200pt, {
  set text(font: font("display"), fill: ink("text", on: ground))
  set par(leading: 0.22em)
  set block(spacing: 40pt)
  if has(sermon.series) {
    block(text(size: 36pt, font: font("body"), tracking: 0.14em, fill: ink("muted", on: ground), upper(sermon.series)))
  }
  // The title is as large as fits: a short one is large, a long one smaller.
  // The room under it is for the tail of a y or a g, which hangs below the line the letters stand on.
  fit(width: 1920pt - panel - 200pt, height: 520pt, sizes: (156pt, 130pt, 108pt, 90pt, 76pt, 64pt), s => block(width: 100%, inset: (bottom: 0.2 * s), text(size: s, sermon.title)))
  if has(sermon.passage) {
    // The passage, with a bar of the church's colour beside it.
    block(box(stroke: (left: 10pt + color("accent", on: ground)), inset: (left: 28pt, y: 10pt), text(size: 48pt, font: font("body"), sermon.passage)))
  }
  let under = if art != none { (sermon.speaker, sermon.day) } else { (sermon.speaker,) }
  if has(under.filter(has)) {
    block(text(size: 36pt, font: font("body"), fill: ink("muted", on: ground), under.filter(has).join("  ·  ")))
  }
}))
#if art != none {
  place(bottom + left, dx: panel + 100pt, dy: -70pt, text(size: 36pt, font: font("body"), weight: "bold", tracking: 0.14em, fill: ink("muted", on: ground), upper(church.name)))
}
