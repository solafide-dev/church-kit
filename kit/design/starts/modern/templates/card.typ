// card.typ: the picture for one sermon, 1920 by 1080 (one point is one pixel).
// Modern: tall capitals hard to the left on a dark panel, a block of the church's colour,
// and the picture filling the other half. It is yours: change anything.
#import "/kit.typ": *
#show: screen.with(fill: color("band"))

// With a picture, the words have the left half and the picture the right. With none, the
// words have the whole card. The words never stand on the picture.
#let wide = if art != none { 800pt } else { 1700pt }
#if art != none {
  place(top + right, block(width: 940pt, height: 1080pt, clip: true, image(art, width: 100%, height: 100%, fit: "cover")))
}
// A bar of the church's colour down the left edge.
#place(top + left, rect(width: 28pt, height: 1080pt, fill: color("accent")))

#place(left + horizon, dx: 96pt, block(width: wide, {
  set text(font: font("display"), fill: ink("band-text"))
  set par(leading: 0.16em)
  set block(spacing: 36pt)
  if has(sermon.series) {
    // The series, over a short bar of the church's colour.
    block(spacing: 18pt, text(size: 44pt, tracking: 0.06em, fill: ink("band-muted"), upper(sermon.series)))
    block(rect(width: 120pt, height: 10pt, fill: color("accent")))
  }
  // The title is as large as fits: a short one is very large, a long one smaller.
  fit(width: wide, height: 560pt, sizes: (230pt, 190pt, 156pt, 128pt, 104pt, 86pt), s => block(inset: (bottom: 0.14 * s), text(size: s, upper(sermon.title))))
  if has(sermon.passage) {
    block(text(size: 70pt, fill: ink("band-muted"), upper(sermon.passage)))
  }
  let under = (sermon.speaker, sermon.day).filter(has).join("   /   ")
  if has(under) {
    block(text(size: 38pt, font: font("body"), weight: "bold", under))
  }
}))
