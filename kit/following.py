"""A clip from real video: where the shots change, who is in the picture, and an upright frame that
keeps one person in it.

A program finds people easily and cannot tell which of them is preaching: in a wide picture the
nearest is somebody in a pew. So the agent, or a person, says so once for each shot, from one
picture of it (`pictures`), and from there the program keeps to that person (`follow`). The
frame stands still, and moves only when they leave the middle of it (`camera`).

Two finders are used together: YOLOX-tiny for the body, which holds on when somebody turns away,
and YuNet for the face, which frames better. They are the projects' own files, fetched from them
the first time they are needed and checked (`MODELS`), and run on onnxruntime, which comes with
the kit's transcriber. Without them the frame stands where the point is, and nothing is followed.
"""

from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

from . import WORK, media

FPS = 5  # looks at the picture in a second
WIDE = 1280  # how wide the picture is when it is looked at
SURE_FACE, SURE_BODY = 0.6, 0.3
SMALL, FAIR = 80, 130  # pixels a face is wide in the finished clip: under the first it is no clip of a person, over the second it is good
QUICK = 90.0  # source pixels, of a picture 1280 wide, that the camera moves in a second at the most

MODELS = {
    "yolox_tiny.onnx": {"what": "YOLOX-tiny, which finds people", "license": "Apache 2.0", "of": "https://github.com/Megvii-BaseDetection/YOLOX", "size": "20 MB",
                        "url": "https://github.com/Megvii-BaseDetection/YOLOX/releases/download/0.1.1rc0/yolox_tiny.onnx",
                        "sha256": "427cc366d34e27ff7a03e2899b5e3671425c262ea2291f88bb942bc1cc70b0f7"},
    "yunet.onnx": {"what": "YuNet, which finds faces", "license": "MIT", "of": "https://github.com/opencv/opencv_zoo", "size": "0.2 MB",
                   "url": "https://github.com/opencv/opencv_zoo/raw/26cc381e4d2594bb9f47a26eb8fd96c94a13660d/models/face_detection_yunet/face_detection_yunet_2026may.onnx",
                   "sha256": "ebafce4e3c118d6554634be5c27ab333b4c047a9a8c3faf1d7cf93101c22f0f0"},
}


def models_folder() -> Path:
    return WORK / "_models"


def _right(path: Path, about: dict) -> bool:
    return path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest() == about["sha256"]


def have_models() -> bool:
    return all(_right(models_folder() / name, about) for name, about in MODELS.items())


def get_models(log=print) -> None:
    """Fetch what is not here yet, each from its own project, and see that it is the file it should be."""
    folder = models_folder()
    for name, about in MODELS.items():
        if _right(folder / name, about):
            continue
        folder.mkdir(parents=True, exist_ok=True)
        log(f"fetching {about['what']} ({about['size']}, {about['license']}) from {about['of']}, once")
        part = folder / f"{name}.part"
        try:
            media.download(about["url"], part)
        except OSError as failed:
            raise media.MediaError(f"{about['what']} could not be fetched from {about['url']} ({failed}).") from None
        if not _right(part, about):
            part.unlink(missing_ok=True)
            raise media.MediaError(f"what came from {about['url']} is not the file the kit knows (its fingerprint is another), so it was thrown away.")
        part.replace(folder / name)


# Finding people -------------------------------------------------------------------------


