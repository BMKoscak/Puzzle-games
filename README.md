# Pixel Riddle Arcade

Hand-crafted pixel-art recreations of classic logic riddles, built with pure Tkinter and zero external assets. Animated skies, shimmering water, and playful character sprites keep each puzzle lively while you reason your way to safety. Authored by **The Benn**.

## Games Included

| Game | Riddle | Goal |
| --- | --- | --- |
| `puzzle_launcher.py` | Launcher | Choose any puzzle; each runs in its own window, then returns you to the lobby. |
| `river_puzzle_game.py` | Fox–Rabbit–Cabbage river crossing | Shuttle everyone across without leaving unsafe pairs alone. |
| `bridge_puzzle_game.py` | Bridge-and-torch night dash | Move four travelers across in ≤17 minutes with shared torch rules. |
| `jug_puzzle_game.py` | 5L/3L water jug challenge | Measure exactly 4 liters using only fills, pours, and dumps. |

Each game renders its own animated backdrop (moving water, drifting clouds, raindrops, twinkling stars) and uses click-or-button interactions that match the original riddle constraints.

## Requirements

- Python 3.10+
- Tkinter (ships with standard CPython installers on Linux, macOS, Windows; on some Linux distros install `python3-tk`)

Install the lone dependency file (mostly as a reminder) if you like:

```bash
python -m pip install -r requirements.txt
```

## Running the Games

Launch the arcade menu and pick a puzzle:

```bash
python puzzle_launcher.py
```

You can still run any puzzle directly:

```bash
# River crossing
python river_puzzle_game.py

# Torch bridge
python bridge_puzzle_game.py

# Water jugs
python jug_puzzle_game.py
```

All windows are self-contained; no network calls or external assets are required.

## Gameplay Highlights

### River Crossing
- Farmer sprite is outlined in gold and labeled so you always know who must sail.
- Click characters to load/unload them from the boat, then press **Sail** to move.
- Animated river stays between lush banks while the sky cycles through day and night.

### Torch Bridge
- Click travelers on the same side as the torch to queue them; **Send Torch** executes the move.
- Pairs move left→right, singles return right→left, and the timer enforces the 17-minute limit.
- Glow animations, parallax stars, and bridge planks build the nighttime tension.

### Water Jugs
- Use the buttons to fill, empty, or pour between the 5L and 3L jugs.
- Animated rain/water levels show the current measurement; hit exactly 4L to win.

## Tests

Logic-focused unit tests cover the river engine plus canonical solutions for the new riddles:

```bash
python -m unittest discover -s tests
```

## Project Structure

```
bridge_puzzle_game.py   # Torch bridge UI + logic
jug_puzzle_game.py      # Water jug UI + logic
puzzle_logic.py         # River puzzle logic shared by river UI
river_puzzle_game.py    # River UI with pixel animation
tests/                  # Unit tests for puzzle logic
README.md               # This guide
LICENSE                 # Use-it-if-you-credit-it terms
requirements.txt        # Tkinter reminder
```

## Author & License

Created by **The Benn**. Licensed under the terms in `LICENSE`: do whatever you like with the code as long as you credit the author.
