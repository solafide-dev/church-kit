"""`uv run kit report`: telling the people who make ChurchKit what is wrong, and sharing what was built (kit.reports)."""

from __future__ import annotations

from . import records, reports


def add(sub) -> None:
    p = sub.add_parser("report", help="tell the people who make ChurchKit what is wrong or missing, and share what you built, once the church has said yes")
    p.set_defaults(run=lambda args: _say(reports.listed()), part=None)
    parts = p.add_subparsers(dest="part", metavar="WHAT")

    q = parts.add_parser("ask", help="the one question to the church: may you post reports")
    q.set_defaults(run=lambda args: _say([reports.question()]))
    q = parts.add_parser("answer", help="write down what the church said to that")
    q.add_argument("said", choices=["yes", "no"])
    q.add_argument("--by", required=True, metavar="WHO", help="who said it")
    q.add_argument("--way", default="", help="in a church with an admin: by which way their answer came")
    q.add_argument("--words", default="", help="in a church with an admin: their own words")
    q.set_defaults(run=_answer)
    q = parts.add_parser("look", help="what others asked for or built, before you build something yourself")
    q.add_argument("words", nargs="+")
    q.set_defaults(run=lambda args: _say(reports.look(" ".join(args.words))))

    said = {"problem": "something in ChurchKit broke", "guide": "a guide says something that is not so", "idea": "something the church wanted and ChurchKit cannot do",
            "gap": "a gap you had to fill: you wrote a skill of your own, because ChurchKit had none or its own fell short",
            "built": "something you built, for other churches", "security": "a weakness somebody could use against a church. It goes to GitHub in private"}
    helps = {"ran": "the command you ran, or what you did", "happened": "what happened", "expected": "what you expected", "around": "how you got around it", "page": "which guide, such as docs/clips.md",
             "says": "what it says", "wanted": "what the church wanted", "now": "how they do it now", "could": "what would help; for a weakness, what could be done with it", "does": "what it does",
             "missing": "what ChurchKit lacked, or where its own skill fell short", "beside": "the skill of ChurchKit's that it stands beside, such as church-people",
             "helps": "who it helps", "how": "how it is built"}
    for kind, what in said.items():
        q = parts.add_parser(kind, help=what)
        q.add_argument("title", help="one short line that says what it is")
        for name, _ in reports.PARTS[kind]:
            q.add_argument(f"--{name}", default="", required=name in reports.NEEDED[kind], help=helps[name])
        if kind in ("problem", "security"):
            q.add_argument("--output", default="", metavar="FILE", help="a file in work/ with what the command printed. Only the lines that say what is wrong are used")
        if kind == "gap":
            q.add_argument("--skill", default="", metavar="NAME", help="the skill you wrote, as its folder is called. It is kept with the report here, and not posted")
        if kind == "built":
            q.add_argument("--files", nargs="+", default=[], required=True, metavar="PATH", help="its folder or its files, in custom/")
        if kind != "security":
            q.add_argument("--same", type=int, default=0, metavar="NUMBER", help="it is the same as this one: put yours under it")
            q.add_argument("--new", action="store_true", help="none of those you were shown is the same")
            _looked(q)
        _fine(q)
        q.set_defaults(run=_write, part=kind)
    q = parts.add_parser("fault", help="ChurchKit itself broke: report the last one the kit kept. Nothing is to be filled in")
    q.add_argument("--drop", action="store_true", help="it is not to be reported, and is not named again")
    q.add_argument("--same", type=int, default=0, metavar="NUMBER", help="it is the same as this one: put yours under it")
    q.add_argument("--new", action="store_true", help="none of those you were shown is the same")
    _looked(q)
    _fine(q)
    q.set_defaults(run=_fault)
    q = parts.add_parser("comment", help="say something under an issue or a discussion that is there")
    q.add_argument("number", type=int)
    q.add_argument("words")
    q.add_argument("--mended", choices=["yes", "no"], default="", help="you tried what a new version mended: whether it is")
    _looked(q)
    _fine(q)
    q.set_defaults(run=_comment)
    q = parts.add_parser("post", help="post a report, once you have read its finished text")
    q.add_argument("id")
    _looked(q)
    q.set_defaults(run=_locked(lambda args: reports.post(args.id, args.looked)))
    q = parts.add_parser("drop", help="take away a report that was written and is not to be posted")
    q.add_argument("id")
    _looked(q)
    q.set_defaults(run=_locked(lambda args: reports.drop(args.id, args.looked)))
    q = parts.add_parser("posted", help="write down where a report stands, once you have posted it")
    q.add_argument("id")
    q.add_argument("--url", required=True)
    _looked(q)
    q.set_defaults(run=_locked(lambda args: reports.posted(args.id, args.url, args.looked)))
    q = parts.add_parser("again", help="go on with a report that broke off: it is looked for first")
    q.add_argument("id")
    q.add_argument("--way", default="", help="another way this once: browser, or link for a person")
    _looked(q)
    q.set_defaults(run=_locked(lambda args: reports.again(args.id, args.way, args.looked)))


def _looked(q) -> None:
    q.add_argument("--looked", default="", metavar="WHAT-YOU-SAW", help="only where the kit could not ask GitHub, and sent you to look with your browser: what you saw there")


def _fine(q) -> None:
    q.add_argument("--fine", action="append", default=[], metavar="WORDS", help="words the kit was not sure of, which are nobody's and tell nothing of the church. They are kept with the report")


def _say(lines: list[str]) -> int:
    reports.say(lines)
    return 0


def _locked(do):
    def run(args) -> int:
        with records.BOOKS:  # so that two do not post the same
            return _say(do(args))
    return run


def _answer(args) -> int:
    with records.BOOKS:
        return _say(reports.answer(args.said == "yes", args.by, args.way, args.words))


def _write(args) -> int:
    kind = args.part
    with records.BOOKS:
        return _say(reports.write(kind, args.title, {name: getattr(args, name) for name, _ in reports.PARTS[kind]}, getattr(args, "files", []), getattr(args, "output", ""), args.fine,
                                  getattr(args, "same", 0), getattr(args, "new", False), looked=getattr(args, "looked", ""), skill=getattr(args, "skill", "")))


def _fault(args) -> int:
    from . import faults

    with records.BOOKS:
        if args.drop:
            return _say(faults.report(drop=True))
        return _say(faults.report(same=args.same, new=args.new, looked=args.looked, fine=args.fine))


def _comment(args) -> int:
    with records.BOOKS:
        return _say(reports.write("comment", "", {"words": args.words}, fine=args.fine, on=args.number, mended=args.mended, looked=args.looked))
