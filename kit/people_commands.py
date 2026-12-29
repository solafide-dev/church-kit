"""The commands about people: who is written down, whom to ask at a pause and what they said, and
the word of somebody who may for what was changed. `kit.cli` puts them on the command line."""

from __future__ import annotations

import re
import argparse
from pathlib import Path

from . import agreed, aside, asking, contracts, days, flows, history, people, question, records, runner, who_may
from .people import KIND


def add(sub, sermon, step_of) -> None:
    """`sermon` and `step_of` find a sermon, and a step in a flow it is on, as every command does."""
    p = sub.add_parser("people", help="the church's people: their titles, and how they are reached")
    parts = p.add_subparsers(dest="part", metavar="PART")
    p.set_defaults(run=cmd_people, part=None)

    def ways(q):
        q.add_argument("--title", action="append", default=[], help="what they are in the church, such as elder; once for each")
        q.add_argument("--email", help="short for --reach email=ADDRESS")
        q.add_argument("--reach", action="append", default=[], metavar="WAY=WHERE", help="how they are reached, the way to try first standing first: chat, email=ADDRESS, muse-network=NAME")
        q.add_argument("--at-once", action="store_true", help="ask them by all of their ways at the same time, and take the answer from whichever they use")
        q.add_argument("--also", action="append", default=[], metavar="NAME", help="another name the church writes them by, as a sermon's speaker or in who serves")

    def word(q):
        q.add_argument("--by", default="", metavar="WHO", help="who asked you for this, where they may: it is their yes too, and counts at once")
        q.add_argument("--way", default="", help="the way they asked by: chat, email, ...")
        q.add_argument("--words", default="", help="what they wrote, word for word")

    q = parts.add_parser("add", help="write somebody down")
    q.add_argument("name")
    ways(q)
    word(q)
    q.add_argument("--owner", action="store_true", help="whoever writes in your own chat is this person")
    q.add_argument("--private", action="store_true", help="you opened the church's repository where nobody was signed in, and it was not to be seen")
    q = parts.add_parser("change", help="change somebody's titles, ways or names")
    q.add_argument("who")
    ways(q)
    word(q)
    q.add_argument("--owner", action="store_true", help="whoever writes in your own chat is this person, and nobody else")
    q.add_argument("--name", help="what they are called now")
    q.add_argument("--no-title", action="append", default=[], metavar="TITLE", help="a title they no longer have")
    q.add_argument("--no-reach", action="append", default=[], metavar="WAY", help="a way they are no longer reached by")
    q.add_argument("--no-also", action="append", default=[], metavar="NAME")
    q.add_argument("--one-by-one", action="store_true", help="ask them by one way after the other again")
    q = parts.add_parser("show", help="one person, with where they are reached; for the agent's eyes, and for no note or log")
    q.add_argument("who")
    q = parts.add_parser("hello", help="try how somebody is reached: a short message to send by each way, and that they answered it")
    q.add_argument("who")
    q.add_argument("--way", default="", help="by this way alone")
    q.add_argument("--answered", default="", metavar="WAY", help="an answer from them came by this way, so it works")
    q = parts.add_parser("remove", help="take somebody off; what they said yes to stays as it was")
    q.add_argument("who")
    word(q)
    q = parts.add_parser("take-in", help="write down everybody on a list saved as a file (.csv), with the columns Name, and if you have them Title and Email")
    q.add_argument("file")
    q = parts.add_parser("everyone", help="read the church's list from where it is kept (`from` in config/people.toml), and keep nothing of it")
    q.add_argument("words", nargs="*", help="only those whose name has these words, with where they are reached")
    q = parts.add_parser("admin", help="the church's first admin; or one in the place of an admin who has gone, which takes nobody's word and is written in agent/decisions.md")
    q.add_argument("who")
    q.add_argument("--instead-of", metavar="WHO", help="the admin who has gone")
    q.add_argument("--why", default="", help="what happened, in a sentence")
    q.add_argument("--email", help="short for --reach email=ADDRESS")
    q.add_argument("--reach", action="append", default=[], metavar="WAY=WHERE")

    p = sub.add_parser("agree", help="what was changed in flows, settings, people and who may do what, and nobody who may has said yes to; with --by, their yes")
    _answer(p, required=False)
    p.add_argument("--only", default="", metavar="1,3", help="a yes to these alone, by the numbers they were shown with")
    p.add_argument("--refuse", default="", metavar="2", help="a no to these: what was changed is put back as it was")
    p.set_defaults(run=cmd_agree)
    p = sub.add_parser("asked", help="write down that you asked somebody at a pause, or for what is missing")
    p.add_argument("sermon")
    p.add_argument("step", nargs="?")
    p.add_argument("--missing", action="store_true", help="for what is missing, in place of a step")
    p.add_argument("--of", required=True, metavar="WHO")
    p.add_argument("--way", required=True)
    p.add_argument("--told", action="store_true", help="they may settle it, and were told that it waits")
    p.add_argument("--failed", default="", metavar="WHY", help="it could not be sent by this way, and why, in a few words")
    p.set_defaults(run=lambda args: cmd_asked(args, sermon, step_of))
    p = sub.add_parser("answer", help="write down what somebody answered at a pause, in their own words; it is passed when that is enough")
    p.add_argument("sermon")
    p.add_argument("said", nargs="+", metavar="STEP yes|no|unclear|found|settled")
    p.add_argument("--missing", action="store_true", help="an answer about what is missing, in place of a step: found, or unclear")
    p.add_argument("--seen", action="store_true", help="they have seen what changed since they were asked")
    _answer(p, required=True)
    p.set_defaults(run=lambda args: cmd_answer(args, sermon, step_of))
    p = sub.add_parser("may", help="whether somebody may do a thing, by config/who-may.toml; with nobody named, who may")
    p.add_argument("action")
    p.add_argument("--by", metavar="WHO")
    p.add_argument("--way", default="", help="the way their word came by")
    p.set_defaults(run=cmd_may)


