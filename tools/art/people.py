"""The human characters. Every call builds one pose from scratch.
phase runs 0..1 through a walk or attack cycle; mood is walk, attack, special or air; hurt adds rips, bruises and bandages."""
from kit import *

SIN = lambda p: math.sin(2*math.pi*p)
WHITE, DARK = "ffffff", "101114"

# ---------- Bodies ----------

def legs(root, pants, shoe, phase, hip=.62, w=.15, r=.135, sole="2d2f35", stance=None):
    """Walking legs, or a fixed stance: ((hip, knee) for left and right). Returns the soles."""
    soles = []
    for i, s in enumerate((1, -1)):
        a = 2*math.pi*(phase+(0 if s > 0 else .5))
        h, k = stance[i] if stance else (18*math.sin(a), 6+34*max(0, math.cos(a))**1.5)
        j = joint(root, (s*w, 0, hip), (-h, 0, 0)); L = hip*.47
        limb(pants, j, (0, 0, 0), (0, 0, -L), r, r*.84)
        n = joint(j, (0, 0, -L), (k, 0, 0)); limb(pants, n, (0, 0, 0), (0, 0, -L*.74), r*.84, r*.88)
        f = joint(n, (0, 0, -L*.88), (-(k-h)*.8, 0, 0))
        ball(shoe, f, (0, -.09, -.02), (.112, .2, .1)); ball(shoe, f, (0, .03, .03), (.1, .11, .1))
        soles.append(ball(mat(sole, .8), f, (0, -.075, -.075), (.12, .215, .04)))
    return soles

def arm(parent, at, upper, fore, sleeve, skin, cuff=None, r=.095, lengths=(.25, .22), lower=None):
    """upper and fore turn the joints: x swings forward (negative), y lifts sideways. Returns the hand joint."""
    lower = lower or sleeve
    j = joint(parent, at, upper); limb(sleeve, j, (0, 0, 0), (0, 0, -lengths[0]), r, r*.88)
    e = joint(j, (0, 0, -lengths[0]), fore); limb(lower, e, (0, 0, 0), (0, 0, -lengths[1]), r*.86, r*(.86 if lower is sleeve else .7))
    if cuff: lathe(cuff, e, (0, 0, -lengths[1]-.075), [(r*.84, 0), (r*.84, .05)])
    h = joint(e, (0, 0, -lengths[1]-.13)); ball(skin, h, (0, 0, 0), (.095, .085, .095))
    for i in range(4): ball(skin, h, (-.057+.038*i, -.065, -.035), (.026, .042, .042))
    ball(skin, h, (.06, -.05, .035), (.03, .05, .032), (0, 0, 25))
    return h

BODY = [(.262, -.14), (.285, -.1), (.272, 0), (.265, .1), (.278, .2), (.285, .3), (.272, .38), (.24, .44), (.18, .485), (.12, .51)]

def torso(t, coat, shirt, lapel, open_to=.06, tie=None, stripes=None, hurt=False, wide=1.):
    """A jacket with a V of shirt, lapels, buttons and maybe a tie and pinstripes."""
    b = Shell(coat, t, [(r*wide, z) for r, z in BODY])
    v = lambda z: 40*max(0, min(1, (z-open_to)/(.44-open_to)))**.8
    if stripes:
        for a in range(-170, 180, 17):
            if abs(a) > 12: b.wrap(stripes, -.13, .42, a-.6, a+.6, .003, k=1)
    b.wrap(shirt, open_to, .5, lambda z: -v(z), v, .007)
    if tie:
        b.wrap(tie, .0, .4, lambda z: -(7+5*max(0, .22-z)*4), lambda z: 7+5*max(0, .22-z)*4, .017); ball(tie, t, b.at(0, .42, .012), (.045, .03, .038))
    for s in (1, -1):
        lo, hi = (lambda z, s=s: s*v(z)-(0 if s > 0 else 13)), (lambda z, s=s: s*v(z)+(13 if s > 0 else 0))
        b.wrap(lapel, open_to-.02, .45, lo, hi, .016)
    b.wrap(lapel, -.13, open_to, -.8, .8, .004, k=1)
    for z in (open_to-.04, open_to-.12): ball(mat("0a0b0d", .3), t, b.at(5, z, .008), .015)
    for s in (1, -1): b.wrap(lapel, .0, .03, s*62-15, s*62+15, .008)
    if hurt: rips(b, shirt)
    return b

