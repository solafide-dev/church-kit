"""What a program can find wrong with a clip. The numbers are in kit/design/items/clip.toml.

A **fault** cannot be right, and the clip is refused for it: words that cannot be read, are cut off or lie over
each other, words that are said and are not there or not in time, somebody else's words. What a church may
want all the same, though most would not, is **told**, to the agent and to the person who says yes, and a yes
is enough: a clip with no name on it, small words, words where the apps have their buttons, a long clip. A
**note** is for the agent alone. Nothing here has a taste."""

from __future__ import annotations

import re
from pathlib import Path

from ..colours import contrast
from .clip import fold

SEEN = 0.55  # how much of a word is seen for it to be there
FAINT = 0.18  # less than this is not seen


def _tokens(text: str) -> list[str]:
    return [t for t in (fold(w) for w in re.split(r"[\s\u2013\u2014/-]+", str(text))) if t]


def _short(text: str, most: int = 50) -> str:
    return text if len(text) <= most else text[:most - 1].rstrip() + "\u2026"


def known(held: dict) -> set[str]:
    """Every word that is data: what is said, the sermon's details, who the church is."""
    church = held.get("church") or {}
    out = {t for w in held["words"] for t in _tokens(w[2])}
    for text in (held.get("title"), held.get("name"), held.get("passage"), held.get("speaker"), held.get("day"), held.get("series"), church.get("name"), church.get("location"), church.get("url"),
                 re.sub(r"^https?://(www\.)?|/+$", "", str(church.get("url") or ""))):
        out |= set(_tokens(text or ""))
    return out


def standing(seen, held: dict) -> list[str]:
    """The words a design draws that are in no data: the church's yes is to these too."""
    data, out = known(held), {}
    for moment in seen.log:
        for one in moment["said"]:
            if one["word"] is None and one["alpha"] > FAINT:
                for word in re.split(r"[\s\u2013\u2014/]+", one["text"]):
                    if any(t not in data for t in _tokens(word)):  # "2:1-10" is as good as "2:1" and "10"
                        out.setdefault(fold(word), word.strip(".,:;!?\u00b7\u201c\u201d\""))
    return list(out.values())


def _at(times: list[float]) -> str:
    return f"at {times[0]:.1f} seconds" + (f", and {len(times) - 1} time{'s' if len(times) > 2 else ''} more" if len(times) > 1 else "")


def _over(one, other) -> float:
    """How much of the smaller of two boxes is in the other."""
    wide, high = min(one[2], other[2]) - max(one[0], other[0]), min(one[3], other[3]) - max(one[1], other[1])
    if wide <= 0 or high <= 0:
        return 0.0
    return wide * high / max(1, min((one[2] - one[0]) * (one[3] - one[1]), (other[2] - other[0]) * (other[3] - other[1])))


def _crosses(line, box) -> bool:
    """Whether a line runs through the body of the letters in a box, and does not only touch its edge."""
    x0, y0, x1, y1, width, _ = line
    left, top, right, foot = box
    inset = (foot - top) * 0.16
    left, right, top, foot = left + 4, right - 4, top + inset, foot - inset
    if right <= left or foot <= top:
        return False
    low, high = 0.0, 1.0
    for p, d, a, b in ((x0, x1 - x0, left - width / 2, right + width / 2), (y0, y1 - y0, top - width / 2, foot + width / 2)):
        if abs(d) < 1e-9:
            if p < a or p > b:
                return False
        else:
            t0, t1 = sorted(((a - p) / d, (b - p) / d))
            low, high = max(low, t0), min(high, t1)
    return low < high


def timing(held: dict) -> list[str]:
    """What is wrong with the times of the words, before anything is drawn: a word that begins in a
    silence would light while nobody speaks."""
    quiet, early = held.get("quiet") or [], []
    for start, end, text in held["words"]:
        if hit := next((q for q in quiet if q[0] - 0.12 <= start < q[1] - 0.08 and end > q[1]), None):
            early.append((text, hit[1] - start))
    if not early:
        return []
    worst = max(early, key=lambda e: e[1])
    return [f"{len(early)} word{'s begin' if len(early) > 1 else ' begins'} in a silence and would light before {'they are' if len(early) > 1 else 'it is'} said, the worst \u201c{worst[0]}\u201d by {worst[1]:.1f} seconds: put the times right first"]


