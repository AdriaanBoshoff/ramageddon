"""Level 2 and level 3 of every defender. Same faces and themes as parts.py, but each level is a different piece of hardware."""
from parts import *

WHITE, GOLD, STEEL = ("eef1f6", .3), ("f6b92c", .25, .75), ("b9c4d0", .22, .8)

def ring(m, parent, r, thick, at=(0, 0, 0), rot=(0, 0, 0)):
    """A closed hoop around Z."""
    j = joint(parent, at, rot); lathe(m, j, (0, 0, 0), [(r-thick, -thick), (r+thick, -thick), (r+thick, thick), (r-thick, thick), (r-thick, -thick)]); return j

def dot(h, m, az, el, r, lift=.006):
    """A round decal on a Head."""
    c = lambda a: math.sqrt(max(0, r*r-(a-az)**2)); h.patch(m, az-r, az+r, lambda a: el+c(a), lambda a: el-c(a), lift, n=12, k=2)

def zap(parent, a, b, seed, m=None, r=.016, wild=.09):
    """A lightning arc that jumps every frame."""
    a, b = Vector(a), Vector(b); pts = [a+(b-a)*i/5+Vector([math.sin(seed*(7+3*i)+k*2.1)*wild*(0 < i < 5) for k in range(3)]) for i in range(6)]
    for p, q in zip(pts, pts[1:]): limb(m or mat("bfe9ff", glow=2.4), parent, p, q, r, r)

def damage(b, phase, y, spots, top, ember=True):
    """Cracks on a flat front plus smoke. spots are (x, z) in units. On dark fronts the cracks glow, or nobody would see them."""
    cracks(b, [((x, y, z), (x+.09, y-.005, z-.1), (x, y-.005, z-.18), (x+.08, y-.005, z-.3)) for x, z in spots], .015, mat("ff8a3a", glow=1.2) if ember else None); smoke(b, top, phase, 3, "4a4c52", .9)

# ---------- Power supply ----------

def psu2(phase, mood, hurt=False):
    """Wide white twin-fan unit with capacitors on top."""
    act = mood == "act"; root = joint(None, rot=(0, 0, 28)); feet(root, .27); b = joint(root, (0, 0, .16)); case, dark, gold = mat(*WHITE), mat("2b313d", .4), mat("ffb21f", .3, glow=1.6 if act else .55)
    box(case, b, (0, 0, .45), (1.08, .52, .9), bevel=.1); box(dark, b, (0, -.03, .45), (.94, .5, .76), bevel=.07)
    for s in (1, -1): fan(b, (s*.235, -.295, .27), .165, s*phase*360/7, gold, mat(*STEEL), broken=2 if hurt and s > 0 else 0)
    f = Plate(b, (0, -.285, .65)); look(f, phase, hurt, z=2, x=13, r=.105, happy=act); grin(f, -10, W=10, deep=9 if act else 6, hurt=hurt)
    for s in (1, -1):
        lathe(mat("2f6fe0", .3), b, (s*.33, .02, .9), [(.13, 0), (.14, .03), (.14, .26), (.12, .3)]); lathe(mat(*STEEL), b, (s*.33, .02, 1.195), [(.115, 0), (.11, .02)]); lathe(mat("ffe02e", .3, glow=1.4 if act else .5), b, (s*.33, .02, 1.0), [(.143, 0), (.143, .05)])
    prism(mat("ffe02e", .25, glow=1.2 if act else .5), b, BOLT, .11, (0, 0, 1.3+.04*SIN(phase)), (0, 6*SIN(phase), 12), .02)
    if act: zap(b, (-.33, 0, 1.24), (-.05, 0, 1.3), phase*8); zap(b, (.33, 0, 1.24), (.05, 0, 1.3), phase*8+2)
    for i, c in enumerate(("f2c12c", "2f9be8", "f4f6fa")): tube(mat(c, .5), b, [(-.5, .1*i-.08, .62-.12*i), (-.7-.02*i, .1*i-.1, .5-.06*i), (-.68, .1*i-.12, .12)], .035)
    stub(b, (.52, -.02, .46), (.66, -.1, .4 if not act else .6), (.7, -.16, .54 if not act else .88), mat("ffd23f", .4))
    if hurt: damage(b, phase, -.29, ((-.42, .88), (.34, .6)), (.12, 0, .95))

def psu3(phase, mood, hurt=False):
    """A fusion reactor: a plasma core in a cage, spinning gold hoops and a tesla coil."""
    act = mood == "act"; pulse = .5+.5*SIN(phase*2); root = joint(None, rot=(0, 0, 26)); feet(root, .27, m=mat(*GOLD)); b = joint(root, (0, 0, .14)); black, gold = mat(*BLACK), mat(*GOLD); core = mat("ffd83a", glow=2.6 if act else 1.5)
    lathe(black, b, (0, 0, 0), [(.42, 0), (.5, .06), (.5, .46), (.4, .54)], n=8, rot=(0, 0, 22.5)); lathe(gold, b, (0, 0, .43), [(.515, 0), (.515, .06)], n=8, rot=(0, 0, 22.5)); lathe(gold, b, (0, 0, .03), [(.5, 0), (.515, .03), (.515, .06)], n=8, rot=(0, 0, 22.5))
    box(mat("2b313d", .4), b, (0, -.42, .27), (.62, .12, .4), bevel=.05); f = Plate(b, (0, -.485, .3)); look(f, phase, hurt, z=1, x=13, r=.105, happy=act, angle=6); grin(f, -10, W=10, deep=8 if act else 5, hurt=hurt)
    ball(core, b, (0, 0, .82), .15+.03*pulse+(.03 if act else 0)); ball(mat("fff6c8", glow=3), b, (0, -.05, .82), .08+.02*pulse)
    for i in range(4): a = math.radians(45+90*i); limb(gold, b, (.35*math.cos(a), .35*math.sin(a), .5), (.35*math.cos(a), .35*math.sin(a), 1.12), .035, .035)
    for k, (r, t) in enumerate(((.24, 62), (.27, -58))): ring(mat("ffcf4a", .25, .5, .4), b, r, .014, (0, 0, .82), (t, 0, 360*phase*(1 if k else -1)/2))
    lathe(black, b, (0, 0, 1.1), [(.4, 0), (.42, .04), (.38, .12), (.16, .16)], n=8, rot=(0, 0, 22.5)); lathe(gold, b, (0, 0, 1.12), [(.43, 0), (.43, .035)], n=8, rot=(0, 0, 22.5))
    for i in range(4): lathe(mat("c9713a", .3, .8), b, (0, 0, 1.25+.045*i), [(.1-.012*i, 0), (.1-.012*i, .03)])
    ball(mat(*STEEL), b, (0, 0, 1.5), (.13, .13, .1))
    for i in range(4 if act else 2): a = i*1.9+math.floor(phase*8)*1.3; zap(b, (0, 0, 1.5), (.38*math.cos(a), .3*math.sin(a)-.05, 1.2+.1*(i % 2)), phase*24+i, wild=.05)
    for s in (1, -1): stub(b, (s*.48, -.04, .32), (s*.62, -.12, .26 if not act else .42), (s*.64, -.18, .4 if not act else .72), gold)
    if hurt: smoke(b, (.2, 0, 1.2), phase, 3, "4a4c52", .9); cracks(b, [[(x, -.49, z), (x+.05, -.495, z-.05), (x, -.495, z-.1)] for x, z in ((-.29, .16), (.23, .46))]+[[(-.43, -.27, .4), (-.38, -.33, .32), (-.43, -.28, .22), (-.37, -.34, .12)]], .014, mat("ff8a3a", glow=1.2)); limb(mat(*GOLD), b, (.2, -.36, .56), (.34, -.4, .78), .035, .02)

