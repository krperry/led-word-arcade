"""Rules of the eight games of Mattel's Brain Baffler of 1979.

They follow its manual. RESEARCH.md says where the manual is silent and what
was chosen instead. No sound, picture or keys here.

The two sides are 0, on the left, and 1, on the right. Playing alone, you are
on the left and the computer is on the right.
"""
import random

from engine import TICK, Engine, ran_out

LEFT, RIGHT = 0, 1
MOST = 999                               # the highest score

SECRET = "secret"            # somebody enters a word or number, hidden
HIDDEN = "hidden"            # it is stored; the other side presses GO
GUESS = "guess"
SPIN = "spin"                # letters change
CHALLENGE = "challenge"      # a letter was taken; STOP counts now
WORD = "word"                # a player types the word that they mean
VOTE = "vote"                # it is not in the list; the players decide
COUNT = "count"              # numbers are added
REPEAT = "repeat"            # a player repeats the numbers
NEXT = "next"
OVER = "over"

LETTERS = "abcdefghijklmnopqrstuvwxyz"
VOWELS = "aeiou"
WILD = "*"
HELD = 4.0                   # how long the letters wait when they are read


class Classic(Engine):
    """What the eight games share."""
    name = ""
    low_wins = False
    longest = 8                          # letters in a secret
    digits = False                       # it uses numbers, not letters
    typing: tuple[str, ...] = ()         # the states where keys type

    def __init__(self, words, alone: bool = False, step: float = 1.0,
                 seed: int = 0) -> None:
        super().__init__()
        self.words, self.alone, self.step = words, alone, step
        self.dice = random.Random(seed)
        self.scores = [0, 0]
        self.side = LEFT                 # whose turn it is to act
        self.state = NEXT
        self.typed = ""
        self.wait = 0.0
        self.unlisted = False            # a warning was given about this one
        self.start_round()

    # ---- what each game fills in -----------------------------------------
    def start_round(self) -> None:
        raise NotImplementedError

    def accept(self, char: str) -> None:
        """A letter or digit in GUESS or REPEAT."""

    def judged(self, right: bool) -> None:
        """What becomes of the word that somebody typed."""

    def player(self, side: int) -> None:
        """The PLAYER/BONUS key of one side."""

    def stop(self) -> None: ...
    def refresh(self) -> None: ...
    def buy(self) -> None: ...
    def give_up(self) -> None: ...
    def display(self) -> str: return ""

    # ---- the keys that every game has ------------------------------------
    def type(self, char: str) -> None:
        if self.state not in self.typing or char.isdigit() != self.digits:
            self.tell("nothing")
        elif self.state in (SECRET, WORD):
            if self.state == SECRET and len(self.typed) >= self.longest:
                self.typed = ""          # the original shows three stars
                self.tell("too long")
                return
            if len(self.typed) >= 24:
                self.tell("nothing")
                return
            self.typed += char
            self.unlisted = False
            self.tell("typed", char, self.state == SECRET)
        else:
            self.accept(char)

    def clear(self) -> None:
        """Take back the last letter, where the original clears them all."""
        if self.typed and self.state in (SECRET, WORD):
            gone, self.typed = self.typed[-1], self.typed[:-1]
            self.unlisted = False
            self.tell("rubbed out", gone, self.state == SECRET)
        else:
            self.tell("nothing")

    def enter(self) -> None:
        """ENTRY, or GO."""
        if self.state == SECRET:
            self.keep_secret()
        elif self.state == HIDDEN:
            self.go()
        elif self.state == WORD:
            self.judge(self.typed)
        elif self.state == NEXT:
            if max(self.scores) >= MOST:
                self.state = OVER
                self.tell("game over")
            else:
                self.start_round()
        else:
            self.tell("nothing")

    def vote(self, yes: bool) -> None:
        if self.state == VOTE:
            self.judged(yes)

    # ---- secrets ---------------------------------------------------------
    def ask_secret(self, guesser: int) -> None:
        """Get a secret for this side: from the other one, if there is one."""
        self.typed, self.unlisted = "", False
        if self.alone:
            self.side = LEFT
            self.secret = self.make_secret()
            self.state = HIDDEN
        else:
            self.side = 1 - guesser
            self.state = SECRET
        self.tell("round")

    def make_secret(self) -> str:
        return self.dice.choice(sorted(
            word for word in self.words.common
            if 4 <= len(word) <= self.longest))

    def keep_secret(self) -> None:
        if len(self.typed) < 2:
            self.tell("nothing")
            return
        if self.typed not in self.words.accepted and not self.unlisted:
            self.unlisted = True         # pressing it again keeps the word
            self.tell("unlisted secret")
            return
        self.hide()

    def hide(self) -> None:
        self.secret, self.typed = self.typed, ""
        self.side = 1 - self.side
        self.state = HIDDEN
        self.tell("hidden")

    def go(self) -> None: ...

    # ---- words that a player means ---------------------------------------
    def judge(self, word: str) -> None:
        """The list knows most words. For others, people decide."""
        if not self.possible(word):
            self.judged(False)
        elif word in self.words.accepted:
            self.judged(True)
        elif self.alone:
            self.judged(False)
        else:
            self.state = VOTE
            self.tell("vote", word)

    def possible(self, word: str) -> bool:
        return bool(word)

    # ---- points ----------------------------------------------------------
    def pay(self, side: int, points: int) -> None:
        self.scores[side] = min(MOST, self.scores[side] + points)

    def end_round(self, *event) -> None:
        self.state = NEXT
        self.tell(*event)

    def leader(self) -> int | None:
        """The side that is ahead, or None for a tie."""
        left, right = self.scores
        if left == right:
            return None
        return LEFT if (left > right) != self.low_wins else RIGHT

    def tick(self) -> None: ...


