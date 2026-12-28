"""The question at a pause as one text, ready to be sent: the same by every way, so that whoever is asked
sees all that goes out in one message, and nobody has to put it together twice. Whoever gets it reads it on a
phone and knows nothing of the kit. So it reads as one short note, and says only what is true: who writes, what it
is about with the words that go out, then the one question, then what a yes does, where and when, and how to answer.
Beside it, the files to attach. A question that asks for no yes is a note of its own (`open_question`).

No address is in it, no path, no command, no name of a step, and nothing that is for the agent to do. What was
noted for the agent along the way is put in a person's words (`_PLAIN`) or left out, and the agent is shown what was."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from . import contracts, days, flows, progress, records, who_may
from .settings import settings
from .text import clock

SHOWN = (".mp4", ".mov", ".jpg", ".jpeg", ".png", ".webp", ".pdf", ".pptx")  # what somebody can look at
MAIL = 20_000_000  # bytes: about the most that goes with an email
ABOUT = {"title": "the title", "passage": "the passage", "speaker": "the preacher's name", "sermon_bounds": "where the sermon starts and ends", "picture": "the picture", "summary": "the summary",
         "wording": "the words of each post", "video": "the video", "bulletin": "the bulletin", "presentation": "the slides"}  # what a later question is about, as somebody would say it
CALLED = {"video": "the video", "cover": "the cover picture", "picture": "the picture", "bulletin": "the bulletin", "presentation": "the slides"}


@dataclass
class Question:
    subject: str
    text: str
    files: list[tuple[str, Path]] = field(default_factory=list)  # what each is, and where
    away: list[str] = field(default_factory=list)  # what should be attached and is not on this machine
    own: str = ""  # the pause as the church wrote it, where that is worded to the agent and the kit asks in its own words
    left_out: list[str] = field(default_factory=list)  # what is for the agent and is not in the text


def _day(value: str) -> str:
    """A day as an American church writes it: Monday, December 28; with its hour, Monday, December 28, from 6:00 PM."""
    try:
        day, hour = days.parts(value)
    except ValueError:
        return value
    year = f", {day.year}" if day.year != days.now().year else ""
    if not hour:
        return f"{day:%A, %B} {day.day}{year}"
    h, m = (int(n) for n in hour.split(":"))
    return f"{day:%A, %B} {day.day}{year}, from " + ("noon" if (h, m) == (12, 0) else f"{h % 12 or 12}:{m:02} {'AM' if h < 12 else 'PM'}")


def _kind(record: dict) -> str:
    return contracts.types()[records.kind_of(record)].title.lower()


def _list(names: list[str], last: str = "and") -> str:
    return names[0] if len(names) == 1 else f"{', '.join(names[:-1])} {last} {names[-1]}"


def _called(place: str) -> str:
    """A place as people call it: YouTube, and not youtube."""
    from . import providers

    if place.endswith("-story"):
        return f"{_called(place.removesuffix('-story'))} Stories"
    found = providers.every().get(place)
    return found.title if found else place.replace("-", " ")


# Whether the church's own words are for the person ------------------------------------------------------

_TO_THE_AGENT = re.compile(
    r"`|\buv run\b|(?-i:\bchurchkit\b)|\bthe (?:church's )?agent\b|\bthe owner\b|\bwhoever\b|\breminder\b|\bsilence is\b|\bno reply\b|\bpass(?:es)? (?:this|it)\b"
    r"|^\s*(?:the (?:person|pastor|preacher|elders?|church|admin|office)|some(?:one|body)|an? \w+)\b[^.?]*\b(?:says?|said|approves?|has|have|looks?|watch(?:es|ed)?|checks?)\b", re.I)


def to_the_agent(pause: str) -> bool:
    """Whether a pause tells the agent what somebody does there, and does not speak to that somebody."""
    return bool(_TO_THE_AGENT.search(pause))


# What was noted along the way, in a person's words ---------------------------------------------------------


def _heard(m: re.Match) -> str:
    where, heard, page, has = m.groups()
    shows = "The clip follows the transcript" if has == page else "The clip shows what it sounded like" if has == heard else f"The clip shows {has}"
    return f"Please listen {'right ' + where if where.startswith('after') else 'to the very beginning'}. It sounded like {heard.replace('nothing', 'nothing was said')}, but the transcript has {'nothing there' if page == 'nothing' else page}. {shows}."


def _ends(m: re.Match) -> str:
    """An end of the sermon: the words that stay and the words that go."""
    line = re.sub(r" \(\d+(?:\.\d+)? s\)", "", m[0])
    line = re.sub(r"(\"),? (?:from|until) [\d:]+(?=\.)", r"\1", line)
    for old, new in (("the sermon starts at", "The sermon will start at"), ("it ends at", "The sermon will end at"), ("First words kept:", "Its first words:"), ("Last words kept:", "Its last words:"),
                     ("Last words left out before them:", "Cut off just before that:"), ("First words left out after them:", "Cut off just after that:"),
                     ("It falls inside a sentence, and which of its words are kept is not known, only guessed.", "That's in the middle of a sentence, so please listen there.")):
        line = line.replace(old, new)
    return re.sub(r"([.?!]\")\.", r"\1", line)


# What the kit's tools note at a pause -> the same for the person, or "" where it is the agent's alone. A record may hold the
# words of an older version, so they are put right here and not only where they are written.
_PLAIN: tuple[tuple[str, object], ...] = (
    (r"(?:the sermon starts|it ends) at \d.*", _ends),
    (r"(\S.*?) takes its own label for what AI made only once .*The words of the post say that it is made by AI\.?", ""),
    (r"(\S.*?) takes its own label for what AI made only once .*", r"This was made with AI, and the words for \1 don't say so yet."),
    (r"these words on (.+?) are in none of the week's data, so the yes is to them too: (.+)", r"Please check these words on \1, since they aren't from the sermon's own details: \2."),
    (r"(?:option (\d+): |every option: )?this card was handed in as a finished picture\..*", lambda m: f"Please read every word on {f'card {m[1]}' if m[1] else 'the card'}. No program has checked them."),
    (r"the church chooses from (\d+) cards each week, and (\d+) w\w+ made", lambda m: f"You usually get {m[1]} cards to choose from. This time there {'is only one' if m[2] == '1' else f'are {m[2]}'}."),
    (r"(\d+) cards were made to choose from\..*", r"There are \1 cards to choose from. Tell me which one you want."),
    (r".+\.png has this week's card beside .+", ""),
    (r"he runs straight on after this clip's last word, \"(.+?)\", with no breath between\..*", r"The preacher keeps going right after the last word, “\1”, so please listen to how it ends."),
    (r"(after \".*?\"|at the beginning), (nothing|\".*?\") was heard, the transcript has (nothing|\".*?\"), and the clip has (nothing|\".*?\")\. Listen there\.?", _heard),
    (r"listen to this place in the clip: (.+)", r"Please listen to this part: \1"),
    (r"(.+?) (?:is|was) not put out at (\S+) unless that is said: ask\..*", lambda m: f"It won't go to {_called(m[2])} unless you ask for that. Should it?"),
    (r"this is the kit's plain version of (.+?), and not the church's own design.*", r"This is a plain version of \1, not your church's own design."),
    (r"the kit's plain version of (.+?) has a fault this week: (.+)", r"There's a problem with \1 this week: \2"),
    (r"this could be misheard by somebody who did not hear the sermon: (.+)", r"Someone who didn't hear the sermon might misunderstand this: \1"),
    (r"whoever chose this piece looked for what could be misheard in it, and found nothing", "I looked for anything a stranger might misunderstand, and found nothing."),
    (r"the sermon it is from, \S+, has not had its own yes yet.*", ""),  # what a yes does says so
    (r"the recording says at ([\d:]+), (\u201c.*?\u201d), and the sermon's record does not say whether it is made by AI.*", r"The recording says at \1: \2 Was its voice made with AI? If so, the posts need to say that."),
    (r"the sermon's transcript was corrected in this clip since it was begun\. It has now: (.+)", r"The words of this clip were corrected after it was started. They are now: \1"),
    (r"of the picture: (.+)", r"About the picture: \1"),
    (r"the kit could not look for the preacher in this video.*", "Please watch to the end and check that the preacher stays in the picture, and is large enough to see on a phone."),
    (r"the preacher's face leaves the frame, or is cut through by its edge, at (.+?) of the clip\..*", r"The preacher's face goes partly out of the picture at \1. Please look there."),
    (r"the kit did not find the preacher in the picture at (.+?) of the clip.*", r"Please check that the preacher is in the picture at \1."),
    (r"the preacher is small in this video:.*", "The preacher looks small in this video. Please check that it's good enough on a phone."),
    (r"the picture is made [\d.]+ times larger to fill a phone, so it is soft", "The picture had to be enlarged a lot, so it looks a little blurry."),
    (r"(.+?): set in \d+ pixels\. Under \d+ is hard to read on a phone", r"This may be too small to read on a phone: \1."),
    (r"(\S+) still has it as it was: .*", lambda m: f"It's already on {_called(m[1])} the way it was before. That post doesn't change by itself."),
    (r"[\w-]+ (?:is as it was: |was done before ChurchKit ).*", ""),
    (r"the words for \S+ are a person's, and .*", ""),
    (r"It was passed before, and .*", "You may have seen this before. Something has changed since then, so I'm asking again."),
    (r"The (.+?) changed since the question was put, so .*", r"The \1 changed since I last asked, so please answer for what's here now."),
    (r"The cards to choose from are not the ones the question was put with.*", "The cards to choose from have changed since I last asked."),
)
_CHOICE = re.compile(r"\d+ cards were made to choose from|the church chooses from|\.png has this week's card beside|this card was handed in as a finished picture")  # of the card, and settled with it
_BUTTONS = re.compile(r"(?:option \d+: |every option: )?(.+?) stands? at .+?, (?:where the apps lay their own buttons and words|too near the side), .*")
_QUOTED = re.compile(r"\"[^\"]*\"|\u201c[^\u201d]*\u201d")
_NO_SPEECH = re.compile(r"^\S*$|\buv run\b|(?-i:\bchurchkit\b)|(?:^|\s)(?:/|~/|[A-Za-z]:[\\/])[\w.-]+[\\/]")  # in quotes, and still a name, a command or a path
_ORDERS = re.compile(r"\buv run\b|(?-i:\bchurchkit\b)|`|\(docs/|\bkit (?:set|go|do|next)\b|(?:^|[\s(\"'])(?:/|~/|[A-Za-z]:[\\/]+|work/|data/|config/|design/)[\w.~-]")  # a command, a guide or a path


def _plain(line: str) -> str:
    """One thing that was noted, for the person; "" where nothing of it is theirs."""
    line = line.strip()
    for pattern, new in _PLAIN:
        if found := re.fullmatch(pattern, line, re.S):
            line = new(found) if callable(new) else found.expand(new)
            break
    # What somebody said stays as it was said, whatever is in it: it is set aside while the rest is looked through.
    said: list[str] = []

    def aside(m: re.Match) -> str:
        if _NO_SPEECH.search(m[0][1:-1]):
            return m[0]
        said.append(m[0])
        return f"\x01{len(said) - 1}" + ("\x03" if m[0][-2] in ".?!" else "\x02")

    line = _QUOTED.sub(aside, line)
    line = " ".join(part for part in re.split(r"(?<=[.?!\x03]) ", line) if not _ORDERS.search(part)).strip()
    line = line.replace("the kit", "the program I use")
    line = re.sub(r"\x01(\d+)[\x02\x03]", lambda m: said[int(m[1])], line)
    return line and line[0].upper() + line[1:] + ("" if line[-1] in ".?!\u201d\"" else ".")


def _to_know(said: list[str], day: str) -> tuple[list[str], list[str]]:
    """What the person should know, in their words; and what of it was the agent's alone."""
    out, mine, covered = [], [], []
    for line in filter(None, (one.strip().removeprefix("tell them as you ask: ") for one in said)):
        if day and line.startswith(day):
            continue  # what a yes does says it
        if found := _BUTTONS.fullmatch(line):
            covered.append("the words being said" if found[1] == "words that are said" else found[1])
            continue
        if plain := _plain(line):
            out.append(plain)
        else:
            mine.append(line)
    if covered:
        out.append(f"On a phone, the app's own buttons may cover part of this: {_list(list(dict.fromkeys(covered)))}.")
    return list(dict.fromkeys(out)), mine


