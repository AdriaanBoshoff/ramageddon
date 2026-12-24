"""The map: an open gamer bedroom on the left, the lawn, and the building site on the right.
Ground positions are given in screen pixels of the 1920x1080 game, so they line up with BOARD in views.ts."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent))
import random
from parts import *
EL = math.radians(52); BX, BY, CW, CH, COLS, ROWS = 550, 212, 130, 160, 9, 5
rnd = random.Random(5)
def G(x, y, z=0.): return Vector((x/100, -y/100/math.sin(EL), z))
D = lambda px: px/100/math.sin(EL)   # depth on the ground for a pixel height on screen

def noisy(a, b, scale, rough=.8):
    """A material that wanders between two colors."""
    m = bpy.data.materials.new("noisy"); m.use_nodes = True; t = m.node_tree; p = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED"); p.inputs["Roughness"].default_value = rough
    c, n, r = t.nodes.new("ShaderNodeTexCoord"), t.nodes.new("ShaderNodeTexNoise"), t.nodes.new("ShaderNodeValToRGB"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 5
    r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .35, .68; r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (*rgb(a), 1), (*rgb(b), 1)
    t.links.new(c.outputs["Object"], n.inputs["Vector"]); t.links.new(n.outputs["Fac"] if "Fac" in n.outputs else n.outputs[0], r.inputs["Fac"]); t.links.new(r.outputs["Color"], p.inputs["Base Color"]); return m

def slab(m, x0, y0, x1, y1, z0, z1, bevel=0.):
    a, b = G(x0, y0), G(x1, y1); return box(m, None, ((a.x+b.x)/2, (a.y+b.y)/2, (z0+z1)/2), (b.x-a.x, a.y-b.y, z1-z0), bevel=bevel)

def blades(m, spots, h):
    """Thousands of grass blades in a single mesh."""
    vs, fs = [], []
    for x, y in spots:
        p = G(x, y); a = rnd.uniform(0, 6.3); w, l = .018, h*rnd.uniform(.6, 1.2); i = len(vs); dx, dy = math.cos(a)*w, math.sin(a)*w; lean = rnd.uniform(-.05, .05)
        vs += [(p.x-dx, p.y-dy, 0), (p.x+dx, p.y+dy, 0), (p.x+lean, p.y+lean, l)]; fs.append((i, i+1, i+2))
    me = bpy.data.meshes.new("grass"); me.from_pydata(vs, [], fs); o = bpy.data.objects.new("grass", me); bpy.context.collection.objects.link(o); me.materials.append(m)

def bush(x, y, r):
    for i in range(9): a = rnd.uniform(0, 6.3); q = rnd.uniform(.2, .75)*r; ball(mat(rnd.choice(("2f8f34", "38a03c", "27802d", "46ad45")), .8), None, G(x, y)+Vector((q*math.cos(a), q*.7*math.sin(a), rnd.uniform(.25, .8)*r)), r*rnd.uniform(.42, .6))
def flower(x, y, c):
    p = G(x, y, .16); tube(mat("2f8f34", .8), None, [p-Vector((0, 0, .16)), p], .012)
    for k in range(5): a = k*1.257; ball(mat(c, .6), None, p+Vector((.05*math.cos(a), .05*math.sin(a), 0)), (.034, .034, .02))
    ball(mat("ffd23f", .5), None, p+Vector((0, 0, .015)), .026)

def lawn():
    slab(noisy("3c9233", "4fa83f", .9), 540, 150, 1760, 1130, -.3, 0)
    light, deep = noisy("5fb344", "6dbf4e", 1.3), noisy("51a53b", "5db145", 1.3); spots = ([], [])
    for r in range(ROWS):
        for c in range(COLS):
            x, y = BX+c*CW, BY+r*CH; k = (r+c) % 2; slab((light, deep)[k], x, y, x+CW, y+CH, 0, .012)
            spots[k].extend((x+rnd.uniform(0, CW), y+rnd.uniform(0, CH)) for _ in range(420))
    blades(mat("74c853", .8), spots[0], .085); blades(mat("59b041", .8), spots[1], .085)
    blades(mat("4aa63b", .8), [(rnd.uniform(545, 1755), rnd.choice((rnd.uniform(165, 212), rnd.uniform(1012, 1080)))) for _ in range(2600)], .12)
    for x in range(560, 1750, 34): prism(mat("f3f0e6", .6), None, [(-.13, 0), (.13, 0), (.13, .62), (0, .76), (-.13, .62)], .05, G(x, 176), bevel=.012)
    for z in (.2, .5): slab(mat("dcd8cb", .6), 545, 171, 1755, 175, z, z+.07)
    for x in range(590, 1760, 97): bush(x+rnd.uniform(-14, 14), 193, rnd.uniform(.26, .36))
    for x in range(575, 1760, 88): bush(x+rnd.uniform(-20, 20), 1066, rnd.uniform(.28, .4))
    for x in range(560, 1750, 41): flower(x+rnd.uniform(-12, 12), rnd.choice((204, 1034)), rnd.choice(("ff7eb6", "ffffff", "ffb03a", "b48cff")))

def site():
    slab(noisy("a87b4b", "c29560", 1.4, .95), 1748, 100, 1960, 1160, -.3, .02); slab(mat("b9bec4", .85), 1722, 100, 1750, 1160, -.3, .06, .02)
    for _ in range(46): ball(mat(rnd.choice(("8d8578", "a39a8b", "77695a")), .9), None, G(rnd.uniform(1762, 1915), rnd.uniform(170, 1075), .03), (rnd.uniform(.04, .13), rnd.uniform(.04, .1), rnd.uniform(.03, .08)))
    for s in (0, 62):
        for y in range(470, 1090, 17): slab(mat("8a6238", .95), 1790+s, y, 1816+s, y+8, .015, .035)
    for x, y in ((1768, 262), (1768, 582), (1775, 902), (1898, 740)):
        p = G(x, y); box(mat("e8641b", .5), None, p+Vector((0, 0, .04)), (.42, .42, .06), bevel=.02); lathe(mat("ff7a1f", .45), None, p, [(.17, .06), (.04, .72), (.01, .74)]); lathe(mat("ffffff", .5), None, p, [(.128, .28), (.094, .46)])
    # The threat: a billboard and a crane hook
    p = G(1846, 372); [box(mat("6b4a2b", .7), None, p+Vector((s*.5, 0, .45)), (.09, .09, .9), bevel=.01) for s in (1, -1)]; box(mat("1f2a44", .5), None, p+Vector((0, -.05, 1.2)), (1.42, .08, .98), (-14, 0, 0), .03)
    text("COMING\nSOON:\nDATA\nCENTER", p+Vector((0, -.12, 1.21)), .235, "ffd23f", (76, 0, 0))
    lathe(mat("8b6840", .95), None, G(1850, 1010), [(.72, 0), (.5, .3), (.2, .52), (.02, .6)])
    s = joint(None, G(1838, 985, .3), (-24, 10, 0)); limb(mat("7a4a20", .6), s, (0, 0, .3), (0, 0, 1.2), .035, .035); box(mat("c3ccd6", .3, .8), s, (0, 0, .16), (.3, .04, .4), bevel=.03); box(mat("7a4a20", .6), s, (0, 0, 1.24), (.24, .06, .06), bevel=.02)

def text(body, at, size, color, rot, glow=.4):
    c = bpy.data.curves.new("t", "FONT"); c.body = body; c.size = size; c.align_x, c.align_y = "CENTER", "CENTER"; c.extrude = .012; c.offset = .006; c.space_line = .82; o = bpy.data.objects.new("t", c); bpy.context.collection.objects.link(o); _put(o, mat(color, .4, glow=glow), at, rot)
def _put(o, m, at, rot): o.data.materials.append(m); o.location = at; o.rotation_euler = [math.radians(a) for a in rot]

def screen(j, at, w, h, turn, kind):
    s = joint(j, at, (-8, 0, turn)); box(mat("15181f", .4), s, (0, 0, h/2+.16), (w, .07, h), bevel=.03); box(mat("15181f", .4), s, (0, .05, .08), (.1, .06, .2), bevel=.01); box(mat("15181f", .4), s, (0, .03, .01), (.36, .24, .03), bevel=.012); z = h/2+.16
    base = {"game": "2a1a5e", "code": "101823", "chat": "2b2f3a"}[kind]; box(mat(base, .2, glow=.5), s, (0, -.032, z), (w-.07, .015, h-.07), bevel=.01)
    if kind == "game":
        ball(mat("ffb35c", glow=1.3), s, (.12, -.04, z+.05), (.1, .008, .1)); prism(mat("ff4fa0", glow=.8), s, [(-w/2+.05, -h/2+.05), (w/2-.05, -h/2+.05), (w/2-.05, -.06), (.2, .02), (.02, -.1), (-.2, .07), (-w/2+.05, -.05)], .01, (0, -.045, z), bevel=0); prism(mat("34e0ff", glow=.9), s, [(-w/2+.05, -h/2+.05), (w/2-.05, -h/2+.05), (w/2-.05, -.17), (.05, -.12), (-w/2+.05, -.18)], .01, (0, -.055, z), bevel=0)
    else:
        for i in range(6): l = rnd.uniform(.2, .8)*(w-.16); box(mat(rnd.choice(("5ef0a0", "ffcf5a", "6ab8ff", "ff7eb6")), glow=.9), s, (-(w-.16)/2+l/2, -.044, z+h/2-.1-i*(h-.14)/6), (l, .01, .03), bevel=0)

def room():
    # Floor boards, skirting, back wall and the low sill towards the garden
    for r in range(24):
        y = 236+r*36; x = -20-rnd.uniform(0, 120)
        while x < 524: w = rnd.uniform(120, 230); slab(mat(rnd.choice(("b47a45", "bd834c", "a86f3d", "c08a54")), .55), max(-20, x), y, min(524, x+w)-1.2, y+34.8, -.2, 0, .006); x += w
    slab(mat("5b4a86", .8), -20, 214, 548, 236, 0, 2.6); slab(mat("efe9dc", .5), -20, 236, 536, 239, 0, .16)
    slab(mat("c9553b", .8), 526, 214, 547, 1130, -.2, .1); 
    for y in range(218, 1100, 18): slab(mat(rnd.choice(("c9553b", "d4634a", "b94a33")), .8), 526, y, 547, y+15.5, .08, .16, .012)
    tube(mat("c45cff", glow=2.2), None, [G(-20, 239, .3), G(250, 239, .3), G(524, 239, .3)], .022)
    for x, w, c, t in ((345, 1.0, "ff5d73", "GG"), (455, .8, "2fd6c8", "RTX\nOFF")): p = G(x, 238, .86); box(mat("f4f1e8", .6), None, p, (w, .03, .82), bevel=.01); box(mat(c, .6), None, p+Vector((0, -.012, 0)), (w-.1, .03, .72), bevel=.01); text(t, p+Vector((0, -.04, 0)), .3, "ffffff", (90, 0, 0), .2)
    # Desk with three screens, keyboard, mouse, headset and the PC
    d = joint(None, G(160, 322)); wood = mat("6e4526", .45); box(wood, d, (0, 0, .78), (2.95, 1.0, .08), bevel=.025); [box(mat("20242c", .5), d, (s*1.36, 0, .38), (.08, .86, .76), bevel=.015) for s in (1, -1)]
    screen(d, (-.2, .2, .82), 1.0, .58, 0, "game"); screen(d, (-1.06, .1, .82), .74, .52, 24, "code"); screen(d, (.66, .1, .82), .74, .52, -24, "chat")
    box(mat("171b24", .7), d, (-.2, -.27, .826), (1.3, .4, .012), bevel=.005); box(mat("0e1015", .5), d, (-.3, -.27, .85), (.72, .24, .04), bevel=.012)
    for r in range(4):
        for c in range(13): box(mat(RAINBOW[(r+c) % 7], .4, glow=.6), d, (-.612+.052*c, -.185-.055*r, .877), (.042, .044, .025), bevel=.006)
    ball(mat("0e1015", .3), d, (.27, -.27, .85), (.055, .085, .035)); ball(mat("35f06a", glow=1.5), d, (.27, -.31, .883), (.012, .025, .008))
    lathe(mat("f4f6fa", .3), d, (-1.24, -.3, .82), [(.08, 0), (.09, .18), (.075, .18), (.07, .03)]); lathe(mat("4a2410", .3), d, (-1.24, -.3, .97), [(.074, 0), (.01, .004)])
    pc = joint(d, (1.2, .02, .82), (0, 0, -14)); box(mat("11141a", .3), pc, (0, 0, .44), (.42, .74, .88), bevel=.03); box(mat("2b3550", .08, glow=.25), pc, (-.215, 0, .46), (.01, .62, .72), bevel=.004)
    for k, c in enumerate(("ff5cc8", "7a6bff", "35c9ff")): tube(mat(c, glow=2), pc, [(.12*math.cos(q*math.pi/8), -.378, .18+.27*k+.115*math.sin(q*math.pi/8)) for q in range(17)], .014)
    # Chair, seen from behind
    c = joint(None, G(150, 474), (0, 0, 158)); blk, acc = mat("1a1e28", .5), mat("ff4d5e", .5)
    for k in range(5): a = joint(c, (0, 0, .1), (0, 0, 72*k)); limb(mat("2c313c", .4, .5), a, (0, 0, .03), (0, .38, -.02), .035, .025); ball(mat("0b0c0f", .5), a, (0, .4, -.05), .05)
    lathe(mat("8b95a3", .3, .8), c, (0, 0, .1), [(.04, 0), (.04, .38)]); box(blk, c, (0, 0, .54), (.66, .64, .16), bevel=.07); b = joint(c, (0, .3, .58), (-10, 0, 0)); box(blk, b, (0, .02, .48), (.6, .14, .98), bevel=.065)
    for s in (1, -1): box(acc, b, (s*.24, .0, .48), (.1, .17, .84), bevel=.045); box(blk, c, (s*.4, .02, .8), (.1, .4, .06), bevel=.025); limb(blk, c, (s*.38, .02, .56), (s*.4, .02, .78), .03, .03)
    box(acc, b, (0, -.06, .84), (.3, .08, .16), bevel=.035)
    # Rug with a pixel heart
    slab(mat("2b3a67", .95), 40, 560, 310, 726, 0, .025, .01); slab(mat("4a63b0", .95), 52, 568, 298, 718, .02, .034, .005)
    for r, row in enumerate(("0110110", "1111111", "1111111", "0111110", "0011100", "0001000")):
        for q, v in enumerate(row):
            if v == "1": slab(mat("ff5d73", .95), 126+q*14, 596+r*15, 139+q*14, 610+r*15, .03, .045)
    # Bean bag, console and controller
    ball(mat("35b0a4", .8), None, G(262, 640, .24), (.46, .42, .3)); ball(mat("2c988d", .8), None, G(268, 628, .46), (.32, .26, .2))
    g = joint(None, G(110, 688, .09), (24, 0, 24)); box(mat("f1f3f7", .35), g, (0, 0, 0), (.36, .2, .07), bevel=.034); [ball(mat("f1f3f7", .35), g, (s*.17, -.06, -.01), (.08, .14, .05)) for s in (1, -1)]; [ball(mat(c, .3, glow=.4), g, (x, z, .04), .022) for x, z, c in ((.12, .03, "35f06a"), (.16, 0, "ff4d5e"), (.08, 0, "35c9ff"))]; ball(mat("22262f", .4), g, (-.11, .01, .045), .034)
    # Bed
    a, z = G(16, 1066), G(296, 790); W, L = z.x-a.x, z.y-a.y; bed = joint(None, ((a.x+z.x)/2, (a.y+z.y)/2, 0)); box(mat("7c4f2b", .5), bed, (0, 0, .2), (W, L, .28), bevel=.04); box(mat("6e4526", .5), bed, (0, L/2+.02, .5), (W+.08, .12, 1.0), bevel=.05); box(mat("f4f1ea", .8), bed, (0, 0, .42), (W-.1, L-.1, .26), bevel=.1)
    for s in (1, -1): p = box(mat("ffffff", .8), bed, (s*.62, L/2-.42, .64), (1.02, .56, .2), (12, 0, s*4), .095)
    box(mat("6b4fd0", .85), bed, (0, -.42, .5), (W+.04, L-.94, .28), bevel=.12); box(mat("8d74ea", .85), bed, (0, L/2-.98, .57), (W+.05, .34, .2), bevel=.09)
    for i, (x, y) in enumerate(((-.9, -.3), (-.2, -.9), (.6, -.35), (1.0, -1.0), (-.8, -1.25), (.25, -.2))): prism(mat("ffd23f", .8), bed, [(v*.62, w*.62) for v, w in BOLT], .012, (x, y, .646), (-90, 0, 20*i), .002)
    # Shelf-side bits: fridge, plant, pizza, socks
    f = joint(None, G(372, 300)); 
    lathe(mat("e8643c", .7), None, G(330, 790), [(.13, 0), (.18, .3), (.15, .3)]); [tube(mat("3aa648", .7), None, [G(330, 790, .3), G(330, 790, .62)+Vector((.16*math.cos(k), .16*math.sin(k), 0)), G(330, 790, .58)+Vector((.36*math.cos(k), .36*math.sin(k), 0))], [.02, .05, .006]) for k in range(7)]
    z = joint(None, G(318, 520, .02), (0, 0, 18)); box(mat("d9a35f", .85), z, (0, 0, .03), (.56, .56, .06), bevel=.008); lathe(mat("f2b84a", .7), z, (0, 0, .06), [(.24, 0), (.24, .02), (.01, .024)]); [ball(mat("c8372d", .6), z, (.14*math.cos(k*1.3), .14*math.sin(k*1.3), .085), (.045, .045, .012)) for k in range(5)]
    for x, y in ((332, 930), (342, 975)): s = joint(None, G(x, y, .05), (0, 0, x)); box(mat("f1f3f7", .5), s, (0, 0, .03), (.15, .4, .1), bevel=.045); box(mat("ff4d5e", .5), s, (0, .06, .07), (.13, .2, .07), bevel=.03)
    # A motherboard runner on which the RAM slots stand
    slab(mat("1c5a3e", .6), 352, 246, 520, 1036, 0, .03, .01)
    for r in range(ROWS):
        y = BY+(r+.5)*CH
        for k in range(5): slab(mat("e2b84a", .4, .6), 360+k*7, y+48, 362+k*7, y+112 if r < 4 else y+78, .028, .034)
        for k in range(3): box(mat("15181f", .5), None, G(420+k*30, y+66, .05), (.18, .2, .06), bevel=.01)

def map(out, sprites=False):
    reset(); lawn(); site(); room(); studio(19.2, 10.8, 1080); sc = bpy.context.scene; sc.render.film_transparent = False; cam = sc.camera
    mid = G(960, 540); cam.location = mid+Vector((0, -math.cos(EL), math.sin(EL)))*30; cam.rotation_euler = (math.radians(90)-EL, 0, 0); cam.data.clip_end = 100; sc.eevee.taa_render_samples = 48; render(out)
if __name__ == "__main__": map(pathlib.Path(__file__).resolve().parents[2]/"art/raw/img/board.png")