def check(seen, held: dict, rules: dict, approved: set | None = None) -> dict:
    """Everything a program can say of what was seen: {"faults", "tell", "notes", "standing", "lost"}. `tell` is
    by what it is about ("name", "title", "small", "buttons", "touch", "long"), so that a design a person said yes to
    with one of them is not told of again."""
    tell: dict[str, list[str]] = {}
    size, clear, faults, notes = rules["checks"], rules["clear"], [], timing(held)
    words, lost = held["words"], []
    # Is every word there and lit as it is said? ----------------------------------------------------------
    first_seen, first_lit = {}, {}
    for moment in seen.log:
        for one in moment["said"]:
            if one["word"] is None:
                continue
            if one["alpha"] >= SEEN and moment["t"] <= words[one["word"]][1] + 1.5:
                first_seen.setdefault(one["word"], moment["t"])
                if one["lit"] is not False:
                    first_lit.setdefault(one["word"], moment["t"])
    absent = [n for n in range(len(words)) if n not in first_seen]
    if absent:
        lost = [words[n][2] for n in absent]
        faults.append(f"{len(absent)} of the {len(words)} words that are said are not shown while they are said: " + ", ".join(f"\u201c{words[n][2]}\u201d ({words[n][0]:.1f} s)" for n in absent[:6]) + (" ..." if len(absent) > 6 else ""))
    late = [n for n, t in first_seen.items() if t > words[n][0] + size["late"] or first_lit.get(n, 1e9) > max(words[n][0] + size["late"], words[n][1])]
    if late:
        faults.append(f"{len(late)} word{'s come' if len(late) > 1 else ' comes'} or light{'' if len(late) > 1 else 's'} later than {'they are' if len(late) > 1 else 'it is'} said: " + ", ".join(f"\u201c{words[n][2]}\u201d ({words[n][0]:.1f} s)" for n in sorted(late)[:6]))
    early = [n for n, t in first_lit.items() if t < words[n][0] - 0.2]
    if early:
        faults.append(f"{len(early)} word{'s are' if len(early) > 1 else ' is'} lit before {'they are' if len(early) > 1 else 'it is'} said: " + ", ".join(f"\u201c{words[n][2]}\u201d ({words[n][0]:.1f} s)" for n in sorted(early)[:6]))
    # Who it is from --------------------------------------------------------------------------------------------
    step = 0.1
    for what, text, about in (("the church's name", (held.get("church") or {}).get("name"), "name"), ("the sermon's title", held.get("title"), "title"), ("the sermon's passage", held.get("passage"), ""), ("who preached it", held.get("speaker"), "")):
        if not (wanted := _tokens(text or "")):
            continue
        long = sum(step for moment in seen.log if _has(moment, wanted) and abs(moment["t"] * 10 - round(moment["t"] * 10)) < 1e-6)
        if long < size["together"]:
            (tell.setdefault(about, []) if about else notes).append(f"{what}, \u201c{_short(str(text))}\u201d, is " + ("not on it anywhere" if long <= 0 else f"on it for only {long:.1f} seconds") + (": somebody who sees only this clip cannot tell" if about else ""))
    # Where words stand ---------------------------------------------------------------------------------------------
    hidden, off, small, crossed, faint_hidden = {}, {}, {}, {}, {}
    for moment in seen.log:
        there = [s for s in moment["said"] if s["alpha"] > FAINT]
        for one in there:
            box, name = one["box"], _short(one["text"], 30)
            low, side = box[3] - 0.2 * (box[3] - box[1]) > 1920 - clear["foot"], box[2] > 1080 - clear["right"] and box[3] > clear["beside"]
            if box[0] < 0 or box[2] > 1080 or box[1] < 0 or box[3] > 1920:
                off.setdefault(name, []).append(moment["t"])
            elif box[1] < clear["top"] or low or side or box[0] < clear["edge"] or box[2] > 1080 - clear["edge"]:
                waits = one["role"] == "words" and not one["lit"] and one["word"] is not None and moment["t"] < words[one["word"]][0]
                where = "at the top" if box[1] < clear["top"] else "at the foot" if low else "at the right" if side else "at the edge"
                (faint_hidden if waits or one["alpha"] < 0.5 else hidden).setdefault((name if one["role"] != "words" else "words that are said", where), []).append(moment["t"])
            least = size["words"] if one["role"] == "words" else size["detail"]
            if one["size"] < least - 0.5:
                small.setdefault((name if one["role"] != "words" else "the words that are said", one["size"], least), []).append(moment["t"])
        for one in there:
            for line in moment["lines"]:
                if one["alpha"] > 0.4 and abs(line[2] - line[0]) + abs(line[3] - line[1]) > 60 and _crosses(line, one["box"]):
                    crossed.setdefault(name_of(one), []).append(moment["t"])
                    break
    for name, times in list(off.items())[:4]:
        faults.append(f"\u201c{name}\u201d runs out of the picture, {_at(times)}")
    for (name, where), times in list(hidden.items())[:6]:
        said = name if name == "words that are said" else f"\u201c{name}\u201d"
        tell.setdefault("buttons", []).append(f"{said} {'stand' if name == 'words that are said' else 'stands'} {where}, " + ("too near the side" if where == "at the edge" else "where the apps lay their own buttons and words") + f", {_at(times)}. Clear of them: {clear['top']} to {1920 - clear['foot']} from the top, and to {1080 - clear['right']} across below {clear['beside']}")
    for (name, where), times in list(faint_hidden.items())[:2]:
        notes.append(f"words that wait to be said are {where} for a while, where the apps lay their own things, {_at(times)}. They are clear of it when they are said")
    for (name, have, least), times in list(small.items())[:4]:
        tell.setdefault("small", []).append(f"{name if name.startswith('the words') else f'\u201c{name}\u201d'}: set in {have:.0f} pixels. Under {least} is hard to read on a phone")
    for (one, other), times in list(_lying_over(seen).items())[:4]:
        faults.append(f"\u201c{one}\u201d and \u201c{other}\u201d lie over each other, {_at(times)}")
    for name, times in [(k, v) for k, v in crossed.items() if len(v) > 2][:4]:  # and not one that only passes
        notes.append(f"a line that is drawn runs through \u201c{name}\u201d, {_at(times)}")
    for (one, other), times in list(standing_on(seen).items())[:4]:
        tell.setdefault("touch", []).append(f"\u201c{one}\u201d stands on \u201c{other}\u201d: their letters touch, {_at(times)}")
    for name, times in list(over_a_face(seen, held).items())[:4]:
        tell.setdefault("face", []).append(f"{name} over the preacher's face, {_at(times)}")
    # Can they be read against what is behind them? --------------------------------------------------------------------
    faults += unreadable(seen, held, size)
    if not held.get("video") and (stepped := [t for t, ground in zip(seen.times, seen.grounds) if _steps(ground)]):
        notes.append(f"soft dark light shows steps, {_at(stepped)}: leave stage.grain at 1, and let light come from the stage's own parts and not from a picture with a smooth gradient in it")
    if not seen.steady:
        faults.append("a moment that is drawn twice comes out different: something in the design remembers what was drawn before it, or leaves things to chance. A clip is drawn in pieces, out of their order: "
                      "work everything out from t, and give chance a fixed seed (numpy.random.default_rng(7))")
    own = standing(seen, held)
    if approved is not None and (new := [w for w in own if fold(w) not in approved]):
        faults.append("it draws words the church did not approve: " + ", ".join(f"\u201c{w}\u201d" for w in new[:8]))
    total = seen.end
    if total > 90:
        tell.setdefault("long", []).append(f"it is {total:.0f} seconds long, with its closing card. Facebook takes no Reel over 90 from a program")
    elif total > 60:
        notes.append(f"it is {total:.0f} seconds long. Some places keep to 60 for a short video")
    if seen.took > 1.5:
        notes.append(f"one moment takes {seen.took:.1f} seconds to draw on this machine, so the whole is slow. What does not change is best made once, in design()")
    return {"faults": faults, "tell": tell, "notes": list(dict.fromkeys(notes)), "standing": own, "lost": lost}


