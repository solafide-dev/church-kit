// cover.typ, version 1
#import "/kit.typ": *

// The church, the service and its day.
#let draw(service, settings, church) = {
  let whole = settings.size == "page"
  let big = if whole { "cover-" } else { "" }
  let words = {
    if settings.logo { picture(church.logo, height: size * style.logo_height * if whole { 1.55 } else { 1 }) }
    say(big + "wordmark", church.name)
    say(big + "name", service.name)
    ornament()
    say(big + "date", service.day)
    say("date", above: 0pt, service.times)
    say("date", above: 0pt, (service.place, service.season).filter(v => v != "").join(" · "))
    say("theme", service.theme)
    if settings.picture_place == "under" { picture(settings.picture, width: if whole { 90% } else { 70% }) }
    if settings.text != "" { v(0.6 * size); prose-or-line(settings.text) }
    scan(settings.qr)
  }
  if not whole {
    words
    v(0.8 * size)
  } else if settings.picture == "" or settings.picture_place == "under" {
    v(style.cover_down * 1fr)
    words
    v((1 - style.cover_down) * 1fr)
  } else {
    // Over the page, past its margins: `page-wide` puts it there.
    let across = settings.picture_place == "across"
    page-wide(block(width: 100%, height: 100%, fill: colors.bg)) // in place of the design's frame
    page-wide(height: if across { 100% } else { 52% }, image(settings.picture, width: 100%, height: 100%, fit: "cover"))
    if across {
      v(1fr)
      block(width: 100%, fill: colors.band, inset: 1.4 * size, radius: style.radius * 1pt, on-band(words))
    } else {
      v(0.52 * page-height - page-margin + 2 * size)
      words
    }
  }
}
