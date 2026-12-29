"""The kit's commands. Run them from the top of the church's folder:

    churchkit check                  check the settings, the data, the tools and the flows
    churchkit make website           make the website, in dist/; a bulletin or a video is made the same way
    churchkit send website           send what was made to where it is needed
    churchkit setup website          give the website a public repository of its own; it asks first
    churchkit flows                  list the church's flows and whether each is ready
    churchkit flows write            write each flow's page, and flows/README.md
    churchkit flows away NAME        put a flow away that is not needed now; back takes it back, keep says that it stays
    churchkit flows tidy NAME        let go what is noted of steps the flow no longer has; its history keeps it
    churchkit start FLOW ...         begin sermons on a flow (take in a recording, plan one, or import)
    churchkit run FLOW               begin a run of a flow that works for the church as a whole
    churchkit next [SERMON]          what is next, and who does it
    churchkit map [FLOW | SERMON]    a picture of all the flows, of one, or of where a sermon is in it
    churchkit map people             two pictures: who is who, and who gets asked what
    churchkit skills link            link the kit's skills where your agent looks for skills; safe at any time
    churchkit who [WHAT]             who has to say yes before a sermon, a clip or a bulletin goes out
    churchkit place NAME             everything that names a place the church posts to
    churchkit remind --role R --every "DAY HH:MM"   a reminder that comes around; kit serving DAY ROLE NAME says who is on
    churchkit map FLOW --to DRAFT    what a change to a flow would change, before and after
    churchkit go [SERMON]            do every next step that code can do
    churchkit do SERMON STEP         do one step; for an agent's step, get the job or hand in the answer
    churchkit pass SERMON STEP       record that a pause has happened
    churchkit set SERMON PIECE VALUE a person's word for one piece of a sermon
    churchkit unset SERMON PIECE     take a piece off a sermon, so that it can be filled again
    churchkit show SERMON            what a sermon has, and what has happened to it
    churchkit note SERMON "..."      add a note to a sermon's history
    churchkit find --part ... --before ...   the sermons whose part was made by an older version of the kit
    churchkit join FLOW SERMON...    put sermons that already exist on a flow
    churchkit leave FLOW SERMON      take a sermon off a flow it has not finished
    churchkit use TOOL SERMON        run one tool on one sermon, outside any flow
    churchkit transcripts [--fix]    find transcripts missing what was said, or with lines Whisper made up; --fix puts them right; --hint tries a hint
    churchkit tools                  every tool, and whether it is set up
    churchkit tool NAME              one tool: what it does, its settings in force, its set-up
    churchkit providers              every outside system the work reaches, the way in chosen, and who does what
    churchkit provider NAME          one provider: its ways in and set-up; --check tries them
    churchkit save "..."             save the church's work to its repository now, outside any flow
    churchkit tell "..." | ask "..."   tell or ask the church, in the way it chose
    churchkit ask --missing SERMON   ask for what a sermon still needs a person to give
    churchkit requests               who may ask the agent for what
    churchkit people                 the church's people: their titles, and how they are reached
    churchkit ask --at SERMON STEP   whom to ask at a pause, where they are reached, and how
    churchkit asked | answer ...     write down whom you asked, and what they said in their own words
    churchkit agree                  what was changed that takes the word of somebody who may, and that word
    churchkit may "..." --by WHO     whether somebody may do a thing
    churchkit report ...             tell the people who make ChurchKit what is wrong, and share what you built
    churchkit tasks | pieces         the contracts
    churchkit plan ...               draft a flow from what the church wants
    churchkit migrate                bring a church from the earlier layout to this one
    churchkit version                the kit's version, what changed since the church last took one in, and what to do
    churchkit pull                   bring in what was saved to the church's repository by someone else
    churchkit update [--to VERSION]  bring in the kit's newest version, or that one; `churchkit save` then sends it
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from . import DATA, FLOWS, KIT, ROOT
from . import asking, contracts, copies, days, flows, history, locks, progress, question, records, runner, tools
from . import start as starting


def _sermon(text: str) -> dict:
    """A sermon by its id, by the only id that contains the text, or "latest"."""
    text = text.removeprefix(f"{records.RUN}/") if text.startswith(f"{records.RUN}/{records.RUN_ID}") else text  # as `churchkit next` writes a run
    if text.startswith(records.RUN_ID):
        text = text[len(records.RUN_ID):]
    if text in flows.every() and flows.every()[text].on == "church":
        run = records.run_of(text)
        if run is None:
            raise SystemExit(f"The flow {text!r} has no run yet. Begin one with `churchkit run {text}`.")
        return run
    kind, _, name = text.rpartition("/")
    if kind:
        if kind not in contracts.types():
            raise SystemExit(f"There is no type {kind!r}. The types: {', '.join(contracts.types())}.")
        everything, text = records.every(on=kind), name
    else:
        everything = records.every()
    if text == "latest":
        if not everything:
            raise SystemExit("There are no sermons yet." if kind in ("", contracts.SERMON) else f"There is no {contracts.types()[kind].title.lower()} yet.")
        return max(everything, key=records.sort_key)
    exact = [r for r in everything if r["id"] == text]
    if not exact and kind in ("", contracts.SERMON) and (renamed := records.known_as(text, everything)):
        return renamed
    close = exact or [r for r in everything if text in r["id"]]
    if len(close) == 1:
        return close[0]
    if not close and not kind:  # no sermon: whatever else the kit keeps a record of
        others = [r for on in contracts.types() if on != contracts.SERMON for r in records.every(on=on) if text in r["id"]]
        if others:
            close = [r for r in others if r["id"] == text] or others
        if len(close) == 1:
            return close[0]
    if not close and kind not in ("", contracts.SERMON):
        raise SystemExit(f"No {contracts.types()[kind].title.lower()}'s id contains {text!r}.")
    if not close:
        raise SystemExit(f"No sermon's id contains {text!r}.")
    raise SystemExit(f"{len(close)} {'records' if kind or not records.is_sermon(close[0]) else 'sermons'} match {text!r}: " + ", ".join(records.ref(r) for r in close[:8]))


def _flow_of(record: dict) -> flows.Flow:
    """The flow it is on, or the last it finished. The first, when it is on several."""
    names = flows.names_on(record)
    if not names:
        raise SystemExit(f"{records.ref(record)} is not on a flow. Put it on one with `churchkit join FLOW {records.ref(record)}`.")
    return flows.get(names[0])


def _flows_of(record: dict) -> list[flows.Flow]:
    """The flows it is on that are in flows/, or, when it is on none, the last it finished."""
    found = flows.every()
    return [found[n] for n in flows.names_on(record) if n in found]


def _step_of(record: dict, text: str) -> tuple[flows.Flow, flows.Step]:
    """A step by its id, in the flow it is on that has it. When two flows it is on have a step
    called that, it is the one that is still to do, or the flow is named: "weekly.approve"."""
    name, _, step_id = text.rpartition(".")
    _flow_of(record)
    mine = [f for f in _flows_of(record) if not name or f.name == name]
    if name and not mine and name in flows.every() and flows.closed(name, record):
        mine = [flows.get(name)]
    having = [f for f in mine if step_id in f.steps]
    if len(having) > 1:
        having = [f for f in having if flows.state(f, record)[step_id]["state"] not in ("done", "skipped")] or having
    if len(having) > 1:
        raise SystemExit(f"{records.ref(record)} is on {len(having)} flows with a step '{step_id}'. Say which: "
                         + " or ".join(f"{f.name}.{step_id}" for f in having) + ".")
    if having:
        return having[0], having[0].steps[step_id]
    known = "; ".join(f"{f.name}: {', '.join(f.steps)}" for f in mine or _flows_of(record))
    raise SystemExit(f"No flow that {records.ref(record)} is on has a step '{step_id}'. Its steps: {known}.")


def _pairs(items: list[str]) -> dict:
    """`--key value` and `key=value` words as a dict. A value that reads as JSON is taken
    as JSON, so numbers, true/false and lists work."""
    out, key = {}, None
    for item in items:
        if key is not None:
            out[key], key = item, None
        elif item.startswith("--") and "=" in item:
            name, _, value = item[2:].partition("=")
            out[name.replace("-", "_")] = value
        elif item.startswith("--"):
            key = item[2:].replace("-", "_")
        elif "=" in item:
            name, _, value = item.partition("=")
            out[name.replace("-", "_")] = value
        else:
            raise SystemExit(f"Don't know what to do with {item!r}. Give settings as --name value.")
    if key is not None:
        out[key] = True
    for name, value in out.items():
        if isinstance(value, str):
            try:
                out[name] = json.loads(value)
            except json.JSONDecodeError:
                pass
    return out


def _print_result(result: dict) -> int:
    for note in result["notes"]:
        print(f"  {note}")
    print({"done": "Done.", "waiting": "Waiting.", "refused": "Refused: the answer does not fit the task's contract. Nothing was saved.",
           "failed": "Failed.", "not ready": "Not ready.", "elsewhere": "Not done here."}[result["state"]])
    return 0 if result["state"] in ("done", "waiting") else 1


# Commands ----------------------------------------------------------------------------


def cmd_version(args) -> int:
    from . import newer, update, version

    now = version.current()
    if args.read:
        if stop := _not_moved():  # it would say that all was done, and quiet the notice that says what is left
            raise SystemExit(f"Not recorded: what this version asks is not done yet. {stop}")
        version.mark()
        print(f"Recorded in agent/kit-version: this church has taken in version {now}"
              + (", and in agent/decisions-read: every entry of agent/decisions.md is read" if version.DECISIONS.exists() else "")
              + ". Save it with the church's other files.")
        return 0
    was = version.seen()
    print(f"ChurchKit {now}")
    print(f"This church has taken in: {was or 'nothing is recorded'}")
    if (kit := update.recorded()) and kit.get("version") == now:
        print(f"The kit's own commit here: {kit['commit'][:10]} (agent/kit.json)")
    if line := newer.newer():  # as last read by `churchkit next`; nothing is asked now
        print(line)
    from . import reports

    for line in reports.to_try():
        print(f"\n{line}")
    unseen = version.decisions_unread()
    if unseen:
        decided = "\nIn agent/decisions.md, not yet marked as read:\n\n" + "\n\n".join(text for _, text in unseen)
    elif unseen is None:
        decided = "\nNothing records which entries of agent/decisions.md you have read: read it all."
    else:
        decided = ""
    if was == now and not args.since:
        print("Nothing has changed since." + (decided + "\n\nOnce you have read them:\n    churchkit version --read" if decided else ""))
        return 0
    new = version.unread(args.since)
    if new:
        passed = version.to_do(args.since)[1]
        print("\nNot yet taken in, from CHANGELOG.md, newest first. Do each entry's part \"For the church's agent\",\n"
              "oldest first:\n" if not passed else f"\n{version.passed_over(passed)}\n\nThe entries, from CHANGELOG.md, newest first:\n")
        print("\n\n".join(text for _, text in new))
    if decided:
        print(decided)
    if was is None and not args.since and version.earlier():
        print(
            "\nNOTHING RECORDS WHICH VERSION THIS CHURCH LAST TOOK IN, so only the newest entry is shown above.\n"
            "The church may be several versions behind. The earlier entries are:\n"
            + "\n".join(f"    {heading}" for heading in version.earlier())
            + "\nWork out the last version the church's work was looked over against (agent/decisions.md, the git\n"
            "log), and print everything after it:\n"
            "    churchkit version --since VERSION"
        )
    print(
        "\nWhat to do now (docs/for-the-agent.md, \"Know which version you are on\"): do what each entry asks of the church's\n"
        "agent; read the guides it names; look at `churchkit tools` and `churchkit checks` for what is new;\n"
        "go through the church's flows and settings for anything that could now be done better, and offer\n"
        "that to the church. Then record it, and every kit command stops saying so:\n"
        "    churchkit version --read"
    )
    return 0


def cmd_check(args) -> int:
    from . import check

    return check.main()


def cmd_make(args) -> int:
    from . import making

    if not args.what:
        for what, tool in making.makers().items():
            print(f"{what:20} {tool.title}")
        print("`churchkit make website` puts it in dist/. What is made for one sermon, or one order of service, takes its name: "
              "churchkit make video SERMON")
        return 0
    if args.example:
        making.example(args.what, args.example)
        return 0
    if making.one_at_a_time(args.what):
        if not args.sermon:
            raise SystemExit(f"Say for which: churchkit make {args.what} SERMON (or service/..., for an order of service).")
        args.tool, args.rest = making._maker(args.what).name, []
        return cmd_use(args)
    if args.sermon:
        raise SystemExit(f"{args.what} is made from everything the church has, and not from one sermon: churchkit make {args.what}")
    making.make(args.what, {k: v for k, v in (("base", args.base), ("quick", args.quick)) if v})
    return 0


def cmd_build(args) -> int:
    """What `churchkit make website` was called before 0.8, for a script that still says so."""
    from . import making

    print("note: `churchkit build` is `churchkit make website` since version 0.8.", file=sys.stderr)
    making.make("website", {k: v for k, v in (("base", args.base), ("quick", args.quick)) if v})
    return 0


def cmd_setup(args) -> int:
    from . import setup_website

    return setup_website.main(args.repository or "", args.address or "", yes=args.yes, by_hand=args.by_hand, new_key=args.new_key, own_name=args.own_name or "")


def cmd_send(args) -> int:
    from . import making

    making.send(args.what, args.to or "", _sermon(args.sermon) if args.sermon else None, way=args.way or "", fewer=args.fewer)
    return 0


def _not_sent(errors: list[str]) -> str:
    return ("Nothing was sent: `churchkit check` finds " + (f"{len(errors)} errors" if len(errors) > 1 else "an error")
            + ", and the website would not be published with "
            + ("them" if len(errors) > 1 else "it") + ":\n  " + "\n  ".join(errors)
            + "\nPut " + ("them" if len(errors) > 1 else "it") + " right, run `churchkit check` until it reports 0 errors, and save again.")


def cmd_save(args) -> int:
    """Save the church's work to its repository now, outside any flow: after a change to
    a flow, a setting or the agent's notes."""
    from . import making, private, providers
    from .check import before_sending

    tool = tools.get("save")
    provider = tools.provider_of(tool)
    if provider is None:
        raise SystemExit("; ".join(tools.provider_problems(tool, tools.settings_for(tool), "config/save.toml")))
    if lacking := providers.lacking(provider, service="repository"):
        raise SystemExit("\n".join(lacking))
    if errors := before_sending():
        raise SystemExit(_not_sent(errors))
    way = providers.chosen(provider, "repository")
    private.make_sure(provider, way, on_purpose=args.still_public)
    message = " ".join(args.message)
    for line in runner.only_here():
        print(f"note: {line}")
    if way.kind == "program":
        with runner.saved_with_the_rest() as steps:
            sent = providers.call(provider, way, "repository", "send", message=message, log=print)
        for step_id, ref in steps:
            print(f"{ref}: {step_id} is done by this save")
        if sent and (said := making.the_website_is_made()):
            print(said)
        return 0
    print(f"# Save the church's work\n\nSend what has changed, as one saved change, with this note:\n\n    {message}\n\n"
          + providers.instructions(provider, way, "repository", "send"))
    return 0


def cmd_pull(args) -> int:
    """Bring in what was saved to the church's repository since, or make a fresh copy of it."""
    from . import providers

    tool = tools.get("save")
    provider = tools.provider_of(tool)
    if provider is None:
        raise SystemExit("; ".join(tools.provider_problems(tool, tools.settings_for(tool), "config/save.toml")))
    if args.new:
        return _copy(provider, args)
    if args.repository or args.credential or args.history:
        raise SystemExit("--repository, --credential and --history are for a fresh copy: churchkit pull --new FOLDER")
    if lacking := providers.lacking(provider, service="repository"):
        raise SystemExit("\n".join(lacking))
    if not provider.offers("repository", "fetch"):
        raise SystemExit(f"{provider.title} has no way to bring in what was saved there: it offers no `repository.fetch` ({provider.where}/provider.toml).")
    way = providers.chosen(provider, "repository")
    if way.kind == "program":
        providers.call(provider, way, "repository", "fetch", log=print)
        return 0
    print("# Bring in what was saved to the church's repository\n\n" + providers.instructions(provider, way, "repository", "fetch"))
    return 0


def _copy(provider, args) -> int:
    from . import providers

    code, folder = providers.module(provider), Path(args.new).resolve()
    if code is None or not hasattr(code, "copy"):
        raise SystemExit(f"{provider.title} has no program that makes a fresh copy.")
    if folder.exists() and (not folder.is_dir() or any(folder.iterdir())):
        raise SystemExit(f"{folder} is there already, and has something in it. Name a new folder. Nothing was changed.")
    settings = {**providers.settings_for(provider), **{k: v for k, v in (("repository", args.repository), ("credential", args.credential)) if v}}
    commit = code.copy(settings, folder, whole=args.history)
    print(f"{folder} is a copy of the church's repository, at {commit[:7]}.\n"
          "  Recordings and keys are never in the repository. Put `.env` and `work/` there from the old folder, if there is one;\n"
          "  agent/setup.md says how each key was made.\n"
          "  Then, in that folder: ./churchkit check")
    return 0


