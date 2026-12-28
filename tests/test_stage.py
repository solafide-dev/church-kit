"""A clip that moves: the library a design is written with, what it says of a design that is
wrong, the item `clip` of the church's look, and a clip drawn from start to end. Every church,
voice and video here is made up."""

from __future__ import annotations

import json
import math
import struct
import wave

import conftest
import pytest
from conftest import needs_ffmpeg

pytest.importorskip("typst")
np = pytest.importorskip("numpy")

from kit.stage import canvas as canvases  # noqa: E402
from kit.stage import checks, clip as clips_, parts, run, words  # noqa: E402

LOOK = {"colors": {"bg": "#f8f4ea", "surface": "#ffffff", "text": "#1f1c18", "muted": "#6a6257", "accent": "#7a2e2e", "band": "#1f1c18", "band-text": "#f6f1e7", "band-muted": "#b9b0a0"},
        "dark": {"bg": "#111111", "text": "#eeeeee", "accent": "#d9a441", "band": "#1f1c18", "band-text": "#f6f1e7", "band-muted": "#b9b0a0"}, "fonts": {"display": "EB Garamond", "body": "Figtree"}, "ink": {}}
RULES = None
SAID = [[[0.2, 0.6, "Grace"], [0.6, 0.8, "is"]], [[0.8, 1.0, "a"], [1.0, 1.5, "gift."]]], [[[2.2, 2.6, "Come"], [2.6, 3.0, "and"], [3.0, 3.5, "see."]]]
HEAD = "from kit.stage import *\ndef design(clip, stage):\n"
GOOD = HEAD + """    stage.add(Ground(clip.color("band")))
    stage.add(Words(box=(80, 600, 960, 1200)))
    stage.add(Text(clip.church, at=(80, 300), size=40), Text(clip.title, at=(80, 1400), size=40))
"""


def held(said=SAID, **more) -> dict:
    from kit.design import engine

    flat, phrases = [], []
    for phrase in said:
        lines = []
        for line in phrase:
            lines.append(list(range(len(flat), len(flat) + len(line))))
            flat += line
        phrases.append(lines)
    return {"words": flat, "phrases": phrases, "length": flat[-1][1] + 0.3, "title": "Empty Hands", "name": "A gift", "passage": "", "speaker": "", "day": "", "series": "", "quiet": [],
            "church": {"name": "Grace Chapel"}, "art": [], "pictures": [], "look": {**LOOK, "places": engine.font_places()}, **more}


def rules():
    from kit.design import engine

    return engine.rules("clip")


def looked(tmp_path, body: str, **more):
    """What a program finds wrong with a design, over a short made-up clip."""
    path = tmp_path / "clip.py"
    path.write_text(body, encoding="utf-8")
    given = held(**more)
    return checks.check(run.look(path, given), given, rules())


# A clip, as a design is given it --------------------------------------------------------------------------


def test_a_design_asks_when_a_word_is_said():
    clip = clips_.Clip(held())
    assert clip.at("gift") == 1.0 and clip.at("Come and") == 2.2 and clip.at("mercy", otherwise=2) == 2
    with pytest.raises(clips_.Stop, match="not said in this clip.*Grace is a gift"):
        clip.at("mercy")
    with pytest.raises(clips_.Stop, match="said 1 time in this clip"):
        clip.at("gift", nth=2)
    assert clip.saying(0.7) == 1 and clip.saying(1.9) is None
    assert clip.voice(-1) == 0 and clip.voice(1.2) > 0.3 > clip.voice(2.1)


def test_words_that_nobody_put_in_lines_become_phrases():
    said = [clips_.Word(n * 0.4, n * 0.4 + 0.3, w) for n, w in enumerate("He did not wait for us to clean ourselves up. He came down, and he paid for it, once and for all, with his own blood.".split())]
    phrases = clips_.phrases_of(said)
    assert [n for p in phrases for n in p.words] == list(range(len(said)))
    assert max(len(p.words) for p in phrases) <= 12 and phrases[1].start == said[phrases[1].words[0]].start
    assert any(said[p.words[-1]].text == "up." for p in phrases), "a sentence ends a phrase"


def test_a_colour_for_words_can_be_read_and_a_font_has_its_weight():
    from kit.colours import contrast

    clip = clips_.Clip(held())
    assert contrast(clip.ink("accent", on=(31, 28, 24)), (31, 28, 24)) >= 4.5
    assert clip.color("accent", on="dark") == (217, 164, 65) and clip.color("accent") == (122, 46, 46)
    assert "Bold" in clip.font("display", 40, 700).path and "Regular" in clip.font("display", 40, 400).path and "Italic" in clip.font("body", 40, italic=True).path
    with pytest.raises(clips_.Stop, match="no font 'Papyrus' here. There are: .*Figtree"):
        clip.font("Papyrus")
    with pytest.raises(clips_.Stop, match="no colour 'gold'"):
        clip.color("gold")


# Drawing ----------------------------------------------------------------------------------------------------


def test_words_that_are_half_there_are_half_seen():
    """Pillow draws a text in a colour that is see-through as if it were not."""
    clip = clips_.Clip(held())
    seen = []
    for alpha in (0.0, 0.25, 0.5, 1.0):
        canvas = canvases.Canvas(clip, grain=0)
        canvas.fill((0, 0, 0))
        canvas.text(100, 300, "Grace", clip.font("display", 200), (255, 255, 255), alpha)
        seen.append(max(top for _, top in canvas.picture.getextrema()))
    assert seen[0] == 0 and 55 <= seen[1] <= 75 and 115 <= seen[2] <= 140 and seen[3] == 255


