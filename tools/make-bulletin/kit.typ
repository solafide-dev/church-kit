// What a block writes with. Every template begins with: #import "/kit.typ": *
//
// How each thing looks is the design's: a template says what is printed, and in which look.
// Every look is also a label, so a stylesheet can reach it: #show <section>: set text(red).
// The names in this file, and what each takes, stay the same from one version of the kit to
// the next. A name that begins with _ is the kit's own.

#let _data = json("/bulletin.json")
#let service = _data.service
#let church = _data.church
#let settings = _data.settings
#let colors = _data.design.colors.pairs().map(p => (p.at(0), rgb(p.at(1)))).to-dict()
#let style = _data.design.style
#let _looks = _data.design.looks
#let _page = _data.page
#let _fonts = _data.fonts
#let size = float(sys.inputs.at("size", default: "11")) * 1pt // of the type, on this try
#let page-width = _page.width * 1pt
#let page-height = _page.height * 1pt
#let page-margin = _page.margin * 1pt
#let _width = state("kit-width", 0pt) // of the words where we are
#let _height = state("kit-height", 0pt)
#let _kind = state("kit-kind", "page")
#let _ink = state("kit-ink", colors.line) // of the lines where we are

// The records of a type that a block says it `reads`.
#let records(kind) = _data.records.at(kind, default: ())

// Looks -----------------------------------------------------------------------------------

#let _case(name) = if name in ("heading", "section") { style.heading_case } else if name in ("wordmark", "cover-wordmark") { style.wordmark_case } else { none }

#let _dress(name, look, doc) = {
  let own = _case(name)
  let raised = own == "upper" or (own == none and look.at("upper", default: false))
  let track = if raised { look.at("track", default: 0.14) } else if own == none { look.at("track", default: 0) } else { 0 }
  let to = (:)
  if "size" in look or own != none { to.size = size * look.at("size", default: 1) }
  if "color" in look { to.fill = colors.at(look.color) }
  if "italic" in look { to.style = if look.italic { "italic" } else { "normal" } }
  if "bold" in look { to.weight = if look.bold { "bold" } else { "regular" } }
  if "font" in look { to.font = _fonts.at(look.font) }
  if look.at("bold", default: false) and "bold" in _fonts { to.font = _fonts.bold }
  if track != 0 { to.tracking = 1em * track }
  if "rise" in look { to.baseline = -size * look.rise }
  show label(name): set text(..to)
  show label(name): set block(above: size * look.at("before", default: 0)) if "before" in look
  show label(name): set align((left: left, center: center, right: right).at(look.at("align", default: "left"))) if "align" in look
  show label(name): it => if raised { upper(it) } else { it }
  doc
}

// Everything in one colour, for words on a band or a picture.
#let on-band(body, fill: colors.band-text) = {
  set text(fill: fill)
  _ink.update(fill)
  _looks.keys().fold(body, (doc, name) => { show label(name): set text(fill: fill); doc })
  _ink.update(colors.line)
}