class Finders:
    def __init__(self):
        import onnxruntime as ort

        from . import machine

        options = ort.SessionOptions()
        options.intra_op_num_threads, options.inter_op_num_threads = min(machine.threads(), 4), 1
        open_ = lambda name: ort.InferenceSession(str(models_folder() / name), options, providers=["CPUExecutionProvider"])
        self.body, self.face = open_("yolox_tiny.onnx"), open_("yunet.onnx")
        self.names = [o.name for o in self.face.get_outputs()]
        self.side = int(self.body.get_inputs()[0].shape[2])

    def people(self, image) -> list[list[float]]:
        """Each person: [left, top, right, bottom, how sure], in pixels of the picture."""
        import numpy as np
        from PIL import Image

        side = self.side
        ratio = min(side / image.width, side / image.height)
        small = image.resize((int(image.width * ratio), int(image.height * ratio)), Image.BILINEAR)
        held = np.full((side, side, 3), 114, np.float32)
        held[: small.height, : small.width] = np.asarray(small, np.float32)[:, :, ::-1]
        found = self.body.run(None, {self.body.get_inputs()[0].name: held.transpose(2, 0, 1)[None]})[0][0]
        at, step = [], []
        for stride in (8, 16, 32):
            n = side // stride
            rows, cols = np.mgrid[:n, :n]
            at.append(np.stack([cols, rows], -1).reshape(-1, 2))
            step.append(np.full((n * n, 1), stride))
        at, step = np.concatenate(at), np.concatenate(step)
        middle, size = (found[:, :2] + at) * step, np.exp(found[:, 2:4]) * step
        sure = found[:, 4] * found[:, 5]  # the first of its kinds is a person
        keep = sure > SURE_BODY
        boxes = np.concatenate([middle - size / 2, middle + size / 2], 1)[keep] / ratio
        return _once(boxes, sure[keep])

    def faces(self, image) -> list[list[float]]:
        import numpy as np

        wide, high = (-(-n // 32) * 32 for n in image.size)
        held = np.zeros((high, wide, 3), np.float32)
        held[: image.height, : image.width] = np.asarray(image, np.float32)[:, :, ::-1]
        said = dict(zip(self.names, self.face.run(None, {self.face.get_inputs()[0].name: held.transpose(2, 0, 1)[None]})))
        boxes, sure = [], []
        for stride in (8, 16, 32):
            score = np.sqrt(np.clip(said[f"cls_{stride}"], 0, 1) * np.clip(said[f"obj_{stride}"], 0, 1)).reshape(-1)
            keep = np.where(score >= SURE_FACE)[0]
            box = said[f"bbox_{stride}"].reshape(-1, 4)[keep]
            across, down = keep % (wide // stride), keep // (wide // stride)
            x, y = (across + box[:, 0]) * stride, (down + box[:, 1]) * stride
            w, h = np.exp(box[:, 2]) * stride, np.exp(box[:, 3]) * stride
            boxes.append(np.stack([x - w / 2, y - h / 2, x + w / 2, y + h / 2], 1))
            sure.append(score[keep])
        return _once(np.concatenate(boxes), np.concatenate(sure))


def _once(boxes, sure, shared: float = 0.45) -> list[list[float]]:
    """Of boxes that lie mostly over one another, the surest."""
    out: list[list[float]] = []
    for n in sorted(range(len(sure)), key=lambda n: -sure[n]):
        a = [float(v) for v in boxes[n]]
        area = lambda b: max(b[2] - b[0], 0) * max(b[3] - b[1], 0)
        both = lambda b: area([max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])])
        if all(both(b) <= shared * (area(a) + area(b) - both(b)) for b in out):
            out.append([*a, round(float(sure[n]), 3)])
    return out


# Looking at a stretch of video -----------------------------------------------------------


def look(video: Path, start: float, length: float, folder: Path, log=print) -> dict:
    """What is in a stretch of a video, kept in `folder` so that it is looked at once:
    {"size", "shots": [[begins, ends], ...], "looks": [{"people", "faces"}, ...] or None}. Boxes
    are in pixels of the whole picture, times in seconds from the stretch's beginning."""
    about = video.stat()
    of = [video.name, about.st_size, about.st_mtime_ns, round(start, 2), round(length, 2)]
    kept = folder / "looked.json"
    if kept.exists() and (held := json.loads(kept.read_text(encoding="utf-8"))).get("of") == of and held["looks"] is not None:
        return held
    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.glob("look-*.jpg"):
        old.unlink()
    info = media.probe(video)
    if info["kind"] != "video":
        raise media.MediaError(f"{video.name} has no picture in it.")
    media.ffmpeg("-ss", f"{start:.3f}", "-i", video, "-t", f"{length:.3f}", "-an", "-vf", f"fps={FPS},scale='min({WIDE},iw)':-2", "-q:v", "3", folder / "look-%04d.jpg")
    files = sorted(folder.glob("look-*.jpg"))
    if not files:
        raise media.MediaError(f"{video.name} has no picture at {start:.0f} seconds.")
    from PIL import Image

    # The size as it is shown: a phone's video may be kept on its side, and is turned when it is read.
    with Image.open(files[0]) as first:
        turned = (first.width > first.height) != (info["width"] > info["height"])
        size = [info["height"], info["width"]] if turned else [info["width"], info["height"]]
        k = size[0] / first.width
    finders = _finders(log)
    looks, small = [], []
    for file in files:
        with Image.open(file) as opened:
            image = opened.convert("RGB")
        small.append(list(image.convert("L").resize((64, 36)).tobytes()))
        if finders:
            scaled = lambda boxes: [[round(v * k, 1) for v in b[:4]] + [b[4]] for b in boxes]
            looks.append({"people": scaled(finders.people(image)), "faces": scaled(finders.faces(image))})
    held = {"of": of, "size": size, "shots": shots(small, looks or None, length), "looks": looks or None}
    from .records import write_json

    write_json(kept, held)
    return held


def _finders(log) -> Finders | None:
    try:
        import numpy, onnxruntime  # noqa: E401, F401
    except ImportError:
        log("onnxruntime is not installed (`uv sync --extra transcribe`), so nobody is found in the picture, and the frame will stand still")
        return None
    try:
        get_models(log)
        return Finders()
    except media.MediaError as failed:
        log(f"{failed} The frame will stand still where the preacher is pointed out")
        return None


def shots(small: list[list[int]], looks: list[dict] | None, length: float) -> list[list[float]]:
    """Where one camera's picture gives way to another's, from pictures of 64 by 36: [begins, ends]
    of each. A cut is a jump from one look to the next; a dissolve is only seen over a second, and
    is told from a preacher who moves by the size of the biggest face."""
    apart = lambda a, b: sum(abs(p - q) for p, q in zip(small[a], small[b])) / len(small[a])
    n = len(small)
    steps = [apart(i, i + 1) for i in range(n - 1)]
    usual = sorted(steps)[len(steps) // 2] if steps else 0
    cuts = [i + 1 for i, d in enumerate(steps) if d > max(14, 6 * usual)]
    over = [apart(i, min(i + FPS, n - 1)) for i in range(n)]
    middle = sorted(over)[n // 2] if over else 0
    run: list[int] = []

    def big(i: int) -> float:
        faces = looks[min(max(i, 0), n - 1)]["faces"] if looks else []
        return max((f[2] - f[0] for f in faces), default=0)

    def usually(where) -> float:
        held = sorted(big(i) for i in where)
        return held[len(held) // 2]

    def dissolve(first: int, last: int) -> None:
        at = (first + last) // 2 + FPS // 2
        if any(first - 1 <= c <= last + FPS + 1 for c in cuts) or not looks:
            return
        a, b = usually(range(first - 4, first + 1)), usually(range(last + FPS, last + FPS + 5))
        if max(over[first:last + 1]) > 25 or max(a, b) > 1.35 * max(1, min(a, b)):
            cuts.append(min(at, n - 1))

    for i, d in enumerate(over):
        if d > max(8, 4 * middle):
            run.append(i)
        elif run:
            dissolve(run[0], run[-1])
            run = []
    if run:
        dissolve(run[0], run[-1])
    edges = [0.0]
    for cut in sorted(set(cuts)):
        if cut / FPS - edges[-1] >= 0.6 and length - cut / FPS >= 0.4:
            edges.append(cut / FPS)
    return [[round(a, 2), round(b, 2)] for a, b in zip(edges, [*edges[1:], round(length, 2)])]


def _index(held: dict, seconds: float) -> int:
    count = len(held["looks"]) if held["looks"] else 10**9
    return min(max(int(seconds * FPS), 0), count - 1)


def pictures(held: dict, folder: Path) -> list[dict]:
    """One picture of each shot, from its middle, with a number on every person found: for each shot
    {"shot", "start", "end", "file", "people": [{"who", "x", "y", "high", "face"}]}, where x, y and
    high are parts of the picture from 0 to 1."""
    from PIL import Image, ImageDraw, ImageFont

    wide, high = held["size"]
    out = []
    for n, (a, b) in enumerate(held["shots"], 1):
        at = _index(held, (a + b) / 2)
        files = sorted(folder.glob("look-*.jpg"))
        source = files[min(at, len(files) - 1)]
        people = []
        looks = held["looks"][at] if held["looks"] else {"people": [], "faces": []}
        for box in sorted(_heads(looks), key=lambda p: p["box"][0]):
            people.append({"who": len(people) + 1, "x": round(box["x"] / wide, 3), "y": round(box["y"] / high, 3), "high": round((box["box"][3] - box["box"][1]) / high, 2), "face": box["face"], "box": box["box"]})
        with Image.open(source) as opened:
            image = opened.convert("RGB")
        pen, k = ImageDraw.Draw(image), image.width / wide
        font = ImageFont.load_default(size=max(20, image.width // 36))
        for p in people:
            box = [v * k for v in p["box"][:4]]
            pen.rectangle(box, outline=(255, 210, 0), width=3)
            left, top = box[0], max(box[1] - font.size - 8, 0)
            pen.rectangle([left, top, left + font.size * 0.8 * len(str(p["who"])) + 8, top + font.size + 8], fill=(255, 210, 0))
            pen.text((left + 4, top + 2), str(p["who"]), font=font, fill=(0, 0, 0))
        target = folder / f"shot-{n}.jpg"
        image.save(target, quality=88)
        out.append({"shot": n, "start": a, "end": b, "file": str(target), "people": [{k_: v for k_, v in p.items() if k_ != "box"} for p in people]})
    return out


def _heads(looks: dict) -> list[dict]:
    """Everybody in one look, each with where to aim: at the face where it is seen, else the upper body."""
    out = []
    taken = set()
    for p in looks["people"]:
        inside = [(n, f) for n, f in enumerate(looks["faces"]) if p[0] < (f[0] + f[2]) / 2 < p[2] and p[1] - 5 < (f[1] + f[3]) / 2 < p[1] + 0.6 * (p[3] - p[1])]
        if inside:
            n, f = min(inside, key=lambda each: each[1][1])
            taken.add(n)
            out.append({"box": p, "x": (f[0] + f[2]) / 2, "y": (f[1] + f[3]) / 2, "face": True, "wide": f[2] - f[0]})
        else:
            out.append({"box": p, "x": (p[0] + p[2]) / 2, "y": p[1] + 0.15 * (p[3] - p[1]), "face": False, "wide": 0})
    for n, f in enumerate(looks["faces"]):  # a face over a pulpit, with no body to be seen
        if n not in taken:
            high = f[3] - f[1]
            out.append({"box": [f[0] - high * 0.6, f[1] - high * 0.3, f[2] + high * 0.6, f[3] + high * 2], "x": (f[0] + f[2]) / 2, "y": (f[1] + f[3]) / 2, "face": True, "wide": f[2] - f[0]})
    return out


# Keeping to one person -------------------------------------------------------------------


def follow(held: dict, shot: dict) -> dict:
    """Where the person pointed at is all through a shot: {"x": [seconds, pixels across] for each
    look they were found in, "found": the share of the looks, "face": how wide the face is, in
    pixels}. `shot` is one of the piece `preacher`, its point taken in the middle of the shot."""
    wide, high = held["size"]
    here = (shot["x"] * wide, shot["y"] * high)
    first, last = _index(held, shot["start"]), _index(held, max(shot["end"] - 0.01, shot["start"]))
    begin = min(max(_index(held, (shot["start"] + shot["end"]) / 2), first), last)
    if not held["looks"]:
        return {"x": [], "found": 0.0, "face": 0}
    where: dict[int, float] = {}
    faces = []
    for way in (range(begin, last + 1), range(begin - 1, first - 1, -1)):
        x, y, lost = *here, 0
        for i in way:
            near = min(_heads(held["looks"][i]), key=lambda p: math.hypot(p["x"] - x, 0.5 * (p["y"] - y)), default=None)
            reach = (0.05 + 0.02 * min(lost, 5)) * wide
            if near and math.hypot(near["x"] - x, 0.5 * (near["y"] - y)) < reach:
                x, y, lost = 0.6 * x + 0.4 * near["x"], 0.6 * y + 0.4 * near["y"], 0
                where[i] = near["x"]
                if near["wide"]:
                    faces.append(near["wide"])
            else:
                lost += 1
    return {"x": [[round(i / FPS, 2), round(where[i], 1)] for i in sorted(where)], "found": len(where) / (last - first + 1), "face": sorted(faces)[len(faces) // 2] if faces else 0}


def frame(size: list[int], closer: float = 1.0) -> tuple[int, int]:
    """How much of the picture an upright frame takes: width and height in its own pixels."""
    wide, high = size
    across = min(high * 9 / 16, wide) / max(closer, 1.0)
    return max(int(across / 2) * 2, 2), max(int(across * 16 / 9 / 2) * 2, 2)


def camera(held: dict, preacher: list[dict], move: bool, closer: float = 1.0, fps: int = 30) -> dict:
    """The upright frame through the whole clip: {"width", "height", "path": [[seconds, left, top], ...],
    only where it changes, "face": the narrowest shot's face in the finished clip, or 0 when none
    was seen, "found": the least share of looks the person was found in, "moves"}."""
    wide, high = held["size"]
    across, down = frame(held["size"], closer)
    path, faces, found, moves = [], [], [], False
    for shot in preacher:
        if "x" not in shot:  # nobody is preaching here: the middle of the picture
            left, top = (wide - across) / 2, (high - down) / 2
            path.append([shot["start"], left, top])
            continue
        seen = follow(held, shot)
        if seen["face"]:
            faces.append(seen["face"] * 1080 / across)
        top = min(max(shot["y"] * high - down * 0.36, 0), high - down)
        spots = seen["x"]
        if spots:
            found.append(seen["found"])
        middles = [x for _, x in spots] or [shot["x"] * wide]
        still = sorted(middles)[len(middles) // 2]
        outside = sum(abs(x - still) > 0.3 * across for x in middles) / len(middles)
        lefts = _moving(spots, shot, across, wide, fps) if move and outside > 0.02 else [[shot["start"], still]]
        moves = moves or len(lefts) > 1
        path += [[t, min(max(x - across / 2, 0), wide - across), top] for t, x in lefts]
    return {"width": across, "height": down, "path": [[round(t, 3), round(x, 1), round(y, 1)] for t, x, y in path],
            "face": round(min(faces)) if faces else 0, "found": min(found) if found else 0.0, "moves": moves}


def _moving(spots: list, shot: dict, across: float, wide: int, fps: int) -> list[list[float]]:
    """A camera that stands until the person leaves the middle, and then goes after them gently."""
    count = max(int((shot["end"] - shot["start"]) * FPS), 1)
    known = {round((t - shot["start"]) * FPS): x for t, x in spots}
    line, last = [], spots[0][1]
    for i in range(count):  # where they were not found, between the looks beside it
        if i in known:
            last = known[i]
        else:
            after = next(((k, known[k]) for k in range(i + 1, count) if k in known), None)
            before = next(((k, known[k]) for k in range(i - 1, -1, -1) if k in known), None)
            last = before[1] + (after[1] - before[1]) * (i - before[0]) / (after[0] - before[0]) if before and after else (after or before or (0, last))[1]
        line.append(last)
    calm = [sorted(line[max(i - 2, 0):i + 3])[len(line[max(i - 2, 0):i + 3]) // 2] for i in range(count)]
    band, at, wanted = 0.13 * across, calm[0], []
    for x in calm:
        at = x - band if x > at + band else x + band if x < at - band else at
        wanted.append(at)
    frames = max(int((shot["end"] - shot["start"]) * fps), 1)
    full = [wanted[min(int(n / fps * FPS), count - 1)] for n in range(frames)]
    reach = int(0.9 * fps)
    weights = [0.5 + 0.5 * math.cos(math.pi * k / (reach + 1)) for k in range(-reach, reach + 1)]
    total, out = sum(weights), []
    most = QUICK * wide / 1280 / fps
    for n in range(frames):
        eased = sum(w * full[min(max(n + k, 0), frames - 1)] for k, w in zip(range(-reach, reach + 1), weights)) / total
        if out:
            eased = min(max(eased, out[-1][1] - most), out[-1][1] + most)
        out.append([shot["start"] + n / fps, eased])
    return [row for n, row in enumerate(out) if n == 0 or abs(row[1] - out[n - 1][1]) > 0.02]


def upright(video: Path, start: float, length: float, held: dict, seen: dict, sound: Path, out: Path, folder: Path, fps: int = 30) -> None:
    """Cut the stretch upright, 1080 by 1920, with the clip's own sound."""
    path = seen["path"]
    same = all(p[1:] == path[0][1:] for p in path)
    if same:
        picture = f"fps={fps},crop={seen['width']}:{seen['height']}:{path[0][1]:.0f}:{path[0][2]:.0f},scale=1080:1920:flags=lanczos"
    else:  # made larger first, so that the frame can move by less than one of its pixels
        k = 1080 / seen["width"]
        wide, high = (max(round(n * k / 2) * 2, m) for n, m in zip(held["size"], (1080, 1920)))
        told = folder / "camera.txt"
        told.write_text("".join(f"{t:.3f} crop x {min(x * k, wide - 1080):.1f}, crop y {min(y * k, high - 1920):.1f};\n" for t, x, y in path), encoding="utf-8", newline="\n")
        named = str(told.resolve()).replace("\\", "/").replace(":", "\\:").replace("'", "'\\\\\\''")
        picture = f"fps={fps},scale={wide}:{high}:flags=bicubic,sendcmd=f='{named}',crop=1080:1920:{path[0][1] * k:.1f}:{path[0][2] * k:.1f}"
    media.ffmpeg("-ss", f"{start:.3f}", "-i", video, "-i", sound, "-t", f"{length:.3f}", "-map", "0:v:0", "-map", "1:a:0", "-vf", f"{picture},setsar=1",
                 "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", *media.AAC_CODER, "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", out)