def test_a_light_ground_is_not_dimmed_and_soft_dark_light_has_no_steps():
    clip = clips_.Clip(held())
    canvas = canvases.Canvas(clip, grain=0)
    canvas.fill("#f8f4ea")
    canvas.light(np.zeros((480, 270), np.float32), "#ffffff")
    assert canvas.picture.getpixel((500, 900)) == (248, 244, 234)
    for grain, stepped in ((0, True), (1, False)):
        canvas = canvases.Canvas(clip, grain=grain)
        stage = parts.Stage(clip)
        stage.add(parts.Ground((8, 12, 30), middle=(26, 34, 66), size=1300))
        stage.draw(canvas, 1.0)
        assert checks._steps(canvas.picture) is stepped


def test_what_has_nothing_to_show_takes_no_room():
    clip = clips_.Clip(held())
    stage = parts.Stage(clip)
    full = stage.add(parts.Stack(parts.Text("A title"), parts.Text("Romans 8"), parts.Text("Ruth Cole"), at=(80, 700)))
    bare = stage.add(parts.Stack(parts.Mark(), parts.Text("A title"), parts.Text(""), parts.Text(None), at=(80, 700)))
    stage.ready()
    assert len(bare.placed) == 1 and bare.high < full.high / 2


def test_long_names_are_made_smaller_and_a_strip_is_cut():
    clip = clips_.Clip(held())
    stage = parts.Stage(clip)
    long = "What Shall We Say to These Things? Suffering, Glory, and the Love That Will Not Let Us Go"
    stack = stage.add(parts.Stack(parts.Text(long, size=250, least=60, rows=6), parts.Text("Romans 8"), at=(80, 1300), foot=True))
    strip = stage.add(parts.Text(long, size=40, least=30, rows=1, cut=True))
    stage.ready()
    assert stack.high <= 1300 - 225 and strip.shown[0].endswith("\u2026") and long.startswith(strip.shown[0][:-1])
    with pytest.raises(clips_.Stop, match="has no room"):
        parts.Stage(clip).add(parts.Text(long, size=40, least=30, rows=1)).ready(clip, stage)


def test_a_phrase_that_has_no_room_is_shown_in_two():
    many = [[[[n * 0.3, n * 0.3 + 0.25, "righteousness"] for n in range(24)]]]
    clip = clips_.Clip(held(many[0:1]))
    stage = parts.Stage(clip)
    stage.ground = (0, 0, 0)
    shown = stage.add(words.Words(box=(80, 700, 960, 1100), size=140, least=70))
    stage.ready()
    assert len(shown.shown) > 1 and [n for s in shown.shown for row in s.rows for n in row] == list(range(24))
    assert all(s.comes < clip.words[s.rows[0][0]].start for s in shown.shown)


# What is said of a design that is wrong ---------------------------------------------------------------------


def test_a_good_design_has_no_fault(tmp_path):
    got = looked(tmp_path, GOOD + "    stage.add(Text(clip.passage, at=(80, 1450), size=40))\n", passage="Ephesians 2:1-10; 1 John 4:9\u201310")
    assert got["faults"] == [] and got["standing"] == []


@pytest.mark.parametrize("body, said", [
    (HEAD + "    stage.add(Ground('#000000'))\n    stage.add(Wrods())\n", "line 4: NameError: name 'Wrods'"),
    (HEAD + "    stage.add(Ground('#000000')\n", "line 3: "),
    (HEAD + "    stage.add(Ground('#000000'))\n    clip.at('mercy')\n", "line 4: \u201cmercy\u201d is not said in this clip"),
    ("x = 1\n", "no function `design`"),
    (HEAD + "    pass\n", "puts nothing on the stage"),
    (HEAD + "    stage.add(Ground('#000000'))\n    @stage.paint\n    def it(canvas, t):\n        canvas.disc(1 / (t - t), 5, 5, 'red')\n", "line 6: ZeroDivisionError"),
    (HEAD + "    stage.add(Footage())\n", "only sound"),
])
def test_a_slip_is_a_sentence_with_its_line(tmp_path, body, said):
    with pytest.raises(run.Fault) as wrong:
        looked(tmp_path, body)
    assert said in str(wrong.value), str(wrong.value)


def test_a_moment_that_never_ends_is_stopped(tmp_path, monkeypatch):
    from kit.stage import worker

    path = tmp_path / "clip.py"
    path.write_text(HEAD + "    stage.add(Ground('#000000'))\n    @stage.paint\n    def it(canvas, t):\n        while t > 1:\n            pass\n", encoding="utf-8")
    code = tmp_path / "quick.py"  # the same program, that waits two seconds and not seventy-five
    code.write_text("import sys\nfrom kit.stage import worker\nworker.MOMENT = 2\nsys.exit(worker.main(sys.argv[1], sys.argv[2]))\n", encoding="utf-8")
    popen = run.subprocess.Popen
    monkeypatch.setattr(run.subprocess, "Popen", lambda args, **how: popen([args[0], str(code), *args[3:]], **how))
    with pytest.raises(run.Fault, match="still at work on one moment.*line [67], in it"):
        run.look(path, held())
    assert worker.MOMENT > 30


GREEDY = """    stage.add(Ground('#000000'))
    held = []
    @stage.paint
    def it(canvas, t):
        import numpy
        held.append(numpy.ones(4_000_000))
"""