def rips(b, under):
    """Jagged holes that show what is underneath, plus soot."""
    for a, z, w in ((38, .2, 9), (72, .1, 8), (20, -.06, 7)):
        edge = lambda q, s, z=z: s*w*(1-abs((q-z)/.065))*(1.15+.5*math.sin(q*330+s))
        b.wrap(mat("0b0b0d", .9), z-.068, z+.068, lambda q, a=a: a+edge(q, -1)*1.25, lambda q, a=a: a+edge(q, 1)*1.25, .009); b.wrap(under, z-.05, z+.05, lambda q, a=a: a+edge(q, -1)*.8, lambda q, a=a: a+edge(q, 1)*.8, .012)

def mouth(h, W=40, top=6, curve=15, deep=17, tongue=True, el=0):
    """curve > 0 smiles, < 0 frowns. Returns the upper lip line."""
    dark, white = mat("4a0f12", .7), mat("fffdf5", .2)
    t = lambda a: el+top+curve*((a/W)**2-(.0 if curve > 0 else 0))
    low = lambda a: t(a)-deep*(1-(abs(a)/W)**2.4)
    h.patch(dark, -W, W, t, low); h.patch(white, -W*.88, W*.88, lambda a: t(a)-1, lambda a: t(a)-1-min(9, deep*.55)*(1-(abs(a)/(W*.88))**3), .012)
    if deep > 24 and tongue: h.patch(mat("e0646a", .5), -W/2, W/2, lambda a: low(a)+9*(1-(a*2/W)**2), lambda a: low(a)+1, .011)
    h.line(mat("a8574a", .5), [(a, t(a)+.5) for a in (-W, -W/2, 0, W/2, W)], .009, .008)
    return t

def head(t, skin, ear, tilt=0, size=(.385, .37, .43), jaw=(.29, .29, .25), at=(0, -.02, .93), nose=(.062, .08, .058)):
    lathe(skin, t, (0, 0, .46), [(.1, 0), (.1, .12)])
    h = Head(skin, t, at, size); h.j.rotation_euler = (math.radians(tilt), 0, math.radians(6))
    m = Head(skin, h.j, (0, -.04, -.2), jaw); m.r = [v*1.008 for v in jaw]  # the jaw bulges out, so mouths are drawn on it
    for s in (1, -1): ball(skin, h.j, (s*size[0], .03, -.03), (.055, .085, .11)); ball(mat(ear, .6), h.j, (s*(size[0]+.035), .0, -.03), (.02, .045, .065))
    ball(skin, h.j, h.at(0, -8, .02), nose)
    return h, m

def eyes(h, skin, brow, r=.098, look=(-.18, -.02), lid=.33, angle=0, hurt=False, iris="4a2f1c", thick=1., closed=False):
    """angle > 0 looks angry, < 0 worried."""
    for s in (1, -1):
        if hurt and s > 0: ball(mat("7a4a86", .7), h.j, h.at(21, 3, -.045), (.125, .07, .13), (0, 0, 17))
        h.eye(s*21, 5, r, look, .5 if hurt and s > 0 else lid, mat("8d5a94", .6) if hurt and s > 0 else skin, iris=iris, closed=closed)
        h.line(brow, [(s*9, 21-angle*.45), (s*21, 24), (s*34, 20+angle*.25)], [.018*thick, .026*thick, .012*thick], .012)

def bandage(h, az=-20, el=48):
    w = mat("fbf3e2", .8)
    for r in (38, -48): h.patch(w, az-4.5, az+4.5, lambda a: el+13, lambda a: el-13, .03).rotation_euler = (0, 0, 0)
    h.patch(w, az-17, az+17, lambda a: el+3.5, lambda a: el-3.5, .034)

def plaster(h, az, el, s=1.):
    p = mat("e9bf8f", .7); h.patch(p, az-11*s, az+11*s, lambda a: el+3.2*s+.25*(a-az), lambda a: el-3.2*s+.25*(a-az), .016); h.patch(mat("fbe3c4", .7), az-3*s, az+3*s, lambda a: el+3*s+.25*(a-az), lambda a: el-3*s+.25*(a-az), .02)

