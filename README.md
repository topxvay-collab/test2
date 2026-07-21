# Snake Game

A classic Snake game written in **Python** using `tkinter` (part of the Python
standard library — no extra packages to install).

## Requirements

- Python 3 (tested on 3.14). `tkinter` ships with the standard CPython installer.

## Run

```bash
python snake.py
```

## Controls

On-screen buttons: **Start**, **Pause / Resume**, **Stop**.

| Key                    | Action              |
| ---------------------- | ------------------- |
| Arrow keys / W A S D   | Move the snake      |
| Space                  | Start / restart     |
| P                      | Pause / resume      |
| R                      | Restart             |
| Esc                    | Quit                |

The game starts on a **Start** screen — press **Start** (or Space) to play.
Use **Stop** to end the current round and return to the start screen.

## Rules

- Eat the red food to grow and score points.
- Avoid hitting the walls or your own body.
- Fill the whole board to win.
