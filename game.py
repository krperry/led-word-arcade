"""Rules of LED Word Arcade. No sound, picture or keys here.

A round is a list of puzzles. Each puzzle takes guesses and says what they
are worth. There are four kinds: ladder, scramble, echo and target.
"""
import random
from dataclasses import dataclass, field

from engine import TICK, Engine, ran_out
from words import Words, fits, one_apart, tidy

READY = "ready"              # before a puzzle; no hurry and no clock
TELL = "tell"                # the echo is shown; nothing can be typed
PLAY = "play"
NEXT = "next"                # after a puzzle; no hurry and no clock
OVER = "over"

LADDER, SCRAMBLE = "Letter ladder", "Scrambled clue"
ECHO, TARGET = "Echo memory", "Target words"
KINDS = (LADDER, SCRAMBLE, ECHO, TARGET)
MIX = (LADDER, SCRAMBLE, SCRAMBLE, SCRAMBLE, ECHO, TARGET)

ECHO_LETTERS = "BFHIKOQRX"               # they sound unlike each other
ECHO_DIGITS = "123456789"
ECHO_MOST = 15
MISSES = 3                               # in one echo
QUIET = 15.0                             # the clock waits so long at most
TIME_CALLS = (60, 30, 10, 5, 4, 3, 2, 1)


@dataclass(frozen=True)
class Level:
    ladder: tuple[int, int, int]         # letters, fewest and most steps
    scramble: tuple[int, int]            # fewest and most letters
    echo: tuple[int, float]              # items at the start, seconds each
    target: tuple[int, int]              # words to find, shortest length


LEVELS = {
    "easy": Level((3, 2, 3), (4, 5), (3, 1.1), (5, 3)),
    "standard": Level((4, 3, 4), (5, 7), (4, 0.9), (8, 3)),
    "hard": Level((4, 5, 7), (6, 8), (5, 0.7), (10, 4))}


@dataclass(frozen=True)
class Rules:
    kinds: tuple[str, ...] = MIX
    level: str = "standard"
    players: int = 1
    minutes: int = 0                     # for each player; 0: no clock
    digits: bool = False                 # the echo uses digits
    mixed: bool = False                  # the kinds come in any order


@dataclass
class Player:
    score: int = 0
    combo: int = 0                       # puzzles in a row without a slip
    solved: int = 0
    hints: int = 0
    wrong: int = 0
    longest_echo: int = 0
    clock: float = 0.0
    out: bool = False                    # out of time


class Puzzle:
    """What all kinds share. guess() and hint() return (what, points)."""
    kind = ""
    tries_digits = False

    def __init__(self) -> None:
        self.history: list[str] = []     # what was found, oldest first
        self.wrong = self.hints = self.points = 0
        self.done = self.solved = False

    def finish(self, points: int) -> int:
        self.done = self.solved = True
        return self.pay(points)

    def pay(self, points: int) -> int:
        points = max(1, points)
        self.points += points
        return points

    def guess(self, text: str) -> tuple[str, int]:
        raise NotImplementedError

    def hint(self) -> str:
        """Something helpful, or nothing if there is no more help."""
        raise NotImplementedError

    def answer(self) -> list[str]:
        """What the player did not find."""
        return []