def cmd_update(args) -> int:
    """Bring a newer version of the kit into the church's folder, here. Sends nothing."""
    from . import update

    result = update.update(to=args.to or "", branch=args.branch or "")
    if not result["merged"]:
        return 0
    # What was brought in and how to compare it comes first, and no list of commands: an agent that is handed orders by a
    # tool, together with many new files, is right to stop at them. What there is to do is in the guide and in `churchkit version`.
    kind, _, name = result["ref"].removeprefix("refs/").partition("/")
    print(f"""
What was brought in
  ChurchKit {result['version'] or '(its files name no version)'}, {'tag' if kind == 'tags' else 'branch'} {name}, commit {result['commit']}
  from {result['from']}
  It is one change in this folder's own history, and nothing was sent.

How to compare it with the release
  docs/updating.md, "When your agent asks whether the update is really meant": the commit that this tag has at the
  source, and whether the kit's files here are that commit's. Neither needs anything that was brought in to be run.

Where the rest is to be read
  CHANGELOG.md has what changed and what it asks of a church; `churchkit version` prints the part of it that is new here.
  docs/updating.md, "Take in a newer version", has the way from here to the save, with `churchkit migrate` in it for
  what a version keeps elsewhere now.""")
    from . import skills

    if skills.here() is not None:  # by the kit that has just come, and not by the one that is running
        done = subprocess.run([sys.executable, "-m", "kit", "skills", "link"], cwd=ROOT, capture_output=True, text=True, env={**os.environ, "PYTHONPATH": str(KIT)})
        if done.stdout.strip():
            print(f"\nThe kit's skills, where your agent looks for skills\n  " + done.stdout.strip().replace("\n", "\n  "))
    return 0


def cmd_tell(args) -> int:
    from . import asking, notify, people_commands

    message = " ".join(args.message)
    if getattr(args, "to", None):
        if getattr(args, "at", None) or getattr(args, "missing", None):
            raise SystemExit("--to is for a question that waits for no yes. With --at or --missing the kit says whom to ask; --of names one of them.")
        if not message:
            raise SystemExit(f"Say what to {args.command} them: churchkit {args.command} --to WHO \"...\"")
        print((asking.ask_openly if args.command == "ask" else asking.tell)(message, args.to, args.way))
        return 0
    if getattr(args, "at", None):
        print(people_commands.how_to_ask(_sermon(args.at[0]), args.at[1], _step_of, message, args.of or ""))
        return 0
    if getattr(args, "missing", None):
        record = _sermon(args.missing)
        _flow_of(record)
        if job := people_commands.missing(record, message):
            print(job)
            return 0
        message = " ".join(filter(None, [*dict.fromkeys(flows.ask_line(flow, record) for flow in _flows_of(record)), message]))
        if not message:
            print(f"{records.ref(record)}: nobody has to be asked for anything. What the steps still to do need is there, or a step gives it.")
            return 0
    if not message:
        raise SystemExit(f"Say what to {args.command}: churchkit {args.command} \"...\"")
    print(notify.job("ask" if args.command == "ask" else "tell", message, urgent=getattr(args, "urgent", False)))
    return 0


def cmd_fetch(args) -> int:
    if not starting.fetch(args.what):
        raise SystemExit("That could not be fetched. Is there a way to the internet from this machine? pypi.org and files.pythonhosted.org are where it comes from.")
    print("Here, and kept through every update.")
    return 0


def cmd_skills(args) -> int:
    from . import skills

    if args.action == "aside":
        if not args.name:
            raise SystemExit("Say which: churchkit skills aside NAME")
        print("\n".join(skills.aside(args.name)))
        return 0
    if args.action == "link" and args.none:
        lines, whole = skills.none(), True
    else:
        lines, whole = skills.link(args.agent, args.folder, args.page) if args.action == "link" else skills.listed()
    print("\n".join(lines))
    return 0 if whole else 1


def cmd_who(args) -> int:
    from . import people_picture

    print(people_picture.before_it_goes_out(" ".join(args.what)))
    return 0


def cmd_place(args) -> int:
    from . import places

    print("\n".join(places.whole(args.name.casefold())))
    return 0


def cmd_serving(args) -> int:
    """Who does what at a service: written down in the order of service of that day, which is begun with it where there is none."""
    from . import people

    def said(record):
        who = "; ".join(f"{s['role']}: {', '.join(s['names'])}" for s in record.get("serving") or ()) or "nobody is written down yet"
        return f"{record['date']}, {record.get('name', '')}: {who}"

    if not args.day:
        coming = sorted((r for r in records.every(on="service", include_hidden=False) if (r.get("date") or "") >= days.now().date().isoformat()), key=lambda r: r["date"])
        print("\n".join(said(r) for r in coming) or "No service that is to come is written down. Who does what at one: churchkit serving YYYY-MM-DD \"slides\" \"NAME\"")
        return 0
    try:
        day = datetime.fromisoformat(args.day).date()
    except ValueError:
        raise SystemExit(f"{args.day!r} is no day. Write it like 2027-01-03.") from None
    if not args.role or not args.names:
        raise SystemExit("Say what they do, and who: churchkit serving 2027-01-03 \"slides\" \"Mia Lund\"")
    with records.BOOKS:
        there = records.on_date("service", day.isoformat())
        if args.at:
            there = [r for r in there if args.at.casefold() in r.get("name", "").casefold()]
        if len(there) > 1:
            raise SystemExit(f"{day} has {len(there)} services: {', '.join(r['name'] for r in there)}. Say which: --at \"NAME\"")
        record = there[0] if there else records.new("service", records.new_id(day.isoformat(), args.at or f"{day:%A} service", {r["id"] for r in records.every(on="service")}), date=day.isoformat(), name=args.at or f"{day:%A} service")
        others = [s for s in record.get("serving") or [] if s["role"].casefold() != args.role.casefold()]
        records.put(record, "serving", [*others, {"role": args.role, "names": args.names}], by="person")
        records.save(record)
    print(said(record))
    for name in args.names:
        if people.any_here() and not people.called(name):
            print(f"{name} is not written down by that name, so nobody can write to them: churchkit people add \"{name}\" --email ADDRESS")
    return 0


def cmd_remind(args) -> int:
    """Write the flow for a reminder that comes around."""
    from . import agreed, overview, people, people_commands
    from .agreed import _value
    from .text import slugify

    given = [(k, v) for k, v in (("role", args.role), ("title", args.title), ("person", args.person)) if v]
    if len(given) != 1:
        raise SystemExit("Say who is reminded, one of these: --role slides (whoever does that at the next service), --title deacon, --person \"Mia Lund\"")
    kind, whom = given[0]
    people_commands.check_word(args.by, args.way, args.words, "change_flows")
    if days.comes_around(args.every) is None:
        raise SystemExit("Say when: --every \"Saturday 09:00\". A day or several (\"Monday, Thursday 18:30\"), or \"day 07:00\".")
    if kind != "role" and not args.say:
        raise SystemExit("Say what the reminder says: --say \"Hi {name}, ...\"")
    who = f"whoever is on {whom}" if kind == "role" else f"every {whom}" if kind == "title" else whom
    name = args.name or slugify(f"remind {whom}")
    path = FLOWS / f"{name}.toml"
    if path.exists() or flows.put_away(name).exists():
        raise SystemExit(f"There is a flow {name!r} already. Change that one, or give this another name: --name")
    if not flows.NAME.fullmatch(name):
        raise SystemExit(f"{name!r} is no name for a flow: lower case words joined by hyphens.")
    asks = {kind: whom, **({"message": args.say} if args.say else {})}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"title = {_value(f'Remind {who}')}\non = \"church\"\nevery = {_value(args.every)}\n\n[steps.remind]\ntool = \"remind\"\nwith = {_value(asks)}\n", encoding="utf-8", newline="\n")
    flow = flows.load(path)
    if wrong := flows.problems(flow):
        path.unlink()
        raise SystemExit("\n".join(wrong))
    print(f"flows/{name}.toml is written: {flow.title}, every {args.every}.")
    if agreed.begun() and any(c.key == f"flow {name}" for c in agreed.changes()):
        with records.BOOKS:
            print("\n".join(agreed.take_at_once([f"flow {name}"], args.by, args.way, args.words)) if args.by and args.words else f"It is new, so it starts once somebody who may has said yes to it: {agreed.HOW}")
    flows.write_pages()
    print(f"\nThe kit starts nothing by itself. Set this on your own schedule now, and say so if you cannot:\n  {overview.schedule(flow)}\nWhere it did not run, `churchkit next` says so.")
    if kind == "role":
        run = records.Record({"id": records.RUN_ID + name, "type": records.RUN}, {})
        if not asking.on_the_day(whom, run):
            print(f"\nNobody is written down for {whom} at the next service yet, so the kit does not know who that is. Ask the church where that stands, or who it is each week, and write it down:\n"
                  f"  churchkit serving YYYY-MM-DD \"{whom}\" \"NAME\"")
    elif kind == "person" and not people.called(whom):
        print(f"\n{whom} is not written down, so nobody can write to them: churchkit people add \"{whom}\" --email ADDRESS")
    return 0


def cmd_requests(args) -> int:
    from . import notify

    print(notify.requests_text())
    return 0


def cmd_providers(args) -> int:
    from . import providers

    from . import notify

    found = providers.every()
    if not found:
        print("There are no providers.")
    used = providers.in_use()
    for provider in found.values():
        by_service = {s: providers.chosen(provider, s) for s in provider.services}  # a way may serve some services only
        ways = [w for w in dict.fromkeys(by_service.values()) if w is not None]
        needs_setup = any(providers.lacking(provider, w) for w in ways)
        alone = "" if ways else providers.by_itself(provider)[0]
        state = ("has problems" if provider.problems or providers.config_problems(provider)
                 else "set up" if alone
                 else "not in use" if provider.name not in used and (not ways or needs_setup)
                 else "not chosen" if not ways else "needs set-up" if needs_setup
                 else "to confirm" if any(i["done"] is None for w in ways for i in providers.setup_state(provider, w)) else "set up")
        shown = (f"way: {alone} (by itself)" if alone else "no way in chosen" if not ways else f"way: {ways[0].name}" if len(set(by_service.values())) == 1
                 else "; ".join(f"{s}: {w.name if w else 'none chosen'}" for s, w in by_service.items()))
        offers = ", ".join(f"{s} ({', '.join(spec['actions'])})" for s, spec in provider.services.items())
        print(f"{provider.name:22} {state:13} {shown:24} {offers}")
    filled = providers.filling()
    if filled:
        print("\nWho does each thing this church's work needs, and why:")
        for service, rows in filled.items():
            for provider, why in rows:
                print(f"  {service:12} {provider:20} {why}")
    print(f"\nThe church is told routine things through `{notify.chosen('routine')}`, urgent things through "
          f"`{notify.chosen('urgent')}`, and asked " + (f"by the ways its admin is reached (churchkit people)" if asking.admin() else f"through `{notify.chosen('ask')}`") + " (config/notify.toml; the chat when it is not there).")
    print("\"not in use\" means no step of the church's flows goes through it, so there is nothing to set up.")
    print("`churchkit provider NAME` says everything about one: its ways in, and how each is set up.")
    return 0


def cmd_provider(args) -> int:
    from . import agreed, providers

    provider = providers.get(args.name)
    if agreed.waits(f"config/{provider.name}.toml"):
        print(f"config/{provider.name}.toml was changed, and that waits for a yes ({agreed.HOW}). What is said below is what counts until then.\n")
    # A way may serve only some of the provider's services: the one each service uses.
    chosen = {w: s for s, w in reversed([(s, providers.chosen(provider, s)) for s in provider.services]) if w is not None}
    split = len(set(providers.chosen(provider, s) for s in provider.services)) > 1
    others = list(dict.fromkeys(w for s in provider.services for w in providers.fallbacks(provider, s) if w not in chosen))
    listed = [str(n) for n in providers.config(provider.name).get("fallback") or []]
    alone, how_alone = providers.by_itself(provider) if not chosen else ("", "")
    if args.check:
        ways = list(dict.fromkeys([*chosen, *others]))
        if not ways and alone:
            print(how_alone)
            return 0
        if not ways:
            raise SystemExit(f"No way in to {provider.title} is chosen yet. Write `way = \"...\"` in config/{provider.name}.toml.")
        failed = 0
        for way in ways:
            role = (f"the way chosen for {chosen[way]}" if split else "the way chosen") if way in chosen else "a fallback"
            try:
                print(f"{way.name} ({role}):\n  " + providers.check(provider, way).replace("\n", "\n  "))
            except SystemExit as stop:
                failed += 1
                print(f"{way.name} ({role}): FAILED\n  {stop}")
            except Exception as exc:
                failed += 1
                print(f"{way.name} ({role}): FAILED\n  {type(exc).__name__}: {exc}")
        return 1 if failed else 0
    print(f"{provider.title} ({provider.name})\n{provider.about}\nIn: {provider.where}/\n")
    for problem in provider.problems + providers.config_problems(provider):
        print(f"PROBLEM: {problem}")
    print("Offers:")
    for service, spec in provider.services.items():
        print(f"  {service}: {spec['about']}")
        for action, what in spec["actions"].items():
            print(f"      {service}.{action}: {what['about']}" + (f" Hands back: {what['hands_back']}" if what.get("hands_back") else ""))
    print("\nWays in, in the order they are preferred:")
    for way in provider.ways:
        role = (("  <- THE WAY THIS CHURCH USES" + (f" for {chosen[way]}" if split else "")) if way in chosen
                else "  <- how it goes by itself" if way.name == alone
                else "  <- a fallback" if way in others
                else "  <- listed as a fallback, not yet checked" if way.name in listed else "")
        print(f"  {way.name} ({'a program' if way.kind == 'program' else 'instructions for the agent, ' + provider.where + '/' + way.name + '.md'}){role}")
        print(f"      {way.about}")
        if way.needs:
            print(f"      Needs: {way.needs}")
        for item in providers.setup_state(provider, way):
            mark = {True: "done", False: "not on this machine" if alone else "TO DO", None: "TO CONFIRM"}[item["done"]]
            print(f"      [{mark}] {item['what']}")
            if not item["done"] and item.get("how"):
                print(f"          {item['how']}")
    if alone:
        print(f"\n{how_alone}")
    elif not chosen and len(provider.ways) > 1:
        print(f"\nNo way is chosen. Weigh them with the church, then write `way = \"...\"` in config/{provider.name}.toml,")
        print("and any other way that has been set up and checked as `fallback = [\"...\"]`.")
    values, own = providers.settings_for(provider), providers.config(provider.name)
    if provider.settings:
        print("\nSettings in force:")
        for key, spec in provider.settings.items():
            source = f"config/{provider.name}.toml" if key in own else "the provider's default"
            print(f"  {key} = {json.dumps(values.get(key), ensure_ascii=False)}   [{source}]\n      {spec['about']}")
    from .reference import page_path

    page = page_path(provider)
    if page.exists():
        print(f"\nIts page: {'docs/providers/' + provider.name + '.md' if not provider.custom else provider.where + '/README.md'}"
              " (what to have ready, what to ask the agent, what only a person can do).")
    notes = providers.notes_path(provider)
    print(f"\nThe agent's own notes on {provider.title}: resources/{provider.name}/notes.md"
          + ("" if notes.exists() else " (none written yet)"))
    print(f"`churchkit provider {provider.name} --check` tries the way chosen, and each fallback. It changes nothing.")
    return 0


def cmd_checks(args) -> int:
    from . import rules

    for rule in rules.every().values():
        state = "has problems" if rule.problems else rule.level if rule.on else "off"
        print(f"{rule.name:28} {state:13} {rule.title}")
        for problem in rule.problems:
            print(f"    {problem}")
    print("\nA check that is off comes with the kit; `on = true` in config/<name>.toml turns it on (docs/checks.md).\n"
          "A check of the church's own is a file in custom/checks/ (docs/custom.md).")
    return 0


def cmd_migrate(args) -> int:
    from . import migrate

    from . import agreed

    if args.dry_run:
        return migrate.main(dry_run=True)
    with agreed.carried("the kit moved the church's files to its new layout (kit migrate)"):
        return migrate.main(dry_run=False)