// Lays the kit's look on everything. Where a church's own templates print, `letters` are all the
// fonts have, and a letter beside them is told of, which would else be an empty box.
#let _base(doc) = {
  show regex(if _data.letters == "" { "[^\\s\\S]" } else { "[^\\s" + _data.letters + "]" }): it => { it; [#metadata((what: "lacks", letter: it.text))<kit-told>] }
  set document(title: _data.title, author: church.name)
  set page(width: _page.width * 1pt, height: _page.height * 1pt, margin: _page.margin * 1pt)
  set page(fill: colors.bg) if colors.bg != rgb("#ffffff")
  set text(font: _fonts.body, size: size, fill: colors.text, fallback: false, hyphenate: false, top-edge: 1em, bottom-edge: -(style.leading - 1) * 1em)
  set par(leading: 0pt, spacing: 0pt, justify: false)
  set block(above: 0pt, below: 0pt)
  set columns(gutter: style.column_gap * 1pt)
  _looks.pairs().fold(doc, (doc, pair) => _dress(..pair, doc))
}

#let _fits(body) = _height.get() == 0pt or measure(block(width: _width.get(), body)).height <= _height.get()

// Words in a look, inside a line; and a line, or a paragraph, of its own.
#let run(look, body) = [#text(body)#label(look)]
// `whole` keeps it on one page, when it fits on one.
#let say(look, body, whole: false, ..more) = if body not in (none, "", []) {
  let body = { set block(above: 0pt, below: 0pt); body }
  if whole { context [#block(width: 100%, breakable: not _fits(body), ..more, body)#label(look)] } else { [#block(width: 100%, ..more, body)#label(look)] }
}

#let _rule(length: 100%) = context line(length: length, stroke: style.rule * 1pt + _ink.get())

// Keeps what it is given on one page, when it fits on one.
#let together(body, ..more) = context block(width: 100%, breakable: not _fits(body), ..more, body)

// Headings ----------------------------------------------------------------------------------

#let _side(em) = box(height: em * 0.72, width: 100%, align(bottom, _rule()))
#let _ruled(look, body, rule) = {
  let em = size * _looks.at(look).at("size", default: 1)
  let heading = if rule == "sides" {
    grid(columns: (1fr, auto, 1fr), column-gutter: 0.9em, _side(em), align(center, body), _side(em))
  } else { body }
  say(look, sticky: true, breakable: false, {
    if rule in ("above", "both") { place(top, dy: -0.35em, _rule()) }
    if rule == "bar" { place(top, dy: -0.5em, context rect(width: 2.2em, height: 0.2em, fill: _ink.get(), stroke: none)) }
    if rule in ("under", "both") { pad(bottom: 0.35em, heading); place(bottom, dy: -0.25em, _rule()) } else { heading }
  })
}

// The heading of a block, and one in the order of service.
#let headline(body) = if body not in ("", none, []) { _ruled("heading", body, style.heading_rule) }
#let section(body, detail: "") = if body not in ("", none, []) {
  _ruled("section", { body; if detail != "" { h(0.8em); run("detail", detail) } }, style.section_rule)
}

// The design's small rule between two things.
#let ornament() = if style.ornament != "none" {
  block(width: 100%, height: 1.1 * size, above: 0.9 * size, sticky: true, context {
    if style.ornament == "diamond" {
      align(center + horizon, grid(columns: (15% - 0.7 * size, auto, 15% - 0.7 * size), align: horizon, column-gutter: 0.38 * size, _rule(), polygon(fill: _ink.get(), (0pt, 0.32 * size), (0.32 * size, 0pt), (0.64 * size, 0.32 * size), (0.32 * size, 0.64 * size)), _rule()))
    } else if style.ornament == "bar" { place(top, dy: 0.3 * size, rect(width: 4 * size, height: 0.32 * size, fill: _ink.get(), stroke: none)) } else { align(center + horizon, _rule(length: 30%)) }
  })
}

// The order of service ------------------------------------------------------------------------

// What the people are asked to do: "All bow".
#let direction(body) = say("direction", body)

// Small print that belongs to what is above it.
#let small(body, ..more) = say("small", breakable: false, ..more, if type(body) == array { body.join(linebreak()) } else { body })

#let _flat(parts) = parts.map(p => if type(p) == array { p } else { (p,) }).flatten().filter(p => p != none)

