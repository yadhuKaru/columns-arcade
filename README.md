# Columns Arcade

A retro arcade puzzle game built with Python and pygame-ce. Arrange falling stacks of three jewels to match at least three of the same type in a row, column, or diagonal. Matches clear, the remaining jewels fall, and consecutive clears earn a chain multiplier.

## Run locally

Developed with Python 3.14 and pygame-ce 2.5.8.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python src/project5.py
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`.

## Controls

| Action | Keys |
| --- | --- |
| Move left / right | Left / Right arrows or A / D |
| Rotate jewel order | Space or Up arrow |
| Soft drop | Down arrow or S |
| Pause / resume | P |
| Restart | R |
| Quit | Q |

The next-piece preview helps you plan. Different jewel shapes and colors help distinguish pieces. The active stack changes outline color shortly before it freezes. Resize the window to change the board's display size.

## Code layout

- `src/columns_logic.py` handles grid rules, fallers, and matches.
- `src/columns_game_mechanics.py` connects the game rules to keyboard input, timing, and scoring.
- `src/columns_render.py` draws the board, HUD, jewels, and artwork.
- `src/project5.py` launches the game.

Originally developed as a UC Irvine ICS H32 project. The interface uses generated artwork for the title, controls, pause, and game-over panels.