def glasses(h, frame, lens, r=.13, tint=.35, az=21, el=5):
    for s in (1, -1):
        p = h.at(s*az, el, .075); j = joint(h.j, p, (84, 0, s*az*.75))
        ring = [(r*math.cos(a*math.pi/8), r*.95*math.sin(a*math.pi/8), 0) for a in range(17)]
        tube(frame, j, ring, .014)
        if lens: ball(lens, j, (0, 0, 0), (r, r*.95, .012))
        tube(frame, h.j, [p+Vector((s*r*.95, .02, .01)), (s*(h.r[0]+.03), -.02, .04)], .012)
    a, b = h.at(-az, el, .08), h.at(az, el, .08); tube(frame, h.j, [a+Vector((r*.9, 0, .02)), h.at(0, el+3, .035), b+Vector((-r*.9, 0, .02))], .012)

def tufts(m, h, blobs):
    for x, y, z, a, b, c, ry in blobs: ball(m, h.j, (x, y, z), (a, b, c), (12, ry, 0))

def walkpose(phase, mood):
    """Body lean, twist, arm swing and bite amount shared by everybody."""
    bite = .5-.5*math.cos(2*math.pi*phase) if mood == "attack" else 0
    return (4+bite*16, 0, 6*SIN(phase) if mood == "walk" else -10*bite), 24*SIN(phase) if mood == "walk" else 0, bite

def grab(t, bite, args, x=.3):
    """Both hands reach forward and pull back in turn."""
    for s in (1, -1):
        k = bite if s > 0 else 1-bite; arm(t, (s*x, 0, .36), (-48-34*k, 0, -s*6), (-52+44*k, 0, 0), *args[0], **args[1])

def swingarms(t, a, args, x=.3):
    for s in (1, -1): arm(t, (s*x, 0, .36), (s*a, -s*12, 0), (-24, 0, 0), *args[0], **args[1])

STANCE = ((16, 10), (-15, 12))

# ---------- Props ----------

def rocket(parent, at, rot, fire=0., scale=1.):
    j = joint(parent, at, rot); j.scale = (scale,)*3; steel, red = mat("d5dde6", .22, .75), mat("e0261c", .3)
    lathe(steel, j, (0, 0, 0), [(.13, -.62), (.165, -.45), (.17, .3), (.155, .46)])
    lathe(red, j, (0, 0, 0), [(.158, .455), (.145, .56), (.11, .68), (.055, .79), (.012, .845)])
    for z in (-.42, .3): lathe(red, j, (0, 0, z), [(.174, 0), (.174, .05)])
    lathe(mat("33383f", .5, .6), j, (0, 0, -.72), [(.13, 0), (.09, .1)])
    for i in range(4): prism(red, joint(j, (0, 0, 0), (0, 0, 45+90*i)), [(.13, -.28), (.32, -.52), (.35, -.8), (.24, -.7), (.13, -.6)], .035)
    for s in (0, 180):
        w = joint(j, (0, 0, .1), (0, 0, s)); lathe(mat("f2b632", .3, .7), w, (0, -.155, 0), [(.075, 0), (.075, .03)], (90, 0, 0)); ball(mat("4fc3ff", .08, glow=.4), w, (0, -.172, 0), (.055, .022, .055))
    if fire:
        for r, l, c in ((.13, .62, "ff4a10"), (.095, .46, "ffa31a"), (.055, .3, "fff3b0")): lathe(mat(c, glow=1.6), j, (0, 0, -.7), [(.004, -l*fire), (r*.55, -l*fire*.62), (r, -l*.22), (r*.75, 0)])
    return j

def goldcard(parent, at, rot):
    """An oversized golden graphics card on a handle, swung like an axe."""
    j = joint(parent, at, rot); gold, dark = mat("f4b92a", .25, .75), mat("2b2417", .5)
    lathe(mat("1c1c20", .5), j, (0, 0, -.35), [(.035, 0), (.035, .95)])
    box(gold, j, (0, 0, .82), (.62, .13, .42), bevel=.03); box(mat("c98d12", .3, .8), j, (0, .075, .82), (.66, .02, .46), bevel=.008)
    for s in (1, -1):
        lathe(dark, j, (s*.15, -.06, .82), [(.125, 0), (.125, .02)], (90, 0, 0))
        for k in range(7):
            f = joint(j, (s*.15, -.085, .82), (0, k*360/7, 0)); box(gold, f, (0, 0, .062), (.04, .012, .1), (0, 24, 0), .004)
        ball(gold, j, (s*.15, -.09, .82), (.034, .02, .034))
    box(mat("d8dde3", .3, .8), j, (.335, 0, .82), (.02, .15, .44), bevel=.005)