def cmd_pieces(args) -> int:
    wide = max(12, *(len(name) for name in contracts.pieces()))
    for piece in contracts.pieces().values():
        print(f"{piece.name:{wide}} {piece.about}")
        if args.schema:
            print(f"{'':{wide}} {json.dumps(piece.schema, ensure_ascii=False)}")
    return 0


def cmd_tasks(args) -> int:
    known = contracts.tasks()
    if args.name:
        if args.name not in known:
            raise SystemExit(f"There is no task named {args.name!r}. `churchkit tasks` lists them.")
        task = known[args.name]
        if args.schema:
            print(json.dumps({"input": contracts.task_schema(task, "input"), "output": contracts.task_schema(task, "output")},
                             ensure_ascii=False, indent=1))
            return 0
        print(f"{task.title} ({task.name})\n{task.about}")
        for label, group in (("needs", task.needs), ("uses when there", task.uses), ("always gives", task.gives),
                             ("gives when found", task.may_give), ("changes", task.changes)):
            print(f"  {label}: {', '.join(group) or 'nothing'}")
        print(f"  tools: {', '.join(t.name for t in tools.for_task(task.name)) or 'none yet'}")
        return 0
    for task in known.values():
        names = ", ".join(t.name for t in tools.for_task(task.name)) or "no tool yet"
        print(f"{task.name:30} {task.title}  [{names}]")
    return 0


def cmd_tools(args) -> int:
    for tool in tools.every().values():
        state = "has problems" if tool.problems else "set up" if tools.ready(tool) else "needs set-up"
        print(f"{tool.name:24} {tool.kind:8} {state:13} {tool.title}")
    return 0


def cmd_tool(args) -> int:
    from . import agreed

    tool = tools.get(args.name)
    if not args.prompt and (file := next((f for f in (f"config/{tool.name}.toml", f"config/{tool.name}.prompt.md") if agreed.waits(f)), "")):
        print(f"{file} was changed, and that waits for a yes ({agreed.HOW}). What is said below is what counts until then.\n")
    task = tool.contract
    if args.prompt:
        if tool.kind not in ("agent", "provider"):
            raise SystemExit(f"{tool.name} is not done by an agent, so it has no prompt.")
        print(tools.prompt(tool).rstrip())
        more = str(tools.settings_for(tool).get("instructions") or "").strip()
        if more:
            print(f"\n### For this church\n\n{more}")
        return 0
    print(f"{tool.title} ({tool.name})\n{tool.about}\n")
    print(f"Fulfils: {task.title if task else tool.task}    Kind: {tool.kind}    In: {tool.where}/")
    if tool.reads:
        print(f"Reads, and never changes: {', '.join(tool.reads)}")
    for label, value in (("Works best", tool.best), ("Cost", tool.cost)):
        print(f"{label}: {value}")
    for problem in tool.problems:
        print(f"PROBLEM: {problem}")
    values = tools.settings_for(tool)
    own = tools.config(tool.name)
    if tool.settings:
        print("\nSettings in force:")
        for key, spec in tool.settings.items():
            source = f"config/{tool.name}.toml" if key in own else "the tool's default"
            need = "  (must come from the church)" if spec.get("required") else ""
            print(f"  {key} = {json.dumps(values.get(key), ensure_ascii=False)}   [{source}]{need}\n      {spec['about']}")
    items = tools.setup_state(tool)
    if items:
        print("\nSet-up:")
        for item in items:
            mark = "FIRST RUN" if item.get("itself") else {True: "done", False: "TO DO", None: "TO CONFIRM"}[item["done"]]
            print(f"  [{mark}] {item['what']}")
            if not item["done"] and item.get("how"):
                print(f"      {item['how']}")
            if item["done"] is None and not item.get("itself"):
                key = item["check"].partition(":")[2]
                print(f"      When it is so, write `{key} = true` under [setup] in config/{tool.name}.toml.")
    if tool.kind == "provider":
        from . import providers

        provider = tools.provider_of(tool)
        service, action = tool.through.split(".", 1)
        able = ", ".join(p.name for p in providers.offering(service, action)) or "none"
        print(f"\nWorks through a provider ({tool.through}). Those that offer it: {able}.")
        if provider is not None:
            way = providers.chosen(provider, service)
            print(f"  With these settings: {provider.name}, by the way {way.name!r} ({'a program' if way.kind == 'program' else 'instructions for the agent'})."
                  if way else f"  With these settings: {provider.name}, with no way in chosen yet.")
            print(f"  `churchkit provider {provider.name}` says everything about it.")
    if tool.kind in ("agent", "provider"):
        path = tools.prompt_path(tool)
        own = path.parent.name == "config"
        print("\nWhat the agent is asked (`churchkit tool " + tool.name + " --prompt` prints it):")
        print(f"  The prompt: {'the church\'s own, config/' + path.name + ', in place of the tool\'s' if own else 'the tool\'s, ' + tool.where + '/prompt.md'}")
        print(f"  Settings written into it: {', '.join(tools.blanks(tool)) or 'none'}")
        print(f"  Added after it (the setting `instructions`): {'yes' if str(values.get('instructions') or '').strip() else 'nothing'}")
    return 0


def cmd_flows(args) -> int:
    if args.action == "write":
        written = flows.write_pages()
        for path in written:
            print(f"wrote {flows.name_of(path)}")
        print(f"{len(written)} pages written." if written else "Every page already matches its flow.")
        return 0
    if args.action != "list":
        return _look_after(args)
    from . import overview

    found = flows.every()
    if not found:
        print("This church has no flows yet. Examples are in flows/examples/. See docs/flows.md.")
    else:
        print("To show or explain the flows to somebody:\n"
              "  churchkit map            all of them in one picture, and in words to send as they are\n"
              "  churchkit map FLOW       one of them, step by step (or a sermon: where it stands)\n"
              "  churchkit map people     who is who, and who gets asked what\n"
              f"{SEND}\n")
    for flow in found.values():
        bad, waiting = flows.problems(flow), flows.unready(flow)
        state = "has problems" if bad else "needs set-up" if waiting else "ready"
        print(f"{flow.name:20} {state:13} {flow.title}  ({_many(flow, len(runner.on_flow(flow)))} on it)")
        for line in bad + ([] if bad else waiting):
            print(f"    {line}")
        for line in [] if bad else flows.cautions(flow):
            print(f"    look at this: {line}")
    if away := sorted(flows.put_away("x").parent.glob("*.toml")):
        print(f"put away: {', '.join(p.stem for p in away)}  (churchkit flows back NAME)")
    for flow in found.values():
        if flow.every and not flow.problems:
            print(f"{flow.name} comes around by itself only if your own schedule starts it. {overview.schedule(flow)}")
    if left := overview.left_over_lines():
        print("\n" + "\n".join(left))
    _changes_wait()
    return 0


def _look_after(args) -> int:
    """Keep a flow that looks left over, put one away, take it back, or let go what is noted of steps it no longer has."""
    from . import agreed, overview

    name, by = args.flow, " ".join(args.by.split())
    if not name:
        raise SystemExit(f"Say which flow: churchkit flows {args.action} NAME")
    if not flows.NAME.fullmatch(name):
        raise SystemExit(f"{name!r} is no flow's name.")
    here, there = FLOWS / f"{name}.toml", flows.put_away(name)
    if args.action == "tidy":
        flow = flows.get(name)
        if problems := flow.problems or ([why] if (why := agreed.stops(flow, None)) else []):
            raise SystemExit(f"Nothing was tidied: {problems[0]}")
        count = 0
        with records.BOOKS:
            for record in [run] if flow.on == "church" and (run := records.run_of(name)) else [] if flow.on == "church" else records.every(on=flow.on):
                if name in progress.flows(record) and (gone := flows.tidy(flow, record)):
                    records.save(record)
                    count += 1
                    print(f"{records.ref(record)}: {', '.join(gone)} is no longer noted as a step. What was done and said there is in its history (`churchkit show {records.ref(record)}`).")
        print("" if count else f"Nothing is noted of a step that {name} does not have.", end="" if count else "\n")
        return 0
    if not by:
        raise SystemExit(f"This is the church's to say. Ask them, and then: churchkit flows {args.action} {name} --by WHO")
    if args.action == "keep":
        flow = flows.get(name)
        overview.note(name, "keep", by, next((s.why for s in overview.seen() if s.flow.name == name), []))
        print(f"{flow.name} is kept, by the word of {by}. You will not be told again that it looks left over.")
        return 0
    if args.action == "back":
        if not there.exists():
            raise SystemExit(f"{name} is not among the flows that were put away.")
        if here.exists():
            raise SystemExit(f"flows/{name}.toml is there already. Give one of the two another name first.")
        was = overview.answers().get(name, {}).get("file")
        same = "as it was" if was == overview.digest(there) else "and its file was changed while it was put away: look at it before anything runs on it" if was else "as its file stands now"
        there.rename(here)
        overview.note(name, "keep", by, [])
        print(f"{name} is back in flows/, {same}. That was the word of {by}. What was taken off it before is not on it: `churchkit join {name} SERMON` puts one on it.")
    else:
        if not here.exists():
            raise SystemExit(f"{name} is put away already." if there.exists() else f"There is no flow named {name!r} in flows/.")
        if left := overview.unfinished(flows.every()[name]):
            refs = [records.ref(r) for r, _ in left]
            print(f"Nothing was put away yet. {len(left)} {'is' if len(left) == 1 else 'are'} not finished on {name}:")
            print("\n".join(f"  {records.called(r) or records.ref(r)} ({records.ref(r)}), {what}" for r, what in left[:30]) + (f"\n  and {len(left) - 30} more" if len(left) > 30 else ""))
            if records.is_run(left[0][0]):
                print(f"Finish it first: churchkit next {name}")
            else:
                print(f"Tell the church what they are. Finish each, or take it off the flow (what was done, and any yes, stays in its history):\n  churchkit leave {name} {' '.join(refs)}")
            return 1
        if there.exists():
            raise SystemExit(f"flows/put-away/{name}.toml is there already, from before. Take that file out, or give one of the two another name.")
        why = next((s.why for s in overview.seen() if s.flow.name == name), [])
        there.parent.mkdir(exist_ok=True)
        here.rename(there)
        here.with_suffix(".md").unlink(missing_ok=True)  # the kit wrote it, and writes it again
        overview.note(name, "away", by, why, file=overview.digest(there))
        print(f"{name} is put away, by the word of {by}. It is in flows/put-away/, nothing starts it, and what was done on it stays known. To take it back: churchkit flows back {name}\n"
              f"If something starts it by the clock (your own schedule), take that out too.")
    flows.write_pages()
    if any(c.key == f"flow {name}" for c in agreed.changes()):
        print("This changed a flow, so it counts once somebody who may has said yes to it. Until then everything goes on as it was: churchkit agree")
    return 0


def _many(flow: flows.Flow, count: int) -> str:
    """How many of them, in words: "1 sermon", "2 clips"."""
    from .overview import _many as counted

    return counted(count, flow.on)


def cmd_run(args) -> int:
    from . import agreed, who_may

    said = " ".join(args.flow.split()).casefold()
    flow = next((f for f in flows.every().values() if f.action and f.action.casefold() == said), None)
    if flow is None and (line := next((a for a in agreed.table().then if a.casefold() == said), "")):
        raise SystemExit(f"\"{line}\" is a line in config/{who_may.FILE} without `yes`, so it says who may ask for that, and there is nothing to put to anybody. To have people say yes to it together, "
                         "write how many beside whom, in the same braces: yes = 1 means that one is enough, and \"all\" is everybody. Then: churchkit agree")
    flow = flow or flows.get(args.flow)
    about = " ".join(args.about.split())
    if flow.on != "church":
        raise SystemExit(f"The flow {flow.name!r} works on sermons. Begin sermons on it with `churchkit start {flow.name}`.")
    if problems := flows.problems(flow):
        raise SystemExit(f"{'config/who-may.toml' if flow.action else f'flows/{flow.name}.toml'} has problems:\n  " + "\n  ".join(problems))
    if flow.action and not about:
        raise SystemExit(f"Say what it is, whole, since a yes is to that: churchkit run \"{flow.action}\" --about \"...\"")
    if flow.action and (asks := re.search(r"([^.?!]*\?)(?=[\s)]|$)", re.sub(r"\"[^\"]*\"|\u201c[^\u201d]*\u201d", "", about))):
        raise SystemExit(f"Nothing was put to anybody: that asks something (\"{asks[1].strip()}\"), and here people are asked for a yes or a no.\n"
                         "If you want to know what somebody thinks or saw, ask them: churchkit ask --to WHO \"...\"\n"
                         f"If it takes their yes, say what is to be done, whole and with no question in it, and run this again. A question that is part of the text itself goes in quotes.")
    before = records.run_of(flow.name)
    if before and about and flows.about(before) == about and not flows.closed(flow, before) and any(e.get("answers") for e in progress.steps(before, flow.name).values()):
        raise SystemExit(f"That is what was put to them already, and what they said to it stands: churchkit next {flow.name}")
    if before and not flows.closed(flow, before) and progress.steps(before, flow.name) and not args.again:
        raise SystemExit(f"The last run of {flow.name!r} is not finished (`churchkit next {flow.name}` says what is left). "
                         "To leave it and begin afresh, add --again.")
    with records.BOOKS:
        record = records.begin_run(flow.name, flow.title, about)
        if about:
            flows.said_before(flow, record)
            records.save(record)
            flows.note_waiting(flow, record)
    print(f"Began a run of {flow.name}. " + (f"`churchkit next {flow.name}` says whom to ask." if flow.action else f"`churchkit go {flow.name}` does what code can; `churchkit next {flow.name}` says what is left."))
    return 0


def cmd_start(args) -> int:
    flow = flows.get(args.flow)
    if flow.on == "church":
        raise SystemExit(f"The flow {flow.name!r} runs for the church as a whole, on no sermon. Begin a run with `churchkit run {flow.name}`.")
    if problems := flows.problems(flow):
        raise SystemExit(f"flows/{flow.name}.toml has problems:\n  " + "\n  ".join(problems))
    step = runner.start_step(flow)
    if step is None and flow.on != contracts.SERMON:
        return _begin(flow, _pairs(args.rest))
    if step is None:
        raise SystemExit(f"The flow {flow.name!r} has no step that begins sermons. Put existing sermons on it with `churchkit join`. "
                         "For one that begins a sermon at its date, with no recording yet, make the tool `plan` its first step: flows/examples/sunday.toml is one.")
    try:
        result = runner.start(flow, step, _pairs(args.rest))
    except runner.Refused as refused:
        print("\n".join(refused.reasons))
        return 1
    except runner.NotYet as later:
        print(f"{step.tool}: not yet: {later}")
        return 0
    if result["added"] or result["updated"] or not result.get("asked"):
        print(f"{step.tool}: {result['added']} new, {result['updated']} updated")
    for record in result["records"][:20]:
        what = result.get("changed", {}).get(records.ref(record))
        print(f"  {records.ref(record)}" + (f" (changed: {', '.join(what)})" if what else ""))
    for line in (*result.get("said", ()), *result.get("asked", ())):
        print(line)
    return 1 if result.get("asked") else 0


def _begin(flow: flows.Flow, given: dict) -> int:
    """Begin a record of a type that is not a sermon, from what a person says, in a flow
    with no step that does it."""
    kind = contracts.types()[flow.on]
    for piece, value in given.items():  # a name such as "2026" was read as a number
        if piece in kind.pieces and not isinstance(value, str) and contracts.validate(piece, value) and not contracts.validate(piece, str(value)):
            given[piece] = str(value)
    try:
        result = runner.take_things(flow, [{"pieces": given}])
    except runner.Refused as refused:
        print("\n".join(refused.reasons))
        return 1
    print(f"{records.ref(result['records'][0])}: {'begun' if result['added'] else 'there already' + (', and updated' if result['updated'] else '')}")
    return 0


def _typed(flow: flows.Flow, step_id: str, record: dict) -> str:
    """A step as it is typed: with its flow's name in front, when it is on another that has
    a step called the same."""
    shared = any(f.name != flow.name and step_id in f.steps for f in _flows_of(record))
    return f"{flow.name}.{step_id}" if shared else step_id