class Anagrams(Classic):
    name = "Anagrams"
    low_wins = True
    typing = (SECRET, GUESS)

    def start_round(self) -> None:
        guesser = 1 - getattr(self, "guesser", LEFT)
        self.guesser = LEFT if self.alone else guesser
        self.letters, self.bought, self.used = "", 0, ""
        self.ask_secret(self.guesser)

    def go(self) -> None:
        self.state = GUESS
        self.scramble()
        self.tell("scramble")

    def scramble(self) -> None:
        letters = list(self.secret)
        for _ in range(20):              # AAA has no other order
            self.dice.shuffle(letters)
            if "".join(letters) not in (self.secret, self.letters):
                break
        self.letters, self.used = "".join(letters), ""
        # Hearing the letters takes longer than seeing them. So the clock
        # waits for everybody, but not once somebody types.
        self.wait = 1.0 + 0.5 * len(letters)

    def left(self) -> str:
        """The letters that were not used yet, in their order."""
        rest = self.letters
        for char in self.used:
            rest = rest.replace(char, "", 1)
        return rest

    def accept(self, char: str) -> None:
        if char not in self.left():
            self.tell("nothing")
            return
        self.wait = min(self.wait, 1.0)
        self.used += char
        self.tell("typed", char, False)
        if self.left():
            return
        if self.used == self.secret:
            self.end_round("right", self.secret)
        else:
            wrong = self.used
            self.scramble()
            self.tell("wrong word", wrong)

    def refresh(self) -> None:
        if self.state == GUESS:
            self.pay(self.side, 5)
            self.scramble()
            self.tell("refreshed")

    def buy(self) -> None:
        if self.state != GUESS:
            return
        if self.bought == len(self.secret) - 1:
            self.give_up()               # the last letter costs as much
            return
        self.bought += 1
        self.pay(self.side, 25)
        self.scramble()
        self.tell("bought", self.secret[:self.bought])

    def give_up(self) -> None:
        if self.state == GUESS:
            self.pay(self.side, 100)
            self.end_round("gave up", self.secret)

    def tick(self) -> None:
        if self.state != GUESS:
            return
        self.wait -= TICK
        if ran_out(self.wait):
            self.wait = 1.0
            self.pay(self.side, 1)
            self.tell("tick")
            if self.scores[self.side] >= MOST:
                self.end_round("gave up", self.secret)

    def display(self) -> str:
        if self.state == SECRET:
            return WILD * len(self.typed) or "***"
        if self.state == HIDDEN:
            return "***"
        return self.left() if self.state == GUESS else self.secret