def _answer(p, required: bool) -> None:
    p.add_argument("--by", required=required, metavar="WHO", help="whose word it is, as they are written down")
    p.add_argument("--way", required=required, default="", help="the way it came by: chat, email, ...")
    p.add_argument("--words", required=required, default="", help="only what they really wrote, word for word; a summary begins with \"Summary:\"")


def cmd_people(args) -> int:
    return {None: _list, "add": _add, "change": _change, "show": _show, "remove": _remove, "take-in": _take_in, "everyone": _everyone, "admin": _admin, "hello": _hello}[args.part](args)


FIRST = """Nobody is written down yet. Ask the person you are talking with, once: what name they go by, and how they like to be reached (this chat, email, Muse Network, or several at once).
They are the first admin, whose word counts for how things are set up:
  churchkit people add "NAME" --title admin --reach chat --email ADDRESS --at-once
If they would rather not, that is fine: write it in agent/decisions.md, and don't ask again. docs/people.md says what it is for."""
SHARED = "That looks like a shared inbox. Mention it to them once: anyone who reads it can answer as {name}. It is their choice."


def _what_next(record: dict) -> None:
    """After somebody was written down, or has a new way: what is still to be done, in the order it is done."""
    ref, name = record["id"], record["name"]
    if not record.get("reach"):
        print(f"There is no way to reach {name} yet, so nobody can ask them anything. Ask for it, and then: churchkit people change {ref} --email ADDRESS")
    if people.shared(record):
        print(SHARED.format(name=name))
    if new := people.untried(record):
        print(f"Nobody has seen an answer from {name} by {' or '.join(new)} yet. Try it before you count on it: churchkit people hello {ref}")


def _hello(args) -> int:
    with records.BOOKS:
        person = people.find(args.who)
        if not person.ways:
            waits = any(e.get("by") for e in person.record.get("reach", ()))
            raise SystemExit(f"{person.name or person.id} can't be written to yet: " + (f"an admin has to say yes to how they are reached first. {agreed.HOW}" if waits else f"no way to reach them is written down. churchkit people change {person.id} --email ADDRESS"))
        if args.answered:
            agreed.check_way(person, args.answered)
            people.heard(person, args.answered)
            left = people.untried(person.record)
            print(f"{person.name} can be reached by {args.answered}." + (f" Still to be tried: {', '.join(left)}" if left else ""))
            return 0
        if args.way:
            agreed.check_way(person, args.way)
    print(asking.hello(person, [args.way] if args.way else people.untried(person.record) or person.ways))
    return 0


def _reach(args) -> list[dict]:
    return [*(people.reach_of(r) for r in args.reach), *([{"by": "email", "at": args.email.strip()}] if args.email else [])]