# Where it goes, and what an answer does -------------------------------------------------------------------


def _after(flow, step, now: dict) -> list:
    """The steps that wait for this pause and are still to be done, in order."""
    return [s for s in flows.order(flow) if step.id in flows.ancestors(flow, s.id) and now[s.id]["state"] not in ("done", "skipped")]


def _of_a_card(flow, step) -> bool:
    return any((tool := flows.tool_of(flow.steps[a])) and tool.item == "card" for a in flows.ancestors(flow, step.id))


def _card_is_settled(flow, step, now: dict) -> bool:
    """Whether the card had a yes of its own at another pause: it is then only shown, and nobody chooses again."""
    return any(s.is_yes and s.id != step.id and now[s.id]["state"] == "done" and _of_a_card(flow, s) for s in flow.steps.values())


def _open(flow, step, now: dict, before) -> list:
    """The other pauses that `before` still waits for, wherever they stand: behind this one, or beside it."""
    wanted = {a for s in before for a in flows.ancestors(flow, s.id)}
    return [s for s in flows.order(flow) if s.is_pause and s.id != step.id and s.id in wanted and now[s.id]["state"] not in ("done", "skipped")]


def _parted(flow, step, now: dict) -> tuple[list, list]:
    """The posts that wait for this pause, in two parts: those that go out by a yes here, and those that
    another person's yes is still to come for."""
    posts = [s for s in _after(flow, step, now) if flows.is_posting(s)]
    waits = [s for s in posts if any(p.is_yes for p in _open(flow, step, now, [s]))]
    return [s for s in posts if s not in waits], waits


