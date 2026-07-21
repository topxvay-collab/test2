"""Snake game built with tkinter (Python standard library — no extra install).

Run:
    python snake.py

Controls:
    Arrow keys or W/A/S/D  - move
    Buttons: Start / Pause / Stop  (or keys below)
    Space                  - start / restart
    P                      - pause / resume
    S is used for movement; use the Stop button (or R to restart)
    R                      - restart
    Esc                    - quit
"""

import random
import tkinter as tk

# --- Settings ---------------------------------------------------------------
CELL_SIZE = 20          # pixel size of one grid cell
GRID_WIDTH = 30         # number of cells horizontally
GRID_HEIGHT = 20        # number of cells vertically
START_LENGTH = 3        # initial snake length
MOVE_DELAY_MS = 160     # time between moves (higher = slower)

BG_COLOR = "#1e1e2e"
GRID_COLOR = "#2a2a3c"
SNAKE_COLOR = "#a6e3a1"
SNAKE_HEAD_COLOR = "#94e2d5"
FOOD_COLOR = "#f38ba8"
TEXT_COLOR = "#cdd6f4"
PANEL_COLOR = "#181825"

CANVAS_WIDTH = CELL_SIZE * GRID_WIDTH
CANVAS_HEIGHT = CELL_SIZE * GRID_HEIGHT

# Game states.
IDLE = "idle"
RUNNING = "running"
PAUSED = "paused"
GAME_OVER = "game_over"

# Direction vectors in (dx, dy) grid units.
DIRECTIONS = {
    "Up": (0, -1),
    "Down": (0, 1),
    "Left": (-1, 0),
    "Right": (1, 0),
}
# Keyboard aliases -> direction name.
KEY_TO_DIRECTION = {
    "Up": "Up", "w": "Up", "W": "Up",
    "Down": "Down", "s": "Down", "S": "Down",
    "Left": "Left", "a": "Left", "A": "Left",
    "Right": "Right", "d": "Right", "D": "Right",
}
OPPOSITE = {"Up": "Down", "Down": "Up", "Left": "Right", "Right": "Left"}


class SnakeGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Snake")
        self.root.resizable(False, False)

        self.canvas = tk.Canvas(
            root,
            width=CANVAS_WIDTH,
            height=CANVAS_HEIGHT,
            bg=BG_COLOR,
            highlightthickness=0,
        )
        self.canvas.pack()

        # --- Control button bar ---------------------------------------------
        panel = tk.Frame(root, bg=PANEL_COLOR)
        panel.pack(fill="x")

        self.start_btn = tk.Button(
            panel, text="Start", width=10, command=self.on_start
        )
        self.pause_btn = tk.Button(
            panel, text="Pause", width=10, command=self.on_pause, state="disabled"
        )
        self.stop_btn = tk.Button(
            panel, text="Stop", width=10, command=self.on_stop, state="disabled"
        )
        self.start_btn.pack(side="left", padx=6, pady=6)
        self.pause_btn.pack(side="left", padx=6, pady=6)
        self.stop_btn.pack(side="left", padx=6, pady=6)

        self.root.bind("<Key>", self.on_key)

        self.after_id = None
        self.state = IDLE
        self.init_game_data()
        self.update_buttons()
        self.draw()

    # --- Game state ---------------------------------------------------------
    def init_game_data(self):
        start_x = GRID_WIDTH // 2
        start_y = GRID_HEIGHT // 2
        self.snake = [(start_x - i, start_y) for i in range(START_LENGTH)]
        self.direction = "Right"
        self.next_direction = "Right"
        self.food = self.spawn_food()
        self.score = 0

    def spawn_food(self):
        free_cells = {
            (x, y) for x in range(GRID_WIDTH) for y in range(GRID_HEIGHT)
        } - set(self.snake)
        if not free_cells:
            return None  # board full -> win.
        return random.choice(tuple(free_cells))

    def cancel_loop(self):
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None

    def schedule_loop(self):
        self.cancel_loop()
        self.after_id = self.root.after(MOVE_DELAY_MS, self.tick)

    # --- Button / control actions ------------------------------------------
    def on_start(self):
        # Start a fresh game from idle or game over.
        self.cancel_loop()
        self.init_game_data()
        self.state = RUNNING
        self.schedule_loop()
        self.update_buttons()
        self.draw()

    def on_pause(self):
        if self.state == RUNNING:
            self.state = PAUSED
            self.cancel_loop()
        elif self.state == PAUSED:
            self.state = RUNNING
            self.schedule_loop()
        self.update_buttons()
        self.draw()

    def on_stop(self):
        # Stop the current game and return to idle.
        self.cancel_loop()
        self.state = IDLE
        self.init_game_data()
        self.update_buttons()
        self.draw()

    def update_buttons(self):
        if self.state == IDLE:
            self.start_btn.config(text="Start", state="normal")
            self.pause_btn.config(text="Pause", state="disabled")
            self.stop_btn.config(state="disabled")
        elif self.state == RUNNING:
            self.start_btn.config(text="Start", state="disabled")
            self.pause_btn.config(text="Pause", state="normal")
            self.stop_btn.config(state="normal")
        elif self.state == PAUSED:
            self.start_btn.config(text="Start", state="disabled")
            self.pause_btn.config(text="Resume", state="normal")
            self.stop_btn.config(state="normal")
        elif self.state == GAME_OVER:
            self.start_btn.config(text="Restart", state="normal")
            self.pause_btn.config(text="Pause", state="disabled")
            self.stop_btn.config(state="normal")

    # --- Input --------------------------------------------------------------
    def on_key(self, event):
        key = event.keysym
        if key == "Escape":
            self.root.destroy()
            return
        if key == "space":
            if self.state in (IDLE, GAME_OVER):
                self.on_start()
            return
        if key in ("r", "R"):
            if self.state != IDLE:
                self.on_start()
            return
        if key in ("p", "P"):
            if self.state in (RUNNING, PAUSED):
                self.on_pause()
            return

        # Movement (only affects a running game).
        if self.state != RUNNING:
            return
        new_dir = KEY_TO_DIRECTION.get(key)
        if new_dir is None:
            return
        if new_dir != OPPOSITE[self.direction]:
            self.next_direction = new_dir

    # --- Main loop ----------------------------------------------------------
    def tick(self):
        if self.state != RUNNING:
            return
        self.after_id = self.root.after(MOVE_DELAY_MS, self.tick)

        self.direction = self.next_direction
        dx, dy = DIRECTIONS[self.direction]
        head_x, head_y = self.snake[0]
        new_head = (head_x + dx, head_y + dy)

        # Wall collision.
        if not (0 <= new_head[0] < GRID_WIDTH and 0 <= new_head[1] < GRID_HEIGHT):
            self.end_game()
            return

        # Self collision (tail moves away this step unless we just ate).
        will_grow = new_head == self.food
        body = self.snake if will_grow else self.snake[:-1]
        if new_head in body:
            self.end_game()
            return

        self.snake.insert(0, new_head)
        if will_grow:
            self.score += 1
            self.food = self.spawn_food()
            if self.food is None:  # board filled -> win.
                self.end_game()
                return
        else:
            self.snake.pop()

        self.draw()

    def end_game(self):
        self.cancel_loop()
        self.state = GAME_OVER
        self.update_buttons()
        self.draw()

    # --- Rendering ----------------------------------------------------------
    def draw_cell(self, x, y, color):
        x1 = x * CELL_SIZE
        y1 = y * CELL_SIZE
        self.canvas.create_rectangle(
            x1, y1, x1 + CELL_SIZE, y1 + CELL_SIZE, fill=color, outline=BG_COLOR
        )

    def draw(self):
        self.canvas.delete("all")

        for x in range(GRID_WIDTH):
            self.canvas.create_line(
                x * CELL_SIZE, 0, x * CELL_SIZE, CANVAS_HEIGHT, fill=GRID_COLOR
            )
        for y in range(GRID_HEIGHT):
            self.canvas.create_line(
                0, y * CELL_SIZE, CANVAS_WIDTH, y * CELL_SIZE, fill=GRID_COLOR
            )

        if self.food is not None:
            self.draw_cell(self.food[0], self.food[1], FOOD_COLOR)

        for i, (x, y) in enumerate(self.snake):
            color = SNAKE_HEAD_COLOR if i == 0 else SNAKE_COLOR
            self.draw_cell(x, y, color)

        self.canvas.create_text(
            8, 8, anchor="nw", fill=TEXT_COLOR,
            font=("Consolas", 12, "bold"), text=f"Score: {self.score}",
        )

        if self.state == IDLE:
            self.draw_center_text("SNAKE", "Press Start (or Space) to play")
        elif self.state == PAUSED:
            self.draw_center_text("PAUSED", "Press Resume or P to continue")
        elif self.state == GAME_OVER:
            won = self.food is None
            title = "YOU WIN!" if won else "GAME OVER"
            self.draw_center_text(title, f"Score: {self.score}   Press Restart or R")

    def draw_center_text(self, title, subtitle):
        cx, cy = CANVAS_WIDTH // 2, CANVAS_HEIGHT // 2
        self.canvas.create_text(
            cx, cy - 12, fill=TEXT_COLOR,
            font=("Consolas", 26, "bold"), text=title,
        )
        self.canvas.create_text(
            cx, cy + 20, fill=TEXT_COLOR,
            font=("Consolas", 13), text=subtitle,
        )


def main():
    root = tk.Tk()
    SnakeGame(root)
    root.mainloop()


if __name__ == "__main__":
    main()