def _list(args) -> int:
    here = people.all_records()
    if not here and (where := agreed.elsewhere()):
        print(where)
        return 0
    if not here:
        print(FIRST)
        return 0
    counted = {p.id: p for p in people.every()}
    with_title = [r for r in here if r.get("titles") or counted[r["id"]].titles]
    for record in with_title or here[:40]:
        print(f"{record['id']}: {record['name']}" + (f" ({', '.join(record['titles'])})" if record.get("titles") else "") + f", {people.Person('', '', reach=tuple((e['by'], '') for e in record.get('reach', ())), record=record).by_ways() or 'no way to reach them'}" + (f" (not tried yet: {', '.join(new)})" if (new := people.untried(record)) else "") + (". The owner: whoever writes in your own chat" if (it := agreed.owner()) and it.id == record["id"] else ""))
    if others := len(here) - len(with_title or here[:40]):
        print(f"and {others} more" + (" with no title" if with_title else ""))
    print("To show somebody who is who, and who gets asked what: churchkit map people")
    _what_waits()
    return 0


def _what_waits() -> None:
    if not agreed.begun():
        print("\nThe church has no admin yet, so nobody's titles count. The first: churchkit people admin NAME")
    elif waits := agreed.in_short():
        print("\n" + "\n".join(waits))


def first_line() -> str:
    """What is said when somebody is written down, and by `churchkit check`, while nobody is named for approving."""
    return ("nobody is named for approving yet, so a pause that names nobody is passed as before. To name them, in config/who-may.toml: "
            "approve = { title = \"elder\" }")


def _add(args) -> int:
    reach = _reach(args)
    check_word(args.by, args.way, args.words, "change_people")
    with records.BOOKS:
        first = not agreed.begun()
        if first and not people.any_here():
            rules = who_may.table(who_may.written())
            if not reach or not agreed.among(people.Person("", args.name, tuple(args.title)), rules.whose("change_this"), rules):
                raise SystemExit("The first person to be written down is the church's admin, with a way to reach them, since every change after that takes the word of one: "
                                 f"churchkit people add \"{args.name}\" --title admin --reach chat")
        was, rules = agreed.owner(), agreed.table()
        record = people.add(args.name, args.title, reach, args.also, at_once=args.at_once, seen_private=args.private)
        if args.owner or first and not any(r.get("owner") for r in people.all_records()):
            _make_owner(record)
        elif was and not was.owner and agreed.among(people.Person(record["id"], record["name"], tuple(record.get("titles", ()))), rules.whose("change_this"), rules):
            _make_owner(was.record)  # one more admin: who writes in the agent's chat has to be written down now
        if first:
            rules = who_may.table(who_may.written())
            if agreed.among(people.Person(record["id"], record["name"], tuple(record.get("titles", ()))), rules.whose("change_this"), rules):
                agreed.begin(record)
    print(f"{record['id']}: {record['name']} is written down")
    if first and agreed.begun():
        print("They are the church's first admin. Everything counts as it stands now; a change of a flow, a setting, a title or a way takes the word of somebody who may from here on (docs/people.md).")
    if first and agreed.table().approve is None:
        print(first_line())
    if not first:
        _word_needed(args)
    _what_next(record)
    if first and agreed.begun():
        print("Then offer a second admin, in case the first is away. They can skip it.")
    return 0


def check_word(by: str, way: str, words: str, action: str) -> None:
    """Before anything is written: that somebody's word, given in the same go, is one that can be taken."""
    if not (by or way or words):
        return
    if not (by and way and words.strip()):
        raise SystemExit("Somebody's word is three things together: --by WHO --way WAY --words \"what they wrote\"")
    if agreed.begun():
        agreed.word_of(by, way, words, action)
        asking.no_address(words)


def _make_owner(record: dict) -> None:
    for other in people.all_records():
        if other.get("owner") and other["id"] != record["id"]:
            people.change(other, "owner", None)
            records.save(other)
    people.change(record, "owner", True)
    records.save(record)
    people.forget()


