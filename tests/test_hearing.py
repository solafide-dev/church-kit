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


def fast(text: str, start: float, each: float = 0.02) -> list:
    return [(start + i * each, start + (i + 1) * each, " " + w) for i, w in enumerate(text.split())]


def test_what_is_said_over_in_no_time_was_said_once():
    see, after = said("That we might see who he is.", 10.0), said("And worship him.", 14.0)
    words, out = hearing.once(see + fast("That we might see who he is.", 13.0) + after)
    assert words == see + after and [t for _a, _b, t in out] == ["That we might see who he is."]
    # With a slip between, or the false one first; what stays has the times of the one that was said.
    words, _ = hearing.once(said("strengthened in the person of", 10.0) + fast("your spirit, you were strengthened in the person of", 12.1) + said("the Holy Spirit.", 14.0))
    assert text(words) == "strengthened in the person of the Holy Spirit."
    true = said("As they finished up their own coffee.", 14.0)
    words, _ = hearing.once(said("the black sheep of his home.", 10.0) + fast("As they finished up their home town.", 13.9) + true)
    assert text(words) == "the black sheep of his home. As they finished up their own coffee." and words[6:] == true
    # It ends as the second does, before what comes after it.
    words, _ = hearing.once(said("It is by the Spirit.", 10.0) + fast("It is by the Spirit", 12.1) + said("that we stand.", 13.0))
    assert text(words) == "It is by the Spirit that we stand."


def test_what_a_preacher_says_twice_stays_twice():
    twice = said("Rejoice in the Lord always. Rejoice in the Lord always.", 10.0, 0.23)
    assert hearing.once(twice) == (twice, [])
    quick = said("We believe.", 0.0) + fast("and so we pray with him", 1.0)  # quick, and said once
    assert hearing.once(quick) == (quick, []) and hearing.once([]) == ([], [])


def test_what_is_said_quickly_between_words_that_come_twice_is_not_lost():
    """A few words that come twice, and between them what is said nowhere else: people do speak so quickly."""
    walk = fast("I'm going to show you the road that", 10.0, 0.13) + said("I'm going to walk.", 11.04)
    assert hearing.once(walk) == (walk, [])
    ask = said("So what", 10.0) + fast("are we to do? How are we to", 11.0, 0.145) + said("go on from here?", 12.2)
    assert hearing.once(ask) == (ask, [])


def test_a_prayer_written_like_a_song_is_read_afresh_where_the_text_before_is_written_so_too():
    lines = ("Thank you Lord That you give us Our daily bread And we rest now " * 4).split()
    words = said("We pray.", 0.0) + said(" ".join(lines), 1.0)
    asked = []

    def reread(start, end, before):
        asked.append(before)
        return lines if before else ("Thank you, Lord, that you give us our daily bread. And we rest now. " * 4).split()

    out, read = hearing.punctuate(words, reread)
    assert asked == ["We pray.", ""] and read == 1 and len(out) == len(words)
    assert "Thank you, Lord, that you give us our daily bread. And we rest now." in text(out)


def held(text: str, start: float, each: float = 0.9, unsure: bool = False) -> Line:
    """A line as it is sung: the words are held."""
    words = said(text, start, each)
    return Line(words[0][0], words[-1][1], text, words, unsure)


SUNG = "Amazing grace! how sweet the sound, that saved a wretch like me!"
BEFORE = "So this next song is a prayer. Let us ask him to open our eyes."
AFTER = "And Father, that is what we ask of you. Help us now, we pray."


