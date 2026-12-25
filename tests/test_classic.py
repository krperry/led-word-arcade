"""The eight games of the Brain Baffler, checked against its manual."""
import random

import pygame
import pytest
from helpers import heard, make_app, run_for

import classic
import handheld
from classic import (CHALLENGE, COUNT, GUESS, HIDDEN, LEFT, NEXT, OVER,
                     REPEAT, RIGHT, SECRET, SPIN, VOTE, WORD)


class Few:
    """A small word list."""
    accepted = {"spot", "post", "stop", "tops", "hang", "succinct", "cat",
                "brain", "aa"}
    common = {"spot", "hang", "brain"}


def make(name, alone=False, seed=1, step=1.0):
    return classic.GAMES[name](Few, alone, step, seed)


def write(game, text):
    for char in text:
        game.type(char)


def secret(game, text):
    write(game, text)
    game.enter()
    assert game.state == HIDDEN
    game.enter()


# ---- Anagrams --------------------------------------------------------------
def test_anagrams_scoring():
    game = make("Anagrams")
    assert game.state == SECRET and game.side == LEFT   # left enters first
    secret(game, "spot")
    assert game.state == GUESS and game.side == RIGHT
    assert sorted(game.display()) == sorted("spot") != game.display()
    game.refresh()
    assert game.scores == [0, 5]
    game.buy()
    assert game.scores == [0, 30] and game.bought == 1
    write(game, "sp")
    assert sorted(game.display()) == ["o", "t"]   # used letters disappear
    game.type("z")                       # not in the word: disregarded
    write(game, "ot")
    assert game.state == NEXT and game.scores == [0, 30]
    game.enter()
    assert game.state == SECRET and game.side == RIGHT  # they take turns


def test_anagrams_wants_the_word_that_was_entered():
    game = make("Anagrams")
    secret(game, "spot")
    write(game, "stop")
    assert game.state == GUESS and len(game.display()) == 4
    assert ("wrong word", "stop") in game.events


def test_anagrams_clock_and_giving_up():
    game = make("Anagrams")
    secret(game, "spot")
    game.update(3)                       # the clock waits while they are read
    assert game.scores[RIGHT] == 1
    game.update(10)
    assert game.scores[RIGHT] == 11
    game.give_up()
    assert game.scores[RIGHT] == 111 and game.state == NEXT
    assert game.leader() == LEFT         # the lowest score wins


def test_buying_the_last_letter_is_giving_up():
    game = make("Anagrams")
    secret(game, "spot")
    for _ in range(4):
        game.buy()
    assert game.scores[RIGHT] == 3 * 25 + 100 and game.state == NEXT


def test_999_ends_the_game():
    game = make("Anagrams")
    game.scores = [0, 990]
    secret(game, "spot")
    game.give_up()
    assert game.scores[RIGHT] == 999
    game.enter()
    assert game.state == OVER and game.leader() == LEFT


def test_too_long_and_unlisted_secrets():
    game = make("Anagrams")
    write(game, "abcdefghi")
    assert game.typed == "" and game.events[-1] == ("too long",)
    write(game, "qwx")
    game.enter()
    assert game.state == SECRET
    game.enter()                         # it was meant
    assert game.state == HIDDEN
    assert make("Go Hang").longest == 7


@pytest.mark.parametrize("word", ["aa", "aaa", "ab"])
def test_words_with_no_other_order(word):
    game = make("Anagrams")
    write(game, word)
    game.enter()
    game.enter()
    if game.state == HIDDEN:
        game.enter()
    assert game.state == GUESS


# ---- Build-A-Word ----------------------------------------------------------
def take(game, char, side):
    game.change = char
    game.player(side)


def build(game, word, sides):
    game.fixed = word[0]
    for char, side in zip(word[1:], sides):
        take(game, char, side)
        if len(game.fixed) < len(word):
            game.update(8)
            game.state = SPIN


def test_the_letter_changes_every_second():
    game = make("Build-A-Word")
    first, seen = game.fixed, set()
    for _ in range(20):
        seen.add(game.change)
        before = game.change
        game.update(1)
        assert game.change != before and game.fixed == first
    assert len(seen) > 5
    game.clear()
    assert game.state == SPIN and len(game.fixed) == 1


def test_a_finished_word():
    game = make("Build-A-Word")
    build(game, "cat", (LEFT, RIGHT))
    assert game.scores == [1, 1] and game.state == CHALLENGE
    game.stop()
    # 10 points for each added letter; the first letter is not counted.
    assert game.scores == [1, 21] and game.state == NEXT


def test_the_challenge_of_the_manual():
    """S U C C I: the word was SUCCINCT, so the challenge failed."""
    game = make("Build-A-Word")
    build(game, "succi", (LEFT, RIGHT, LEFT, RIGHT))
    game.stop()
    assert game.state == WORD and game.side == RIGHT
    write(game, "succinct")
    game.enter()
    assert game.scores == [2, 2 + 40]