def _places(steps) -> list[str]:
    return list(dict.fromkeys(days.place_of(s) for s in steps))


def _words(record: dict, places: list[str]) -> list[str]:
    """What is written for each place that it goes to, whole; once where it is the same."""
    alike: dict[tuple, list[str]] = {}
    for place, held in progress.words(record).items():
        if not places or place in places:
            alike.setdefault((str(held.get("title") or "").strip(), str(held.get("words") or "").strip()), []).append(place)
    return [f"Here's the post for {_list([_called(n) for n in names])}:\n\n" + "\n\n".join(filter(None, given)) for given, names in alike.items() if any(given)]


def _whose(rule: who_may.Rule) -> str:
    """Whose yes it takes, as somebody would say it: "an elder or an admin"."""
    def one(kind: str, name: str) -> str:
        if kind == "person":
            from . import people

            return next((p.name for p in people.every() if p.id == name and p.name), name)
        if kind == "role":
            return "the preacher" if who_may.fold(name) in ("preacher", "speaker") else f"whoever is on {name} that day"
        return f"every {name}" if rule.yes == "all" else f"{'an' if name[:1].lower() in 'aeiou' else 'a'} {name}"

    slots = [_list([one(*n) for n in slot], "or") for slot in rule.who]
    if rule.yes == "each":
        return f"each of these: {_list(slots)}"
    said = _list(slots, "and" if rule.yes == "all" else "or")
    return f"{rule.yes} people, each of them {said}" if isinstance(rule.yes, int) and rule.yes > 1 else said