def test_what_is_said_between_songs_comes_back_and_the_songs_stay_out():
    """A program that looks for speech first finds none in some minutes of song, and what is said
    before the last song and after it was lost with it."""
    songs = [held(SUNG, 40.0 + i * 12) for i in range(4)] + [held(SUNG, 120.0 + i * 12) for i in range(4)]
    program = Program([line("Welcome to you all this morning.", 5.0), line("Turn with me to Romans.", 200.0)])
    asked = []

    def unfiltered(start, end):
        asked.append((start, end))
        return sorted([*songs, line(BEFORE, 100.0), line(AFTER, 180.0), held("Thank you. " * 6, 172.0, 0.35, unsure=True)], key=lambda l: l.start)

    program.length, program.unfiltered = 210.0, unfiltered
    done, _words = hearing.transcribe(program, [True] * 2100)
    whole = " ".join(t for _a, _b, t in done["segments"])
    assert whole == f"Welcome to you all this morning. {BEFORE} {AFTER} Turn with me to Romans."
    assert len(asked) == 1 and asked[0][0] < 10 and asked[0][1] > 199  # the long stretch, once
    assert [round(a) for a, _b in done["filled"]] == [100, 180]  # where the words are, and not the songs
    assert sum(seconds for _a, _b, seconds in done["unheard"]) > 150  # the songs are still told of


def test_the_silence_a_stretch_begins_with_is_not_read():
    program, asked = Program([line("Turn with me to Romans.", 340.0)]), []
    program.length, program.unfiltered = 342.0, lambda start, end: asked.append((start, end)) or []
    hearing.transcribe(program, [False] * 3000 + [True] * 420)
    assert len(asked) == 1 and asked[0][0] == 299.0 and 339 < asked[0][1] < 341, asked


def test_a_short_stretch_without_words_is_not_heard_for_a_song():
    program = Program([line("Turn with me to Romans.", 0.0), line("Let us pray.", 18.0)])
    program.length, program.unfiltered = 20.0, None
    assert hearing.transcribe(program, [True] * 200)[0]["segments"]


def test_speech_is_told_from_song_by_how_fast_the_words_come():
    said_, sung = line(BEFORE, 100.0), held(SUNG, 40.0)
    assert hearing.spoken([sung, said_]) == [said_]
    assert hearing.spoken([line("Please be seated.", 100.0)]) == []  # too few words to tell by
    crammed = Line(50.0, 50.5, BEFORE, said(BEFORE, 50.0, 0.03))
    assert hearing.spoken([crammed]) == []  # more than anybody says in the time
    assert hearing.spoken([line("I will give them a blessing.", i * 2.5) for i in range(6)]) == []  # a loop, or a chorus
    # A short line goes with the speech it stands beside, and not with a song.
    short = line("Yes, let us.", said_.end + 1)
    assert hearing.spoken([sung, said_, short]) == [said_, short] and hearing.spoken([sung, short]) == []
    assert hearing.spoken([]) == []


# Sentences broken into bits -----------------------------------------------------------------

WHOLE_ = ("We were brought in by such a great love that we ought to love one another. "
          "The world will know him by the love that it sees among his own people here. ")


def test_sentences_broken_into_bits_are_put_together_and_no_word_is_changed():
    """Given its own text to go on from, a program can put a full stop after every few words, for minutes."""
    tokens = (WHOLE_ * 12).split()
    bits = [w.strip(".").capitalize() if i % 3 == 0 else w.strip(".") + ("." if i % 3 == 2 else "") for i, w in enumerate(tokens)]
    words = [(i * 0.4, i * 0.4 + 0.3, " " + w) for i, w in enumerate(["Turn", "with", "me", "to", "the", "first", "letter", "of", "John."] + bits)]
    asked = []

    def reread(start, end, before):
        asked.append((round(end - start), before))
        return [tokens[round(w[0] / 0.4) - 9] if w[0] >= 3.6 else w[2].strip() for w in words if start <= w[0] < end]

    done, read = hearing.punctuate(words, reread)
    assert text(done[9:]) == " ".join(tokens) and text(done[:9]).endswith("letter of John.")
    assert [w[:2] for w in done] == [w[:2] for w in words] and read == len(asked) > 1
    assert all(seconds < 120 and before == "" for seconds, before in asked)  # some at a time, with nothing before it to copy
    # Where it is heard so again, the preacher speaks so, and nothing is changed; nor for a reading with no full stops at all.
    for other in (lambda s, e, b: [w[2].strip() for w in words if s <= w[0] < e], lambda s, e, b: [w[2].strip(" .") for w in words if s <= w[0] < e], lambda *_: []):
        assert hearing.punctuate(words, other) == (words, 0)