def limited(tmp_path, monkeypatch, much: int, first: str = "") -> None:
    """The same program, that lets a design take less."""
    code = tmp_path / "less.py"
    code.write_text(f"import sys\n{first}\nfrom kit.stage import worker\nworker.MUCH = {much}\nsys.exit(worker.main(sys.argv[1], sys.argv[2]))\n", encoding="utf-8")
    popen = run.subprocess.Popen
    monkeypatch.setattr(run.subprocess, "Popen", lambda args, **how: popen([args[0], str(code), *args[3:]], **how) if "kit.stage.worker" in args else popen(args, **how))


def test_a_design_that_holds_on_to_everything_is_stopped_while_it_is_looked_at(tmp_path, monkeypatch):
    path = tmp_path / "clip.py"
    path.write_text(HEAD + GREEDY, encoding="utf-8")
    limited(tmp_path, monkeypatch, 900)
    with pytest.raises(run.Fault, match="it holds 9.. MB, and grows"):
        run.look(path, held())


def test_a_moment_that_takes_without_end_is_stopped_with_its_line(tmp_path, monkeypatch):
    path = tmp_path / "clip.py"
    path.write_text(HEAD + GREEDY.replace("        held.append", "        while True:\n            held.append"), encoding="utf-8")
    limited(tmp_path, monkeypatch, 900)
    with pytest.raises(run.Fault, match=r"^line [89]: it holds \d+ MB, and grows"):
        run.look(path, held())


def test_what_the_kit_held_before_is_not_the_designs(tmp_path, monkeypatch):
    """A transcriber's three gigabytes, let go, were laid to a good design drawn after it."""
    path = tmp_path / "clip.py"
    path.write_text(GOOD, encoding="utf-8")
    limited(tmp_path, monkeypatch, 700, "import numpy\nbig = numpy.ones(120_000_000)\ndel big")  # 960 MB, held and let go in the very program
    assert len(run.look(path, held(), times=[1.0], every=0).pages) == 1


def test_a_machine_that_does_not_say_what_it_has_free_draws_two_at_once(tmp_path, monkeypatch):
    """macOS and Windows have no /proc and no /sys."""
    monkeypatch.setattr(run, "MEMINFO", tmp_path / "nothing")
    monkeypatch.setattr(run, "CGROUP", tmp_path / "nowhere")
    monkeypatch.setattr(run.machine, "threads", lambda most=False: 12)
    assert run._free() is None and run.side_by_side() == 2
    monkeypatch.setattr(run.machine, "threads", lambda most=False: 1)
    assert run.side_by_side() == 1
    monkeypatch.setattr(run.machine, "threads", lambda most=False: 12)
    (tmp_path / "meminfo").write_text("MemTotal: 8000000 kB\nMemAvailable:    2200000 kB\n")
    monkeypatch.setattr(run, "MEMINFO", tmp_path / "meminfo")
    assert run.side_by_side() == 3
    for name, held_ in (("memory.max", "900000000"), ("memory.current", "100000000")):
        (tmp_path / name).write_text(held_)
    monkeypatch.setattr(run, "CGROUP", tmp_path)
    assert run.side_by_side() == 1, "a container's own limit is the one that counts"


CHECKED = {
    "words over the closing card": (GOOD + "    stage.add(Text('Empty Hands', at=(80, 950), size=120, during=(clip.length - 1, None)))\n", "lie over each other"),
    "words nobody can read": (GOOD.replace('clip.color("band")))', 'clip.color("band")))\n    stage.add(Glow(at=(400, 900), size=2000, colour="#f6f1e7", strength=1.0))'), "cannot be read against what is behind them"),
    "words that come late": (GOOD.replace("1200)))", "1200), during=(1.5, None)))"), "come or light later than they are said"),
    "a design that remembers": (GOOD + "    seen = []\n    @stage.paint\n    def it(canvas, t):\n        seen.append(t)\n        canvas.disc(540, 1000, 20 * len(seen), '#804020')\n", "comes out different"),
}


@pytest.mark.parametrize("name", CHECKED)
def test_what_a_program_can_see_is_said(tmp_path, name):
    body, said = CHECKED[name]
    got = looked(tmp_path, body)
    assert any(said in line for line in got["faults"]), got


TOLD = {
    "buttons": (GOOD.replace("(80, 600, 960, 1200)", "(80, 1500, 960, 1800)"), "stand at the foot, where the apps lay their own"),
    "name": (GOOD.replace("Text(clip.church, at=(80, 300), size=40), ", ""), "the church's name, \u201cGrace Chapel\u201d, is not on it anywhere"),
    "title": (GOOD.replace(", Text(clip.title, at=(80, 1400), size=40)", ""), "the sermon's title, \u201cEmpty Hands\u201d, is not on it anywhere"),
    "small": (GOOD.replace("1200))", "1200), size=40, least=40)"), "set in 40 pixels. Under 54 is hard to read"),
    "long": (GOOD.replace(HEAD, HEAD + "    stage.after = 15\n"), "Facebook takes no Reel over 90"),
}


@pytest.mark.parametrize("about", TOLD)
def test_what_a_church_may_want_is_told_and_not_refused(tmp_path, about):
    body, said = TOLD[about]
    more = {"length": 80.0} if about == "long" else {}
    got = looked(tmp_path, body, **more)
    assert got["faults"] == [] and list(got["tell"]) == [about] and any(said in line for line in got["tell"][about]), got