# ---------- Mouse ----------

def mouse_tail(b, phase, m):
    tube(mat(*RUBBER), b, [(-.05, .28, .22), (-.1, .46, .16), (-.16, .56, .36), (-.12, .48, .56+.03*SIN(phase)), (-.1, .6, .66+.03*SIN(phase))], .032); box(m, b, (-.09, .66, .7+.03*SIN(phase)), (.12, .14, .06), (40, 0, 0), .01)

def mouse_eyes(h, phase, hurt, skin, brow, el=14, r=.105):
    for s in (1, -1): h.eye(s*24, el, r, (0, 0), 0 if hurt else .34, skin, closed=blink(phase)); h.line(brow, [(s*8, el+9 if not hurt else el+16), (s*24, el+16), (s*41, el+19 if not hurt else el+11)], [.024, .034, .018], .02)

def mouse2(phase, mood, hurt=False):
    """A light honeycomb shell with two cannons that fire in turn."""
    act = mood == "act"; k = math.sin(math.pi*phase) if act else 0; root = joint(None, rot=(0, 0, 42)); feet(root, .21, m=mat("2b313d", .5)); b = joint(root, (0, .06*k, .14), (6*k, 0, 0)); green = mat("35f06a", .3, glow=1.6); dark = mat("20242c", .4); h = Head(mat(*WHITE), b, (0, 0, .56), (.47, .34, .56))
    for s in (1, -1): h.patch(dark, min(s*4, s*84), max(s*4, s*84), lambda a: 82, lambda a: 42-abs(a)*.1, .012)
    for row, el in enumerate((26, 8, -10, -28)):
        for i in range(4): a = 62+16*i+(8 if row % 2 else 0); [dot(h, mat("2f8f55", .5, glow=.3), s*a, el, 5.6) for s in (1, -1)]
    lathe(green, h.j, h.at(0, 57, -.05)+Vector((-.05, 0, 0)), [(.105, 0), (.105, .1)], (0, 90, 0)); mouse_eyes(h, phase, hurt, mat("cfd6e0", .4), dark)
    for s in (1, -1):
        kick = math.sin(math.pi*min(1, max(0, phase*2-(s < 0)))) if act else 0; c = joint(h.j, (s*.155, -.24+.08*kick, -.1)); lathe(mat(*STEEL), c, (0, 0, 0), [(.105, 0), (.085, .1), (.085, .3), (.115, .32), (.115, .4), (.075, .4)], (90, 0, 0)); lathe(green, c, (0, -.15, 0), [(.09, 0), (.09, .03)], (90, 0, 0)); lathe(mat("35f06a" if act else "0a0b0d", glow=2 if act else 0), c, (0, -.37, 0), [(.076, 0), (.076, .033)], (90, 0, 0))
        if kick > .3: ball(mat("9dffb8", glow=2.2), c, (0, -.46, 0), .11*kick)
    box(mat("2b313d", .4), h.j, (0, -.2, -.1), (.46, .16, .15), bevel=.05); mouse_tail(b, phase, mat(*STEEL))
    if hurt: cracks(h.j, ([h.at(a, e, .008) for a, e in ((44, 40), (36, 30), (50, 20), (42, 4))], [h.at(a, e, .014) for a, e in ((-30, 66), (-18, 54), (-34, 46))])); plaster(h, 52, -8); smoke(b, (.1, .1, 1.1), phase, 3, "4a4c52", .8)

def mouse3(phase, mood, hurt=False):
    """Gold armour, fins and a spinning gatling gun fed by a belt of clicks."""
    act = mood == "act"; k = abs(math.sin(math.pi*phase*2)) if act else 0; root = joint(None, rot=(0, 0, 42)); feet(root, .23, m=mat(*GOLD)); b = joint(root, (0, .04*k, .15), (4*k, 0, 0)); black, gold, green = mat(*BLACK), mat(*GOLD), mat("35f06a", .3, glow=1.8); h = Head(black, b, (0, 0, .58), (.5, .37, .58))
    for s in (1, -1):
        h.patch(gold, min(s*7, s*80), max(s*7, s*80), lambda a: 80, lambda a: 45-abs(a)*.14, .03); h.patch(gold, min(s*58, s*118), max(s*58, s*118), lambda a: 24, lambda a: -34+abs(abs(a)-88)*.5, .03)
        h.line(green, [(s*62, 30), (s*90, 30), (s*116, 28)], .016, .02)
        prism(gold, joint(h.j, (s*.44, .16, .28), (0, s*26, s*-20)), [(-.05, -.12), (.1, -.1), (.04, .4), (-.03, .3)], .05); prism(green, joint(h.j, (s*.44, .13, .28), (0, s*26, s*-20)), [(-.01, -.04), (.04, -.03), (.02, .24), (-.01, .2)], .04)
    lathe(green, h.j, h.at(0, 60, -.04)+Vector((-.05, 0, 0)), [(.12, 0), (.12, .1)], (0, 90, 0)); mouse_eyes(h, phase, hurt, mat("39404d", .4), gold, 15, .11)
    c = joint(h.j, (0, -.24+.05*k, -.12)); lathe(gold, c, (0, 0, 0), [(.2, 0), (.21, .04), (.21, .14), (.17, .17)], (90, 0, 0)); spin = joint(c, (0, -.15, 0), (0, 360*phase/(6 if not act else 1), 0))
    for i in range(6): a = math.pi*i/3; lathe(mat(*STEEL), spin, (.105*math.cos(a), 0, .105*math.sin(a)), [(.045, 0), (.045, .36), (.03, .36)], (90, 0, 0)); lathe(mat("35f06a" if act else "0a0b0d", glow=2 if act else 0), spin, (.105*math.cos(a), -.35, .105*math.sin(a)), [(.031, 0), (.031, .015)], (90, 0, 0))
    for y in (-.12, -.29): lathe(gold, spin, (0, y, 0), [(.16, 0), (.165, .015), (.165, .04), (.16, .05)], (90, 0, 0))
    if act and k > .3: ball(mat("9dffb8", glow=2.4), c, (0, -.58, 0), (.15*k, .1*k, .15*k))
    for i in range(7): q = (i+(phase*3 % 1 if act else 0))/7; ball(green, b, (.24+.3*math.sin(math.pi*q), -.3+.5*q, .42-.16*math.sin(math.pi*q)), .042)
    mouse_tail(b, phase, gold)
    if hurt: cracks(h.j, ([h.at(a, e, .034) for a, e in ((44, 72), (36, 60), (50, 52), (42, 42))], [h.at(a, e, .008) for a, e in ((-46, 14), (-38, 0), (-50, -10), (-40, -24))]), .015); plaster(h, 50, -6); smoke(b, (.1, .1, 1.15), phase, 3, "4a4c52", .9)