def test_a_word_heard_otherwise_does_not_keep_a_full_stop_in_a_sentence_that_goes_on():
    words = [(i, i + 0.5, " " + w) for i, w in enumerate("By a grate love. That we. Ought to love. ".split())]
    hearing._take(words, 0, len(words), "By a great dove that we ought to love.".split())
    assert text(words) == "By a grate love that we ought to love."


def test_what_a_run_of_bits_is():
    from kit import punctuation

    assert punctuation.chopped((WHOLE_ * 10).split()) == []
    few = "He is risen. He is risen indeed. Hallelujah. "
    assert punctuation.chopped((WHOLE_ * 5 + few * 2 + WHOLE_ * 5).split()) == []
    long = len((WHOLE_ * 5).split())
    assert punctuation.chopped((WHOLE_ * 5 + "Come to him. " * 12 + WHOLE_ * 5).split()) == [(long, long + 36)]
    assert punctuation.chopped(("Come to him. " * 12).split(), punctuation.MANY) == []


# Where two hearings meet (0.9.0) -------------------------------------------------------------------


def at(*parts) -> list:
    """Words with their times: ("a few words", from, to), the time shared out between them."""
    out = []
    for text_, a, b in parts:
        each = text_.split()
        out += [(round(a + (b - a) * i / len(each), 3), round(a + (b - a) * (i + 1) / len(each), 3), " " + w) for i, w in enumerate(each)]
    return out


def hears(*parts):
    """What is heard of a stretch by itself, from a recording where this was said."""
    really = at(*parts)
    asked = []

    def alone(start, end):
        asked.append((start, end))
        return [w for w in really if start <= (w[0] + w[1]) / 2 < end]

    alone.asked = asked
    return alone


COIN = ("sheep. In the second story, a woman searched for the coin. In this one the younger", 718.9, 726.0)


def test_the_end_of_a_window_that_was_guessed_is_put_right():
    """ "a woman saw the sheep. searched for the coin": the window ended after "a woman"."""
    alone = hears(("went out after the", 717.0, 718.9), COIN)
    truth = alone(0, 999)
    cut = next(i for i, w in enumerate(truth) if w[2] == " searched")
    t = truth[cut][0]
    words = [*truth[:cut], (t, t, " saw"), (t, t, " the"), (t, t, " sheep."), *truth[cut:]]
    assert hearing.where_it_guessed(words) == [(cut, cut + 3)]
    assert text(hearing.put_right(words, alone)) == text(truth)


def test_one_guessed_word_that_ends_a_sentence_that_goes_on_is_put_right():
    alone = hears(("We have looked down on people you were glad to welcome. Thank you that you come out", 953.0, 962.0))
    truth = alone(0, 999)
    k = next(i for i, w in enumerate(truth) if w[2] == " to")
    words = [*truth[:k], (truth[k][0], truth[k][0] + 0.02, " for."), *truth[k:]]
    assert text(hearing.put_right(words, alone)) == text(truth)


def test_what_was_said_quickly_and_heard_so_again_stays_as_it_is():
    alone = hears(("he is working. Somebody", 145.0, 146.3), ("had to. While", 146.3, 146.42), ("his brother was away spending the money", 146.42, 149.0))
    words = alone(0, 999)
    assert hearing.where_it_guessed(words) and hearing.put_right(words, alone) == words


def test_nothing_is_changed_where_the_two_hearings_do_not_meet_on_both_sides():
    truth = at(("In the second story a woman searched for the coin", 100.0, 105.0))
    words = [*truth[:6], (103.0, 103.0, " saw"), (103.0, 103.0, " it."), *truth[6:]]
    assert hearing.put_right(words, lambda a, b: []) == words
    assert hearing.put_right(words, lambda a, b: at(("something else altogether was heard here now", 100.0, 105.0))) == words
    assert hearing.put_right(words, lambda a, b: truth[:7]) == words  # it stops short
    late = [(a + 3, b + 3, t) for a, b, t in truth]  # the same words, and another place
    assert hearing.put_right(words, lambda a, b: late) == words
    assert hearing.put_right(words[5:8], lambda a, b: truth) == words[5:8]  # with nothing around it to go by