def vaultdoor(parent, at, rot, hurt):
    j = joint(parent, at, rot); steel, edge = mat("8d98a5", .32, .7), mat("5c6672", .4, .7)
    lathe(edge, j, (0, 0, 0), [(.46, -.04), (.5, -.02), (.5, .05), (.45, .08)], (90, 0, 0)); lathe(steel, j, (0, 0, 0), [(.43, .05), (.43, .1), (.36, .115)], (90, 0, 0))
    for k in range(12):
        a = math.radians(30*k); ball(mat("c9d2dc", .25, .8), j, (.465*math.cos(a), -.07, .465*math.sin(a)), (.024, .018, .024))
    for k in range(3): box(edge, j, (0, -.12, 0), (.68, .035, .055), (0, 60*k+15, 0), .014)
    ring = [(.17*math.cos(a*math.pi/8), -.2, .17*math.sin(a*math.pi/8)) for a in range(17)]; tube(mat("f4b92a", .25, .75), j, ring, .02); lathe(mat("f4b92a", .25, .75), j, (0, -.1, 0), [(.06, 0), (.05, .12)], (90, 0, 0))
    for k in range(3): box(mat("f4b92a", .25, .75), j, (0, -.2, 0), (.34, .02, .024), (0, 60*k, 0), .006)
    if hurt:
        black = mat("15171a", .9)
        for x, z, r in ((-.24, .2, .07), (.27, -.15, .06), (.1, .31, .045)): ball(black, j, (x, -.108, z), (r, .02, r)); ball(mat("c9d2dc", .3, .7), j, (x+.012, -.112, z-.012), (r*.72, .02, r*.72))
        for pts in (((-.42, .1), (-.3, .02), (-.33, -.08), (-.2, -.2), (-.22, -.34)), ((.12, .44), (.2, .3), (.14, .2), (.3, .1))): tube(black, j, [(x, -.13, z) for x, z in pts], .013)

# ---------- Cast ----------

def investor(phase, mood, hurt=False, hat=False, door=False, broken=False):
    skin, hair, coat, shirt = mat("a9b3a8", .55), mat("1d1d22", .35), mat("2f3560", .6), mat("eceff2", .6)
    root = joint(None, rot=(0, 0, -52)); lean, a, bite = walkpose(phase, mood)
    soles = legs(root, mat("262b4e", .6), mat("121216", .2), phase, stance=None if mood == "walk" else STANCE)
    t = joint(root, (0, 0, .64), lean)
    b = torso(t, coat, shirt, mat("3d4478", .5), tie=None if hurt else mat("e8b020", .35), stripes=mat("6a72a8", .6), hurt=hurt, wide=1.08)
    bill = mat("7fc07a", .6); prism(bill, t, [(-.06, 0), (.06, 0), (.06, .12), (-.06, .12)], .012, b.at(62, .02, .02), (0, 8, 62), .003); ball(mat("d9efd2", .6), t, b.at(62, .085, .03), .022)
    arms = ((coat, skin, mat(WHITE)), {"lower": shirt if hurt else None})
    if door:
        arm(t, (-.32, 0, .36), (-62, 0, 14), (-30, 0, 0), *arms[0], **arms[1]); arm(t, (.32, 0, .36), (-58-14*bite, 0, -14), (-34, 0, 0), *arms[0], **arms[1])
        vaultdoor(t, (.04, -.62-.12*bite, .16), (-6-14*bite, 0, 22*bite), broken)
    elif mood == "attack": grab(t, bite, arms, .32)
    else: swingarms(t, a, arms, .32)
    h, m = head(t, skin, "8a948a", tilt=-6*bite)
    tufts(hair, h, ((0, .09, .13, .395, .34, .33, 0), (0, -.1, .34, .3, .22, .11, 0), (-.18, .0, .3, .2, .26, .14, 25), (.18, .0, .3, .2, .26, .14, -25)))
    eyes(h, skin, hair, lid=.42, angle=-10, look=(-.15, -.1), hurt=hurt, thick=1.15)
    for s in (1, -1): tube(hair, m.j, [m.at(0, 21, .035), m.at(s*20, 17, .04), m.at(s*38, 14, .035), m.at(s*47, 25, .04)], [.034, .044, .026, .006])
    mouth(m, W=26, top=-2, curve=-9, deep=30 if mood == "attack" else 10)
    # Monocle on a chain
    gold = mat("f4c33a", .2, .8); p = h.at(21, 5, .085); j = joint(h.j, p, (84, 0, 16)); tube(gold, j, [(.125*math.cos(q*math.pi/8), .12*math.sin(q*math.pi/8), 0) for q in range(17)], .014)
    tube(gold, h.j, [p+Vector((.1, .03, -.08)), p+Vector((.12, .06, -.25)), Vector((.2, -.12, -.44))], .007)
    if hurt: bandage(h, -4, 46); plaster(h, 48, -8)
    if hat:
        g = mat("f6bd2b", .22, .65); k = joint(h.j, (0, .0, .2), (-4, 14 if broken else 0, 0))
        lathe(g, k, (0, 0, 0), [(.44, 0), (.44, .03), (.42, .1), (.36, .22), (.24, .32), (.1, .365), (.01, .37)]); ball(g, k, (0, -.2, .02), (.38, .36, .028))
        for x in (-.12, 0, .12): tube(g, k, [(x, -.4, .08), (x, -.24, .3-abs(x)*.3), (x, 0, .375-abs(x)*.35), (x, .24, .3-abs(x)*.3), (x, .4, .08)], .024)
        if broken:
            black = mat("17130a", .9)
            for pts in (((.1, -.42, .06), (.16, -.36, .15), (.12, -.3, .22), (.2, -.2, .28)), ((.43, -.1, .05), (.39, -.13, .14), (.36, -.05, .2), (.27, -.1, .29)), ((-.12, -.41, .07), (-.16, -.35, .16), (-.1, -.3, .24))): tube(black, k, pts, .016)
            for x, y, z in ((.31, -.24, .13), (-.05, -.36, .17)): ball(black, k, (x, y, z), (.07, .045, .055)); ball(mat("a87a12", .4, .6), k, (x*1.01, y*1.02, z), (.052, .04, .04))
    ground(root, soles)

