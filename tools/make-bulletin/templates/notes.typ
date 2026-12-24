// notes.typ, version 1
#import "/kit.typ": *

// Room to write.
#let draw(service, settings, church) = {
  headline(settings.title)
  if settings.sermon {
    for sermon in service.sermons {
      say("subheading", sticky: true, sermon.title)
      say("standing", sticky: true, above: 0pt, run("soft", (sermon.passage, sermon.led_by).filter(v => v != "").join(" · ")))
    }
  }
  writing-lines(count: settings.lines)
}
