// serving.typ, version 1
#import "/kit.typ": *

// Who serves that day.
#let draw(service, settings, church) = if service.serving.len() > 0 {
  headline(settings.title)
  for task in service.serving { item(task.role, detail: task.names.join(", ")) }
}