def _word_needed(args) -> None:
    mine = [c for c in agreed.changes() if c.action == "change_people"]
    if mine and args.by and args.words.strip():
        with records.BOOKS:
            print("\n".join(agreed.take_at_once([c.key for c in mine], args.by, args.way, args.words)))
        return
    if mine:
        it = agreed.owner()
        print(f"It counts once somebody who may has said yes to it ({agreed.whom_for('change_people')}): {agreed.HOW}"
              + (f"\nIf {it.name} asked you for this in your chat, that is the yes: run {agreed.HOW}, and then {agreed.HOW} --by {it.id} --way chat --words \"what they wrote\"" if it and agreed.may(it, "change_people") else ""))


def _change(args) -> int:
    check_word(args.by, args.way, args.words, "change_people")
    with records.BOOKS:
        record = people.find(args.who).record
        reach = [dict(e) for e in record.get("reach", ())]
        for new in _reach(args):
            old = next((e for e in reach if e["by"] == new["by"]), None)
            if old is None:
                reach.append(new)
            else:
                old.clear()
                old.update(new)
        gone = {w for w in args.no_reach}
        folded = lambda names: {who_may.fold(n) for n in names}
        titles = [t for t in record.get("titles", ()) if who_may.fold(t) not in folded(args.no_title)]
        titles += [t for t in args.title if who_may.fold(t) not in folded(titles)]
        also = [n for n in record.get("also_called", ()) if who_may.fold(n) not in folded(args.no_also)]
        also += [n for n in args.also if who_may.fold(n) not in folded(also)]
        reach = [e for e in reach if e["by"] not in gone]
        if problems := people.wrong_with(reach, titles):
            raise SystemExit("\n".join(problems))
        did = [people.change(record, "titles", titles), people.change(record, "reach", reach), people.change(record, "also_called", also)]
        if args.at_once and args.one_by_one:
            raise SystemExit("--at-once or --one-by-one, and not both.")
        if args.at_once or args.one_by_one:
            did.append(people.change(record, "at_once", args.at_once or None))
        if args.owner:
            did.append(not record.get("owner"))
            _make_owner(record)
        if args.name:
            did.append(people.change(record, "name", " ".join(args.name.split())))
        if not any(did):
            print(f"{record['id']}: nothing is different")
            return 0
        records.save(record)
    print(f"{record['id']}: changed")
    _word_needed(args)
    _what_next(record)
    return 0


def _show(args) -> int:
    person = people.find(args.who)
    record = person.record
    print(f"{record['id']}: {record['name']}" + (f" ({', '.join(record['titles'])})" if record.get("titles") else ""))
    if record.get("also_called"):
        print(f"  also called: {', '.join(record['also_called'])}")
    for entry in record.get("reach", ()):
        by = entry["by"]
        new = by not in person.ways or person.at(by) != entry.get("at", "")
        was = person.at(by) if new else ""
        print(f"  {by}" + (f": {entry['at']}" if entry.get("at") else "") + (f"   (nobody who may has said yes to this yet{f', so {was} is where they are asked' if was else ''})" if new else ""))
    if person.at_once:
        print("  asked by all of them at the same time")
    for by in dict.fromkeys(part.removeprefix("reach.") for line in history.lines(record, "changed") for part in line.get("parts", ()) if part.startswith("reach.")):
        if by not in [e["by"] for e in record.get("reach", ())]:
            print(f"  {by}, no longer: {people.before(record, by) or 'as it was'}" + ("   (nobody who may has said yes to this yet)" if by in person.ways else ""))
    if agreed.begun() and set(person.titles) != set(record.get("titles", ())):
        print(f"  the titles that count until somebody who may says yes to the change: {', '.join(person.titles) or 'none'}")
    print("Write no address in a note, a log or a message.")
    return 0


def _remove(args) -> int:
    check_word(args.by, args.way, args.words, "change_people")
    with records.BOOKS:
        person = people.find(args.who)
        left = [p for p in agreed.those_who("change_this") if p.id != person.id and p.ways] if agreed.begun() else [1]
        if not left:
            raise SystemExit(f"{person.name or person.id} is the only one who may change who may do what, and there is always one. Make somebody else an admin first: churchkit people change WHO --title admin")
        # As a person stood here, but for how they are reached: an address is kept with the person and nowhere else.
        aside.keep_value(records.ref(person.record), "record", {k: v for k, v in person.record.items() if k in ("id", "type", "name", "titles")})
        records.path_for(records.ref(person.record)).unlink()
        people.forget()
    print(f"{person.id}: taken off. What they said yes to stays as it was. How they were reached is kept nowhere, so ask them again if they come back.")
    _word_needed(args)
    return 0