def _follows(flow, step, record: dict, rule, now: dict, places: list[str], alone: bool = False) -> str:
    """What a yes lets happen, and what a no does. Only what is true: where another pause is still open before
    anything goes out, that it is. `alone`: nobody but the one who is asked has a say in it, the owner included."""
    from . import clips

    after = _after(flow, step, now)
    going, waiting = _parted(flow, step, now)
    page = records.is_sermon(record) and not record.get("public") and step.id in flows._holds_back(flow)
    site = "the church's website"
    beside = [flow.steps[p] for p in flows._holds_back(flow) if p != step.id and now[p]["state"] not in ("done", "skipped")] if page else []
    page_waits = any(s.is_yes for s in beside)
    some = bool(going or page and not page_waits)  # something goes out by a yes here
    if some:
        places = _places(going)
    held = [p for p in _places(waiting) if p not in places] if some else []
    held = [*map(_called, held), *([site] if some and page_waits else [])]
    page = page and not (some and page_waits)
    before = {s.id for s in _open(flow, step, now, going if some else waiting)} | ({s.id for s in beside} if page else set())
    later = [s for s in flows.order(flow) if s.id in before]
    several = rule is not None and (not isinstance(rule.yes, int) or rule.yes > 1)
    yes = "Once everyone who's needed has said yes" if several else "If you say yes"
    if (places or page) and (people := [s for s in later if s.is_yes]):
        seen, about = flows.shown(flow, step, record), []
        for s in people:  # about what is new there; one that stands beside this and has nothing new, about what it shows
            its = [p for p in flows.shown(flow, s, record) if p in ABOUT and p not in ("title", "passage", "speaker")]
            its = [p for p in its if p not in seen] or ([] if step.id in flows.ancestors(flow, s.id) else its)
            about += ["the card" if p == "picture" and _of_a_card(flow, s) else ABOUT[p] for p in its]
        about = sorted(dict.fromkeys(about), key=lambda a: [*ABOUT.values()].index("the picture" if a == "the card" else a))
        many = "one more question" if len(people) == 1 else f"{len(people)} more questions"
        return f"A yes here doesn't post anything yet. There will be {many} before anything goes out{f', about {_list(about)}' if about else ''}."
    if not places and not page:
        if flow.action:
            return f"{yes}, " + ("I'll do it." if flows.agreed.table().then.get(flow.action) == "do" else f"I'll get it ready and check {'with you ' if alone else ''}once more before I do it.")
        return f"{yes}, I'll go on with the work." if after else f"{yes}, that settles it."
    out, day = [], record.get(days.PIECE)
    checks = "I'll check one more thing myself. Then " if later else ""
    where = "on " + _list([*(_called(p) for p in places), *([site] if page else [])])
    if places and day and days.stands(record) == "over":
        out.append(f"It was meant to go out on {_day(day).partition(', from ')[0]}, and that day has passed. If you say yes, please also give me a new day. It then goes out {where}.")
    elif places and day:
        out.append(f"{yes}, {checks}it goes out on {_list([_called(p) for p in places])} on {_day(day)}." + (f" Its page can go on {site} before that." if page else ""))
    else:
        out.append(f"{yes}, {checks}it goes out {where} as soon as it's ready.")
    if clips.is_clip(record) and places and days.sermon_first(flow, record):
        out.append("It still waits until the whole sermon has been approved.")
    if held:
        what = _list(held)
        out.append(f"{what[0].upper()}{what[1:]} {'waits' if len(held) == 1 else 'wait'} for another question.")
    return " ".join(out)


