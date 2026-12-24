"""Save the church's work to its repository, through the repository's provider.

This is the sermon side: nothing goes out while `kit check` finds an error (something
private, a settings file that cannot be read), the step is marked done in what is
sent, and the note says which sermon it was. Getting it there is the provider's.
"""

from __future__ import annotations

from kit import private
from kit.check import before_sending


def run_all(job) -> dict:
    if errors := before_sending():
        from kit.cli import _not_sent

        raise SystemExit(_not_sent(errors))
    from kit import runner

    try:
        private.make_sure(job.provider, job.way, log=job.log)
    except private.NotSent:
        raise
    except SystemExit as failure:  # it was not refused: the way in did not work
        raise runner.WayFailed(str(failure)) from None
    sermons = job.batch
    one = sermons[0] if len(sermons) == 1 else {}
    title = one.get("title") or one.get("id") or f"{len(sermons)} sermons"
    from kit import runner

    for line in runner.only_here():  # what another machine would not have
        job.log(f"note: {line}")
    job.mark_done()  # so that what is sent already says this step is done
    try:
        job.through(message=job.settings["message"].format(title=title, id=one.get("id", "")))
    except BaseException:
        job.unmark()
        raise
    return {}