def over_a_face(seen, held: dict) -> dict:
    """The words that stand on the preacher's face, as far as it is known where that is, and when."""
    faces, out = held.get("faces") or [], {}
    if not faces:
        return out
    for moment in seen.log:
        near = min(faces, key=lambda f: abs(f[0] - moment["t"]))
        if abs(near[0] - moment["t"]) > 0.15 or moment["t"] > held["length"]:
            continue  # after the voice its last picture stays, dark, behind the closing card
        _, left, top, right, foot = near
        face = (left, top, right, foot)
        for one in moment["said"]:
            if one["alpha"] > FAINT and _over(_letters_of(one), face) > 0.02:
                out.setdefault("the words that are said lie" if one["role"] == "words" else f"\u201c{_short(one['text'], 30)}\u201d lies", []).append(moment["t"])
    return out


def of_moments(seen, held: dict, rules: dict) -> dict:
    """What can be said of single moments that somebody asked for: words over each other, and words that cannot
    be read there. Whether every word is there and in time takes the whole clip."""
    faults = [f"\u201c{one}\u201d and \u201c{other}\u201d lie over each other, {_at(times)}" for (one, other), times in list(_lying_over(seen).items())[:4]]
    tell = {"touch": [f"\u201c{one}\u201d stands on \u201c{other}\u201d: their letters touch, {_at(times)}" for (one, other), times in list(standing_on(seen).items())[:4]],
            "face": [f"{name} over the preacher's face, {_at(times)}" for name, times in list(over_a_face(seen, held).items())[:4]]}
    return {"faults": faults + unreadable(seen, held, rules["checks"]), "tell": {about: said for about, said in tell.items() if said}}


