"""Brain Baffler, for blind and sighted players. Run: uv run main.py"""
import datetime
import string

import pygame

import classic
import handheld
import shell
from game import (ECHO, LADDER, LEVELS, MISSES, MIX, NEXT, OVER, PLAY,
                  READY, SCRAMBLE, TARGET, TELL, Game, Rules)
from handheld import (DIGITS, HOW_ORIGINALS, LETTERS, PLAYERS, SPEED,
                      Handheld)
from picture import Board
from shell import ASSETS, LEARN, ON_OFF, QUIZ, VOLUMES, Shell, plural
from words import Words

PHONETIC = dict(zip(string.ascii_uppercase, (
    "Alpha Bravo Charlie Delta Echo Foxtrot Golf Hotel India Juliett Kilo "
    "Lima Mike November Oscar Papa Quebec Romeo Sierra Tango Uniform Victor "
    "Whiskey X-ray Yankee Zulu").split()))
CONTROL = {pygame.K_r: pygame.K_F2, pygame.K_h: pygame.K_F3,
           pygame.K_m: pygame.K_F4, pygame.K_s: pygame.K_F5,
           pygame.K_p: pygame.K_F6, pygame.K_g: pygame.K_F8,
           pygame.K_n: pygame.K_F7}

HELP = [
    "Besides the eight games there are four kinds of new puzzles. Choose one "
    "in Options, under Kind of game. Type your answer and press Enter. "
    "Nothing hurries you, unless you turn on the timer.",
    "Letter ladder: change one word into another. Each step changes one "
    "letter, and must make a real word. From cat to dog you could go cat, "
    "cot, dot, dog.",
    "Scrambled clue: you hear mixed letters and a clue, such as an animal. "
    "Type the word.",
    "Echo memory: letters light up and sound, one after the other. Type them "
    "in the same order. Each time you are right, one more is added. Three "
    "misses end it.",
    "Target words: make words from seven letters. The first letter, the one "
    "in the box, must be in every word. Each letter counts once.",
    "Backspace takes the last letter away. Space reads what you have typed. "
    "Up and Down Arrow read what you have found so far.",
    "F2 repeats the puzzle. F3 gives a hint, which costs points. F4 says the "
    "last message again. F5 tells the score and the time. F6 spells the "
    "letters as Alpha, Bravo, Charlie. F8 gives up a puzzle and tells the "
    "answer.",
    "Without F keys, hold Control and press R for repeat, H for hint, M for "
    "message, S for score, P for phonetic, or G to give up.",
    "A puzzle is worth more without hints. Two or more solved in a row, with "
    "no hint and no wrong answer, make a combo with a bonus.",
    "Escape stops the game. F1 tells you what to do now.",
]
GUIDE = [
    "In Practice there is no timer. Each choice gives you five puzzles of one "
    "kind, at the easy level.",
    "For ladders, look at which letters of the goal you can put in at once. "
    "F3 gives the next step of a shortest way.",
    "For scrambled words, press F6 to hear the letters clearly. Look for "
    "endings such as E R or I N G.",
    "For the echo, say the row to yourself in groups of three. Each letter "
    "also has a note of its own.",
    "For target words, start with words of three or four letters, then try to "
    "add an S or an E.",
]

HOW_NEW = "How to play the new puzzles"
MIXED = "All four kinds of puzzles, in mixed order."


def spelled(text):
    """Letters one by one, so that speech does not try to say a word."""
    return ", ".join(text.upper())


def phonetic(text):
    return ", ".join(PHONETIC.get(char, char) for char in text.upper())


GAMES = "The eight games"
KIND, ORIGINAL = "Kind of game", "the original"
MORE = "Options of the new puzzles"
DRILLS = "Practice for the new puzzles"


