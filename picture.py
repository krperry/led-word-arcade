"""Draws letters made of lights, and the numbers."""
import pygame

from classic import (CHALLENGE, GUESS, HIDDEN, REPEAT, SECRET, VOTE, WORD)
from game import (ECHO, LADDER, NEXT, OVER, PLAY, READY, SCRAMBLE, TARGET,
                  TELL, Game)
from panel import BLACK, RED, WHITE, YELLOW, Panel

CYAN, GREEN, DIM = (90, 220, 255), (110, 240, 130), (40, 34, 48)
# Each letter is 5 columns of 7 lights. The lowest bit is the top light.
SHAPES = {
    "A": "7E1111117E", "B": "7F49494936", "C": "3E41414122",
    "D": "7F4141221C", "E": "7F49494941", "F": "7F09090101",
    "G": "3E41415132", "H": "7F0808087F", "I": "00417F4100",
    "J": "2040413F01", "K": "7F08142241", "L": "7F40404040",
    "M": "7F0204027F", "N": "7F0408107F", "O": "3E4141413E",
    "P": "7F09090906", "Q": "3E4151215E", "R": "7F09192946",
    "S": "4649494931", "T": "01017F0101", "U": "3F4040403F",
    "V": "1F2040201F", "W": "7F2018207F", "X": "6314081463",
    "Y": "0304780403", "Z": "6151494543", "0": "3E5149453E",
    "1": "00427F4000", "2": "4261514946", "3": "2141454B31",
    "4": "1814127F10", "5": "2745454539", "6": "3C4A494930",
    "7": "0171090503", "8": "3649494936", "9": "064949291E",
    "*": "14083E0814", "_": "4040404040", ".": "0000600000", "?": "0201510906"}