class Ladder(Puzzle):
    """Go from one word to another, one letter at a time."""
    kind = LADDER

    def __init__(self, words: Words, level: Level,
                 dice: random.Random) -> None:
        super().__init__()
        size, fewest, most = level.ladder
        starts = sorted(w for w in words.ladders if len(w) == size)
        goals: list[str] = []
        while not goals:
            self.start = dice.choice(starts)
            goals = sorted(word for word, steps in words.steps_from(
                self.start).items() if fewest <= steps <= most)
        self.goal = dice.choice(goals)
        self.words = words
        self.best = len(words.way(self.start, self.goal))
        self.history = [self.start]

    @property
    def now(self) -> str:
        return self.history[-1]

    def guess(self, text: str) -> tuple[str, int]:
        word = tidy(text)
        if word == self.now:
            return "same word", 0
        if word in self.history:         # back down to a rung
            del self.history[self.history.index(word) + 1:]
            return "back", 0
        if len(word) != len(self.now):
            return "wrong length", 0
        if not one_apart(word, self.now):
            return "not one letter", 0
        if word not in self.words.accepted:
            return "not a word", 0
        self.history.append(word)
        if word != self.goal:
            return "step", 0
        extra = 5 if len(self.history) - 1 <= self.best else 0
        return "solved", self.finish(10 + extra - 3 * self.hints)

    def hint(self) -> str:
        way = self.words.way(self.now, self.goal)
        if not way:                      # a rare word that leads nowhere
            return self.history[-2] if len(self.history) > 1 else ""
        return way[0]

    def answer(self) -> list[str]:
        return [self.start, *self.words.way(self.start, self.goal)]


class Scramble(Puzzle):
    """Put letters in order. The clue says what kind of word it is."""
    kind = SCRAMBLE

    def __init__(self, words: Words, level: Level, dice: random.Random,
                 used: set[str]) -> None:
        super().__init__()
        low, high = level.scramble
        choices = [(clue, word) for clue, group in words.clues.items()
                   for word in group
                   if low <= len(word) <= high and word not in used]
        self.clue, self.word = dice.choice(choices)
        used.add(self.word)
        self.words = words
        letters = list(self.word)
        while "".join(letters) == self.word or (
                letters[0] == self.word[0] and len(set(self.word)) > 2):
            dice.shuffle(letters)
        self.letters = "".join(letters)
        self.shown = 0                   # letters given by hints

    def guess(self, text: str) -> tuple[str, int]:
        word = tidy(text)
        if sorted(word) != sorted(self.word):
            return "wrong letters", 0
        if word != self.word and word not in self.words.accepted:
            return "not a word", 0
        self.history.append(word)        # another word of these is as good
        return "solved", self.finish(10 - 3 * self.shown - self.wrong)

    def hint(self) -> str:
        if self.shown >= len(self.word) - 2:
            return ""
        self.shown += 1
        return self.word[:self.shown]

    def answer(self) -> list[str]:
        return [self.word]


class Echo(Puzzle):
    """Repeat a row of letters or digits that grows."""
    kind = ECHO
    tries_digits = True

    def __init__(self, level: Level, digits: bool,
                 dice: random.Random) -> None:
        super().__init__()
        self.pool = ECHO_DIGITS if digits else ECHO_LETTERS
        self.dice = dice
        self.items = ""
        self.each = level.echo[1]
        self.misses = self.longest = 0
        for _ in range(level.echo[0]):
            self.grow()

    def grow(self) -> None:
        """One more at the end, never the same twice in a row."""
        self.items += self.dice.choice(
            [item for item in self.pool if item != self.items[-1:]])

    def guess(self, text: str) -> tuple[str, int]:
        typed = "".join(c for c in text.upper() if c.isalnum())
        if typed == self.items:
            count = self.longest = len(self.items)
            self.history.append(self.items)
            if count >= ECHO_MOST:
                return "solved", self.finish(count)
            points = self.pay(count)
            self.grow()
            return "echo right", points
        self.misses += 1
        if self.misses >= MISSES:
            self.done = True
            return "echo over", 0
        return "echo wrong", 0

    def hint(self) -> str:
        return "again"                   # the row is told once more

    def answer(self) -> list[str]:
        return [self.items]


