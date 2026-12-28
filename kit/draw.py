"""The picture of a flow, or of where one sermon stands in it, for a phone: `uv run kit map`.

It is laid out from the flow's own file, from the top down. What a person does stands out in green;
what the agent does is white; a no leads back, in orange; and another flow that begins from this one
stands at the bottom. For a sermon, what is done is ticked and pale, and what waits for a person stands out. The words are `kit/plainly.py`'s.
"""

from __future__ import annotations

import itertools
from dataclasses import dataclass, replace
from functools import lru_cache

from PIL import Image, ImageColor, ImageDraw, ImageFont

from . import KIT
from .plainly import Box

WIDTH, EDGE = 1080, 36  # a phone's screen in its own pixels; and the margin
BACK = 40  # more margin, where a no leads back along the side
TWICE = 2  # lines are drawn larger and brought down, so that they are smooth
GAP, ROW, LANE, LEAST = 24, 72, 46, 270  # between boxes; between rows; for an arrow that passes a row by; the narrowest box
ABREAST = 3
GREEN, ORANGE, INK, FAINT, LINE, SOFT, PAPER = "#217a55", "#b9622b", "#16191d", "#5a6068", "#73787e", "#cdd1d5", "#ffffff"
RED, BLUE = "#b3261e", "#1f5fa8"
FILLS = {"you": (GREEN, GREEN, "#ffffff", "#e2f2ea"), "agent": (PAPER, SOFT, INK, FAINT), "next": (PAPER, FAINT, INK, FAINT),
         "goes": ("#fdf1f0", RED, RED, RED), "comes": ("#eef5fd", BLUE, BLUE, BLUE), 
         "done": ("#eef1f3", "#d9dde1", "#59626b", "#59626b"), "now": (PAPER, INK, INK, INK), "waits": (GREEN, GREEN, "#ffffff", "#e2f2ea"),
         "apart": ("#f7f8f9", "#e2e5e8", "#6d757e", "#6d757e"), "later": (PAPER, SOFT, FAINT, FAINT), "to come": ("#f3faf6", "#8fbda8", GREEN, FAINT), "stopped": ("#fdf1f0", RED, RED, RED)}
THICK = {"goes": 4, "comes": 4, "now": 5, "stopped": 4}


@lru_cache(maxsize=None)
def font(size: int, bold: bool = False):
    try:
        return ImageFont.truetype(str(KIT / "tools" / "make-bulletin" / "fonts" / f"Figtree-{'Bold' if bold else 'Regular'}.ttf"), size)
    except OSError:
        return ImageFont.load_default(size)


def wrap(text: str, face, width: float) -> list[str]:
    if "\n" in text:
        return [line for part in text.split("\n") for line in wrap(part, face, width)]
    lines, current = [], ""
    for word in text.split():
        while face.getlength(word) > width and len(word) > 4:  # one long word is cut where it must be
            cut = next(n for n in range(len(word) - 1, 0, -1) if face.getlength(word[:n] + "-") <= width or n == 1)
            lines += [current] if current else []
            lines.append(word[:cut] + "-")
            current, word = "", word[cut:]
        trial = f"{current} {word}".strip()
        if current and face.getlength(trial) > width:
            lines.append(current)
            current = word
        else:
            current = trial
    return lines + ([current] if current else [])