def _take_in(args) -> int:
    folk, unread = people.from_rows(people.read_list(Path(args.file)))
    if not folk:
        raise SystemExit("There is nobody on that list.")
    if not agreed.begun():
        raise SystemExit("The church's admin comes first: churchkit people add \"NAME\" --title admin --reach chat")
    new, there, wrong = 0, 0, []
    with records.BOOKS:
        here = list(people.all_records())
        known = {who_may.fold(r["name"]) for r in here}
        for number, one in enumerate(folk, 1):
            if who_may.fold(one["name"]) in known:
                there += 1
                continue
            if problems := people.wrong_with(one["reach"], one["titles"]):
                wrong.append(f"  number {number} on the list: {problems[0]}")
                continue
            people.add(**one, here=here)
            known.add(who_may.fold(one["name"]))
            new += 1
    print(f"{new} written down" + (f", {there} there already and left as they are" if there else ""))
    if wrong:
        print("not written down:\n" + "\n".join(wrong))
    if unread:
        print(f"not read, since nothing uses it: {', '.join(unread)}")
    if new:
        _word_needed(argparse.Namespace(by="", words="", way=""))
    return 1 if wrong else 0


def _everyone(args) -> int:
    folk = people.elsewhere()
    if not folk:
        raise SystemExit("No list is named, or nobody is on it. Name it in config/people.toml: from = \"a file saved as .csv\", or a provider that offers people.")
    words = [who_may.fold(w) for w in args.words]
    if not words:
        print(f"{len(folk)} people are on the church's list. Nothing of it was kept. To find somebody: churchkit people everyone NAME")
        return 0
    found = [p for p in folk if all(w in who_may.fold(p["name"]) for w in words)]
    for p in found:
        print(p["name"] + "".join(f", {e['by']}: {e['at']}" for e in p["reach"]))
    print(f"{len(found)} of {len(folk)}. Nothing was kept. Write no address in a note, a log or a message.")
    return 0 if found else 1


def _admin(args) -> int:
    from . import ROOT

    reach = _reach(args)
    with records.BOOKS:
        begun = agreed.begun()
        if begun and not (args.instead_of and args.why.strip()):
            raise SystemExit("The church has an admin, so another takes the word of one: churchkit people change WHO --title admin, and then churchkit agree.\n"
                             "Only where the last one has gone and cannot be asked: churchkit people admin NAME --instead-of WHO --why \"what happened\"")
        rules = agreed.table()
        title = next((name for slot in rules.whose("change_this") for kind, name in slot if kind == "title"), "")
        try:
            record = people.find(args.who).record
        except SystemExit:
            record = people.add(args.who, [title] if title else [], reach) if reach else None
            if record is None:
                raise
        else:
            if title and not agreed.among(people.Person(record["id"], record["name"], tuple(record.get("titles", ()))), rules.whose("change_this"), rules):
                people.change(record, "titles", [*record.get("titles", ()), title])
            if reach:
                people.change(record, "reach", [*reach, *(e for e in record.get("reach", ()) if e["by"] not in {r["by"] for r in reach})])
            records.save(record)
        if not begun:
            agreed.begin(record)
            print(f"{record['id']}: {record['name']} is the church's first admin. Everything counts as it stands now.")
            if agreed.table().approve is None:
                print(first_line())
            return 0
        gone = args.instead_of
        try:
            old = people.find(gone)
        except SystemExit:  # their file went before anybody thought of this
            old = None
        agreed.instead(record, args.why.strip())
        path = ROOT / "agent" / "decisions.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        before = path.read_text(encoding="utf-8").rstrip() + "\n\n" if path.exists() else "# Decisions\n\n"
        who, was = (record["name"], old.name or old.id if old else gone) if contracts.kept(KIND) == "repository" else ("somebody", "the admin who has gone")
        path.write_text(f"{before}## {days.now().date().isoformat()}: {who} is an admin in the place of {was}\n\n{args.why.strip()}\n\n"
                        "This took nobody's word, since there was no admin left to ask (`churchkit people admin --instead-of`). Whoever reads this and did not know of it: ask.\n", encoding="utf-8", newline="\n")
    print(f"{record['id']}: {record['name']} is an admin. That took nobody's word, and is written in agent/decisions.md, where whoever works here next is shown it.")
    if old:
        print(f"{old.name or old.id} is one still. To take the title off, with {record['name']}'s word: churchkit people change {old.id} --no-title {title or 'TITLE'}, and then {agreed.HOW}")
    return 0


