# Changelog

The version is in `main.py` and `pyproject.toml`, and a test checks that they
match.

## 1.7.0, 31 December 2026

- Grave, the key above Tab, says the last message again. F4 and Control+M
  still do it too.

## 1.6.0, 31 December 2026

- **Game controllers are now off until you turn them on.** If you play with a
  controller, turn on Game controllers in Settings. You need the keyboard for
  that once. While it is off, the game does not look for controllers at all.
- The game can look for a new version and install it. Choose Check for updates
  in the main menu. It looks by itself only if you turn that on in Settings.
- If the game stops with an error or does not answer any more, it writes a
  report. You can read it, save it, email it or delete it. Your name, your
  files and other personal information are not in it, and nothing is sent
  until you send it yourself.
- Inside LED Games, the game follows the Settings of LED Games, until you
  change a line in the game itself.
- A problem with a screen reader or a controller no longer ends the game. A
  controller that nobody used can be taken away without stopping the game, and
  one that vibrates too slowly is left alone.
- The game also starts when Windows lists no screen.

## 1.5.0, 30 December 2026

- Works with a game controller, in the menus and in the games. The part Game
  controller in the help tells what each button does, and so does Controller
  buttons in the Help menu. The keyboard works as before.
- The controller vibrates with what happens in a game. Controller vibration,
  in Settings, turns that off.

## 1.4.0, 29 December 2026

- Settings has a new line, Game sounds. Three kinds of sound can now each be
  on or off: the opening announcement, the sounds for blind players, and the
  game sounds. Turning one off never changes the other two.
- The sound for a row of right answers is a game sound now, so you hear it
  without the sounds for blind players.

## 1.3.0, 25 December 2026

- Play starts the chosen game at once.
- The main menu now has Game type, which is original or extended. The line
  after it chooses a game of that type, and Options has only the options of
  that type. Each type remembers its own game.
- The new puzzles are now called the extended games.

## 1.2.0, 25 December 2026

- The menu is simpler. Play leads to the eight games of the original. What is
  different is a choice in Options: the seconds between letters, one player,
  and the newer puzzles.
- Practice for the newer puzzles is in Options too, and the sound lessons and
  the sound quiz are in Help.

## 1.1.0, 25 December 2026

- The game is now called Brain Baffler, after the handheld that it is based
  on. Settings, high scores and your own words are kept.
- All eight games of Mattel's Brain Baffler of 1979, with the rules and points
  of its manual: Anagrams, Build-A-Word, Flash Word, Third Degree Flash Word,
  Copy That, Go Hang, Concussion 1 and Concussion 2
- One or two players. With one, the computer thinks of the words.
- The puzzles of the first version are under New puzzles.
- The letter ladder now starts at the top left and ends at the bottom right.
- A new opening announcement

## 1.0.1, 24 December 2026

- Arcade mix and Daily mix now bring their puzzles in mixed order, and tell
  that they have all four kinds. They always started with a letter ladder, so
  they seemed to have nothing else.

## 1.0.0, 24 December 2026

The first version. The automatic tests pass, but blind players have not tested
it yet, and their reports are very welcome.

- Letter ladder, Scrambled clue, Echo memory and Target words
- An arcade mix of all four, and a daily mix
- Three levels, an optional timer, and rounds for one to four players
- Hints for every puzzle
- Letters spelled as Alpha, Bravo, Charlie
- A way to add your own words and clues
- Speech through JAWS, NVDA, other screen readers or Windows
- No sound depends on a side, so one ear is enough
- Practice, sound lessons and a sound quiz
- An opening announcement and the script that makes it
- A Windows installer
- Open source under the MIT License
