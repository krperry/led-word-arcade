"""Keys, sounds and words of Brain Baffler."""
import pygame
import pytest
from helpers import heard, make_app, run_for

import main
from game import (ECHO, LADDER, NEXT, OVER, PLAY, READY, SCRAMBLE, TARGET,
                  TELL, Rules)


@pytest.fixture
def app(tmp_path):
    app = make_app(tmp_path)
    app.welcoming = False
    return app


def press(app, *keys):
    for key in keys:
        app.key(key)
        app.key_up(key)


def write(app, text, enter=True):
    press(app, *(getattr(pygame, f"K_{char}") for char in text.lower()))
    if enter:
        press(app, pygame.K_RETURN)


def begin(app, *kinds, seed=1, **more):
    app.start(Rules(kinds, **more), seed=seed)
    press(app, pygame.K_RETURN)
    while app.game.state == TELL:
        app.update(0.01)
    run_for(app, 0.5)


def solve(app):
    puzzle = app.game.puzzle
    if puzzle.kind == LADDER:
        for word in puzzle.answer()[1:]:
            write(app, word)
    elif puzzle.kind == SCRAMBLE:
        write(app, puzzle.word)
    elif puzzle.kind == TARGET:
        for word in puzzle.left()[:puzzle.goal]:
            write(app, word)
    else:
        press(app, pygame.K_F8)


def test_nothing_starts_before_enter(app):
    app.start(Rules((SCRAMBLE,)), seed=1)
    write(app, "abc", enter=False)
    assert app.game.state == READY and app.game.typed == ""
    assert app.spoken[-1].endswith("Press Enter to start.")


def test_typing_is_spoken_and_heard(app):
    begin(app, SCRAMBLE)
    write(app, "ab", enter=False)
    assert app.spoken[-2:] == ["A", "B"]
    assert len(heard(app, "key")) == 2
    press(app, pygame.K_BACKSPACE)
    assert app.spoken[-1] == "B gone" and app.game.typed == "a"
    press(app, pygame.K_SPACE)
    assert app.spoken[-1] == "A."


def test_letters_can_be_silent(app):
    app.chosen["Say each typed letter"] = "off"
    begin(app, SCRAMBLE)
    count = len(app.spoken)
    write(app, "ab", enter=False)
    assert len(app.spoken) == count and app.game.typed == "ab"


def test_letters_are_never_commands_while_typing(app):
    begin(app, SCRAMBLE)
    write(app, "shrgm", enter=False)
    assert app.game.typed == "shrgm" and app.game.puzzle.hints == 0


def test_control_keys_do_not_type(app, monkeypatch):
    begin(app, SCRAMBLE)
    monkeypatch.setattr(pygame.key, "get_mods", lambda: pygame.KMOD_LCTRL)
    press(app, pygame.K_s)
    assert app.spoken[-1] == "0 points. Puzzle 1 of 1."
    press(app, pygame.K_r)
    assert app.spoken[-1] == app.puzzle_text()
    press(app, pygame.K_p)
    assert app.spoken[-1] == app.phonetic_text()
    press(app, pygame.K_z)
    assert app.game.typed == ""
    press(app, pygame.K_h)
    assert app.game.puzzle.hints == 1


def test_the_question_keys_change_nothing(app):
    for kind in (LADDER, SCRAMBLE, TARGET):
        begin(app, kind)
        write(app, "ab", enter=False)
        before = app.board_view()
        press(app, pygame.K_F2, pygame.K_F4, pygame.K_F5, pygame.K_F6,
              pygame.K_UP, pygame.K_DOWN, pygame.K_SPACE, pygame.K_F1)
        app.page = "game"
        assert app.board_view() == before


def test_a_ladder(app):
    begin(app, LADDER)
    puzzle = app.game.puzzle
    way = puzzle.answer()
    assert app.message.startswith(f"From {way[0]}, ")
    write(app, way[1])
    assert app.spoken[-1] == f"{way[1]}. The goal is {way[-1]}."
    write(app, "qqqqq")
    assert app.spoken[-1] == "It must have 4 letters."
    press(app, pygame.K_UP)
    assert app.spoken[-1] == f"{way[0]}. 1 of 2."
    press(app, pygame.K_DOWN)
    assert app.spoken[-1] == f"{way[1]}. 2 of 2."
    for word in way[2:]:
        write(app, word)
    run_for(app, 1)
    assert app.spoken[-1].startswith(f"{way[-1].upper()}! Solved. ")
    assert app.spoken[-1].endswith("Press Enter to go on.")


def test_the_words_never_give_the_answer(app):
    for seed in range(25):
        begin(app, SCRAMBLE, seed=seed)
        word = app.game.puzzle.word
        press(app, pygame.K_F2, pygame.K_F6, pygame.K_F5, pygame.K_F1)
        app.page = "game"
        words = " ".join(app.spoken).lower()
        assert word not in words, word
        press(app, pygame.K_F8)
        run_for(app, 1)
        assert f"It was {word}." in app.spoken[-1]
        app.spoken.clear()


def test_the_echo_is_spoken_shown_and_sounded(app):
    app.start(Rules((ECHO,)), seed=2)
    press(app, pygame.K_RETURN)
    items, seen = app.game.puzzle.items, []
    count = len(app.spoken)
    while app.game.state == TELL:
        press(app, pygame.K_F2, pygame.K_SPACE)
        app.update(0.01)
        if app.game.shown and (not seen or seen[-1] != app.game.shown):
            seen.append(app.game.shown)
    assert "".join(seen) == items
    assert "".join(app.spoken[count:]) == items
    assert [s[2] for s in heard(app, "item")] == list(items)
    press(app, pygame.K_F6)              # the row is hidden from everyone
    assert items not in app.spoken[-1].replace(", ", "")
    write(app, items)
    assert app.message.startswith("Right. 4 points.")


