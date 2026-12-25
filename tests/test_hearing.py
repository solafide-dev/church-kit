"""Turning a recording into sentences whatever program hears it (kit.hearing): in order, out of
a loop, and where a sentence ends. The program here is a made-up one that says what it is told."""

from __future__ import annotations

from kit import hearing
from kit.hearing import Line


def said(text: str, start: float, each: float = 0.4) -> list:
    return [(round(start + i * each, 2), round(start + (i + 1) * each - 0.05, 2), " " + w) for i, w in enumerate(text.split())]


def line(text: str, start: float, unsure: bool = False) -> Line:
    words = said(text, start)
    return Line(words[0][0], words[-1][1], text, words, unsure)


class Program:
    """Reads its lines in order from wherever it is asked to; once it has said `stuck`, it says
    that and nothing else until it is asked afresh, as a program given its own text can."""

    length = 400.0

    def __init__(self, lines: list[Line], stuck: str = "", from_: float = 0.0, alone=None):
        self.lines, self.stuck, self.from_, self.asked = lines, stuck, from_, []
        self.hears_alone = alone

    def on(self, start: float, before: str):
        self.asked.append((start, before))
        for each in self.lines:
            if each.start < start:
                continue
            yield line(self.stuck, each.start) if self.stuck and len(self.asked) == 1 and each.start >= self.from_ else each

    def alone(self, start: float, end: float):
        if self.hears_alone is not None:
            return self.hears_alone
        return [each for each in self.lines if start <= each.start < end]

    def again(self, start, end, before):
        return []


REAL = ["Turn with me to Romans.", "We have peace with God.", "It is through our Lord.", "He has given us grace.",
        "So we stand in it.", "And we rejoice in hope.", "Suffering brings patience.", "Patience brings character.", "Let us pray."]


def text(words: list) -> str:
    return "".join(w[2] for w in words).strip()


def test_a_program_that_says_one_thing_again_and_again_is_got_out_of_it():
    program = Program([line(t, i * 10.0) for i, t in enumerate(REAL)], stuck="We are his people.", from_=20.0)
    words, left_out, loops = hearing.in_order(program)
    assert text(words) == " ".join(REAL), text(words)  # what was really said, and once
    assert len(loops) == 1 and loops[0][0] == 20.0
    assert [t for _a, _b, t in left_out] == [" ".join(["We are his people."] * 3)]
    # It goes on after the loop, from text without it.
    again, before = program.asked[1]
    assert 40 < again < 50 and "his people" not in before and before.endswith("So we stand in it.")


def test_what_is_really_sung_or_said_again_and_again_stays():
    chorus = [line("Praise him all creatures here below.", i * 10.0) for i in range(6)]
    words, left_out, loops = hearing.in_order(Program(chorus))
    assert text(words).count("Praise him") == 6 and not left_out and not loops
    # A preacher says a word five times over and a verse twice, and nothing is heard again for it.
    program = Program([line("No, no, no, no, no. Rejoice in the Lord always. Rejoice in the Lord always.", 0.0)])
    program.alone = None
    assert text(hearing.in_order(program)[0]).startswith("No, no, no, no, no. Rejoice")


def test_a_loop_in_music_leaves_nothing_behind_and_the_reading_always_ends():
    words, left_out, loops = hearing.in_order(Program([line("Thank you.", i * 3.0) for i in range(20)], alone=[]))
    assert words == [] or text(words).count("Thank you.") <= 3
    assert loops and left_out
    # One that is stuck however often it is asked still gets to the end.
    program = Program([line("Oh yes it is.", i * 5.0) for i in range(80)], alone=[line("Something else.", 1.0)])
    hearing.in_order(program)
    assert len(program.asked) < 80 and all(a < b for (a, _), (b, _) in zip(program.asked, program.asked[1:]))


def test_where_a_loop_is():
    assert hearing.loop("a b c d e f g".split()) is None
    assert hearing.loop("And so holy holy holy Lord God".split()) is None
    assert hearing.loop("x go go go go go go y".split()) == (1, 7, 1)
    assert hearing.loop("x Amen, amen. AMEN amen amen amen".split()) == (1, 7, 1)
    assert hearing.loop(("we will go now " * 4 + "home").split()) == (0, 16, 4)
    assert hearing.loop(("we will go now " * 2 + "we will").split()) is None
    assert hearing.loop(("we will go home now " * 2 + "we").split()) is None  # a preacher says it twice
    assert hearing.loop(("we will go home now " * 2 + "we will go away").split()) == (0, 13, 5)