def crypto(phase, mood, hurt=False):
    skin, vest, sleeve = mat("f0b58e", .5), mat("7a35c9", .5), mat("4a4f5c", .7)
    root = joint(None, (0, 0, .3+.02*SIN(phase)), (0, 2.5*SIN(phase), -52)); bite = .5-.5*math.cos(2*math.pi*phase) if mood == "attack" else 0
    legs(root, mat("2c3142", .7), mat("f4f6fa", .4), 0, hip=.56, w=.17, stance=((26, 34), (-22, 30)))
    board = joint(root, (0, -.04, -.09)); box(mat("2a86d8", .25, .4), board, (0, 0, 0), (.36, 1.15, .07), bevel=.034); box(mat("5ff0ff", glow=1.2), board, (0, 0, -.025), (.385, 1.18, .02), bevel=.009)
    for y in (-.38, .38):
        for x in (-.15, .15): lathe(mat("24262c", .5), board, (x-.03, y, -.1), [(.08, 0), (.08, .06)], (0, 90, 0)); lathe(mat("5ff0ff", glow=1), board, (x*1.25-.004, y, -.1), [(.04, 0), (.04, .01)], (0, 90, 0))
    t = joint(root, (0, 0, .56), (10+bite*14, 0, 5*SIN(phase)))
    b = Shell(vest, t, [(r*1.06, z) for r, z in BODY])
    for z in (-.06, .06, .18, .3): b.wrap(mat("5e22a4", .6), z-.008, z+.008, -180, 180, .004, n=1, k=48)
    for z in (0, .12, .24): tube(vest, t, [b.at(q, z, .004) for q in range(-180, 181, 20)], .05)
    b.wrap(mat("e9e9ee", .6), .0, .46, -5, 5, .055, k=4); tube(vest, t, [(.27*math.sin(q), .02-.22*math.cos(q), .45+.03*math.cos(q)) for q in [x*math.pi/6 for x in range(13)]], .06)
    gold = mat("f6c02c", .2, .8); tube(gold, t, [(-.17, -.17, .45), (-.1, -.28, .3), (0, -.33, .22), (.1, -.28, .3), (.17, -.17, .45)], .016); lathe(gold, t, (0, -.32, .16), [(.075, 0), (.075, .025)], (90, 0, 0))
    if hurt: rips(b, mat(WHITE, .7))
    args = ((sleeve, skin, None), {"lower": skin if hurt else None})
    if mood == "attack": grab(t, bite, args, .31)
    else: arm(t, (.31, 0, .36), (-10+9*SIN(phase), -38, 0), (-42, 0, 0), *args[0], **args[1]); arm(t, (-.31, 0, .36), (-28-8*SIN(phase), 34, 0), (-34, 0, 0), *args[0], **args[1])
    h, m = head(t, skin, "d08d6a", tilt=-5*bite)
    tufts(mat("3a2415", .5), h, ((0, .08, .06, .39, .35, .33, 0),))
    cap = mat("20242e", .6); k = joint(h.j, (0, .01, .14), (-5, 9 if hurt else 0, 0)); lathe(cap, k, (0, 0, 0), [(.405, 0), (.4, .1), (.35, .22), (.24, .31), (.1, .345), (.01, .35)]); ball(cap, k, (0, -.33, .035), (.3, .28, .03), (6, 0, 0)); ball(gold, k, (0, 0, .35), (.035, .035, .018)); lathe(gold, k, (0, -.37, .15), [(.07, 0), (.07, .02)], (70, 0, 0))
    glasses(h, mat("1a1a1e", .3), mat("ff8a1f", .08), .125)
    mouth(m, W=36, top=8, curve=16, deep=34 if mood == "attack" else 18)
    if hurt: plaster(h, 40, -14); plaster(m, -28, -6)