# The question itself ---------------------------------------------------------------------------------------


_IF_NOT = re.compile(r"\s*\bIf (?:something|anything) (?:isn['\u2019]t|is not) right, what should (?:be different|I change|we change)\?")


def _asks(flow, step, record: dict, now: dict, places: list[str]) -> tuple[str, str]:
    """What is asked, and the same in a few words for a subject. In the church's words where they speak to the
    person, and otherwise in the kit's own."""
    from . import clips

    kind, shown = _kind(record) if not records.is_run(record) else "", flows.shown(flow, step, record)
    more = not _parted(flow, step, now)[0]
    again = any(flow.steps[a].is_yes for a in flows.ancestors(flow, step.id))
    if flow.action:
        own = short = "Can I go ahead with this?"
    elif places and not more:
        own = short = f"Can this {kind} go out like this?"
    elif "picture" in shown and "wording" not in shown and records.is_sermon(record):
        what = "card" if _of_a_card(flow, step) else "picture"
        own, short = f"Is this the {what} you want for this sermon?", f"Is this the right {what}?"
    else:
        own = short = f"Is this {kind} right?" if kind else "Is this right?"
    if clips.is_clip(record) and "video" in {*shown, *(p for p in ("video",) if records._file(record, p))} and not again:
        own += " Please watch it to the end with the sound on before you answer."
    pause = " ".join(step.pause.split())
    if flow.action or to_the_agent(pause):
        return own, short
    if "?" in (rest := _IF_NOT.sub("", pause).strip()):
        return rest, short  # what to do where it is not right is said after the question, once
    if "?" in pause:
        return pause, short
    return f"{own} Please check this: {pause}", short


