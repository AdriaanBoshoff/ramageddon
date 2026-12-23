"""art/raw/img -> public/assets/img/*.webp + src/art.json. Run with ComfyUI's Python (needs Pillow, numpy, scipy)."""
import json, pathlib, sys
import xml.etree.ElementTree as ET
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage
ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW, OUT = ROOT/"art/raw/img", ROOT/"public/assets/img"
OUT.mkdir(parents=True, exist_ok=True)

# family -> (poses, height in pixels to save). Poses of a family share one crop, so swapping them never jumps.
FAM = {
    "psu": (["psu", "psu_b"], 260), "mouse": (["mouse", "mouse_b"], 260), "heatsink": (["heatsink", "heatsink_b", "heatsink_c"], 280),
    "bsod": (["bsod", "bsod_b"], 220), "aio": (["aio", "aio_b"], 260), "energy": (["energy"], 300), "gpu": (["gpu", "gpu_b"], 280), "keyboard": (["keyboard", "keyboard_b"], 280),
    "investor": (["investor", "investor_e", "hardhat", "hardhat_e", "vault", "vault_e"], 340), "crypto": (["crypto", "crypto_e"], 320),
    "ceo": (["ceo", "ceo_e", "ceo_air"], 340), "bulldozer": (["bulldozer"], 360), "jensen": (["jensen", "jensen_e", "jensen_s"], 480), "boss": (["boss", "boss_s"], 800),
    "chute": (["chute"], 320), "vacuum": (["vacuum"], 150), "volt": (["volt"], 180), "plug": (["plug"], 180),
    "coolant": (["coolant"], 90), "click": (["click"], 90),
}
FLIP = set()
CLEAR = {"ceo_air": (0, 165), "chute": (825, 1024)}  # rows to erase: a second canopy, a basket
# Cut-out rigs in raw pixels: hem = bottom edge of the jacket (polyline), hip = leg pivot, split = x between the legs.
RIG = json.loads((ROOT/"tools/rigs.json").read_text())

def cutout(name):
    im = Image.open(RAW/f"{name}.png").convert("RGB")
    m = np.asarray(Image.open(RAW/f"{name}_mask.png").convert("L")).astype(np.float32)/255
    if name in CLEAR: y0, y1 = CLEAR[name]; m[y0:y1] = 0
    # Keep only the main shapes, and pull the edge in slightly so no gray background shows.
    lab, n = ndimage.label(m > 0.3)
    if n > 1:
        sizes = ndimage.sum(m > 0.3, lab, range(1, n+1))
        keep = np.isin(lab, [i+1 for i, s in enumerate(sizes) if s > max(sizes)*0.004])
        m = m*ndimage.binary_dilation(keep, iterations=3)
    m = np.clip((ndimage.gaussian_filter(m, 1.2)-0.45)/0.5, 0, 1)
    # Bleed solid colors outward under the soft edge to remove halos.
    rgb = np.asarray(im).copy()
    idx = ndimage.distance_transform_edt(m < 0.98, return_distances=False, return_indices=True)
    edge = m < 0.98
    rgb[edge] = rgb[idx[0], idx[1]][edge]
    out = Image.fromarray(np.dstack([rgb, (m*255).astype(np.uint8)]), "RGBA")
    return out.transpose(Image.FLIP_LEFT_RIGHT) if name in FLIP else out