def _next_lines(flow: flows.Flow, record: dict) -> list[str]:
    """What is waiting, to be printed: each pause's question is put by saying it here."""
    lines = []
    if line := flows.ask_line(flow, record):
        lines.append(f"  ask     {line}")
        for wanted in flows.to_ask(flow, record):
            waits = f"{', '.join(wanted['waits'])} {'waits' if len(wanted['waits']) == 1 else 'wait'} for it. " if wanted["waits"] else ""
            later = f"If nobody gives it, {wanted['later']} can. " if wanted["later"] else ""
            how = (f"churchkit do {records.ref(record)} {wanted['by']} --file PATH" if wanted["by"]
                   else f"churchkit set {records.ref(record)} {wanted['piece']} {'PATH' if contracts.pieces()[wanted['piece']].kept in ('file', 'work') else '\"...\"'}")
            lines.append(f"            {wanted['piece']}: {waits}{later}{how}")
        lines += [f"            {line}" for line in asking.lines(flow, None, record, "")]
    try:
        from .design import weekly

        lines += [f"  tell    {line}" for line in weekly.will_be_plain(flow, record)]
    except ImportError:  # the programs that draw are not on this machine: nothing is made here either
        pass
    over = flows.finished(flow, record)  # but for a pause added since, which is not asked
    for step_id, where in flows.state(flow, record).items():
        step = flow.steps[step_id]
        label, who = flows._label(step), flows._DOERS[flows.doer(step)]
        if over and step.is_pause:
            continue
        if where["state"] == "ready" and step.by_agent:
            lines.append(f"  ready   {step_id}: you check this yourself. {step.pause.strip()}\n"
                         + "".join(f"            {line}\n" for line in (*question.for_the_agent(step), *flows.put_question(flow, step, record)))
                         + f"            {runner.looked_up(record, _typed(flow, step_id, record))}")
        elif where["state"] == "ready" and step.is_pause:
            lines.append(f"  ready   {step_id}: a pause for a person. {step.pause.strip()}\n"
                         + "".join(f"            {line}\n" for line in question.for_the_agent(step))
                         + (f"            what is put to them: {put}\n" if (put := flows.about(record)) else "")
                         + "".join(f"            {line}\n" for line in flows.put_question(flow, step, record))
                         + ("\n".join(f"            {line}" for line in whom) if (whom := asking.lines(flow, step, record, _typed(flow, step_id, record)))
                            else f"            when it has happened: churchkit pass {records.ref(record)} {_typed(flow, step_id, record)} --by WHO")
                         + "".join(f"\n            and with what they say, {line}" for line in flows.at_approval(flow, step_id)))
        elif where["state"] == "ready" and (trial := runner.awaiting_trial(step)):
            lines.append(f"  ready   {step_id}: {label} ({who}), held for the trial: {trial}\n"
                         f"            churchkit do {records.ref(record)} {_typed(flow, step_id, record)}")
        elif where.get("left"):
            lines.append(f"  later   {step_id}: {label} ({who}), {flows.LEFT}")
        elif where.get("not_yet"):
            lines.append(f"  later   {step_id}: {label} ({who}), not yet: {where['not_yet']}")
        elif where["state"] == "ready":
            lines.append(f"  ready   {step_id}: {label} ({who}){f', again: {where['why']}' if where['why'] else ''}\n            churchkit do {records.ref(record)} {_typed(flow, step_id, record)}")
        elif where.get("new"):
            lines.append(f"  note    {step_id}: {where['why']}")
        elif where["state"] == "blocked":
            lines.append(f"  blocked {step_id}: {label}: {where['why']}")
        elif where["state"] == "waiting":
            lines.append(f"  {'missed ' if where.get('day') == 'over' else 'later  '} {step_id}: {label} ({who}), {where['why']}")
    return lines


def _old_lines(flow: flows.Flow, record: dict) -> list[str]:
    """What still shows how it was, unless a pause that waits has just said so."""
    if any(flow.steps[s].is_pause and w["state"] == "ready" for s, w in flows.state(flow, record).items()):
        return []
    return [f"  note    {line}" for line in flows.still_old(flow, record)]


def _sermons_to_begin() -> list[str]:
    """Each order of service still to come that has a sermon in it, and no sermon begun on
    its date."""
    from . import services
    from .settings import settings as church

    today = datetime.now(ZoneInfo(church()["church"]["timezone"])).date().isoformat()
    begun = {r.get("date") for r in records.every()}
    out = []
    for service in records.every(include_hidden=False, on="service"):
        if service["date"] < today or service["date"] in begun or not services.sermons(service):
            continue
        begun.add(service["date"])
        by_date = [f for f in flows.every().values() if f.on == contracts.SERMON and (step := runner.start_step(f))
                   and [name for name, spec in flows.tool_of(step).takes.items() if spec.get("required")] == ["date"]]
        how = (f"churchkit start {by_date[0].name} --date {service['date']}" if by_date
               else "the church has no flow that begins a sermon at its date. flows/examples/sunday.toml is one")
        out.append(f"{records.ref(service)}  has a sermon in it, and no sermon is begun for {service['date']}\n            {how}")
    return out


def cmd_next(args) -> int:
    from . import newer

    look = newer.Look()
    code = _next(args)
    if line := look.line():
        print(f"\n{line}", file=sys.stderr)
    return code


def _next(args) -> int:
    for flow in flows.every().values():
        if not args.flow or flow.name == args.flow:
            for line in runner.take_up_changed(flow):
                print(line)
    if args.sermon:
        chosen = [_sermon(args.sermon)]
    else:
        chosen = [r for on in contracts.types() for r in records.every(include_hidden=False, on=on)
                  if progress.flows(r) and (not args.flow or args.flow in progress.flows(r))]
        chosen += [run for name, flow in flows.every().items() if flow.on == "church" and (not args.flow or name == args.flow)
                   for run in [records.run_of(name)] if run]
    shown = 0
    for record in sorted(chosen, key=records.sort_key, reverse=True):
        if args.sermon:
            _flow_of(record)
        mine = [f for f in _flows_of(record) if not args.flow or f.name == args.flow]
        for n, flow in enumerate(mine):
            lines = _next_lines(flow, record)
            done = not lines
            if n == len(mine) - 1 and runner.missing_from_feed(record):
                lines.append("  later   podcast: posted to Spotify, and not yet found in the show's feed, so its page has no sound "
                             "to play. `churchkit go` adds the feed's entry once the feed shows the episode.")
            if args.sermon or lines:
                lines += _old_lines(flow, record)
                print(f"{records.ref(record)}  (flow: {flow.name})")
                print("\n".join(["  every step is done", *lines] if done else lines))
                shown += 1
    if not args.sermon and not args.flow:
        from . import library

        for line in (*_sermons_to_begin(), *library.to_ask()):
            print(line)
            shown += 1
    from . import agreed, faults, overview, skills

    for line in [*faults.for_next(), *(skills.not_shared() if not args.sermon and not args.flow else []), *(overview.due() if not args.sermon and not args.flow else []), *agreed.in_short()]:
        print(line)
        shown += 1
    if not shown:
        print("Nothing is waiting: every sermon on a flow has finished it.")
    return 0


SEND = "Send the picture as it is. Never draw or describe a flow from your own head: what you leave out, nobody can say yes to."


def _picture(name: str, image) -> Path:
    from . import draw

    path = records.WORK / "_kit" / name if isinstance(name, str) else name
    path.parent.mkdir(parents=True, exist_ok=True)
    draw.fewer(image).save(path, "PNG", optimize=True)
    return path


def cmd_map(args) -> int:
    from . import draw, overview, plainly

    if args.to or args.was:
        return _map_change(args)
    if args.means:
        raise SystemExit("--means goes with --to or --was: it says what a change means for people.")
    if not args.what:
        if not flows.every():
            raise SystemExit("This church has no flows yet. Examples are in flows/examples/, and `churchkit map examples/weekly` makes a picture of one.")
        print(f"{_picture('map-all.png', overview.draw())}\na picture of all the church's flows, made to be read on a phone. {SEND}\nThe same in words, to send as they are:\n\n{overview.words()}")
        if left := overview.left_over_lines():
            print("\n(for you, and not to send)\n" + "\n".join(left))
        return 0
    if args.what == "people":
        return _map_people()
    record, example = None, args.what.removeprefix("flows/").removesuffix(".toml")
    if args.what.startswith("flows/"):  # a flow by its file, also one that is called "people"
        args.what = example
    if example.startswith("examples/"):
        flow = flows.every(FLOWS / "examples").get(example.removeprefix("examples/"))
        if flow is None:
            raise SystemExit(f"There is no example named {example.removeprefix('examples/')!r}: {', '.join(flows.every(FLOWS / 'examples'))}.")
    elif args.what in flows.every() or flows.put_away(args.what).exists():
        flow = flows.get(args.what)
        record = records.run_of(flow.name) if flow.on == "church" else None
    else:
        record = _sermon(args.what)
        flow = _flow_of(record)
    if problems := flows.problems(flow):
        raise SystemExit(f"flows/{flow.name}.toml has problems:\n  " + "\n  ".join(problems))
    whose = "People" if plainly.named(flow) else "You"
    if record is None:
        path = _picture(f"map-{flow.name}.png", draw.of_flow(flow.title, overview.with_next(flow, plainly.boxes(flow)), whose))
        print(f"{path}\na picture of the flow {flow.name}, made to be read on a phone. {SEND}")
        return 0
    flows.note_waiting(flow, record)
    boxes, looks = plainly.boxes_of(flow, record)
    under = [f"{day:%A}, {day:%B} {day.day}, {day.year}"] if record.get("date") and (day := datetime.fromisoformat(record["date"])) else []
    under += [flow.title, *filter(None, [flows.ask_line(flow, record)])] if not records.is_run(record) else [flows.about(record)] if flows.about(record) else []
    path = _picture(records.work_folder(record) / "map.png", draw.of_flow(str(records.called(record)), boxes, whose, looks, under))
    print(f"{path}\na picture of where {records.ref(record)} is in its flow, made to be read on a phone. {SEND}")
    return 0


def _map_people() -> int:
    """Who is who, and who gets asked what."""
    from . import agreed, people, people_picture as them

    if where := agreed.elsewhere() or agreed.misplaced():
        raise SystemExit(where[0].upper() + where[1:])
    if people.any_here():
        print(f"{_picture('who-is-who.png', them.who_is_who())}\nwho is who, how each is reached, and what they may do")
    print(f"{_picture('who-gets-asked.png', them.who_is_asked())}\nwho gets asked what, and what happens when nobody answers\n"
          "Both are made to be read on a phone. Send them as they are, and never draw or describe this from your own head.\n"
          "People's names are on them: send them only to those in the church who may see that, and put them in no post, no report, no page and nothing that is saved.\n"
          "The same in words, to send as they are:\n")
    print("\n\n".join([*([them.words_who()] if people.any_here() else []), them.words_asked()]))
    if mend := them.to_mend():
        print("\n(for you, and not to send)\nBring this up with the church once, and ask what they want (docs/people.md):\n" + "\n".join(f"  {line}" for line in mend))
    return 0


def _map_change(args) -> int:
    """A change to a flow, before and after."""
    from . import difference, draw, plainly

    if args.to and args.was:
        raise SystemExit("--to shows a draft beside the flow as it is, and --was the flow as it is beside what it was. Give one of them.")
    name = args.what
    if not flows.NAME.fullmatch(name):
        raise SystemExit("Say which flow: churchkit map FLOW --to DRAFT.toml")
    here = flows.every().get(name)
    if args.to:
        draft = Path(args.to) if Path(args.to).is_file() else ROOT / args.to
        if not draft.is_file():
            raise SystemExit(f"{args.to} is not there. Copy flows/{name}.toml to work/{name}.toml, change the copy, and name it here.")
        old, new = here, flows.load(draft, name=name)
    else:
        old, new = difference.as_agreed(name) if args.was == "agreed" else difference.as_saved(name, args.was), here
        if new is None:
            raise SystemExit(f"There is no flow named {name!r} now.")
        if old is None:
            raise SystemExit(f"Nobody has agreed to the flow {name!r} before, so there is nothing to compare. `churchkit map {name}` shows it whole." if args.was == "agreed" else f"flows/{name}.toml is not in {args.was!r}.")
    for flow, of in ((old, "as it was" if args.was else "as it is"), (new, "as it would be" if args.to else "as it is")):
        if flow and (problems := flows.problems(flow)):
            raise SystemExit(f"The flow {name!r}, {of}, has problems:\n  " + "\n  ".join(problems))
    after = [f"When they have said yes: copy {args.to} over flows/{name}.toml, then `churchkit flows write`. If they say no, nothing has changed."] if args.to else []
    if old is None:
        path = _picture(f"map-{name}-change.png", draw.of_flow(new.title, plainly.boxes(new), "People" if plainly.named(new) else "You", under=["A new flow. Nothing starts until you say yes."]))
        print("\n".join([f"{path}\nthe flow {name} would be new, so this is all of it. {SEND}", *after]))
        return 0
    change = difference.between(old, new)
    if not change:
        print(f"Nothing in how {name} works is different.")
        return 0
    means = difference.meanings(args.means, change)
    path = _picture(f"map-{name}-change.png", difference.draw(old, new, means, asks=args.was in ("", "agreed")))
    print("\n".join([f"{path}\nwhat would change in {name}, before and after. {SEND}" if args.to else f"{path}\nwhat changed in {name}, before and after. {SEND}", "", "Everything that is different:", *difference.in_words(change, means), "", *after]).rstrip())
    return 0


def _done(record: dict, do) -> int:
    """Do one step, print how it went, and say it if a page comes off the website by it."""
    before = _page(record)
    flows.note_all_waiting(record)
    code = _print_result(do())
    now = runner._reread(record)
    flows.note_all_waiting(now)
    _say_of_the_page(before, now)
    return code


def cmd_do(args) -> int:
    record = _sermon(args.sermon)
    flow, step = _step_of(record, args.step)
    return _done(record, lambda: runner.do(flow, step, record, again=args.again, done=args.done, note=args.note,
                                           args={"file": args.file} if args.file else None))


def cmd_go(args) -> int:
    asked: list[str] = []  # what a person must say before a recording can be taken in: printed last
    try:
        return _go(args, asked)
    finally:
        if asked:
            print("\n" + "\n".join(asked))


def _go(args, asked: list[str]) -> int:
    if args.sermons:
        chosen = [_sermon(s) for s in args.sermons]
        by_flow: dict[str, list[dict]] = {}
        for flow in dict.fromkeys(f.name for record in chosen for f in _flows_of(record)):
            for line in runner.take_up_changed(flows.get(flow)):
                print(line)
        chosen = [runner._reread(record) for record in chosen]
        for record in chosen:
            _flow_of(record)
            for flow in _flows_of(record):
                by_flow.setdefault(flow.name, []).append(record)
    else:
        names = [args.flow] if args.flow else list(flows.every())
        by_flow = {}
        for name in names:
            flow = flows.get(name)
            if args.start and (step := runner.start_step(flow)) and flows.doer(step) == "code":
                try:
                    result = runner.start(flow, step, {})
                    print("\n".join([f"{step.tool}: {result['added']} new, {result['updated']} updated", *result.get("said", ())]))
                    asked += result.get("asked", ())
                except runner.Refused as refused:
                    print(f"{step.tool}: " + "\n  ".join(refused.reasons))
                except runner.NotYet as later:
                    print(f"{step.tool}: not yet: {later}")
            for line in runner.take_up_changed(flow):
                print(line)
            todo = []
            for record in runner.on_flow(flow):
                if not flows.finished(flow, record):
                    todo.append(record)
                    with records.BOOKS:
                        runner._freshen(record)
                        allowed = record.get("public")  # the flow may have been changed since: with no pause left, say
                        records.settle_public(record)
                        if record.get("public") != allowed:
                            records.save(record)
                else:
                    with records.BOOKS:
                        runner._freshen(record)
                        if flows.close(flow, record):  # finished by a step that was skipped: note it
                            records.save(record)
            by_flow[name] = sorted(todo, key=records.sort_key, reverse=True)[: args.limit]
    ran = failed = 0
    waiting: list = []
    missed: list = []  # what was to go out on a day that is over
    moved: list = []  # the sermons whose page came off the website, or is held back, by what was done
    for name, sermons in by_flow.items():
        flow = flows.get(name)
        if problems := flows.problems(flow):
            raise SystemExit(f"flows/{flow.name}.toml has problems:\n  " + "\n  ".join(problems))
        sermons = [runner._reread(record) for record in sermons]  # another flow it is on may have done something for it
        pages = [_page(record) for record in sermons]
        result = runner.go(flow, sermons)
        moved += [(before, records.ref(now), now) for before, record in zip(pages, sermons) if _page(now := runner._reread(record)) != before]
        missed += [line for line in result["missed"] if line not in missed]
        ran, failed, waiting = ran + result["ran"], failed + result["failed"], waiting + result["waiting"]
    # A sermon on Spotify with no entry from the show's feed, finished or not (K21).
    looked = [_sermon(s) for s in args.sermons] if args.sermons else records.every(include_hidden=False)
    if runner.fill_from_feed(looked):
        print("  the sermons' records changed: `churchkit save \"Feed entries\"` sends them, and the website then plays their sound")
    print(f"\nran {ran} steps" + (f", {failed} did not finish" if failed else ""))
    if waiting:
        print("waiting:")
        for sermon_id, step, who in waiting[:40]:
            print(f"  {sermon_id}  {step}: {who}")
        if len(waiting) > 40:
            print(f"  and {len(waiting) - 40} more")
    for before, sermon_id, record in moved:
        _say_of_the_page(before, record, f"{sermon_id}: ")
    for line in missed:
        print(f"to tell the church: {line}")
    from . import agreed

    print("".join(f"{line}\n" for line in agreed.in_short()), end="")
    return 1 if failed else 0