class Target(Puzzle):
    """Find words in seven letters. One letter must be in each word."""
    kind = TARGET

    def __init__(self, words: Words, level: Level, dice: random.Random,
                 used: set[str]) -> None:
        super().__init__()
        self.goal, self.shortest = level.target
        self.words = words
        good: list[tuple[str, str]] = []
        while not good:
            self.whole = dice.choice(
                [w for w in words.targets if w not in used])
            good = [middle for middle in self.whole if len(words.made_of(
                self.whole, middle, self.shortest)) >= self.goal * 1.5]
        used.add(self.whole)
        self.middle = dice.choice(good)
        others = [char for char in self.whole if char != self.middle]
        dice.shuffle(others)
        self.letters = self.middle + "".join(others)

    def guess(self, text: str) -> tuple[str, int]:
        word = tidy(text)
        if word in self.history:
            return "found before", 0
        if len(word) < self.shortest:
            return "too short", 0
        if not fits(word, self.letters):
            return "wrong letters", 0
        if self.middle not in word:
            return "no middle", 0
        if word not in self.words.accepted:
            return "not a word", 0
        self.history.append(word)
        points = len(word) - 2 + (5 if len(word) == 7 else 0)
        if len(self.history) == self.goal:
            return "solved", self.finish(points + 5)
        return "found", self.pay(points)

    def left(self) -> list[str]:
        return [word for word in self.words.made_of(
            self.letters, self.middle, self.shortest)
            if word not in self.history]

    def hint(self) -> str:
        left = sorted(self.left(), key=lambda w: (len(w), w))
        if not left:
            return ""
        word = left[self.hints % len(left)]
        return f"{word[:2]}{'.' * (len(word) - 2)}"

    def answer(self) -> list[str]:
        """The whole word, and a few others that are common."""
        left = sorted((word for word in self.left() if word != self.whole),
                      key=lambda w: (-len(w), w))
        whole = [] if self.whole in self.history else [self.whole]
        return whole + left[:4]


@dataclass
class Turn:
    player: int
    kind: str
    puzzle: Puzzle | None = field(default=None, repr=False)


