// kit.typ: what a church's template for a card or for slides draws with. It is the kit's own
// file: a template begins with `#import "/kit.typ": *` and never changes this file. Nothing
// here has a look. It holds the week's data, the church's design as a program reads it, and
// the work that is the same for every church: how much goes on a slide, the largest type
// that fits a box.

#let data = json("/data.json")
#let item = data.item // "card" or "slides"
#let church = data.church // who the church is: church.name, church.location, church.url
#let design = data.design // design/design.toml, whole: design.colors, design.fonts, design.card, design.slides
#let sermon = data.at("sermon", default: none) // a card's sermon: title, passage, speaker, day, date, series
#let art = data.at("art", default: none) // the card's picture: a path for image(), or none
// A picture the design uses every week is read from where it is kept: image("/design/art/NAME.png").
#let logo = data.at("logo", default: none) // the church's logo: a path for image(), or none

#let _mix = color.mix // before `color` is a name of the kit's own

// A colour and a font of the church's, by the name design/design.toml gives it. The names
// every church has: bg, surface, text, muted, line, accent, accent-soft, band, band-text,
// band-muted, band-line. A church may add any of its own.
//
// A church has two sets of them: [colors], and [colors.dark] for a dark ground. Say what a
// colour stands on, and it comes from the set for that:
//   #let ground = color("bg", on: "dark")        the church's dark ground ("light": its light one)
//   color("accent", on: ground)                  its accent for that ground
// With no `on`, it is the one under [colors].

// How two colours stand apart, from 1 (the same) to 21 (black on white). Words need 4.5.
#let _shine(c) = {
  let part(v) = { let v = v / 100%; if v <= 0.04045 { v / 12.92 } else { calc.pow((v + 0.055) / 1.055, 2.4) } }
  let (r, g, b, ..) = rgb(c).components()
  0.2126 * part(r) + 0.7152 * part(g) + 0.0722 * part(b)
}
#let contrast(one, other) = {
  let (a, b) = (_shine(one), _shine(other))
  (calc.max(a, b) + 0.05) / (calc.min(a, b) + 0.05)
}
#let is-dark(ground) = contrast(white, ground) >= contrast(black, ground)

#let _set(on) = {
  if type(on) == str {
    assert(on in ("light", "dark"), message: "on: is \"light\", \"dark\" or the colour behind, and not " + repr(on))
  }
  if on == "dark" or on != none and type(on) != str and is-dark(on) { design.colors.dark } else { design.colors }
}
#let color(name, on: none) = rgb(_set(on).at(name))

// The same colour for words: where the church's own cannot be read on the ground it stands on,
// the nearest to it that can. Set words with ink("muted", on: ground); draw lines and shapes
// with color("muted", on: ground). With no `on`, the ground is the one the name is meant for
// (text and muted on bg and surface, band-text and band-muted on band, on-accent on accent).
#let ink(name, on: none) = {
  if on == none {
    return rgb(data.at("ink", default: (:)).at(name, default: design.colors.at(name)))
  }
  let own = color(name, on: on)
  let ground = if type(on) != str { on } else { color(if name.starts-with("band") { "band" } else if name == "on-accent" { "accent" } else { "bg" }, on: on) }
  let least = 4.7 // a little over the 4.5 that is asked: the edge of a letter is softer than its colour
  let pole = if is-dark(ground) { white } else { black }
  let near = own
  for step in range(1, 21) { // towards black or white, a twentieth at a time, as far as it has to go
    if contrast(near, ground) >= least { break }
    near = _mix((own, 100% - step * 5%), (pole, step * 5%), space: rgb)
  }
  near
}
#let font(name) = design.fonts.at(name)

// Four colours worked out from the church's own that can always be read together: a ground,
// the words on it, an accent and a quiet one. The kit's plain templates use these.
#let plain(name) = rgb(data.plain.at(name))

// Whether a piece of the data is there. A piece that is not there is left off, with its
// label and the room it would take.
#let has(value) = value != none and value != "" and value != () and value != (:)

// A screen: a card, or a slide. 1920 by 1080, and one point is one pixel.
#let screen(fill: black, body) = {
  set page(width: 1920pt, height: 1080pt, margin: 0pt, fill: fill)
  set text(hyphenate: false, lang: "en")
  set par(justify: false)
  body
}