@pytest.mark.parametrize("answer", ["", "cat", "succi"])
def test_a_challenge_that_is_won(answer):
    game = make("Build-A-Word")
    build(game, "succi", (LEFT, RIGHT, LEFT, RIGHT))
    game.stop()
    write(game, answer)
    game.enter()
    if game.state == VOTE:
        game.vote(False)
    assert game.scores == [32, 2]


def test_people_may_accept_a_word():
    game = make("Build-A-Word")
    build(game, "bos", (LEFT, RIGHT))
    game.stop()
    write(game, "boston")
    game.enter()
    assert game.state == VOTE and game.events[-1] == ("vote", "boston")
    game.vote(True)
    assert game.scores == [1, 21]


def test_a_late_stop_is_ignored():
    game = make("Build-A-Word")
    build(game, "cat", (LEFT, RIGHT))
    game.update(6)
    assert game.state == SPIN
    game.stop()
    assert game.state == SPIN and game.fixed == "cat"


# ---- Flash Word ------------------------------------------------------------
@pytest.mark.parametrize("name, count", [("Flash Word", 1),
                                         ("Third Degree Flash Word", 3)])
def test_letters_flash(name, count):
    game = make(name)
    game.update(4)
    for _ in range(200):
        before = game.display()
        game.update(1)
        changed = sum(a != b for a, b in zip(before, game.display()))
        assert len(game.display()) == 8 and changed == count
        assert game.display().count("*") <= 1


def test_a_flash_word_is_a_point_a_letter():
    game = make("Flash Word")
    game.letters = list("nairbxyz")
    game.player(LEFT)
    game.update(5)
    assert game.display() == "nairbxyz"  # frozen
    write(game, "brain")
    game.enter()
    assert game.scores == [5, 0] and game.state == NEXT
    game.refresh()                       # the same letters again
    game.update(5)
    assert game.display() == "nairbxyz"
    game.player(RIGHT)
    write(game, "brain")                 # not twice
    game.enter()
    assert game.scores == [5, 0]


def test_the_star_is_any_letter():
    game = make("Flash Word")
    game.letters = list("*airbxyz")
    assert game.possible("brain") and not game.possible("brains")


# ---- Copy That -------------------------------------------------------------
def test_copy_that():
    game = make("Copy That")
    game.update(9.6)
    row = game.row
    assert len(row) == 10 and set(row) <= set("1234")
    assert game.display() == row[-8:]    # only eight fit
    game.player(LEFT)
    assert game.state == REPEAT and game.side == RIGHT
    write(game, row)
    assert game.scores == [0, 1]
    game.player(RIGHT)                   # the same row, from memory
    assert game.state == REPEAT and game.side == LEFT
    write(game, "".join("2" if c == "1" else "1" for c in row))
    assert game.scores == [0, 2]         # wrong: a point for the other side
    game.refresh()
    assert game.state == COUNT
    game.update(3)
    assert game.row[:3] == row[:3] and game.shown == 3


def test_copy_that_alone():
    game = make("Copy That", alone=True)
    game.update(3)
    game.player(LEFT)
    assert game.side == LEFT
    write(game, game.row)
    assert game.scores == [1, 0]


# ---- Go Hang ---------------------------------------------------------------
def test_go_hang_of_the_manual():
    game = make("Go Hang")
    assert game.side == RIGHT            # the left player guesses first
    secret(game, "hang")
    assert game.side == LEFT and game.display() == "8____"
    game.type("a")
    assert game.display() == "8_a__"
    game.type("e")
    assert game.display() == "7_a__"
    game.type("e")                       # not deducted twice
    assert game.left == 7
    write(game, "hng")
    assert game.scores == [1, 0] and game.state == NEXT


def test_eight_misses():
    game = make("Go Hang")
    secret(game, "hang")
    write(game, "bcdefij")
    assert game.state == GUESS
    game.type("k")
    assert game.scores == [0, 1] and game.state == NEXT


# ---- Concussion ------------------------------------------------------------
def test_the_guide_numbers_of_the_manual():
    game = make("Concussion 2")
    assert game.side == LEFT
    secret(game, "2468")
    assert game.side == RIGHT
    write(game, "1234")
    assert game.guesses[-1] == ("1234", 2, 0)   # both in the wrong place
    write(game, "2486")
    assert game.guesses[-1] == ("2486", 2, 2)
    assert game.display() == "2 2486 2"
    write(game, "2468")
    assert game.scores == [0, 3] and game.state == NEXT


def test_guides_with_the_same_number_twice():
    game = make("Concussion 2")
    secret(game, "1123")
    write(game, "1411")
    assert game.guesses[-1] == ("1411", 1, 1)


