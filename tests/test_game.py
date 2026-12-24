"""The words, the puzzles and the rules, without sound or picture."""
import random
from pathlib import Path

import pytest

from engine import TICK
from game import (ECHO, ECHO_LETTERS, ECHO_MOST, KINDS, LADDER, LEVELS, MIX,
                  NEXT, OVER, PLAY, QUIET, READY, SCRAMBLE, TARGET, TELL,
                  Echo, Game, Ladder, Rules, Scramble, Target)
from words import Words, fits, one_apart, tidy

FOLDER = Path(__file__).parent.parent / "assets" / "words"
WORDS = Words(FOLDER)


def begin(kind, seed=1, **more):
    game = Game(WORDS, Rules((kind,), **more), seed)
    game.go_on()
    while game.state == TELL:
        game.tick()
    game.take_events()
    return game


def enter(game, text):
    for char in text:
        game.type(char)
    game.enter()
    return game.last


def finish(game):
    """Solve the puzzle in the shortest way."""
    puzzle = game.puzzle
    if puzzle.kind == LADDER:
        for word in puzzle.answer()[1:]:
            enter(game, word)
    elif puzzle.kind == SCRAMBLE:
        enter(game, puzzle.word)
    elif puzzle.kind == TARGET:
        for word in puzzle.left()[:puzzle.goal]:
            enter(game, word)
    else:
        while not puzzle.done:
            while game.state == TELL:
                game.tick()
            enter(game, puzzle.items)


# ---- words ---------------------------------------------------------------
@pytest.mark.parametrize("text, plain", [
    ("Apple", "apple"), (" CAT ", "cat"), ("café", "cafe"),
    ("it's", "its"), ("a1b2", "ab"), ("", ""), ("ＣＡＴ", "cat")])
def test_words_are_tidied(text, plain):
    assert tidy(text) == plain


def test_every_word_of_a_puzzle_is_accepted():
    for word in WORDS.common | set(WORDS.targets):
        assert word in WORDS.accepted, word
    assert all(len(set(word)) == len(word) == 7 for word in WORDS.targets)


def test_letters_are_used_once():
    assert fits("tree", "reteab") and not fits("tree", "treab")
    assert one_apart("cat", "cot") and not one_apart("cat", "dog")
    assert not one_apart("cat", "cat") and not one_apart("cat", "cats")


def test_own_words(tmp_path):
    own = tmp_path / "words.txt"
    own.write_text("# mine\nzyzzx Blorple\nA place: Tucson, Boston\n",
                   encoding="utf-8")
    words = Words(FOLDER, own)
    assert {"zyzzx", "blorple", "tucson", "boston"} <= words.accepted
    assert sorted(words.clues["A place"]) == ["boston", "tucson"]
    assert "blorple" not in words.common and words.own == 4


def test_a_bad_or_missing_list_does_no_harm(tmp_path):
    assert Words(FOLDER, tmp_path / "none.txt").own == 0
    bad = tmp_path / "bad.txt"
    bad.write_bytes(b"\xff\xfe\x00\xd8words")
    assert Words(FOLDER, bad).own == 0


# ---- making puzzles ------------------------------------------------------
@pytest.mark.parametrize("name", LEVELS)
def test_puzzles_can_be_solved(name):
    level = LEVELS[name]
    for seed in range(60):
        dice = random.Random(seed)
        ladder = Ladder(WORDS, level, dice)
        way = ladder.answer()
        assert way[0] == ladder.start and way[-1] == ladder.goal
        assert level.ladder[1] <= ladder.best <= level.ladder[2]
        assert all(one_apart(a, b) for a, b in zip(way, way[1:]))
        word = Scramble(WORDS, level, dice, set())
        assert sorted(word.letters) == sorted(word.word)
        assert word.letters != word.word
        target = Target(WORDS, level, dice, set())
        assert target.letters[0] == target.middle
        assert len(target.left()) >= target.goal
        assert fits(target.whole, target.letters)


def test_no_scramble_comes_twice_in_a_round():
    game = Game(WORDS, Rules((SCRAMBLE,) * 40, "easy"), 3)
    found = [turn.puzzle.word for turn in game.turns]
    assert len(set(found)) == len(found)


def test_the_seed_makes_the_round():
    def round_of(seed):
        return [(turn.kind, turn.puzzle.answer())
                for turn in Game(WORDS, Rules(MIX), seed).turns]
    assert round_of(5) == round_of(5) != round_of(6)


# ---- ladders -------------------------------------------------------------
def ladder(start="cat", goal="dog"):
    game = begin(LADDER, level="easy")
    puzzle = game.puzzle
    puzzle.start, puzzle.goal, puzzle.history = start, goal, [start]
    puzzle.best = len(WORDS.way(start, goal))
    return game


