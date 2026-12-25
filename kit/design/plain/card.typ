// card.typ: the picture for one sermon, 1920 by 1080 (one point is one pixel).
// This is the kit's plain card. It is yours now: change anything.
#import "/kit.typ": *
#show: screen.with(fill: color("ground"))

// This week's picture, when there is one, under a wash of the ground's colour, so that
// the words stand out whatever the picture is.
#if art != none {
  place(image(art, width: 100%, height: 100%, fit: "cover"))
  place(rect(width: 100%, height: 100%, fill: color("ground").transparentize(15%)))
}

#place(left + horizon, dx: 140pt, block(width: 1640pt, {
  set text(font: font("display"), fill: color("words"))
  set par(leading: 0.3em)
  set block(spacing: 44pt)
  if has(sermon.series) {
    block(text(size: 40pt, fill: color("accent"), upper(sermon.series)))
  }
  // The title is as large as fits: a short one is large, a long one smaller.
  fit(width: 1640pt, height: 520pt, sizes: (170pt, 140pt, 115pt, 96pt, 80pt), s => text(size: s, weight: "bold", sermon.title))
  if has(sermon.passage) {
    block(text(size: 56pt, sermon.passage))
  }
  let under = (sermon.speaker, sermon.day).filter(has).join("  ·  ")
  if has(under) {
    block(text(size: 40pt, font: font("body"), fill: color("quiet"), under))
  }
}))

#place(bottom + right, dx: -140pt, dy: -90pt, text(size: 36pt, font: font("body"), fill: color("quiet"), church.name))