# ---------- Heatsink ----------

def wall_hurt(b, y, hurt, wreck, phase, w, top):
    if hurt or wreck: cracks(b, [((s*w, y, z), (s*(w-.09), y-.005, z-.12), (s*w, y-.005, z-.2), (s*(w-.07), y-.005, z-.36)) for s, z in ((-1, 1.02), (1, .66))], .018); j = joint(b, (.2, y-.01, top), (0, -28, 0)); box(mat("e9bf8f", .7), j, (0, 0, 0), (.22, .02, .08), bevel=.008); box(mat("fbe3c4", .7), j, (0, -.004, 0), (.07, .022, .076), bevel=.004)
    if wreck: cracks(b, (((.12, y, top), (.04, y-.005, top-.1), (.13, y-.005, top-.18)), ((-w+.03, y, .4), (-w+.12, y-.005, .28), (-w+.02, y-.005, .18))), .02); smoke(b, (.2, 0, 1.25), phase, 4, "4a4c52", 1.)

def heatsink2(phase, mood, hurt=False, wreck=False):
    """A nickel twin tower with a fan between the towers and a steel bumper that jams bulldozers."""
    bad = hurt or wreck; root = joint(None, rot=(0, 0, 20)); feet(root, .28, m=mat("5a6472", .35, .7)); b = joint(root, (0, 0, .14)); fin, blue, steel = mat("dfe6ee", .2, .8), mat("3c86d8", .3, .5), mat(*STEEL)
    for t, y in enumerate((.02, .42)):
        for i in range(16):
            if bad and t == 0 and i in ((4, 11, 13) if wreck else (12,)): continue
            box(fin, b, ((((i*13) % 5)-2)*.012*(2 if wreck else 1 if hurt else 0), y, .14+.074*i), (1.16, .3, .03), (0, (((i*37) % 11)-5)*(1.4 if wreck else .6 if hurt else 0), 0), .008)
    for x in (-.44, -.15, .15, .44): tube(mat("c9713a", .28, .8), b, [(x, .02, 1.2), (x, .06, 1.4), (x, .22, 1.46), (x, .38, 1.4), (x, .42, 1.2)], .036)
    box(blue, b, (0, .22, .7), (1.0, .12, 1.0), bevel=.03); box(mat("46505e", .3, .6), b, (0, -.2, .74), (.82, .16, .86), bevel=.07)
    f = Plate(b, (0, -.285, .84)); look(f, phase, wreck, z=1, r=.12, x=15, angle=10, lid=.36, skin=mat("5a6676", .4, .5), brow=mat("1f252e", .5), iris="1c3a66", eye_x=.05); grin(f, -16, W=12, deep=4 if not bad else 6, curve=-3)
    bar = joint(b, (0, -.36, .3), (0, 7 if wreck else 0, 0)); box(steel, bar, (0, 0, 0), (1.3, .14, .26), bevel=.06)
    for i in range(6): prism(mat("f2b81f" if i % 2 else "17191e", .45), bar, [(-.6+.2*i, -.09), (-.4+.2*i, -.09), (-.36+.2*i, .09), (-.56+.2*i, .09)] if i < 5 else [(.4, -.09), (.6, -.09), (.6, .09), (.44, .09)], .02, (0, -.072, 0), bevel=.002)
    for s in (1, -1): box(steel, b, (s*.46, -.22, .3), (.12, .3, .14), bevel=.03); lathe(mat("ff9a2e", .3, glow=.9), bar, (s*.58, -.06, .13), [(.05, 0), (.05, .06), (.02, .08)])
    wall_hurt(b, -.29, hurt, wreck, phase, .36, 1.1)

def heatsink3(phase, mood, hurt=False, wreck=False):
    """A fortress: black armour, gold pipes, battlements and a studded gate with a glowing keyhole."""
    bad = hurt or wreck; root = joint(None, rot=(0, 0, 20)); feet(root, .32, m=mat(*GOLD)); b = joint(root, (0, 0, .13)); black, plate, gold = mat("262b35", .35, .4), mat("3a4250", .35, .5), mat(*GOLD)
    box(black, b, (0, .1, .62), (1.14, .6, 1.2), bevel=.04)
    for i in range(12): box(plate, b, (0, .1, .12+.095*i), (1.2, .54, .035), bevel=.008)
    for s in (1, -1):
        lathe(black, b, (s*.56, -.1, 0), [(.21, 0), (.21, .06), (.18, .1), (.18, 1.2), (.23, 1.28), (.23, 1.4)], n=24)
        for z in (.1, .62, 1.24): lathe(gold, b, (s*.56, -.1, z), [(.19 if z < 1 else .225, 0), (.2 if z < 1 else .238, .02), (.2 if z < 1 else .238, .06)], n=24)
        for i in range(6):
            a = math.pi*i/3
            if not (wreck and s > 0 and i in (3, 4, 5)): box(black, b, (s*.56+.17*math.cos(a), -.1+.17*math.sin(a), 1.44), (.12, .1, .14), (0, 0, math.degrees(a)+90), .015)
        box(mat("ff7a2a", glow=1.4), b, (s*.56, -.285, .95), (.05, .03, .2), bevel=.012); box(mat("ff7a2a", glow=1.4), b, (s*.56, -.285, .4), (.05, .03, .16), bevel=.012)
    for i, x in enumerate((-.24, 0, .24)):
        if not (wreck and i == 1): box(plate, b, (x, -.1, 1.32), (.16, .2, .2), bevel=.02)
    box(plate, b, (0, -.24, .66), (.78, .14, 1.12), bevel=.06); prism(gold, b, [(-.37, .14), (.37, .14), (.37, .19), (-.37, .19)], .04, (0, -.31, 0)); prism(gold, b, [(-.37, 1.13), (.37, 1.13), (.37, 1.18), (-.37, 1.18)], .04, (0, -.31, 0))
    f = Plate(b, (0, -.315, .9)); look(f, phase, wreck, z=1, r=.12, x=15, angle=12, lid=.4, skin=mat("4a5464", .4, .5), brow=gold, iris="b3470f", eye_x=.05); grin(f, -16, W=12, deep=5, curve=-4)
    shield = joint(b, (0, -.36, .38), (0, 9 if wreck else 0, 0)); prism(gold, shield, [(-.25, .22), (.25, .22), (.25, -.02), (0, -.26), (-.25, -.02)], .08, bevel=.025); prism(black, shield, [(-.2, .175), (.2, .175), (.2, 0), (0, -.2), (-.2, 0)], .1, bevel=.012)
    fan(shield, (0, -.045, .02), .12, phase*360/7*(0 if wreck else 1), mat("ff7a2a", .3, glow=.8), gold, broken=3 if wreck else 1 if hurt else 0)
    for x in (-.32, .32):
        for z in (.28, .5, .72, 1.04): ball(gold, b, (x, -.315, z), (.03, .025, .03))
    wall_hurt(b, -.322, hurt, wreck, phase, .3, 1.08)