// A line of the order: its name, what stands beside it (a song's title, a passage), a small
// word after the name ("stand"), what is said of the detail, and then what comes under it.
// `whole` keeps it all on one page, when it fits on one, and `sticky` with what follows it.
#let item(name, detail: "", note: "", beside: "", whole: false, sticky: false, ..parts) = {
  let parts = _flat(parts.pos())
  let left = { run("label", name); if note != "" { run("note", "  " + note) } }
  let has = detail != "" or beside != ""
  if style.item == "column" {
    if has { parts.insert(0, block(width: 100%, { run("detail", detail); if detail != "" and beside != "" { linebreak() }; if beside != "" { run("beside", beside) } })) }
    let share = style.item_column * 100%
    return say("item", whole: whole, sticky: sticky, context {
      let wide = _width.get()
      let high = measure(block(width: wide * style.item_column - size, left)).height
      let (n, used) = (0, 0pt)
      while n < parts.len() and used < high {
        used += measure(block(width: wide * (1 - style.item_column), parts.at(n))).height
        n += 1
      }
      block(width: 100%, sticky: n < parts.len(), grid(columns: (share, 1fr), pad(right: size, left), parts.slice(0, n).join()))
      if n < parts.len() { block(width: 100%, above: 0.35 * size, inset: (left: share), parts.slice(n).join()) }
    })
  }
  let right = { if detail != "" { run("detail", detail) }; if detail != "" and beside != "" { run("beside", "   ") }; if beside != "" { run("beside", beside) } }
  say("item", whole: whole, sticky: sticky, {
    block(width: 100%, sticky: parts.len() > 0, breakable: false, if not has { left } else {
      layout(room => {
        let (a, b) = (measure(left).width, measure(right).width)
        if a + b + 2 * size > room.width { left; block(inset: (left: 1.5 * size), right) } else {
          let from = calc.ceil((a + 0.6 * size) / 5pt) * 5pt // the dots of every line stand under one another
          let to = room.width - b - 0.6 * size
          left
          box(width: 1fr, if style.dots and to > from { place(dy: -0.07 * size, dx: from - a, line(length: to - from, stroke: (paint: colors.muted, thickness: 0.9pt, cap: "round", dash: (array: (0pt, 5pt), phase: 0pt)))) })
          right
        }
      })
    })
    parts.join()
  })
}

#let _verse(part) = { if part.verse != "" { run("verse", part.verse + sym.space.nobreak) }; part.text }

// What is said, in parts: each voice is named, and what everyone says stands out. Hands back
// a list, to be given to `item`, or joined: spoken(words).join().
#let spoken(words) = {
  let out = ()
  let voices = words.map(w => w.who).filter(w => w != "").dedup()
  let gutter = () => if voices.len() == 0 { 0pt } else { calc.min(calc.max(..voices.map(v => measure(run("who", v)).width)) + 0.9 * size, _width.get() * 0.26) }
  let (n, before) = (0, "")
  while n < words.len() {
    let word = words.at(n)
    if word.direction != "" {
      out.push(say("direction", context pad(left: gutter(), word.direction)))
      n += 1
      before = ""
      continue
    }
    let last = n + 1 // verses that one voice reads run on in one paragraph
    while last < words.len() and words.at(last).verse != "" and word.verse != "" and words.at(last).who == word.who { last += 1 }
    let group = words.slice(n, last)
    let body = if group.len() == 1 and "\n" in word.text { word.text.split("\n").map(l => block(width: 100%, par(hanging-indent: 0.9 * size, l))).join() } else { group.map(_verse).join(" ") }
    let voice = if word.who != before { word.who } else { "" }
    let whole = if voices.len() == 0 { body } else { context grid(columns: (gutter(), 1fr), if voice != "" { pad(right: 0.4 * size, run("who", voice)) }, body) }
    out.push(if word.all { say("people", whole: true, whole) } else { say(if word.verse != "" { "reading" } else { "leader" }, sticky: word.verse == "" and last < words.len(), whole) })
    before = word.who
    n = last
  }
  out
}

// A song's parts in the order they are sung; one that comes back is only named. A list, as above.
#let sung(parts) = parts.map(part => {
  let in-line = pad.with(left: if style.item == "column" { 0pt } else { 1.5 * size })
  if part.again { say("again", in-line[(#part.name)]) } else {
    together(above: size * _looks.at(if part.name == "" { "sung" } else { "part" }).at("before", default: 0), {
      say("part", in-line(part.name))
      let words = in-line(part.lines.map(l => block(width: 100%, par(hanging-indent: size, l))).join())
      if part.name == "" { say("sung", words) } else { say("sung", above: 0pt, words) }
    })
  }
})

// The church's own words ------------------------------------------------------------------------

#let _inline(text-of) = {
  let at = 0
  for m in text-of.matches(regex("\*\*[^*\n]+\*\*|\*[^*\n]+\*")) {
    text-of.slice(at, m.start)
    if m.text.starts-with("**") { text(weight: "bold", ..if "bold" in _fonts { (font: _fonts.bold) }, m.text.slice(2, -2)) } else { run("soft", m.text.slice(1, -1)) }
    at = m.end
  }
  text-of.slice(at)
}