class Sheet:
    """A page that is written from the top down, and is as long as what is on it."""

    def __init__(self, height: int = 2000):
        self.image = Image.new("RGB", (WIDTH * TWICE, height * TWICE), PAPER)
        self.pen = ImageDraw.Draw(self.image)
        self.y = EDGE

    def reach(self, y: float) -> None:
        """Make sure that there is paper down to here."""
        if (y + EDGE) * TWICE > self.image.height:
            longer = Image.new("RGB", (WIDTH * TWICE, int((y + EDGE) * TWICE * 1.5)), PAPER)
            longer.paste(self.image, (0, 0))
            self.image, self.pen = longer, ImageDraw.Draw(longer)

    def box(self, at, look: str, round_: bool = False, dashed: bool = False, fill: str = "", edge: str = "", thick: float = 2) -> None:
        self.reach(at[3])
        a, b, c, d = (v * TWICE for v in at)
        inside, rim, *_ = FILLS[look]
        radius = min(d - b, 120 * TWICE) / 2 if round_ else 18 * TWICE
        self.pen.rounded_rectangle([a, b, c, d], radius, fill=fill or inside, outline=None if dashed else edge or rim, width=int(thick * TWICE))
        if dashed:
            x0, y0, x1, y1 = at
            middle = (x0 + x1) / 2
            self.line([(middle, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0), (middle, y0)], edge or rim, dashed=True, soft=20)

    def line(self, points, colour: str = LINE, dashed: bool = False, thick: float = 3, soft: float = 16) -> None:
        """A line through points, its corners rounded."""
        self.reach(max(y for _, y in points))
        path = [points[0]]
        for a, b, c in zip(points, points[1:], points[2:]):
            one, two = abs(b[0] - a[0]) + abs(b[1] - a[1]), abs(c[0] - b[0]) + abs(c[1] - b[1])
            r = min(soft, one / 2, two / 2)
            if r <= 0 or not one or not two:
                path.append(b)
                continue
            start = (b[0] + (a[0] - b[0]) * r / one, b[1] + (a[1] - b[1]) * r / one)
            stop = (b[0] + (c[0] - b[0]) * r / two, b[1] + (c[1] - b[1]) * r / two)
            path += [((1 - t) ** 2 * start[0] + 2 * t * (1 - t) * b[0] + t * t * stop[0], (1 - t) ** 2 * start[1] + 2 * t * (1 - t) * b[1] + t * t * stop[1]) for t in (n / 8 for n in range(9))]
        path.append(points[-1])
        scaled = [(x * TWICE, y * TWICE) for x, y in path]
        if not dashed:
            self.pen.line(scaled, fill=colour, width=int(thick * TWICE), joint="curve")
            return
        on, left = True, 11 * TWICE
        for (x0, y0), (x1, y1) in zip(scaled, scaled[1:]):
            long = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
            done = 0.0
            while done < long:
                piece = min(left, long - done)
                if on:
                    f = lambda t: (x0 + (x1 - x0) * t / long, y0 + (y1 - y0) * t / long)
                    self.pen.line([f(done), f(done + piece)], fill=colour, width=int(thick * TWICE))
                done, left = done + piece, left - piece
                if left <= 0:
                    on, left = not on, 11 * TWICE

    def head(self, x: float, y: float, way: str = "down", colour: str = LINE) -> None:
        s, l = 10, 18
        ends = {"down": [(x - s, y - l), (x + s, y - l), (x, y)], "right": [(x - l, y - s), (x - l, y + s), (x, y)], "left": [(x + l, y - s), (x + l, y + s), (x, y)]}[way]
        self.pen.polygon([(a * TWICE, b * TWICE) for a, b in ends], fill=colour)

    def tick(self, x: float, y: float, colour: str = GREEN) -> None:
        self.pen.line([(a * TWICE, b * TWICE) for a, b in ((x - 13, y), (x - 4, y + 10), (x + 14, y - 12))], fill=colour, width=5 * TWICE, joint="curve")

    def words(self, x: float, y: float, text: str, size: int, colour: str = INK, bold: bool = False, anchor: str = "la", struck: bool = False) -> None:
        self.reach(y + 2 * size)
        face = font(size * TWICE, bold)
        self.pen.text((x * TWICE, y * TWICE), text, font=face, fill=colour, anchor=anchor)
        if struck:
            a, b, c, d = self.pen.textbbox((x * TWICE, y * TWICE), text, font=face, anchor=anchor)
            self.pen.line([(a, (b + d) / 2), (c, (b + d) / 2)], fill=colour, width=3 * TWICE)

    def para(self, text: str, size: int, colour: str = INK, bold: bool = False, x: float = EDGE, width: float = WIDTH - 2 * EDGE, lead: float = 1.32) -> None:
        for line in wrap(text, font(size, bold), width):
            self.words(x, self.y, line, size, colour, bold)
            self.y += size * lead

    def done(self) -> Image.Image:
        """The page, cut off below what was written, at its own size."""
        self.reach(self.y)
        tall = int(self.y + EDGE)
        return self.image.crop((0, 0, WIDTH * TWICE, tall * TWICE)).resize((WIDTH, tall), Image.LANCZOS)