// The largest of `sizes` at which draw(size) is no taller than `height` when it is `width`
// wide. For a title that may be two words one week and twenty the next.
#let fit(width: 1600pt, height: 400pt, sizes: (160pt, 120pt, 96pt, 72pt), draw) = context {
  let chosen = sizes.last()
  for s in sizes {
    if measure(block(width: width, draw(s))).height <= height {
      chosen = s
      break
    }
  }
  block(width: width, draw(chosen))
}

// A deck -------------------------------------------------------------------------------------
//
// The kit decides what goes on each slide, by measuring the template's own words:
//   - a verse of a song stays on one slide when it fits; when it does not, it is cut
//     between lines into as few slides as fit, as even as can be. A line is never cut.
//   - a reading goes verse by verse; a verse too long for a slide goes sentence by sentence.
//   - what the people say back is kept with what the leader said.
// A template gives three things: the room the words have, how words are set, and the
// slide round them.

#let _fits(units, slide, words, room) = {
  measure(block(width: room.width, words((..slide, units: units)))).height <= room.height
}

#let _even(units, slide, words, room) = {
  let count = units.len()
  let n = 1
  while n < count {
    let out = ()
    let at = 0
    for i in range(n) {
      let take = calc.ceil((count - at) / (n - i))
      out.push(units.slice(at, at + take))
      at += take
    }
    if out.all(g => _fits(g, slide, words, room)) {
      return out
    }
    n += 1
  }
  if count == 0 { () } else { units.map(u => (u,)) }
}

#let _packed(units, slide, words, room) = {
  let parts = ()
  for u in units {
    if u.sentences.len() > 1 and not _fits((u,), slide, words, room) {
      for (i, s) in u.sentences.enumerate() {
        parts.push((..u, text: s, verse: if i == 0 { u.verse } else { "" }, who: if i == 0 { u.who } else { "" }, sentences: (), more: i > 0))
      }
    } else {
      parts.push(u)
    }
  }
  // What the people say back goes with what was said to them.
  let bundles = ()
  for u in parts {
    let before = if bundles.len() > 0 { bundles.last() } else { () }
    if u.all and before.len() == 1 and not before.last().all and before.last().direction == "" and _fits((..before, u), slide, words, room) {
      bundles.at(bundles.len() - 1) = (..before, u)
    } else {
      bundles.push((u,))
    }
  }
  let out = ()
  let now = ()
  for b in bundles {
    if now.len() > 0 and not _fits((..now, ..b), slide, words, room) {
      out.push(now)
      now = ()
    }
    now = (..now, ..b)
  }
  if now.len() > 0 {
    out.push(now)
  }
  // A last verse is not left alone on the last slide, when the one before can spare one.
  if out.len() > 1 {
    let i = out.len() - 1
    let before = out.at(i - 1)
    let here = out.at(i)
    if here.len() == 1 and before.len() > 2 and _fits((before.last(), ..here), slide, words, room) {
      out.at(i - 1) = before.slice(0, before.len() - 1)
      out.at(i) = (before.last(), ..here)
    }
  }
  out
}

#let _slides(moment, words, room) = {
  let base = (..moment, part: "", units: (), first: true, last: true, number: 1, of: 1)
  let out = ()
  if moment.kind == "song" {
    for part in moment.parts {
      let s = (..base, part: part.name)
      for g in _even(part.units, s, words, room) {
        out.push((..s, units: g))
      }
    }
  } else if moment.units.len() > 0 {
    out = _packed(moment.units, base, words, room).map(g => (..base, units: g))
  }
  if out.len() == 0 {
    out = (base,)
  }
  out.enumerate().map(((i, s)) => (..s, first: i == 0, last: i == out.len() - 1, number: i + 1, of: out.len()))
}

// The whole deck. `room` is the width and height the words may take. `words(slide)` sets
// slide.units. `draw(slide, body)` draws one slide: `body` is that slide's words, already
// set, to be put where the room is. Use place(...) in it: a slide is one page.
#let deck(room: (width: 1600pt, height: 760pt), words: none, draw: none) = context {
  let n = 0
  for moment in data.moments {
    for slide in _slides(moment, words, room) {
      if n > 0 {
        pagebreak()
      }
      n += 1
      draw(slide, block(width: room.width, words(slide)))
    }
  }
}
