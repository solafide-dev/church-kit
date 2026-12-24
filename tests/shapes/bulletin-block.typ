#import "/kit.typ": *

// Every name kit.typ offers a church's own block, used the way 0.8 describes it.
#let draw(service, settings, church) = {
  headline("All")
  section("A section", detail: "its detail")
  direction("All stand")
  say("standing", [In a look, with #run("soft", "another") inside], sticky: true, above: size)
  say("standing", whole: true, "Kept whole")
  ornament()
  item("Name", detail: "What it is", note: "(stand)", beside: "said of it", whole: true, sticky: true, direction("Under it"))
  for line in service.lines { item(line.label, detail: line.detail, spoken(line.words), spoken(line.after), sung(line.parts), small(line.credits)) }
  spoken(((who: "All", all: true, text: "Amen.", verse: "", direction: ""),)).join()
  sung(((name: "Verse 1", lines: ("One", "Two"), again: false), (name: "Verse 1", lines: (), again: true))).join()
  small("Small print")
  prose("**Bold** and *italic*\n\n# Heading\n- item")
  prose-or-line("One line")
  picture(settings.code, width: 30%, height: 2 * size, align: center)
  scan(settings.code, words: "Scan", width: 4 * size)
  shown((kind: "text", paragraphs: ("P",)))
  shown((kind: "list", items: ("I",)))
  shown((kind: "links", links: ((url: "https://example.org", label: "L"),)))
  shown((kind: "rows", rows: ((label: "R", detail: "D", words: "W"),)))
  together([Together])
  block(fill: colors.band, width: 100%, on-band[On a band])
  page-wide(height: 2%, block(fill: colors.accent-soft, width: 100%, height: 100%))
  [#style.leading #page-width #page-height #page-margin #church.name #records("sermon").len()]
  writing-lines(count: 2)
  [The end]
}