# Laying it out --------------------------------------------------------------------------


def rows(boxes: list[Box]) -> tuple[list[list[str]], list[tuple[str, str]]]:
    """The boxes in rows, each below every one it comes after, and the arrows between rows. An arrow
    that passes a row by has a place in that row: a name with a "|" in it."""
    at: dict[str, int] = {}
    held: list[int] = []
    for box in boxes:
        row = max((at[p] + 1 for p in box.after), default=0)
        while row < len(held) and held[row] >= ABREAST:
            row += 1
        held += [0] * (row + 1 - len(held))
        held[row] += 1
        at[box.id] = row
    table = [[b for b in at if at[b] == n] for n in range(len(held))]
    arrows = []
    for box in boxes:
        for parent in box.after:
            last = parent
            for row in range(at[parent] + 1, at[box.id]):
                lane = f"{parent}|{row}"  # arrows from one box share the way down
                if lane not in table[row]:
                    table[row].append(lane)
                    arrows.append((last, lane))
                last = lane
            arrows.append((last, box.id))
    up = {n: [a for a, b in arrows if b == n] for row in table for n in row}
    down = {n: [b for a, b in arrows if a == n] for row in table for n in row}

    def crossings() -> int:
        place = {n: i for row in table for i, n in enumerate(row)}
        level = {n: r for r, row in enumerate(table) for n in row}
        count = 0
        for i, (a, b) in enumerate(arrows):
            count += sum(1 for c, d in arrows[i + 1:] if level[a] == level[c] and (place[a] - place[c]) * (place[b] - place[d]) < 0)
        return count

    def settle(row: int, other: int, near: dict[str, list[str]]) -> None:
        place = {name: (n + 0.5) / len(table[other]) for n, name in enumerate(table[other])}
        now = {name: (n + 0.5) / len(table[row]) for n, name in enumerate(table[row])}
        table[row].sort(key=lambda name: sum(place[o] for o in near[name]) / len(near[name]) if near[name] else now[name])

    best, least = [list(r) for r in table], crossings()
    for _ in range(6):
        for way in (range(1, len(table)), range(len(table) - 2, -1, -1)):
            for row in way:
                settle(row, row - 1 if way.step == 1 else row + 1, up if way.step == 1 else down)
            if (now := crossings()) < least:
                best, least = [list(r) for r in table], now
    return best, arrows


@dataclass
class Laid:
    spans: dict[str, tuple[float, float]]  # a box: from where to where across; an arrow that passes by: the same place twice
    table: list[list[str]]
    arrows: list[tuple[str, str]]