def ceo(phase, mood, hurt=False):
    skin, coat, shirt = mat("e2a27e", .5), mat("f1ede2", .6), mat("dfe6ee", .6)
    root = joint(None, rot=(0, 0, -52)); lean, a, bite = walkpose(phase, mood)
    air = mood == "air"; soles = legs(root, mat("e4dfd2", .6), mat("121216", .2), phase, stance=None if mood == "walk" else ((24+8*SIN(phase), 40), (-12-8*SIN(phase), 34)) if air else STANCE)
    t = joint(root, (0, 0, .64), lean)
    torso(t, coat, shirt, mat("d8d0bd", .55), tie=mat("c3202c", .4), hurt=hurt)
    gold = mat("f2b632", .25, .7); box(gold, t, (0, .3, .2), (.4, .22, .46), bevel=.09)
    for s in (1, -1): tube(gold, t, [(s*.15, .2, .47), (s*.19, -.03, .5), (s*.215, -.2, .3), (s*.23, -.17, .1), (s*.25, .1, .02)], .026)
    args = ((coat, skin, shirt), {"lower": shirt if hurt else None})
    if air:
        for s in (1, -1): arm(t, (s*.3, 0, .38), (-14, -s*146, 0), (0, -s*22, 0), *args[0], **args[1])
    elif mood == "attack": grab(t, bite, args)
    else: swingarms(t, a, args)
    h, m = head(t, skin, "bd7c5b", tilt=-6*bite)
    grey = mat("a9a9a9", .6)
    for s in (1, -1): tufts(grey, h, ((s*.33, .1, .06, .09, .2, .15, 0), (s*.27, .24, .02, .13, .14, .18, 0)))
    for s in (1, -1): h.line(grey, [(s*9, 20), (s*21, 26), (s*35, 21)], [.02, .028, .012], .02)
    glasses(h, gold, mat("23262e", .06), .12); mouth(m, W=34, top=2, curve=-10, deep=44 if air else 32 if mood == "attack" else 18)
    if hurt: bandage(h, 8, 50); plaster(h, 50, -12)
    if not air: ground(root, soles)

