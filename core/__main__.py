"""Where the program begins: a command, a worker, or a look at a provider."""

from __future__ import annotations

import sys


def main() -> None:
    words = sys.argv[1:]
    if words[:1] == ["--worker"]:  # its lock comes before everything that takes time
        from pathlib import Path

        from . import clock, locks
        until = clock.real() + 10
        while (lock := locks.take(Path(words[1]) / "work" / "locks" / f"worker-{words[2]}")) is None:
            if clock.real() > until:
                return
            clock.sleep(0.005)
        from . import worker
        worker.main(words[1], words[2], lock)
    elif words[:1] == ["--check-provider"]:
        from . import worker
        worker.check(words[1], words[2])
    else:
        from . import commands
        sys.exit(commands.main(words))


if __name__ == "__main__":
    main()