def lay(boxes: list[Box], left: float, right: float) -> Laid:
    table, arrows = rows(boxes)
    up = {n: [a for a, b in arrows if b == n] for row in table for n in row}
    spans: dict[str, tuple[float, float]] = {}
    for row in table:
        lanes = [i for i, n in enumerate(row) if "|" in n]
        want = {}
        for i in lanes:
            a, b = spans[up[row[i]][0]]
            before = [j for j in range(i) if "|" not in row[j]]
            want[i] = a if a == b else (a + 60 if not before else b - 60)
        def need(boxes_: int) -> float:  # the room that boxes between two arrows take
            return boxes_ * LEAST + (boxes_ - 1) * GAP + LANE if boxes_ else LANE
        low, count = left - LANE / 2, 0
        for i, n in enumerate(row):  # not too far left for what stands before it
            if "|" in n:
                want[i] = max(want[i], low + (need(count) if count or low > left else LANE / 2 + 10))
                low, count = want[i], 0
            else:
                count += 1
        high, count = right + LANE / 2, 0
        for i in range(len(row) - 1, -1, -1):
            if i in want:
                want[i] = min(want[i], high - (need(count) if count or high < right else LANE / 2 + 10))
                high, count = want[i], 0
            else:
                count += 1
        start, waiting = left, []
        def fill(stop: float) -> None:
            wide = (stop - start - GAP * (len(waiting) - 1)) / max(1, len(waiting))
            for k, n in enumerate(waiting):
                spans[n] = (start + k * (wide + GAP), start + k * (wide + GAP) + wide)
        for i, n in enumerate(row):
            if i in want:
                fill(want[i] - LANE / 2)
                spans[n] = (want[i], want[i])
                start, waiting = want[i] + LANE / 2, []
            else:
                waiting.append(n)
        fill(right)
    # A box alone in its row is no wider than what stands above and below it asks for.
    near = {n: [b for a, b in arrows if a == n] + up[n] for row in table for n in row}
    for row in table:
        if len(row) == 1 and near[row[0]] and "|" not in row[0]:
            others = [spans[o] for o in near[row[0]]]
            a, b = min(max(s[0], sum(s) / 2 - 130) for s in others), max(min(s[1], sum(s) / 2 + 130) for s in others)
            middle, half = (a + b) / 2, max((b - a) / 2, 300)
            middle = min(max(middle, left + half), right - half) if half * 2 < right - left else (left + right) / 2
            spans[row[0]] = (max(left, middle - half), min(right, middle + half))
    return Laid(spans, table, arrows)


NEAR = (24, 16, 9)  # how far two upright lines keep from each other: what is looked for first, and at last the least that can be told apart


def route(laid: Laid) -> tuple[dict[tuple[str, str], tuple[float, float]], dict[tuple[str, str], int], set[tuple[str, str]]]:
    """For each arrow, where it leaves and where it arrives; for one that turns on its way, at which level between the rows
    it does; and those for which no way was found that is all their own.

    Arrows from one box may share their way. Those from two may cross, and never run on top of each other."""
    spans = laid.spans
    turns: dict[tuple[str, str], tuple[float, float]] = {}
    levels: dict[tuple[str, str], int] = {}
    shared: set[tuple[str, str]] = set()
    for row in laid.table:
        mine = [(a, b) for a, b in laid.arrows if a in row]
        best = None
        sources = list(dict.fromkeys(a for a, _ in mine))
        for near, order in ((near, order) for near in NEAR for order in _orders(sources)):
            found = _through(mine, spans, {a: n for n, a in enumerate(order)}, len(order), near)
            if best is None or found[0] < best[0]:
                best = found
            if not best[1]:
                break
        if best:
            _, lost, ways, level = best
            turns.update(ways)
            levels.update({e: level[e[0]] for e in mine if ways[e][0] != ways[e][1]})
            shared |= lost
    return turns, levels, shared


def _orders(sources: list[str]):
    """The orders in which the arrows of a gap may turn: as they stand, the other way round, and then others."""
    yield sources
    yield sources[::-1]
    for n, order in enumerate(itertools.permutations(sources)):
        if n >= 200:
            return
        yield list(order)


