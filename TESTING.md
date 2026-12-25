# Testing

## Automatic tests

    uv run pytest

- `tests/test_game.py`: the rules, with no clock or device
- `tests/test_classic.py`: the eight original games, with the examples of the
  manual
- `tests/test_app.py`: this game's keys, sounds and words, and a player who
  uses only the sounds
- `tests/test_shell.py`: menus, settings, speech, stopping, high scores and
  missing sound devices

They use dummy sound and video devices, and also run on GitHub for every push.
The build script starts the compiled game with `--self-test`, which checks its
files, its sound device and its speech libraries.

## What the tests of this game cover

- Tidy words, own words, and lists that are bad or missing
- That every puzzle can be solved, at every level, for many seeds
- Ladder steps: length, one letter, real words, and climbing back
- Scrambles with more than one answer, and hints that never tell it all
- The echo: its order, misses, digits, and what is spoken and shown
- Target words: the letters, the first letter, length and duplicates
- Points, combos, turns and ties
- The timer: when it runs, when it waits, and its calls
- That letters are never commands while you type
- That the spoken words never give an answer away
- The same game at any frame rate

## Tests that need a person

None of these had been done when version 1.0.0 was released.

- [ ] JAWS: every menu, a whole game, every question key
- [ ] NVDA: the same
- [ ] Windows speech with no screen reader running: the same
- [ ] Learn the sounds from scratch with ACCESSIBILITY.md, never having played
- [ ] A whole game in stereo with headphones
- [ ] A whole game in mono with one ear
- [ ] A whole game by keyboard with the screen off
- [ ] A blind and a sighted player taking turns or comparing scores
- [ ] Whether any sound is unpleasant, too loud or hides another
- [ ] Wireless headphones
- [ ] Install, play and uninstall on a clean computer
- [ ] High contrast and full screen, by a player with low vision

## Known limits

- The delay from a key press to the sound was not measured. The mixer's buffer
  is about 6 thousandths of a second, and the sound card adds more.
- The installer is not signed.
- Linux and macOS have not been tried.
