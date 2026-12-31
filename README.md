# Brain Baffler

An accessible Python version of the Brain Baffler, the word and number
handheld that Mattel Electronics sold in 1979. It has the original's eight
games, with the rules and points of its manual. You can play it entirely by
ear. Sighted players get big letters made of lights. Both play the same games
by the same rules.

It also has extended games: new puzzles that the original did not have. Before
version 1.1.0 this game was called LED Word Arcade and had only those. The
repository still has that name.

## Start

On Windows, download the installer from the [latest
release](https://github.com/krperry/led-word-arcade/releases/latest) and run
it. You do not need Python or an administrator password. The installer is not
signed, so Windows may warn about it.

To run from the source code instead, install [uv](https://docs.astral.sh/uv/)
and use:

    uv run main.py

It speaks through JAWS, NVDA or another running screen reader, and uses
Windows speech if there is none.

New to the game? Open Help, then Learn the sounds.
[ACCESSIBILITY.md](ACCESSIBILITY.md) teaches the whole game by ear.

## Choose a game

The main menu has these lines, in this order:

1. **Play** starts the chosen game at once.
2. **Game type** is original or extended. Original has the eight games of
   1979. Extended has the new puzzles.
3. **Original game** or **Extended game** chooses one of the games of that
   type.
4. **Options** has the options of that type.
5. **High scores**, **Settings** and **Help** come last.

The game remembers what you chose, also the next time you start it.

## The eight original games

One player is on the left and one is on the right. To play alone, choose one
player in Options. The computer then thinks of the words and numbers.

| Game | What you do | Points |
|---|---|---|
| Anagrams | One player enters a word of up to 8 letters. The other unscrambles it. | Each second 1, new scramble 5, buy a letter 25, give up 100. The lowest score wins. |
| Build-A-Word | Take the letter that shows, and build a word one letter at a time. | A letter 1. A finished word 10 for each added letter. A challenge that is won 30. |
| Flash Word | Find a word in eight letters. One of them changes each second. A star is any letter. | 1 for each letter of the word |
| Third Degree Flash Word | The same, but three letters change. | The same |
| Copy That | Numbers from 1 to 4 are added to a row. Stop it, and the other player repeats it. | Right: 1. Wrong: 1 for the other side. |
| Go Hang | Guess a secret word of up to 7 letters. Eight misses lose. | 1, or 1 for the other side |
| Concussion 1 | Find four numbers that the computer hides. | Each guess 1. The lowest score wins. |
| Concussion 2 | The same, but the other player hides them. | The same |

A game goes on until you leave it, or until somebody has 999 points.

| Key | What it does | On the original |
|---|---|---|
| A or Left Arrow | The left player's key | PLAYER/BONUS |
| L or Right Arrow | The right player's key | PLAYER/BONUS |
| Space bar | Stop, in Build-A-Word. While you type: read what is there. | STOP |
| Enter | Store a secret, start, or go on | ENTRY and GO |
| Backspace | Take a letter back. In Build-A-Word: another first letter. | CLEAR |
| F2 | Read the display | |
| F3, or Control+H | Buy a letter, in Anagrams | BUY |
| F4, Control+M, or Grave (`), the key above Tab | The last message again | |
| F5, or Control+S | The score | SCORE |
| F6, or Control+P | The display as Alpha, Bravo, Charlie | |
| F7, or Control+N | A new scramble. After a round: the same letters or numbers again. | REFRESH |
| F8, or Control+G | Give up, in Anagrams | GIVE-UP |
| Up and Down Arrow | Your guesses in Concussion | |
| Y and N | Accept a word that is not in the word list, or not | |

A secret is not spoken or shown while you type it. Space reads it aloud, so
let the other player cover their ears first. If your screen reader speaks
every key, turn that off for a moment.

The letters change every second, as on the original. If that is too fast for
your speech, choose 2, 3 or 5 seconds in Options. In Flash Word the
letters also wait for four seconds whenever F2 reads them.

## Options of the original games

- **Players in the eight games:** 2 or 1. At first 2.
- **Letters change every:** 1 second; 2 seconds; 3 seconds; 5 seconds. At
  first 1 second.

## How to play the extended games

1. Set Game type to extended. Choose a puzzle under Extended game, or Arcade
   mix, which has all four kinds. Then choose Play.
2. Press Enter when you are ready. The puzzle is told and shown.
3. Type your answer. Each letter is spoken. Press Enter to hand it in.

## Keys of the extended games

| Key | What it does |
|---|---|
| Letters, or digits in some echoes | Type your answer |
| Enter | Hand in your answer. Before and after a puzzle: go on. |
| Backspace | Take the last letter away |
| Space bar | Read what you have typed |
| Up and Down Arrow | Go through the words that you have found |
| F2, or Control+R | Repeat the puzzle |
| F3, or Control+H | A hint, which costs points |
| F4, Control+M, or Grave (`), the key above Tab | The last message again |
| F5, or Control+S | Score, combo and time |
| F6, or Control+P | The letters as Alpha, Bravo, Charlie |
| F8, or Control+G | Give up this puzzle and hear the answer |
| Escape | Stop the game and open the game menu |
| F1 | What to do now. Press it again for the full help page. |

Letters always type while a puzzle is open. They are never commands. The
question keys change nothing and cost nothing. While an echo is told, they
wait, so that they cannot cover it.

## The four extended puzzles

- **Letter ladder:** change one word into another. Each step changes one
  letter and makes a real word, such as cat, cot, dot, dog. Type an earlier
  word of your ladder to climb back to it. A solved ladder is worth 10 points,
  and 5 more for the shortest way. Each hint takes away 3.
- **Scrambled clue:** you get mixed letters and a clue, such as "An animal".
  Another real word made of all the letters counts too. It is worth 10 points,
  less 1 for each wrong answer and 3 for each hint.
- **Echo memory:** letters or digits light up, sound and are spoken, one after
  the other. Type them in the same order. Each time you are right you get a
  point for each item, and one more is added. Three misses end it. A row of 15
  solves it. A hint tells the row again and costs 2 points.
- **Target words:** find words in seven letters. The first letter, the one in
  the box, must be in every word, and each letter counts once. A word is worth
  its length less 2, and 5 more if it uses all seven. Finding enough words
  gives 5 more points. A hint costs 2 points.

A solved puzzle is always worth at least 1 point. If you solve two or more in
a row without a hint or a wrong answer, you make a combo: 2 more points, then
4, up to 10.

## The rounds of the extended games

- **Arcade mix:** a ladder, three scrambles, an echo and target words, in a
  new order each time. It never starts with the ladder. High scores are kept
  for one player without the timer.
- **One kind:** three ladders, six scrambles, one echo, or one set of target
  words.
- **Daily mix:** chosen by the date on this computer. It is the same for
  everyone with the same options and the same word lists. It needs no network.

| Level | Ladder | Scramble | Echo starts with | Target words |
|---|---|---|---|---|
| Easy | 3 letters, 2 or 3 steps | 4 or 5 letters | 3 | 5 words |
| Standard | 4 letters, 3 or 4 steps | 5 to 7 letters | 4 | 8 words |
| Hard | 4 letters, 5 to 7 steps | 6 to 8 letters | 5, and faster | 10 words of 4 letters or more |

With more players, everyone gets a puzzle of a kind before the next kind
comes. The puzzles are different, so listening to the others does not help.

## Options of the extended games

All the extended games use these. In Practice only Echo uses counts.

- **Level:** easy; standard; hard. At first standard.
- **Players:** 1, 2, 3 or 4. At first 1.
- **Timer:** off; 3 minutes; 5 minutes; 10 minutes. At first off.
- **Echo uses:** letters; digits. At first letters.
- **Practice:** Practice ladders; Practice scrambled clues; Practice the echo;
  Practice target words; Practice guide.

## The timer

The timer is off at first. You can give each player 3, 5 or 10 minutes for the
whole round. It runs only while a puzzle is open. It waits up to 15 seconds
after a puzzle or a hint is told, or until you type, so that hearing the
letters takes nobody's time. It stops in menus and while an echo is told.

## Words that count

The game uses American English. A word must be in the ENABLE word list, which
is in the public domain. The game knows its words of 3 to 9 letters, about
105,000. It has no names and no words with a hyphen or an apostrophe. Capital
letters and accents make no difference.

The puzzles themselves use only common words, chosen for this game.

## Your own words

Make a text file named `words.txt` in the folder `%APPDATA%\LED Word Arcade`,
and start the game again. Put words on a line, and they count from then on.
Put a clue and a colon before them, and they also come up in Scrambled clue:

    blorple zyzzx
    A city: Boston Tucson Denver

Words may have 3 to 12 letters. A line that starts with # is skipped.

## Game controller

You can play with a game controller, but you never need one. Turn on Game
controllers in Settings, and it works as soon as you connect it. The names are
those of an Xbox controller. On a PlayStation controller, A is Cross, B is
Circle, X is Square and Y is Triangle.

### The original game

| Control | What it does |
| --- | --- |
| Directional pad or left stick, left and right, while you type | Choose a character to type. A types it. |
| Directional pad or left stick, left | The left player's key. |
| Directional pad or left stick, right | The right player's key. |
| Directional pad or left stick, up and down | Your guesses in Concussion. |
| A | Type the letter that you chose. If you chose none: go on. In a vote: accept the word. |
| B | Take the last letter away. In a vote: do not accept the word. |
| X | Stop, in Build-A-Word. While you type: read what is there. |
| Y | Buy a letter, in Anagrams. |
| Left bumper | The left player's key. |
| Right bumper | The right player's key. |
| Left trigger | Read the display. |
| Right trigger | Store a secret, start, or go on. |
| Right stick, up and down | Choose one of these, and press the stick to do it: The score; The display as Alpha, Bravo, Charlie; A new scramble. After a round: the same letters or numbers again; Give up, in Anagrams. |

### The extended games

| Control | What it does |
| --- | --- |
| Directional pad or left stick, left and right, while you type | Choose a character to type. A types it. Type your answer. |
| Directional pad or left stick, up and down | Go through the words that you have found. |
| A | Type the letter that you chose. If you chose none: go on. In a vote: accept the word. |
| B | Take the last letter away. In a vote: do not accept the word. |
| X | Read what you have typed. |
| Y | A hint, which costs points. |
| Left bumper | Repeat the puzzle. |
| Right bumper | Score, combo and time. |
| Left trigger | The letters as Alpha, Bravo, Charlie. |
| Right trigger | Hand in your answer. Before and after a puzzle: go on. |
| Right stick, up and down | Choose one of these, and press the stick to do it: Give up this puzzle and hear the answer. |

### In every game

| Control | What it does |
| --- | --- |
| Start | Stop the game and open the game menu, or go on. |
| Back | What to do now. Press it again for the full help page. |
| Press the left stick | The last message again. |

### In the menus

| Control | What it does |
| --- | --- |
| Directional pad or left stick | Up and down choose a line. Hold it to go on. Left goes back. |
| A | Choose the line. |
| B | Go back. |
| X | The last message again. |
| Left and right bumper | The first and the last line. |
| Back | Help. |

The controller vibrates with what happens in the game, if it can. Controller
vibration, in Settings, turns that on or off.

## Updates and problem reports

If you installed this game by itself, it can look for a new version. Choose
Check for updates in the main menu. If there is one, you hear its number, and
you decide whether to install it. Your scores and settings stay. The game
looks by itself only if you turn on Look for updates at the start, in
Settings. Then it asks GitHub, where the game is published, and tells it
nothing about you.

If the game stops with an error or does not answer any more, it writes a
report. The next time you open the game, it asks what to do with it. You can
also choose Send a problem report in the Help menu. You can read the report,
save a copy, write an email with it, or delete it. Nothing is ever sent until
you send the email yourself.

The report tells what went wrong in the game, and the versions of the game, of
Windows and of your screen reader. Your name, your files and other personal
information are not in it. Open the log folder shows where the reports are.
Only the last five are kept.

If you play this game in LED Games, the lines for updates and reports are in
the Settings of LED Games instead. Game controllers, Controller vibration,
Sounds for blind players and the Opening announcement follow the Settings of
LED Games there, until you change one of them in this game.

## Settings

The game remembers your choices and high scores in
`%APPDATA%\LED Word Arcade`.

- Sounds for blind players: on or off. When off, a game has only the game
  sounds and no speech.
- Game sounds: on or off. These are all the other sounds in a game. When off,
  the sounds for blind players and the opening announcement do not change.
- Announcements: full, short or off
- Speakers: stereo or mono. All sounds come from the middle, so one ear or one
  speaker is enough.
- Say each typed letter: turn it off if your screen reader speaks keys itself.
- Spell with: letters, or Alpha, Bravo, Charlie, everywhere.
- Volumes: a master volume and one for each kind of sound. Each can be turned
  off.
- Display: brightness, high contrast, full screen. The window can be any size.
- Opening announcement: on, off, or play it now
- Try the sound device again: if it did not open at the start
- Restore the default settings: asks first

Settings change what you hear and see. They never make the game easier. Your
screen reader sets the volume of the speech.

## Menus

Use Up and Down Arrow or Tab, then Enter or Right Arrow. Left Arrow or Escape
goes back. The mouse also works, but is never needed. Leaving the window stops
the game. When you go on, three ticks count you in.

## Opening announcement

An announcer welcomes you each time the game starts. Any key skips it, and it
can be turned off or played again in Settings. The words are in
`assets/announcement.txt`. This makes `assets/welcome.wav` from them:

    uv run make_announcement.py

That uses Windows speech. To use a better voice, record the words and the last
line as two 16-bit WAV files:

    uv run make_announcement.py --voice words.wav --call shout.wav

The other sounds in it are made by `sounds.py`. There is no music. If the file
is missing, the game's own speech welcomes you.

## Build the Windows installer

    pwsh -File build.ps1

This compiles the game with PyInstaller, runs a self-test on the result and
makes `dist/LEDWordArcadeSetup-<version>.exe` with Inno Setup 6. The installer
needs no administrator password, and players do not need Python. If Inno Setup
is not in `C:\tools\Inno Setup 6`, change the path in `build.ps1`.

The game is made for Windows. The rules, sounds and picture should also work
on Linux and macOS, but that has not been tried.

## Make a release

1. Set the new version in `main.py` and `pyproject.toml`.
2. Add a part for it to the top of `CHANGELOG.md`.
3. Commit and push to `main`.
4. Run `pwsh -File release.ps1`.

This runs the tests, builds the installer, and publishes it on GitHub with the
changelog's part as the notes. You need the [GitHub command
line](https://cli.github.com/).

## Files

- `classic.py`: the rules of the eight games
- `handheld.py`: their keys, words and use of sounds
- `game.py`: the rules of the extended games, with no sound, picture or keys
- `words.py`: reads the word lists, finds ladders and words
- `assets/words/`: the word lists
- `engine.py`: the steady clock under the rules
- `gamemenu.py`: the main menu, with the games and their options
- `gamepad.py` and `gamepad_keys.py`: game controllers, the same in all LED
  games
- `main.py`: this game's keys, words and use of sounds
- `shell.py`: menus, speech, settings and the window
- `sounds.py` and `waves.py`: every sound, made from arithmetic
- `picture.py` and `panel.py`: the drawing
- `make_announcement.py`, `make_icon.py` and `make_help.py`: make the files in
  `assets`
- `tests/`: run with `uv run pytest`

More to read: [ARCHITECTURE.md](ARCHITECTURE.md), [RESEARCH.md](RESEARCH.md),
[TESTING.md](TESTING.md), [CHECKLIST.md](CHECKLIST.md),
[CHANGELOG.md](CHANGELOG.md) and [ANNOUNCEMENT.md](ANNOUNCEMENT.md).

## License and credits

Brain Baffler is open source under the [MIT License](LICENSE). It is by Ken
Perry and builds on [LED Baseball](https://github.com/krperry/led-baseball)
and [LED Football](https://github.com/krperry/mattal-football).

The installer also contains Python, pygame-ce (LGPL), numpy,
accessible_output2 and other libraries under their own licenses. Their texts
are in the `licenses` folder where the game is installed.

This is a fan-made game and is not connected with Mattel. It is new code that
follows the original's manual. It contains no part of the original program or
artwork.