def _rebased(path: str, record: dict) -> Path:
    """A file that a note names by its path on the machine that made it, as it would be on this one."""
    there, folder = Path(path), records.work_folder(record)
    if there.is_file():
        return there
    _, found, rest = path.replace("\\", "/").partition(f"/{folder.name}/")
    return folder / rest if found else there


def _files(flow, step, record: dict, said: list[str], card: str = "") -> tuple[list[tuple[str, Path]], list[str]]:
    """What the pause shows that can be looked at, and what of it is on another machine."""
    from . import clips

    known = contracts.pieces()
    looked = [p for p in dict.fromkeys((*flows.shown(flow, step, record), "picture", *(("video", "cover") if clips.is_clip(record) else ()))) if p in known]  # a clip that was made already came with its own
    away = records.elsewhere(record)
    out, gone = [], []
    for piece in looked:
        if piece in ("recording", "sound", "heard") or known[piece].kept not in ("work", "file", "record"):
            continue
        path = records.file_of(record, piece) if isinstance(records._file(record, piece) if known[piece].kept == "work" else record.get(piece), dict) else None
        if path is not None and path.suffix.lower() in SHOWN:
            out.append((CALLED.get(piece, f"the {known[piece].title.lower()}"), path))
        elif piece in away and Path(away[piece]).suffix.lower() in SHOWN:
            gone.append(f"{CALLED.get(piece, known[piece].title.lower())}: {away[piece]}")
    named = []
    if card:
        out = [(card if title == CALLED["picture"] else title, path) for title, path in out]
    for line in said:
        if found := re.search(r"cards were made to choose from\..*?(?:others are|other is) (.+?\.png)\. When", line):
            named += [(f"card {n}", path) for n, path in enumerate(found[1].split(", "), 2)]
        if found := re.fullmatch(r"(?:tell them as you ask: )?(.+?\.png) has this week's card beside .+", line.strip()):
            named.append(("this week's card next to the last few", found[1]))
    for title, path in named:
        here = _rebased(path, record)
        if here.is_file():
            out.append((title, here))
        else:
            gone.append(f"{title}: {here.name}")
    return out, gone


def _subject(asked: str, record: dict | None = None) -> str:
    """For an email, with the words in front that the church finds these emails by."""
    from . import providers

    email = providers.every().get("email")
    first = str(providers.settings_for(email).get("subject") or "").strip() if email else ""
    return f"{f'{first}: ' if first else ''}{asked}" + (f" \u201c{records.called(record)}\u201d" if record else "")


def _thing(record: dict, what: str) -> str:
    """One thing as somebody would name it in a sentence: the sermon "Saved by Grace" on Ephesians 2:8, by Pastor Tom, for Sunday, January 3."""
    given = lambda key: str(record[key]).strip() if record.get(key) and isinstance(record[key], str) else ""
    title, name = given("title"), given("name")
    out = f"the {what}" + (f" \u201c{title or name}\u201d" if title or name else "") + (f" ({name})" if title and name and name != title else "")
    out += f" on {given('passage')}" if given("passage") else ""
    out += f", by {given('speaker')}" if given("speaker") else ""
    if day := given("date"):
        past = day[:10] < days.now().date().isoformat()
        out += f"{',' if title or name or given('passage') or given('speaker') else ''} {'from' if past else 'for'} {_day(day)}"
    return out