def unreadable(seen, held: dict, size: dict) -> list[str]:
    """The words that cannot be read against what is behind them, at the moments that were drawn without words."""
    words, unread = held["words"], {}
    for t, ground in zip(seen.times, seen.grounds):
        moment = min(seen.log, key=lambda m: abs(m["t"] - t), default=None)
        for one in (moment or {"said": []})["said"]:
            if one["alpha"] < 0.85 or one["lit"] is False and one["word"] is not None and t < words[one["word"]][0]:
                continue  # one that waits is meant to be faint
            least = size["contrast_large"] if one["size"] >= 72 else size["contrast"]
            if (got := _contrast(one, ground)) < least:
                key = "the words that are said" if one["role"] == "words" else f"\u201c{_short(one['text'], 30)}\u201d"
                if key not in unread or got < unread[key][0]:
                    unread[key] = (got, least, t)
    return [f"{key} cannot be read against what is behind {'them' if key.startswith('the words') else 'it'} at {t:.1f} seconds: {got:.1f} to 1, and {least} is the least" for key, (got, least, t) in list(unread.items())[:6]]


def _pairs(seen):
    """Two texts of two parts that are both seen at a moment."""
    for moment in seen.log:
        there = [s for s in moment["said"] if s["alpha"] > 0.25]
        for a, one in enumerate(there):
            for other in there[a + 1:]:
                if one["by"] != other["by"]:
                    yield moment["t"], one, other


def _lying_over(seen) -> dict:
    over: dict = {}
    for t, one, other in _pairs(seen):
        if _over(_letters_of(one), _letters_of(other)) > 0.06:
            over.setdefault((_short(one["text"], 24), _short(other["text"], 24)), []).append(t)
    return over


NEAR = 3  # pixels between two letters that are taken to touch


def standing_on(seen) -> dict:
    """The texts whose letters touch though their boxes hardly meet: the foot of a large line on a small one
    beneath it. It is looked at letter by letter, since a large line without a g or a y has room there."""
    out, known = {}, {}
    for t, one, other in _pairs(seen):
        a, b = one["box"], other["box"]
        if min(a[2], b[2]) + NEAR <= max(a[0], b[0]) or min(a[3], b[3]) + NEAR <= max(a[1], b[1]) or _over(_letters_of(one), _letters_of(other)) > 0.06:
            continue
        key = (one["text"], one["size"], one["font"], other["text"], other["size"], other["font"], b[0] - a[0], b[1] - a[1])
        if key not in known:
            known[key] = _touch(one, other)
        if known[key]:
            upper, lower = (one, other) if a[1] <= b[1] else (other, one)
            out.setdefault((_short(upper["text"], 24), _short(lower["text"], 24)), []).append(t)
    return out


def _ink(one: dict, corner: tuple, size: tuple, wider: int = 0):
    """The letters of a text as a mask on a piece of the picture; None where they are set apart and not known."""
    from PIL import Image, ImageDraw, ImageFilter, ImageFont

    a, b, c, _ = one["box"]
    face = ImageFont.truetype(one["font"], one["size"])
    ink = face.getbbox(one["text"], anchor="ls")
    if abs((ink[2] - ink[0]) - (c - a)) >= 8:
        return None
    held = Image.new("L", size)
    ImageDraw.Draw(held).text((a - corner[0] - ink[0], b - corner[1] - ink[1]), one["text"], font=face, fill=255, anchor="ls")
    return held.filter(ImageFilter.MaxFilter(2 * wider + 1)) if wider else held


