from __future__ import annotations

import math
import random
import tkinter as tk
from tkinter import messagebox
from typing import Dict, List, Tuple

from puzzle_logic import BOAT, ITEMS, LEFT, RIGHT, PuzzleState

PIXEL = 8
CANVAS_WIDTH = 900
CANVAS_HEIGHT = 480
SKY_HEIGHT = 160
RIVER_TOP = 160
RIVER_BOTTOM = 360

SPRITES = {
    "farmer": {
        "pixels": [
            "..11....",
            ".1111...",
            "..11....",
            "..22....",
            ".2332...",
            "..22....",
            ".3443...",
            ".4..4...",
        ],
        "palette": {
            "1": "#f4d6a0",
            "2": "#5d4630",
            "3": "#3b82f6",
            "4": "#2f5d31",
        },
    },
    "fox": {
        "pixels": [
            "..55....",
            ".5555...",
            "..55....",
            "..55....",
            ".5665...",
            "..66....",
            ".6776...",
            ".6..6...",
        ],
        "palette": {
            "5": "#f97316",
            "6": "#c2410c",
            "7": "#fde68a",
        },
    },
    "rabbit": {
        "pixels": [
            "..88....",
            ".8888...",
            "..88....",
            "..99....",
            ".8aa8...",
            "..aa....",
            ".abba...",
            ".a..a...",
        ],
        "palette": {
            "8": "#f8fafc",
            "9": "#94a3b8",
            "a": "#e2e8f0",
            "b": "#f87171",
        },
    },
    "cabbage": {
        "pixels": [
            "..cc....",
            ".cddc...",
            "cddddc..",
            "cddddd..",
            ".cddc...",
            "..cc....",
            "..cc....",
            "..cc....",
        ],
        "palette": {
            "c": "#22c55e",
            "d": "#15803d",
        },
    },
}


class RiverPuzzleApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Pixel River Crossing")
        self.resizable(False, False)
        self.configure(bg="#111827")

        self.state = PuzzleState()
        self.game_over = False
        self.hitboxes: Dict[str, Tuple[int, int, int, int]] = {}
        self.wave_offset = 0
        self.day_phase = 0.0
        self.clouds = self._seed_clouds()

        self.canvas = tk.Canvas(
            self,
            width=CANVAS_WIDTH,
            height=CANVAS_HEIGHT,
            bg="#7dd3fc",
            highlightthickness=0,
        )
        self.canvas.pack(padx=20, pady=(20, 10))
        self.canvas.bind("<Button-1>", self.on_canvas_click)

        self.status_var = tk.StringVar(value="Click characters to load or unload them, then press Sail.")
        status_label = tk.Label(
            self,
            textvariable=self.status_var,
            fg="#e2e8f0",
            bg="#111827",
            font=("Courier New", 12, "bold"),
        )
        status_label.pack(pady=(0, 10))

        context_text = (
            "A hungry fox, a jittery rabbit, and a prized cabbage must cross the tide. "
            "The farmer's tiny skiff fits only one companion at a time—keep the mismatched "
            "pairs apart or disaster strikes."
        )
        tk.Label(
            self,
            text=context_text,
            wraplength=660,
            justify="center",
            fg="#cbd5f5",
            bg="#111827",
            font=("Courier New", 10),
        ).pack(pady=(0, 10))

        controls = tk.Frame(self, bg="#111827")
        controls.pack()

        self.sail_button = tk.Button(
            controls, text="Sail", command=self.on_sail, width=12, bg="#0ea5e9", fg="#0f172a"
        )
        self.sail_button.grid(row=0, column=0, padx=5)

        self.reset_button = tk.Button(
            controls,
            text="Reset Puzzle",
            command=self.reset_game,
            width=12,
            bg="#eab308",
            fg="#0f172a",
        )
        self.reset_button.grid(row=0, column=1, padx=5)

        tk.Label(
            self,
            text="Unsafe pairs without the farmer: fox+rabbit or rabbit+cabbage.",
            fg="#94a3b8",
            bg="#111827",
            font=("Courier New", 10),
        ).pack(pady=(10, 0))

        self.draw_scene()
        self.after(120, self.animate)

    # ---------- Event handlers ----------
    def on_canvas_click(self, event: tk.Event) -> None:
        if self.game_over:
            messagebox.showinfo("Puzzle finished", "Press Reset to play again.")
            return

        for name, bbox in self.hitboxes.items():
            x1, y1, x2, y2 = bbox
            if x1 <= event.x <= x2 and y1 <= event.y <= y2:
                success, message = self.state.toggle_item(name)
                self.status_var.set(message)
                self.draw_scene()
                return

    def on_sail(self) -> None:
        if self.game_over:
            messagebox.showinfo("Puzzle finished", "Press Reset to restart.")
            return

        success, message = self.state.move_boat()
        self.status_var.set(message)
        self.game_over = self.state.is_solved() or (not success and "unsafe" in message.lower())
        self.draw_scene()
        if self.game_over and self.state.is_solved():
            messagebox.showinfo("Victory", "You solved the river crossing!")
        elif self.game_over:
            messagebox.showwarning("Game over", message)

    def reset_game(self) -> None:
        self.state.reset()
        self.game_over = False
        self.status_var.set("Everyone is waiting on the left bank.")
        self.draw_scene()

    # ---------- Rendering ----------
    def draw_scene(self) -> None:
        self.canvas.delete("all")
        self.hitboxes.clear()
        self._draw_background()
        self._draw_boat()
        self._draw_characters()

    def _draw_background(self) -> None:
        daylight = (math.sin(self.day_phase * 2 * math.pi - math.pi / 2) + 1) / 2
        self._draw_sky(daylight)
        self._draw_water()
        self._draw_banks()

    def _draw_sky(self, daylight: float) -> None:
        top_color = self._mix_color("#0f172a", "#bae6fd", daylight)
        bottom_color = self._mix_color("#111827", "#fef3c7", daylight)
        layers = 20
        for i in range(layers):
            ratio = i / max(1, layers - 1)
            color = self._mix_color(top_color, bottom_color, ratio)
            y1 = int((SKY_HEIGHT / layers) * i)
            y2 = int((SKY_HEIGHT / layers) * (i + 1))
            self.canvas.create_rectangle(0, y1, CANVAS_WIDTH, y2, fill=color, outline=color)
        self._draw_sun(daylight)
        self._draw_clouds()

    def _draw_sun(self, daylight: float) -> None:
        angle = self.day_phase * 2 * math.pi
        sun_x = (self.day_phase % 1.0) * CANVAS_WIDTH
        sun_y = 80 - math.sin(angle) * 45
        radius = 24
        color = self._mix_color("#cbd5f5", "#facc15", daylight)
        self.canvas.create_oval(
            sun_x - radius,
            sun_y - radius,
            sun_x + radius,
            sun_y + radius,
            fill=color,
            outline=color,
        )

    def _draw_clouds(self) -> None:
        for cloud in self.clouds:
            width = cloud["width"]
            height = cloud["height"]
            x = cloud["x"]
            y = cloud["y"]
            color = "#e2e8f0"
            for offset in range(0, width, PIXEL * 2):
                self.canvas.create_oval(
                    x + offset,
                    y,
                    x + offset + PIXEL * 3,
                    y + height,
                    fill=color,
                    outline=color,
                )

    def _draw_water(self) -> None:
        offset = self.wave_offset
        for x in range(0, CANVAS_WIDTH, PIXEL):
            for y in range(RIVER_TOP, RIVER_BOTTOM, PIXEL):
                checker = (x // PIXEL + y // PIXEL + offset) % 2
                color = "#0ea5e9" if checker else "#06b6d4"
                self.canvas.create_rectangle(x, y, x + PIXEL, y + PIXEL, fill=color, outline=color)

    def _draw_banks(self) -> None:
        bank_top = RIVER_TOP + PIXEL * 4
        for start in (0, CANVAS_WIDTH - 200):
            for x in range(start, start + 200, PIXEL):
                for y in range(bank_top, CANVAS_HEIGHT, PIXEL):
                    checker = (x // PIXEL + y // PIXEL) % 2
                    color = "#65a30d" if checker else "#4d7c0f"
                    self.canvas.create_rectangle(x, y, x + PIXEL, y + PIXEL, fill=color, outline=color)

    def _mix_color(self, hex_a: str, hex_b: str, t: float) -> str:
        t = max(0.0, min(1.0, t))
        a = tuple(int(hex_a[i : i + 2], 16) for i in (1, 3, 5))
        b = tuple(int(hex_b[i : i + 2], 16) for i in (1, 3, 5))
        blended = tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))
        return "#" + "".join(f"{value:02x}" for value in blended)

    def _seed_clouds(self) -> List[Dict[str, float]]:
        clouds: List[Dict[str, float]] = []
        for _ in range(4):
            clouds.append(
                {
                    "x": random.randint(-150, CANVAS_WIDTH),
                    "y": random.randint(10, 80),
                    "width": random.randint(40, 80),
                    "height": random.randint(16, 26),
                    "speed": random.uniform(0.5, 1.4),
                }
            )
        return clouds

    def _reset_cloud(self, cloud: Dict[str, float]) -> None:
        cloud.update(
            {
                "x": random.randint(-200, -40),
                "y": random.randint(10, 80),
                "width": random.randint(40, 80),
                "height": random.randint(16, 26),
                "speed": random.uniform(0.5, 1.4),
            }
        )

    def animate(self) -> None:
        self.wave_offset = (self.wave_offset + 1) % 6
        self.day_phase = (self.day_phase + 0.004) % 1.0
        for cloud in self.clouds:
            cloud["x"] += cloud["speed"]
            if cloud["x"] > CANVAS_WIDTH + cloud["width"]:
                self._reset_cloud(cloud)
        self.draw_scene()
        if self.winfo_exists():
            self.after(120, self.animate)

    def _draw_boat(self) -> None:
        boat_width = PIXEL * 14
        boat_height = PIXEL * 4
        offset_x = 260 if self.state.boat_side == LEFT else CANVAS_WIDTH - 260 - boat_width
        offset_y = RIVER_TOP + (RIVER_BOTTOM - RIVER_TOP) // 2 + PIXEL * 4

        for col in range(0, boat_width, PIXEL):
            shade = "#78350f" if (col // PIXEL) % 2 == 0 else "#92400e"
            self.canvas.create_rectangle(
                offset_x + col,
                offset_y,
                offset_x + col + PIXEL,
                offset_y + boat_height,
                fill=shade,
                outline="#451a03",
            )

        self.boat_slots = [
            (offset_x + PIXEL * 2, offset_y - PIXEL * 5),
            (offset_x + PIXEL * 7, offset_y - PIXEL * 5),
        ]

    def _draw_characters(self) -> None:
        bank_floor = RIVER_BOTTOM + 10
        left_slots = [
            (80, bank_floor),
            (80, bank_floor - 70),
            (150, bank_floor - 35),
            (150, bank_floor - 105),
        ]
        right_slots = [
            (CANVAS_WIDTH - 180, bank_floor),
            (CANVAS_WIDTH - 180, bank_floor - 70),
            (CANVAS_WIDTH - 110, bank_floor - 35),
            (CANVAS_WIDTH - 110, bank_floor - 105),
        ]
        left_idx = right_idx = boat_idx = 0

        for item in ITEMS:
            loc = self.state.positions[item]
            if loc == LEFT:
                x, y = left_slots[left_idx]
                left_idx += 1
            elif loc == RIGHT:
                x, y = right_slots[right_idx]
                right_idx += 1
            else:  # on the boat
                slot = self.boat_slots[min(boat_idx, len(self.boat_slots) - 1)]
                boat_idx += 1
                x, y = slot
            self._draw_sprite(item, x, y)

    def _draw_sprite(self, name: str, x: int, y: int) -> None:
        sprite = SPRITES[name]
        pixels = sprite["pixels"]
        palette = sprite["palette"]
        height = len(pixels)
        width = len(pixels[0]) if pixels else 0

        for row in range(height):
            for col in range(width):
                key = pixels[row][col]
                if key == ".":
                    continue
                color = palette.get(key, "#000000")
                x1 = x + col * PIXEL
                y1 = y + row * PIXEL
                self.canvas.create_rectangle(
                    x1,
                    y1,
                    x1 + PIXEL,
                    y1 + PIXEL,
                    fill=color,
                    outline=color,
                )

        bbox = (x, y, x + width * PIXEL, y + height * PIXEL)
        self.hitboxes[name] = bbox
        if name == "farmer":
            self._flag_farmer(x, y, width, height)

    def _flag_farmer(self, x: int, y: int, width: int, height: int) -> None:
        pad = 4
        rect_width = width * PIXEL
        rect_height = height * PIXEL
        self.canvas.create_rectangle(
            x - pad,
            y - pad,
            x + rect_width + pad,
            y + rect_height + pad,
            outline="#facc15",
            width=2,
        )
        self.canvas.create_text(
            x + rect_width / 2,
            y - 14,
            text="FARMER",
            fill="#facc15",
            font=("Courier New", 10, "bold"),
        )


def main() -> None:
    app = RiverPuzzleApp()
    app.mainloop()


if __name__ == "__main__":
    main()
