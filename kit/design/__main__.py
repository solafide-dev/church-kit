"""The commands of a church's design language. Run from the church's folder.

  ./kit design start [ITEM]       put the kit's plain design.toml and templates in design/, to change
  ./kit design start ITEM --again begin one item over from the plain one (yours is kept)
  ./kit design take FILE-OR-ADDRESS [--as NAME]   bring a font or a picture into design/fonts/ or design/art/
  ./kit design drop fonts/NAME    take one out (kept in design/dropped/, never deleted)
  ./kit design fonts              the church's fonts, by the names a template must use
  ./kit design show ITEM [SAMPLE] draw the item with the kit's samples, say what is wrong, and leave pictures to look at
                              ITEM may be `all`. For a card, --art PICTURE tries a picture of your own as well.
  ./kit design approve ITEM --by "the pastor"     record the church's yes; refused while anything is wrong
  ./kit design fill ITEM WEEK.json [--art PICTURE] [--out FOLDER]     a week, by code alone
  ./kit design status             what is approved, and whether it has changed since
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
import tomllib
from datetime import date
from pathlib import Path

from . import checks, engine
from .engine import HERE, ITEMS, Stop

SAMPLES = HERE / "samples"
THING = {"card": "card", "slides": "slide", "bulletin": "page"}


def samples(item: str) -> dict[str, dict]:
    if item == "card":
        out = {}
        for held in json.loads((SAMPLES / "cards.json").read_text(encoding="utf-8")):
            out[held["name"]] = {"sermon": held["sermon"], "art": str(SAMPLES / "art" / held["art"]) if held.get("art") else None}
        return out
    return {name: engine.week(SAMPLES / f"{name}.json") for name in ("plain", "full", "awkward")}


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()[:20]


def _files(at: Path, item: str) -> dict[str, str]:
    """What the look of an item hangs on, each with its mark."""
    folder = at / "design"
    paths = [folder / "templates" / f"{item}.typ", folder / "design.toml", *sorted((folder / "fonts").glob("*")), *sorted(p for p in (folder / "art").rglob("*") if p.is_file()),
             *sorted(p for p in (folder / "templates").glob("*") if p.suffix == ".typ" and p.stem not in ITEMS)]
    out = {str(p.relative_to(at)): _sha(p.read_bytes()) for p in paths if p.is_file()}
    out["the kit"] = _sha((HERE / "kit.typ").read_bytes() + (HERE / "engine.py").read_bytes())
    return out


def _picture_marks(drawn) -> list[str]:
    return [_sha(page.tobytes()) for page in drawn.pages]


def _shown(at: Path, item: str, only: str | None = None, save: bool = True, quiet: bool = False, art: str | None = None) -> tuple[int, dict, dict]:
    """Draw every sample and check it. The faults counted, each sample's pictures' marks, and
    the words that are the template's own."""
    rules = engine.rules(item)
    out = at / "work" / "show" / item
    if save:
        out.mkdir(parents=True, exist_ok=True)
        for old in out.glob("*.png"):
            if only is None or old.name.startswith(only):
                old.unlink()
    say = (lambda *a: None) if quiet else print
    found = samples(item)
    if only and only not in found:
        raise Stop(f"There is no sample {only!r} for the {item}. There are: {', '.join(found)}.")
    wrong, marks, standing, reads, cards, where_seen = 0, {}, [], {}, [], {}
    from concurrent.futures import ThreadPoolExecutor

    def one(pair):
        name, week = pair
        try:
            drawn = engine.draw(at, item, week)
            own = engine.own_words(at, item, week)
        except Stop as err:
            return name, None, str(err.code if isinstance(err.code, str) else err), None
        return name, drawn, checks.check(drawn, rules, at / "design", own=own), own

    chosen = [(name, week) for name, week in found.items() if not only or name == only]
    if art:
        chosen = [(f"{name}-yours", {**week, "art": art}) for name, week in chosen[:2]] + chosen
    with ThreadPoolExecutor(3) as pool:
        done = list(pool.map(one, chosen))
    for name, drawn, result, own in done:
        if drawn is None:
            say(f"\n== {name}: NOT DRAWN\n  FAULT: {result}")
            wrong += 1
            continue
        if not name.endswith("-yours"):
            marks[name] = _picture_marks(drawn)
        for word in own:
            standing.append(word)
            where_seen.setdefault(word, name)
        reads[name] = result["read"]
        size = f", type {drawn.size:g} points" if drawn.size else ""
        say(f"\n== {name}: {result['pages']} {THING[item]}{'s' if result['pages'] != 1 else ''}{size}; {len(result['faults'])} fault{'s' if len(result['faults']) != 1 else ''}")
        for line in result["faults"]:
            say(f"  FAULT: {line}")
        for line in result["notes"]:
            say(f"  note: {line}")
        wrong += len(result["faults"])
        if save:
            for n, page in enumerate(drawn.pages, 1):
                page.save(out / f"{name}-{n:02d}.png", compress_level=1)
            if item == "card":
                cards.append((name, drawn.pages[0]))
            else:
                names = [str(n) for n in range(1, len(drawn.pages) + 1)]
                engine.sheet(drawn.pages, 4, 480 if item == "slides" else 400, names).save(out / f"{name}.png")
                say(f"  look at: {out / (name + '.png')} (all of it, small) and {out}/{name}-NN.png (each {THING[item]}, full size)")
    if save and cards:
        engine.sheet([c[1] for c in cards], 2, 800, [c[0] for c in cards]).save(out / "all.png")
        say(f"\n  look at: {out / 'all.png'} (all of them, small) and {out}/<sample>-01.png (each card, full size); and each card 320 wide, as a list shows it: {out / 'small.png'}")
        engine.sheet([c[1] for c in cards], len(cards), 320, [c[0] for c in cards]).save(out / "small.png")
    if not only:
        alone = checks.labels_alone(reads)
        for line in alone:
            say(f"\n  FAULT: {line}")
        wrong += len(alone)
    standing = list(dict.fromkeys(standing))
    if standing and not quiet:
        say("\nWords the template draws that are not the week's data (the church is shown these at its yes, and no others may appear after it):\n  "
            + ", ".join(f"{w} (first in {where_seen[w]})" for w in standing))
    say(f"\n{'Nothing is wrong that a program can see. Now look at every picture yourself.' if not wrong else f'{wrong} fault' + ('s' if wrong != 1 else '') + ' to put right.'}")
    return wrong, marks, {"standing": standing}