def cmd_pass(args) -> int:
    with records.BOOKS:
        return _pass(args)


def _pass(args) -> int:
    record = _sermon(args.sermon)
    _flow_of(record)
    mine = _flows_of(record)
    pauses = {f.name: [s.id for s in f.steps.values() if s.is_pause] for f in mine}
    if not any(args.step.rpartition(".")[2] in ids for ids in pauses.values()):
        raise SystemExit(f"'{args.step}' is not a pause in the flow {_and_flows(mine)}. Its pauses: "
                         f"{', '.join(i for ids in pauses.values() for i in ids) or 'none'}.")
    flow, step = _step_of(record, args.step)
    if not step.is_pause:
        raise SystemExit(f"'{args.step}' is not a pause in the flow {flow.name!r}. Its pauses: {', '.join(pauses[flow.name]) or 'none'}.")
    from . import asking, people_commands

    if args.way and asking.look(flow, step, record):
        return people_commands.answer(record, args.step, _step_of, args.by, args.way, "yes", args.words or args.note, args.seen)
    outcome = runner.pass_pause(flow, step, record, args.by, args.note or args.words, args.seen)
    print(f"{records.ref(record)} {step.id}: {outcome}")
    if outcome == "passed":
        for line in flows.at_approval(flow, step.id):
            print(f"  now, with what they said: {line}")
    return 0 if outcome in ("passed", "already passed") else 1


def _and_flows(found: list) -> str:
    return " or ".join(repr(f.name) for f in found)


def _page(record: dict) -> str:
    """Where a sermon's page stands: "on" the website, the pause that alone holds it back, or ""."""
    if not records.is_sermon(record):
        return ""
    return "on" if records.is_public(record) else records.held_back(record)


def _say_of_the_page(before: str, record: dict, name: str = "") -> None:
    """In one line, that what was just done takes a sermon's page off the website, or holds it back."""
    now = _page(record)
    if now == before or now == "on" or not now and before != "on":
        return
    until = f" until someone says yes at '{now}'" if now else (", because it is hidden" if records.hidden(record) else
                                                               " until it has a title, a date, and something to play or to read")
    print(f"  {name}its page {'comes off the website' if before == 'on' else 'is held back from the website'}{until}")
    from . import clips

    if records.hidden(record) and (still := clips.out_there(record)):
        print("  clips of it that are posted stay where they are until somebody takes them down there:\n" + "\n".join(f"    {line}" for line in still))


def _states(record: dict) -> dict:
    """Where each step stands, by flow."""
    return {flow.name: flows.state(flow, record) for flow in _flows_of(record)}


def _say_what_follows(record: dict, before: dict) -> None:
    """After a piece was changed: what is to be done again because of it, and what still
    shows it as it was."""
    from . import edges

    for line in edges.said_of_another(record):
        print(f"  {line}: churchkit set {records.ref(record)} sermon_bounds '{{\"start\": START, \"end\": END}}'")
    old: list[str] = []
    for flow in _flows_of(record):
        now, was = flows.state(flow, record), before.get(flow.name, {})
        opened = [s for s, w in now.items() if was.get(s, {}).get("state") == "done" and w["state"] != "done"]
        again = [s for s in opened if not flow.steps[s].is_pause]
        if again:
            print(f"  to be done again: {', '.join(again)}. `churchkit go` does what code can; `churchkit next` says the rest.")
        if asked := [s for s in opened if flow.steps[s].is_pause]:
            print(f"  to be asked again, since what was approved has changed: {', '.join(asked)}. The yes that was given does not count for it.")
        for step_id in flows.asked(flow, record):
            if now[step_id]["state"] != "done" and (different := flows.since_put(flow, flow.steps[step_id], record)):
                print(f"  the question at '{step_id}' is out, and the {flows.names(different)} changed since it was put. It must be asked afresh, "
                      "about what is there now. A yes to the old one does not count.")
        old += [line for line in flows.still_old(flow, record) if line not in old]
    for line in old:
        print(f"  {line}")


def _whose_word(args) -> None:
    """Stop where the church says who may correct what it keeps, and this is nobody's of them."""
    from . import agreed, people

    whose = agreed.table().whose("correct") if people.any_here() or agreed.begun() else ()
    if whose or args.by:
        if not args.by:
            raise SystemExit(f"Say whose word this is: --by WHO. The church has written down who may correct what it keeps: {agreed.whom_for('correct')}")
        person = people.find(args.by)
        if whose and not agreed.may(person, "correct"):
            raise SystemExit(f"{person.name or person.id} may not correct what the church keeps. That takes: {agreed.whom_for('correct')}")
        if contracts.kept(people.KIND) == "repository":
            args.note = f"{args.note.rstrip('. ')}. By {person.name or person.id}" if args.note.strip() else f"By {person.name or person.id}"


def _shown_past_a_pause(record: dict, args) -> None:
    """Stop where a sermon is to be shown by a word, and a pause that says whom it asks still holds it: that takes
    somebody who may settle it, by name, with the way they said it and their words, as an answer does. Those are
    kept with the change."""
    from . import agreed, people

    if not agreed.begun():
        return
    asks = lambda f, s: s.is_pause and asking.look(f, s, record) is not None
    pause = flows.unapproved(record)
    held = f"it waits for the answer at '{pause}'" if pause and any(asks(f, f.steps[pause]) for f in flows.under_way(record) if pause in f.steps) else flows.waits_for_a_word(record)
    held = held or flows.left_unanswered(record)
    if not held and (gone := flows.unread(record)):
        held = f"flows/{gone[0]}.toml is not there or cannot be read, so whether it waits for an answer is not known"
    if held:
        person = people.find(args.by) if args.by else None
        if person is None or not agreed.may(person, "settle"):
            raise SystemExit(f"Not shown: {held}. To show it all the same takes the word of {flows.to_settle(record)}")
        who = person.name or person.id
        if not args.way or not args.words.strip():
            raise SystemExit(f"Not shown: {held}. {who} may settle it. Ask them first, whether it is to go out all the same, and then write down how they said it and their words: "
                             f"--by {person.id} --way WAY --words \"what they said\"")
        agreed.check_way(person, args.way)
        asking.no_address(args.words)
        said = f"{args.way}: \u201c{' '.join(args.words.split())}\u201d"
        args.note = " ".join(filter(None, [args.note.strip(), said]))
    flows.answered(record)


def cmd_set(args) -> int:
    _whose_word(args)
    with records.BOOKS:
        record = _sermon(args.sermon)
        page = _page(record)
        flows.note_all_waiting(record)
        code = _set(record, args)
    _say_of_the_page(page, record)
    return code


def _set(record: dict, args) -> int:
    if (args.way or args.words) and args.piece != "public":
        raise SystemExit("--way and --words go with `public true --by WHO`, where somebody settles that a sermon or a clip goes out. For why something is corrected: --note")
    before = _states(record)
    if args.piece == "public" and records.kind_of(record) == "clip" and flows.left_unanswered(record):  # a clip has no page: only that it may go out again
        _shown_past_a_pause(record, args)
        history.add(record, "noted", by="person", note=f"It may go out, though it was taken off a flow before its answer. {args.note}".strip())
        records.save(record)
        print(f"{records.ref(record)}: it may go out")
        return 0
    if not records.is_sermon(record):
        return _set_on_a_thing(record, args.piece, args.value, args.note)
    if args.piece in ("public", "hidden"):
        word = args.value.strip().lower()
        if word not in ("true", "yes", "1", "false", "no", "0"):
            raise SystemExit(f"{args.piece!r} is true or false, and {args.value!r} is neither. Nothing was set. To {'show it' if args.piece == 'public' else 'hide it'}: "
                             f"churchkit set {records.ref(record)} {args.piece} true. To {'hide it' if args.piece == 'public' else 'have its flow decide again'}: churchkit set {records.ref(record)} {args.piece} false")
        yes = word in ("true", "yes", "1")
        shown = yes if args.piece == "public" else not yes
        if args.piece == "public" and shown:
            _shown_past_a_pause(record, args)
        left = records.LEFT if records.left_waiting(record) else history.source(record, "public").get("was", "")
        record["public"] = shown
        if args.piece == "hidden" and shown:  # no longer kept back: its flow decides again
            history.set_source(record, "public", "tool", left or "kit")
            record["public"] = False if left else bool(history.finished(record)) or None
        else:  # that nobody had said yes to it when it was taken off a flow is kept, for when it is no longer hidden
            history.set_source(record, "public", "person", was="" if shown else left)
        history.changed(record, "public", by="person", at=records.now(), note=args.note)
        records.save(record)
        print(f"{records.ref(record)}: public = {str(record['public']).lower()}")
        _say_left_waiting(record)
        return 0
    if args.piece == "note":  # a line shown under the transcript
        was = record.pop("note", None)
        if args.value.strip():
            record["note"] = args.value.strip()
        if records.kept_history(record) and record.get("note") != was:
            history.changed(record, "note", was, by="person", at=records.now(), note=args.note)
        records.save(record)
        print(f"{records.ref(record)}: note saved")
        return 0
    if args.piece in contracts.WAS_CALLED:
        now = contracts.called_now(args.piece)
        if args.piece in ("bounds", "altered"):
            print(f"({args.piece} is called {now} since 0.8)")
            args.piece = now
        elif args.piece == "duration":
            raise SystemExit("How long a sermon is, is no piece of its own: it is worked out from where the sermon starts and ends. "
                             f"To say that: churchkit set {records.ref(record)} sermon_bounds '{{\"start\": 0, \"end\": 1800}}'")
        else:
            raise SystemExit(f"{args.piece!r} is no piece since 0.8. Where the recording exists is `media`, and what was put out is `posts`: "
                             f"churchkit set {records.ref(record)} media '[{{\"at\": \"youtube\", \"url\": \"https://...\"}}]'. `churchkit pieces` lists them.")
    if args.piece not in contracts.pieces():
        raise SystemExit(f"{args.piece!r} is not a piece that can be set. `churchkit pieces` lists them.")
    try:
        value = json.loads(args.value)
    except json.JSONDecodeError:
        value = args.value
    if args.piece in ("transcript", "recording", "video", "picture", "subtitles") and not isinstance(value, dict):
        value = {"file": str(value)} if args.piece != "picture" or not str(value).startswith("https://") else {"url": value}
    if args.piece == "transcript" and set(value) == {"file"}:  # one that was kept, or written elsewhere, as data/transcripts/ has them
        try:
            value = json.loads(Path(value["file"]).expanduser().read_text(encoding="utf-8"))
        except (OSError, ValueError) as err:
            raise SystemExit(f"{value['file']} cannot be read as a transcript ({err}). Nothing was set. docs/data-format.md has how one is written.") from None
    if args.piece in (days.PIECE, days.WHERE):
        value = _day_or_places(record, args.piece, value)
    if args.piece == "recording":
        from . import media

        value = {**media.probe(Path(value["file"])), "fingerprint": media.fingerprint(Path(value["file"])), **value}
        value = {k: value[k] for k in ("file", "kind", "duration", "original", "fingerprint") if k in value}
    problems = contracts.validate(args.piece, [value] if args.piece in ("media", "posts") and isinstance(value, dict) else value)
    if problems:
        print("\n".join(problems))
        return 1
    if args.piece in ("media", "posts") and isinstance(value, dict):
        value = [value]
    mine = _flows_of(record)
    flow = next((f for f in mine if any("sermon_bounds" in flows.changes(s) for s in f.steps.values())), mine[0] if mine else None)
    if args.piece == "sermon_bounds" and flow and (refused := _cut_already(flow, record, value, args.further)):
        print(refused)
        return 1
    if args.piece in ("video", "subtitles") and flows.moving(flow, record):
        ref = records.ref(record)
        print(f"{ref}: its start or stop is being moved, and what is given now would keep the ends it has. Nothing was set.\n"
              f"  Give it once the new cut is made (`churchkit next {ref}` says what that waits for), made for the sermon as it is then.\n"
              f"  If the sermon is to stay as it is cut now: churchkit unset {ref} sermon_bounds. Then give it.")
        return 1
    undated = [each for f in mine or [None] for each in flows.undated(f, record)]
    there = {m["id"] for m in copies.media(record)}
    outcome = records.put(record, args.piece, value, by="person", note=args.note)
    flows.mark_old(record, undated)
    renamed = runner.settle_id(record)  # a sermon taken in with no title takes its real id once it has one
    records.save(record)
    print(f"{records.ref(record)}: {args.piece} {outcome}")
    if args.piece in (days.PIECE, days.WHERE):
        _say_when_and_where(record)
    for m in copies.media(record) if args.piece == "media" else ():
        if m["id"] not in there and (others := [o["id"] for o in copies.media(record, m["at"]) if o["id"] != m["id"]]):
            print(f"  there are {len(others) + 1} copies at {m['at']} now: {', '.join([*others, m['id']])}. If the new one is there in place of the other: ask first, and when they have said yes: "
                  f"churchkit unset {records.ref(record)} media.{others[0]} --replace")
    if renamed:
        print(f"  {renamed}")
    if args.piece == "sermon_bounds":
        from . import edges

        for line in edges.said(record):
            print(f"  {line}")
    _say_what_follows(record, before)
    for line in runner.shown_elsewhere(record):
        print(f"  {line}")
    return 0


def _being_cut(flow: flows.Flow, record: dict) -> str:
    """That the recording is being cut at this moment, or ""."""
    ref = records.ref(record)
    for step in flow.steps.values():
        if "sermon_bounds" in flows.changes(step):
            if (held := locks.take(ref, step.id)) is None:
                return f"{ref}: the recording is being cut just now."
            locks.let_go(held)
    return ""


def _came_with_it(record: dict, post: dict) -> bool:
    """Whether a post is of the longer recording that the sermon came in with, and not of the sermon: a tool that brings
    sermons in noted it, and there is more in that copy."""
    tool = tools.every().get(history.source(record, f"posts.{post['at']}").get("tool", ""))
    return bool(tool and tool.contract and tool.contract.scope == "start") and copies.longer(copies.one(record, post.get("media", "")) or {})