def test_a_small_loop_inside_a_sentence_is_put_right_from_the_start_of_the_sentence():
    looped = "The conflicts with the Pharisees, was going to be the Pharisees, was going to be the Pharisees, was going to come to a head."
    real = line("The conflicts with the Pharisees, was going to come to a head.", 10.0)
    program = Program([line("We have seen it.", 0.0), line(looped, 10.0), line("He would be killed.", 25.0)], alone=[real])
    words, left_out, loops = hearing.in_order(program)
    assert text(words) == "We have seen it. The conflicts with the Pharisees, was going to come to a head. He would be killed."
    assert len(loops) == 1 and len(left_out) == 1
    # Where it is said so with nothing before it as well, it was said so.
    program.hears_alone = [line(looped, 10.0)]
    program.asked = []
    assert looped in text(hearing.in_order(program)[0])


def test_a_silence_after_a_full_stop_ends_a_sentence_whatever_comes_next():
    """A: "In Jesus' name, amen. this" was one sentence, so the sermon ended in the song."""
    words = said("In Jesus' name, amen.", 0) + [(6.0, 6.3, " this"), (6.3, 6.5, " is"), (6.5, 7.0, " good.")]
    assert [r[2] for r in hearing.sentences(words)] == ["In Jesus' name, amen.", "this is good."]
    # A full stop that ends none: a small letter soon after it, and a short form however long after.
    assert len(hearing.sentences([(0, 1, " Grace."), (3, 4, " and"), (4, 5, " peace.")])) == 1
    assert len(hearing.sentences([(0, 1, " Chapter"), (1, 2, " 3"), (2, 3, " v."), (8, 9, " four.")])) == 1


def test_a_word_of_whoever_speaks_after_a_song_goes_with_what_they_say():
    amen = said("In Jesus' name, amen.", 100.0)
    song = [*amen, (104.4, 104.7, " this"), (366.0, 366.3, " is"), (366.3, 366.7, " our"), (366.7, 367.2, " table.")]
    rows = hearing.sentences(hearing.with_the_next(song))
    assert [r[2] for r in rows] == ["In Jesus' name, amen.", "this is our table."]
    assert rows[0][1] == amen[-1][1] and rows[1][0] > 365
    # What is no part of it stays: a word with a sentence's end, one before a capital, a longer run.
    for before, after in ((" Amen.", " is"), (" this", " We"), (" one two three four", " is")):
        kept = [*amen, *((104.0 + i / 2, 104.3 + i / 2, f" {w}") for i, w in enumerate(before.split())), (366.0, 366.4, after)]
        assert hearing.with_the_next(kept) == kept


def test_a_sentence_said_over_in_no_time_was_said_once():
    first = line("That we might see who he is.", 10.0)
    over = Line(13.0, 13.0, first.text, [(13.0, 13.0, w[2]) for w in first.words])
    words, left_out, _ = hearing.in_order(Program([first, over, line("And worship him.", 14.0)]))
    assert text(words) == "That we might see who he is. And worship him." and left_out == [[13.0, 13.0, first.text]]
    # The line can go on into what is new, and that stays.
    runs_on = Line(13.0, 15.0, "", [(13.0 + i * 0.1, 13.1 + i * 0.1, w[2]) for i, w in enumerate(first.words)] + said("and worship him.", 14.0))
    words, left_out, _ = hearing.in_order(Program([first, runs_on]))
    assert text(words) == "That we might see who he is. and worship him." and left_out == [[13.0, 13.7, first.text]]
    # Said over in its own time it was said twice; and words that are new stay, however they are timed.
    new = Line(13.0, 13.0, "And so we pray.", [(13.0, 13.0, f" {w}") for w in "And so we pray.".split()])
    words, left_out, _ = hearing.in_order(Program([first, line(first.text, 14.0), new]))
    assert text(words).count("That we might see") == 2 and "And so we pray." in text(words) and not left_out
