// page.typ, version 1
#import "/kit.typ": *

// What is behind the words of every page. `kind` is "cover", "page", "back" or "blank".
#let background(kind, service, church) = if kind == "cover" {
  let inset(by, weight) = place(top + left, dx: by, dy: by, rect(width: 100% - 2 * by, height: 100% - 2 * by, stroke: weight + colors.line))
  if style.cover_frame == "double" { inset(26pt, 1.1pt); inset(30pt, 0.4pt) }
  if style.cover_frame == "single" { inset(26pt, 0.8pt) }
  // Inside what an office printer can reach.
  if style.cover_frame == "band" { place(top + left, dx: 18pt, dy: 18pt, rect(width: 7pt, height: 100% - 36pt, fill: colors.line, stroke: none)) }
}

// What stands at the foot of a page: its number. `outer` is the side away from the fold.
#let footer(number, total, outer, service, church) = if style.page_number != "none" {
  align(if style.page_number == "middle" { center } else { outer }, run("number", str(number)))
}
