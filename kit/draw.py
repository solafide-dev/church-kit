"""`uv run kit map`: a picture of a flow, or of where one sermon stands in it, to look at
on a phone or send to the church.

The steps run from the top down, and steps that can go side by side stand side by side.
What each box says is in words as well as in colour.
"""

from __future__ import annotations

from datetime import date
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from . import flows, providers, records, runner

WIDTH, EDGE = 1080, 36  # the width of a phone's screen, in its own pixels; and the margin
ROW_GAP, GAP, LANE = 84, 24, 44  # between rows, between boxes, and for an arrow that passes a row by
ABREAST = 3  # the most boxes side by side that can still be read
INK, FAINT, LINE, PAPER = "#1c2530", "#56616d", "#8a95a1", "#ffffff"
# What a step's box is filled and edged with, by how it stands.
LOOKS = {
    "done": ("#e3f3e6", "#2e7d3c"), "now": ("#dcebfb", "#1f66ad"), "person": ("#ffefcc", "#a86400"),
    "later": ("#f5f6f8", "#9aa4ae"), "stopped": ("#fbe4e1", "#b3392b"), "plain": ("#eef2f6", "#5b6b7b"),
}


def _and(names: list[str]) -> str:
    return "".join(names) if len(names) < 2 else ", ".join(names[:-1]) + " and " + names[-1]


def _who(step: flows.Step) -> str:
    return {"person": "a person", "agent": "the agent", "code": "the kit"}[flows.doer(step)]


def _name(step_id: str) -> str:
    """A step's name in words, with an outside system as people write it: "YouTube"."""
    known = {p.title.lower(): p.title for p in providers.every().values() if "notify" not in p.services}
    words = " ".join(known.get(w, w) for w in step_id.split("-"))
    return words[:1].upper() + words[1:]


def standing(flow: flows.Flow, record: dict | None) -> dict[str, tuple[str, str]]:
    """For each step, which look its box has and what it says."""
    if record is None:
        return {s.id: ("person" if s.is_yes else "plain",
                       "Waits for a person's yes" if s.is_yes else "The agent checks this itself" if s.is_pause else f"By {_who(s)}") for s in flow.steps.values()}
    wanted = flows.to_ask(flow, record)
    out = {}
    for step_id, where in flows.state(flow, record).items():
        step, state, why = flow.steps[step_id], where["state"], where["why"]
        lacking = _and([flows.the(w["piece"]) for w in wanted if step_id in w["waits"]])
        brings = _and([flows.the(w["piece"]) for w in wanted if step_id == w["by"]])
        if state == "done":
            out[step_id] = ("done", "Done")
        elif state == "skipped":
            out[step_id] = ("done", "Not needed")
        elif state == "ready" and step.by_agent:
            out[step_id] = ("later", "The agent checks this itself")
        elif state == "ready" and step.is_pause:
            different = flows.since_put(flow, step, record)
            again = f"{where['again']} the last yes" if where.get("again") else (f"the {flows.names(different)} changed since the question was put" if different else "")
            out[step_id] = ("person", "Waiting for a person's yes" + (f", asked afresh: {again}" if again else ""))
        elif where.get("day") in ("to come", "sermon"):
            out[step_id] = ("later", why[:1].upper() + why[1:])
        elif where.get("day") == "over":
            out[step_id] = ("person", "Its day went by without it. Waiting for another day")
        elif state == "ready" and where.get("left"):
            out[step_id] = ("stopped", "Left as it is: what it works from kept changing")
        elif state == "ready" and where.get("not_yet"):
            out[step_id] = ("later", f"Not yet: {where['not_yet']}")
        elif state == "ready" and flows.doer(step) == "person":
            out[step_id] = ("person", f"Waiting for a person to give {brings}" if brings else "Waiting for a person")
        elif state == "ready" and runner.awaiting_trial(step):
            out[step_id] = ("person", "Waiting for a person to see a trial post")
        elif state == "ready":
            again = f"To be done again: {why}" if why else "Can be done now"
            out[step_id] = ("now", f"{again}, by {_who(step)}")
        elif lacking:
            out[step_id] = ("person", f"Waiting for a person to give {lacking}") if state == "blocked" else ("later", f"Later. It needs {lacking}")
        elif state == "blocked":
            out[step_id] = ("stopped", "Cannot be done yet: " + why.split(". ")[0].rstrip("."))
        else:
            out[step_id] = ("later", "To be done again, later" if "again" in why else "Later")
    return out