def _through(mine, spans, level: dict[str, int], many: int, near: int):
    """One gap between two rows, with the order of its turns given: (how bad, the arrows that share a stretch, the ways, the levels)."""
    laid: list[tuple[str, float, float, float]] = []  # an upright stretch: whose, where, from and to which level
    ways, lost, cost = {}, set(), 0.0

    def ends(name):
        a, b = spans[name]
        return (a, a) if a == b else (a + 40, b - 40)

    def stretches(source, x0, x1):
        at = level[source] + 1
        return [(source, x0, 0, many + 1)] if x0 == x1 else [(source, x0, 0, at), (source, x1, at, many + 1)]

    def free(new):
        return not any(s != o and abs(x - y) < near and a <= d and c <= b for s, x, a, b in new for o, y, c, d in laid)

    def places(low, high, first):
        return [first] if low == high else sorted({min(max(first + side * n * 24, low), high) for n in range(int((high - low) / 24) + 2) for side in (1, -1)}, key=lambda x: abs(x - first))

    fixed = lambda e: (spans[e[0]][0] == spans[e[0]][1]) + (spans[e[1]][0] == spans[e[1]][1])
    for a, b in sorted(mine, key=lambda e: -fixed(e)):
        (p0, p1), (q0, q1) = ends(a), ends(b)
        low, high = max(p0, q0), min(p1, q1)
        straight = [(x, x) for x in places(low, high, min(max((q0 + q1) / 2 if q1 - q0 <= p1 - p0 else (p0 + p1) / 2, low), high))] if low <= high else []
        out = p1 if p1 < q0 else p0 if q1 < p0 else (p0 + p1) / 2
        into = min((q0 + q1) / 2, q0 + 60) if p1 < q0 else max((q0 + q1) / 2, q1 - 60) if q1 < p0 else (q0 + q1) / 2
        leaves = places(p0, p1, out)
        if taken := [ways[e][0] for e in ways if e[0] == a and ways[e][0] != ways[e][1]]:  # it leaves where another of its own does
            leaves = [*dict.fromkeys(taken), *leaves]
        bent = [(x, y) for x, y in sorted(itertools.product(leaves[:14], places(q0, q1, into)[:14]), key=lambda way: leaves.index(way[0]) * 2 + abs(way[1] - into) / 24) if abs(x - y) > 20]
        way = next((w for w in (*straight, *bent) if free(stretches(a, *w))), None)
        if way is None:
            way = (straight or bent or [(out, into)])[0]
            lost.add((a, b))
            cost += 100
        cost += 1 if way[0] != way[1] else 0
        ways[a, b] = way
        laid += stretches(a, *way)
    return cost, lost, ways, level


def _size(titles: list[tuple[str, float]]) -> int:
    """How large the names in one row are: all the same, and smaller where that keeps one on its line."""
    return next((s for s in (38, 36, 34, 32) if all(len(wrap(t, font(s, True), w - 36)) < 2 for t, w in titles)), 34)


def _texts(box: Box, wide: float, size: int) -> tuple[list[str], list[str], int]:
    return wrap(box.title, font(size, True), wide - 36), wrap(box.under, font(30), wide - 36) if box.under else [], size


@dataclass
class Plan:
    """Where everything stands, before a line is drawn."""
    known: dict[str, Box]
    laid: Laid
    top: dict[str, float]
    bottom: dict[str, float]
    written: dict[str, tuple[list[str], list[str], int]]
    paths: dict[tuple[str, str], list[tuple[float, float]]]  # each arrow from row to row, turn by turn
    shared: set[tuple[str, str]]
    sides: dict[str, str]  # a yes -> the side along which its no leads back