def _cut_already(flow: flows.Flow, record: dict, value: dict, further: bool) -> str:
    """For a new start and stop of a recording that is cut already: open the cut again, and
    say what they are counted on. Where the longer recording is still in work/, that is
    what is cut again, and `value` says so (`of`). Otherwise, why they cannot be taken, with
    how to begin again from the whole recording."""
    from . import edges

    if busy := _being_cut(flow, record):
        return f"{busy} Nothing was set. Run this again when that is done: it then says what to do."
    ref, now, bounds = records.ref(record), flows.state(flow, record), json.dumps(value)
    again = (records.get(record, "sermon_bounds") or {}).get("of") == "whole"  # set before, and not yet cut
    cut = next((s for s in flow.steps.values() if "sermon_bounds" in flows.changes(s) and (again or now[s.id]["state"] == "done")), None)
    if cut is None:
        return ""
    posted = [flows._label(s) for s in flow.steps.values() if flows.is_posting(s) and "done" in (flows.ledger(flow, record).get(s.id) or {})]
    by_a_step = {days.place_of(s) for s in flow.steps.values() if flows.is_posting(s) and "done" in (flows.ledger(flow, record).get(s.id) or {})}
    # By hand, or in another flow: it is out all the same. Not the longer recording that the sermon was cut from, such as the livestream.
    posted += [p["at"] for p in copies.posts(record) if p["at"] not in by_a_step and not _came_with_it(record, p)]
    flows.open_again(flow, record)  # its files, when it had finished on this machine
    held, why = edges.whole(record)
    opened = None  # the pauses to be asked again, once the cut is open
    # A video or subtitles a person gave are not made again, and would go out with the ends they have.
    given = [p for p in ("video", "subtitles") if records.has(record, p) and records.who_gave(record, p) == "person"]
    if given and (further or not posted):
        return "\n  ".join([f"{ref}: a person gave its {' and its '.join(given)}, which would stay as cut now. Nothing was set.",
                             "Ask the person. To have the kit make it again from the new cut, take it off, then set the start and stop again:",
                             *(f"churchkit unset {ref} {p} --replace" for p in given),
                             "If they will give another, cut as they want it, take this one off all the same, and hand that in after the cut "
                             f"(`churchkit set {ref} {given[0]} PATH`)."])
    if held and (further or not posted):
        before, after = edges.lead(flow)
        was = (round(held["start"] + before, 2), round(held["end"] - after, 2))
        if further:  # never more than there is now
            value.update(start=round(max(value["start"] + held["start"], was[0]), 2), end=round(min(value["end"] + held["start"], was[1]), 2))
        value.update(end=round(min(value["end"], held["length"]), 2), of="whole")
        if value["end"] <= value["start"]:
            return f"{ref}: the longer recording is {held['length']:.0f} seconds long. Nothing was set."
        opened = flows.cut_again(flow, record, cut, "a new start and stop were set since")
        print(f"  the longer recording is still here, so it is cut again from that, and nothing is transcribed or read again. Counted in the longer "
              f"recording, the sermon was {was[0]:g} to {was[1]:g} seconds, and is to be {value['start']:g} to {value['end']:g}.")
    elif further:
        print(f"  {why}\n  The new start and stop are counted on the cut recording.")
        opened = flows.cut_again(flow, record, cut, "a new start and stop were set since")
    if opened is not None:
        print(f"  Ask first. Run `churchkit next {ref}`: it puts the question, and says all there is to tell them. When they have said yes, "
              + "; ".join(f"churchkit pass {ref} {p} --by WHO" for p in opened) + ". Then `churchkit go` cuts it."
              if opened else "  `churchkit go` cuts it.")
        return ""
    said = f"{ref}: its recording is already cut (step '{cut.id}'), so a new start and stop would change nothing. Nothing was set."
    if posted:
        return f"{said}\n  It has been posted as it is ({', '.join(posted)}). Tell the person, and ask what they want done."
    fetched = any(flows.doer(flow.steps[a]) == "code" and "recording" in flows.gives(flow.steps[a]) and not flows._begins(flow.steps[a])
                  for a in flows.ancestors(flow, cut.id))
    lines = [f"churchkit unset {ref} {p}" + (" --replace" if p == "recording" and records.persons_own(record, p) else "") for p in ("recording", "transcript", "sections") if records.has(record, p)]
    lines += [] if fetched else [f"churchkit set {ref} recording PATH     (the whole recording, as it was before the cut)"]
    lines += ["churchkit go", f"churchkit next {ref}     (do the steps that are yours, and `churchkit go` again, until it asks about the cut)",
              f"churchkit set {ref} sermon_bounds '{bounds}'"]
    return "\n  ".join([said, why, f"If this only trims it further, counted on the recording as it is now: churchkit set {ref} sermon_bounds '{bounds}' --further",
                          "To cut it again from the whole recording, which is transcribed and read afresh:", *lines])


def _say_when_and_where(record: dict) -> None:
    over = [(s, place) for f in _flows_of(record) if flows.closed(f, record) for s in f.steps.values()
            if flows.is_posting(s) and (place := days.place_of(s)) in (record.get(days.WHERE) or ()) and not copies.posted(record, place)]
    for step, place in over:
        print(f"  it has finished its flow, so {place} is not posted to by itself. To do it now: churchkit do {records.ref(record)} {step.id} --again")
    if not over:
        print(f"  {days.line(record) or 'it is out already in every place it goes to'}")


def _day_or_places(record: dict, piece: str, text) -> str | list:
    try:
        return days.read(text) if piece == days.PIECE else days.read_places(record, text)
    except ValueError as wrong:
        raise SystemExit(str(wrong)) from None


def _set_on_a_thing(record: dict, piece: str, text: str, note: str = "") -> int:
    """`churchkit set` for a record of a type that is not a sermon."""
    before = _states(record)
    kind = contracts.types()[record["type"]]
    if piece not in kind.pieces:
        raise SystemExit(f"{piece!r} is not something {contracts.one(kind.name)} has. It has: {', '.join(kind.pieces)}.")
    copied = (record.get("from") or {}).get("at") if piece in ((record.get("from") or {}).get("seen") or {}) else ""
    try:
        value = json.loads(text)
    except json.JSONDecodeError:
        value = text
    if contracts.pieces()[piece].kept == "work" and isinstance(value, str):
        value = {"file": value}
    if piece in (days.PIECE, days.WHERE):
        value = text = _day_or_places(record, piece, value if isinstance(value, list) else text)
    if piece == "stretch":
        from . import clips

        try:
            value = clips.as_stretch(value)
        except ValueError as wrong:
            raise SystemExit(str(wrong)) from None
        if (sermon := clips.sermon_of(record)) and not contracts.validate(piece, value):
            value = clips.filled(value, sermon)
            print(f"  the words there: {clips.ends(value.get('said', '')) or 'none that the transcript has'}")
    if contracts.validate(piece, value) and not contracts.validate(piece, text):
        value = text
    if problems := contracts.validate(piece, value):
        print("\n".join(problems))
        return 1
    undated = [each for f in _flows_of(record) for each in flows.undated(f, record)]
    outcome = records.put(record, piece, value, by="person", note=note)
    flows.mark_old(record, undated)
    records.save(record)
    print(f"{records.ref(record)}: {piece} {outcome}")
    if piece in (days.PIECE, days.WHERE):
        _say_when_and_where(record)
    if copied:
        print(f"  It was read from {copied}. What you gave stands here, also when it is read again; when it is changed there, you are told.")
    _say_what_follows(record, before)
    for line in runner.shown_elsewhere(record):
        print(f"  {line}")
    return 0


def cmd_unset(args) -> int:
    """Take one piece off a sermon's record, with the note of what filled it. The piece
    is then missing, so a tool can fill it; a person's word no longer stands in the way."""
    _whose_word(args)
    with records.BOOKS:
        record = _sermon(args.sermon)
        args.piece = {"bounds": "sermon_bounds", "altered": "ai_content"}.get(args.piece, args.piece)
        for flow in _flows_of(record) if args.piece == "sermon_bounds" else ():
            if busy := _being_cut(flow, record):
                raise SystemExit(f"{busy} Nothing was taken off. Run this again when that is done.")
            if flows.moving(flow, record):  # no to a move: the sermon stays as it is cut
                flows.cut_stays(flow, record)
                records.save(record)
                print(f"{records.ref(record)}: the new start and stop are taken back, and the sermon stays as it is cut now")
                return 0
        page = _page(record)
        flows.note_all_waiting(record)
        flows.keep_page(record)
        code = _unset(record, args)
    _say_of_the_page(page, record)
    return code


def _unset(record: dict, args) -> int:
    piece, _, which = args.piece.partition(".")
    ref, at = records.ref(record), records.now()
    if piece in ("media", "posts", "wording", "places"):
        there = {"media": [m["id"] for m in copies.media(record)], "posts": [p["at"] for p in copies.posts(record)],
                 "wording": list(progress.words(record))}
        there["places"] = list(dict.fromkeys([*there["media"], *there["posts"]]))
        named = ", ".join(dict.fromkeys(there[piece])) or "none"
        if not which:
            raise SystemExit(f"Say which: `{piece}.youtube`. This sermon has: {named}.")
        if which not in there[piece]:
            raise SystemExit(f"{ref} has no {piece} called {which!r}. It has: {named}.")
        # `places.NAME` is what it was called before 0.8: the post there, and the copy it carried.
        wanted = [f"posts.{which}", f"media.{which}"] if piece == "places" else [args.piece]
        piece = "posts" if piece == "places" else piece
    elif piece not in contracts.pieces() or which:
        raise SystemExit(f"{args.piece!r} is not a piece that can be taken off. `churchkit pieces` lists them.")
    else:
        wanted = [piece]
    if (why := next(filter(None, (records.persons_own(record, w) for w in wanted)), "")) and not args.replace:
        raise SystemExit(f"{ref}: {why}. Nothing was taken off. Ask first: something else may be made in its place, and what a person did would have to be done again.\n"
                         f"  When they have said that it may go, or were the one who asked for it: churchkit unset {ref} {args.piece} --replace"
                         "   (as it is, it is kept in work/dropped/)")
    if piece in records.work_files():  # of one that has finished, its files are taken up again
        for flow in _flows_of(record):
            flows.open_again(flow, record)
    was = {w: record.get(w) for w in wanted}
    gone = [w for w in wanted if records.take_off(record, w)]
    if not gone:
        print(f"{ref}: has no {args.piece}")
        return 0
    if records.kept_history(record) or args.note or gone == ["transcript"]:  # that there was one is to be known: a clip has words of it
        for w in gone:
            if w.partition(".")[0] not in records.IN_THE_WORK:
                history.changed(record, w, was[w], by="person", at=at, note=args.note or "Taken off.")
    opened = [s for flow in _flows_of(record) for s in flows.reopen(flow, record, piece)]
    records.save(record)
    print(f"{ref}: {args.piece} taken off")
    if opened:
        print(f"  opened again, to be done afresh: {', '.join(opened)}. `churchkit next` says what comes next.")
    return 0


def cmd_note(args) -> int:
    """Add a note to a record's history."""
    text = " ".join(args.text).strip()
    if not text:
        raise SystemExit(f'Say what to note: churchkit note {args.sermon} "..."')
    with records.BOOKS:
        record = _sermon(args.sermon)
        if records.is_run(record):
            raise SystemExit(f"{args.sermon} is a run of a flow that works for the church as a whole, and has no history.")
        parts = [args.part] if args.part else []
        history.add(record, "noted", by=args.by, parts=parts, note=text)
        records.save(record)
    print(f"{records.ref(record)}: noted")
    return 0


def _version_order(text: str) -> tuple[int, ...]:
    from .version import _order

    return _order(text)


def cmd_find(args) -> int:
    """List the records whose part was made by a version of the kit older, or not older, than
    one: where a repair begins."""
    kind = args.type
    if kind not in contracts.types():
        raise SystemExit(f"There is no type {kind!r}. The types: {', '.join(contracts.types())}.")
    part = contracts.called_now(args.part) if args.part in ("bounds", "altered") else args.part
    base = part.partition(".")[0]
    if base not in contracts.types()[kind].pieces:
        raise SystemExit(f"{args.part!r} is not something {contracts.one(kind)} has. It has: {', '.join(contracts.types()[kind].pieces)}.")
    for given in (args.before, args.since):
        if given and not _version_order(given):
            raise SystemExit(f"{given!r} is not a version of the kit, such as 0.7.1.")
    found, unknown = [], 0
    for record in records.every(on=kind):
        if not records.has(record, base) and not records.source_of(record, part):
            continue
        held = records.source_of(record, part)
        for piece, entry in ([(part, held)] if held or "." in part or base not in ("media", "posts") else
                             [(k, v) for k, v in (record.get("sources") or {}).items() if k.startswith(base + ".") and k.count(".") == 1]):
            if args.tool and entry.get("tool") != args.tool or args.by and entry.get("by", "person") != args.by:
                continue
            made = entry.get("kit", "")
            if (args.before or args.since) and not made:
                unknown += entry.get("by", "person") != "person"
                continue
            if args.before and not _version_order(made) < _version_order(args.before) or args.since and _version_order(made) < _version_order(args.since):
                continue
            found.append((record, piece, entry))
    for record, piece, entry in found:
        who = entry.get("by", "person") + (f", {entry['tool']}" if entry.get("tool") else "")
        print(f"{records.ref(record):44} {piece}: {who}, by {entry.get('kit') or 'a version that is not known'}{', ' + entry['at'][:10] if entry.get('at') else ''}")
    many = "sermons" if kind == contracts.SERMON else "records"
    print(f"{len({records.ref(r) for r, _, _ in found})} {many}" + (f"; {unknown} more were made by a version that is not known" if unknown else ""))
    return 0


def cmd_show(args) -> int:
    record = _sermon(args.sermon)
    print(f"{records.ref(record)}: {record.get('title') or record.get('name') or '(no title yet)'}")
    if (source := record.get("from")) and source.get("fetched"):
        print(f"  read from {source['at']} on {_day(source['fetched'])}. Read again, it takes what changed there, and keeps what a person gave here.")

    def by(key: str) -> str:
        held = records.source_of(record, key)
        return "[" + ", ".join(filter(None, [held.get("by", "person"), held.get("tool", ""), held.get("kit") and f"kit {held['kit']}"])) + "]"

    kind = contracts.types()[records.kind_of(record)] if not records.is_run(record) else None
    for piece in [contracts.pieces()[p] for p in kind.pieces] if kind else []:
        if piece.name == "media":  # one line for each copy, since each is filled apart
            for m in copies.media(record):
                held = m.get("sermon_bounds")
                where = f", the sermon from {_clock(held['start'])} to {_clock(held['end'])}" if held and not copies.measured_only(record, m["id"]) else ""
                long = f", {_clock(m['duration'])} long" if m.get("duration") else ""
                print(f"  {'media':13} {m['id']}: {m.get('url') or m.get('file_url') or m['at']}{long}{where}"
                      f"{'  (not played)' if m.get('play') is False else ''}   {by('media.' + m['id'])}")
            continue
        if piece.name == "posts":
            for p in copies.posts(record):
                print(f"  {'posts':13} {p['at']}: {copies.link(record, p) or 'out'}{', ' + p['when'][:16].replace('T', ' ') if p.get('when') else ''}   {by('posts.' + p['at'])}")
            continue
        if piece.name == "copies":  # where a song is as well, and its id there
            for held in record.get("copies") or []:
                print(f"  {'copies':13} {held['at']}: {held['id']}{f', read {_day(held['fetched'])}' if held.get('fetched') else ''}")
            continue
        if piece.name == "wording":
            for place, w in progress.words(record).items():
                print(f"  {'wording':13} {place}, not posted yet: {w.get('title') or (w.get('words') or '')[:60]}   {by('wording.' + place)}")
            continue
        if not records.has(record, piece.name):
            continue
        value = records.get(record, piece.name) if piece.kept in ("work", "progress") or piece.name == "sermon_bounds" else record.get(piece.name)
        if piece.kept == "work":
            value = records._file(record, piece.name)
        if piece.name == "summary" and isinstance(value, str) and len(value) > 90:
            value = value[:87] + "..."
        if piece.name == "timed_words" and isinstance(value, list):
            value = " | ".join(" / ".join(" ".join(w[2] for w in line) for line in phrase) for phrase in value)
        if piece.name == "stretch" and isinstance(value, dict):
            value = f"{_clock(value['start'])} to {_clock(value['end'])} of the sermon's recording, {value['end'] - value['start']:.1f} seconds"
        if piece.name in ("sections", "topics") and isinstance(value, list):
            value = f"{len(value)}: " + ", ".join(v["topic"] if isinstance(v, dict) else v for v in value)
        print(f"  {piece.name:13} {json.dumps(value, ensure_ascii=False) if not isinstance(value, str) else value}"
              f"   {by(piece.name)}")
    if records.kind_of(record) == "clip" and (why := flows.left_unanswered(record)):  # a sermon says it beside its page
        print(f"  held back: {why}, so it goes out nowhere. A yes on a flow that asks for it lets it go, or {flows.to_settle(record)}")
    if records.is_sermon(record):
        if records.has(record, "sermon_bounds"):
            from . import edges

            for line in edges.said(record):
                print(f"  {line}")
        if seconds := copies.length(record):
            print(f"  the sermon is {_clock(seconds)} long")
        plays = ", ".join(f"{p['kind']} ({p['media']})" for p in records.playable(record))
        print(f"  plays from: {plays or 'nowhere yet'}")
        if records.is_public(record):
            shown = "yes, to read (nowhere to play yet)" if records.to_read_only(record) else "yes"
        else:
            pause = "" if records.hidden(record) or record.get("public") else flows.unapproved(record)
            unread = [] if record.get("public") else flows.unread(record)
            shown = ("no, a person has said that it is not to be shown" if records.hidden(record)
                     else f"not yet: {flows.left_unanswered(record)}. A yes puts it there, or {flows.to_settle(record)}"
                     if not record.get("public") and flows.left_unanswered(record) and not pause
                     else f"not yet. It was taken off a flow before anyone said yes to it. To put it there: churchkit set {records.ref(record)} public true"
                     if records.left_waiting(record) and not pause
                     else f"not yet. flows/{unread[0]}.toml is not there or cannot be read, so nobody knows whether it waits for a yes (`churchkit flows`)" if unread
                     else "not yet" + (f", not before someone says yes at '{pause}'" if pause else ""))
        print(f"  on the website: {shown}")
        from . import live

        if (records.is_public(record) or shown.startswith("no")) and (said := live.said(record)):
            print(f"  live: {said}")
    _show_steps(record)
    _show_history(record)
    _show_runs(record)
    return 0