@pytest.mark.parametrize("word, answer", [
    ("cot", "step"), ("cats", "wrong length"), ("dog", "not one letter"),
    ("cxt", "not a word"), ("cat", "same word")])
def test_ladder_steps(word, answer):
    game = ladder()
    assert enter(game, word) == answer
    assert game.puzzle.now == ("cot" if answer == "step" else "cat")


def test_a_ladder_is_climbed():
    game = ladder()
    for word in ("cot", "cog", "dog"):
        enter(game, word)
    assert game.state == NEXT and game.player.score == 15
    assert game.player.combo == 1


def test_a_longer_ladder_gets_no_extra():
    game = ladder()
    for word in ("cut", "cot", "cog", "dog"):
        enter(game, word)
    assert game.player.score == 10


def test_back_down_the_ladder():
    game = ladder()
    enter(game, "cot")
    enter(game, "cop")
    assert enter(game, "cat") == "back"
    assert game.puzzle.history == ["cat"] and game.puzzle.wrong == 0


def test_ladder_hints_lead_to_the_goal():
    game = ladder()
    count = 0
    while game.state == PLAY:
        game.hint()
        hint = [e for e in game.take_events() if e[0] == "hint"][0][1]
        enter(game, hint)
        count += 1
    assert count == 3 and game.player.score == 15 - 9
    assert game.player.combo == 0


# ---- scrambled words -----------------------------------------------------
def test_scramble():
    game = begin(SCRAMBLE)
    word = game.puzzle.word
    assert enter(game, "zz") == "wrong letters"
    assert enter(game, word[:-1]) == "wrong letters"
    assert enter(game, word.upper()) == "solved"
    assert game.player.score == 10 - 2


def test_another_word_of_the_same_letters_counts():
    game = begin(SCRAMBLE)
    game.puzzle.word, game.puzzle.letters = "lemon", "nolem"
    assert enter(game, "melon") == "solved"
    game = begin(SCRAMBLE)
    game.puzzle.word, game.puzzle.letters = "lemon", "nolem"
    assert enter(game, "nolem") == "not a word"


def test_scramble_hints_never_give_the_whole_word():
    game = begin(SCRAMBLE)
    for _ in range(20):
        game.hint()
    assert game.puzzle.shown == len(game.puzzle.word) - 2
    assert [e[0] for e in game.take_events()][-1] == "no hint"
    enter(game, game.puzzle.word)
    assert game.player.score == max(1, 10 - 3 * game.puzzle.shown)


# ---- echo ----------------------------------------------------------------
def test_the_echo_grows():
    game = begin(ECHO)
    first = game.puzzle.items
    assert len(first) == 4 and set(first) <= set(ECHO_LETTERS)
    assert enter(game, first) == "echo right"
    assert game.puzzle.items[:-1] == first and game.state == TELL
    assert game.player.score == 4


def test_the_echo_is_told_one_by_one():
    game = Game(WORDS, Rules((ECHO,)), 4)
    game.go_on()
    seen = []
    while game.state == TELL:
        game.type("b")
        game.enter()
        game.tick()
        if game.shown and game.shown != seen[-1:]:
            seen += [game.shown] if not seen or seen[-1] != game.shown else []
    assert "".join(seen) == game.puzzle.items
    assert game.typed == "" and game.shown == ""


def test_three_misses_end_the_echo():
    game = begin(ECHO)
    for miss in range(3):
        while game.state == TELL:
            game.tick()
        assert game.state == PLAY
        enter(game, "bbbb")
    assert game.state == NEXT and not game.puzzle.solved
    assert game.puzzle.misses == 3


def test_the_echo_never_repeats_an_item_at_once():
    for seed in range(50):
        echo = Echo(LEVELS["hard"], seed % 2 == 0, random.Random(seed))
        while len(echo.items) < ECHO_MOST:
            echo.grow()
        assert all(a != b for a, b in zip(echo.items, echo.items[1:]))


def test_the_longest_echo_solves_it():
    game = begin(ECHO)
    finish(game)
    assert game.puzzle.solved and game.player.longest_echo == ECHO_MOST


def test_digits():
    game = begin(ECHO, digits=True)
    assert game.puzzle.items.isdigit()
    game.type("a")
    assert game.typed == ""
    assert enter(game, game.puzzle.items) == "echo right"


# ---- target words --------------------------------------------------------
def target():
    game = begin(TARGET, level="easy")
    puzzle = game.puzzle
    puzzle.whole, puzzle.middle = "painter", "a"
    puzzle.letters = "apinter"
    return game