def test_what_is_heard_again_and_guessed_again_is_not_taken():
    truth = at(("In the second story a woman searched for the coin", 100.0, 105.0))
    guess = [*truth[:6], (103.0, 103.0, " saw"), (103.0, 103.0, " it."), *truth[6:]]
    other = [*truth[:6], (103.0, 103.0, " lost"), (103.0, 103.0, " one."), *truth[6:]]
    assert hearing.put_right(guess, lambda a, b: other) == guess


def test_a_filled_stretch_that_ends_inside_a_sentence_is_joined_where_both_hearings_agree():
    """ "go after the one": the stretch without words ended in the middle of "ninety-nine"."""
    alone = hears(("What man among you if he has a hundred sheep and loses one of them", 76.0, 82.0),
                  ("does not leave the ninety-nine in the pasture and go after the one that is lost", 82.0, 88.6), ("until he finds it", 88.6, 90.0))
    truth = alone(0, 999)
    cut = next(i for i, w in enumerate(truth) if w[2] == " ninety-nine")
    late = [(truth[cut][1] - 0.1, truth[cut][1], " 9"), *truth[cut + 1:]]

    def first(start, end):  # the stretch by itself ends in a guess
        return [w for w in truth[:cut] if w[0] >= start] + [(truth[cut][0], end - 0.1, " nine"), (end - 0.1, end, " sheep?")]

    heard = [True] * 900
    words, filled, _left = hearing.fill([(0.0, 75.0, " x"), *late], [i >= 755 for i in range(900)], first, alone)
    assert text(words).endswith("does not leave the ninety-nine in the pasture and go after the one that is lost until he finds it"), text(words)
    assert len(filled) == 1 and heard


def test_a_filled_stretch_with_a_pause_on_both_sides_is_heard_once():
    alone = hears(("There is a river", 21.5, 23.0))
    words, filled, _ = hearing.fill(at((" ".join(["one two three four"] * 10), 0.0, 20.0), ("five six seven", 25.0, 28.0)), [i < 200 or 212 <= i < 232 or 250 <= i for i in range(280)], alone)
    assert len(alone.asked) == 1 and "There is a river" in text(words) and len(filled) == 1


def test_a_repeat_that_took_no_time_is_not_kept_because_the_sentence_has_the_words_twice():
    """ "We are lost, and it is our own fault that we are lost" was written as "We are lost" three times."""
    real = [line("Got into the habit of thinking about him.", 0.0), line("We are lost, and it is our own fault that we are lost.", 4.0), line("And here is the other thing about a lost sheep.", 10.0)]
    guess = Line(4.0, 6.4, " We are lost. We are lost. We are lost.", [*said("We are lost.", 4.0), *said("We are lost.", 5.2), *((6.4, 6.4, w) for w in (" We", " are", " lost."))])
    program = Program([real[0], guess, real[2]], alone=real)
    segments = hearing.transcribe(program)[0]["segments"]
    assert "about him. We are lost, and it is our own fault that we are lost. And here" in " ".join(s[2] for s in segments), segments
    assert len(program.asked) == 1  # the reading goes on as it was: only this place is heard again


def test_a_refrain_that_is_heard_again_as_often_stays():
    refrain = Line(4.0, 8.0, "", [*said("We are lost.", 4.0), *said("We are lost.", 5.2), *((6.4, 6.4, w) for w in (" We", " are", " lost."))])
    program = Program([refrain], alone=[refrain])
    assert text(hearing.in_order(program)[0]) == "We are lost. We are lost. We are lost."