def _show_runs(record: dict) -> None:
    """What was put to people in the runs of a flow for the church as a whole, and what each said, the newest first."""
    if not records.is_run(record):
        return
    work, name = progress.of(record), record["id"].removeprefix(records.RUN_ID)
    now = {"run": work.get("run", ""), "about": work.get("about", ""), "steps": (work.get("flows") or {}).get(name) or {}, "finished": (work.get("finished") or {}).get(name)}
    for run in (now, *reversed(work.get("kept") or [])):
        said = [(step, a) for step, e in run["steps"].items() for a in e.get("answers") or ()]
        if not said:
            continue
        passed = [f"{step} passed by {e.get('by', 'a person')} on {_day(e['done'])}" for step, e in run["steps"].items() if e.get("done") and "again" not in e]
        print(f"  put to them on {_day(run['run'])}: {run.get('about') or record.get('title')}" + (f"  ({'; '.join(passed)})" if passed else "  (not passed)"))
        for step, a in said:
            print(f"    {_day(a['at'])}  {asking._called(a)}, {a['said']}, by {a['way']}: \"{a['words']}\"")


def _clock(seconds: float) -> str:
    from .text import clock

    return clock(seconds)


def _show_steps(record: dict) -> None:
    for flow in _flows_of(record):
        lines = _next_lines(flow, record)
        many = len(_flows_of(record)) > 1
        print((f"  flow {flow.name}:\n" if many else "") + ("\n".join(lines) or "  every step of its flow is done"))
        for line in _old_lines(flow, record):
            print(line)


def _day(at: str) -> str:
    """The day of a time, where the church is."""
    from .settings import settings as church

    try:
        return datetime.fromisoformat(at).astimezone(ZoneInfo(church()["church"]["timezone"])).date().isoformat()
    except ValueError:
        return at[:10]


def _show_history(record: dict) -> None:
    held = record.get("history") or []
    if not held:
        return
    print("  history:")
    for line in held:
        who = ", ".join(filter(None, [line.get("by", ""), line.get("tool", "")]))
        what = "still on the flow " + line["flow"] if line.get("still_on") else line["what"] + (f" the flow {line['flow']}" if line.get("flow") else "") + (f": {', '.join(line['parts'])}" if line.get("parts") else "")
        was = "; ".join(f"it was {json.dumps(v, ensure_ascii=False)}" for v in (line.get("was") or {}).values())
        yes = "; ".join(f"{a['step']} passed by {a.get('by', 'a person')} on {_day(a['at'])}" + "".join(f" ({asking._called(x)}, {x['said']}, by {x['way']}: \"{x['words']}\")" for x in a.get("answers", ())) for a in line.get("approved") or [])
        steps = f"done there: {', '.join(line['steps'])}" if line["what"] == "left" and line.get("steps") else ""
        asked = "; ".join(f"asked at {a['step']}, and not settled" + "".join(f" ({asking._called(x)}, {x['said']}, by {x['way']}: \"{x['words']}\")" for x in a.get("answers", ())) for a in line.get("asked") or [])
        more = ". ".join(filter(None, [was, steps, yes, asked, line.get("note", "").rstrip(".")]))
        print(f"    {_day(line['at'])}  {what}{f' ({who})' if who else ''}{f', kit {line['kit']}' if line.get('kit') else ''}{'. ' + more if more else ''}")


def cmd_join(args) -> int:
    with records.BOOKS:
        return _join(args)


def _join(args) -> int:
    flow = flows.get(args.flow)
    if args.missing:
        chosen = [r for r in records.every(on=flow.on) if any(not records.has(r, p) for p in args.missing)]
    elif args.all:
        chosen = records.every(on=flow.on)
    else:
        chosen = [_sermon(s) for s in args.sermons]
    if wrong := [records.ref(r) for r in chosen if records.kind_of(r) != flow.on]:
        raise SystemExit(f"The flow {flow.name!r} is for {contracts.one(flow.on)}, and {wrong[0]} is not one.")
    for record in chosen:
        page = _page(record)
        others = [n for n in progress.flows(record) if n != flow.name]
        flows.join(flow, record)
        if twice := flows.twice(flow, record):
            print(f"{records.ref(record)}: {', '.join(twice)} was done on this flow before, and is done again now, since nothing kept of it says that it is done. "
                  "If that sends something to somebody, look first whether they have it, and ask the church.")
        for name in others if args.instead else ():
            flows.leave(name, record)
        records.save(record)
        if others and args.sermons:
            print(f"{records.ref(record)}: " + (f"taken off {' and '.join(others)}" if args.instead
                                                 else f"still on {' and '.join(others)} as well. To take it off: churchkit leave {others[0]} {records.ref(record)}"))
        _say_of_the_page(page, record, f"{records.ref(record)}: ")
        _say_left_waiting(record)
    print(f"{_many(flow, len(chosen))} {'is' if len(chosen) == 1 else 'are'} now on the flow {flow.name!r}.")
    return 0


def cmd_leave(args) -> int:
    with records.BOOKS:
        for text in args.sermons:
            record = _sermon(text)
            page = _page(record)
            if not flows.leave(args.flow, record):
                raise SystemExit(f"{records.ref(record)} is not on the flow {args.flow!r}. It is on: {', '.join(progress.flows(record)) or 'none'}.")
            records.save(record)
            print(f"{records.ref(record)}: taken off the flow {args.flow}. What was done stays done.")
            _say_of_the_page(page, record)
            _say_left_waiting(record)
    return 0


def _say_left_waiting(record: dict) -> None:
    from . import agreed

    if why := flows.left_unanswered(record):
        print(f"  {why[0].upper()}{why[1:]}, so nothing new of it goes out until there is a yes. Put it on a flow that asks for it, "
              f"or have it settled by {flows.to_settle(record)}")
    elif records.left_waiting(record):
        print(f"  Nobody has said yes to it, so it stays off the website. To put it there: churchkit set {records.ref(record)} public true")


def cmd_save_order(args) -> int:
    from . import aside, services

    with records.BOOKS:
        service = _sermon(args.service if "/" in args.service else f"service/{args.service}")
        if service.get("type") != "service":
            raise SystemExit(f"{args.service} is not an order of service.")
        held = next((s for s in records.every(on="saved-order") if s["name"].casefold() == args.name.casefold()), None)
        order = held or records.new("saved-order", services.free_id(args.name), name=args.name)
        pieces = services.to_save(service, args.bare)
        if held and any(held.get(piece) != value for piece, value in pieces.items()):
            if not args.replace:
                raise SystemExit(f"There is a saved order {held['name']!r} already, with {len(held.get('lines') or [])} lines, and this one is not the same. Nothing was saved. To keep both, give this one another name. "
                                 f"To put it in place of that one, when somebody has said so: the same command with --replace. To look at that one: churchkit show {records.ref(held)}")
            aside.keep(records.path_for(records.ref(held)))
        for piece, value in pieces.items():
            records.put(order, piece, value, by="person", note=f"Saved from {records.ref(service)}." if held else "")
        records.save(order)
    print(f"{records.ref(order)}: {len(order['lines'])} lines, from {records.ref(service)}. A service begins from it in a flow whose first step is the tool "
          f"`service-from-saved-order`. To change a line: churchkit set {records.ref(order)} lines '[...]'")
    return 0


def cmd_songs(args) -> int:
    from . import library

    with records.BOOKS:
        return library.command(args)


def cmd_clips(args) -> int:
    from . import clips

    sermon = _sermon(args.sermon) if args.sermon else None
    if sermon is not None and not records.is_sermon(sermon):
        raise SystemExit(f"{records.ref(sermon)} is not a sermon. `churchkit show {records.ref(sermon)}` has what it holds.")
    found = clips.of_sermon(sermon["id"]) if sermon else sorted(records.every(on=clips.KIND), key=lambda c: (c.get("sermon", ""), (c.get("stretch") or {}).get("start", 0)))
    of = None
    for clip in found:
        if clip.get("sermon") != of:
            of = clip.get("sermon")
            print(f"{of}: {(clips.sermon_of(clip) or {}).get('title', '(not there)')}")
        print("\n".join(f"  {line}" for line in clips.line(clip)))
    if not found:
        print(f"No clips of {sermon['id']} yet." if sermon else "No clips yet.")
    _changes_wait()
    return 0


def _changes_wait() -> None:
    from . import agreed

    if waits := agreed.in_short():
        print("\n" + "\n".join(waits))


def cmd_use(args) -> int:
    record = _sermon(args.sermon)
    step = flows.Step(id=args.tool, tool=args.tool, settings=_pairs(args.rest))
    tool = tools.get(args.tool)
    if problems := tools.settings_problems(tool, step.settings, "the settings given"):
        raise SystemExit("\n".join(problems))
    with records.BOOKS:  # of one that has finished, this machine's files are taken up for it, and put back after
        line = history.finished(record) if not progress.flows(record) else None
        flow = flows.every().get((line or {}).get("flow", ""))
        opened = flow is not None and flows.open_again(flow, record)
        if opened:
            records.save(record)
    try:
        return _done(record, lambda: runner.do(None, step, record, done=False))
    finally:
        if opened:
            with records.BOOKS:
                now = runner._reread(record)
                flows.close(flow, now)
                records.save(now)


def cmd_transcripts(args) -> int:
    from . import transcripts

    return transcripts.main(args)


def cmd_edges(args) -> int:
    from . import edges

    return edges.main(_sermon(args.sermon))


def cmd_plan(args) -> int:
    from . import plan

    return plan.main(args)


def cmd_reference(args) -> int:
    from . import reference

    return reference.main(check=args.check)