@pytest.mark.parametrize("word, touches", [("gypsy", True), ("Hands", False)])
def test_a_large_line_whose_letters_stand_on_a_small_one_is_told(tmp_path, word, touches):
    """The foot of a large line was left out of the look, and a whole small line is no higher than that."""
    body = HEAD + f"""    stage.add(Ground(clip.color("band")))
    stage.add(Words(box=(80, 600, 960, 1200)), Text(clip.church, at=(80, 300), size=40))
    stage.add(Text(clip.title, at=(80, 1400), size=40), Text({word!r}, at=(80, 1358), size=130))
"""
    got = looked(tmp_path, body)
    assert ("touch" in got["tell"]) is touches and got["faults"] == [], got
    if touches:
        assert "\u201cgypsy\u201d stands on \u201cEmpty Hands\u201d" in got["tell"]["touch"][0]


def test_a_few_moments_asked_for_say_what_cannot_be_read_there(tmp_path):
    path = tmp_path / "clip.py"
    path.write_text(GOOD + "    stage.add(Text('Empty Hands', at=(80, 900), size=60, colour='#2a2622', during=(clip.length + 0.4, None)))\n", encoding="utf-8")
    given = held()
    seen = run.look(path, given, times=[1.0, given["length"] + 2.5], every=0)
    got = checks.of_moments(seen, given, rules())
    assert seen.partly and len(got["faults"]) == 1 and "\u201cEmpty Hands\u201d cannot be read against what is behind it" in got["faults"][0], got


def test_a_lit_picture_is_the_same_mixed_before_it_is_moved_or_after():
    from PIL import Image

    chance = np.random.default_rng(3)
    picture = Image.fromarray(chance.integers(0, 255, (60, 90, 3), dtype=np.uint8)).resize((2400, 2200), Image.BICUBIC)
    from kit.stage import Clip

    clip = Clip(held())
    seen = []
    for lit in (0.0, 0.5, 1.0):
        part = parts.Picture(picture, start=(0.4, 0.5, 1.03), end=(0.6, 0.5, 1.2), lit=lit)
        part.clip = clip
        part.ready(clip, None)
        seen.append(np.asarray(part._view(1.3, lit), np.float32))
    assert seen[0].shape == (1920, 1080, 3) and abs(seen[0] - seen[2]).mean() > 5
    assert abs(seen[1] - (seen[0] + seen[2]) / 2).max() < 3


def test_words_out_of_the_picture_are_refused(tmp_path):
    got = looked(tmp_path, GOOD + "    stage.add(Text('Empty Hands', at=(900, 1250), size=90, wide=2000))\n")
    assert any("runs out of the picture" in line for line in got["faults"]), got


def test_notes_and_words_of_its_own(tmp_path):
    got = looked(tmp_path, GOOD + "    stage.add(Stroke([(60, 1385), (900, 1385)], 3, '#445566'), Text('Listen again', at=(80, 1450), size=40))\n", quiet=[[0.7, 0.9]])
    assert got["faults"] == [] and got["standing"] == ["Listen", "again"]
    assert any("runs through \u201cEmpty Hands\u201d" in n for n in got["notes"]) and any("begins in a silence" in n and "\u201ca\u201d" in n for n in got["notes"])
    assert "it draws words the church did not approve" in " ".join(checks.check(run.look(tmp_path / "clip.py", held()), held(), rules(), approved=set())["faults"])


# The whole of it --------------------------------------------------------------------------------------------


def a_voice(path, seconds: float) -> None:
    with wave.open(str(path), "wb") as out:
        out.setnchannels(2)
        out.setsampwidth(2)
        out.setframerate(48000)
        out.writeframes(b"".join(struct.pack("<hh", *[int(9000 * math.sin(n / 40) * (1 if n % 24000 < 15000 else 0))] * 2) for n in range(int(seconds * 48000))))


@needs_ffmpeg
def test_a_clip_goes_on_where_it_was_stopped(tmp_path, monkeypatch):
    from kit import media

    (tmp_path / "clip.py").write_text(HEAD + "    stage.after = 0.6\n" + GOOD.removeprefix(HEAD), encoding="utf-8")
    monkeypatch.setattr(run, "PIECE", 1.5)
    monkeypatch.setattr(run, "side_by_side", lambda: 2)
    given = held()
    a_voice(tmp_path / "sound.wav", given["length"])
    given["voice"] = run.loudness(tmp_path / "sound.wav", given["length"])
    assert max(given["voice"]) > 0.8
    asked, ask = [], run.Worker.ask

    def stops(self, told=None, **what):
        if what["do"] == "part":
            asked.append(what["first"])
            if len(asked) == 2:
                raise KeyboardInterrupt
        return ask(self, told, **what)

    said: list = []
    how = {"sound": tmp_path / "sound.wav", "say": said.append, "cover": tmp_path / "cover.jpg"}
    monkeypatch.setattr(run, "side_by_side", lambda: 1)
    monkeypatch.setattr(run.Worker, "ask", stops)
    with pytest.raises(KeyboardInterrupt):
        run.draw(tmp_path / "clip.py", given, tmp_path / "out.mp4", tmp_path / "work", **how)
    assert not (tmp_path / "out.mp4").exists() and len(list((tmp_path / "work").glob("pieces-*/*.mp4"))) == 1
    asked.append("again")
    whole = run.draw(tmp_path / "clip.py", given, tmp_path / "out.mp4", tmp_path / "work", **how)
    assert asked[asked.index("again") + 1] == 45 and any("1 of its 3 pieces are there from before" in line for line in said)
    made = media.probe(whole.video)
    assert (made["width"], made["height"]) == (1080, 1920) and abs(made["duration"] - given["length"] - 0.6) < 0.1
    assert (tmp_path / "cover.jpg").is_file() and not list((tmp_path / "work").glob("pieces-*"))
    assert run.moving(whole.video, tmp_path / "it.webp").stat().st_size > 5000


