from __future__ import annotations

import subprocess
import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import messagebox

PIXEL_FONT = ("Courier New", 12, "bold")
ROOT_DIR = Path(__file__).resolve().parent

PUZZLES = [
    {
        "name": "River Crossing",
        "script": "river_puzzle_game.py",
        "blurb": "Ferry the fox, rabbit, and cabbage without doom",
    },
    {
        "name": "Torch Bridge",
        "script": "bridge_puzzle_game.py",
        "blurb": "Beat the storm by managing torch handoffs",
    },
    {
        "name": "Water Jugs",
        "script": "jug_puzzle_game.py",
        "blurb": "Measure exactly four liters with 5L/3L jugs",
    },
]


class PuzzleLauncher(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Pixel Riddle Arcade")
        self.resizable(False, False)
        self.configure(bg="#030712")

        tk.Label(
            self,
            text="Pick a riddle—each opens in its own window. When you close it, you'll land back here.",
            fg="#e2e8f0",
            bg="#030712",
            font=PIXEL_FONT,
            wraplength=520,
            justify="center",
        ).pack(padx=20, pady=(20, 10))

        self.buttons: list[tk.Button] = []
        for puzzle in PUZZLES:
            btn = tk.Button(
                self,
                text=f"Play {puzzle['name']}",
                command=lambda p=puzzle: self.launch_puzzle(p),
                width=30,
                bg="#22d3ee",
                fg="#02101f",
                font=("Courier New", 12, "bold"),
                pady=4,
            )
            btn.pack(pady=4)
            tk.Label(
                self,
                text=puzzle["blurb"],
                fg="#94a3b8",
                bg="#030712",
                font=("Courier New", 10),
            ).pack(pady=(0, 6))
            self.buttons.append(btn)

        tk.Button(
            self,
            text="Quit Arcade",
            command=self.destroy,
            width=30,
            bg="#f97316",
            fg="#030712",
            font=("Courier New", 12, "bold"),
        ).pack(pady=(10, 20))

        self.status_var = tk.StringVar(value="Idle")
        tk.Label(
            self,
            textvariable=self.status_var,
            fg="#fbbf24",
            bg="#030712",
            font=("Courier New", 11),
        ).pack(pady=(0, 12))

    def launch_puzzle(self, puzzle: dict[str, str]) -> None:
        script_path = ROOT_DIR / puzzle["script"]
        if not script_path.exists():
            messagebox.showerror("Missing Script", f"Could not find {script_path.name}.")
            return

        for btn in self.buttons:
            btn.config(state="disabled")
        self.status_var.set(f"Running {puzzle['name']}...")

        def runner() -> None:
            try:
                subprocess.run([sys.executable, str(script_path)], check=False)
            except FileNotFoundError:
                message = "Python interpreter not found."
                self.after(0, lambda: messagebox.showerror("Launch failed", message))
            finally:
                self.after(0, self._reset_buttons)

        threading.Thread(target=runner, daemon=True).start()

    def _reset_buttons(self) -> None:
        for btn in self.buttons:
            btn.config(state="normal")
        self.status_var.set("Back at the arcade lobby.")


def main() -> None:
    app = PuzzleLauncher()
    app.mainloop()


if __name__ == "__main__":
    main()