class BuildAWord(Classic):
    name = "Build-A-Word"
    typing = (WORD,)

    def start_round(self) -> None:
        self.fixed = self.dice.choice(LETTERS)
        self.typed, self.owner = "", LEFT
        self.state = SPIN
        self.change = ""
        self.new_letter()

    def new_letter(self) -> None:
        self.change = self.dice.choice(
            [char for char in LETTERS if char != self.change])
        self.wait = self.step
        self.tell("letter", self.change, len(self.fixed) == 1)

    def player(self, side: int) -> None:
        if self.state != SPIN or (self.alone and side == RIGHT):
            self.tell("nothing")
            return
        self.fixed += self.change
        self.owner = side
        self.pay(side, 1)
        self.state = CHALLENGE
        # Long enough to hear all the letters first.
        self.wait = 1.5 + 0.4 * len(self.fixed)
        self.tell("took", side, self.fixed)

    def stop(self) -> None:
        """A finished word, or a challenge.

        The original leaves the difference to the players. When the letters
        are a word there is nothing to challenge.
        """
        if self.state != CHALLENGE:
            self.tell("nothing")
        elif self.fixed in self.words.accepted:
            self.judged(True)
        elif self.alone:
            self.judged(False)
        else:
            self.side, self.state = self.owner, WORD
            self.tell("which word", self.owner, self.fixed)

    def possible(self, word: str) -> bool:
        return word.startswith(self.fixed)

    def judged(self, right: bool) -> None:
        points = 10 * (len(self.fixed) - 1) if right else 30
        winner = self.owner if right else 1 - self.owner
        if self.alone and not right:
            points = 0
        self.pay(winner, points)
        self.end_round("built" if right else "not built", winner,
                       self.typed or self.fixed, points)

    def clear(self) -> None:
        """Other letters to start with. Later the letters are fixed."""
        if self.state == SPIN and len(self.fixed) == 1:
            self.start_round()
        else:
            super().clear()

    def tick(self) -> None:
        if self.state in (SPIN, CHALLENGE):
            self.wait -= TICK
            if ran_out(self.wait):
                self.state = SPIN
                self.new_letter()

    def display(self) -> str:
        if self.state == SPIN:
            return (self.fixed + self.change)[-8:]
        return self.fixed[-8:]


class FlashWord(Classic):
    name = "Flash Word"
    typing = (WORD,)
    changes = 1                          # letters at a time

    def start_round(self) -> None:
        self.frozen = False
        self.found: list[str] = []       # with these letters
        self.typed = ""
        self.letters = [self.dice.choice(LETTERS) for _ in range(8)]
        while not self.has_vowels():
            self.letters[self.dice.randrange(8)] = self.dice.choice(VOWELS)
        self.state, self.wait = SPIN, HELD
        self.tell("letters")

    def has_vowels(self) -> bool:
        """At least two, or there would seldom be a word."""
        return sum(char in VOWELS + WILD for char in self.letters) >= 2

    def hold(self) -> None:
        """The letters are read aloud. They wait, for both sides."""
        if self.state == SPIN:
            self.wait = max(self.wait, HELD)

    def player(self, side: int) -> None:
        if self.state != SPIN or (self.alone and side == RIGHT):
            self.tell("nothing")
            return
        self.side, self.typed, self.state = side, "", WORD
        self.tell("found one", side)

    def possible(self, word: str) -> bool:
        have = "".join(self.letters)
        missing = sum(max(0, word.count(char) - have.count(char))
                      for char in set(word))
        return (len(word) > 1 and word not in self.found
                and missing <= have.count(WILD))

    def judged(self, right: bool) -> None:
        word = self.typed
        if right:
            self.found.append(word)
            self.pay(self.side, len(word))
        self.end_round("found" if right else "not found", self.side, word,
                       word in self.found)

    def refresh(self) -> None:
        """The same letters again. They do not change any more."""
        if self.state == NEXT and max(self.scores) < MOST:
            self.frozen, self.typed, self.state = True, "", SPIN
            self.tell("letters")

    def enter(self) -> None:
        if self.state == SPIN and self.frozen:
            self.start_round()           # nobody finds any more
        else:
            super().enter()

    def tick(self) -> None:
        if self.state != SPIN or self.frozen:
            return
        self.wait -= TICK
        if ran_out(self.wait):
            self.wait = self.step
            before, places = list(self.letters), []
            while not places or not self.has_vowels():
                self.letters = list(before)
                places = sorted(self.dice.sample(range(8), self.changes))
                for place in places:
                    self.letters[place] = self.dice.choice(
                        [char for char in LETTERS + WILD
                         if char != before[place]
                         and not (char == WILD and WILD in self.letters)])
            self.tell("changed", [(place + 1, self.letters[place])
                                  for place in places])

    def display(self) -> str:
        return "".join(self.letters)


class ThirdDegree(FlashWord):
    name = "Third Degree Flash Word"
    changes = 3


