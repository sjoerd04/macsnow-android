import random, math
from kivy.app import App
from kivy.uix.widget import Widget
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, Ellipse, Line, RoundedRectangle, Triangle, PushMatrix, PopMatrix, Rotate, Translate, Scale

Window.clearcolor = (0.06, 0.10, 0.18, 1)
MAX_VLOER = 110.0

class MacSnowAndroid(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.w, self.h = Window.size
        self.step = 8
        self.cols = (self.w // self.step) + 2
        self.pile = [4.0] * self.cols
        self.puffs = []
        self.plow_active = False
        self.plow_x = -220.0
        self.beacon = 0.0
        self.flakes = []
        for _ in range(160):
            d = random.random()
            self.flakes.append({
                "x": random.uniform(0, self.w), "y": random.uniform(0, self.h * 1.4),
                "r": 3.0 + d * 8.0, "sy": 1.6 + d * 3.5, "dr": random.uniform(-0.5, 0.5),
                "sw": random.uniform(0, 6.28), "rot": random.uniform(0, 360),
                "rspd": random.uniform(-1.5, 1.5), "al": 0.45 + d * 0.55
            })
        Window.bind(on_resize=self.on_resize)
        Clock.schedule_interval(self.on_tick, 1.0 / 60.0)

    def on_resize(self, _, w, h):
        self.w, self.h = w, h
        self.cols = (self.w // self.step) + 2
        self.pile = [4.0] * self.cols

    def on_touch_down(self, touch):
        if touch.y < 140 and not self.plow_active:
            self.plow_active = True
            self.plow_x = -220.0
        else:
            self.puff(touch.x, touch.y, 6.5, 1.5)
        return True

    def puff(self, x, y, r, boost=1.0):
        for _ in range(4):
            ang = random.uniform(0.45, 2.69)
            spd = random.uniform(1.0, 2.8) * (r / 5.0) * boost
            self.puffs.append({
                "x": x, "y": y + 2, "vx": math.cos(ang) * spd,
                "vy": math.sin(ang) * spd, "r": random.uniform(1.8, 3.8), "l": 1.0
            })

    def on_tick(self, dt):
        self.beacon += 0.25
        if not self.plow_active and max(self.pile) >= MAX_VLOER:
            self.plow_active = True; self.plow_x = -220.0
        if self.plow_active:
            self.plow_x += 7.0
            bf, bb = self.plow_x + 195, self.plow_x + 135
            for i in range(self.cols):
                cx = i * self.step
                if bb <= cx <= bf and self.pile[i] > 5.0:
                    if random.random() < 0.85:
                        self.puff(bf, random.uniform(6, min(55.0, self.pile[i])), 6.5, 1.8)
                    self.pile[i] = 3.0
            if self.plow_x > self.w + 240:
                self.plow_active = False

        for f in self.flakes:
            f["y"] -= f["sy"]; f["sw"] += 0.025; f["rot"] += f["rspd"]
            f["x"] += math.sin(f["sw"]) * 0.6 + f["dr"]
            if f["x"] > self.w: f["x"] = 0
            elif f["x"] < 0: f["x"] = self.w
            col = max(0, min(self.cols - 1, int(f["x"] // self.step)))
            gy = self.pile[col]
            if f["y"] <= gy:
                self.puff(f["x"], gy, f["r"])
                if self.pile[col] < MAX_VLOER + 8:
                    for o in range(-4, 5):
                        idx = col + o
                        if 0 <= idx < self.cols:
                            self.pile[idx] += 3.2 * math.exp(-(o**2) / 5.0)
                f["y"] = self.h + random.uniform(10, 40)
                f["x"] = random.uniform(0, self.w)

        ap = []
        for p in self.puffs:
            p["x"] += p["vx"]; p["y"] += p["vy"]; p["vy"] -= 0.16; p["l"] -= 0.045
            if p["l"] > 0: ap.append(p)
        self.puffs = ap
        np = self.pile[:]
        for i in range(1, self.cols - 1):
            np[i] = (self.pile[i-1] + 2 * self.pile[i] + self.pile[i+1]) / 4.0
        self.pile = np
        self.draw()

    def draw(self):
        self.canvas.clear()
        with self.canvas:
            Color(0.95, 0.98, 1.0, 0.96)
            for i in range(self.cols - 1):
                x1, x2 = i * self.step, (i + 1) * self.step
                y1, y2 = self.pile[i], self.pile[i + 1]
                Triangle(points=[x1, 0, x1, y1, x2, y2])
                Triangle(points=[x1, 0, x2, y2, x2, 0])

            if self.plow_active:
                PushMatrix()
                Translate(self.plow_x, 0)
                Scale(1.4, 1.4, 1.0)
                Color(0.96, 0.58, 0.06, 1.0)
                RoundedRectangle(pos=(10, 20), size=(52, 28), radius=[4])
                Color(0.98, 0.68, 0.12, 1.0)
                RoundedRectangle(pos=(62, 20), size=(38, 38), radius=[6])
                Color(0.75, 0.90, 1.0, 0.95)
                RoundedRectangle(pos=(75, 35), size=(19, 17), radius=[3])
                Color(0.18, 0.20, 0.24, 1.0)
                RoundedRectangle(pos=(10, 12), size=(94, 8), radius=[2])
                gl1 = 0.35 + 0.65 * (0.5 + 0.5 * math.sin(self.beacon * 1.4))
                gl2 = 0.35 + 0.65 * (0.5 + 0.5 * math.sin(self.beacon * 1.4 + 3.14))
                for lx, gl in ((70, gl1), (86, gl2)):
                    Color(1.0, 0.52, 0.0, 1.0)
                    RoundedRectangle(pos=(lx, 61), size=(6, 6), radius=[2])
                    Color(1.0, 0.72, 0.15, 0.45 * gl)
                    Ellipse(pos=(lx - 15, 46), size=(36, 36))
                for wx in (27, 84):
                    Color(0.16, 0.17, 0.19, 1.0)
                    Ellipse(pos=(wx - 11, 0), size=(22, 22))
                    Color(0.75, 0.78, 0.82, 1.0)
                    Ellipse(pos=(wx - 5.5, 5.5), size=(11, 11))
                Color(0.88, 0.22, 0.10, 1.0)
                Triangle(points=[106, 16, 123, 38, 138, 0])
                Triangle(points=[106, 16, 138, 0, 122, 0])
                PopMatrix()

            for pf in self.puffs:
                Color(1.0, 1.0, 1.0, pf["l"] * 0.8)
                Ellipse(pos=(pf["x"] - pf["r"], pf["y"] - pf["r"]), size=(pf["r"] * 2, pf["r"] * 2))

            for f in self.flakes:
                r = f["r"]
                if r < 4.5:
                    Color(1.0, 1.0, 1.0, f["al"] * 0.85)
                    Ellipse(pos=(f["x"] - r * 0.85, f["y"] - r * 0.85), size=(r * 1.7, r * 1.7))
                else:
                    PushMatrix()
                    Translate(f["x"], f["y"])
                    Rotate(angle=f["rot"], origin=(0, 0))
                    Color(1.0, 1.0, 1.0, f["al"])
                    w = max(1.3, r * 0.18)
                    for _ in range(6):
                        Rotate(angle=60, origin=(0, 0))
                        Line(points=[0, 0, 0, r], width=w)
                        by, bl = r * 0.58, r * 0.34
                        Line(points=[0, by, -bl * 0.75, by + bl * 0.65], width=w)
                        Line(points=[0, by, bl * 0.75, by + bl * 0.65], width=w)
                    PopMatrix()

class MacSnowApp(App):
    def build(self):
        return MacSnowAndroid()

if __name__ == "__main__":
    MacSnowApp().run()
