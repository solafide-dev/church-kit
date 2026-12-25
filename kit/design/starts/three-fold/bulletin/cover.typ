// cover.typ, version 1
#import "/kit.typ": *

#let cross(high, paint) = box(width: high * 0.66, height: high, {
  place(center + top, rect(width: high * 0.13, height: high, fill: paint))
  place(center + top, dy: high * 0.27, rect(width: high * 0.66, height: high * 0.13, fill: paint))
})

// The whole panel in the parish's colour, with a cross and an arch.
#let draw(service, settings, church) = {
  page-wide(block(width: 100%, height: 100%, fill: colors.band, inset: 0.3in, {
    let (w, h) = (page-width - 0.6in, page-height - 0.6in)
    place(top + left, curve(
      stroke: 1pt + colors.band-text,
      curve.move((0pt, h)), curve.line((0pt, w * 0.5)), curve.cubic((0pt, w * 0.2), (w * 0.2, 0pt), (w / 2, 0pt)), curve.cubic((w * 0.8, 0pt), (w, w * 0.2), (w, w * 0.5)), curve.line((w, h)), curve.close(),
    ))
  }))
  on-band(align(center, {
    v(1.1in)
    cross(0.95in, colors.band-text)
    v(0.5in)
    text(size: 0.95 * size, tracking: 0.16em, upper(church.name))
    block(above: 0.35in, text(size: 2.5 * size, service.name))
    block(above: 0.3in, text(style: "italic", service.season))
    v(1fr)
    service.day
    linebreak()
    service.times
    v(0.55in)
  }))
}