# The word for what was changed ------------------------------------------------------------------


def cmd_agree(args) -> int:
    if not agreed.begun():
        print("The church has no admin yet, so no change waits for anybody's word (docs/people.md).")
        return 0
    if astray := agreed.misplaced():
        raise SystemExit(f"{astray[0].upper()}{astray[1:]}")
    if not args.by:
        print("\n".join(agreed.show()))
        return 0
    asking.no_address(args.words)
    with records.BOOKS:
        print("\n".join(agreed.agree(args.by, args.way, args.words, args.only, args.refuse)))
        if not args.refuse:
            _pages_again()
        people.heard(people.find(args.by), args.way)
        waiting = [(record, new) for record in people.all_records() if record.get("titles") and (new := people.untried(record))]  # a whole congregation gets no hello
        for record, new in waiting[:5]:
            print(f"next: say hello to {record['name']}, to see that {' and '.join(new)} reaches them: churchkit people hello {record['id']}")
    return 0


def cmd_may(args) -> int:
    rules = agreed.table()
    if args.action not in who_may.ACTIONS and args.action not in rules.may:
        raise SystemExit(f"config/who-may.toml has no line for {args.action!r}. It has: {', '.join([*who_may.ACTIONS, *(repr(a) for a in rules.then)])}. What nobody is named for is told to the owner, and not done.")
    who = rules.whose(args.action)
    if args.action in rules.asked and not args.by:
        print(f"{who_may.asks(rules.asked[args.action])}: churchkit run \"{args.action}\" --about \"what it is, whole\"")
        return 0
    then = {"propose": "Prepare it, and ask the owner before you do it.", "do": "Do it, and tell the owner afterwards."}.get(rules.then.get(args.action, ""), "")
    if not args.by:
        print(f"{who_may.words(who)}: {agreed.whom_for(args.action)}" if who else "nobody is named for this, so it is as it was before there was a table")
        return 0
    person = people.find(args.by)
    if args.way:
        agreed.check_way(person, args.way)
    if args.action in rules.asked:
        print(f"no: one word is not enough. {who_may.asks(rules.asked[args.action])}. Put it to them: churchkit run \"{args.action}\" --about \"what it is, whole\"")
        return 1
    if not who or agreed.may(person, args.action):
        print(f"yes. {then}".strip())
        return 0
    print(f"no: it takes {who_may.words(who)} ({agreed.whom_for(args.action)})")
    return 1


def _pages_again() -> None:
    """The flows' pages say what counts, so they are written again when that has changed."""
    from . import FLOWS

    flows.write_pages()
    known = flows.every()
    for page in FLOWS.glob("*.md") if FLOWS.is_dir() else ():
        if page.name != "README.md" and page.stem not in known and re.search(r"Written by `[a-z/ ]*kit flows write`", page.read_text(encoding="utf-8")[:200]):
            page.unlink()


# Asking at a pause --------------------------------------------------------------------------------


def _pause(record: dict, text: str, step_of):
    flow, step = step_of(record, text)
    if not step.is_pause:
        raise SystemExit(f"'{text}' is not a pause in the flow {flow.name!r}. Its pauses: {', '.join(s.id for s in flow.steps.values() if s.is_pause) or 'none'}.")
    return flow, step


def _flow_that_asks(record: dict):
    """The flow whose [missing], or the table's, says whom to ask for what this one still needs."""
    found = [f for n, f in flows.every().items() if n in flows.names_on(record) and flows.to_ask(f, record)]
    return next((f for f in found if asking.look(f, None, record)), None)