class App(Shell):
    NAME = "Brain Baffler"
    VERSION = "1.2.0"                    # keep the same as pyproject.toml
    CHANNELS = {
        "keys": "Typing volume", "echo": "Echo volume",
        "clock": "Clock volume", "arcade": "Answer volume",
        "bonus": "Answer volume"}
    VOLUME_LINES = ("Typing volume", "Echo volume", "Clock volume",
                    "Answer volume")
    KINDS = {ORIGINAL: "", "new, arcade mix": "Arcade mix",
             "new, word ladder": LADDER, "new, scrambled clues": SCRAMBLE,
             "new, echo": ECHO, "new, target words": TARGET,
             "new, daily mix": "Daily mix"}
    OPTIONS = {
        KIND: (tuple(KINDS), ORIGINAL),
        "Level": (tuple(LEVELS), "standard"),
        "Players": (("1", "2", "3", "4"), "1"),
        "Timer": (("off", "3 minutes", "5 minutes", "10 minutes"), "off"),
        "Echo uses": (("letters", "digits"), "letters"),
        PLAYERS: (("2", "1"), "2"),
        SPEED: (("1 second", "2 seconds", "3 seconds", "5 seconds"),
                "1 second"),
        "Say each typed letter": (ON_OFF, "on"),
        "Spell with": (("letters", "alpha, bravo, charlie"), "letters"),
        "Typing volume": (VOLUMES, "60"),
        "Echo volume": (VOLUMES, "80"),
        "Clock volume": (VOLUMES, "60"),
        "Answer volume": (VOLUMES, "80")}
    PAGES = {
        "Main menu": ["Play", "Options", "High scores", "Settings", "Help"],
        GAMES: [*classic.GAMES],
        "Options": [KIND, PLAYERS, SPEED, MORE, DRILLS],
        MORE: ["Level", "Players", "Timer", "Echo uses"],
        DRILLS: ["Practice ladders", "Practice scrambled clues",
                 "Practice the echo", "Practice target words",
                 "Practice guide"],
        "Settings": ["Say each typed letter", "Spell with"],
        "Help": [LEARN, QUIZ, HOW_ORIGINALS, HOW_NEW, "Full help page",
                 "About"],
        "Game menu": ["Go on with the game", "Start this round again",
                      "Settings", "Help", "Leave the game"]}
    TEXTS = {
        HOW_ORIGINALS: handheld.HELP,
        HOW_NEW: HELP, "Practice guide": GUIDE,
        "About": [f"{NAME}, version {VERSION}. The eight games of Mattel's "
                  "Brain Baffler of 1979, made again from its manual, and "
                  "new word and memory puzzles. It is fan-made and is not "
                  "connected with Mattel. The source code is at "
                  "github.com/krperry/led-word-arcade.",
                  "The words that count come from the ENABLE word list, "
                  "which is in the public domain. The clues and puzzles were "
                  "made for this game."]}
    RECORDS = {
        "mix easy": "Arcade mix, easy: {} points",
        "mix standard": "Arcade mix, standard: {} points",
        "mix hard": "Arcade mix, hard: {} points",
        "echo": "Longest echo: {}"}
    HINT = ("Type, then Enter   F2: puzzle   F3: hint   F5: score   "
            "F6: spell   F8: give up   F1: help")
    PUZZLE_HINT = HINT
    game: Game | classic.Classic | None
    original: Handheld | None = None     # set while one of those is played

    def __init__(self, **more):
        self.result = ""                 # joined to the next message
        self.record = ""
        self.look = 0                    # the word read by Up and Down
        self.restart = (Rules(), "", "")
        # The game was called LED Word Arcade before. Its settings, scores and
        # own words stay where they were.
        self.FOLDER = self.FOLDER or shell.DATA / "LED Word Arcade"
        self.words = Words(ASSETS / "words", self.FOLDER / "words.txt")
        super().__init__(panel=Board, **more)

    # ---- starting --------------------------------------------------------
    def actions(self):
        c = self.chosen

        def rules(*kinds, mixed=False):
            minutes = c["Timer"].split()[0]
            return Rules(kinds, c["Level"], int(c["Players"]),
                         0 if minutes == "off" else int(minutes),
                         c["Echo uses"] == "digits", mixed)

        def practice(kind, words):
            count = {ECHO: 1, TARGET: 1}.get(kind, 5)
            return lambda: self.start(Rules(
                (kind,) * count, "easy", digits=c["Echo uses"] == "digits"),
                f"{words} ")
        mix = rules(*MIX, mixed=True)
        alone = mix.players == 1 and not mix.minutes
        today = datetime.date.today()
        return {
            "Play": self.play_chosen,
            "Arcade mix": lambda: self.start(
                mix, f"Arcade mix. {MIXED} ",
                f"mix {mix.level}" if alone else ""),
            LADDER: lambda: self.start(rules(*[LADDER] * 3)),
            SCRAMBLE: lambda: self.start(rules(*[SCRAMBLE] * 6)),
            ECHO: lambda: self.start(rules(ECHO), record="echo"),
            TARGET: lambda: self.start(rules(TARGET)),
            "Daily mix": lambda: self.start(
                mix, f"Daily mix for {today:%B} {today.day}. {MIXED} ",
                seed=today.toordinal()),
            "Practice ladders": practice(LADDER, "Practice."),
            "Practice scrambled clues": practice(SCRAMBLE, "Practice."),
            "Practice the echo": practice(ECHO, "Practice."),
            "Practice target words": practice(TARGET, "Practice."),
            "Start this round again": self.start_again,
            **{name: lambda name=name: self.start_original(name)
               for name in classic.GAMES}}

    def play_chosen(self):
        """One of the eight games, unless another kind is chosen."""
        kind = self.chosen[KIND]
        if kind == ORIGINAL:
            self.open_page(GAMES)
        else:
            self.actions()[self.KINDS[kind]]()

    def start_original(self, name):
        """One of the eight games of 1979."""
        self.original = Handheld(self, name)
        self.game, self.HINT = self.original.game, Handheld.HINT
        self.begin(self.original.opening())

    def start_again(self):
        if self.original:
            self.start_original(self.original.name)
        else:
            self.start(*self.restart)

    def phonetic(self, text):
        return phonetic(text)

    def start(self, rules, words="", record="", seed=None):
        self.original, self.HINT = None, self.PUZZLE_HINT
        self.restart = (rules, words, record, seed)
        self.record, self.result, self.look = record, "", 0
        self.game = Game(self.words, rules, self.rng.randrange(10 ** 9)
                         if seed is None else seed)
        self.begin(words + self.ready_text())

    def try_out(self):
        self.start(Rules((ECHO,), minutes=3), seed=1)
        self.game.go_on()

    # ---- keys ------------------------------------------------------------
    def key(self, key):
        """Backspace takes a letter away here, but only while you type."""
        if (key == pygame.K_BACKSPACE and self.page == "game"
                and self.deaf <= 0 and self.count_in <= 0
                and (self.original.takes_backspace() if self.original
                     else self.game.state == PLAY)):
            self.tip = ""
            if self.original:
                self.original.key(key)
            else:
                self.game.rub_out()
            self.show_events()
            return
        super().key(key)

    def game_key(self, key):
        g = self.game
        if pygame.key.get_mods() & pygame.KMOD_CTRL:
            key = CONTROL.get(key, 0)
        if self.original:
            self.original.key(key)
            self.show_events()
            return
        ask = {pygame.K_F2: self.puzzle_text, pygame.K_F4: None,
               pygame.K_F5: self.score_text, pygame.K_F6: self.phonetic_text}
        if key in ask:
            if g.state == TELL:
                return                   # nothing may cover the echo
            self.say(ask[key]() if ask[key] else self.message)
        elif key == pygame.K_F3:
            g.hint()
        elif key == pygame.K_F8:
            g.give_up()
        elif key in (pygame.K_UP, pygame.K_DOWN):
            self.read_found(-1 if key == pygame.K_UP else 1)
        elif key in (pygame.K_RETURN, pygame.K_SPACE) and g.state in (
                READY, NEXT):
            self.be_quiet()
            g.go_on()
        elif key == pygame.K_RETURN and g.state == OVER:
            self.leave_game()
            return
        elif key == pygame.K_RETURN and g.state == PLAY:
            if g.typed:
                g.enter()
            else:
                self.say(self.puzzle_text())
        elif key == pygame.K_SPACE and g.state == PLAY:
            self.say(self.typed_text())
        elif key in LETTERS or key in DIGITS:
            g.type(LETTERS.get(key) or DIGITS[key])
        self.show_events()

    def read_found(self, way):
        """Go through the words so far. The newest one is the last."""
        found = self.game.puzzle.history
        if self.game.state in (READY, TELL) or not found \
                or self.game.turn.kind == ECHO:
            self.play("keys", "nothing")
            return
        self.look = max(0, min(len(found) - 1, self.look + way))
        word = found[self.look]
        self.say(f"{word}. {self.look + 1} of {len(found)}.")

    # ---- time ------------------------------------------------------------
    def busy(self):
        g = self.game
        if g is not None and self.original:
            return self.original.busy()
        return g is not None and (g.state == TELL or (
            g.state == PLAY and g.rules.minutes > 0))

    def go_on(self):
        """Typing goes on at once. Only the echo needs a count-in."""
        super().go_on()
        if isinstance(self.game, classic.FlashWord) and self.count_in > 0:
            self.count_in = 0.0          # the letters wait while they are read
            self.stop_sounds()
            self.game.hold()
            self.say(f"Go on. {self.go_on_text()}")
        if self.game.state == PLAY and self.count_in > 0:
            self.count_in = 0.0
            self.stop_sounds()
            self.say(f"Go on. {self.go_on_text()}")

    def advance(self, seconds):
        self.game.update(seconds)
        self.show_events()

    # ---- what happened ---------------------------------------------------
    def show_events(self):
        if self.original:
            if self.game:
                self.original.show_events()
            return
        for kind, *details in self.game.take_events() if self.game else ():
            getattr(self, "on_" + kind.replace(" ", "_"))(*details)

    def on_ready(self):
        self.look = 0
        self.say(self.ready_text())

    def on_puzzle(self):
        self.play("arcade", "start")
        self.look = 0
        self.say_later(0.3, self.puzzle_text())
        self.message = self.puzzle_text()

    def on_typed(self, char):
        self.play("keys", "key")
        if self.is_on("Say each typed letter"):
            self.pending.clear()
            self.speak(char.upper())

    def on_rubbed_out(self, char):
        self.play("keys", "rub")
        self.pending.clear()
        self.speak(f"{char.upper()} gone")

    def on_no_letter(self):
        self.play("keys", "nothing")

    def on_item(self, char):
        self.play("echo", "item", char)
        self.message = ""
        self.speak(char)

    def on_your_echo(self, count):
        self.play("echo", "your_turn")
        self.message = f"Type the {count}, then press Enter."

    def on_told(self, what, text, points):
        g, word = self.game, text.lower()
        puzzle = g.puzzle
        self.look = max(0, len(puzzle.history) - 1)
        sound = {"step": "step", "back": "back", "found": "found",
                 "echo right": "found", "same word": "before",
                 "found before": "before"}.get(what)
        if what != "solved":
            self.play("arcade", sound or "wrong")
        if puzzle.kind == ECHO and not puzzle.done:
            # The next row starts at once, so these words are only shown.
            self.message = (f"Right. {plural(points, 'point')}."
                            if points else f"Not right. Miss "
                            f"{puzzle.misses} of {MISSES}.")
            return
        size = {LADDER: len(puzzle.history[0]) if puzzle.history else 0,
                TARGET: getattr(puzzle, "shortest", 0)}.get(puzzle.kind, 0)
        words = {
            "step": f"{word}. The goal is {getattr(puzzle, 'goal', '')}.",
            "back": f"Back to {word}.",
            "same word": f"You are at {word} already.",
            "wrong length": f"It must have {plural(size, 'letter')}.",
            "not one letter": f"{word} is not one letter away from "
                              f"{puzzle.history[-1] if puzzle.history else ''}"
                              ".",
            "not a word": f"{word} is not in the word list.",
            "wrong letters": f"{word} does not fit the letters.",
            "too short": f"Words need {size} letters or more.",
            "no middle": "The letter "
                         f"{getattr(puzzle, 'middle', '').upper()} must be "
                         "in it.",
            "found before": f"You have {word} already.",
            "found": f"{word}, {plural(points, 'point')}. "
                     f"{len(puzzle.history)} of "
                     f"{getattr(puzzle, 'goal', '')}."}
        if what == "solved":
            self.result = f"{word.upper()}! " if puzzle.kind != ECHO else ""
            self.result += f"Solved. {plural(points, 'point')}. "
        elif what == "echo over":
            self.result = (f"Miss {MISSES} of {MISSES}. The longest was "
                           f"{puzzle.longest}. ")
        else:
            self.say(words[what])

    def on_no_hint(self):
        self.play("keys", "nothing")
        self.say("There is no more help for this one.")

    def on_hint(self, text):
        self.play("arcade", "hint")
        puzzle = self.game.puzzle
        if puzzle.kind == ECHO:
            self.message = "Once more."
        elif puzzle.kind == LADDER:
            self.say(f"Hint: {text}.")
        elif puzzle.kind == SCRAMBLE:
            self.say(f"Hint: it starts with {self.spell(text)}.")
        else:
            self.say(f"Hint: {len(text)} letters, starting with "
                     f"{self.spell(text.strip('.'))}.")

    def on_time(self, left):
        self.play("clock", "time_left")
        if left >= 10:
            self.message = f"{left} seconds left."

    def on_time_up(self):
        self.play("clock", "time_up")
        self.result = "Your time is up. "

    def on_puzzle_over(self, solved, bonus):
        g, puzzle = self.game, self.game.puzzle
        self.play("arcade", "solved" if solved else "missed")
        if bonus:
            self.play("bonus", "combo", min(5, g.player.combo))
            self.result += (f"{g.player.combo} in a row: {bonus} more "
                            "points. ")
        if puzzle.kind == ECHO:
            self.keep_echo(puzzle)
        if not solved:
            self.result += self.answer_text() + " "
        elif puzzle.kind == TARGET and not self.brief:
            more = puzzle.answer()
            if more:
                self.result += f"You could also have: {', '.join(more)}. "
        score = f"Score {g.player.score}. "
        self.announce(0.7, f"{self.result}{score}Press Enter to go on.",
                      needed=True)
        self.result = ""

    def keep_echo(self, puzzle):
        if len(self.game.players) == 1 and puzzle.longest \
                and not puzzle.hints:
            self.result += self.keep_record("echo", puzzle.longest).strip()
            self.result = self.result.rstrip() + " "

    def on_game_over(self):
        self.play("arcade", "over")
        g, extra = self.game, ""
        if len(g.players) > 1:
            best = [str(i + 1) for i in g.leaders()]
            text = (f"Player {best[0]} wins!" if len(best) == 1 else
                    f"A tie between players {' and '.join(best)}.")
            text += " " + " ".join(f"Player {i + 1}: {p.score}."
                                   for i, p in enumerate(g.players))
        else:
            text = f"{plural(g.player.score, 'point')}, " \
                   f"{g.player.solved} of {len(g.turns)} solved."
            if self.record.startswith("mix"):
                extra = self.keep_record(self.record, g.player.score)
        self.announce(1.0, f"The round is over. {text}{extra} Press Enter "
                      "for the menu.", needed=True)

    # ---- words -----------------------------------------------------------
    def spell(self, text):
        if self.chosen["Spell with"] == "letters":
            return spelled(text)
        return phonetic(text)

    def who(self):
        g = self.game
        return (f"Player {g.turn.player + 1}. " if len(g.players) > 1
                else "")

    def ready_text(self):
        g = self.game
        what = {
            LADDER: "Change one word into another, one letter at a time.",
            SCRAMBLE: "Put the letters in order.",
            ECHO: "Repeat the {}, one more each time.".format(
                "digits" if g.rules.digits else "letters"),
            TARGET: f"Find {getattr(g.puzzle, 'goal', 0)} words in seven "
                    "letters."}[g.turn.kind]
        many = (f"Puzzle {g.number + 1} of {len(g.turns)}. "
                if len(g.turns) > 1 else "")
        text = "" if self.brief else f" {what}"
        return f"{self.who()}{many}{g.turn.kind}.{text} Press Enter to start."

    def puzzle_text(self):
        """The whole puzzle as it stands, without its answer."""
        g, puzzle = self.game, self.game.puzzle
        if g.state == READY:
            return self.ready_text()
        if g.state in (NEXT, OVER):
            return self.message
        if puzzle.kind == LADDER:
            now = (f" You are at {puzzle.now}, {self.spell(puzzle.now)}."
                   if len(puzzle.history) > 1 else "")
            return (f"From {puzzle.start}, {self.spell(puzzle.start)}, to "
                    f"{puzzle.goal}, {self.spell(puzzle.goal)}.{now} The "
                    f"shortest way has {puzzle.best} steps.")
        if puzzle.kind == SCRAMBLE:
            start = self.spell(puzzle.word[:puzzle.shown])
            shown = f" It starts with {start}." if start else ""
            return (f"{puzzle.clue}, {len(puzzle.word)} letters: "
                    f"{self.spell(puzzle.letters)}.{shown}")
        if puzzle.kind == ECHO:
            return (f"Type the {len(puzzle.items)} "
                    f"{'digits' if g.rules.digits else 'letters'} in order. "
                    f"{puzzle.misses} of {MISSES} misses. F3 plays them "
                    "again.")
        return (f"{self.spell(puzzle.letters)}. "
                f"{self.spell(puzzle.middle)} must be in every word. "
                f"{len(puzzle.history)} of {puzzle.goal} words found, "
                f"{puzzle.shortest} letters or more.")

    def phonetic_text(self):
        """The letters of the puzzle that can be seen."""
        g, puzzle = self.game, self.game.puzzle
        if g.state != PLAY:
            return self.message
        if puzzle.kind == LADDER:
            return (f"{puzzle.now}: {phonetic(puzzle.now)}. "
                    f"{puzzle.goal}: {phonetic(puzzle.goal)}.")
        if puzzle.kind == ECHO:
            return self.puzzle_text()    # it is hidden from everyone
        return phonetic(puzzle.letters) + "."

    def typed_text(self):
        typed = self.game.typed
        return f"{self.spell(typed)}." if typed else "Nothing typed."

    def answer_text(self):
        puzzle = self.game.puzzle
        words = puzzle.answer()
        if puzzle.kind == LADDER:
            return f"One way: {', '.join(words)}."
        if puzzle.kind == SCRAMBLE:
            return f"It was {words[0]}."
        if puzzle.kind == ECHO:
            return f"The last row was {self.spell(words[0])}."
        return f"You could also have: {', '.join(words)}." if words else ""

    def time_text(self):
        g = self.game
        if not g.rules.minutes:
            return ""
        left = int(g.player.clock + 0.99)
        return (f" {plural(left // 60, 'minute')} "
                f"{plural(left % 60, 'second')} left.")

    def score_text(self):
        g = self.game
        if len(g.players) > 1:
            text = " ".join(f"Player {i + 1}: {p.score}."
                            for i, p in enumerate(g.players))
        else:
            text = f"{plural(g.player.score, 'point')}."
        combo = (f" {g.player.combo} in a row." if g.player.combo > 1
                 else "")
        return (f"{self.who()}{text} Puzzle {g.number + 1} of "
                f"{len(g.turns)}.{combo}{self.time_text()}")

    def go_on_text(self):
        g = self.game
        if self.original:
            return self.original.go_on_text()
        return self.puzzle_text() if g.state == PLAY else self.what_to_do()

    def score_line(self):
        g = self.game
        if self.original:
            return self.original.score_text()
        return f"{self.who()}Puzzle {g.number + 1} of {len(g.turns)}" + (
            f"   {g.player.combo} in a row" if g.player.combo > 1 else "")

    def prompt(self):
        if self.original:
            return self.original.prompt()
        return {READY: "Enter: start", PLAY: "Type, then press Enter",
                TELL: "Listen and look", NEXT: "Enter: go on",
                OVER: "Enter: menu"}[self.game.state]

    def what_to_do(self):
        g = self.game
        if self.original:
            return self.original.what_to_do()
        if g.state == PLAY:
            return {
                LADDER: "Type a word that differs in one letter, and press "
                        "Enter. F2 repeats the puzzle.",
                SCRAMBLE: "Type the word, and press Enter. F2 repeats the "
                          "letters.",
                ECHO: "Type the row that you heard, and press Enter. F3 "
                      "plays it again.",
                TARGET: "Type a word with these letters, and press Enter. "
                        "F2 repeats them."}[g.turn.kind] + (
                            " F8 gives up.")
        return {READY: "Press Enter to start the puzzle.",
                TELL: "Listen to the row. Then type it.",
                NEXT: "Press Enter to go on.",
                OVER: "The round is over. Press Enter for the menu."}[g.state]

    # ---- the sound lessons -----------------------------------------------
    def learn_items(self):
        """Every sound: its name, channel, maker, details and side."""
        items = [(f"The echo: {char}", "echo", "item", (char,), 0)
                 for char in "BFHIKOQRX"]
        return items + [
            ("Your turn to repeat the echo", "echo", "your_turn", (), 0),
            ("A letter or number changes", "arcade", "beep", (), 0),
            ("The clock ticks: one more point", "clock", "tick", (), 0),
            ("A letter is typed", "keys", "key", (), 0),
            ("A letter is taken away", "keys", "rub", (), 0),
            ("Nothing happens with that key", "keys", "nothing", (), 0),
            ("A puzzle starts", "arcade", "start", (), 0),
            ("A step on the ladder", "arcade", "step", (), 0),
            ("Back down the ladder", "arcade", "back", (), 0),
            ("Right, and there is more to do", "arcade", "found", (), 0),
            ("You had that word before", "arcade", "before", (), 0),
            ("Not right", "arcade", "wrong", (), 0),
            ("A hint", "arcade", "hint", (), 0),
            ("The puzzle is solved", "arcade", "solved", (), 0),
            ("Three in a row", "bonus", "combo", (3,), 0),
            ("The puzzle ends without an answer", "arcade", "missed", (), 0),
            ("The time runs out soon", "clock", "time_left", (), 0),
            ("Your time is up", "clock", "time_up", (), 0),
            ("The round is over", "arcade", "over", (), 0)]

    # ---- picture ---------------------------------------------------------
    def board_view(self):
        g = self.game
        if self.original:
            return self.original.view()
        return (g.state, g.number, g.typed, g.shown, g.item,
                tuple(g.puzzle.history), g.puzzle.hints, g.puzzle.wrong,
                tuple(p.score for p in g.players), int(g.player.clock + 0.99))

    def draw_board(self, surface):
        if self.original:
            self.panel.original(surface, self.game, self.original.alone)
        else:
            self.panel.draw(surface, self.game)


if __name__ == "__main__":
    shell.main(App)