def cmd_start(at: Path, args) -> int:
    folder = at / "design"
    for name in ("templates", "fonts", "art", "liked"):
        (folder / name).mkdir(parents=True, exist_ok=True)
    made = []
    if not (folder / "design.toml").exists():
        shutil.copy(HERE / "plain" / "design.toml", folder / "design.toml")
        made.append("design/design.toml")
    if not any(p.suffix.lower() in (".ttf", ".otf") for p in (folder / "fonts").glob("*")):
        for font in sorted((HERE.parent.parent / "tools" / "make-bulletin" / "fonts").glob("*")):
            shutil.copy(font, folder / "fonts" / font.name)
            made.append(f"design/fonts/{font.name}")
    for item in ([args.item] if args.item else ITEMS):
        target = folder / "templates" / f"{item}.typ"
        if target.exists() and args.again and args.item:
            kept = folder / "dropped"
            kept.mkdir(exist_ok=True)
            shutil.move(str(target), str(kept / f"{item}.typ"))
            shutil.copy(HERE / "plain" / f"{item}.typ", target)
            made.append(f"design/templates/{item}.typ, plain again (yours is kept in design/dropped/)")
        elif target.exists():
            print(f"design/templates/{item}.typ is there already, and is left as it is. To begin it over: ./kit design start {item} --again")
        else:
            shutil.copy(HERE / "plain" / f"{item}.typ", target)
            made.append(f"design/templates/{item}.typ")
    for name, text in (("language.md", LANGUAGE), ("notes.md", NOTES)):
        if not (folder / name).exists():
            (folder / name).write_text(text, encoding="utf-8")
            made.append(f"design/{name}")
    print("Made: " + ", ".join(made) if made else "Nothing was missing.")
    return 0


LANGUAGE = """# How this church looks

For people and for models. Programs do not read this file: what a program needs is in
design.toml and the templates. Keep it short enough to read every time.

## In a few sentences

(The look in words: what it should feel like, and what it must never be.)

## What the church said

(Newest first. Each with its date and who said it, in their own words where you can.)

## Settled

(What follows from that: colours, letters, where things go, what pictures suit. Name the
colour and the font as design.toml does.)

## Each week's picture

(For whoever makes the card's picture: what it shows, in what manner, what is never in it.)
"""

NOTES = """# Notes to myself

For the agent. What I tried, what the checks said, what I would do differently, how each
template is put together. Newest first.
"""


