"""Contact sheet of raw or processed images: python tools/sheet.py out.png cols img..."""
import sys
from PIL import Image, ImageDraw
out, cols, files = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
S = 300; rows = -(-len(files)//cols)
sh = Image.new("RGB", (cols*S, rows*S), (90, 130, 90)); d = ImageDraw.Draw(sh)
for i, f in enumerate(files):
    im = Image.open(f).convert("RGBA"); im.thumbnail((S-4, S-4))
    x, y = i%cols*S, i//cols*S
    sh.paste(im, (x+(S-im.width)//2, y+S-im.height), im); d.text((x+4, y+4), f.replace("\\","/").split("/")[-1], fill="white")
sh.save(out)
