"""Render a contact sheet of poses: blender -b -P try.py -- tusk:0:walk tusk:.5:attack:hurt ..."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent))
from kit import *; import people, machines, parts, upgrades
find = lambda n: next(getattr(m, n) for m in (people, machines, parts, upgrades) if hasattr(m, n))
out = pathlib.Path(__file__).resolve().parents[2]/"art/raw/code"
for i, a in enumerate(sys.argv[sys.argv.index("--")+1:]):
    n, phase, mood, *f = a.split(":")
    reset(); find(n)(float(phase), mood, **{k: True for k in f}); V = n in ('vacuum', 'dock', 'ram'); S = 2.7 if V or hasattr(people, n) else 4.6 if n == 'boss' else 3. if n == 'bulldozer' else 2.4 if hasattr(upgrades, n) and n[-1] in '23' else 2. if hasattr(parts, n) else 2.6; studio(S, S, 380, 34 if V and n != 'ram' else 12); render(out/f"try{i}.png")
