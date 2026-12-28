"""Something that goes out: a file in work/board/."""

from kit import WORK


def run(job) -> dict:
    board = WORK / "board"
    board.mkdir(parents=True, exist_ok=True)
    (board / f"{job.record['id']}.txt").write_text(job.needs["custom-handout"] + "\n", encoding="utf-8")
    job.log(f"written to work/board/{job.record['id']}.txt")
    return {}