# ---------- Blue screen ----------

def sad(f, on, scale=1., m=None):
    white = m or mat("ffffff", glow=1.2); k = scale
    if on:
        for s in (1, -1): ball(white, f.j, (s*.17*k, 0, .1*k), (.045*k, .014, .075*k)); f.line(white, [(s*9*k, 24*k), (s*17*k, 25*k), (s*25*k, 20*k)], .014)
        f.line(white, [(-16*k, -16*k), (-8*k, -8*k), (0, -6*k), (8*k, -8*k), (16*k, -16*k)], .02)
    else:
        for s in (1, -1): f.line(mat("566072", glow=.2), [(s*24*k, 8*k), (s*17*k, 4*k), (s*10*k, 8*k)], .015)
        f.line(mat("566072", glow=.2), [(5*k*math.cos(q*math.pi/6), -11*k+5*k*math.sin(q*math.pi/6)) for q in range(13)], .013)

def snore(b, phase, x, z0):
    for i in range(2):
        q = (phase+i/2) % 1; z = .07+.05*q; x0 = x+.1*q; h = z0+.32*q; tube(mat("9fd0ff", glow=.8), b, [(x0, -.12, h+z), (x0+z*1.3, -.12, h+z), (x0, -.12, h-z*.3), (x0+z*1.3, -.12, h-z*.3)], .013)

def siren(b, at, on, phase, r=1.):
    lathe(mat("4a5262", .4, .6), b, at, [(.12*r, 0), (.12*r, .05)]); lathe(mat("ff2a1f" if on else "6e1c1a", .2, glow=.3+2*(.5+.5*SIN(phase)) if on else 0), b, (at[0], at[1], at[2]+.05), [(.095*r, 0), (.09*r, .08), (.05*r, .14), (.005, .155)])

def bsod2(phase, mood, hurt=False):
    """An ultrawide in a hazard-striped frame, with two sirens."""
    on = mood == "act"; root = joint(None, rot=(0, 0, 20)); case = mat(*BLACK); lathe(mat(*STEEL), root, (0, 0, 0), [(.44, .01), (.46, .05), (.38, .1), (.15, .14), (.12, .3)], squash=.75); b = joint(root, (0, 0, .24), (-6, 0, 1.5*SIN(phase) if on else 0))
    box(case, b, (0, .02, .44), (1.42, .22, .86), bevel=.07)
    for z in (.05, .83):
        for i in range(9): x = -.66+.148*i; prism(mat("f2b81f" if i % 2 else "17191e", .45, glow=.35 if on and i % 2 else 0), b, [(x, z-.045), (x+.148, z-.045), (x+.178 if i < 8 else x+.148, z+.045), (x+.03 if i else x, z+.045)], .03, (0, -.1, 0), bevel=.002)
    box(mat("1a6cf0" if on else "10141c", .25, glow=.9 if on else 0), b, (0, -.085, .44), (1.26, .03, .6), bevel=.04); f = Plate(b, (-.2 if on else 0, -.106, .46)); sad(f, on)
    if on:
        for i, w in enumerate((.3, .22, .34, .16)): box(mat("dfeaff", glow=1), b, (.2+w/2, -.104, .6-.1*i), (w, .012, .035), bevel=.004)
    else: snore(b, phase, .56, 1.14)
    for s in (1, -1): siren(b, (s*.5, 0, .87), on, phase+(.5 if s < 0 else 0))

def bsod3(phase, mood, hurt=False):
    """Three screens and a reboot arrow that turns: this one comes back after a crash."""
    on = mood == "act"; root = joint(None, rot=(0, 0, 18)); case, gold = mat(*BLACK), mat(*GOLD); lathe(gold, root, (0, 0, 0), [(.46, .01), (.48, .05), (.4, .1), (.16, .14), (.13, .3)], squash=.75); b = joint(root, (0, 0, .24), (-5, 0, 1.2*SIN(phase) if on else 0)); blue = mat("1a6cf0" if on else "10141c", .25, glow=.9 if on else 0); red = mat("e0262e" if on else "151016", .25, glow=.8 if on else 0)
    for s in (1, -1):
        w = joint(b, (s*.4, .0, .42), (0, 0, s*34)); box(case, w, (s*.28, 0, 0), (.6, .14, .66), bevel=.05); box(gold, w, (s*.28, 0, -.335), (.5, .12, .03), bevel=.01); box(red, w, (s*.28, -.066, .01), (.5, .02, .52), bevel=.03)
        g = Plate(w, (s*.28, -.08, .02))
        if on: prism(mat("fff3d8", glow=1.3), g.j, [(-.15, -.13), (.15, -.13), (0, .16)], .012, bevel=.004); prism(red, g.j, [(-.02, .06), (.02, .06), (.012, -.04), (-.012, -.04)], .02, bevel=0); ball(red, g.j, (0, -.004, -.08), (.018, .01, .018))
        else: g.line(mat("566072", glow=.2), [(-10, 0), (10, 0)], .013)
    box(case, b, (0, -.08, .47), (.98, .22, .86), bevel=.08); box(gold, b, (0, -.085, .47), (1.0, .14, .88), bevel=.08); box(blue, b, (0, -.182, .48), (.82, .03, .66), bevel=.05); sad(Plate(b, (0, -.205, .5)), on)
    j = joint(b, (0, -.05, 1.16), (0, 360*phase, 0)); m = mat("4dff9a" if on else "3c86d8", .3, glow=1.8 if on else .7)
    for half in (0, 180):
        a = joint(j, rot=(0, half, 0)); tube(m, a, [(.17*math.cos(math.radians(t)), 0, .17*math.sin(math.radians(t))) for t in range(10, 131, 20)], .032); prism(m, joint(a, (.17*math.cos(math.radians(8)), 0, .17*math.sin(math.radians(8)))), [(-.085, .02), (.085, .02), (.01, -.11)], .06, bevel=.008)
    lathe(gold, b, (0, -.05, .9), [(.08, 0), (.05, .06), (.03, .1)])
    for s in (1, -1): siren(b, (s*.34, -.06, .91), on, phase+(.5 if s < 0 else 0), .8)
    if not on: snore(b, phase, .5, 1.12)