def _hello() -> str:
    return f"Hi! This is the AI agent that helps {settings()['church']['name']}."


def first_hello(name: str, titles: list[str]) -> str:
    """The first message to somebody who was written down: short, and all it wants is an answer."""
    from .plainly import _an, listed

    first = name.split()[0]
    down = f" I have you down as {listed(_an(t) for t in titles)}. If that's wrong, tell me." if titles else ""
    return "\n\n".join([f"Hi {name if first.endswith('.') or len(first) < 2 else first}! This is the AI agent that helps {settings()['church']['name']}. I may write to you here when the church has a question for you.{down}",
                        "Please write back a word or two, so I know this reaches you."])


def open_question(text: str) -> str:
    """A question that asks what somebody thinks or knows, and for no yes: nothing waits for it, and nothing goes out by it."""
    return "\n\n".join([_hello() + " I have a question for you.", text.strip(),
                        "Just reply in your own words. This is only a question. Nothing gets posted because of your answer, and I won't take it as a yes to anything."])


def question(flow, step, record: dict, rule: who_may.Rule | None, more: list[str] = (), finds: bool = False, instead: bool = False, alone: bool = False) -> Question:
    """The whole question. `more` is what else is to be said with it: the agent's own sentence, and what the steps
    before the pause said a person should know. `finds`: it goes to somebody who is sent to find the answer out, and
    whose yes does not count. `instead`: to somebody who may answer in place of those who were to be asked first. `alone`: nobody else
    can answer it or settle it, so that nothing happens until this one person has answered."""
    from . import clips

    now = flows.state(flow, record)
    after = _after(flow, step, now)
    places = _places(s for s in after if flows.is_posting(s))
    sermon = clips.sermon_of(record) if clips.is_clip(record) else None
    asked, short = _asks(flow, step, record, now, places)
    # What is written for later stays out of a question that is not about it, such as one about the card alone.
    # Where a part goes out by this yes, that part's words are here.
    going, waiting = _parted(flow, step, now)
    shown, all_of_it = flows.shown(flow, step, record), bool(going) or not waiting
    settled = [line for line in more if _CHOICE.search(line)] if _card_is_settled(flow, step, now) else []
    more = [line for line in more if line not in settled]
    choice = any("cards were made to choose from" in line for line in more)
    if not choice:  # an "option 1" that is the only one
        more = [re.sub(r"option \d+: (?=this card)", "", line) for line in more]
    know, mine = _to_know(more, days.line(record))
    mine += [line.strip().removeprefix("tell them as you ask: ") for line in settled]
    files, away = _files(flow, step, record, more, "card 1" if choice else "the card" if _of_a_card(flow, step) else "")

    # What it is.
    hello, about = _hello(), flows.about(record)
    if finds:
        hello += " I'm missing an answer, and I'm hoping you can find it out for me."
    if flow.action:
        parts = [f"{hello} {"It's about this" if finds else "I'd like your okay on something"}: {flow.action.rstrip('.')}. Here's the plan:", about]
    elif records.is_run(record):
        parts = [f"{hello} I'm writing about \u201c{records.called(record)}\u201d.", *([about] if about else [])]
    else:
        parts = [f"{hello} I'm writing about {_thing(record, _kind(record))}" + (f", from {_thing(sermon, 'sermon')}" if sermon else "") + "."]
        if said := (record.get("stretch") or {}).get("said"):
            parts.append(f"Here's what's said in it: \u201c{said}\u201d")
        if (summary := record.get("summary")) and isinstance(summary, str) and ("summary" in shown or all_of_it):
            parts.append(f"Here's the summary: {summary}")
    if files:
        parts.append(f"I've attached {_list([title for title, _ in files])}.")
    if "wording" in shown or all_of_it:
        named = _places(going) if going and "wording" not in shown else places
        if posts := _words(record, named):  # and an end to them, so that nobody takes what comes next for a part of it
            written = progress.words(record)
            without = [_called(p) for p in named if not any(str((written.get(p) or {}).get(k) or "").strip() for k in ("title", "words"))]
            parts += [*posts, f"That's all that's written. {_list(without)} {'has' if len(without) == 1 else 'have'} no words of {'its' if len(without) == 1 else 'their'} own." if without
                      else "That's the whole post." if len(posts) == 1 else "Those are all the posts."]
    if know:
        parts.append("Good to know:\n" + "\n".join(f"- {line}" for line in know))

    # The one question.
    if finds:
        parts += [f"Here's what I'm asking {_whose(rule)}: {asked}",
                  f"You don't need to approve this yourself, and I can't count a yes from you. Could you ask {_whose(rule)}, and tell me what they say, in their own words? Until I have their answer, this waits."]
    else:
        why = f"Before I go ahead, I need a yes. I haven't been able to get an answer from {_whose(rule)}, so I'm asking you. " if rule and instead else f"Before I go ahead, I need a yes from {_whose(rule)}, so I'm asking you. " if rule else ""
        parts.append(why + asked)

        # What a yes does.
        follows = _follows(flow, step, record, rule, now, places, alone)
        again = "before it goes out" if "goes out " in follows else "before it goes further"
        if flow.action:
            change = "If you'd like it another way, tell me how, and I'll show you the new version first."
            end = "I won't do anything until I hear from you." if alone else "I won't do anything without a yes."  # another's yes may be enough, or be needed too
        else:
            change = f"I'll show you anything I change {again}." if re.search(r"\b(?:not right|different|change)\b", asked) else f"If something isn't right, tell me what to change, and I'll show you again {again}."
            end = "Nothing goes out without a yes." if places else "Until I have an answer, this waits."
        parts += [f"{follows} {change}", f"Just reply in your own words. {end}"]
    return Question(_subject("Can you find this out for me?" if finds else short, record), "\n\n".join(parts), files, away, step.pause.strip() if not flow.action and to_the_agent(step.pause) else "", mine)