// Paragraphs with an empty line between, **bold** and *italic*, a line that begins with "- "
// in a list, and "# " for a small heading.
#let prose(body) = for chunk in body.trim().split(regex("\n[ \t]*\n\s*")) {
  let begun = false
  let held = ()
  for l in (..chunk.split("\n"), none) {
    let starts = l == none or l.trim().starts-with("- ") or l.trim().starts-with("# ")
    if starts and held.len() > 0 {
      let t = held.join("\n").trim()
      if t.starts-with("# ") { say("subheading", sticky: true, _inline(t.slice(2))) } else if t.starts-with("- ") {
        say("standing", ..if begun { (above: 0.2 * size) }, grid(columns: (1.1 * size, 1fr), h(0.3 * size) + sym.bullet, _inline(t.slice(2).split("\n").join(linebreak()))))
        begun = true
      } else { say("standing", t.split("\n").map(_inline).join(linebreak())) }
      held = ()
    }
    if l != none { held.push(l) }
  }
}

// Pictures ----------------------------------------------------------------------------------------

#let _where(look) = (left: left, center: center, right: right).at(_looks.at(look).at("align", default: "left"))

// A picture the church named in a setting, or a code to scan: at most so wide, and so high.
#let picture(path, width: 70%, height: none, align: auto) = if path not in ("", none) {
  let where = if align == auto { _where("name") } else { align }
  block(width: 100%, above: 0.6 * size, below: 0.6 * size, breakable: false, std.align(where, layout(room => {
    let most = if type(width) == ratio { room.width * width } else { width }
    let high = if height == none { room.height } else { height }
    let as-high = measure(image(path, height: high))
    if height != none and as-high.width <= most { image(path, height: high) } else {
      let as-wide = measure(image(path, width: most))
      if as-wide.height <= high { image(path, width: most) } else { image(path, height: high) }
    }
  })))
}

// An address drawn as a code to scan, with words beside it.
#let scan(path, words: "", width: 6.5 * size) = if path not in ("", none) {
  let code = block(width: width, fill: white, inset: 0.3 * size, image(path, width: 100%))
  if words == "" { block(width: 100%, above: 0.8 * size, breakable: false, std.align(_where("name"), code)) } else {
    block(above: 0.8 * size, breakable: false, grid(columns: (width, 1fr), column-gutter: size, align: horizon, code, say("standing", words)))
  }
}

// Something over the whole width of the page, past its margins, from the top.
#let page-wide(body, height: 100%) = context {
  let at = here().position()
  place(top + left, dx: -at.x, dy: -at.y, block(width: _page.width * 1pt, height: _page.height * 1pt * (height / 100%), clip: true, body))
}

// A line of the church's own in the look of the theme, or paragraphs when it has several.
#let prose-or-line(body) = if "\n" in body { prose(body) } else { say("theme", above: 0pt, _inline(body)) }

// What a block without code shows: {kind: "text" | "list" | "links" | "rows", ...}.
#let shown(part) = {
  if part.kind == "text" { for p in part.paragraphs { say("standing", p.split("\n").join(linebreak())) } }
  if part.kind == "list" { for (n, p) in part.items.enumerate() { say("standing", ..if n > 0 { (above: 0.2 * size) }, grid(columns: (1.1 * size, 1fr), h(0.3 * size) + sym.bullet, p)) } }
  if part.kind == "links" { for l in part.links { say("standing", { l.label; if l.label != l.url { [: ]; link(l.url, l.url.trim("https://", at: start)) } }) } }
  if part.kind == "rows" { for r in part.rows { item(r.label, detail: r.detail, if r.words != "" { say("standing", above: 0.2 * size, r.words) }) } }
}

// Room to write ------------------------------------------------------------------------------------

// Ruled lines: so many, or as many as the page has room for, and every page of a folded
// bulletin that would be left empty.
#let writing-lines(count: 0) = {
  let row = 2.1 * size
  let ruled(n) = for _ in range(n) { block(width: 100%, height: row, breakable: false, place(bottom, line(length: 100%, stroke: 0.5pt + colors.faint))) }
  if count > 0 { return ruled(count) }
  let fill = block(width: 100%, height: 1fr, layout(room => ruled(int(room.height / row + 0.001))))
  context { if _page.height * 1pt - _page.bottom * 1pt - here().position().y < 3 * row { colbreak(weak: true) } }
  fill
  context if _kind.get() == "page" {
    [#metadata((what: "fill", page: here().page()))<kit-told>]
    if query(selector(<kit-told>).after(here(), inclusive: false)).filter(m => m.value.what == "fill").len() == 0 { for _ in range(int(sys.inputs.at("empty", default: "0"))) { pagebreak(); fill } }
  }
}