def plan(boxes: list[Box], y: float = 0, badges: dict[str, str] | None = None) -> Plan:
    known = {b.id: b for b in boxes}
    for name, word in (badges or {}).items():  # said in the box itself, where no arrow comes
        known[name] = replace(known[name], under=word)
    margin = EDGE + (BACK if any(b.back in known for b in boxes) else 0)
    laid = lay(boxes, margin, WIDTH - margin)
    spans, table = laid.spans, laid.table
    sides: dict[str, str] = {}
    row_of = {name: n for n, names in enumerate(table) for name in names}
    for box in boxes:
        if box.back in known:
            side = _side(box, table, spans)
            if side and any(sides.get(o.id) == side and row_of[o.back] <= row_of[box.id] and row_of[box.back] <= row_of[o.id] for o in boxes if o.id != box.id):
                side = ""  # another no leads back there
            sides[box.id] = side
            if not side:  # there is no room for a line back: it is said in words
                known[box.id] = replace(known[box.id], under=f"{known[box.id].under}\nNo: fixed, asked again".strip())
    turns, levels, shared = route(laid)
    top, bottom, written, paths = {}, {}, {}, {}
    gaps = []
    for row in table:
        here = [b for b in row if "|" not in b]
        size = _size([(known[b].title, spans[b][1] - spans[b][0]) for b in here])
        texts = {b: _texts(known[b], spans[b][1] - spans[b][0], size) for b in here}
        written.update(texts)
        tall = max((len(t) * s * 1.24 + len(u) * 37 for t, u, s in texts.values()), default=0) + 40
        for name in row:
            top[name], bottom[name] = y, y + tall
        many = len({a for a, b in levels if a in row})
        room = ROW + max(0, many - 1) * 18 + (14 if any(known[b].back in row for b, side in sides.items() if side) else 0)
        used = sorted({levels[e] for e in levels if e[0] in row})
        gaps.append((y + tall, used))
        y += tall + room
    for n, row in enumerate(table):
        start, used = gaps[n]
        for a, b in laid.arrows:
            if a in row:
                (x0, x1), stop = turns[a, b], top[b]
                paths[a, b] = [(x0, bottom[a]), (x1, stop)] if x0 == x1 else [(x0, bottom[a]), (x0, level := start + 22 + 18 * used.index(levels[a, b])), (x1, level), (x1, stop)]
    return Plan(known, laid, top, bottom, written, paths, shared, sides)


def draw(sheet: Sheet, boxes: list[Box], looks: dict[str, str] | None = None, badges: dict[str, str] | None = None) -> None:
    """The boxes with their arrows, from where the page stands."""
    looks = looks or {}
    it = plan(boxes, sheet.y, badges)
    known, spans, top, bottom = it.known, it.laid.spans, it.top, it.bottom
    for (a, b), path in it.paths.items():
        colour = RED if "goes" in (looks.get(a), looks.get(b)) else BLUE if "comes" in (looks.get(a), looks.get(b)) else LINE
        last = b in known
        if last:
            path = [*path[:-1], (path[-1][0], path[-1][1] - 15)]
        # Where there was no room for a way of its own, it is dotted, so that the two can be told apart.
        sheet.line(path, colour, dashed=last and known[b].look == "next" or (a, b) in it.shared)
        if last:
            sheet.head(path[-1][0], top[b] - 3, colour=colour)
        elif bottom[b] > top[b]:
            sheet.line([(path[-1][0], top[b]), (path[-1][0], bottom[b])], colour)
    for name, side in it.sides.items():
        if side:
            _way_back(sheet, known[name], side, spans, top, bottom, [path[-1][0] for (_, b), path in it.paths.items() if b == name])
    for name, box in known.items():
        a, b = spans[name]
        kind = looks.get(name, box.look)
        sheet.box((a, top[name], b, bottom[name]), kind, round_=box.look == "you", dashed=kind == "next", thick=THICK.get(kind, 2))
        title, under, size = it.written[name]
        _, _, ink, faint = FILLS[kind]
        tall = len(title) * size * 1.24 + len(under) * 37
        at = (top[name] + bottom[name] - tall) / 2
        for line in title:
            sheet.words((a + b) / 2, at + size * 0.62, line, size, ink, True, "mm", struck=kind == "goes")
            at += size * 1.24
        for line in under:
            ticked = kind == "done" and line is under[-1]  # the check mark stands before the word, where nothing else is
            sheet.words((a + b) / 2 + (20 if ticked else 0), at + 18, line, 30, faint, anchor="mm")
            if ticked:
                sheet.tick((a + b) / 2 - font(30).getlength(line) / 2 - 8, at + 18)
            at += 37
    sheet.y = max(bottom.values())


