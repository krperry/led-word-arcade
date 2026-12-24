"""The word lists of LED Word Arcade, and what can be done with them.

accepted.txt has every word that counts. The others hold the common words
that puzzles are made of. Players may add their own; see README.md.
"""
import unicodedata
from collections import deque
from functools import cached_property
from pathlib import Path

LONGEST = 12


def tidy(text: str) -> str:
    """Small letters from a to z, with accents and all else taken away."""
    plain = unicodedata.normalize("NFKD", text).casefold()
    return "".join(char for char in plain if "a" <= char <= "z")


def lines(path: Path) -> list[str]:
    try:
        text = path.read_text(encoding="utf-8-sig")
    except (OSError, ValueError):
        return []
    return [line.strip() for line in text.splitlines()
            if line.strip() and not line.startswith("#")]


def fits(word: str, letters: str) -> bool:
    """Can the word be made of these letters, each used once?"""
    return all(word.count(char) <= letters.count(char) for char in set(word))


def one_apart(one: str, two: str) -> bool:
    return len(one) == len(two) and sum(
        a != b for a, b in zip(one, two)) == 1


class Words:
    def __init__(self, folder: Path, own: Path | None = None) -> None:
        self.accepted = {tidy(word) for word in lines(
            folder / "accepted.txt")}
        self.ladders = {tidy(word) for line in lines(folder / "ladders.txt")
                        for word in line.split()}
        self.targets = sorted({tidy(word) for line in lines(
            folder / "targets.txt") for word in line.split()})
        self.clues: dict[str, list[str]] = {}
        self.add_clues(lines(folder / "clues.txt"))
        self.own = 0                         # words that the player added
        if own:
            self.add_own(lines(own))
        self.common = self.ladders | {
            word for group in self.clues.values() for word in group}

    def add_clues(self, texts: list[str]) -> None:
        for text in texts:
            clue, _, rest = text.partition(":")
            group = self.clues.setdefault(clue.strip(), [])
            for word in map(tidy, rest.split()):
                if 4 <= len(word) <= LONGEST and word not in group:
                    group.append(word)

    def add_own(self, texts: list[str]) -> None:
        """A line is "clue: words", or only words that shall count."""
        for text in texts:
            clue, colon, rest = text.partition(":")
            found = {tidy(word) for word in (rest if colon else text).split()}
            found = {word for word in found if 3 <= len(word) <= LONGEST}
            self.own += len(found)
            self.accepted |= found
            if colon and clue.strip():
                self.add_clues([f"{clue.strip()}: {' '.join(found)}"])

    # ---- ladders ---------------------------------------------------------
    @cached_property
    def neighbours(self) -> dict[str, list[str]]:
        """For each ladder word, the ladder words one letter away."""
        out: dict[str, list[str]] = {word: [] for word in self.ladders}
        gaps: dict[tuple, list[str]] = {}
        for word in sorted(self.ladders):
            for i in range(len(word)):
                gaps.setdefault((i, word[:i], word[i + 1:]), []).append(word)
        for group in gaps.values():
            for word in group:
                out[word] += [other for other in group if other != word]
        return out

    def near(self, word: str) -> list[str]:
        """Words one letter away, also for a word that is not common."""
        if word in self.ladders:
            return self.neighbours[word]
        return sorted(w for w in self.ladders if one_apart(word, w))

    def way(self, start: str, goal: str) -> list[str]:
        """A shortest ladder of common words, without the start itself."""
        before: dict[str, str] = {start: ""}
        queue = deque([start])
        while queue:
            word = queue.popleft()
            if word == goal:
                steps = []
                while word != start:
                    steps.append(word)
                    word = before[word]
                return steps[::-1]
            for other in self.near(word):
                if other not in before:
                    before[other] = word
                    queue.append(other)
        return []

    def steps_from(self, start: str) -> dict[str, int]:
        """How far away each ladder word is that can be reached."""
        found, queue = {start: 0}, deque([start])
        while queue:
            word = queue.popleft()
            for other in self.neighbours[word]:
                if other not in found:
                    found[other] = found[word] + 1
                    queue.append(other)
        return found

    # ---- words made of letters -------------------------------------------
    def made_of(self, letters: str, middle: str, shortest: int,
                common: bool = True) -> list[str]:
        return sorted(word for word in (
            self.common if common else self.accepted)
            if len(word) >= shortest and middle in word
            and fits(word, letters))
