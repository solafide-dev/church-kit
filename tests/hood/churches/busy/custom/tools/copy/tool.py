"""A step that takes a while: it writes a line, works, and writes another."""

import time

from kit import WORK


def run(job) -> dict:
    out = WORK / "copies.txt"
    with out.open("a") as file:
        file.write("begun\n")
        file.flush()
        time.sleep(3)
        file.write("ended\n")
    return {}
