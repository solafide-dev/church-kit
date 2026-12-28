"""`churchkit` on a page of docs/under-the-hood: the kit in this church's folder, with a clock of its own. See tests/hood."""

import datetime as real
import hashlib
import json
import os
import secrets
import sys
import time
from pathlib import Path

HOOD, CHURCH = Path(os.environ["HOOD"]), Path(os.environ["HOOD_CHURCH"])


def clock() -> None:
    """Every way to ask for the time gives the page's own, which goes on by the machine's seconds, not shown in any output but in what is late."""
    now = real.datetime.fromisoformat((HOOD / "clock").read_text()).replace(tzinfo=real.timezone.utc)
    Moment, Day = real.datetime, real.date

    class IsMoment(type):
        def __instancecheck__(cls, it):
            return isinstance(it, Moment)

    class IsDay(type):
        def __instancecheck__(cls, it):
            return isinstance(it, Day)

    class datetime(Moment, metaclass=IsMoment):
        @classmethod
        def now(cls, tz=None):
            return now.astimezone(tz) if tz else now.replace(tzinfo=None)

        @classmethod
        def utcnow(cls):
            return now.replace(tzinfo=None)

        @classmethod
        def today(cls):
            return now.replace(tzinfo=None)

    class date(Day, metaclass=IsDay):
        @classmethod
        def today(cls):
            return now.date()

    real.datetime, real.date = datetime, date
    time.time = lambda: now.timestamp()


def chance() -> None:
    """A random name is the same each time a page is run."""
    def token_hex(n=32):
        at = HOOD / "chance"
        count = int(at.read_text()) + 1 if at.exists() else 1
        at.write_text(str(count))
        return hashlib.sha256(str(count).encode()).hexdigest()[:2 * n]

    secrets.token_hex = token_hex


def ears() -> None:
    """Which of the church's files are opened to read, for `opened`."""
    read = set()

    def heard(event, args):
        if event == "open" and isinstance(args[0], (str, os.PathLike)) and (args[1] is None or not set(str(args[1])) & set("wax+")):
            path = os.path.abspath(os.fspath(args[0]))
            if path.startswith(f"{CHURCH}{os.sep}"):
                read.add(os.path.relpath(path, CHURCH))

    sys.addaudithook(heard)
    import atexit

    atexit.register(lambda: (HOOD / "opened").write_text(json.dumps(sorted(p for p in read if (CHURCH / p).is_file()))))


sys.path[0] = str(CHURCH)
clock()
chance()
ears()
sys.argv[0] = "churchkit"

from kit.start import main  # noqa: E402

main()