@pytest.mark.parametrize("word, answer, points", [
    ("ant", "found", 1), ("rain", "found", 2), ("painter", "found", 10),
    ("at", "too short", 0), ("tin", "no middle", 0), ("papa",
                                                      "wrong letters", 0),
    ("atn", "not a word", 0)])
def test_target_words(word, answer, points):
    game = target()
    assert enter(game, word) == answer
    assert game.player.score == points


def test_a_word_counts_once():
    game = target()
    enter(game, "rain")
    assert enter(game, "RAIN") == "found before"
    assert game.player.score == 2 and game.puzzle.wrong == 0


def test_enough_words_end_the_puzzle():
    game = target()
    for word in ("ant", "rain", "pain", "pan", "tan"):
        enter(game, word)
    assert game.puzzle.solved and game.player.score == 1 + 2 + 2 + 1 + 1 + 5
    assert "painter" == game.puzzle.answer()[0]


# ---- a round -------------------------------------------------------------
def test_typing_and_taking_back():
    game = begin(SCRAMBLE)
    game.enter()                         # nothing typed: nothing happens
    game.rub_out()
    assert game.puzzle.wrong == 0
    game.type("a")
    game.type("1")
    game.type("b")
    game.rub_out()
    assert game.typed == "a"
    for _ in range(50):
        game.type("z")
    assert len(game.typed) == ECHO_MOST


def test_combos():
    game = Game(WORDS, Rules((SCRAMBLE,) * 3), 2)
    scores = []
    for _ in range(3):
        game.go_on()
        finish(game)
        scores.append(game.player.score)
        game.go_on()
    assert scores == [10, 22, 36] and game.state == OVER


def test_giving_up_ends_a_combo():
    game = Game(WORDS, Rules((SCRAMBLE,) * 2), 2)
    game.go_on()
    finish(game)
    game.go_on()
    game.go_on()
    game.give_up()
    assert game.state == NEXT and game.player.combo == 0
    assert not game.puzzle.solved


@pytest.mark.parametrize("players", [1, 2, 4])
def test_everybody_gets_the_same_kinds(players):
    game = Game(WORDS, Rules(players=players), 8)
    for turn in game.turns:
        assert game.turn is turn
        game.go_on()
        finish(game)
        game.go_on()
    assert game.state == OVER
    for player in range(players):
        assert tuple(t.kind for t in game.turns
                     if t.player == player) == MIX
    assert game.leaders()


# ---- time ----------------------------------------------------------------
def pass_time(game, seconds):
    for _ in range(round(seconds / TICK)):
        game.tick()


def test_no_clock_without_a_timer():
    game = begin(SCRAMBLE)
    pass_time(game, 1000)
    assert game.state == PLAY


def test_the_clock_waits_while_a_puzzle_is_told():
    game = Game(WORDS, Rules((SCRAMBLE,), minutes=3), 1)
    pass_time(game, 100)
    assert game.state == READY and game.player.clock == 180
    game.go_on()
    pass_time(game, QUIET)
    assert game.player.clock == pytest.approx(180, abs=0.02)
    pass_time(game, 5)
    assert game.player.clock == pytest.approx(175, abs=0.03)


def test_typing_starts_the_clock():
    game = begin(SCRAMBLE, minutes=3)
    game.type("a")
    pass_time(game, 5)
    assert game.player.clock == pytest.approx(175, abs=0.02)


def test_the_time_runs_out():
    game = Game(WORDS, Rules((SCRAMBLE,) * 2, players=2, minutes=3), 1)
    game.go_on()
    game.type("a")
    pass_time(game, 180.1)
    kinds = [event for event in game.take_events()]
    assert [e[1] for e in kinds if e[0] == "time"] == [
        60, 30, 10, 5, 4, 3, 2, 1]
    assert ("time up",) in [tuple(e) for e in kinds]
    assert game.state == NEXT and game.players[0].out
    game.go_on()
    assert game.turn.player == 1         # the other one still has time
    game.go_on()
    finish(game)
    game.go_on()
    assert game.turn.player == 1


def test_the_echo_does_not_use_up_time():
    game = begin(ECHO, minutes=3)
    assert game.player.clock == 180


def test_the_frame_rate_does_not_matter():
    ends = []
    for frame in (0.004, 0.016, 0.1):
        game = Game(WORDS, Rules((ECHO,), minutes=3), 9)
        game.go_on()
        passed = 0.0
        while passed < 60:
            game.update(frame)
            passed += frame
        ends.append(round(game.player.clock))
    assert max(ends) - min(ends) <= 1


def test_all_kinds_are_in_the_mix():
    assert set(MIX) == set(KINDS)