@needs_ffmpeg
def test_a_picture_of_a_video_is_the_same_looked_up_or_read_through_to(tmp_path):
    from kit import media
    from kit.stage.film import Reader

    media.ffmpeg("-f", "lavfi", "-i", "testsrc2=s=108x192:r=30:d=4", "-c:v", "libx264", "-bf", "3", "-g", "50", "-pix_fmt", "yuv420p", tmp_path / "v.mp4")
    through = Reader(str(tmp_path / "v.mp4"), 108, 192, 30, 4.0)
    every = [through.frame(n / 30).tobytes() for n in range(100)]
    assert len(set(every)) == 100
    for n in (0, 1, 49, 50, 51, 99):
        assert Reader(str(tmp_path / "v.mp4"), 108, 192, 30, 4.0).frame(n / 30).tobytes() == every[n]
    assert through.frame(20 / 30).tobytes() == every[20] and through.frame(9.0).shape == (192, 108, 3)


@needs_ffmpeg
def test_a_video_that_cannot_be_read_just_now_is_tried_again_and_says_why(tmp_path, monkeypatch):
    from kit import media
    from kit.stage import film

    monkeypatch.setattr(film.time, "sleep", lambda seconds: None)
    (tmp_path / "no.mp4").write_bytes(b"this is no video")
    with pytest.raises(media.MediaError, match="(?s)ffmpeg failed: .*Invalid data"):
        film.Reader(str(tmp_path / "no.mp4"), 108, 192, 30, 2.0).frame(0.0)
    media.ffmpeg("-f", "lavfi", "-i", "testsrc2=s=108x192:r=30:d=2", "-c:v", "libx264", "-pix_fmt", "yuv420p", tmp_path / "v.mp4")
    opened, open_ = [], media.film_from
    monkeypatch.setattr(media, "film_from", lambda video, *how: opened.append(1) or open_(tmp_path / "no.mp4" if len(opened) == 1 else video, *how))
    assert film.Reader(str(tmp_path / "v.mp4"), 108, 192, 30, 2.0).frame(1.9).shape == (192, 108, 3) and len(opened) == 2


# As an item of the church's look --------------------------------------------------------------------------------


DESIGN = '[colors]\naccent = "#8a2f2f"\nband = "#1d2a3a"\nband-text = "#f4efe6"\n[fonts]\ndisplay = "EB Garamond"\nbody = "Figtree"\n[clip]\nway = "template"\n'


@pytest.fixture
def short(monkeypatch):
    """Two short samples: what takes time in the kit's own has nothing to do with these tests."""
    def of(church):
        __import__("kit.design.clips")
        made = church.design.clips
        two = {n: {"name": n, "made_up": True, "art": [], "clip": {"title": "A gift", "length": 3.8, "phrases": SAID}, "sermon": {"title": t, "passage": p, "speaker": s, "date": "2027-01-10", "series": ""}}
               for n, t, p, s in (("plain", "Empty Hands", "Ephesians 2:1\u201310", "Ruth Cole"), ("bare", "Wait", "", ""), ("long", "Empty Hands and Full Barns", "Luke 12", "Ruth Cole"))}
        monkeypatch.setattr(made, "samples", lambda: dict(two))
    return of


def a_clip(church) -> str:
    church.write("data/sermons/2027-01-10-empty-hands.json", json.dumps({"id": "2027-01-10-empty-hands", "type": "sermon", "title": "Empty Hands", "date": "2027-01-10", "speaker": "Ruth Cole", "passage": "Ephesians 2:1\u201310"}))
    church.write("data/clips/2027-01-10-a-gift.json", json.dumps({"id": "2027-01-10-a-gift", "type": "clip", "sermon": "2027-01-10-empty-hands", "title": "A gift", "stretch": {"start": 10.0, "end": 13.8}, "timed_words": SAID}))
    record = church.records.read("clip/2027-01-10-a-gift")
    folder = church.records.work_folder(record)
    folder.mkdir(parents=True, exist_ok=True)
    a_voice(folder / "sound.wav", 3.8)
    conftest.put_file(record, "sound", {"file": "sound.wav"})
    church.records.save(record)
    return "clip/2027-01-10-a-gift"


def test_a_clip_is_designed_once_approved_and_changed(church, short, capsys):
    church.write("design/design.toml", DESIGN)
    short(church)
    code, said = church.kit("design", "start", "clip", capsys=capsys)
    assert code == 0 and (church.home / "design/templates/clip.py").is_file(), said
    code, said = church.kit("design", "show", "clip", capsys=capsys)
    assert code == 0 and "No faults" in said and "approve clip" in said, said
    code, said = church.kit("design", "approve", "clip", "--by", "the pastor", capsys=capsys)
    assert code == 0 and "Approved: the clip" in said, said
    lock = church.design.lock
    assert lock.holds("clip") == (True, "")
    path = church.home / "design/templates/clip.py"
    path.write_text(path.read_text(encoding="utf-8") + "# only a word to whoever reads this\n", encoding="utf-8")
    assert lock.holds("clip")[0], "the yes was to the pictures, and they are the same"
    path.write_text(path.read_text(encoding="utf-8").replace("size=138", "size=90"), encoding="utf-8")
    assert not lock.holds("clip")[0]
    made = lock.make("clip", church.design.engine.samples("clip")["bare"])
    assert made.which == "instead" and "is not what the pastor said yes to" in made.said("clip")