def rows(flow: flows.Flow) -> tuple[list[list[str]], list[tuple[str, str]]]:
    """The steps in rows, each below every step it comes after, and the arrows between
    them. An arrow that passes a row by has a place in that row: a name with a "|" in it."""
    parents = {s.id: [a for a in s.after if not any(a in flows.ancestors(flow, b) for b in s.after if b != a)] for s in flow.steps.values()}
    at: dict[str, int] = {}
    held: list[int] = []
    for step in flows.order(flow):
        row = max((at[p] + 1 for p in parents[step.id]), default=0)
        while row < len(held) and held[row] >= ABREAST:
            row += 1
        held += [0] * (row + 1 - len(held))
        held[row] += 1
        at[step.id] = row
    table: list[list[str]] = [[s for s in at if at[s] == n] for n in range(len(held))]
    arrows = []
    for step_id, above in parents.items():
        for parent in above:
            last = parent
            for row in range(at[parent] + 1, at[step_id]):
                lane = f"{parent}|{row}"  # arrows from one step share the way down
                if lane not in table[row]:
                    table[row].append(lane)
                    arrows.append((last, lane))
                last = lane
            arrows.append((last, step_id))
    # Each row is put in the order that crosses the fewest arrows.
    def settle(row: int, other: int, near: dict[str, list[str]]) -> None:
        place = {name: (n + 0.5) / len(table[other]) for n, name in enumerate(table[other])}
        now = {name: (n + 0.5) / len(table[row]) for n, name in enumerate(table[row])}
        middle = lambda name: (sum(place[o] for o in near[name] if o in place) / len([o for o in near[name] if o in place])
                               if any(o in place for o in near[name]) else now[name])
        table[row].sort(key=middle)

    up = {n: [a for a, b in arrows if b == n] for row in table for n in row}
    down = {n: [b for a, b in arrows if a == n] for row in table for n in row}
    for _ in range(4):
        for row in range(1, len(table)):
            settle(row, row - 1, up)
        for row in range(len(table) - 2, -1, -1):
            settle(row, row + 1, down)
    return table, arrows


def _wrap(text: str, font, width: int, most: int) -> list[str]:
    lines, current = [], ""
    for word in text.split():
        while font.getlength(word) > width and len(word) > 4:  # one long word is cut where it must be
            cut = next(n for n in range(len(word) - 1, 0, -1) if font.getlength(word[:n] + "-") <= width or n == 1)
            lines += [current] if current else []
            lines.append(word[:cut] + "-")
            current, word = "", word[cut:]
        trial = f"{current} {word}".strip()
        if current and font.getlength(trial) > width:
            lines.append(current)
            current = word
        else:
            current = trial
    lines += [current] if current else []
    if len(lines) > most:
        lines = lines[:most]
        while font.getlength(lines[-1] + "...") > width:
            lines[-1] = lines[-1][:-1]
        lines[-1] = lines[-1].rstrip(" ,.") + "..."
    return lines


def _head(flow: flows.Flow, record: dict | None) -> tuple[str, list[str]]:
    if record is None:
        return flow.title, []
    under = []
    if record.get("date"):
        day = date.fromisoformat(record["date"])
        under.append(f"{day:%A} {day.day} {day:%B} {day.year}")
    under.append(f"Flow: {flow.title}")
    if line := flows.ask_line(flow, record):
        under.append(line)
    return str(records.called(record)), under


