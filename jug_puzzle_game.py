from __future__ import annotations

import random
import tkinter as tk
from tkinter import messagebox
from dataclasses import dataclass
from typing import Dict, Tuple, List

PIXEL = 8
CANVAS_WIDTH = 640
CANVAS_HEIGHT = 420


@dataclass
class JugState:
    big: int = 0
    small: int = 0
    big_capacity: int = 5
    small_capacity: int = 3
    target: int = 4
    moves: int = 0

    def reset(self) -> None:
        self.big = 0
        self.small = 0
        self.moves = 0

    def act(self, action: str) -> Tuple[bool, str]:
        before = (self.big, self.small)
        if action == "fill_big":
            if self.big == self.big_capacity:
                return False, "The 5L jug is already full."
            self.big = self.big_capacity
        elif action == "fill_small":
            if self.small == self.small_capacity:
                return False, "The 3L jug is already full."
            self.small = self.small_capacity
        elif action == "empty_big":
            if self.big == 0:
                return False, "The 5L jug is already empty."
            self.big = 0
        elif action == "empty_small":
            if self.small == 0:
                return False, "The 3L jug is already empty."
            self.small = 0
        elif action == "pour_big_small":
            poured = self._pour("big")
            if poured == 0:
                return False, "Nothing can be poured."
        elif action == "pour_small_big":
            poured = self._pour("small")
            if poured == 0:
                return False, "Nothing can be poured."
        else:
            return False, "Unknown action."

        after = (self.big, self.small)
        if before != after:
            self.moves += 1
        if self.is_solved():
            return True, f"Measured 4 liters in {self.moves} moves!"
        return True, "Move noted. Keep experimenting."

    def is_solved(self) -> bool:
        return self.big == self.target or self.small == self.target

    def _pour(self, source: str) -> int:
        if source == "big":
            available = self.big
            space = self.small_capacity - self.small
            transfer = min(available, space)
            self.big -= transfer
            self.small += transfer
            return transfer
        available = self.small
        space = self.big_capacity - self.big
        transfer = min(available, space)
        self.small -= transfer
        self.big += transfer
        return transfer


class JugPuzzleApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Pixel Jug Riddle")
        self.resizable(False, False)
        self.configure(bg="#0f172a")

        self.state = JugState()
        self.canvas = tk.Canvas(
            self,
            width=CANVAS_WIDTH,
            height=CANVAS_HEIGHT,
            bg="#1e293b",
            highlightthickness=0,
        )
        self.canvas.pack(padx=20, pady=(20, 10))

        self.status_var = tk.StringVar(
            value="Measure exactly 4 liters using only the 5L and 3L jugs."
        )
        tk.Label(
            self,
            textvariable=self.status_var,
            fg="#e2e8f0",
            bg="#0f172a",
            wraplength=560,
            font=("Courier New", 12, "bold"),
        ).pack(pady=(0, 8))

        self.moves_var = tk.StringVar(value="Moves: 0")
        tk.Label(
            self,
            textvariable=self.moves_var,
            fg="#fbbf24",
            bg="#0f172a",
            font=("Courier New", 12, "bold"),
        ).pack()

        controls = tk.Frame(self, bg="#0f172a")
        controls.pack(pady=10)
        buttons = [
            ("Fill 5L", "fill_big"),
            ("Fill 3L", "fill_small"),
            ("Empty 5L", "empty_big"),
            ("Empty 3L", "empty_small"),
            ("5L → 3L", "pour_big_small"),
            ("3L → 5L", "pour_small_big"),
        ]
        for idx, (label, action) in enumerate(buttons):
            tk.Button(
                controls,
                text=label,
                command=lambda a=action: self.on_action(a),
                width=12,
                bg="#22d3ee" if "Fill" in label else "#38bdf8",
                fg="#0f172a",
            ).grid(row=idx // 2, column=idx % 2, padx=5, pady=3)

        tk.Button(
            self,
            text="Reset",
            command=self.on_reset,
            width=16,
            bg="#f97316",
            fg="#0f172a",
        ).pack(pady=(0, 10))

        tk.Label(
            self,
            text=(
                "Classic jug riddle: you can fill, empty, or pour between the two jugs. "
                "Find a way to leave exactly four liters in either jug."
            ),
            wraplength=560,
            fg="#94a3b8",
            bg="#0f172a",
            font=("Courier New", 10),
        ).pack(pady=(0, 10))

        self.raindrops = self._seed_raindrops()
        self.wave_phase = 0
        self.draw_scene()
        self.after(120, self.animate)

    def on_action(self, action: str) -> None:
        success, message = self.state.act(action)
        self.status_var.set(message)
        self.moves_var.set(f"Moves: {self.state.moves}")
        self.draw_scene()
        if success and self.state.is_solved():
            messagebox.showinfo("Success", message)

    def on_reset(self) -> None:
        self.state.reset()
        self.status_var.set("Measure exactly 4 liters using only the 5L and 3L jugs.")
        self.moves_var.set("Moves: 0")
        self.draw_scene()

    def draw_scene(self) -> None:
        self.canvas.delete("all")
        self._draw_background()
        self._draw_table()
        self._draw_jugs()

    def _draw_background(self) -> None:
        for i in range(40):
            ratio = i / 40
            color = self._mix_color("#0f172a", "#1d4ed8", ratio)
            self.canvas.create_rectangle(
                0,
                i * (CANVAS_HEIGHT // 40),
                CANVAS_WIDTH,
                (i + 1) * (CANVAS_HEIGHT // 40),
                outline="",
                fill=color,
            )
        for drop in self.raindrops:
            self.canvas.create_line(
                drop[0],
                drop[1],
                drop[0],
                drop[1] + 8,
                fill="#38bdf8",
            )

    def _draw_table(self) -> None:
        self.canvas.create_rectangle(
            0,
            CANVAS_HEIGHT - 120,
            CANVAS_WIDTH,
            CANVAS_HEIGHT,
            fill="#1b4332",
            outline="",
        )
        for x in range(0, CANVAS_WIDTH, 16):
            shade = "#2d6a4f" if (x // 16) % 2 == 0 else "#1b4332"
            self.canvas.create_rectangle(
                x,
                CANVAS_HEIGHT - 140,
                x + 16,
                CANVAS_HEIGHT - 120,
                fill=shade,
                outline=shade,
            )

    def _draw_jugs(self) -> None:
        self._draw_jug(180, CANVAS_HEIGHT - 200, self.state.big_capacity, self.state.big, label="5L")
        self._draw_jug(380, CANVAS_HEIGHT - 200, self.state.small_capacity, self.state.small, label="3L")

    def _draw_jug(self, x: int, y: int, capacity: int, filled: int, label: str) -> None:
        width = 80
        height = 160
        self.canvas.create_rectangle(x, y, x + width, y + height, outline="#94a3b8", width=3)
        unit_height = height / capacity
        for level in range(capacity):
            color = "#0ea5e9" if level < filled else "#0f172a"
            bottom = y + height - level * unit_height
            self.canvas.create_rectangle(
                x + 4,
                bottom - unit_height,
                x + width - 4,
                bottom,
                fill=color,
                outline=color,
            )
        self.canvas.create_text(
            x + width / 2,
            y - 20,
            text=f"{label}: {filled}L",
            fill="#f8fafc",
            font=("Courier New", 12, "bold"),
        )

    def animate(self) -> None:
        self.wave_phase = (self.wave_phase + 1) % 20
        for drop in self.raindrops:
            drop[1] += drop[2]
            if drop[1] > CANVAS_HEIGHT:
                drop[0] = random.randint(0, CANVAS_WIDTH)
                drop[1] = random.randint(-120, -10)
        self.draw_scene()
        if self.winfo_exists():
            self.after(120, self.animate)

    def _seed_raindrops(self) -> List[List[int]]:
        drops: List[List[int]] = []
        for _ in range(40):
            drops.append([
                random.randint(0, CANVAS_WIDTH),
                random.randint(-200, 0),
                random.randint(6, 12),
            ])
        return drops

    def _mix_color(self, a: str, b: str, t: float) -> str:
        t = max(0.0, min(1.0, t))
        ca = tuple(int(a[i : i + 2], 16) for i in (1, 3, 5))
        cb = tuple(int(b[i : i + 2], 16) for i in (1, 3, 5))
        blended = tuple(int(ca[i] + (cb[i] - ca[i]) * t) for i in range(3))
        return "#" + "".join(f"{value:02x}" for value in blended)


def main() -> None:
    app = JugPuzzleApp()
    app.mainloop()


if __name__ == "__main__":
    main()