def test_what_a_yes_was_given_with_is_not_told_again(church, short, capsys):
    church.write("design/design.toml", DESIGN)
    short(church)
    church.write("design/templates/clip.py", GOOD.replace(", Text(clip.title, at=(80, 1400), size=40)", ""))
    code, said = church.kit("design", "show", "clip", capsys=capsys)
    assert code == 0 and "FOR WHOEVER SAYS YES: the sermon's title" in said, said
    lock, week = church.design.lock, church.design.engine.samples("clip")["plain"]
    assert church.kit("design", "approve", "clip", "--by", "the pastor", capsys=capsys)[0] == 0
    assert lock.read("clip")["told"] == ["title"]
    made = lock.make("clip", week)
    assert made.which == "own" and made.told() == []
    held_ = json.loads(church.read("design/approved/clip.json"))
    church.write("design/approved/clip.json", json.dumps({**held_, "told": []}))
    assert "the sermon's title" in lock.make("clip", week).told()[0]


CLIPS = 'title = "Clips"\non = "clip"\nexpects = ["sermon", "title", "stretch", "timed_words", "sound"]\n[steps.draw]\ntool = "make-clip"\n[steps.look]\npause = "Do you like this clip?"\nafter = ["draw"]\n'


@needs_ffmpeg
def test_a_clip_made_new_is_checked_drawn_and_joins_the_collection_at_its_yes(church, short, capsys):
    church.write("design/design.toml", DESIGN.replace('"template"', '"weekly"'))
    short(church)
    ref = a_clip(church)
    church.flow("clips", CLIPS)
    assert church.kit("join", "clips", ref, capsys=capsys)[0] == 0
    code, said = church.kit("do", ref, "draw", capsys=capsys)
    job = church.read(f"work/{ref}/draw/job.md")
    assert "Grace / is" not in job and "Grace is / a gift." in job and "kit design week clip" in job and "$" not in job, job
    assert church.kit("design", "week", "clip", ref, "--from", "blank", capsys=capsys)[0] == 0
    own = church.home / f"work/{ref}/design/clip/clip.py"
    good = own.read_text(encoding="utf-8")
    own.write_text(good.replace("on=ground, colour=words)", "on=ground, colour=ground, now=ground)"), encoding="utf-8")
    church.write(f"work/{ref}/draw/answer.md", "Words on a plain ground.")
    code, said = church.kit("do", ref, "draw", capsys=capsys)
    assert code != 0 and "cannot be read against what is behind them" in said, said
    low = good.replace("(80, 560, 960, 1300)", "(80, 1500, 960, 1850)")
    own.write_text(low.replace("def design(clip, stage):\n", "def design(clip, stage):\n    stage.after = 0.7\n"), encoding="utf-8")
    code, said = church.kit("design", "show", "clip", "--week", "a-gift", "--at", "0,1.2", capsys=capsys)
    assert code == 0 and "01.20s.jpg" in said and "These moments alone were drawn" in said and "No faults" not in said and "FOR WHOEVER" not in said, said
    code, said = church.kit("design", "show", "clip", "--week", "a-gift", capsys=capsys)
    assert code == 0 and "nothing was checked" not in said and "FOR WHOEVER SAYS YES: words that are said stand at the foot" in said, said
    code, said = church.kit("do", ref, "draw", capsys=capsys)
    assert code == 0 and "video: saved" in said and "cover: saved" in said, said
    code, said = church.kit("do", ref, "draw", capsys=capsys)
    assert code == 0 and "already done" in said and "--again" in said, said
    assert "where the apps lay their own" in church.kit("next", capsys=capsys)[1], "the person who is asked hears it"
    code, said = church.kit("pass", ref, "look", "--by", "the pastor", "--note", "good and still", capsys=capsys)
    assert code == 0, said
    kept = church.home / "design/collection/clip/2027-01-10-a-gift"
    about = json.loads((kept / "about.json").read_text(encoding="utf-8"))
    assert (kept / "clip.py").is_file() and (kept / "clip.jpg").is_file() and about["said"] == "good and still" and about["began_from"] == "blank"


