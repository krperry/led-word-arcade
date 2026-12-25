"""Keys, words and sounds of the eight original games. See classic.py."""
import string

import pygame

import classic
from classic import (CHALLENGE, COUNT, GUESS, HIDDEN, LEFT, NEXT, OVER,
                     REPEAT, RIGHT, SECRET, SPIN, VOTE, WILD, WORD)
from shell import plural

LETTERS = {getattr(pygame, f"K_{char}"): char
           for char in string.ascii_lowercase}
DIGITS = {getattr(pygame, f"K_{place}{char}"): char
          for char in string.digits for place in ("", "KP")
          if hasattr(pygame, f"K_{place}{char}")}
PLAYER_KEYS = {pygame.K_LEFT: LEFT, pygame.K_a: LEFT,
               pygame.K_RIGHT: RIGHT, pygame.K_l: RIGHT}

PLAYERS, SPEED = "Players in the eight games", "Letters change every"
HOW_ORIGINALS = "How to play the eight games"
HELP = [
    "These are the eight games of the Brain Baffler, a handheld that Mattel "
    "made in 1979. They follow its manual. One player is on the left and one "
    "is on the right. With one player, the computer thinks of the words.",
    "Anagrams: one player types a secret word and presses Enter. The other "
    "presses Enter to get it scrambled, and types it. Each second is 1 point, "
    "F7 is a new scramble for 5, F3 buys a letter for 25, and F8 gives up "
    "for 100. The lowest score wins.",
    "Build-A-Word: letters go by. Press your player key to add the one you "
    "see or hear, for 1 point. Then Space stops the game: the word is "
    "finished, or you challenge the other player to name a word. A word is "
    "worth 10 points for each added letter, a won challenge 30.",
    "Flash Word: find a word in eight letters while one letter changes each "
    "second. Press your player key, type the word and press Enter. Each "
    "letter is a point. A star can be any letter. In Third Degree Flash Word "
    "three letters change.",
    "Copy That: a row of numbers from 1 to 4 grows. Press your player key to "
    "stop it, and the other player must repeat it. Alone, you repeat it "
    "yourself. It is 1 point if it is right, or else 1 for the other side.",
    "Go Hang: guess a secret word letter by letter. The eighth miss loses, "
    "and the point goes to the other side.",
    "Concussion: find four hidden numbers in order. After each guess you "
    "hear how many are in the right place, and how many are right but in the "
    "wrong place. Up and Down Arrow read your guesses. Each guess is 1 "
    "point, and the lowest score wins. In Concussion 1 the computer hides "
    "the numbers, in Concussion 2 the other player does.",
    "Player keys: A or Left Arrow for the left, L or Right Arrow for the "
    "right. Enter goes on. F2 reads the display. F5 tells the score. F6 "
    "spells with Alpha, Bravo, Charlie. If the letters go by too fast, "
    f"choose more seconds under {SPEED}.",
]
ACTIONS = {pygame.K_F3: "buy", pygame.K_F7: "refresh",
           pygame.K_F8: "give_up"}


