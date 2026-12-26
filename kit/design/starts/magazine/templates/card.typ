// card.typ: the picture for one sermon, 1920 by 1080 (one point is one pixel).
// Magazine: the picture is the cover, edge to edge, and the title sits in a large quiet
// serif on a white band under it. It is yours: change anything.
#import "/kit.typ": *
// What the words stand on. For a dark card in the church's own colours: color("surface", on: "dark").
#let ground = color("surface")
#show: screen.with(fill: ground)

// The band the words stand on is as tall as they need: the picture has the rest. With no
// picture, a field of the church's dark colour stands where it would be.
#let band = 450pt
#place(top + left, block(width: 1920pt, height: 1080pt - band, clip: true, fill: color("band"), {
  if art != none {
    image(art, width: 100%, height: 100%, fit: "cover")
  }
}))
// The church's name, as a magazine's name, on a small label over the picture's corner.
#place(top + left, dx: 96pt, dy: 0pt, box(fill: color("band"), stroke: (bottom: 8pt + color("accent")), inset: (x: 28pt, top: 64pt, bottom: 26pt), text(size: 36pt, font: font("body"), weight: "bold", tracking: 0.12em, fill: ink("band-text"), upper(church.name))))

#place(bottom + left, block(width: 1920pt, height: band, inset: (x: 96pt, top: 36pt, bottom: 100pt), {
  set text(font: font("display"), fill: ink("text", on: ground))
  set par(leading: 0.2em)
  grid(columns: (1fr, 420pt), column-gutter: 60pt,
    {
      if has(sermon.series) {
        text(size: 36pt, font: font("body"), weight: "bold", tracking: 0.14em, fill: ink("muted", on: ground), upper(sermon.series))
        v(8pt)
      }
      // The title is as large as fits: a short one is large, a long one smaller.
      fit(width: 1248pt, height: if has(sermon.series) { 240pt } else { 300pt }, sizes: (150pt, 124pt, 104pt, 88pt, 74pt, 62pt), s => text(size: s, sermon.title))
    },
    // What goes with it, in a narrow column at the right, under a line.
    align(bottom, block(width: 100%, stroke: (top: 2pt + color("text", on: ground)), inset: (top: 22pt), {
      set text(font: font("body"), size: 36pt)
      set par(leading: 0.5em)
      // The passage is as large as leaves the rest its room, with some under it for the tail of a p or a y.
      fit(width: 420pt, height: 288pt, sizes: (44pt, 40pt, 36pt), s => {
        if has(sermon.passage) {
          block(below: 24pt, text(size: s, font: font("display"), style: "italic", sermon.passage))
        }
        (sermon.speaker, sermon.day).filter(has).map(t => text(fill: ink("muted", on: ground), t)).join(linebreak())
      })
    })),
  )
}))
