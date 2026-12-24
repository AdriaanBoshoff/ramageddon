"""Renders every animation frame to art/raw/frames, then run pack.py. Usage: blender -b -P render.py [-- names...]"""
import sys, pathlib, json, inspect; HERE = pathlib.Path(__file__).parent; sys.path.insert(0, str(HERE))
from kit import *; import people, machines, parts, upgrades, house
ROOT = HERE.parents[1]; OUT = ROOT/"art/raw/frames"
WALK = {"walk": ("walk", 32, {}), "walk_d": ("walk", 32, {"hurt": 1}), "eat": ("attack", 12, {}), "eat_d": ("attack", 12, {"hurt": 1})}
def armor(**kw): return {k: (m, n, {**kw, **({"broken": 1} if h else {})}) for k, (m, n, h) in WALK.items()}
SPECIAL = {"special": ("special", 12, {})}
PART = {"idle": ("idle", 24, {}), "act": ("act", 8, {}), "idle_d": ("idle", 24, {"hurt": 1}), "act_d": ("act", 8, {"hurt": 1})}
WALL = {"idle": ("idle", 24, {}), "idle_d": ("idle", 24, {"hurt": 1}), "idle_w": ("idle", 24, {"wreck": 1})}
SCREEN = {"idle": ("idle", 24, {}), "act": ("act", 12, {})}
ONE = {"idle": ("idle", 1, {})}
# name: (function, canvas in world units, pixels per unit, camera tilt, animations {name: (mood, frames, options)})
SETS = {
    "investor": (people.investor, 2.9, 125, 12, WALK), "hardhat": (people.investor, 2.9, 125, 12, armor(hat=1)), "vault": (people.investor, 2.9, 125, 12, armor(door=1)),
    "crypto": (people.crypto, 2.9, 125, 12, WALK), "ceo": (people.ceo, 2.9, 125, 12, {**WALK, "air": ("air", 16, {})}),
    "jensen": (people.jensen, 3.4, 165, 12, {**WALK, **SPECIAL}), "tusk": (people.tusk, 3.4, 165, 12, {**WALK, **SPECIAL}), "zuck": (people.zuck, 3.4, 165, 12, {**WALK, **SPECIAL}),
    "bulldozer": (machines.bulldozer, 3.9, 125, 12, {"walk": ("attack", 16, {}), "walk_d": ("attack", 16, {"hurt": 1})}),
    "boss": (machines.boss, 5.3, 155, 12, {"walk": ("attack", 30, {}), "walk_d": ("attack", 30, {"hurt": 1}), "special": ("special", 12, {})}),
    **{n: (getattr(parts, n), 2.4, 140, 12, PART) for n in ("psu", "mouse", "aio", "gpu", "keyboard")},
    "heatsink": (parts.heatsink, 2.4, 140, 12, WALL),
    "bsod": (parts.bsod, 2.4, 140, 12, SCREEN), "energy": (parts.energy, 2.4, 140, 12, {"idle": ("idle", 24, {})}),
    **{f"{n}{k}": (getattr(upgrades, f"{n}{k}"), 2.8 if n == "gpu" else 2.4, 140, 12, PART) for n in ("psu", "mouse", "aio", "gpu", "keyboard") for k in (2, 3)},
    **{f"heatsink{k}": (getattr(upgrades, f"heatsink{k}"), 2.4, 140, 12, WALL) for k in (2, 3)}, **{f"bsod{k}": (getattr(upgrades, f"bsod{k}"), 2.4, 140, 12, SCREEN) for k in (2, 3)}, **{f"energy{k}": (getattr(upgrades, f"energy{k}"), 2.4, 140, 12, {"idle": ("idle", 24, {})}) for k in (2, 3)},
    "ram": (parts.ram, 2.6, 100, 12, {"idle": ("idle", 24, {}), "act": ("act", 12, {})}), "vacuum": (parts.vacuum, 3.2, 110, 34, {"idle": ("idle", 24, {}), "act": ("act", 8, {})}), "dock": (parts.dock, 3.2, 110, 34, ONE),
    "chute": (parts.chute, 2.4, 170, 12, ONE), **{n: (getattr(parts, n), 1.3, 140, 12, ONE) for n in ("volt", "plug", "keycap", "coolant", "click")},
}
low = lambda tilt, n="": .9 if tilt > 20 else .45 if n in ("boss", "bulldozer") else .12  # room below the feet
only = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
OUT.mkdir(parents=True, exist_ok=True); info = {}
for name, (fn, size, ppu, tilt, anims) in SETS.items():
    info[name] = {"ppu": ppu, "ox": size*ppu/2, "oy": size*ppu/2+(size/2-low(tilt, name))*math.cos(math.radians(tilt))*ppu, "anims": {k: v[1] for k, v in anims.items()}}
    if only and name not in only: continue
    for anim, (mood, count, opts) in anims.items():
        for i in range(count):
            reset(); fn(i/count, mood, **{k: bool(v) for k, v in opts.items()}); studio(size, size, round(size*ppu), tilt, low(tilt, name)); render(OUT/f"{name}-{anim}-{i:02}.png")
    print("DONE", name, flush=True)
(OUT/"info.json").write_text(json.dumps(info))
if not only or "board" in only: house.map(ROOT/"art/raw/frames/board.png"); print("DONE board", flush=True)