# ---------- Liquid cooler ----------

def nozzle(parent, at, k, act, ice, r=1.):
    c = joint(parent, at); lathe(mat("2a313d", .4, .4), c, (0, 0, 0), [(.1*r, 0), (.08*r, .1), (.08*r, .2), (.13*r, .24), (.13*r, .32)], (90, 0, 0)); lathe(ice, c, (0, -.29, 0), [(.1*r, 0), (.1*r, .035)], (90, 0, 0)); lathe(ice, c, (0, -.1, 0), [(.088*r, 0), (.088*r, .03)], (90, 0, 0))
    if act and k > .3:
        for i in range(6): prism(mat("d9f8ff", .1, glow=1), joint(c, (0, -.42, 0), (0, 60*i, 0)), [(-.02, .03), (.02, .03), (0, .2*k*r)], .03)
        ball(mat("9deeff", glow=1.4), c, (0, -.42, 0), .1*k*r)

def tank_face(h, phase, hurt, skin, brow, iris="14506e", r=.105, el=12):
    for s in (1, -1): h.eye(s*24, el, r, (0, 0), 0 if hurt else .24, skin, iris=iris, closed=blink(phase)); h.line(brow, [(s*8, el+16 if not hurt else el+23), (s*24, el+23), (s*41, el+21 if not hurt else el+15)], [.022, .034, .016], .03)

def aio2(phase, mood, hurt=False):
    """A big tank carried between two radiator wings, each with its own fan."""
    act = mood == "act"; k = math.sin(math.pi*phase) if act else 0; root = joint(None, rot=(0, 0, 34)); feet(root, .2, m=mat("2b6f9e", .5)); b = joint(root, (0, .05*k, .15), (5*k, 0, 0)); case, dark, ice = mat(*WHITE), mat("2b313d", .4), mat("57d8ff", .1, glow=.5)
    box(dark, b, (0, 0, .2), (.6, .46, .38), bevel=.08); box(ice, b, (0, -.225, .2), (.4, .03, .05), bevel=.012)
    for s in (1, -1):
        w = joint(b, (s*.36, .1, .56), (0, s*4, s*24)); box(case, w, (s*.2, 0, 0), (.44, .16, .98), bevel=.05)
        for i in range(9): box(mat("8a96a6", .3, .6), w, (s*.2, -.075, -.4+.1*i), (.38, .03, .03), bevel=.006)
        for z in (.23, -.23): fan(w, (s*.2, -.1, z), .155, s*phase*360/7, mat("7fe3ff", .2, glow=.4), dark, broken=3 if hurt and s > 0 and z > 0 else 0)
        tube(mat("2fb4ee", .2, glow=.3), b, [(s*.44, .1, 1.02), (s*.36, .12, 1.26), (s*.12, .06, 1.32)], .042)
    lathe(dark, b, (0, 0, .4), [(.28, 0), (.28, .07)]); h = Head(mat("8fe6ff", .08, glow=.2), b, (0, -.02, .84), (.4, .38, .42)); lathe(dark, b, (0, 0, 1.2), [(.17, 0), (.17, .1), (.1, .14)])
    h.patch(mat("1f9be0", .1, glow=.35), -179, 179, lambda a: -4+4*math.sin(math.radians(a*3)+2*math.pi*phase), lambda a: -70, .004, n=60)
    for i in range(5): q = (phase+i/5) % 1; ball(mat("f4fdff", .05), h.j, h.at((-70, 66, 38, -44, 88)[i], -50+80*q, -.01), .03)
    tank_face(h, phase, hurt, mat("5fc9ec", .3), dark); nozzle(h.j, (0, -.31+.06*k, -.1), k, act, ice, 1.15)
    if hurt:
        cracks(h.j, ([h.at(a, e, .006) for a, e in ((44, 58), (34, 48), (48, 40), (38, 30))], [h.at(a, e, .006) for a, e in ((-30, 62), (-14, 54), (-20, 42))]), .012, mat("f7feff", .3, glow=.4)); plaster(h, 52, -14); ball(ice, root, (.32, -.28, .02), (.2, .14, .014))
        for i in range(3): q = (phase+i/3) % 1; ball(ice, b, (.3, -.26, .6-.6*q), (.028, .028, .045))

def shard(m, parent, at, rot, L, r): lathe(m, parent, at, [(r*.7, 0), (r, L*.25), (.004, L)], rot, n=6)

def aio3(phase, mood, hurt=False):
    """Cryogenic: a frozen sphere with a crown of ice, twin nozzles and cold fog around its feet."""
    act = mood == "act"; k = math.sin(math.pi*phase) if act else 0; root = joint(None, rot=(0, 0, 34)); feet(root, .24, m=mat(*GOLD)); b = joint(root, (0, .05*k, .15), (4*k, 0, 0)); navy, gold = mat("1d2c55", .3, .4), mat(*GOLD); glow = mat("7a8bff", .1, glow=.9+.5*k); frost = mat("d8f6ff", .12, glow=.45); deep = mat("8fd4ff", .1, glow=.4)
    lathe(navy, b, (0, 0, .02), [(.34, 0), (.46, .06), (.46, .3), (.36, .42)], n=8, rot=(0, 0, 22.5)); lathe(gold, b, (0, 0, .27), [(.475, 0), (.475, .05)], n=8, rot=(0, 0, 22.5))
    for i in range(3): box(glow, b, (-.13+.13*i, -.435, .16), (.07, .02, .13), bevel=.01)
    h = Head(mat("4a63e6", .08, glow=.3), b, (0, 0, .82), (.45, .42, .45)); h.patch(mat("9fdcff", .1, glow=.4), -179, 179, lambda a: -20+7*math.sin(math.radians(a*5)), lambda a: -70, .006, n=70)
    for i in range(9): a = 2*math.pi*i/9; big = 1.25 if i % 2 else .85; shard(frost if i % 2 else deep, h.j, (.27*math.cos(a), .25*math.sin(a), .3), (math.degrees(-math.sin(a))*.5, math.degrees(math.cos(a))*.5, 0), .4*big, .085)
    shard(frost, h.j, (0, 0, .36), (0, 0, 20), .58, .11)
    for s in (1, -1):
        for j, (z, L) in enumerate(((.12, .42), (-.1, .32))): shard(frost if j else deep, h.j, (s*.38, .12, z), (0, s*(66+24*j), 0), L, .08)
        tube(gold, b, [(s*.36, .16, .3), (s*.56, .2, .5), (s*.5, .16, .72)], .035); nozzle(h.j, (s*.17, -.33+.06*k, -.17), k, act, glow, .82)
    tank_face(h, phase, hurt, mat("5a78ee", .3), frost, "2a1f80", .115)
    for i in range(6): q = (phase+i/6) % 1; a = i*1.05; ball(mat("dff4ff", .95), root, (.6*math.cos(a)*(.8+.35*q), -.1+.42*math.sin(a), .05+.16*q), .11*math.sin(math.pi*(.12+.88*q)))
    if hurt:
        cracks(h.j, ([h.at(a, e, .01) for a, e in ((48, 40), (38, 28), (52, 18), (42, 2))], [h.at(a, e, .01) for a, e in ((-46, 34), (-52, 20), (-42, 8), (-54, -6))], [h.at(a, e, .01) for a, e in ((2, 44), (-6, 36), (4, 30))]), .014, mat("ffffff", .3, glow=1)); plaster(h, 50, -12); ball(frost, root, (.34, -.3, .02), (.22, .15, .014))