@needs_ffmpeg
def test_words_go_over_a_video(church, short, tmp_path, capsys):
    from kit import media

    church.write("design/design.toml", DESIGN)
    short(church)
    ref = a_clip(church)
    media.ffmpeg("-f", "lavfi", "-i", "testsrc2=s=1080x1920:r=30:d=3.8", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", tmp_path / "upright.mp4")
    church.write("design/templates/clip.py", GOOD)  # a design for sound alone
    given = church.clips.material(church.records.read(ref))
    __import__("kit.stage.over")
    out = church.home / f"work/{ref}/cut/clip.mp4"
    out.parent.mkdir(parents=True)
    got = church.stage.over_video(tmp_path / "upright.mp4", given, out, say=lambda line: None)
    assert got["which"] == "instead" and "no part for the video" in got["tell"][0] and len(got["tell"]) == 1, got
    made = media.probe(out)
    assert made["kind"] == "video" and abs(made["duration"] - 7.0) < 0.2


@needs_ffmpeg
def test_a_design_is_looked_at_over_the_clips_own_picture_and_told_of_a_face(church, short, tmp_path, capsys, monkeypatch):
    """Before the whole is drawn. And one design serves all the clips of a sermon."""
    from kit import media

    church.write("design/design.toml", DESIGN)
    short(church)
    ref = a_clip(church)
    church.flow("filmed", 'title = "F"\non = "clip"\nexpects = ["stretch", "timed_words", "sound", "preacher"]\n[steps.cut]\ntool = "clip-from-video"\n')
    record = church.records.read(ref)
    record["preacher"] = [{"start": 0.0, "end": 3.8, "x": 0.5, "y": 0.3}]
    record.work["flows"] = {"filmed": {}}
    church.records.save(record)
    wide = tmp_path / "wide.mp4"
    media.ffmpeg("-f", "lavfi", "-i", "color=0x406020:s=640x360:r=24000/1001:d=16", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", wide)
    monkeypatch.setattr(church.clips, "source", lambda sermon, want, log, height=0: (wide, 0.0))
    monkeypatch.setattr(church.following, "_finders", lambda log: None)
    code, said = church.kit("design", "show", "clip", "--week", ref, "--at", "0.5,1.2", capsys=capsys)
    assert code == 0 and "the kit's plain one" in said, said
    from PIL import Image

    page = next((church.home / "work/design/clip/week").glob("*00.50s.jpg"))
    green = Image.open(page).getpixel((540, 300))
    assert green[1] > green[0] + 15 and green[1] > green[2] + 30, "the video itself is behind the words"
    code, said = church.kit("design", "week", "clip", "2027-01-10-empty-hands", "--all", "--from", "blank", capsys=capsys)
    shared = church.home / "work/2027-01-10-empty-hands/design/clip/clip.py"
    assert code == 0 and shared.is_file() and "Every clip of this sermon" in said, said
    shared.write_text(GOOD, encoding="utf-8")
    code, said = church.kit("design", "show", "clip", "--week", ref, "--at", "0.5", capsys=capsys)
    assert code != 0 and "no part for the video" in said, said
    shared.write_text(GOOD.replace('Ground(clip.color("band"))', "Footage()").replace("Words(", 'Words(on=clip.color("band"), '), encoding="utf-8")
    real = church.following.camera
    monkeypatch.setattr(church.following, "camera", lambda *a, **k: {**real(*a, **k), "faces": [[n / 5, 300, 700, 700, 1100] for n in range(20)]})
    code, said = church.kit("design", "show", "clip", "--week", ref, "--at", "0.5", capsys=capsys)
    assert "the design that this sermon's clips share" in said and "the words that are said lie over the preacher's face" in said, said
    assert church.design.commands.weeks_own(record, "clip") == shared and church.design.commands.weeks_own(record, "clip", shared=False) is None
    shared.unlink()
    # The step whole, from the command to the file.
    code, said = church.kit("do", ref, "cut", capsys=capsys)
    assert code == 0 and "video: saved" in said and "1080 by 1920" in said, said  # and where the face stands was handed on
    made = media.probe(church.records.file_of(church.records.read(ref), "video"))
    assert made["kind"] == "video" and abs(made["duration"] - 7.0) < 0.2 and church.records.file_of(church.records.read(ref), "cover")


def test_a_face_under_words_is_told_and_not_refused(tmp_path):
    body = HEAD + """    stage.add(Ground(clip.color("band")))
    stage.add(Words(box=(80, 1000, 960, 1300)))
    stage.add(Text(clip.church, at=(80, 300), size=40), Text(clip.title, at=(80, 1400), size=40))
"""
    faces = [[n / 5, 60, 240, 400, 600] for n in range(19)]
    got = looked(tmp_path, body, faces=faces)
    assert got["faults"] == [] and len(got["tell"]["face"]) == 1 and "\u201cGrace Chapel\u201d lies over the preacher's face" in got["tell"]["face"][0]
    assert "face" not in looked(tmp_path, body, faces=[[n / 5, 420, 340, 760, 700] for n in range(19)])["tell"]


def test_a_piece_the_machine_had_no_thread_for_is_drawn_by_another(tmp_path, monkeypatch):
    media = run.media  # the one that `run` knows, whatever other tests loaded since

    path, begun, tries = tmp_path / "clip.py", [], []
    path.write_text(GOOD, encoding="utf-8")
    monkeypatch.setattr(run, "WAIT", 0)

    class Drawer:
        def __init__(self, *_):
            begun.append(self)

        def ask(self, told=None, **what):
            tries.append(what["first"])
            if len(tries) in refused:
                raise media.crowded()
            open(what["to"], "w").close()

        def close(self):
            pass

    monkeypatch.setattr(run, "Worker", Drawer)
    pieces = [(n, n * 96, (n + 1) * 96) for n in range(5)]
    refused = {1, 2, 3}
    run._all([Drawer()], path, path, tmp_path, pieces, 3, lambda line: None, 480)
    assert len(list(tmp_path.glob("*.mp4"))) == 5, "each is drawn, by as many as there is room for"
    refused = set(range(1, 100))
    with pytest.raises(media.Crowded, match="too busy just now"):
        run._all([Drawer()], path, path, tmp_path, pieces, 3, lambda line: None, 480)


def test_a_long_look_is_shared_and_finds_the_same(tmp_path, monkeypatch):
    path = tmp_path / "clip.py"
    path.write_text(GOOD, encoding="utf-8")
    monkeypatch.setattr(run, "WORTH", 10 ** 9)
    alone = run.look(path, held(), times=[1.0], grounds=False)
    monkeypatch.setattr(run, "WORTH", 0)
    monkeypatch.setattr(run, "side_by_side", lambda: 3)
    begun, real = [], run.Worker
    monkeypatch.setattr(run, "Worker", lambda *a: begun.append(real(*a)) or begun[-1])
    shared = run.look(path, held(), times=[1.0], grounds=False)
    same = lambda log: [{**m, "said": [{k: v for k, v in one.items() if k != "by"} for one in m["said"]]} for m in log]  # `by` is a name for that run alone
    assert len(begun) == 3 and same(shared.log) == same(alone.log) and [m["t"] for m in shared.log] == sorted(m["t"] for m in shared.log)
    assert all(worker.running.poll() is not None for worker in begun)
    begun.clear()
    path.write_text(GOOD + "\n\n_design = design\n\n\ndef design(clip, stage):\n    _design(clip, stage)\n\n    @stage.paint\n    def late(canvas, t):\n        assert t < 2.0, 'too far'\n", encoding="utf-8")
    with pytest.raises(run.Fault, match="too far"):
        run.look(path, held(), times=[1.0], grounds=False)
    assert all(worker.running.poll() is not None for worker in begun)


@pytest.mark.parametrize("name", ["plain", "classic", "modern", "magazine", "side-panel", "three-fold"])
def test_each_starting_point_holds_much_and_little(name):
    from kit.design import clips, engine, look
    from kit.design.commands import starts

    import tomllib

    folder = starts()[name]["folder"]
    own = look(said=tomllib.loads((folder / "design.toml").read_text(encoding="utf-8")))
    for sample in ("bare", "long"):
        drawn = clips.draw(engine.samples("clip")[sample], own, None, folder / "templates" / "clip.py")
        assert not drawn.seen.partly  # moments asked for by name are looked at by themselves
        got = clips.check(drawn, engine.rules("clip"))
        assert got["faults"] == [] and got["standing"] == [], (name, sample, got)


@needs_ffmpeg
@pytest.mark.parametrize("name", ["plain", "classic", "modern", "magazine", "side-panel", "three-fold"])
def test_no_starting_point_darkens_or_covers_the_face_of_a_preacher_filmed_close(name, tmp_path):
    """A face that fills the upper half, as a camera on the pulpit gives it."""
    import tomllib

    from kit import media
    from kit.design import clips, engine, look
    from kit.design.commands import starts

    folder, week = starts()[name]["folder"], engine.samples("clip")["from-video"]
    media.ffmpeg("-f", "lavfi", "-i", f"color=0xb09070:s=1080x1920:r=24:d={week['clip']['length']}", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", tmp_path / "up.mp4")
    box = (390, 150, 700, 620)
    week = {**week, "video": str(tmp_path / "up.mp4"), "faces": [[n / 5, *box] for n in range(int(week["clip"]["length"] * 5) + 1)]}
    own = look(said=tomllib.loads((folder / "design.toml").read_text(encoding="utf-8")))
    drawn = clips.draw(week, own, None, folder / "templates" / "clip.py")
    got = clips.check(drawn, engine.rules("clip"))
    assert got["faults"] == [] and "face" not in got["tell"], got
    page = np.asarray(drawn.seen.grounds[1].crop(box), np.int16)
    assert abs(page - np.array([0xb0, 0x90, 0x70])).max() < 14, "the picture is as it was filmed there"


def test_what_the_guide_shows_can_be_run(tmp_path):
    """Every piece of a design in docs/clips-look.md, put together as its reader would."""
    import re
    from pathlib import Path

    text = (Path(__file__).parent.parent / "docs" / "clips-look.md").read_text(encoding="utf-8")
    blocks = re.findall(r"```python\n(.*?)```", text, re.S)
    whole, drawn, either = (next(b for b in blocks if word in b) for word in ("def design", "@stage.paint", "clip.video"))
    said = [[[0.2, 0.6, "a"], [0.6, 1.0, "few"]], [[1.0, 1.6, "coins."]]]
    got = looked(tmp_path, whole + "\n" + drawn + "\n" + either, said=[said])
    assert got["faults"] == [], got
    shown = re.findall(r"`((?:Ground|Picture|Shade|Glow|Rays|Lamp|Sky|Stroke|Drawing|Mark|Text|Stack|Words|Page)\([^`]*\))`", text)
    names = {re.match(r"\w+", s)[0] for s in shown}
    assert len(names) >= 12
    for one in shown:  # each argument it names is one that the part takes
        import inspect

        part = getattr(__import__("kit.stage", fromlist=["it"]), re.match(r"\w+", one)[0])
        takes = {n for c in part.__mro__ if c is not object for n in inspect.signature(c.__init__).parameters}
        depth, given = 0, []
        for n, letter in enumerate(one[one.index("(") + 1:-1]):
            depth += (letter in "([{") - (letter in ")]}")
            given.append(letter if depth == 0 else " ")
        assert set(re.findall(r"(\w+)=", "".join(given))) <= takes, (one, takes)


@pytest.mark.parametrize("name", ["plain", "classic", "modern", "magazine", "side-panel", "three-fold", "blank"])
def test_each_starting_point_can_be_read_in_any_churchs_colours(name):
    """One church's band is black and another's is bone."""
    from test_design import PALETTES

    from kit.design import engine, look

    path = engine.BLANK / "clip.py" if name == "blank" else engine.STARTS / name / "templates" / "clip.py"
    for palette, colours in PALETTES.items():
        own = look(said={"colors": colours, "fonts": {"display": "EB Garamond", "body": "Figtree"}})
        given = held(passage="Psalm 34:8", speaker="Ruth Cole")
        given["look"] = {**given["look"], "colors": own["colors"], "dark": own["dark"]}
        got = checks.check(run.look(path, given, times=[1.1, 3.2, 6.5]), given, rules())
        assert got["faults"] == [], (name, palette, got["faults"])