def jensen(phase, mood, hurt=False):
    skin, hair, coat = mat("efb98f", .5), mat("d5dade", .35), mat("15161a", .22)
    root = joint(None, rot=(0, 0, -52)); lean, a, bite = walkpose(phase, mood); up = mood == "special"
    soles = legs(root, mat("17181d", .5), mat("0d0d10", .2), phase, stance=None if mood == "walk" else STANCE)
    t = joint(root, (0, 0, .64), lean); zipc = mat("cfd6de", .2, .9)
    b = torso(t, coat, mat("0b0b0d", .8), mat("2c2e36", .2), open_to=.1, hurt=False, wide=1.05)
    b.wrap(zipc, -.13, .1, -1.6, 1.6, .012, k=2)
    for z0, a0, a1 in ((.24, 44, 66), (.02, 34, 58), (.3, -62, -42), (.05, -60, -36)): tube(zipc, t, [b.at(a0, z0, .012), b.at((a0+a1)/2, z0+.03, .012), b.at(a1, z0+.055, .012)], .009)
    b.wrap(mat("24262d", .3), -.135, -.085, -180, 180, .012, n=2, k=48); box(zipc, t, b.at(0, -.11, .02), (.08, .025, .06), bevel=.01)
    if hurt: rips(b, mat(WHITE, .7))
    args = ((coat, skin, None), {"lower": skin if hurt else None})
    if up:
        arm(t, (-.31, -.02, .36), (-20, 118, 0), (-10, 40, 0), *args[0], **args[1])
        goldcard(arm(t, (.31, -.02, .38), (0, -142, 0), (0, -26, 0), *args[0], **args[1]), (0, 0, .1), (180, 0, 180))
    elif mood == "attack":
        arm(t, (-.31, 0, .36), (-40-20*bite, 14, 0), (-40, 0, 0), *args[0], **args[1])
        goldcard(joint(arm(t, (.31, -.02, .36), (-165+100*bite, -10, 0), (-20, 0, 0), *args[0], **args[1]), (0, 0, 0), (84, 0, 0)), (0, 0, .1), (0, 0, 90))
    else:
        arm(t, (-.31, 0, .36), (-a, 12, 0), (-24, 0, 0), *args[0], **args[1])
        arm(t, (.31, -.02, .36), (-44, -16, 0), (-92, 0, 0), *args[0], **args[1]); goldcard(joint(t, (.42, -.14, .5), (-58, 0, 0)), (0, 0, 0), (0, 0, 90))
    h, m = head(t, skin, "cf8c68", tilt=-6*bite)
    tufts(hair, h, ((0, .1, .16, .4, .33, .32, 0), (-.12, -.17, .37, .2, .2, .11, 14), (.12, -.16, .38, .22, .2, .12, -14), (.27, -.02, .3, .14, .2, .14, -40), (-.27, -.02, .3, .14, .2, .14, 40), (0, .04, .42, .27, .26, .11, 0)))
    eyes(h, skin, mat("8e959c", .5), lid=.28, angle=8, hurt=hurt); glasses(h, mat("0c0c0f", .2), None, .128)
    mouth(m, W=42, top=7, curve=16, deep=36 if mood != "walk" else 20)
    if hurt: bandage(h, 2, 40); plaster(m, 40, -4)
    ground(root, soles)

def tusk(phase, mood, hurt=False):
    skin, hair, coat = mat("f3b48e", .5), mat("4a2918", .45), mat("23262e", .55)
    root = joint(None, rot=(0, 0, -52)); lean, a, bite = walkpose(phase, mood)
    soles = legs(root, mat("1b1d24", .6), mat("101114", .2), phase, stance=None if mood == "walk" else STANCE)
    t = joint(root, (0, 0, .64), lean)
    b = torso(t, coat, mat("0c0d11", .75), mat("3a4050", .4), open_to=.04)
    prism(mat(WHITE, .5), t, [(0, .075), (.022, .04), (.022, -.02), (.045, -.05), (-.045, -.05), (-.022, -.02), (-.022, .04)], .01, b.at(0, .27, .016), (-4, 0, 0), .002)
    if hurt: rips(b, mat(WHITE, .7))
    args = ((coat, skin, mat(WHITE)), {"lower": mat(WHITE, .7) if hurt else None})
    arm(t, (-.3, -.02, .36), (-50, 26, 0), (-88, 0, 0), *args[0], **args[1])
    if mood == "attack": arm(t, (.3, 0, .36), (-20-bite*72, -8, 0), (-90+bite*82, 0, 0), *args[0], **args[1])
    elif mood == "special": arm(t, (.32, -.02, .38), (0, -112, 0), (-12, -58, 0), *args[0], **args[1])
    else: arm(t, (.3, 0, .36), (a, -12, 0), (-24, 0, 0), *args[0], **args[1])
    rocket(t, (-.37, -.14, .64), (84, 0, 0), (.85+.15*SIN(phase)) if mood == "special" else 0)
    h, m = head(t, skin, "d98f6c", tilt=-6*bite)
    tufts(hair, h, ((0, .1, .16, .4, .34, .33, 0), (-.13, -.2, .36, .2, .17, .11, 16), (.1, -.19, .38, .23, .18, .12, -14), (.26, -.05, .33, .16, .2, .13, -40), (-.27, -.05, .32, .15, .2, .13, 40), (.02, .02, .42, .28, .26, .12, 0)))
    for s in (1, -1): box(hair, h.j, (s*.362, -.05, .02), (.05, .11, .22), bevel=.024)
    eyes(h, skin, hair, angle=9, hurt=hurt)
    mouth(m, W=40, top=6, curve=15, deep=34 if mood != "walk" else 17)
    if hurt: bandage(h, 30, 30); plaster(h, 52, -14)
    ground(root, soles)