def cmd_take(at: Path, args) -> int:
    """Bring a font or a picture into the design folder: from a file, or from an address."""
    import urllib.request

    source = args.source
    name = args.name or source.rstrip("/").split("/")[-1].split("?")[0]
    kind = "fonts" if name.lower().endswith((".ttf", ".otf")) or "licen" in name.lower() or name.upper().startswith("OFL") else "art"
    if Path(name).name != name or not name:
        raise Stop("Give the file a plain name with --as.")
    target = at / "design" / kind / name
    target.parent.mkdir(parents=True, exist_ok=True)
    if source.startswith(("http://", "https://")):
        if not source.startswith("https://"):
            raise Stop("Only an https address is fetched.")
        try:
            data = urllib.request.urlopen(urllib.request.Request(source, headers={"User-Agent": "church-kit"}), timeout=60).read()
        except Exception as err:
            raise Stop(f"That address could not be fetched: {err}")
        target.write_bytes(data)
    else:
        path = Path(_from_here(source))
        if not path.is_file():
            raise Stop(f"There is no file {path}.")
        shutil.copy(path, target)
    print(f"Put in design/{kind}/{name}." + (" `./kit design fonts` says what it is called. Keep its licence beside it." if kind == "fonts" else
                                             " Write where it is from, and its licence, in design/art/sources.md."))
    return 0


def cmd_drop(at: Path, args) -> int:
    """Take a font or a picture out of the design folder. It is kept in design/dropped/, not deleted."""
    path = (at / "design" / args.file.removeprefix("design/")).resolve()
    if not path.is_file() or path.parent.name not in ("fonts", "art") or path.parent.parent != (at / "design").resolve():
        raise Stop("Only a file of design/fonts/ or design/art/ is taken out: ./kit design drop fonts/NAME.ttf")
    kept = at / "design" / "dropped"
    kept.mkdir(exist_ok=True)
    shutil.move(str(path), str(kept / path.name))
    print(f"Taken out: {args.file}. It is kept in design/dropped/, which nothing reads.")
    return 0


def cmd_fonts(at: Path, args) -> int:
    _, families, wrong = checks.church_fonts(at / "design" / "fonts")
    import typst

    held: dict = {}
    for info in typst.Fonts(include_system_fonts=False, include_embedded_fonts=False, font_paths=[str(at / "design" / "fonts")]).fonts():
        held.setdefault(info.family, set()).add(f"{info.weight}{' italic' if 'talic' in str(info.style) else ''}")
    for family in families:
        print(f'"{family}": {", ".join(sorted(held.get(family, ["?"])))}')
    if not families:
        print("design/fonts/ has no fonts.")
    for line in wrong:
        print(f"FAULT: {line}")
    print("\nA template can draw in these and in no others. Weights: 400 is regular, 700 is bold. Asking for a weight a font has no file for gives the nearest, or a faked bold.")
    return 0


def cmd_show(at: Path, args) -> int:
    if args.art and args.item != "card":
        raise Stop("--art is a picture to try behind the card.")
    wrong = 0
    for item in (ITEMS if args.item == "all" else [args.item]):
        if args.item == "all":
            print(f"\n######## {item}")
        wrong += _shown(at, item, args.sample, art=_from_here(args.art) if args.art else None)[0]
    return 1 if wrong else 0


def _from_here(path: str) -> str:
    """A path as the person typed it, from the folder they were in."""
    import os

    return str((Path(os.environ.get("KIT_FROM", ".")) / path).resolve())