def test_a_few_words_dropped_in_a_short_gap_come_back_and_nothing_else_is_changed():
    """ "He says, I have sinned. And he puts heaven first": the window ended after "He says"."""
    alone = hears(("He has nothing to slip in. He says,", 434.0, 437.0), ("I have sinned.", 437.2, 438.4), ("And he puts heaven first. He has wronged his father", 438.6, 443.0))
    truth = alone(0, 999)
    short = [w for w in truth if not 437.1 < w[0] < 438.5]
    heard = [4340 <= i for i in range(4430)]
    assert text(hearing.dropped(short, heard, alone)) == text(truth)
    assert hearing.dropped(truth, heard, alone) == truth
    fewer = hears(("He has nothing to slip in. He says,", 434.0, 437.0), ("And he puts first. He has wronged his father", 438.6, 443.0))
    assert hearing.dropped(short, heard, fewer) == short  # a hearing that has less is not taken


def test_a_noisy_service_is_not_heard_all_over_again():
    asked = []
    words = [w for i in range(100) for w in at((f"one two three four w{i}", i * 6.0, i * 6.0 + 4.5))]
    hearing.dropped(words, [True] * 6000, lambda a, b: asked.append(a) or [])
    assert 0 < len(asked) <= 11


def test_a_few_words_written_twice_are_put_right_when_one_of_them_took_no_time():
    alone = hears(("That is a question", 136.0, 137.2), ("every generation asks about everything good", 137.3, 141.0))
    truth = alone(0, 999)
    twice = [*truth[:4], (137.3, 137.8, " every"), (137.8, 138.3, " generation."), (138.3, 138.4, " Every"), (138.4, 138.6, " generation"), *[(a + 0.3, b + 0.3, t) for a, b, t in truth[6:]]]
    assert hearing.where_it_guessed(twice) == [(4, 8)] and text(hearing.put_right(twice, alone)).lower() == text(truth).lower()


def test_what_a_preacher_says_twice_is_not_even_looked_into():
    for words in (at(("He says it twice. Not to us, not to us. We are so", 470.0, 474.5)), at(("put it on him. Put it on him. The boy", 752.0, 755.0)), at(("Continue. Continue in the things", 589.0, 592.0))):
        assert hearing.where_it_guessed(words) == []


def test_a_guess_before_a_song_does_not_bring_the_song_in():
    song = ("holy holy holy Lord God almighty early in the morning our song shall rise to thee", 112.0, 122.0)
    before, after = ("now let us stand together and sing to the Lord", 100.0, 104.0), ("please be seated and open your Bibles", 127.0, 130.0)
    alone = hears(before, song, after)
    words = [*at(before)[:-1], (104.0, 104.0, " Lord"), (104.0, 104.02, " today."), *at(after)]
    assert "holy" not in text(hearing.put_right(words, alone))
    words = [*at(before), *at(after)]
    assert hearing.dropped(words, [1000 <= i for i in range(1400)], alone) == words


def test_a_second_hearing_that_lost_words_is_not_taken():
    truth = at(("when you pray say our father who art in heaven hallowed be thy name amen", 50.0, 57.0))
    words = [*truth[:8], (truth[8][0], truth[8][0], " x"), (truth[8][0], truth[8][0], " y."), *truth[8:]]
    assert hearing.put_right(words, lambda a, b: truth) == truth
    assert hearing.put_right(words, lambda a, b: truth[:7] + truth[9:]) == words
    assert hearing.lost("the coin the coin she".split(), "the coin she".split()) == 0  # what stood twice
    assert hearing.lost("there are christians there".split(), "the shepherd there are".split()) == 0  # heard otherwise


def test_words_said_over_and_over_are_joined_where_they_belong():
    truth = at(("lord truly and no no no no holy holy holy them he the my lord", 0.0, 5.7))
    words = [*truth[:5], (truth[5][0], truth[5][0], " uh"), (truth[5][0], truth[5][0], " huh."), *truth[5:]]
    for off in (-0.35, 0.0, 0.35):
        got = text(hearing.put_right(words, lambda a, b: [(s + off, e + off, w) for s, e, w in truth]))
        assert got in (text(truth), text(words)), (off, got)