def test_concussion_1_starts_on_the_right_and_hides_a_number():
    game = make("Concussion 1")
    assert game.side == RIGHT and game.state == GUESS
    assert len(game.secret) == 4 and game.secret.isdigit()
    write(game, game.secret)
    game.enter()
    assert game.side == LEFT


# ---- all of them -----------------------------------------------------------
@pytest.mark.parametrize("alone", [False, True])
@pytest.mark.parametrize("name", classic.GAMES)
def test_any_keys_at_any_time(tmp_path, name, alone):
    """Wild pressing never breaks a game, its words or its picture."""
    app = make_app(tmp_path)
    app.welcoming = False
    app.chosen[handheld.PLAYERS] = "1" if alone else "2"
    app.start_original(name)
    dice = random.Random(name)
    keys = [pygame.K_RETURN, pygame.K_SPACE, pygame.K_LEFT, pygame.K_RIGHT,
            pygame.K_BACKSPACE, pygame.K_UP, pygame.K_y, pygame.K_n,
            *range(pygame.K_F2, pygame.K_F8 + 1),
            *map(ord, "aeiostl1234")]
    surface = pygame.Surface((1200, 900))
    states = set()
    for turn in range(1500):
        app.key(dice.choice(keys))
        app.update(dice.choice((0.01, 0.3)))
        if app.page != "game":
            break
        states.add(app.game.state)
        app.original.what_to_do(), app.prompt(), app.score_line()
        if turn % 10 == 0:
            app.draw_board(surface)
        assert all(0 <= score <= 999 for score in app.game.scores)
        if app.game.state != SECRET and app.game.state != HIDDEN:
            continue
        assert app.game.state == HIDDEN or set(app.game.display()) == {"*"}
    assert states and app.spoken


def play(tmp_path, name, **chosen):
    app = make_app(tmp_path)
    app.welcoming = False
    app.chosen.update(chosen)
    app.start_original(name)
    return app


def keys(app, text):
    for char in text:
        app.key(ord(char))


def test_a_secret_is_never_told(tmp_path):
    app = play(tmp_path, "Anagrams")
    assert "in secret" in app.spoken[-1]
    count = len(app.spoken)
    keys(app, "spot")
    assert len(app.spoken) == count and len(heard(app, "key")) == 4
    app.key(pygame.K_RETURN)
    app.key(pygame.K_F2)
    app.key(pygame.K_RETURN)
    app.key(pygame.K_F2)
    told = " ".join(app.spoken[count:]).lower().replace(", ", "")
    assert "spot" not in told
    app.key(pygame.K_F8)
    run_for(app, 1)
    assert "It was SPOT." in app.spoken[-1]


def test_a_whole_game_alone_by_ear(tmp_path):
    app = play(tmp_path, "Go Hang", **{handheld.PLAYERS: "1"})
    app.key(pygame.K_RETURN)
    assert "blank" in app.spoken[-1]
    keys(app, app.game.secret)
    run_for(app, 1)
    assert "Right!" in app.spoken[-1] and "You: 1." in app.spoken[-1]


def test_each_changing_letter_is_spoken_and_beeps(tmp_path):
    app = play(tmp_path, "Build-A-Word")
    count = len(app.spoken)
    run_for(app, 8)
    beeps = len(heard(app, "beep"))
    assert beeps >= 3 and len(app.spoken) - count == beeps
    app.key(pygame.K_l)
    assert app.game.owner == RIGHT and app.spoken[-1].startswith("Right: ")


def test_reading_the_letters_holds_them(tmp_path):
    app = play(tmp_path, "Flash Word")
    run_for(app, 10)
    app.key(pygame.K_F2)
    before = app.game.display()
    run_for(app, 3.5)
    assert app.game.display() == before


def test_the_game_stops_in_the_menu(tmp_path):
    app = play(tmp_path, "Copy That")
    run_for(app, 6)
    app.key(pygame.K_ESCAPE)
    ticks = app.game.ticks
    run_for(app, 3)
    assert app.page == "Game menu" and app.game.ticks == ticks


def test_old_puzzles_still_start_after_an_original(tmp_path):
    app = play(tmp_path, "Copy That")
    app.actions()["Arcade mix"]()
    assert app.original is None and app.HINT == app.PUZZLE_HINT
    app.draw()


def test_the_ladder_goes_from_top_left_to_bottom_right(tmp_path):
    app = make_app(tmp_path)
    app.actions()["Practice ladders"]()
    app.game.go_on()
    places = {}
    app.panel.letters = lambda surface, text, center, *more: \
        places.setdefault(text, center)
    app.draw_board(pygame.Surface((1200, 900)))
    start, goal = (places[app.game.puzzle.start], places[app.game.puzzle.goal])
    assert start[0] < goal[0] and start[1] < goal[1]