// Pages, from here to the end: the kit's own ------------------------------------------------------------

#let _tell(words) = [#metadata((what: "said", words: words))<kit-told>]

// How much shorter each run of pages is made, so that its columns end level: found by trying.
#let _short = json(bytes(sys.inputs.at("short", default: "{}")))

#let _segment(paper, n: 0, kind: "page", columns: 1, side: none, body) = {
  let (w, h, m) = (_page.width * 1pt, _page.height * 1pt, _page.margin * 1pt)
  let shift = if kind == "cover" and style.cover_frame == "band" { calc.max(10pt, 35pt - m) } else { 0pt }
  let panel = if side == none { 0pt } else { w * style.side_width }
  let (on-left, gap) = (style.side == "left", calc.min(m, 0.4in))
  let margin = (top: m, bottom: if kind == "cover" { m } else { _page.bottom * 1pt }, left: m + shift, right: m - shift)
  if side != none { if on-left { margin.left = panel + gap } else { margin.right = panel + gap } }
  let wide = w - margin.left - margin.right
  let column = (wide - (columns - 1) * style.column_gap * 1pt) / columns
  let high = h - margin.top - margin.bottom
  margin.bottom += _short.at(str(n), default: 0) * 1pt
  page(columns: columns, margin: margin, background: {
    // The panel is on the page its words are on. A page after that keeps the room.
    if side != none { context if query(selector(<kit-side>).after(here())).any(m => m.location().page() == here().page()) { place(top + if on-left { left } else { right }, rect(width: panel, height: 100%, fill: colors.band, stroke: none)) } }
    if style.column_line and columns > 1 {
      for n in range(1, columns) { place(top + left, dx: margin.left + n * column + (n - 0.5) * style.column_gap * 1pt, dy: margin.top, line(angle: 90deg, length: high, stroke: 0.5pt + colors.faint)) }
    }
    (paper.background)(kind, service, church)
    context {
      let (n, total) = (here().page(), counter(page).final().first())
      if total > 1 and kind not in ("cover", "blank") {
        let outer = if calc.even(n) and _page.folded { left } else { right }
        place(bottom + left, dx: margin.left, dy: -(m - 8pt) + 0.17 * size, block(width: wide, (paper.footer)(n, total, outer, service, church)))
      }
    }
  }, {
    _kind.update(kind)
    _height.update(high)
    if side != none {
      [#metadata("side")<kit-side>]
      let inside = panel - 2 * calc.min(gap, 0.25in)
      let words = on-band({ _width.update(inside); _kind.update("side"); side; _kind.update(kind) })
      place(top + left, dx: (if on-left { 0pt } else { w - panel }) + calc.min(gap, 0.25in) - margin.left, block(width: inside, words))
      context if measure(block(width: inside, words)).height > h - 2 * m { _tell("the words of the side panel are longer than the page, and run off it. Give it fewer, or a larger `side_width`") }
    }
    _width.update(column)
    body
    context [#metadata((what: "end", n: n, kind: kind, columns: columns, high: high.pt(), page: here().page()))<kit-told>]
  })
}

#let _placed(given, columns, body) = {
  let body = if given.box { block(width: 100%, above: 1.2 * size, inset: (x: size, top: 1.4 * size, bottom: size), radius: style.radius * 1pt, fill: colors.accent-soft, { context _width.update(w => w - 2 * size); body; context _width.update(w => w + 2 * size) }) } else { body }
  if columns > 1 and given.across {
    context {
      let wide = _width.get()
      place(top, scope: "parent", float: true, clearance: 0pt, block(width: 100%, fill: colors.bg, inset: (bottom: 1.2 * size), { _width.update(wide * columns + (columns - 1) * style.column_gap * 1pt); body; _width.update(wide) }))
    }
  } else { body }
}
