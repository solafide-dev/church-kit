"""The picture of a flow, or of where one sermon stands in it, for a phone: `uv run kit map`.

It is laid out from the flow's own file, from the top down. What a person does stands out in green;
what the agent does is white; a no leads back, in orange; and another flow that begins from this one
stands at the bottom. For a sermon, what is done is ticked and pale, and what waits for a person stands out. The words are `kit/plainly.py`'s.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from functools import lru_cache

from PIL import Image, ImageDraw, ImageFont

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
         "later": (PAPER, SOFT, FAINT, FAINT), "to come": ("#f3faf6", "#8fbda8", GREEN, FAINT), "stopped": ("#fdf1f0", RED, RED, RED)}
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
    """A page that is written from the top down."""

    def __init__(self, height: int):
        self.image = Image.new("RGB", (WIDTH * TWICE, height * TWICE), PAPER)
        self.pen = ImageDraw.Draw(self.image)
        self.y = EDGE

    def box(self, at, look: str, round_: bool = False, dashed: bool = False, fill: str = "", edge: str = "", thick: float = 2) -> None:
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
        tall = min(int(self.y + EDGE), self.image.height // TWICE)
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


def _size(titles: list[tuple[str, float]]) -> int:
    """How large the names in one row are: all the same, and smaller where that keeps one on its line."""
    return next((s for s in (38, 36, 34, 32) if all(len(wrap(t, font(s, True), w - 36)) < 2 for t, w in titles)), 34)


def _texts(box: Box, wide: float, size: int) -> tuple[list[str], list[str], int]:
    return wrap(box.title, font(size, True), wide - 36), wrap(box.under, font(30), wide - 36) if box.under else [], size


def draw(sheet: Sheet, boxes: list[Box], looks: dict[str, str] | None = None, badges: dict[str, str] | None = None) -> None:
    """The boxes with their arrows, from where the page stands."""
    looks, badges = looks or {}, badges or {}
    known = {b.id: b for b in boxes}
    for name, word in badges.items():  # said in the box itself, where no arrow comes
        known[name] = replace(known[name], under=word)
    margin = EDGE + (BACK if any(b.back in known for b in boxes) else 0)
    laid = lay(boxes, margin, WIDTH - margin)
    spans, table, arrows = laid.spans, laid.table, laid.arrows
    sides = {b.id: _side(b, table, spans) for b in boxes if b.back in known}
    for name, side in sides.items():
        if not side:  # there is no room for a line back: it is said in words
            known[name] = replace(known[name], under=f"{known[name].under}\nNo: fixed, asked again".strip())
    backs = [b for b in boxes if sides.get(b.id)]
    turns = {}  # an arrow -> where it leaves, where it arrives
    for a, b in arrows:
        (a0, a1), (b0, b1) = spans[a], spans[b]
        e = lambda s: (s[0], s[1]) if s[0] == s[1] else (s[0] + 40, s[1] - 40)
        (p0, p1), (q0, q1) = e((a0, a1)), e((b0, b1))
        low, high = max(p0, q0), min(p1, q1)
        if low <= high:
            middle = (q0 + q1) / 2 if q1 - q0 <= p1 - p0 else (p0 + p1) / 2
            x = min(max(middle, low), high)
            turns[a, b] = (x, x)
        else:
            turns[a, b] = (p1, max(q0, min((q0 + q1) / 2, q0 + 60))) if p1 < q0 else (p0, min(q1, max((q0 + q1) / 2, q1 - 60)))
    y, top, bottom, written = sheet.y, {}, {}, {}
    gaps = []
    for n, row in enumerate(table):
        here = [b for b in row if "|" not in b]
        size = _size([(known[b].title, spans[b][1] - spans[b][0]) for b in here])
        texts = {b: _texts(known[b], spans[b][1] - spans[b][0], size) for b in here}
        written.update(texts)
        tall = max((len(t) * s * 1.24 + len(u) * 37 for t, u, s in texts.values()), default=0) + 40
        for name in row:
            top[name], bottom[name] = y, y + tall
        jogs = list(dict.fromkeys(a for a, b in arrows if a in row and turns[a, b][0] != turns[a, b][1]))
        says_no = any(b.back in row for b in backs)
        room = ROW + max(0, len(jogs) - 1) * 18 + (14 if says_no else 0)
        gaps.append((y + tall, room, jogs))
        y += tall + room
    for n, row in enumerate(table):
        start, room, jogs = gaps[n]
        for a, b in arrows:
            if a not in row:
                continue
            x0, x1 = turns[a, b]
            stop = top[b] - (0 if "|" in b else 3)
            colour = RED if "goes" in (looks.get(a), looks.get(b)) else BLUE if "comes" in (looks.get(a), looks.get(b)) else LINE
            dashed = known[b].look == "next" if b in known else False
            path = [(x0, bottom[a]), (x1, stop if "|" in b else stop - 12)] if x0 == x1 else [(x0, bottom[a]), (x0, level := start + 22 + 18 * jogs.index(a)), (x1, level), (x1, stop if "|" in b else stop - 12)]
            sheet.line(path, colour, dashed=dashed)
            if "|" not in b:
                sheet.head(x1, stop, colour=colour)
            elif bottom[b] > top[b]:
                sheet.line([(x1, top[b]), (x1, bottom[b])], colour)
    for box in backs:
        _way_back(sheet, box, sides[box.id], spans, top, bottom, [x for (_, b), (_, x) in turns.items() if b == box.id])
    for name, box in known.items():
        a, b = spans[name]
        kind = looks.get(name, box.look)
        sheet.box((a, top[name], b, bottom[name]), kind, round_=box.look == "you", dashed=kind == "next", thick=THICK.get(kind, 2))
        if kind == "done":
            sheet.tick(b - 40, top[name] + 34)
        title, under, size = written[name]
        _, _, ink, faint = FILLS[kind]
        tall = len(title) * size * 1.24 + len(under) * 37
        at = (top[name] + bottom[name] - tall) / 2
        for line in title:
            sheet.words((a + b) / 2, at + size * 0.62, line, size, ink, True, "mm", struck=kind == "goes")
            at += size * 1.24
        for line in under:
            sheet.words((a + b) / 2, at + 18, line, 30, faint, anchor="mm")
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
    sheet = Sheet(900 + 420 * (len(boxes) + 2))
    sheet.para(title, 48, bold=True)
    for line in under or []:
        sheet.y += 4
        sheet.para(line, 31, FAINT)
    sheet.y += 14
    legend(sheet, whose, stands=looks is not None)
    sheet.y += 44
    draw(sheet, boxes, looks)
    return sheet.done()