def split(im, rig):
    W, H = im.size
    a = np.asarray(im).copy()
    hem = np.interp(np.arange(W), [p[0] for p in rig["hem"]], [p[1] for p in rig["hem"]])[None, :]
    yy, xx = np.mgrid[0:H, 0:W]
    hx, hy = rig["hip"]; sx, sy = rig["split"]
    tx, ty = rig.get("top", rig["hip"])
    line = tx+(sx-tx)*np.clip((yy-ty)/max(1, sy-ty), 0, 1)
    arms = np.zeros((H, W), bool)  # hands that hang below the hem stay with the torso
    for x0, y0, x1, y1 in rig.get("arms", []): arms[y0:y1, x0:x1] = True
    if "disc" in rig:  # the vault door
        dx, dy, rx, ry = rig["disc"]; arms |= ((xx-dx)/rx)**2+((yy-dy)/ry)**2 < 1
    parts = {}
    torso = a.copy(); torso[..., 3] = np.where((yy <= hem) | arms, a[..., 3], 0); parts["torso"] = torso
    pad = 26*(yy < sy)
    r = rig.get("r", 95)
    legzone = (yy > hem+3) | (((xx-hx)**2+(yy-hy)**2) < r*r)
    for k, side in (("legF", xx <= line+pad), ("legB", (xx >= line-pad) | (yy <= hem))):
        leg = a.copy(); leg[..., 3] = np.where(side & legzone & ~arms & (yy > hy-r), a[..., 3], 0)
        # Above the hem the sheet shows jacket. Paint that hidden part with trouser color.
        hidden = (yy <= hem) & (leg[..., 3] > 0)
        leg[hidden, :3] = rig["cloth"]
        if k == "legB": leg[..., :3] = (leg[..., :3]*0.8).astype(np.uint8)
        parts[k] = leg
    return {k: Image.fromarray(v, "RGBA") for k, v in parts.items()}

meta = {}
only = sys.argv[1:]
for fam, (names, height) in FAM.items():
    if only and fam not in only: continue
    ims = {n: cutout(n) for n in names if (RAW/f"{n}.png").exists()}
    if not ims: print("missing", fam); continue
    base = ims[names[0]].getbbox()
    if fam == "boss" and "boss_s" in ims:
        # The model gave the pilot an extra arm in this pose, so keep his upper half from the normal one.
        cut = base[1]+round((base[3]-base[1])*0.255); W = ims["boss"].width
        ims["boss_s"].paste(Image.new("RGBA", (W, cut)), (0, 0)); ims["boss_s"].paste(ims["boss"].crop((0, 0, W, cut)), (0, 0))
    boxes = [i.getbbox() for i in ims.values()]
    cx = (base[0]+base[2])/2
    half = max(max(cx-b[0], b[2]-cx) for b in boxes)
    top, bottom = min(b[1] for b in boxes), max(b[3] for b in boxes) if fam not in ("ceo",) else base[3]
    box = (int(cx-half), top, int(cx+half)+1, bottom)
    k = height/(bottom-top)
    size = (round((box[2]-box[0])*k), height)
    def write(key, im, **extra):
        im.crop(box).resize(size, Image.LANCZOS).save(OUT/f"{key}.webp", quality=90, method=6)
        meta[key] = {"w": size[0], "h": size[1], **extra}
    for n, im in ims.items():
        rig = RIG.get(n)
        write(n, im, **({"hipX": round((rig["hip"][0]-box[0])*k), "hipY": round((rig["hip"][1]-top)*k)} if rig else {}))
        if rig:
            # Hard hat and vault use the investor's legs, so they only need a torso.
            for part, p in split(im, rig).items():
                if part == "torso" or n not in ("hardhat", "vault"): write(f"{n}_{part}", p)
for path in OUT.glob("*.svg"):
    svg = ET.parse(path).getroot()
    meta[path.stem] = {"w": int(svg.attrib["width"]), "h": int(svg.attrib["height"]), "svg": True}
for n in ("board", "title"):
    if only and n not in only: continue
    if (RAW/f"{n}.png").exists():
        im = Image.open(RAW/f"{n}.png").convert("RGB"); im.save(OUT/f"{n}.webp", quality=88, method=6); meta[n] = {"w": im.width, "h": im.height}
if only: meta = {**json.loads((ROOT/"src/art.json").read_text()), **meta}
(ROOT/"src/art.json").write_text(json.dumps(meta, indent=1))
print(len(meta), "images,", round(sum(f.stat().st_size for f in OUT.iterdir())/1e6, 1), "MB")
