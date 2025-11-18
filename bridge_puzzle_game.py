from __future__ import annotations

import math
import random
import tkinter as tk
from tkinter import messagebox
from dataclasses import dataclass, field
from typing import Dict, List, Tuple

LEFT = "left"
RIGHT = "right"
PEOPLE = (
    ("scout", "Scout", 1),
    ("runner", "Runner", 2),
    ("thinker", "Thinker", 5),
    ("guide", "Guide", 10),
)
SPRITES = {
    "scout": {
        "pixels": [
            "..11....",
            ".1111...",
            "..11....",
            "..22....",
            ".2332...",
            "..22....",
            ".2442...",
            ".2..2...",
        ],
        "palette": {"1": "#fde68a", "2": "#f97316", "3": "#22d3ee", "4": "#facc15"},
    },
    "runner": {
        "pixels": [
            "..11....",
            ".1111...",
            "..11....",
            "..22....",
            ".2552...",
            "..22....",
            ".2882...",
            ".2..2...",
        ],
        "palette": {"1": "#fecdd3", "2": "#db2777", "5": "#a855f7", "8": "#4c1d95"},
    },
    "thinker": {
        "pixels": [
            "..11....",
            ".1111...",
            "..11....",
            "..22....",
            ".2332...",
            "..22....",
            ".2442...",
            ".2..2...",
        ],
        "palette": {"1": "#fde68a", "2": "#0f172a", "3": "#06b6d4", "4": "#1d4ed8"},
    },
    "guide": {
        "pixels": [
            "..11....",
            ".1111...",
            "..11....",
            "..22....",
            ".2662...",
            "..22....",
            ".2442...",
            ".2..2...",
        ],
        "palette": {"1": "#fcd34d", "2": "#854d0e", "4": "#0f172a", "6": "#a3e635"},
    },
    "torch": {
        "pixels": [
            "...9....",
            "...9....",
            "...9....",
            "...8....",
            "...8....",
            "...7....",
            "...7....",
            ".../....",
        ],
        "palette": {"9": "#fcd34d", "8": "#fb923c", "7": "#78350f", "/": "#451a03"},
    },
}


@dataclass
class BridgeState:
    positions: Dict[str, str] = field(
        default_factory=lambda: {name: LEFT for name, *_ in PEOPLE}
    )
    torch_side: str = LEFT
    selection: List[str] = field(default_factory=list)
    time_elapsed: int = 0
    limit: int = 17

    def reset(self) -> None:
        self.positions = {name: LEFT for name, *_ in PEOPLE}
        self.torch_side = LEFT
        self.selection.clear()
        self.time_elapsed = 0

    def max_selection(self) -> int:
        return 2 if self.torch_side == LEFT else 1

    def toggle_person(self, name: str) -> Tuple[bool, str]:
        if name not in self.positions:
            return False, "Unknown adventurer."
        if self.positions[name] != self.torch_side:
            return False, "They are on the other side of the bridge."
        if name in self.selection:
            self.selection.remove(name)
            return True, f"{name.capitalize()} steps back to wait."
        if len(self.selection) >= self.max_selection():
            return False, "No more room on this march."
        self.selection.append(name)
        return True, f"{name.capitalize()} grips the torch strap."

    def make_move(self) -> Tuple[bool, str]:
        if not self.selection:
            return False, "Select who carries the torch next."
        if self.torch_side == LEFT and len(self.selection) > 2:
            return False, "Only two can cross at a time."
        if self.torch_side == RIGHT and len(self.selection) != 1:
            return False, "Send exactly one guide back with the torch."

        move_time = max(self._time_of(name) for name in self.selection)
        self.time_elapsed += move_time
        target_side = RIGHT if self.torch_side == LEFT else LEFT
        for name in self.selection:
            self.positions[name] = target_side
        self.torch_side = target_side
        self.selection.clear()

        if self.time_elapsed > self.limit:
            return False, f"Too late! {self.time_elapsed} minutes passed."
        if all(position == RIGHT for position in self.positions.values()):
            return True, f"Bridge cleared with {self.time_elapsed} minutes used!"
        return True, f"Torch now on the {self.torch_side} bank."

    def _time_of(self, name: str) -> int:
        for key, _, minutes in PEOPLE:
            if key == name:
                return minutes
        return 0


class BridgePuzzleApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Pixel Torch Riddle")
        self.resizable(False, False)
        self.configure(bg="#0b1120")

        self.state = BridgeState()
        self.hitboxes: Dict[str, Tuple[int, int, int, int]] = {}
        self.glow_phase = 0
        self.stars = self._seed_stars()

        self.canvas = tk.Canvas(
            self,
            width=900,
            height=480,
            bg="#020617",
            highlightthickness=0,
        )
        self.canvas.pack(padx=20, pady=(20, 10))
        self.canvas.bind("<Button-1>", self.on_canvas_click)

        self.status_var = tk.StringVar(
            value="Pick two travelers on the left to start the daring dash."
        )
        status_label = tk.Label(
            self,
            textvariable=self.status_var,
            fg="#cbd5f5",
            bg="#0b1120",
            font=("Courier New", 12, "bold"),
            wraplength=820,
        )
        status_label.pack(pady=(0, 8))

        self.timer_var = tk.StringVar(value="Time used: 0 / 17 minutes")
        tk.Label(
            self,
            textvariable=self.timer_var,
            fg="#fbbf24",
            bg="#0b1120",
            font=("Courier New", 12, "bold"),
        ).pack()

        controls = tk.Frame(self, bg="#0b1120")
        controls.pack(pady=10)
        tk.Button(
            controls,
            text="Send Torch",
            command=self.on_move,
            width=16,
            bg="#14b8a6",
            fg="#041421",
        ).grid(row=0, column=0, padx=5)
        tk.Button(
            controls,
            text="Reset",
            command=self.on_reset,
            width=16,
            bg="#eab308",
            fg="#041421",
        ).grid(row=0, column=1, padx=5)

        context = (
            "Four travelers must cross a rickety bridge with one torch. "
            "At most two cross while the torch is on the left; one must return with it when it is on the right. "
            "Beat the storm by finishing in 17 minutes or less."
        )
        tk.Label(
            self,
            text=context,
            wraplength=820,
            fg="#94a3b8",
            bg="#0b1120",
            font=("Courier New", 10),
        ).pack(pady=(0, 10))

        self.draw_scene()
        self.after(120, self.animate)

    # ---------- Events ----------
    def on_canvas_click(self, event: tk.Event) -> None:
        for name, bbox in self.hitboxes.items():
            if bbox[0] <= event.x <= bbox[2] and bbox[1] <= event.y <= bbox[3]:
                success, message = self.state.toggle_person(name)
                self.status_var.set(message)
                self.draw_scene()
                return

    def on_move(self) -> None:
        success, message = self.state.make_move()
        self.status_var.set(message)
        self.timer_var.set(
            f"Time used: {self.state.time_elapsed} / {self.state.limit} minutes"
        )
        self.draw_scene()
        if not success and self.state.time_elapsed > self.state.limit:
            messagebox.showerror("Storm Wins", message)
        elif success and all(pos == RIGHT for pos in self.state.positions.values()):
            messagebox.showinfo("Victory", message)

    def on_reset(self) -> None:
        self.state.reset()
        self.status_var.set("Pick two travelers on the left to start the daring dash.")
        self.timer_var.set("Time used: 0 / 17 minutes")
        self.draw_scene()

    # ---------- Rendering ----------
    def draw_scene(self) -> None:
        self.canvas.delete("all")
        self.hitboxes.clear()
        self._draw_background()
        self._draw_bridge()
        self._draw_people()
        self._draw_torch()

    def _draw_background(self) -> None:
        for i in range(30):
            ratio = i / 30
            color = self._mix_color("#020617", "#1e1b4b", ratio)
            self.canvas.create_rectangle(
                0,
                i * 6,
                900,
                (i + 1) * 6,
                fill=color,
                outline=color,
            )
        for star in self.stars:
            twinkle = (math.sin(self.glow_phase / 5 + star[2]) + 1) / 2
            color = self._mix_color("#1f2937", "#fcd34d", twinkle)
            self.canvas.create_rectangle(
                star[0],
                star[1],
                star[0] + 2,
                star[1] + 2,
                fill=color,
                outline=color,
            )

    def _draw_bridge(self) -> None:
        top = 260
        height = 60
        for x in range(40, 860, 16):
            shade = "#4b5563" if (x // 16) % 2 == 0 else "#6b7280"
            self.canvas.create_rectangle(x, top, x + 16, top + height, fill=shade, outline="#111827")
        self.canvas.create_polygon(0, top + height, 900, top + height, 900, 480, 0, 480, fill="#1b4332", outline="")
        self.canvas.create_polygon(0, top, 0, 0, 40, 0, 120, top, fill="#14532d", outline="")
        self.canvas.create_polygon(900, top, 900, 0, 860, 0, 780, top, fill="#14532d", outline="")

    def _draw_people(self) -> None:
        slots = {
            LEFT: [(120, 270), (180, 310), (80, 330), (220, 350)],
            RIGHT: [(680, 270), (740, 310), (780, 350), (640, 330)],
        }
        for key, label, _ in PEOPLE:
            side = self.state.positions[key]
            x, y = slots[side].pop()
            self._draw_sprite(key, x, y, selected=(key in self.state.selection))
            self.canvas.create_text(
                x + 20,
                y - 16,
                text=f"{label} ({self._time_of(key)}m)",
                fill="#f8fafc",
                font=("Courier New", 10),
            )

    def _draw_torch(self) -> None:
        y = 220
        x = 250 if self.state.torch_side == LEFT else 630
        self._draw_sprite("torch", x, y, selected=False)

    def _draw_sprite(self, name: str, x: int, y: int, selected: bool) -> None:
        sprite = SPRITES[name]
        pixels = sprite["pixels"]
        palette = sprite["palette"]
        height = len(pixels)
        width = len(pixels[0])
        for row in range(height):
            for col in range(width):
                key = pixels[row][col]
                if key == ".":
                    continue
                color = palette.get(key, "#000")
                size = 8
                self.canvas.create_rectangle(
                    x + col * size,
                    y + row * size,
                    x + (col + 1) * size,
                    y + (row + 1) * size,
                    fill=color,
                    outline=color,
                )
        bbox = (x, y, x + width * 8, y + height * 8)
        if name in self.state.positions:
            self.hitboxes[name] = bbox
        if selected:
            self.canvas.create_rectangle(*bbox, outline="#fbbf24", width=2)

    # ---------- Animation helpers ----------
    def animate(self) -> None:
        self.glow_phase = (self.glow_phase + 1) % 360
        for star in self.stars:
            star[0] += star[3]
            if star[0] > 900:
                star[0] = random.randint(-50, 0)
                star[1] = random.randint(10, 200)
        self.draw_scene()
        if self.winfo_exists():
            self.after(160, self.animate)

    def _mix_color(self, a: str, b: str, t: float) -> str:
        t = max(0.0, min(1.0, t))
        ca = tuple(int(a[i : i + 2], 16) for i in (1, 3, 5))
        cb = tuple(int(b[i : i + 2], 16) for i in (1, 3, 5))
        blended = tuple(int(ca[i] + (cb[i] - ca[i]) * t) for i in range(3))
        return "#" + "".join(f"{value:02x}" for value in blended)

    def _seed_stars(self) -> List[List[float]]:
        stars: List[List[float]] = []
        for _ in range(40):
            stars.append([
                random.randint(0, 900),
                random.randint(20, 200),
                random.random() * math.pi * 2,
                random.uniform(0.3, 0.8),
            ])
        return stars

    def _time_of(self, key: str) -> int:
        for name, _, minutes in PEOPLE:
            if name == key:
                return minutes
        return 0


def main() -> None:
    app = BridgePuzzleApp()
    app.mainloop()


if __name__ == "__main__":
    main()