def how_to_ask(record: dict, step_id: str, step_of, message: str = "", of: str = "") -> str:
    """The job of asking at one pause."""
    with records.BOOKS:
        record = runner._reread(record)
        flow, step = _pause(record, step_id, step_of)
        where = flows.state(flow, record)[step.id]
        if where["state"] != "ready":
            raise SystemExit(f"{records.ref(record)} {step.id}: " + ("already passed" if where["state"] == "done" else f"not to be asked yet: {where['why']}"))
        said = flows.put_question(flow, step, record)
    it = asking.look(flow, step, record)
    text = ""
    if it and not it.stopped:
        # One text for all of them, but for somebody who only finds out, and for somebody who is asked in place of the first.
        groups: dict[tuple[bool, bool], list[str]] = {}
        for p, stage, _ in asking.whom(it, of):
            groups.setdefault((stage.to == "find out", stage.number > 0 and not stage.way), []).append(p.name or p.id)
        for (finds, instead), names in groups.items():
            put = question.question(flow, step, record, it.rule, [message, *said], finds, instead, asking.alone(it))
            text += "\n".join(question.told(put, asking._names(names) if len(groups) > 1 else "")) + "\n\n"
        text = "\n\n".join([text.strip(), *(line.replace("for you, and not to be sent: ", "## For you, and not to be sent\n\n") for line in question.for_the_agent(step))])
    job = asking.how(flow, step, record, step_id, text, of)
    if not job:
        raise SystemExit("This pause names nobody, and no line `approve` in config/who-may.toml does. Ask the church in the way it chose: churchkit ask \"...\"")
    return job


def missing(record: dict, message: str = "") -> str:
    """The job of asking for what is missing, where the church says whom; else ""."""
    if not (flow := _flow_that_asks(record)):
        return ""
    return asking.how(flow, None, record, "", " ".join(filter(None, (flows.ask_line(flow, record), message))))


def cmd_asked(args, sermon, step_of) -> int:
    with records.BOOKS:
        record = sermon(args.sermon)
        if args.missing:
            if not (flow := _flow_that_asks(record)):
                raise SystemExit("Nothing is missing, or nobody is named for it ([missing] in the flow, or in config/who-may.toml).")
            step = None
        elif args.step:
            flow, step = _pause(record, args.step, step_of)
            if (where := flows.state(flow, record)[step.id])["state"] != "ready":
                raise SystemExit(f"{records.ref(record)} {step.id}: " + ("already passed" if where["state"] == "done" else f"not to be asked yet: {where['why']}"))
            flows.note_waiting(flow, record)
        else:
            raise SystemExit("Say at which pause: churchkit asked SERMON STEP --of WHO --way WAY (or --missing)")
        print(f"{records.ref(record)} {args.step or 'what is missing'}: {asking.note_asked(flow, step, record, args.of, args.way, args.told, args.failed)}")
    return 0


def cmd_answer(args, sermon, step_of) -> int:
    said = args.said[-1].lower()
    if said not in asking.SAID or len(args.said) != (1 if args.missing else 2):
        raise SystemExit("Say at which pause and what the answer is: churchkit answer SERMON STEP yes|no|unclear|found|settled --by WHO --way WAY --words \"...\"\n"
                         "About what is missing: churchkit answer SERMON --missing found|unclear --by WHO --way WAY --words \"...\"")
    with records.BOOKS:
        record = sermon(args.sermon)
        if args.missing:
            flow = _flow_that_asks(record)
            if not flow:
                raise SystemExit("Nothing is missing, or nobody is named for it ([missing] in the flow, or in config/who-may.toml).")
            print("\n".join(f"  {line}" for line in asking.answer_missing(flow, record, args.by, args.way, said, args.words)))
            people.heard(people.find(args.by), args.way)
            return 0
        code = answer(record, args.said[0], step_of, args.by, args.way, said, args.words, args.seen)
        people.heard(people.find(args.by), args.way)
        return code


def answer(record: dict, step_id: str, step_of, by: str, way: str, said: str, words: str, seen: bool = False) -> int:
    """Take an answer at a pause, and print what comes of it. The caller holds the books."""
    flow, step = _pause(record, step_id, step_of)
    flows.note_waiting(flow, record)  # so that what was said to the same question before stands beside this
    taken, out = asking.answer(flow, step, record, by, way, said, words, seen)
    print(f"{records.ref(record)} {step.id}: {out[0]}")
    print("\n".join(f"  {line}" for line in out[1:]), end="\n" if out[1:] else "")
    if out[0] == "passed" and (then := flows.after_the_yes(flow)):
        print(f"  {then}")
    if out[0] == "passed":
        for line in flows.at_approval(flow, step.id):
            print(f"  now, with what they said: {line}")
    return 0 if taken else 1