class Board(Panel):
    CASE = (52, 36, 84)
    TRIM = (196, 170, 240)

    def letters(self, surface, text, center, size=8, color=RED,
                boxed=()) -> None:
        """Text made of lights. boxed are the places with a frame."""
        wide = size * 7
        x = center[0] - (wide * len(text) - 2 * size) / 2
        for place, char in enumerate(text.upper()):
            shape = bytes.fromhex(SHAPES.get(char, "0000000000"))
            left, top = x + place * wide, center[1] - 3.5 * size
            for column in range(5):
                for row in range(7):
                    lit = shape[column] >> row & 1
                    spot = (left + column * size + size / 2,
                            top + row * size + size / 2)
                    pygame.draw.circle(surface, self.lit(
                        WHITE if self.contrast else color) if lit else DIM,
                        spot, size * (0.46 if lit else 0.2))
            if place in boxed:
                pygame.draw.rect(surface, YELLOW, (
                    left - size * 0.7, top - size * 0.7, size * 6.4,
                    size * 8.4), 3, border_radius=6)

    def draw(self, surface, game: Game) -> None:
        self.numbers(surface, game)
        kind = game.turn.kind
        self.text(surface, kind.upper(), (600, 160), 26, YELLOW)
        if game.state == READY:
            self.text(surface, f"Puzzle {game.number + 1} of "
                      f"{len(game.turns)}", (600, 330), 34)
            return
        if game.state == OVER:
            self.letters(surface, "THE END", (600, 380), 12)
            return
        {LADDER: self.ladder, SCRAMBLE: self.scramble, ECHO: self.echo,
         TARGET: self.target}[kind](surface, game, game.puzzle)
        if game.state == PLAY:
            text = (game.typed + "_")[:16]
            self.letters(surface, text, (600, 640),
                         8 if len(text) < 15 else 7, GREEN)
        elif game.state == NEXT:
            text = " ".join(word.upper() for word in game.puzzle.answer()) \
                if not game.puzzle.solved else "SOLVED"
            self.text(surface, text, (600, 645), 30, GREEN)

    def numbers(self, surface, game) -> None:
        for number, player in enumerate(game.players):
            x = 160 + number * 170
            label = f"PLAYER {number + 1}" if len(game.players) > 1 \
                else "SCORE"
            if number == game.turn.player and len(game.players) > 1:
                self.light(surface, (x - 68, 72), "right", YELLOW, 10)
            self.window(surface, (x, 24), label, f"{player.score:3d}", 26)
        self.window(surface, (870, 24), "PUZZLE", f"{game.number + 1:2d}",
                    26)
        if game.rules.minutes:
            left = int(game.player.clock + 0.99)
            self.window(surface, (1040, 24), "TIME",
                        f"{left // 60}:{left % 60:02d}", 26)

    def ladder(self, surface, game, puzzle) -> None:
        """From the start at the top left to the goal at the bottom right."""
        rungs = [puzzle.history[0], *puzzle.history[1:][-4:]]
        self.text(surface, "START", (320, 192), 20)
        for place, word in enumerate(rungs):
            y = 245 + place * 82
            for side in (150, 490):
                pygame.draw.line(surface, self.TRIM, (side, y - 41),
                                 (side, y + 41), 5)
            self.letters(surface, word, (320, y),
                         8 if place == len(rungs) - 1 else 6)
        self.text(surface, f"STEPS SO FAR: {len(puzzle.history) - 1}",
                  (860, 250), 24)
        self.text(surface, f"SHORTEST: {puzzle.best}", (860, 290), 20)
        self.text(surface, "GOAL", (860, 490), 20)
        self.letters(surface, puzzle.goal, (860, 560), 11, CYAN)

    def scramble(self, surface, game, puzzle) -> None:
        self.text(surface, puzzle.clue, (600, 230), 32)
        self.letters(surface, puzzle.letters, (600, 370), 13)
        if puzzle.shown:
            text = puzzle.word[:puzzle.shown]
            self.letters(surface, text + "." * (len(puzzle.word)
                                                - len(text)), (600, 520), 8,
                         CYAN)

    def echo(self, surface, game, puzzle) -> None:
        if game.shown:
            self.letters(surface, game.shown, (600, 350), 30, RED)
        elif game.state == PLAY:
            self.text(surface, f"YOUR TURN: {len(puzzle.items)}",
                      (600, 350), 40)
        for place in range(len(puzzle.items)):
            x = 600 + (place - (len(puzzle.items) - 1) / 2) * 44
            lit = game.state == TELL and place <= game.item
            self.light(surface, (x, 520), "dot" if lit else "off", CYAN, 10)
        self.text(surface, f"MISSES: {puzzle.misses} OF 3", (600, 570), 20)

    def target(self, surface, game, puzzle) -> None:
        self.letters(surface, puzzle.letters, (600, 250), 11, boxed=(0,))
        self.text(surface, f"FOUND {len(puzzle.history)} OF {puzzle.goal}",
                  (600, 340), 24)
        for place, word in enumerate(puzzle.history[-15:]):
            column, row = divmod(place, 5)
            self.text(surface, word.upper(),
                      (360 + column * 240, 385 + row * 40), 28, CYAN)


    # ---- the original games ----------------------------------------------
    def original(self, surface, game, alone: bool) -> None:
        """Eight letters of lights, as on the handheld, and the scores."""
        names = ("YOU", "COMPUTER") if alone else ("LEFT", "RIGHT")
        for side, x in enumerate((160, 1040)):
            self.window(surface, (x, 24), names[side],
                        f"{game.scores[side]:3d}", 26)
            if side == game.side and game.state in (
                    SECRET, HIDDEN, GUESS, WORD, REPEAT):
                self.light(surface, (x + (90 if side else -90), 72),
                           "left" if side else "right", YELLOW, 10)
        self.text(surface, game.name.upper(), (600, 170), 28, YELLOW)
        self.letters(surface, game.display(), (600, 330), 13)
        if game.state == CHALLENGE:      # who took the letter
            self.letters(surface, "***", (260 + 680 * game.owner, 480), 7,
                         CYAN)
        elif game.state in (WORD, VOTE):
            self.letters(surface, (game.typed + "_")[-16:], (600, 560), 8,
                         GREEN)
        guesses = getattr(game, "guesses", [])[-12:]
        if guesses:
            self.text(surface, "WRONG PLACE, GUESS, RIGHT PLACE",
                      (430, 430), 18)
        for place, (guess, near, right) in enumerate(guesses):
            column, row = divmod(place, 6)
            self.text(surface, f"{near}     {guess}     {right}",
                      (430 + column * 340, 470 + row * 36), 28, CYAN)


def draw_icon(big: pygame.Surface) -> None:
    pygame.draw.rect(big, (52, 36, 84), (0, 0, 1024, 1024),
                     border_radius=180)
    pygame.draw.rect(big, BLACK, (100, 100, 824, 824), border_radius=80)
    board = Board()
    board.brightness = "bright"
    board.letters(big, "W", (512, 512), 100, RED)
