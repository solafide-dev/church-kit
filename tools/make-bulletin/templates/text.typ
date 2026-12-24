// text.typ, version 1
#import "/kit.typ": *

// Words that stay the same from week to week: a welcome, giving, contacts.
#let draw(service, settings, church) = {
  headline(settings.title)
  prose(settings.text)
  picture(settings.picture, width: settings.picture_width * 100%)
  scan(settings.qr, words: settings.qr_words)
}