def picture(flow: flows.Flow, record: dict | None = None) -> Image.Image:
    big, name, words = (ImageFont.load_default(size) for size in (50, 38, 31))
    says = standing(flow, record)
    table, arrows = rows(flow)
    title, under = _head(flow, record)
    inside = WIDTH - 2 * EDGE
    top = [(line, big, INK, 60) for line in _wrap(title, big, inside, 3)]
    for text in under:
        top += [(line, words, FAINT, 42) for line in _wrap(text, words, inside, 5)]
    boxes: dict[str, tuple[int, int, int, int]] = {}
    texts: dict[str, list] = {}
    y = EDGE + sum(step for *_, step in top) + 40
    for row in table:
        steps = [n for n in row if "|" not in n]
        lanes = len(row) - len(steps)
        wide = min(620, (inside - lanes * LANE - (len(row) - 1) * GAP) // max(1, len(steps)))
        for n in steps:
            room = wide - 44 - 46  # the mark stands before the name
            texts[n] = [(line, name, INK, 45) for line in _wrap(_name(n), name, room, 2)]
            texts[n] += [(line, words, FAINT if says[n][0] in ("later", "plain") else LOOKS[says[n][0]][1], 37) for line in _wrap(says[n][1], words, wide - 44, 5)]
        tall = max((sum(step for *_, step in texts[n]) + 40 for n in steps), default=0)
        x = EDGE + (inside - wide * len(steps) - lanes * LANE - (len(row) - 1) * GAP) // 2
        for n in row:
            across = LANE if "|" in n else wide
            boxes[n] = (x, y, x + across, y + tall)
            x += across + GAP
        y += tall + ROW_GAP
    height = y - ROW_GAP + EDGE
    # The lines are drawn at twice the size and brought down, so that they are smooth.
    drawn = Image.new("RGB", (WIDTH * 2, height * 2), PAPER)
    pen = ImageDraw.Draw(drawn)
    for start, end in arrows:
        (ax, _, bx, ay), (cx, cy, dx, _) = boxes[start], boxes[end]
        x0, y0, x1, y1 = (ax + bx), ay * 2, (cx + dx), cy * 2 - (0 if "|" in end else 14)
        points = []
        for n in range(33):
            t = n / 32
            ease = t * t * (3 - 2 * t)
            points.append((x0 + (x1 - x0) * ease, y0 + (y1 - y0) * t))
        pen.line(points, fill=LINE, width=7, joint="curve")
        if "|" in end:
            pen.line([(x1, y1), (x1, boxes[end][3] * 2)], fill=LINE, width=7)
        else:
            pen.polygon([(x1 - 17, y1 - 16), (x1 + 17, y1 - 16), (x1, y1 + 12)], fill=LINE)
    for n, (left, up, right, down) in boxes.items():
        if "|" in n:
            continue
        fill, edge = LOOKS[says[n][0]]
        pen.rounded_rectangle([left * 2, up * 2, right * 2, down * 2], 32, fill=fill, outline=edge, width=10 if says[n][0] in ("now", "person") else 5)
        _mark(pen, says[n][0], (left + 22) * 2, (up + 25) * 2, edge)
    drawn = drawn.resize((WIDTH, height), Image.LANCZOS)
    pen = ImageDraw.Draw(drawn)
    y = EDGE
    for line, font, colour, step in top:
        pen.text((EDGE, y), line, font=font, fill=colour)
        y += step
    for n, lines in texts.items():
        left, y = boxes[n][0] + 22, boxes[n][1] + 18
        for line, font, colour, step in lines:
            pen.text((left + (46 if font is name else 0), y), line, font=font, fill=colour)
            y += step
    return drawn


def _mark(pen: ImageDraw.ImageDraw, look: str, x: int, y: int, colour: str) -> None:
    """The mark before a step's name: a tick, an arrow, a person, a cross, or an empty ring."""
    size = 64
    if look == "done":
        pen.line([(x + 6, y + 34), (x + 24, y + 52), (x + 58, y + 12)], fill=colour, width=11, joint="curve")
    elif look == "now":
        pen.polygon([(x + 10, y + 4), (x + 58, y + 32), (x + 10, y + 60)], fill=colour)
    elif look == "person":
        pen.ellipse([x + 18, y + 2, x + 46, y + 30], fill=colour)
        pen.pieslice([x + 4, y + 34, x + 60, y + 92], 180, 360, fill=colour)
    elif look == "stopped":
        pen.line([(x + 10, y + 10), (x + 54, y + 54)], fill=colour, width=11)
        pen.line([(x + 54, y + 10), (x + 10, y + 54)], fill=colour, width=11)
    else:
        pen.ellipse([x + 8, y + 8, x + size - 8, y + size - 8], outline=colour, width=7)


def save(flow: flows.Flow, record: dict | None = None) -> Path:
    folder = records.work_folder(record) if record else records.WORK / "_kit"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / ("map.png" if record else f"map-{flow.name}.png")
    picture(flow, record).quantize(64).save(path, "PNG", optimize=True)
    return path