def cmd_approve(at: Path, args) -> int:
    wrong, marks, more = _shown(at, args.item)
    if wrong:
        raise Stop(f"\nNot approved: the {args.item} has faults. Put them right, show the church the pictures again, and then record its yes.")
    folder = at / "design" / "approved"
    folder.mkdir(exist_ok=True)
    lock = {"item": args.item, "by": args.by, "on": date.today().isoformat(), "files": _files(at, args.item), "pictures": marks, "words": sorted({checks.fold(w) for w in more["standing"]}),
            "words_as_drawn": more["standing"]}
    (folder / f"{args.item}.json").write_text(json.dumps(lock, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"\nApproved: the {args.item}, by {args.by}, today. From now on `./kit design fill {args.item}` draws it by code, and stops if anything it hangs on has changed.")
    return 0


def _locked(at: Path, item: str) -> dict:
    path = at / "design" / "approved" / f"{item}.json"
    if not path.exists():
        raise Stop(f"The church has not said yes to the {item}. Show it (./kit design show {item}), ask, and record the yes: ./kit design approve {item} --by \"...\"")
    lock = json.loads(path.read_text(encoding="utf-8"))
    now = _files(at, item)
    changed = sorted(k for k in {*now, *lock["files"]} if now.get(k) != lock["files"].get(k))
    if not changed:
        return lock
    # Something it hangs on changed. The yes was to the pictures: if they are the same to the last dot, it holds.
    wrong, marks, _ = _shown(at, item, save=False, quiet=True)
    if not wrong and marks == lock["pictures"]:
        return lock
    raise Stop(f"The {item} is not what {lock['by']} said yes to on {lock['on']}: {', '.join(changed)} changed since, and it now draws differently. Nothing is made from it. "
               f"Show the church what it looks like now (./kit design show {item}) and record its yes again, or put back what was changed.")


def cmd_fill(at: Path, args) -> int:
    item = args.item
    lock = _locked(at, item)
    week = engine.week(Path(_from_here(args.week)))
    if args.art:
        week["art"] = _from_here(args.art)
    if item == "card" and (engine.design(at).get("card") or {}).get("art", "weekly") == "weekly" and not week.get("art"):
        raise Stop("This church's card has a new picture each week, and none was given: --art PICTURE")
    out = Path(_from_here(args.out)) if args.out else at / "work" / "weeks" / Path(args.week).stem
    out.mkdir(parents=True, exist_ok=True)
    drawn = engine.draw(at, item, week)
    result = checks.check(drawn, engine.rules(item), at / "design", approved=set(lock["words"]), own=engine.own_words(at, item, week))
    if result["faults"]:
        print(f"STOPPED: this week's {item} is not right in the church's design, so it is held back.")
        for line in result["faults"]:
            print(f"  FAULT: {line}")
        _save(drawn, out / "held-back", item)
        plain = engine.draw(at, item, week, plain=True)
        _save(plain, out, item)
        for line in checks.check(plain, engine.rules(item), HERE.parent.parent / "tools" / "make-bulletin")["faults"]:
            if "not one of the church's fonts" not in line:
                print(f"  THE PLAIN ONE TOO: {line}")
        print(f"What the church's design drew is in {out / 'held-back'}, to look at. The kit's plain {item} is in {out} in its place, so that Sunday has one. "
              + ("For a card, another picture may be all it needs. " if item == "card" else "")
              + "Tell the church. To change the design is to design again: the church sees it and says yes.")
        return 2
    _save(drawn, out, item)
    for line in result["notes"]:
        print(f"  note: {line}")
    print(f"Made this week's {item} in {out}: {result['pages']} {THING[item]}{'s' if result['pages'] != 1 else ''}, as approved by {lock['by']} on {lock['on']}.")
    return 0


def _save(drawn, out: Path, item: str) -> None:
    out.mkdir(parents=True, exist_ok=True)
    for old in [*out.glob(f"{item}*.png"), *out.glob(f"{item}*.pdf")]:
        old.unlink()
    if item == "card":
        drawn.pages[0].save(out / "card.png")
        return
    for n, page in enumerate(drawn.pages, 1):
        page.save(out / f"{item}-{n:02d}.png", compress_level=1)
    engine.sheet(drawn.pages, 4, 480 if item == "slides" else 400, [str(n) for n in range(1, len(drawn.pages) + 1)]).save(out / f"{item}-sheet.png")
    if item == "bulletin":
        (out / "bulletin.pdf").write_bytes(drawn.pdf)


def cmd_status(at: Path, args) -> int:
    for item in ITEMS:
        path = at / "design" / "approved" / f"{item}.json"
        if not (at / "design" / "templates" / f"{item}.typ").exists():
            print(f"{item:9} not begun")
        elif not path.exists():
            print(f"{item:9} being designed; the church has not said yes")
        else:
            lock = json.loads(path.read_text(encoding="utf-8"))
            try:
                _locked(at, item)
                print(f"{item:9} approved by {lock['by']} on {lock['on']}; filled by code")
            except Stop:
                print(f"{item:9} CHANGED since {lock['by']} said yes on {lock['on']}; nothing is made from it until the church says yes again")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(prog="./kit design", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--at", default=".", help=argparse.SUPPRESS)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("start"); p.add_argument("item", nargs="?", choices=ITEMS); p.add_argument("--again", action="store_true"); p.set_defaults(run=cmd_start)
    p = sub.add_parser("take"); p.add_argument("source"); p.add_argument("--as", dest="name"); p.set_defaults(run=cmd_take)
    p = sub.add_parser("drop"); p.add_argument("file"); p.set_defaults(run=cmd_drop)
    p = sub.add_parser("fonts"); p.set_defaults(run=cmd_fonts)
    p = sub.add_parser("show"); p.add_argument("item", choices=[*ITEMS, "all"]); p.add_argument("sample", nargs="?"); p.add_argument("--art"); p.set_defaults(run=cmd_show)
    p = sub.add_parser("approve"); p.add_argument("item", choices=ITEMS); p.add_argument("--by", required=True); p.set_defaults(run=cmd_approve)
    p = sub.add_parser("fill"); p.add_argument("item", choices=ITEMS); p.add_argument("week"); p.add_argument("--art"); p.add_argument("--out"); p.set_defaults(run=cmd_fill)
    p = sub.add_parser("status"); p.set_defaults(run=cmd_status)
    args = parser.parse_args()
    at = Path(args.at).resolve()
    if not (at / "church.toml").exists():
        raise Stop(f"{at} is not a church's folder: it has no church.toml.")
    return args.run(at, args)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Stop as err:
        print(err.code if isinstance(err.code, str) else err, file=sys.stderr)
        sys.exit(1)