# ---------- Energy drink ----------

def can_face(f, phase, r=.12, brow="14200a", iris="d9201c"):
    for s in (1, -1): f.eye(s*22, 4, r, (.1*SIN(phase*3+.2*s), .1*SIN(phase*2)), iris=iris); f.line(mat(brow, .5), [(s*6, 12), (s*22, 20), (s*42, 23)], [.028, .036, .016], .03)
    mouth(f, W=36, top=-10, curve=5, deep=14)

def energy2(phase, mood, hurt=False):
    """A tall can with dynamite strapped to it and a burning fuse."""
    root = joint(None, (0, 0, .03*abs(SIN(phase*2))), (0, 0, 12)); feet(root, .19); b = joint(root, (0, 0, .13), (0, 4*SIN(phase*2), 0)); sh = Shell(mat("1a1026", .25, .4), b, [(.29, 0), (.35, .05), (.35, 1.1), (.28, 1.22)], 1.); pink = mat("ff4fc0", .3, glow=.35); steel = mat("d5dbe2", .2, .8)
    lathe(steel, b, (0, 0, 1.21), [(.285, 0), (.295, .03), (.26, .035), (.26, .01)]); lathe(steel, b, (0, 0, -.02), [(.27, 0), (.295, .03)]); sh.wrap(pink, .6, 1.1, -180, 180, .004, n=8, k=60); sh.wrap(mat("ffe03a", .3, glow=.4), .54, .6, -180, 180, .006, n=2, k=60)
    f = Head(pink, b, (0, 0, .84), (.35, .35, .62)); f.o.hide_render = True; can_face(f, phase, brow="2a0a20")
    for i in range(10):
        a = 36*i; j = joint(b, (.41*math.sin(math.radians(a)), -.41*math.cos(math.radians(a)), .06), (0, 0, a)); lathe(mat("e2281f", .5), j, (0, 0, 0), [(.075, 0), (.08, .01), (.08, .36), (.075, .37)], n=24); tube(mat("e8dcc0", .8), j, [(0, 0, .36), (.01, -.02, .42), (.03, -.01, .46)], .012)
    for z in (.14, .32): lathe(mat("17191e", .5), b, (0, 0, z), [(.488, 0), (.488, .05)])
    box(mat("2a2f3a", .4), b, (0, -.5, .25), (.24, .06, .17), bevel=.02); box(mat("ff2f22", glow=1.8), b, (0, -.535, .26), (.17, .01, .08), bevel=.004)
    for s in (1, -1): stub(b, (s*.34, 0, .62), (s*.54, -.04, .62), (s*.58, -.08, .94+.05*SIN(phase*2+.25*s)))
    tube(mat("e8dcc0", .8), b, [(0, 0, 1.2), (.04, 0, 1.34), (.13, 0, 1.4)], .022)
    for i in range(7): a = i*.9+6*math.pi*phase; ball(mat("ffd23a" if i % 2 else "ff7a1f", glow=2.4), b, (.14+.09*math.cos(a), -.03, 1.42+.09*math.sin(a)), .03+.012*(i % 3))

def energy3(phase, mood, hurt=False):
    """A hazard barrel with a glowing reactor window, a pressure gauge and exhaust flames."""
    root = joint(None, (0, 0, .04*abs(SIN(phase*2))), (0, 0, 12)); feet(root, .24); b = joint(root, (0, 0, .13), (0, 4*SIN(phase*2), 0)); yellow, black = mat("ffc21a", .35, .1), mat(*BLACK); toxic = mat("7dff2a", glow=1.6+.8*SIN(phase*2))
    sh = Shell(yellow, b, [(.4, 0), (.47, .05), (.49, .3), (.5, .55), (.49, .8), (.47, 1.05), (.4, 1.12)], 1.)
    for z in (.06, .46, .98): lathe(mat("3a4250", .3, .6), b, (0, 0, z), [(.49, 0), (.52, .015), (.52, .055), (.49, .07)])
    for i in range(12): sh.wrap(black if i % 2 else yellow, .14, .45, lambda z, i=i: -180+30*i+(z-.14)*60, lambda z, i=i: -150+30*i+(z-.14)*60, .006, n=6, k=6)
    lathe(black, b, (0, -.47, .28), [(.17, 0), (.17, .07), (.13, .08)], (90, 0, 0)); lathe(toxic, b, (0, -.535, .28), [(.13, 0), (.13, .02)], (90, 0, 0))
    for i in range(3): prism(black, joint(b, (0, -.565, .28), (0, 120*i+120*phase, 0)), [(.012, .03), (.055, .1), (-.055, .1), (-.012, .03)], .012, bevel=0)
    f = Head(yellow, b, (0, 0, .76), (.5, .5, .62)); f.o.hide_render = True; can_face(f, phase, .145, "17191e", "2fae1c")
    lathe(mat("3a4250", .3, .6), b, (0, 0, 1.11), [(.38, 0), (.36, .05), (.16, .07), (.16, .14)]); ball(toxic, b, (0, 0, 1.27), (.15, .15, .11))
    for i in range(6): q = (phase*2+i/6) % 1; a = i*2.4; ball(toxic, b, (.17*math.cos(a)*(1+q), .14*math.sin(a), 1.3+.26*math.sin(math.pi*q)), .05*(1.1-q*.6))
    for s in (1, -1):
        lathe(mat(*STEEL), b, (s*.5, .16, .5), [(.1, 0), (.1, .5), (.06, .58), (.02, .6)]); lathe(mat("e2281f", .4), b, (s*.5, .16, .8), [(.103, 0), (.103, .09)]); lathe(black, b, (s*.5, .16, .42), [(.12, 0), (.08, .1)]); flick = .16+.07*SIN(phase*4+.3*s); lathe(mat("ffb02e", glow=2.2), b, (s*.5, .16, .42-flick), [(.004, 0), (.075, flick*.7), (.07, flick)])
        stub(b, (s*.49, -.08, .62), (s*.66, -.14, .62), (s*.68, -.2, .92+.05*SIN(phase*2+.25*s)), black)

