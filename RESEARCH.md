# Research: Mattel Electronics Brain Baffler, 1979

This says what is known about the original, where the manual is silent, and
what is new here.

## Sources

Read on 25 December 2026:

1. The [instruction
   manual](https://archive.org/details/manuals-handheld-games-Mattel-BrainBaffler),
   scanned at the Internet Archive. All rules and points of the eight games
   come from it.
2. [MAME's
   driver](https://github.com/mamedev/mame/blob/master/src/mame/handheld/hh_pps41.cpp),
   which tells the hardware and the keys. The original program was not run.
3. The [Handheld
   Museum](https://www.handheldmuseum.com/Mattel/Brain.htm).

Read on 24 December 2026:

- [Handheld Empire on Mattel's
  games](https://handheldempire.com/manufacturer.jsp?manufacturer=40)
- [The ENABLE list's own
  notes](https://sources.debian.org/src/scowl/6-2/r/enable/README), through a
  search result

## The original

- Model 1080, for one or two players, with one 9-volt battery (1, 2)
- Programmed by Mark Lesser (3)
- A display of 8 characters with 14 segments each (2)
- 26 letter keys, of which A to J are also the numbers, and the keys GAME, GO,
  ENTRY, CLEAR, REFRESH, BUY, GIVE-UP and SCORE. Each side has a STOP and a
  PLAYER/BONUS key (1, 2)
- It knows no words. The players judge them (1, 3)

## Where the manual is silent

These are guesses, and may differ from the original:

- **The clock of Anagrams:** the manual says one point for each tick, but not
  how fast it ticks. Here it is once a second.
- **Time to challenge:** the manual says "before the second beep". Here it is
  1.5 seconds and 0.4 more for each letter, so that all can be heard first.
- **A challenge that fails:** the other player gets 10 points for each added
  letter, as for a finished word. The manual's table has no other number.
- **Letters:** how the original picks them is not known. Here each is as
  likely, but Flash Word always has two vowels or a star.
- **Concussion 1:** a number may come twice, as the manual says "any four
  numbers" for the other version.

## Different on purpose

- The clock of Anagrams waits while the letters are read: 1 second and half a
  second for each letter, or until somebody types. This is the same for all.
- Flash Word waits 4 seconds when its letters are read.
- A new scramble comes at once. The original wants GO as well.
- SCORE need not be pressed after each round. The score is spoken.
- Players type their word, where the original has them say it and count its
  letters with their key. A word list checks it. Both can still accept a word
  that is not in the list.
- STOP cannot tell who pressed it, so a word that is in the list counts as
  finished, and anything else as a challenge.
- With one player the computer thinks of the words. The original needs two
  players for this.
- The new puzzles, the speech, and the other speeds are not original.

## The word list

`accepted.txt` is made from ENABLE, compiled by Alan Beale and others and
released into the public domain. The copy came from the
[dolph/dictionary](https://github.com/dolph/dictionary) project. Only its
words of 3 to 9 letters are used, without any change.

The clues, the ladder words and the target words were chosen for this game. No
list of a commercial puzzle was used.

## Where everything here comes from

- **Rules of the eight games:** written anew from the manual.
- **New puzzles and drawing:** written for this game. The picture is not a
  copy of the case.
- **Sounds:** made from arithmetic by `sounds.py` and `waves.py`. They are not
  the original's sounds.
- **Voice in the opening announcement:** the speech that comes with Windows.
- **Code for menus, speech and sound:** adapted from LED Baseball and LED
  Football, by the same author, under the MIT License.
- **Icon:** drawn by `picture.py`.
