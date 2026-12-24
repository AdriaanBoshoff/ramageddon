"""Frames -> sprite sheets in public/assets/img, plus src/art.json. Needs Pillow. A character that doesn't fit one 4096 px sheet gets more."""
import json, pathlib
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parents[2]; F, OUT = ROOT/"art/raw/frames", ROOT/"public/assets/img"; MAX = 4096
info = json.loads((F/"info.json").read_text())
def pack(item):
    name, d = item; frames = {a: [Image.open(F/f"{name}-{a}-{i:02}.png").convert("RGBA") for i in range(n)] for a, n in d["anims"].items()}
    every = [i for v in frames.values() for i in v]; W, H = every[0].size; boxes = [i.getchannel("A").point(lambda v: 255 if v > 6 else 0).getbbox() for i in every]
    if any(b[0] == 0 or b[1] == 0 or b[2] == W or b[3] == H for b in boxes): print("CUT OFF at the canvas edge:", name)
    x0, y0, x1, y1 = max(0, min(b[0] for b in boxes)-2), max(0, min(b[1] for b in boxes)-2), min(W, max(b[2] for b in boxes)+2), min(H, max(b[3] for b in boxes)+2)
    w, h = x1-x0, y1-y0; cols = MAX//w; room = cols*(MAX//h); sheets, anims = [[]], {}
    for a, v in frames.items():
        if len(sheets[-1])+len(v) > room: sheets.append([])
        anims[a] = [len(sheets)-1, len(sheets[-1]), len(v)]; sheets[-1] += v
    size = 0
    for k, ims in enumerate(sheets):
        assert len(ims) <= room, name; c = min(cols, len(ims)); s = Image.new("RGBA", (c*w, -(-len(ims)//c)*h))
        for i, im in enumerate(ims): s.paste(im.crop((x0, y0, x1, y1)), (i % c*w, i//c*h))
        p = OUT/f"{name}_{k}.webp"; s.save(p, quality=88, method=4); size += p.stat().st_size
    return name, {"w": w, "h": h, "ppu": d["ppu"], "ox": round((d["ox"]-x0)/w, 4), "oy": round((d["oy"]-y0)/h, 4), "sheets": len(sheets), "anims": anims}, size
with ThreadPoolExecutor(6) as ex: done = list(ex.map(pack, info.items()))
Image.open(F/"board.png").convert("RGB").save(OUT/"board.webp", quality=90, method=6)
(ROOT/"src/art.json").write_text(json.dumps({n: m for n, m, _ in done}, indent=1)+"\n", newline="\n"); print(len(done), "characters and props,", round(sum(s for *_, s in done)/1e6, 1), "MB")