# ---------- Graphics card ----------

def shades(f, act, hurt, frame, lens):
    g = joint(f.j, (0, -.09, .03 if not hurt else -.05), (0, 0 if not hurt else 14, 0))
    for s in (1, -1): prism(frame, g, [(s*.02, .08), (s*.28, .09), (s*.27, -.04), (s*.2, -.1), (s*.09, -.1), (s*.03, -.02)], .05, bevel=.02); prism(lens, g, [(s*.045, .06), (s*.255, .065), (s*.245, -.03), (s*.19, -.077), (s*.1, -.077), (s*.055, -.015)], .06, bevel=.012)
    box(frame, g, (0, 0, .05), (.1, .05, .04), bevel=.012)

def gpu2(phase, mood, hurt=False):
    """A thick white card with two fans, a backplate fin and a double laser."""
    act = mood == "act"; root = joint(None, rot=(0, 0, 32)); feet(root, .21); b = joint(root, (0, .03 if act else 0, .15), (4 if act else 0, 0, 0)); case, dark, cyan = mat(*WHITE), mat("2b313d", .4), mat("ff5a2e", glow=1.2)
    box(dark, b, (0, .04, .66), (.86, .34, 1.32), bevel=.05); box(case, b, (0, -.08, .66), (.94, .22, 1.24), bevel=.1); box(dark, b, (0, -.18, .4), (.8, .06, .6), bevel=.06)
    for s in (1, -1): prism(case, b, [(s*.4, .1), (s*.56, .2), (s*.56, 1.02), (s*.4, 1.2)], .2, (0, .02, 0), bevel=.03); box(cyan, b, (s*.485, -.1, .66), (.03, .1, .7), bevel=.01)
    for i in range(10): box(mat("e9b530", .3, .8), b, (-.45, .19, .2+.05*i), (.06, .034, .034), bevel=0)
    for i, x in enumerate((-.2, .2)): fan(b, (x, -.215, .38), .175, (1-2*i)*phase*360/7, mat("ff8a3a", .4), dark, broken=3 if hurt and i else 0)
    f = Plate(b, (0, -.195, .9)); lens = mat("ff7a1f" if not act else "fff0a0", .06, glow=.4 if not act else 1.6)
    if hurt: look(f, .1, True, z=3, r=.1, x=13, brow=dark)
    shades(f, act, hurt, mat("0a0b0d", .2), lens); grin(f, -14, W=10, deep=7 if act else 4, curve=3, hurt=hurt)
    tube(mat(*RUBBER), b, [(.44, 0, .54), (.6, -.08, .5), (.58, -.26, .58)], .05); c = joint(b, (.56, -.3, .64)); heat = mat("ff6a1f", glow=2.4 if act else .6); box(case, c, (0, .02, 0), (.2, .36, .3), bevel=.05)
    for z in (.075, -.075):
        lathe(dark, c, (0, -.12, z), [(.06, 0), (.052, .32), (.075, .34), (.075, .4)], (90, 0, 0)); ball(heat, c, (0, -.52, z), (.06, .03, .06) if not act else (.11, .11, .11))
        for i in range(3): lathe(heat, c, (0, -.2-.07*i, z), [(.066, 0), (.066, .025)], (90, 0, 0))
    ball(mat("f4f6fa", .5), c, (0, .06, -.18), .08)
    if hurt: damage(b, phase, -.2, ((-.4, 1.14), (.3, 1.2)), (.1, 0, 1.36), False)

def gpu3(phase, mood, hurt=False):
    """The flagship: three fans, gold trim, rainbow fins, a visor and a railgun on its shoulder."""
    import colorsys
    act = mood == "act"; root = joint(None, rot=(0, 0, 30)); feet(root, .24, m=mat(*GOLD)); b = joint(root, (0, .04 if act else 0, .15), (4 if act else 0, 0, 0)); black, gold, dark = mat(*BLACK), mat(*GOLD), mat("39404d", .35, .5)
    box(black, b, (0, .02, .68), (1.02, .4, 1.34), bevel=.05); prism(gold, b, [(-.55, .1), (-.4, 0), (.4, 0), (.55, .1), (.55, 1.22), (.4, 1.36), (-.4, 1.36), (-.55, 1.22)], .2, bevel=.03); prism(black, b, [(-.49, .13), (-.37, .05), (.37, .05), (.49, .13), (.49, 1.2), (.37, 1.31), (-.37, 1.31), (-.49, 1.2)], .3, (0, -.06, 0), bevel=.03)
    for i in range(9):
        c = colorsys.hsv_to_rgb((i/9+phase) % 1, .75, 1); h = .16+.13*math.sin(math.pi*(i+.5)/9); prism(mat("%02x%02x%02x" % tuple(int(v*255) for v in c), .3, glow=1.1), b, [(-.36+.08*i, 1.34), (-.3+.08*i, 1.34), (-.32+.08*i, 1.34+h), (-.38+.08*i, 1.34+h)], .3, bevel=.008)
    for i, (x, z, r) in enumerate(((-.24, .28, .17), (.24, .28, .17), (0, .54, .15))): fan(b, (x, -.225, z), r, (1-2*(i % 2))*phase*360/7, mat("ff5a2a", .4, glow=.3), gold, broken=3 if hurt and i == 1 else 0)
    f = Plate(b, (0, -.215, .98)); red = mat("ff3a1f" if not act else "fff0a0", .1, glow=1.6 if not act else 2.4)
    v = joint(f.j, (0, -.06, .03), (0, 9 if hurt else 0, 0)); prism(gold, v, [(-.42, .12), (.42, .12), (.38, -.08), (.1, -.11), (0, -.05), (-.1, -.11), (-.38, -.08)], .1, bevel=.02); prism(mat("0a0b0d", .1), v, [(-.38, .085), (.38, .085), (.345, -.05), (.1, -.075), (0, -.015), (-.1, -.075), (-.345, -.05)], .125, bevel=.01)
    for s in (1, -1): prism(red, v, [(s*.08, .0 if not hurt else .04), (s*.3, .055 if not hurt else .0), (s*.29, -.02), (s*.11, -.045)], .14, bevel=.006)
    grin(f, -17, W=11, deep=7 if act else 5, curve=4, hurt=hurt)
    tube(mat(*RUBBER), b, [(.5, .02, .6), (.66, -.04, .56), (.62, -.2, .6)], .055); c = joint(b, (.6, -.2, .66)); heat = mat("ff6a1f", glow=2.6 if act else .9); box(black, c, (0, .06, 0), (.24, .5, .26), bevel=.05); box(gold, c, (0, .06, .0), (.26, .3, .1), bevel=.03)
    for s in (1, -1): prism(gold, joint(c, (0, 0, s*.095), (0, 0, 90)), [(-.72, -.03), (-.1, -.045), (-.1, .045), (-.72, .03)], .1, bevel=.012)
    for i in range(4): ring(heat, c, .1, .018, (0, -.24-.12*i, 0), (90, 0, 0))
    limb(heat, c, (0, -.15, 0), (0, -.66, 0), .035, .035); ball(heat, c, (0, -.68, 0), .06 if not act else .16)
    if act: zap(c, (0, -.66, .1), (0, -.3, -.12), phase*9, mat("ffe0a0", glow=2.6), .014, .06)
    ball(gold, c, (0, .1, -.17), .085); stub(b, (-.5, 0, .56), (-.66, -.08, .48), (-.62, -.2, .62), gold)
    if hurt: damage(b, phase, -.215, ((-.42, .84), (.32, .86)), (-.1, 0, 1.5))