def _size(path: Path) -> str:
    size = path.stat().st_size
    return f"{size / 1e6:.1f} MB" if size >= 1e5 else f"{max(1, round(size / 1e3))} KB"


def told(it: Question, whom: str = "") -> list[str]:
    """The question as the agent is handed it."""
    out = [f"## The question, ready to send{f', for {whom}' if whom else ''}", "", "Send this as it stands, the whole of it, by every way: whoever is asked then sees all that goes out in one message. Read it first. What is wrong in it is put right where it is from "
           "(a title, the words of a post), and not in the message.", "", f"Subject, for an email: {it.subject}", "", "~~~text", it.text, "~~~"]
    if it.files or it.away:
        out += ["", "**Attach,** and not as links:", ""]
        out += [f"- {title}: `{path}` ({_size(path)})" + (", which is more than most mailboxes take: send a smaller copy there, or this by another way" if path.stat().st_size > MAIL else "") for title, path in it.files]
        out += [f"- {line}, which is on the machine that made it and not here. Ask from that machine, or bring the file here first: without it they cannot say yes to it" for line in it.away]
    if it.own:
        out += ["", "**This pause is worded to you, and not to whoever is asked,** so the kit asks in its own words. Look that this asks what the pause is for. Then have the church word `pause` in the flow as a question to that person, "
                "and put what is for you in the step's `note` (docs/people.md, \"Asking, and what came back\"). It says now:", "", f"> {' '.join(it.own.split())}"]
    if it.left_out:
        out += ["", "**For you, and not in the text:**", "", *(f"- {line}" for line in it.left_out)]
    return out


def for_the_agent(step) -> list[str]:
    """The note of a pause: what the church wrote there for the agent. It is shown wherever the agent comes to the pause, and never sent."""
    return [f"for you, and not to be sent: {re.sub(r'^for the agent: *', '', ' '.join(step.note.split()), flags=re.I)}"] if step.note.strip() else []