class Game(Engine):
    def __init__(self, words: Words, rules: Rules = Rules(),
                 seed: int = 0) -> None:
        super().__init__()
        self.words, self.rules = words, rules
        self.level = LEVELS[rules.level]
        self.dice = random.Random(seed)
        self.used: set[str] = set()
        self.players = [Player(clock=rules.minutes * 60.0)
                        for _ in range(rules.players)]
        kinds = list(rules.kinds)
        if rules.mixed:                  # a mix must not seem to be ladders
            self.dice.shuffle(kinds)
            while kinds[0] == LADDER:
                self.dice.shuffle(kinds)
        # Everybody does a puzzle of a kind before the next kind comes.
        self.turns = [Turn(player, kind) for kind in kinds
                      for player in range(rules.players)]
        for turn in self.turns:
            turn.puzzle = self.make(turn.kind)
        self.number = 0
        self.state = READY
        self.typed = ""
        self.quiet = 0.0                 # the clock waits for this long
        self.item = -1                   # of the echo, shown now
        self.wait = 0.0
        self.last = ""                   # what the last guess was

    def make(self, kind: str) -> Puzzle:
        if kind == LADDER:
            return Ladder(self.words, self.level, self.dice)
        if kind == SCRAMBLE:
            return Scramble(self.words, self.level, self.dice, self.used)
        if kind == ECHO:
            return Echo(self.level, self.rules.digits, self.dice)
        return Target(self.words, self.level, self.dice, self.used)

    @property
    def turn(self) -> Turn:
        return self.turns[self.number]

    @property
    def puzzle(self) -> Puzzle:
        return self.turn.puzzle

    @property
    def player(self) -> Player:
        return self.players[self.turn.player]

    @property
    def shown(self) -> str:
        """The item of the echo that can be seen and heard now."""
        if self.state == TELL and 0 <= self.item < len(self.puzzle.items):
            return self.puzzle.items[self.item]
        return ""

    # ---- the player's part -----------------------------------------------
    def go_on(self) -> None:
        if self.state == READY:
            self.quiet = QUIET
            if self.puzzle.kind == ECHO:
                self.tell_echo()
            else:
                self.state = PLAY
                self.tell("puzzle")
        elif self.state == NEXT:
            left = [i for i in range(self.number + 1, len(self.turns))
                    if not self.players[self.turns[i].player].out]
            if left:
                self.number, self.state = left[0], READY
                self.tell("ready")
            else:
                self.state = OVER
                self.tell("game over")

    def tell_echo(self) -> None:
        self.state, self.item, self.wait = TELL, -1, 0.7
        self.typed = ""

    def type(self, char: str) -> None:
        if self.state != PLAY:
            return
        self.quiet = 0.0
        good = char.isalpha() or (self.puzzle.tries_digits
                                  and self.rules.digits)
        if self.puzzle.kind == ECHO and self.rules.digits:
            good = char.isdigit()
        if not good or len(self.typed) >= ECHO_MOST:
            self.tell("no letter")
            return
        self.typed += char.lower()
        self.tell("typed", char.lower())

    def rub_out(self) -> None:
        if self.state != PLAY:
            return
        if not self.typed:
            self.tell("no letter")
            return
        gone, self.typed = self.typed[-1], self.typed[:-1]
        self.tell("rubbed out", gone)

    def enter(self) -> None:
        """Hand in what was typed."""
        if self.state != PLAY or not self.typed:
            return
        text, self.typed = self.typed, ""
        what, points = self.puzzle.guess(text)
        self.last = what
        player, puzzle = self.player, self.puzzle
        player.score += points
        if what in ("same word", "found before", "back"):
            self.tell("told", what, text, 0)
            return
        if not points and what != "step":
            puzzle.wrong += 1
            player.wrong += 1
            player.combo = 0
        if puzzle.kind == ECHO:
            player.longest_echo = max(player.longest_echo, puzzle.longest)
        self.tell("told", what, text, points)
        if puzzle.done:
            self.end_puzzle()
        elif puzzle.kind == ECHO:
            self.tell_echo()

    def hint(self) -> None:
        """Help costs points, and it ends a combo."""
        if self.state != PLAY:
            return
        text = self.puzzle.hint()
        if not text:
            self.tell("no hint")
            return
        self.puzzle.hints += 1
        self.player.hints += 1
        self.player.combo = 0
        if self.puzzle.kind in (ECHO, TARGET):
            self.player.score = max(0, self.player.score - 2)
        self.quiet = QUIET
        self.tell("hint", text)
        if self.puzzle.kind == ECHO:
            self.tell_echo()

    def give_up(self) -> None:
        if self.state in (PLAY, TELL):
            self.player.combo = 0
            self.puzzle.done = True
            self.end_puzzle()

    def end_puzzle(self) -> None:
        puzzle, player = self.puzzle, self.player
        bonus = 0
        if puzzle.solved:
            player.solved += 1
            if not puzzle.wrong and not puzzle.hints:
                player.combo += 1
                bonus = 2 * min(player.combo - 1, 5)
                player.score += bonus
        self.state, self.typed = NEXT, ""
        self.tell("puzzle over", puzzle.solved, bonus)

    # ---- time ------------------------------------------------------------
    def tick(self) -> None:
        if self.state == TELL:
            self.wait -= TICK
            if ran_out(self.wait):
                self.item += 1
                self.wait = self.puzzle.each
                if self.item < len(self.puzzle.items):
                    self.tell("item", self.puzzle.items[self.item])
                else:
                    self.state = PLAY
                    self.tell("your echo", len(self.puzzle.items))
        elif self.state == PLAY and self.rules.minutes:
            if self.quiet > 0:
                self.quiet -= TICK       # the same wait for everybody
                return
            player, before = self.player, self.player.clock
            player.clock -= TICK
            for call in TIME_CALLS:
                if player.clock <= call + 1e-6 < before:
                    self.tell("time", call)
            if ran_out(player.clock):
                player.clock, player.out = 0.0, True
                player.combo = 0
                self.puzzle.done = True
                self.tell("time up")
                self.end_puzzle()

    def leaders(self) -> list[int]:
        best = max(player.score for player in self.players)
        return [i for i, p in enumerate(self.players) if p.score == best]