# ---------- Keyboard ----------

def keys(b, at, cols, rows, phase, missing, size=.112, tones=RAINBOW, glow=.35):
    for r in range(rows):
        for c in range(cols):
            if (r, c) in missing: continue
            col = tones[(c+r+int(phase*len(tones))) % len(tones)]; j = joint(b, (at[0]+size*c, at[1], at[2]+size*1.05*r)); box(mat(col, .3, glow=glow), j, (0, -.02, 0), (size*.86, .07, size*.9), bevel=.02); box(mat(col, .3, glow=glow+.2), j, (0, -.055, .004), (size*.6, .02, size*.62), bevel=.01)

def spring(b, at, k, phase, act, color, metal, lean=0):
    s = joint(b, at, (16-60*k if act else 14+3*SIN(phase+at[0]), lean, 0)); L = .3+.16*k; tube(mat(*STEEL), s, [(.07*math.cos(q*1.05), .07*math.sin(q*1.05), L*q/30) for q in range(31)], .014); lathe(metal, s, (0, 0, L), [(.13, 0), (.13, .035)])
    if not act or phase < .25: keycap_at(s, (0, 0, L+.1), color)

def keyboard2(phase, mood, hurt=False):
    """A white board with a volume knob, a wrist rest and two springs."""
    act = mood == "act"; k = math.sin(math.pi*min(1, phase*1.4)) if act else 0; root = joint(None, rot=(0, 0, 28)); feet(root, .26, m=mat("ff66c8", .4)); b = joint(root, (0, 0, .15), (-8*k, 0, 0)); case = mat(*WHITE); dark = mat("2b313d", .4)
    box(case, b, (0, 0, .54), (1.12, .26, 1.04), bevel=.11); box(dark, b, (0, -.04, .54), (.98, .22, .9), bevel=.07); box(mat("ff8fd4", .5), b, (0, -.2, .09), (1.02, .26, .13), bevel=.05)
    keys(b, (-.392, -.155, .24), 8, 3, phase, {(0, 1), (2, 5), (1, 6), (1, 2)} if hurt else set(), tones=("8fd8ff", "b7a6ff", "ff9fdc", "ffd39a", "a6f0c0")); f = Plate(b, (-.05, -.155, .8)); look(f, phase, hurt, z=3, r=.12, x=14); grin(f, -11, W=12, deep=9 if act else 6, hurt=hurt)
    lathe(mat(*GOLD), b, (.39, -.14, .84), [(.09, 0), (.09, .07), (.075, .09)], (90, 0, 0)); box(dark, joint(b, (.39, -.235, .84), (0, 40*SIN(phase), 0)), (0, 0, .045), (.018, .01, .05), bevel=.002)
    for s, c in ((1, "ff66c8"), (-1, "35c9ff")): spring(b, (s*.3, .02, 1.05), k, phase, act, c, mat("ff66c8", .4))
    for s in (1, -1): stub(b, (s*.55, 0, .54), (s*.69, -.08, .46), (s*.7, -.14, .62+.03*SIN(phase+.3*s)))
    if hurt: damage(b, phase, -.156, ((-.46, 1.0), (.26, .98)), (.05, 0, 1.08))

def keyboard3(phase, mood, hurt=False):
    """An arcade battle deck: joystick, big red buttons, speakers and three launchers."""
    act = mood == "act"; k = math.sin(math.pi*min(1, phase*1.4)) if act else 0; root = joint(None, rot=(0, 0, 26)); feet(root, .3, m=mat(*GOLD)); b = joint(root, (0, 0, .15), (-7*k, 0, 0)); purple, black, gold = mat("5a2bc4", .3, .2), mat(*BLACK), mat(*GOLD)
    prism(gold, b, [(-.62, .04), (.62, .04), (.68, .3), (.68, .84), (.52, 1.12), (-.52, 1.12), (-.68, .84), (-.68, .3)], .26, (0, .02, 0), bevel=.04); prism(purple, b, [(-.58, .08), (.58, .08), (.635, .31), (.635, .82), (.49, 1.075), (-.49, 1.075), (-.635, .82), (-.635, .31)], .34, bevel=.04)
    box(black, b, (0, -.13, .79), (.84, .14, .4), bevel=.06); f = Plate(b, (0, -.205, .81)); look(f, phase, hurt, z=2, r=.125, x=15, angle=8, brow=gold, happy=False); grin(f, -12, W=13, deep=9 if act else 6, hurt=hurt)
    d = joint(b, (0, -.2, .42), (-28, 0, 0)); box(black, d, (0, 0, -.06), (1.2, .16, .44), bevel=.05); keys(d, (-.28, -.09, -.18), 6, 3, phase, {(0, 1), (2, 4), (1, 3)} if hurt else set(), glow=.6)
    limb(mat(*STEEL), d, (-.46, -.08, -.05), (-.46+.03*SIN(phase*2), -.26, .02), .025, .025); ball(mat("ff2f3a", .15, glow=.4), d, (-.46+.03*SIN(phase*2), -.3, .035), .085)
    for i, c in enumerate(("ff3b30", "ffd23a", "35e06a")): lathe(mat(c, .2, glow=1.6 if act and int(phase*8) % 3 == i else .5), d, (.46, -.075, .07-.125*i), [(.055, 0), (.055, .03), (.035, .045)], (90, 0, 0))
    for s in (1, -1):
        lathe(gold, b, (s*.53, -.165, .82), [(.105, 0), (.105, .03)], (90, 0, 0)); lathe(black, b, (s*.53, -.19, .82), [(.082, 0), (.082, .012), (.03, .014)], (90, 0, 0)); stub(b, (s*.66, 0, .5), (s*.8, -.08, .42), (s*.8, -.16, .58+.03*SIN(phase+.3*s)), gold)
    for x, c, lean in ((-.36, "35c9ff", -10), (0, "ff66c8", 0), (.36, "ffd23a", 10)): spring(b, (x, .02, 1.09), k, phase, act, c, gold, lean)
    if hurt: damage(b, phase, -.21, ((-.38, .98), (.3, .97)), (.2, 0, 1.12))
