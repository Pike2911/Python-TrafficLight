import tkinter as tk
from enum import Enum, auto
from typing import Literal

GREEN_TIME  = 7
YELLOW_TIME = 3
RED_TIME    = 2
TICK_MS     = 1000

DARK   = "#333"
COLORS = {"red":"red", "yellow":"yellow", "green":"green", "off":DARK}

W, H   = 640, 480
ROAD_W = 180

Orientation = Literal["vertical", "horizontal"]

class Phase(Enum):
    GREEN  = auto()
    YELLOW = auto()
    RED    = auto()

class TrafficLight:
    def __init__(self, canvas: tk.Canvas, x: int, y: int,
                 orientation: Orientation = "vertical",
                 reverse_order: bool = False):
        self.canvas = canvas
        order = ["red", "yellow", "green"]
        if reverse_order:
            order = list(reversed(order))
        self.order = order

        self.lamps = []
        r = 14
        gap = 38
        for i in range(3):
            if orientation == "vertical":
                ox, oy = x, y + i * gap
            else:
                ox, oy = x + i * gap, y
            self.lamps.append(canvas.create_oval(ox-r, oy-r, ox+r, oy+r,
                                                 fill=DARK, outline="#111", width=2))

    def set(self, color: str | None):
        for i, logical in enumerate(self.order):
            fill = COLORS[color] if (color in COLORS and logical == color) else DARK
            self.canvas.itemconfig(self.lamps[i], fill=fill)

    def off(self): self.set(None)

def layout_lights(canvas: tk.Canvas) -> list[TrafficLight]:
    cx, cy = W/2, H/2
    pad = 40
    return [
        TrafficLight(canvas, cx - ROAD_W/2 - pad, cy - 60, "vertical"),
        TrafficLight(canvas, cx - 10,             cy - ROAD_W/2 - pad, "horizontal", reverse_order=True),
        TrafficLight(canvas, cx + ROAD_W/2 + pad, cy - 20, "vertical"),
        TrafficLight(canvas, cx - 60,             cy + ROAD_W/2 + pad, "horizontal"),
    ]

class Controller:
    """ควบคุมลอจิกสัญญาณไฟ (ไร้ global)"""
    def __init__(self, canvas: tk.Canvas, lights: list[TrafficLight], timer_text):
        self.canvas = canvas
        self.lights = lights
        self.timer_text = timer_text

        self.phase: Phase = Phase.GREEN
        self.active_idx: int = 0
        self.time_left: int = GREEN_TIME
        self.is_running: bool = True

    def _paint(self):
        if self.phase is Phase.GREEN:
            for i, tl in enumerate(self.lights):
                tl.set("green" if i == self.active_idx else "red")
        elif self.phase is Phase.YELLOW:
            for i, tl in enumerate(self.lights):
                tl.set("yellow" if i == self.active_idx else "red")
        else:
            for tl in self.lights:
                tl.set("red")

    def _update_timer_text(self):
        self.canvas.itemconfig(self.timer_text, text=f"{self.phase.name}: {self.time_left}")

    def tick(self):
        if not self.is_running:
            self.canvas.after(200, self.tick)
            return

        self._paint()
        self._update_timer_text()

        self.time_left -= 1
        if self.time_left <= 0:
            if self.phase is Phase.GREEN:
                self.phase = Phase.YELLOW
                self.time_left = YELLOW_TIME
            elif self.phase is Phase.YELLOW:
                self.phase = Phase.RED
                self.time_left = RED_TIME
            else:
                self.active_idx = (self.active_idx + 1) % len(self.lights)
                self.phase = Phase.GREEN
                self.time_left = GREEN_TIME

        self.canvas.after(TICK_MS, self.tick)

    def toggle(self):
        self.is_running = not self.is_running
        btn.config(text="START" if not self.is_running else "STOP")

    def reset(self):
        self.phase = Phase.GREEN
        self.active_idx = 0
        self.time_left = GREEN_TIME
        self.is_running = False
        self._paint()
        self._update_timer_text()

root = tk.Tk()
root.title("Traffic Light By Piaget")

canvas = tk.Canvas(root, width=W, height=H, bg="#ddd")
canvas.pack()

canvas.create_rectangle(0, H/2 - ROAD_W/2, W, H/2 + ROAD_W/2, fill="#bbb", outline="")
canvas.create_rectangle(W/2 - ROAD_W/2, 0, W/2 + ROAD_W/2, H, fill="#bbb", outline="")

lights = layout_lights(canvas)
for tl in lights: tl.set("red")

timer_text = canvas.create_text(60, 20, text="", font=("Arial", 12), fill="#111")

ctrl = Controller(canvas, lights, timer_text)

btn = tk.Button(root, text="STOP", command=ctrl.toggle)
btn.place(x=10, y=35)

root.bind("<space>", lambda e: ctrl.toggle())
root.bind("<r>",      lambda e: ctrl.reset())

ctrl.tick()
root.mainloop()
