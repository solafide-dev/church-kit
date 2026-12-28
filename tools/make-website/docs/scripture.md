# Scripture on the site

Your website finds the Scripture references in every sermon and makes them useful:

- **On a sermon's page,** people can read the sermon's main passage in full. They can also click any
  reference in the summary or the transcript and read it
  without leaving the page.
- **When the preacher reads Scripture aloud,** the transcript highlights it.
- **The Scripture index** lists every book of the Bible, the sermons preached from it,
  and every time a passage from it is mentioned. Each link opens the sermon at that
  moment.

The website finds the references each time it's built. If ChurchKit gets better at finding them, your old sermons improve too.

## The Bible that is shown

```toml
# config/make-website.toml
[bible]
display = "bsb"                          # tools/make-website/bible/bsb.json
display_name = "Berean Standard Bible"
display_abbreviation = "BSB"
display_url = "https://berean.bible"
display_license = "public domain"
match = ["bsb", "kjv", "asv"]            # compared with the transcript to spot Scripture read aloud
```

- `display` is the translation people see on the website. You can choose `bsb` (Berean Standard
  Bible), `kjv` (King James Version) or `asv` (American Standard Version). All three are in the public domain.
- `match` lists the translations ChurchKit uses to recognize Scripture that's
  read aloud. People never see these. If your preacher uses a
  different translation that's worded like one of them, ChurchKit can usually still tell. Keep all three to catch the most.

## A link to the translation your church reads

If your church uses a translation that can't be copied to a website, you can link to it instead:

```toml
# config/make-website.toml
[bible.link]
label = "ESV"
url = "https://www.esv.org/{ref}/"       # {ref} becomes the reference, like "John+3:16"
note = "Due to licensing from Crossway, the ESV can't be shown here."
```

Each passage then has a link to that translation, with your note next to it. Leave `url`
empty if you don't want a link.

## Another Bible

You can only show another translation if your church has the right to publish it. Don't add a
copyrighted translation without the publisher's permission, and never add the ESV. Its
terms don't allow it. ChurchKit doesn't store, show or process copyrighted
translations.

If you have the right to publish one, save it as
`tools/make-website/bible/<name>.json`, in the same format as the three that are
there, and put its name in `display`.
