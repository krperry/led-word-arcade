# Architecture

The design follows LED Baseball: a few flat files, with the rules apart from
everything else.

| File | Job | Knows about |
|---|---|---|
| `engine.py` | equal steps of time, and the list of events | nothing else |
| `game.py` | rules, times, chances | `engine.py` |
| `classic.py` | rules of the eight original games | `engine.py` |
| `handheld.py` | their keys, words and use of sounds | `classic.py`, `shell.py` |
| `waves.py` | tools for making sounds | nothing else |
| `sounds.py` | this game's sounds | `waves.py` |
| `panel.py` | lights, digits, menus and captions | nothing else |
| `picture.py` | this game's field | `game.py`, `panel.py` |
| `gamemenu.py` | the main menu: games and options by type | nothing else |
| `shell.py` | menus, speech, settings, sound channels, main loop | `sounds.py`, `panel.py` |
| `together.py` | what the game shares with the pack: settings, reports, updates |
| `crashlog.py`, `speech.py`, `dialog.py`, `updates.py` | the log, safe speech, questions with buttons, new versions |
| `main.py` | this game's keys, words, menus and use of sounds | all of them |

`engine.py`, `waves.py`, `panel.py` and `shell.py` are the same, apart from
small fixes, in LED Basketball, LED Sub Chase, LED Tank Battle, LED Bowling,
LED Auto Race and LED Golf. Each game has its own copy, so each stands alone.

## The two kinds of games

`App.original` is a `Handheld` while one of the eight original games is
played, and None otherwise. The methods of `App` that depend on the game ask
it first. The rest of this page is about the extended games, unless it says
otherwise.

Each original game is a class in `classic.py`. They share the same keys, so
`Handheld` calls the same methods for all of them, and a game ignores the keys
that it does not use.

## The game's state

    ready -> play -> next -> ready
      |       ^        |
      +> tell-+        +---> over

- `ready` and `next` wait without any clock.
- `tell` is only for the echo, while its row is told. Nothing can be typed.
- `play` is the only state where typing works and where the timer may run.

`Rules` holds everything a kind of round may change, and `LEVELS` holds the
numbers of each level.

## Puzzles

Each kind is a class with the same few methods: `guess()`, `hint()` and
`answer()`. A guess gives a short text for what happened, and the points. The
game adds the points, counts the combo, and sends events. The puzzles know
nothing about keys, sounds or players.

Every puzzle of a round is made at the start from one seed. The daily mix uses
the date as its seed.

A puzzle can always be solved:

- A ladder is chosen from the words that a search can reach, so a way is
  known. The hint looks for a shortest way from where the player is now.
- A scramble starts from its word.
- Target words are taken only where the common words give at least half as
  many again as the goal.

## The word lists

`accepted.txt` decides what counts. `ladders.txt`, `clues.txt` and
`targets.txt` hold the common words that puzzles are made of. A test checks
that every one of them is accepted. `tidy()` makes every word plain: small
letters, no accents, nothing else.

## Keys

Letters type, so the questions are on the F keys, and on Control with a
letter. `App.key()` takes Backspace before the shell does, but only while a
puzzle is open.

## Time

`update(seconds)` cuts time into steps of a hundredth of a second and calls
`tick()` for each. The rules never look at a clock, a key or a sound device.
So the same presses at the same steps with the same seed always give the same
game. A test plays one game at several frame rates and compares them.

The main loop uses `time.perf_counter`, runs several hundred times a second,
and never catches up by more than a tenth of a second. The picture is drawn at
most 60 times a second, and only when something has changed.

## Events

The rules add to `events` when something happens. `main.py` reads them after
each step. Events make sounds and words, and never change the rules. A test
plays the same game with sounds on, in mono and off, and checks that nothing
differs.

## Sound

Each kind of sound has its own channel. A new sound takes the place of the old
one in its channel, and nothing is ever queued, so no sound comes late. The
mixer's buffer is 256 samples, about 6 thousandths of a second. The delay of a
real sound card has not been measured.

`play(..., side=)` places a sound. In stereo that is a place between the ears.
In mono, `with_ticks()` adds ticks that can be counted.

If the sound device does not open, the game says so, goes on in silence and
offers to try again.

## Speech

`make_speaker()` is LED Football's, using accessible_output2. `announce()`
waits until a result's sounds are over. Questions are answered at once, and
`duck` makes the game softer while they are.

## Stopping

Losing the window, Escape and F1 open the game menu. No time passes there, and
held keys are let go. Going on counts in for just over a second.

## Settings and high scores

`PAGES` lists the menu pages and `OPTIONS` lists every choice with its values
and default. `GAMES` and `GAME_OPTIONS` are
listed by game type, and `gamemenu.py` puts those of the chosen type in the
menus. Settings and high scores are two JSON files. They are written to
a new file which then replaces the old one. Values that make no sense are
ignored when they are read.

## The picture and the help page

The picture is made of lights, seven-segment digits and simple shapes. Each
kind of thing has its own shape as well as its own colour. `assets/help.html`
is made from README.md and ACCESSIBILITY.md by `make_help.py`.