def _side(box: Box, table, spans) -> str:
    """The side along which a no can lead back to what is done over, with nothing in between; "" when there is none."""
    row = {name: n for n, names in enumerate(table) for name in names}
    between = table[row[box.back]:row[box.id] + 1]
    ends = {box.back, box.id}
    if between[0][-1] in ends and between[-1][-1] in ends and all(spans[names[-1]][1] < WIDTH - EDGE - 10 for names in between):
        return "right"
    if between[0][0] in ends and between[-1][0] in ends and all(spans[names[0]][0] > EDGE + 10 for names in between):
        return "left"
    return ""


def _way_back(sheet: Sheet, box: Box, side: str, spans, top, bottom, comes: list[float]) -> None:
    """After a no: a dashed line up the side to what is done over."""
    one, two = spans[box.id], spans[box.back]
    mid, high = (top[box.id] + bottom[box.id]) / 2, (top[box.back] + bottom[box.back]) / 2
    right = side == "right"
    out = 1 if right else -1
    near = max(one[1], two[1]) if right else min(one[0], two[0])
    x, end = near + out * (BACK - 8), two[1] if right else two[0]
    sheet.line([(one[1] if right else one[0], mid), (x, mid), (x, high), (end + out * 14, high)], ORANGE, dashed=True)
    sheet.head(end + out * 2, high, "left" if right else "right", ORANGE)
    at, anchor = x - out * 14, "rs" if right else "ls"
    nearest = max(comes) if right else min(comes)  # the arrow that the words must not touch
    lines = ["No: fixed, asked again"] if font(27).getlength("No: fixed, asked again") < abs(nearest - at) - 24 else ["No: fixed,", "asked again"]
    for n, line in enumerate(lines):
        sheet.words(at, top[box.id] - (28 if len(lines) == 1 else 42 - 30 * n), line, 27, ORANGE, anchor=anchor)


def fewer(image: Image.Image) -> Image.Image:
    """The picture in few colors, which makes a small file; every color that means something stays what it is, however little of it there is."""
    ours = dict.fromkeys((GREEN, ORANGE, INK, FAINT, LINE, SOFT, PAPER, RED, BLUE, *(c for look in FILLS.values() for c in look)))
    fixed = [v for c in ours for v in ImageColor.getrgb(c)]
    found = image.quantize(200).getpalette()
    near = lambda one: any(sum(abs(x - y) for x, y in zip(one, fixed[n:n + 3])) < 24 for n in range(0, len(fixed), 3))
    rest = [v for n in range(0, len(found), 3) if not near(found[n:n + 3]) for v in found[n:n + 3]]  # a color beside one of ours would be taken for it
    palette = Image.new("P", (1, 1))
    palette.putpalette([*fixed, *rest][:768])
    return image.quantize(palette=palette, dither=Image.Dither.NONE)


def legend(sheet: Sheet, whose: str, stands: bool = False) -> None:
    """What the boxes mean. `whose`: who does the green ones, "You" or "People"."""
    x = EDGE
    marks = (("done", "Done"), ("now", "The agent's turn"), ("waits", "Waiting for a person")) if stands else (("you", whose), ("agent", "The agent"))
    for look, word in marks:
        sheet.box((x, sheet.y, x + 52, sheet.y + 30), look, round_=look in ("you", "waits"), thick=THICK.get(look, 2))
        if look == "done":
            sheet.tick(x + 26, sheet.y + 15)
        sheet.words(x + 64, sheet.y + 15, word, 28, FAINT, anchor="lm")
        x += 64 + font(28).getlength(word) + 40
    sheet.y += 30


def of_flow(title: str, boxes: list[Box], whose: str = "You", looks: dict[str, str] | None = None, under: list[str] | None = None) -> Image.Image:
    """A flow; or, with `looks`, where one sermon stands in it. `under`: lines below the title."""
    sheet = Sheet()
    sheet.para(title, 48, bold=True)
    for line in under or []:
        sheet.y += 4
        sheet.para(line, 31, FAINT)
    sheet.y += 14
    legend(sheet, whose, stands=looks is not None)
    sheet.y += 44
    draw(sheet, boxes, looks)
    return sheet.done()