def _touch(one: dict, other: dict) -> bool:
    import numpy as np

    a, b = one["box"], other["box"]
    left, top, right, foot = max(a[0], b[0]) - 8, max(a[1], b[1]) - 8, min(a[2], b[2]) + 8, min(a[3], b[3]) + 8
    first, second = (_ink(text, (left, top), (max(1, right - left), max(1, foot - top)), wider) for text, wider in ((one, NEAR), (other, 0)))
    return first is not None and second is not None and int(((np.asarray(first) > 128) & (np.asarray(second) > 128)).sum()) > 12


def name_of(one: dict) -> str:
    return _short(one["text"], 30)


def _letters_of(one: dict) -> tuple:
    """The box of a text, a little inside its ink: tails that only reach into the next row are no overlap."""
    a, b, c, d = one["box"]
    return (a + 2, b + 0.12 * (d - b), c - 2, d - 0.2 * (d - b))


def _has(moment: dict, wanted: list[str]) -> bool:
    """Whether all the words of a name are on one moment, in what stands there and is not said."""
    there = [t for s in moment["said"] if s["word"] is None and s["alpha"] >= SEEN for t in _tokens(s["text"])]
    return all(w in there for w in wanted)


def _contrast(one: dict, ground) -> float:
    """How well a text can be read on what is behind it: round its own letters, where it is worst for a tenth of them."""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter, ImageFont

    a, b, c, d = one["box"]
    left, top, right, foot = max(0, a - 6), max(0, b - 6), min(1080, c + 6), min(1920, d + 6)
    if right - left < 4 or foot - top < 4:
        return 21.0
    letters = Image.new("L", (right - left, foot - top))
    face = ImageFont.truetype(one["font"], one["size"])
    ink = face.getbbox(one["text"], anchor="ls")
    if abs((ink[2] - ink[0]) - (c - a)) < 8:
        ImageDraw.Draw(letters).text((a - left - ink[0], b - top - ink[1]), one["text"], font=face, fill=255, anchor="ls")
        near = np.asarray(letters.filter(ImageFilter.MaxFilter(9))) > 100
    else:  # letters that are set apart: all of their row
        near = np.ones((foot - top, right - left), bool)
    held = np.asarray(ground.crop((left, top, right, foot)), np.float32)
    held = np.asarray(Image.fromarray(held.astype(np.uint8)).filter(ImageFilter.BoxBlur(2)), np.float32)[near] / 255  # a grain is not what is behind a letter
    if not len(held):
        return 21.0
    light = np.where(held <= 0.03928, held / 12.92, ((held + 0.055) / 1.055) ** 2.4) @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    from ..colours import luminance

    own = luminance(tuple(one["colour"]))
    alpha = one["alpha"]
    own = own * alpha + float(np.median(light)) * (1 - alpha)
    ratio = (np.maximum(light, own) + 0.05) / (np.minimum(light, own) + 0.05)
    return float(np.percentile(ratio, 10))


def _steps(ground) -> bool:
    """Whether soft dark light goes down in steps: many places side by side that have no grain at all,
    each a shade from the next. One plain colour has none, and neither has light with a grain in it."""
    import numpy as np

    held = np.asarray(ground.convert("RGB"), np.int16)
    tiles = held[:1920 // 24 * 24, :1080 // 24 * 24].reshape(80, 24, 45, 24, 3)
    middle = tiles.mean(axis=(1, 3))
    calm = ((tiles.max(axis=(1, 3)) - tiles.min(axis=(1, 3))) <= 1).all(axis=2) & (middle.max(axis=2) < 110)
    many = 0
    for axis, both in ((0, calm[1:] & calm[:-1]), (1, calm[:, 1:] & calm[:, :-1])):
        apart = np.abs(np.diff(middle, axis=axis)).max(axis=2)
        many += int((both & (apart > 0.02) & (apart < 1.7)).sum())
    return many > 400


def of_file(path: Path, length: float, sound: bool) -> list[str]:
    """What a finished clip is, against what it should be."""
    from .. import media

    made, out = media.probe(Path(path)), []
    if (made.get("width"), made.get("height")) != (1080, 1920):
        raise media.MediaError(f"the clip came out {made.get('width')} by {made.get('height')}, and it is 1080 by 1920.")
    if abs(made["duration"] - length) > 0.25:
        raise media.MediaError(f"the clip came out {made['duration']:.1f} seconds long, and it is {length:.1f}.")
    if made["duration"] < 3:
        out.append(f"it is {made['duration']:.1f} seconds long, and 3 is the least that is taken")
    return out