def commands() -> argparse.ArgumentParser:
    """Every command and what it takes."""
    parser = argparse.ArgumentParser(prog="churchkit", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True, metavar="COMMAND")

    sub.add_parser("check", help="check the settings, data, tools and flows").set_defaults(run=cmd_check)
    p = sub.add_parser("version", help="the kit's version, what changed since the church last took one in, what to do, and unread decisions")
    p.add_argument("--read", action="store_true", help="record that the church has taken this version in, and read every entry of agent/decisions.md")
    p.add_argument("--since", metavar="VERSION", help="print every entry after this version, whatever is recorded")
    p.set_defaults(run=cmd_version)
    p = sub.add_parser("make", help="make something from the church's data: the website, a bulletin, a video")
    p.add_argument("what", nargs="?", help="what to make; left out, it lists what can be made")
    p.add_argument("sermon", nargs="?", help="for what is made for one sermon, or one order of service")
    p.add_argument("--example", nargs="?", const="full", choices=["full", "short"], help="for a bulletin: make one from a made-up service, with pictures of its pages, to look at while its design is changed; a full liturgy, or a short service")
    p.add_argument("--base", help="for the website: the path it is served under, such as /sermons/, when it is not that of its address")
    p.add_argument("--quick", "--no-pagefind", action="store_true", help="for the website: leave out the search index, for a look")
    p.set_defaults(run=cmd_make)
    p = sub.add_parser("send", help="send what was made to where it is needed: the website, a bulletin")
    p.add_argument("what", help="\"website\", or a piece that is a file, such as bulletin")
    p.add_argument("sermon", nargs="?", help="for a piece: whose, a sermon or service/...")
    p.add_argument("--to", metavar="PLACE", help="github-pages, folder, drive, email, or a provider of the church's own")
    p.add_argument("--way", help="another way in to that place than the one the church chose, this once")
    p.add_argument("--fewer", action="store_true", help="send the website though it has far fewer sermons than the one that is there")
    p.set_defaults(run=cmd_send)
    p = sub.add_parser("setup", help="give the website a public repository of its own, its key, GitHub Pages and its address")
    p.add_argument("what", choices=["website"])
    p.add_argument("--repository", metavar="OWNER/NAME", help="what the public repository is to be called; <the church>/sermons when left out")
    p.add_argument("--address", metavar="URL", help="the website's address, when it is not the one in config/make-website.toml")
    p.add_argument("--yes", action="store_true", help="do it; without this it only says what it would do")
    p.add_argument("--own-name", metavar="NAME", help="what the church's own repository is to be called, where the website takes its name to keep the address; church-kit when left out")
    p.add_argument("--new-key", action="store_true", help="make a new key in place of the one there is, when GitHub no longer takes it")
    p.add_argument("--by-hand", action="store_true", help="print the steps for a person, in a browser")
    p.set_defaults(run=cmd_setup)
    p = sub.add_parser("build")  # what it was called before 0.8: it says so
    p.add_argument("--base")
    p.add_argument("--quick", "--no-pagefind", action="store_true")
    p.set_defaults(run=cmd_build)
    p = sub.add_parser("migrate", help="bring a church from the earlier layout to this one")
    p.add_argument("--dry-run", action="store_true", help="say what would change and change nothing")
    p.set_defaults(run=cmd_migrate)
    p = sub.add_parser("pieces", help="every piece of sermon data")
    p.add_argument("--schema", action="store_true")
    p.set_defaults(run=cmd_pieces)
    p = sub.add_parser("tasks", help="every task, or one")
    p.add_argument("name", nargs="?")
    p.add_argument("--schema", action="store_true", help="print the JSON Schema of the task's input and output")
    p.set_defaults(run=cmd_tasks)
    sub.add_parser("tools", help="every tool, and whether it is set up").set_defaults(run=cmd_tools)
    p = sub.add_parser("tool", help="one tool: what it does, its settings and its set-up")
    p.add_argument("name")
    p.add_argument("--prompt", action="store_true", help="print what an agent's tool asks, as this church has it")
    p.set_defaults(run=cmd_tool)
    sub.add_parser("providers", help="every outside system the work reaches, and the way in chosen").set_defaults(run=cmd_providers)
    p = sub.add_parser("save", help="save the church's work to its repository now, outside any flow")
    p.add_argument("message", nargs="+", help="the note saved with the change")
    p.add_argument("--still-public", action="count", default=0, help="save this once though anyone can read the repository; twice, also with orders of service and songs in it")
    p.set_defaults(run=cmd_save)
    p = sub.add_parser("pull", help="bring in what was saved to the church's repository by someone else, or another machine")
    p.add_argument("--new", metavar="FOLDER", help="make a fresh copy of the repository in a new folder, by the token alone")
    p.add_argument("--repository", metavar="OWNER/NAME", help="with --new: which repository, when it is not this folder's")
    p.add_argument("--credential", metavar="NAME", help="with --new: the token's name in the agent's secure store")
    p.add_argument("--history", action="store_true", help="with --new: every saved change there ever was, and not only how it is now")
    p.set_defaults(run=cmd_pull)
    p = sub.add_parser("update", help="bring a newer version of the kit into the church's folder, here; sends nothing")
    p.add_argument("--to", metavar="VERSION", help="the version to take; the newest when left out")
    p.add_argument("--branch", help="a branch of the kit's in place of a version, for those who work on the kit")
    p.set_defaults(run=cmd_update)
    p = sub.add_parser("tell", help="tell the church something, in the way it chose to be told")
    p.add_argument("message", nargs="+")
    p.add_argument("--urgent", action="store_true", help="use the way the church chose for what cannot wait")
    p.add_argument("--to", metavar="WHO", help="one person who is written down, by the way they are to be reached first")
    p.add_argument("--way", default="", help="with --to: by this way of theirs")
    p.set_defaults(run=cmd_tell)
    p = sub.add_parser("ask", help="ask the church something, in the way it chose to be asked")
    p.add_argument("message", nargs="*")
    p.add_argument("--missing", metavar="SERMON", help="ask for what this sermon still needs a person to give")
    p.add_argument("--at", nargs=2, metavar=("SERMON", "STEP"), help="ask at a pause that says whom it asks: whom now, where they are reached, and how")
    p.add_argument("--of", metavar="WHO", help="with --at: this one of them")
    p.add_argument("--to", metavar="WHO", help="an open question to one person who is written down, by the ways they are reached: what they think or saw, and no yes")
    p.add_argument("--way", default="", help="with --to: by this way of theirs")
    p.set_defaults(run=cmd_tell)
    sub.add_parser("requests", help="who may ask the agent for what").set_defaults(run=cmd_requests)
    p = sub.add_parser("provider", help="one provider: what it offers, its ways in, its set-up")
    p.add_argument("name")
    p.add_argument("--check", action="store_true", help="try the way chosen and each fallback; changes nothing")
    p.set_defaults(run=cmd_provider)
    sub.add_parser("checks", help="the church's own checks").set_defaults(run=cmd_checks)
    p = sub.add_parser("flows", help="list the flows, write their pages, keep one, put one away or take it back")
    p.add_argument("action", nargs="?", choices=["list", "write", "keep", "away", "back", "tidy"], default="list")
    p.add_argument("flow", nargs="?", default="")
    p.add_argument("--by", default="", help="who said so, for keep, away and back")
    p.set_defaults(run=cmd_flows)
    p = sub.add_parser("start", help="begin sermons on a flow")
    p.add_argument("flow")
    p.add_argument("rest", nargs=argparse.REMAINDER, help="what the starting tool takes, as --name value")
    p.set_defaults(run=cmd_start)
    p = sub.add_parser("run", help="begin a run of a flow that works for the church as a whole, on no sermon; or put a sentence of config/who-may.toml to those it names")
    p.add_argument("flow", metavar="FLOW-OR-SENTENCE")
    p.add_argument("--about", default="", help="what is put to people in this run, whole and in words: a yes is to that. To ask what somebody thinks: kit ask --to")
    p.add_argument("--again", action="store_true", help="begin afresh though the last run is not finished")
    p.set_defaults(run=cmd_run)
    p = sub.add_parser("map", help="a picture: of all the flows, of one, of where a sermon is in it, or of a change to it")
    p.add_argument("what", metavar="SERMON or FLOW", nargs="?", default="", help="left out: all the church's flows in one look. people: who is who, and who gets asked what. examples/NAME: one of the kit's examples")
    p.add_argument("--to", default="", metavar="DRAFT", help="a draft of the flow, a .toml file: what would change, before and after")
    p.add_argument("--was", default="", metavar="COMMIT", help="what changed since a commit (HEAD: since the last save), or since it was `agreed` to")
    p.add_argument("--means", action="append", default=[], metavar="\"STEP: before | after\"", help="with --to or --was: what a step's new words mean for people")
    p.set_defaults(run=cmd_map)
    p = sub.add_parser("fetch", help="get what some jobs need besides, before the first of them: services (drawing and printing), transcribe, youtube. The kit gets each by itself when it is needed")
    p.add_argument("what", nargs="+", choices=["services", "transcribe", "youtube", "gpu"])
    p.set_defaults(run=cmd_fetch)
    p = sub.add_parser("skills", help="the kit's skills, and whether they are linked where your agent looks for skills; `link` sees to it, at any time")
    p.add_argument("action", nargs="?", choices=["list", "link", "aside"], default="list")
    p.add_argument("name", nargs="?", default="", help="with aside: a skill of your own that the kit's takes the place of")
    p.add_argument("--agent", default="", choices=["", "muse", "claude", "codex", "grok"], help="which agent you are")
    p.add_argument("--folder", default="", help="where you look for skills of your own, for an agent that is not named here")
    p.add_argument("--page", default="", help="the file with your own standing instructions, such as ~/AGENTS.md")
    p.add_argument("--none", action="store_true", help="you are opened in the church's folder and find the skills there")
    p.set_defaults(run=cmd_skills)
    p = sub.add_parser("who", help="who has to say yes before something goes out, in a sentence to send")
    p.add_argument("what", nargs="*", help="a sermon, a clip, a bulletin, or a flow's name; left out: all of it")
    p.set_defaults(run=cmd_who)
    p = sub.add_parser("place", help="everything that names a place the church posts to, and what goes with it when it is taken out")
    p.add_argument("name", help="youtube, spotify, facebook, ...")
    p.set_defaults(run=cmd_place)
    p = sub.add_parser("serving", help="who does what at a service: write it down, or see it")
    p.add_argument("day", nargs="?", default="", metavar="YYYY-MM-DD")
    p.add_argument("role", nargs="?", default="", help="what they do, such as \"slides\"")
    p.add_argument("names", nargs="*", metavar="NAME")
    p.add_argument("--at", default="", metavar="SERVICE", help="which service, where that day has several")
    p.set_defaults(run=cmd_serving)
    p = sub.add_parser("remind", help="a reminder that comes around: writes the flow, and says what to set on your schedule")
    p.add_argument("--role", default="", help="whoever does this at the next service: slides, media")
    p.add_argument("--title", default="", help="everybody with this title")
    p.add_argument("--person", default="", metavar="NAME")
    p.add_argument("--every", default="", help="\"Saturday 09:00\"")
    p.add_argument("--say", default="", help="what it says, with {name}, {role}, {service}, {day}, {time}; left out: a short one about the role")
    p.add_argument("--name", default="", help="the flow's name")
    p.add_argument("--by", default="", metavar="WHO", help="who asked you for this, where they may: it is their yes too")
    p.add_argument("--way", default="")
    p.add_argument("--words", default="", help="what they wrote, word for word")
    p.set_defaults(run=cmd_remind)
    p = sub.add_parser("next", help="what is next, and who does it")
    p.add_argument("sermon", nargs="?")
    p.add_argument("--flow")
    p.set_defaults(run=cmd_next)
    p = sub.add_parser("do", help="do one step for one sermon")
    p.add_argument("sermon")
    p.add_argument("step")
    p.add_argument("--again", action="store_true", help="do it even though it is done")
    p.add_argument("--done", action="store_true", help="for an agent's step with nothing to hand back: record it as done")
    p.add_argument("--file", help="for a step where a person hands over a file: the file")
    p.add_argument("--note", default="", help="why it is done again: kept in the sermon's history")
    p.set_defaults(run=cmd_do)
    p = sub.add_parser("go", help="do every next step that code can do")
    p.add_argument("sermons", nargs="*")
    p.add_argument("--flow")
    p.add_argument("--limit", type=int, default=None, help="at most this many sermons, newest first")
    p.add_argument("--start", action="store_true", help="first run the flow's import, to find new sermons")
    p.set_defaults(run=cmd_go)
    p = sub.add_parser("pass", help="record that a pause has happened")
    p.add_argument("sermon")
    p.add_argument("step")
    p.add_argument("--by", required=True, help="who said yes, by what they are: \"the pastor\"; at a pause that says whom it asks, somebody who is written down")
    p.add_argument("--note", default="")
    p.add_argument("--way", default="", help="at a pause that says whom it asks: the way their answer came by")
    p.add_argument("--words", default="", help="what they said, in their own words")
    p.add_argument("--seen", action="store_true", help="the person has seen what changed since they were asked")
    p.set_defaults(run=cmd_pass)
    p = sub.add_parser("set", help="a person's word for one piece of a sermon")
    p.add_argument("sermon")
    p.add_argument("piece")
    p.add_argument("value")
    p.add_argument("--note", default="", help="why: kept in the sermon's history")
    p.add_argument("--by", default="", metavar="WHO", help="whose word it is; asked for where config/who-may.toml has the line `correct`")
    p.add_argument("--way", default="", metavar="WAY", help="for `public true` that settles what waited for an answer: how they said it, such as chat")
    p.add_argument("--words", default="", help="and what they said, in their own words")
    p.add_argument("--further", action="store_true", help="for sermon_bounds on a recording that is cut: trim it more, counted on it as it is now")
    p.set_defaults(run=cmd_set)
    p = sub.add_parser("unset", help="take a piece off a sermon, so that it can be filled again")
    p.add_argument("sermon")
    p.add_argument("piece", help="a piece's name; for one copy, media.NAME; for one place, posts.NAME or wording.NAME")
    p.add_argument("--note", default="", help="why: kept in the sermon's history")
    p.add_argument("--by", default="", metavar="WHO", help="whose word it is; asked for where config/who-may.toml has the line `correct`")
    p.add_argument("--replace", action="store_true", help="also what a person gave or corrected (ask first); a copy is kept in work/dropped/")
    p.set_defaults(run=cmd_unset)
    p = sub.add_parser("note", help="add a note to a sermon's history")
    p.add_argument("sermon")
    p.add_argument("text", nargs="+")
    p.add_argument("--part", default="", help="the part it is about, such as transcript")
    p.add_argument("--by", choices=history.BY, default="agent", help="who says it (agent)")
    p.set_defaults(run=cmd_note)
    p = sub.add_parser("find", help="the sermons whose part was made by an older version of the kit, or by one tool")
    p.add_argument("--part", required=True, help="a piece's name, such as transcript")
    p.add_argument("--before", metavar="VERSION", help="made by a version older than this")
    p.add_argument("--since", metavar="VERSION", help="made by this version or a newer one")
    p.add_argument("--tool", help="made by this tool")
    p.add_argument("--by", choices=history.BY, help="given by a person, an agent or a tool")
    p.add_argument("--type", default=contracts.SERMON, help="another type than a sermon, such as song")
    p.set_defaults(run=cmd_find)
    p = sub.add_parser("leave", help="take a sermon off a flow it has not finished")
    p.add_argument("flow")
    p.add_argument("sermons", nargs="+")
    p.set_defaults(run=cmd_leave)
    p = sub.add_parser("show", help="what a sermon has, and what has happened to it")
    p.add_argument("sermon")
    p.set_defaults(run=cmd_show)
    p = sub.add_parser("join", help="put sermons that already exist on a flow")
    p.add_argument("flow")
    p.add_argument("sermons", nargs="*")
    p.add_argument("--all", action="store_true")
    p.add_argument("--missing", nargs="+", metavar="PIECE", help="every sermon that lacks any of these pieces")
    p.add_argument("--instead", action="store_true", help="take them off the other flows they are on")
    p.set_defaults(run=cmd_join)
    p = sub.add_parser("save-order", help="keep a service's order to begin others from")
    p.add_argument("service")
    p.add_argument("name", help="what to call it: \"Sunday morning\"")
    p.add_argument("--bare", action="store_true", help="leave out that day's songs and readings too")
    p.add_argument("--replace", action="store_true", help="put it in place of the saved order of that name (ask first); a copy of that one is kept in work/dropped/")
    p.set_defaults(run=cmd_save_order)
    p = sub.add_parser("songs", help="the church's library of songs: list it, find a song, join two that are one, write files for OpenLP")
    p.add_argument("words_to_find", nargs="*", metavar="WORDS", help="only the songs with these words in the title, a writer's name, the hymnal's number or the song")
    p.add_argument("--alike", action="store_true", help="the pairs that may be one song, with how they differ")
    p.add_argument("--same", nargs=2, metavar=("KEEP", "OTHER"), help="a person said they are one song: make them one, under the first")
    p.add_argument("--words", metavar="SONG", help="with --same: whose words are used, when they differ")
    p.add_argument("--note", help="with --same: why, for the song's history")
    p.add_argument("--apart", nargs=2, metavar=("SONG", "OTHER"), help="a person said they are two songs: ask no more")
    p.add_argument("--for", dest="service", nargs=3, metavar=("SERVICE", "TITLE", "SONG"), help="a person said which song a line of a service is")
    p.add_argument("--arrangement", help="with --for: which of its arrangements is sung")
    p.add_argument("--openlp", metavar="FOLDER", help="write these songs, or all of them, as files for OpenLP")
    p.set_defaults(run=cmd_songs)
    p = sub.add_parser("design", help="the church's look: begin one, see it over many weeks, record the church's yes, choose who makes each item")
    from .design import commands as designing

    designing.add(p.add_subparsers(dest="part", required=True, metavar="PART"))
    p.set_defaults(run=lambda args: designing.run(args, _sermon))
    from . import people_commands

    people_commands.add(sub, _sermon, _step_of)
    from . import report_commands

    report_commands.add(sub)
    p = sub.add_parser("use", help="run one tool on one sermon, outside any flow")
    p.add_argument("tool")
    p.add_argument("sermon")
    p.add_argument("rest", nargs=argparse.REMAINDER, help="settings for this run, as --name value")
    p.set_defaults(run=cmd_use)
    p = sub.add_parser("clips", help="the clips of a sermon, or all of them: where each is in it, where it was posted, and whether the sermon changed under it")
    p.add_argument("sermon", nargs="?")
    p.set_defaults(run=cmd_clips)
    p = sub.add_parser("edges", help="hear the few seconds around a sermon's start and end again, and say which words are there")
    p.add_argument("sermon")
    p.set_defaults(run=cmd_edges)
    p = sub.add_parser("transcripts", help="find transcripts missing what was said, or with lines Whisper made up, and put them right")
    p.add_argument("sermons", nargs="*", metavar="SERMON", help="only these sermons; every sermon with a transcript when left out")
    p.add_argument("--again", action="store_true", help="transcribe the sermons named again, whatever is known of their transcripts, but for one a person corrected")
    p.add_argument("--fix", action="store_true", help="transcribe again each one that is missing words, and take out lines Whisper made up")
    p.add_argument("--limit", type=int, help="measure at most this many this time")
    p.add_argument("--note", default="", help="why it is done: kept in each sermon's history")
    p.add_argument("--replace", action="store_true",
                   help="with --fix or --again: replace these even where a person may have corrected the transcript (ask the church first)")
    p.add_argument("--put-back", nargs="?", const="", metavar="LINE",
                   help="list the lines left out of a sermon's transcript as made up; with a line's words or its time "
                        "(12:34), put that one back")
    p.add_argument("--corrected", action="store_true",
                   help="a person has corrected these sermons' transcripts by hand: they are theirs from now on")
    p.add_argument("--hint", action="store_true",
                   help="transcribe the sermons named with the church's hint and without, and say whether to keep it")
    p.add_argument("--words", help="with --hint: words to try in place of the church's hint")
    p.set_defaults(run=cmd_transcripts)
    p = sub.add_parser("plan", help="draft a flow from what the church wants")
    p.add_argument("name", help="the new flow's name, such as weekly")
    p.add_argument("--from", dest="start", required=True, help="how a sermon begins: a starting tool's name, or \"existing\"")
    p.add_argument("--want", nargs="+", required=True, metavar="GOAL", help="what to end with: pieces (summary, picture, subtitles ...), places (youtube, podcast ...), a tool's name, or website")
    p.add_argument("--use", nargs="+", default=[], metavar="TOOL", help="where several tools can give a piece, the one to use")
    p.add_argument("--approve", action="store_true", help="add a pause for the church before anything is posted or pushed")
    p.add_argument("--print", action="store_true", dest="show", help="print the flow and write nothing")
    p.set_defaults(run=cmd_plan)
    p = sub.add_parser("reference", help="write the pages read off the kit: docs/tasks.md, docs/tools.md, docs/providers.md and each provider's page, including the page of a provider of the church's own that has a guide.md")
    p.add_argument("--check", action="store_true")
    p.set_defaults(run=cmd_reference)
    return parser


def _what_to_take_in() -> bool:
    """While the church's agent has a version or a decision still to take in, say so before
    anything else, on the error stream, so that what the command prints is unchanged. Whether it said something."""
    from . import version

    try:
        said = version.banner()
    except Exception:  # never let the notice stop the work
        return False
    if said:
        sys.stdout.flush()
        print(said + "\n", file=sys.stderr, flush=True)
    return bool(said)


# What can be done before the church's data is in the format this kit reads: the way there,
# and telling a person. Every other command is refused until then, a new one too: a sermon
# would not be known again, and would be brought in or posted a second time, or a website
# would be made with none in it.
BEFORE_THE_MOVE = ("version", "migrate", "check", "pull", "update", "providers", "provider", "tell", "ask", "requests", "reference", "report", "skills", "fetch")


def _not_moved() -> str:
    """Why nothing can be done with the data yet, or ""."""
    from . import FORMAT, SERMON_DIR

    from . import moving

    now = records.data_format()
    if now == FORMAT and (left := moving.here_only()):
        return (f"This machine still has {left} from before the data was moved. Nothing was done.\n"
                "  churchkit migrate --dry-run   says what would be done with it\n  churchkit migrate             does it, and posts and asks nothing")
    if now == FORMAT or now is None and not any(SERMON_DIR.glob("*.json")):
        return ""
    if now is not None and now > FORMAT:
        return f"The data is in format {now}, and this version of the kit reads format {FORMAT}. Take in the newest version: churchkit update"
    return (f"The data is in format {now or 1}, and this version of the kit reads format {FORMAT}. Nothing was done.\n"
            "  churchkit migrate --dry-run   says what would be moved\n  churchkit migrate             moves it, and posts and asks nothing")


def main(argv: list[str] | None = None) -> None:
    for stream in (sys.stdout, sys.stderr):  # sermon titles are not always plain ASCII
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    given = sys.argv[1:] if argv is None else list(argv)
    if given[:1] == ["design"] and not {"-h", "--help"} & set(given) and (stop := _not_moved()):
        raise SystemExit(stop)  # before its parts are read: none of them works on data that is not moved
    args = commands().parse_args(argv)
    noticed = args.command not in ("version", "update") and _what_to_take_in()  # `churchkit version` says it all itself
    from . import unsaved

    if args.command != "pull" and unsaved.NOTE.exists() and (line := unsaved.said()):
        print(line + "\n", file=sys.stderr, flush=True)
    if (args.command not in BEFORE_THE_MOVE or getattr(args, "missing", False)) and (stop := _not_moved()):
        raise SystemExit(stop)
    from .media import ending_ffmpeg

    with ending_ffmpeg():
        code = args.run(args)
    if code and noticed:  # somebody who reads the error stream alone would find the notice there, and nothing of this
        sys.stdout.flush()
        print("This command did not succeed. Why is in what it printed, on the ordinary stream.", file=sys.stderr, flush=True)
    raise SystemExit(code or 0)


if __name__ == "__main__":
    main()