class Handheld:
    """The part of the app that plays the original games."""
    HINT = ("A / L: player keys   Space: stop   Enter: go on   F2: display   "
            "F5: score   F7: refresh   F1: help")

    def __init__(self, app, name: str) -> None:
        self.app = app
        self.alone = app.chosen[PLAYERS] == "1"
        self.name = name
        self.game = classic.GAMES[name](
            app.words, self.alone, float(app.chosen[SPEED].split()[0]),
            app.rng.randrange(10 ** 9))
        self.look = 0                    # the guess read by Up and Down

    # ---- names -----------------------------------------------------------
    def who(self, side: int) -> str:
        if self.alone:
            return ("You", "The computer")[side]
        return ("Left player", "Right player")[side]

    def score_text(self) -> str:
        left, right = self.game.scores
        if self.alone and self.game.name not in ("Copy That", "Go Hang"):
            return f"{plural(left, 'point')}."
        return f"{self.who(0)}: {left}. {self.who(1)}: {right}."

    # ---- keys ------------------------------------------------------------
    def takes_backspace(self) -> bool:
        g = self.game
        return g.state in g.typing or (g.state == SPIN
                                       and g.name == "Build-A-Word")

    def key(self, key: int) -> None:
        g, app = self.game, self.app
        if key == pygame.K_F2:
            self.hold()
            app.say(self.display_text())
        elif key == pygame.K_F4:
            app.say(app.message)
        elif key == pygame.K_F5:
            app.say(self.score_text())
        elif key == pygame.K_F6:
            self.hold()
            app.say(self.display_text(app.phonetic))
        elif g.state == OVER:
            if key == pygame.K_RETURN:
                app.leave_game()
                return
        elif g.state == VOTE:
            if key in (pygame.K_y, pygame.K_n):
                g.vote(key == pygame.K_y)
        elif key in ACTIONS:
            getattr(g, ACTIONS[key])()
        elif key == pygame.K_BACKSPACE:
            g.clear()
        elif key == pygame.K_RETURN:
            if g.state == GUESS:
                app.say(self.display_text())
            else:
                g.enter()
        elif key == pygame.K_SPACE:
            self.space()
        elif key in (pygame.K_UP, pygame.K_DOWN):
            self.read_guess(-1 if key == pygame.K_UP else 1)
        elif g.state not in g.typing:
            if key in PLAYER_KEYS:
                g.player(PLAYER_KEYS[key])
        elif key in LETTERS or key in DIGITS:
            g.type(LETTERS.get(key) or DIGITS[key])

    def hold(self) -> None:
        if hasattr(self.game, "hold"):
            self.game.hold()

    def space(self) -> None:
        """STOP. While somebody types it reads what is there."""
        g = self.game
        if g.state in (SPIN, CHALLENGE):
            g.stop()
        elif g.state in (SECRET, WORD):
            self.app.say(self.spell(g.typed) + "." if g.typed
                         else "Nothing typed.")
        else:
            self.app.say(self.display_text())

    def read_guess(self, way: int) -> None:
        guesses = getattr(self.game, "guesses", ())
        if not guesses:
            self.app.play("keys", "nothing")
            return
        self.look = max(0, min(len(guesses) - 1, self.look + way))
        self.app.say(f"Guess {self.look + 1} of {len(guesses)}. "
                     f"{self.guides(*guesses[self.look])}")

    # ---- time ------------------------------------------------------------
    def busy(self) -> bool:
        g = self.game
        return (g.state in (CHALLENGE, COUNT)
                or (g.state == SPIN and not getattr(g, "frozen", False))
                or (g.state == GUESS and g.name == "Anagrams"))

    # ---- words -----------------------------------------------------------
    def spell(self, text: str) -> str:
        return self.app.spell(text).replace(WILD, "star").replace(
            "_", "blank")

    def display_text(self, spell=None) -> str:
        """What the lights show, and no more than that."""
        g = self.game
        spell = spell or self.app.spell
        shown = spell(g.display()).replace(WILD, "star").replace("_", "blank")
        if g.state == SECRET:
            return f"{plural(len(g.typed), 'hidden sign')} typed."
        if g.state in (HIDDEN, OVER, VOTE):
            return self.app.message
        if g.name == "Go Hang" and g.state == GUESS:
            word = spell(g.shape()).replace("_", "blank")
            return f"Misses left: {g.left}. {word}."
        if g.low_wins and g.digits and g.state == GUESS:
            if g.typed or not g.guesses:
                return (f"{spell(g.typed)}." if g.typed else
                        "Four numbers are hidden. Type four numbers.")
            return self.guides(*g.guesses[-1])
        if g.name == "Anagrams" and g.state == GUESS and g.bought:
            shown += f". It starts with {spell(g.secret[:g.bought])}"
        if g.state == REPEAT:
            return f"{len(g.typed)} of {plural(len(g.row), 'number')} typed."
        return f"{shown}."

    def guides(self, guess: str, near: int, right: int) -> str:
        return (f"{', '.join(guess)}: {right} in the right place, {near} in "
                "the wrong place.")

    def round_text(self) -> str:
        g = self.game
        if g.name == "Concussion 1" or (g.digits and g.state == GUESS):
            return (f"{'' if self.alone else self.who(g.side) + '. '}The "
                    "computer hid four numbers. Type four numbers.")
        if g.state == HIDDEN:
            return (f"The computer thought of {len(g.secret)} letters. Press "
                    "Enter to go.")
        what = ("four numbers" if g.digits else
                f"a word of up to {g.longest} letters")
        return (f"{self.who(g.side)}, enter {what} in secret, then press "
                "Enter. Your typing is not spoken.")

    def opening(self) -> str:
        """The first words of a game, with the start of its first round."""
        g = self.game
        g.take_events()
        text = {
            "Build-A-Word": "Take letters with your player key. Space stops.",
            "Flash Word": "Find a word, then press your player key.",
            "Third Degree Flash Word": "Find a word, then press your player "
                                       "key.",
            "Copy That": "Remember the numbers. Your player key stops them.",
            }.get(g.name)
        if g.name in ("Flash Word", "Third Degree Flash Word"):
            g.wait += 4.0                # for these words
            return f"{g.name}. {text} {self.display_text()}"
        if text:
            g.wait += 4.0
            return f"{g.name}. {text}"
        alone = ("" if self.alone or g.state != SECRET else
                 " To play alone, choose one player in the Game options.")
        return f"{g.name}. {self.round_text()}{alone}"

    def go_on_text(self) -> str:
        return self.display_text()

    def prompt(self) -> str:
        g = self.game
        return {SECRET: "Type in secret, then Enter", HIDDEN: "Enter: go",
                GUESS: "Type your guess", SPIN: "Player keys: A and L",
                CHALLENGE: "Space: stop", WORD: "Type the word, then Enter",
                VOTE: "Y: it counts   N: it does not", COUNT: "Player keys: "
                "A and L", REPEAT: "Type the numbers",
                NEXT: "Enter: next round", OVER: "Enter: menu"}[g.state]

    def what_to_do(self) -> str:
        g = self.game
        player = ("Press A or Left Arrow" if self.alone else
                  "The left player presses A or Left Arrow, the right player "
                  "L or Right Arrow,")
        spin = ("to add the letter that is there now." if
                g.name == "Build-A-Word" else "when you have found a word.")
        return {
            SECRET: self.round_text() + " Space reads it aloud.",
            HIDDEN: "Press Enter to start guessing.",
            GUESS: {"Anagrams": "Type the word with these letters. F7: new "
                                "scramble. F3: buy a letter. F8: give up.",
                    "Go Hang": "Type a letter that could be in the word."
                    }.get(g.name, "Type four numbers. Up and Down Arrow read "
                                  "your guesses."),
            SPIN: f"{player} {spin}",
            CHALLENGE: "Press Space if the word is finished, or to challenge "
                       "it.",
            WORD: "Type the whole word and press Enter.",
            VOTE: "Press Y if you both accept the word, or N.",
            COUNT: f"{player} to stop the numbers.",
            REPEAT: f"{self.who(g.side)}: type the numbers in order.",
            NEXT: "Press Enter for the next round." + self.more(),
            OVER: "The game is over. Press Enter for the menu."}[g.state]

    def more(self) -> str:
        """What else can be done after a round."""
        g = self.game
        if g.name == "Copy That":
            again = "" if self.alone else (
                " A player key makes the other player repeat it once more.")
            return f" F7 starts the same numbers over.{again}"
        if isinstance(g, classic.FlashWord):
            return " F7 keeps the same letters."
        return ""

    # ---- what happened ---------------------------------------------------
    def show_events(self) -> None:
        for kind, *details in self.game.take_events():
            getattr(self, "on_" + kind.replace(" ", "_"))(*details)

    def finish(self, sound: str, text: str) -> None:
        """A round is over: the tune, then the words."""
        self.app.play("arcade", sound)
        more = "" if self.app.brief else self.more()
        last = max(self.game.scores) >= classic.MOST
        self.app.announce(
            0.8, f"{text} {self.score_text()} Press Enter to go on."
            f"{'' if last else more}", needed=True)

    def on_nothing(self):
        self.app.play("keys", "nothing")

    def on_typed(self, char, hidden):
        app = self.app
        app.play("keys", "key")
        if not hidden and app.is_on("Say each typed letter"):
            app.pending.clear()
            app.speak(char.upper())

    def on_rubbed_out(self, char, hidden):
        self.app.play("keys", "rub")
        if not hidden:
            self.app.speak(f"{char.upper()} gone")

    def on_too_long(self):
        self.app.play("arcade", "wrong")
        self.app.say(f"It can have {self.game.longest} letters at most. "
                     "Enter another word.")

    def on_unlisted_secret(self):
        self.app.play("keys", "nothing")
        self.app.say("That is not in the word list. Press Enter again to "
                     "keep it, or Backspace to change it.")

    def on_round(self):
        self.look = 0
        self.app.say(self.round_text())

    def on_hidden(self):
        g = self.game
        self.app.play("arcade", "start")
        what = "numbers" if g.digits else "letters"
        self.app.say(f"{len(g.secret)} {what} are hidden. "
                     f"{self.who(g.side)}, press Enter to go.")

    # Anagrams
    def on_scramble(self):
        self.app.play("arcade", "start")
        self.app.say(self.display_text())

    def on_tick(self):
        self.app.play("clock", "tick")

    def on_wrong_word(self, word):
        self.app.play("arcade", "wrong")
        self.app.say(f"Not {word}. {self.display_text()}")

    def on_refreshed(self):
        self.app.play("arcade", "back")
        self.app.say(f"5 points. {self.display_text()}")

    def on_bought(self, start):
        self.app.play("arcade", "hint")
        self.app.say(f"25 points. {self.display_text()}")

    def on_right(self, word):
        self.finish("solved", f"Right! {word.upper()}.")

    def on_gave_up(self, word):
        self.finish("missed", "It was " + (
            ", ".join(word) if self.game.digits else word.upper()) + ".")

    # Build-A-Word
    def on_letter(self, char, first):
        app = self.app
        app.play("arcade", "beep")
        app.message = ""
        text = self.spell(char)
        app.speak(f"{self.spell(self.game.fixed)}, {text}" if first
                  and app.chosen[SPEED] != "1 second" else text)

    def on_took(self, side, letters):
        self.app.play("arcade", "step")
        who = "" if self.alone else f"{('Left', 'Right')[side]}: "
        self.app.say(f"{who}{self.spell(letters)}.")

    def on_which_word(self, side, letters):
        self.app.play("arcade", "hint")
        self.app.say(f"Stop! {self.who(side)}, which word starts with "
                     f"{self.spell(letters)}? Type all of it and press Enter.")

    def on_built(self, winner, word, points):
        who = "" if self.alone else f" for the {self.who(winner).lower()}"
        self.finish("solved", f"{word.upper()}. {plural(points, 'point')}"
                    f"{who}.")

    def on_not_built(self, winner, word, points):
        if self.alone:
            self.finish("missed", f"{word} is not in the word list.")
        else:
            self.finish("missed", f"No such word. {points} points for the "
                        f"{self.who(winner).lower()}.")

    def on_vote(self, word):
        self.app.play("arcade", "hint")
        self.app.say(f"{word} is not in the word list. Do you both accept "
                     "it? Press Y for yes or N for no.")

    # Flash Word
    def on_letters(self):
        self.app.play("arcade", "start")
        self.app.say(self.display_text())

    def on_changed(self, places):
        app = self.app
        app.play("arcade", "beep")
        app.message = ""
        app.speak(", ".join(
            (f"{place} " if len(places) == 1 else "") + self.spell(char)
            for place, char in places))

    def on_found_one(self, side):
        self.app.play("arcade", "found")
        who = "" if self.alone else f"{self.who(side)}. "
        self.app.say(f"{who}Type your word and press Enter.")

    def on_found(self, side, word, _):
        who = "" if self.alone else f" for the {self.who(side).lower()}"
        self.finish("solved", f"{word.upper()}. "
                    f"{plural(len(word), 'point')}{who}.")

    def on_not_found(self, side, word, before):
        why = (f"{word} was found before." if before else
               f"{word} does not count." if word else "No word.")
        self.finish("missed", why)

    # Copy That
    def on_number(self, char):
        app = self.app
        app.play("arcade", "item", char)
        app.message = ""
        app.speak(char)

    def on_repeat(self, side, count):
        self.app.play("arcade", "your_turn")
        who = "" if self.alone else f"{self.who(side)}. "
        self.app.say(f"{who}Repeat {plural(count, 'number')}.")

    def on_copied(self, side, row):
        self.finish("solved", f"Right, {plural(len(row), 'number')}.")

    def on_not_copied(self, side, row):
        self.finish("missed", f"No. It was {', '.join(row)}.")

    # Go Hang
    def on_blanks(self):
        self.app.play("arcade", "start")
        self.app.say(self.display_text())

    def on_hit(self, char):
        self.app.play("arcade", "found")
        self.app.say(f"{self.spell(char)}, yes. "
                     f"{self.spell(self.game.shape())}.")

    def on_miss(self, char, left):
        self.app.play("arcade", "wrong")
        self.app.say(f"{self.spell(char)}, no. {left} left.")

    def on_tried_before(self, char):
        self.app.play("arcade", "before")
        self.app.say(f"You tried {self.spell(char)} already.")

    def on_hanged(self, word):
        self.finish("missed", f"Eight misses. It was {word.upper()}.")

    # Concussion
    def on_search(self):
        self.app.play("arcade", "start")
        self.app.say("Type four numbers.")

    def on_guides(self, guess, near, right):
        self.look = len(self.game.guesses) - 1
        self.app.play("arcade", "step")
        self.app.say(self.guides(guess, near, right))

    def on_cracked(self, secret, count):
        self.finish("solved", f"Right! {', '.join(secret)}. Guesses: "
                    f"{count}.")

    def on_game_over(self):
        self.app.play("arcade", "over")
        side = self.game.leader()
        won = ("The game is over." if self.alone else "A tie." if side is None
               else f"{self.who(side)} wins!")
        self.app.announce(1.0, f"{won} {self.score_text()} Press Enter for "
                          "the menu.", needed=True)

    # ---- picture ---------------------------------------------------------
    def view(self) -> tuple:
        g = self.game
        return (g.state, g.side, g.display(), g.typed, tuple(g.scores),
                len(getattr(g, "guesses", ())))