def zuck(phase, mood, hurt=False):
    HOLO[0] = mood == "special"
    skin, hair, tee = mat("f6dccb", .5), mat("8a5a34", .5), mat("22252d", .7); steel = mat("9aa6b3", .3, .75)
    root = joint(None, rot=(0, 0, -52)); lean, a, bite = walkpose(phase, mood)
    soles = legs(root, mat("35517f", .7), mat("f7f8fa", .4), phase, sole="c9ced6", stance=None if mood == "walk" else STANCE)
    t = joint(root, (0, 0, .64), lean); b = Shell(tee, t, [(r*1.06, z) for r, z in BODY])
    gold = mat("f6c02c", .2, .8); link = [(-.2, -.12, .47), (-.17, -.24, .36), (-.09, -.3, .27), (0, -.315, .24), (.09, -.3, .27), (.17, -.24, .36), (.2, -.12, .47)]
    tube(gold, t, link, .018)
    for i in range(13):
        q = i/12*6; k = min(5, int(q)); p = Vector(link[k]).lerp(Vector(link[k+1]), q-k); ball(gold, t, p+Vector((0, -.008, 0)), (.034, .024, .034))
    if hurt: rips(b, steel)
    args = ((tee, skin, None), {"lower": steel if hurt else skin})
    if mood == "special":
        for s in (1, -1): arm(t, (s*.31, 0, .38), (-10, -s*88, 0), (-6, 0, 0), *args[0], **args[1])
    elif mood == "attack": grab(t, bite, args, .31)
    else:
        for s in (1, -1): arm(t, (s*.31, 0, .36), (s*a*1.2, -s*8, 0), (-8, 0, 0), *args[0], **args[1])
    h, m = head(t, skin, "d9a98f", tilt=-4*bite)
    import random; rnd = random.Random(4)
    ball(hair, h.j, (0, .1, .14), (.4, .335, .32))
    for i in range(46):
        az, el = rnd.uniform(-180, 180), rnd.uniform(28, 88); front = abs(az) < 60
        ball(hair, h.j, h.at(az, max(el, 44) if front or 0 < az < 125 else el-14, .02), rnd.uniform(.07, .105))
    # Half the face is a robot
    h.patch(steel, 34, 88, lambda q: 24, lambda q: -30, .012); m.patch(steel, 44, 95, lambda q: 26, lambda q: -20, .012)
    if hurt: h.patch(steel, 6, 40, lambda q: 26-abs(q-23)*.5, lambda q: -20+abs(q-23)*.6, .008)
    for az, el in ((38, 20), (38, -26), (60, 21), (60, -27), (84, 18)): ball(mat("5d6874", .4, .7), h.j, h.at(az, el, .014), .014)
    lathe(mat("33d6ff", .2, glow=1.5), h.j, h.at(66, -4, .0), [(.05, 0), (.05, .025)], (90, 0, 66))
    eyes(h, skin, hair, r=.108, lid=0, look=(-.1, 0), angle=-4, iris="3fa9ff" if hurt else "4a6b8a")
    mouth(m, W=30, top=6, curve=8, deep=34 if mood == "attack" else 9)
    # Headset pushed up on the forehead, or pulled down over the eyes
    k = joint(h.j, (0, 0, .02 if mood == "special" else .27), (0 if mood == "special" else -14, 0, 0)); box(mat("f4f6fa", .2), k, (0, -.37, 0), (.56, .2, .25), bevel=.09); box(mat("1a1d24", .1), k, (0, -.462, 0), (.44, .03, .15), bevel=.014)
    tube(mat("3a404c", .6), k, [(-.27, -.32, 0), (-.41, -.05, 0), (-.3, .3, 0), (0, .43, 0), (.3, .3, 0), (.41, -.05, 0), (.27, -.32, 0)], .034)
    if hurt:
        for pts in (((.05, -.48, .07), (.1, -.485, 0), (.04, -.485, -.03), (.09, -.48, -.1)), ((.1, -.485, 0), (.18, -.48, .04))): tube(mat("fafafa", .5, glow=.5), k, pts, .007)
        for c, e in (("e0261c", .5), ("f2c12c", .44), ("3fa9ff", .56)): tube(mat(c, .5), h.j, [h.at(58, 10), h.at(62, 18, .12), h.at(66, 40*e, .16)], .012)
    ground(root, soles); HOLO[0] = False