class CopyThat(Classic):
    name = "Copy That"
    typing = (REPEAT,)
    digits = True

    def start_round(self) -> None:
        self.row = ""
        self.count_up()

    def count_up(self) -> None:
        self.shown, self.typed = 0, ""
        self.state, self.wait = COUNT, 0.5

    def player(self, side: int) -> None:
        """Stop the numbers. The other side has to repeat them."""
        again = self.state == NEXT and not self.alone \
            and max(self.scores) < MOST
        if (self.alone and side == RIGHT) or not (
                again or (self.state == COUNT and self.shown)):
            self.tell("nothing")
            return
        self.row = self.row[:self.shown]
        self.side = side if self.alone else 1 - side
        self.typed, self.state = "", REPEAT
        self.tell("repeat", self.side, len(self.row))

    def accept(self, char: str) -> None:
        if char not in "1234":
            self.tell("nothing")
            return
        self.typed += char
        self.tell("typed", char, False)
        if len(self.typed) == len(self.row):
            right = self.typed == self.row
            self.pay(self.side if right else 1 - self.side, 1)
            self.end_round("copied" if right else "not copied", self.side,
                           self.row)

    def refresh(self) -> None:
        if self.state == NEXT and max(self.scores) < MOST:
            self.count_up()

    def tick(self) -> None:
        if self.state != COUNT:
            return
        self.wait -= TICK
        if ran_out(self.wait):
            self.wait = self.step
            if self.shown == len(self.row):
                self.row += self.dice.choice("1234")
            self.shown += 1
            self.tell("number", self.row[self.shown - 1])

    def display(self) -> str:
        if self.state == COUNT:
            return self.row[:self.shown][-8:]
        return self.row[-8:] if self.state == NEXT else self.typed[-8:]


class GoHang(Classic):
    name = "Go Hang"
    longest = 7
    typing = (SECRET, GUESS)

    def start_round(self) -> None:
        self.guesser = LEFT if self.alone else 1 - getattr(
            self, "guesser", RIGHT)
        self.tried, self.left = "", 8
        self.ask_secret(self.guesser)

    def go(self) -> None:
        self.state = GUESS
        self.tell("blanks")

    def shape(self) -> str:
        return "".join(char if char in self.tried else "_"
                       for char in self.secret)

    def accept(self, char: str) -> None:
        if char in self.tried:           # it costs nothing twice
            self.tell("tried before", char)
            return
        self.tried += char
        if char not in self.secret:
            self.left -= 1
            if not self.left:
                self.pay(1 - self.side, 1)
                self.end_round("hanged", self.secret)
            else:
                self.tell("miss", char, self.left)
        elif "_" not in self.shape():
            self.pay(self.side, 1)
            self.end_round("right", self.secret)
        else:
            self.tell("hit", char)

    def display(self) -> str:
        if self.state == SECRET:
            return WILD * len(self.typed) or "***"
        if self.state == HIDDEN:
            return "***"
        return (f"{self.left}{self.shape()}" if self.state == GUESS
                else self.secret)


class Concussion(Classic):
    name = "Concussion 1"
    low_wins = True
    digits = True
    longest = 4
    typing = (SECRET, GUESS)
    from_player = False

    def start_round(self) -> None:
        self.guesser = LEFT if self.alone else 1 - getattr(
            self, "guesser", LEFT)
        # Each guess with its numbers in the wrong and in the right place.
        self.guesses: list[tuple[str, int, int]] = []
        self.typed = ""
        if self.from_player and not self.alone:
            self.ask_secret(self.guesser)
            return
        self.secret = "".join(self.dice.choice("0123456789")
                              for _ in range(4))
        self.side, self.state = self.guesser, GUESS
        self.tell("round")

    def keep_secret(self) -> None:
        if len(self.typed) == 4:
            self.hide()
        else:
            self.tell("nothing")

    def go(self) -> None:
        self.state = GUESS
        self.tell("search")

    def clear(self) -> None:
        if self.state == GUESS and self.typed:
            gone, self.typed = self.typed[-1], self.typed[:-1]
            self.tell("rubbed out", gone, False)
        else:
            super().clear()

    def accept(self, char: str) -> None:
        self.typed += char
        self.tell("typed", char, False)
        if len(self.typed) < 4:
            return
        guess, self.typed = self.typed, ""
        right = sum(a == b for a, b in zip(guess, self.secret))
        both = sum(min(guess.count(d), self.secret.count(d))
                   for d in set(guess))
        self.guesses.append((guess, both - right, right))
        self.pay(self.side, 1)
        if right == 4:
            self.end_round("cracked", self.secret, len(self.guesses))
        else:
            self.tell("guides", *self.guesses[-1])
            if self.scores[self.side] >= MOST:
                self.end_round("gave up", self.secret)

    def display(self) -> str:
        """The guess, with the guide numbers around it."""
        if self.state == SECRET:
            return WILD * len(self.typed) or "***"
        if self.state == HIDDEN:
            return "***"
        if self.typed or not self.guesses:
            return self.typed or "***"
        guess, near, right = self.guesses[-1]
        return f"{near} {guess} {right}"


class Concussion2(Concussion):
    name = "Concussion 2"
    from_player = True


GAMES = {game.name: game for game in (
    Anagrams, BuildAWord, FlashWord, ThirdDegree, CopyThat, GoHang,
    Concussion, Concussion2)}