def test_an_echo_record_needs_no_hints(app):
    begin(app, ECHO)
    write(app, app.game.puzzle.items)
    while app.game.state == TELL:
        app.update(0.01)
    press(app, pygame.K_F8)
    run_for(app, 1)
    assert app.records["echo"] == 4
    begin(app, ECHO)
    for _ in range(3):
        press(app, pygame.K_F3)
        while app.game.state == TELL:
            app.update(0.01)
        write(app, app.game.puzzle.items)
        while app.game.state == TELL:
            app.update(0.01)
    press(app, pygame.K_F8)
    assert app.records["echo"] == 4


def test_phonetic(app):
    app.chosen["Spell with"] = "alpha, bravo, charlie"
    begin(app, TARGET)
    assert main.PHONETIC[app.game.puzzle.middle.upper()] in app.puzzle_text()
    assert len(main.PHONETIC) == 26 and main.PHONETIC["Z"] == "Zulu"


def test_a_whole_mix_by_keyboard(app):
    app.page = "Main menu"
    app.start(Rules(level="easy"), "", "mix easy", 5)
    while app.game.state != OVER:
        press(app, pygame.K_RETURN)
        while app.game.state == TELL:
            app.update(0.01)
        solve(app)
        assert app.game.state == NEXT
        run_for(app, 1)
        press(app, pygame.K_RETURN)
    run_for(app, 1.5)
    assert "The round is over." in app.spoken[-1]
    assert app.records["mix easy"] == app.game.player.score > 50
    press(app, pygame.K_RETURN)
    assert app.page == "Main menu"


def test_the_mix_is_heard_to_be_a_mix(app):
    firsts = set()
    for _ in range(25):
        app.actions()["Arcade mix"]()
        assert app.spoken[-1].startswith(
            "Arcade mix. All four kinds of puzzles, in mixed order. Puzzle "
            "1 of 6. ")
        kinds = [turn.kind for turn in app.game.turns]
        assert sorted(kinds) == sorted(main.MIX) and kinds[0] != LADDER
        firsts.add(kinds[0])
    assert firsts == {SCRAMBLE, ECHO, TARGET}


def test_players_take_turns(app):
    begin(app, SCRAMBLE, players=2)
    solve(app)
    run_for(app, 1)
    press(app, pygame.K_RETURN)
    assert app.spoken[-1].startswith("Player 2. ")
    press(app, pygame.K_RETURN, pygame.K_F8, pygame.K_RETURN)
    run_for(app, 1.5)
    assert "Player 1 wins!" in app.spoken[-1]


def test_the_clock_stops_in_the_menu(app):
    begin(app, SCRAMBLE, minutes=3)
    write(app, "a", enter=False)
    run_for(app, 2)
    press(app, pygame.K_ESCAPE)
    assert app.page == "Game menu"
    left = app.game.player.clock
    run_for(app, 5)
    assert app.game.player.clock == left
    press(app, pygame.K_ESCAPE)
    assert app.page == "game" and app.game.typed == "a"
    assert app.spoken[-1] == f"Go on. {app.puzzle_text()}"
    write(app, "b", enter=False)         # no wait: no letter gets lost
    assert app.game.typed == "ab"
    press(app, pygame.K_F5)
    assert "2 minutes 58 seconds left." in app.spoken[-1]


def test_time_calls_are_heard(app):
    begin(app, SCRAMBLE, minutes=3)
    write(app, "a", enter=False)
    app.game.player.clock = 10.5
    run_for(app, 12)
    assert len(heard(app, "time_left")) == 6
    assert heard(app, "time_up")
    assert "Your time is up." in app.spoken[-1]


def test_the_daily_mix_is_the_same_for_all(app):
    app.actions()["Daily mix"]()
    first = [t.puzzle.answer() for t in app.game.turns]
    app.actions()["Daily mix"]()
    assert [t.puzzle.answer() for t in app.game.turns] == first
    assert app.record == ""


def test_every_menu_game_starts_and_draws(app):
    surface = pygame.Surface((1200, 900))
    for name in ("Arcade mix", LADDER, SCRAMBLE, ECHO, TARGET,
                 "Practice ladders", "Practice scrambled clues",
                 "Practice the echo", "Practice target words"):
        app.actions()[name]()
        app.draw_board(surface)
        press(app, pygame.K_RETURN)
        app.draw_board(surface)
        press(app, pygame.K_F8)
        app.draw_board(surface)
        assert app.game.state == NEXT, name


def test_own_words_are_read(tmp_path):
    (tmp_path / "words.txt").write_text("blorple\n", encoding="utf-8")
    app = make_app(tmp_path)
    assert "blorple" in app.words.accepted


def test_a_finished_puzzle_takes_no_letters(app):
    begin(app, SCRAMBLE)
    solve(app)
    assert app.game.state == NEXT
    write(app, "abc", enter=False)
    assert app.game.typed == "" and app.game.state != PLAY


def test_play_leads_to_the_original_unless_a_new_kind_is_chosen(app):
    assert app.chosen[main.KIND] == main.ORIGINAL
    app.actions()["Play"]()
    assert app.page == main.GAMES and not app.game
    for kind in list(main.App.KINDS)[1:]:
        app.chosen[main.KIND] = kind
        app.actions()["Play"]()
        assert app.page == "game" and not app.original, kind
        app.draw()
        app.leave_game()
