"""The bulldozer and the walking data center, each with its driver."""
from people import *

def crack(m, parent, pts, r=.014): tube(m, parent, pts, r)

def flame(parent, at, s, phase):
    for r, l, c in ((.12, .42, "ff4a10"), (.08, .3, "ffa31a"), (.045, .18, "fff3b0")):
        k = 1+.18*math.sin(2*math.pi*phase*2+at[0]*9); lathe(mat(c, glow=1.6), parent, at, [(r*.5*s, 0), (r*s, l*.25*s), (r*.55*s, l*.62*s*k), (.004, l*s*k)], (8*SIN(phase), 0, 0))

def smoke(parent, at, phase, n=4, color="5b5e66", s=1.):
    for i in range(n):
        q = (i+phase) % n/n; ball(mat(color, .95, alpha=.85), parent, (at[0]+.05*math.sin(i*2.4+q*4), at[1]+q*.3*s, at[2]+q*.62*s), (.06+.12*q)*s*(1-.55*max(0, q-.6)/.4))

def bulldozer(phase, mood, hurt=False):
    gold, dark, steel = mat("f0ae22", .28, .55), mat("24262c", .6), mat("8f98a3", .35, .7); black = mat("141416", .9)
    root = joint(None, rot=(0, 0, -62)); shake = .012*math.sin(4*math.pi*phase)
    body = joint(root, (0, 0, shake), (1.2*SIN(phase), 0, 0))
    box(gold, body, (0, -.28, .72), (.62, .86, .4), bevel=.07); box(gold, body, (0, .42, .62), (.66, .62, .26), bevel=.06); box(mat("d8921a", .35, .5), body, (0, .1, .46), (.7, 1.3, .14), bevel=.04)
    for z in (.62, .7, .78): box(dark, body, (.312, -.3, z), (.02, .42, .035), bevel=.008)
    for z in (.62, .7, .78): box(dark, body, (0, -.712, z), (.42, .02, .035), bevel=.008)
    for s in (1, -1): ball(mat("fff6cf", .1, glow=1.2), body, (s*.24, -.7, .86), (.07, .04, .07))
    lathe(steel, body, (-.16, -.4, .9), [(.045, 0), (.045, .3), (.06, .32), (.06, .4)]); smoke(body, (-.16, -.38, 1.36), phase, 5 if hurt else 3, "3a3b40" if hurt else "9a9da5")
    box(dark, body, (0, .56, .86), (.5, .16, .4), bevel=.06)  # seat back
    # Tracks: tread plates move along a loop as phase advances.
    L, R = .62, .2; loop = 4*L+2*math.pi*R
    for s in (1, -1):
        x = s*.46
        for y in (-L, L): lathe(gold, root, (x-.09, y, .24), [(.15, 0), (.15, .18)], (0, 90, 0)); lathe(dark, root, (x+s*.1, y, .24), [(.07, -.01), (.07, .01)], (0, 90, 0))
        for y in (-.3, 0, .3): lathe(steel, root, (x-.08, y, .16), [(.085, 0), (.085, .16)], (0, 90, 0))
        n = 26
        for i in range(n):
            d = (i+phase)/n*loop % loop
            if d < 2*L: y, z, a = -L+d, .24-R, 0
            elif d < 2*L+math.pi*R: q = (d-2*L)/R; y, z, a = L+R*math.sin(q), .24-R*math.cos(q), q
            elif d < 4*L+math.pi*R: y, z, a = L-(d-2*L-math.pi*R), .24+R, math.pi
            else: q = (d-4*L-math.pi*R)/R; y, z, a = -L-R*math.sin(q), .24+R*math.cos(q), math.pi+q
            box(dark, root, (x, y, z), (.27, loop/n*.86, .06), (math.degrees(a), 0, 0), .012)
    # Blade
    lift = .06*(.5-.5*math.cos(2*math.pi*phase)) if mood == "attack" else 0
    b = joint(root, (0, -1.02, .1+lift), (-lift*140, 0, 0)); arc = [(-.16, 0), (-.06, .1), (-.01, .26), (-.02, .42), (-.1, .56), (-.15, .57), (-.08, .42), (-.075, .26), (-.12, .13), (-.21, .03)]
    prism(gold, b, arc, 1.24, (0, 0, 0), (0, 0, 90), .01); box(steel, b, (0, -.17, .02), (1.26, .1, .04), (-34, 0, 0), .01)
    for s in (1, -1): limb(steel, root, (s*.3, -.98, .3), (s*.34, -.3, .34), .045, .055)
    if hurt:
        for pts in (((.2, .5), (.28, .38), (.2, .3), (.32, .12)), ((-.4, .52), (-.34, .4), (-.42, .3))): crack(black, b, [(x, -.11-.05*abs(z-.3), z) for x, z in pts], .018)
        for x, z in ((.45, .3), (-.1, .22)): ball(black, b, (x, -.085, z), (.1, .035, .08))
        crack(black, body, [(.318, -.6, .9), (.32, -.5, .8), (.32, -.56, .7), (.32, -.44, .6)]); ball(black, body, (.3, .3, .62), (.03, .12, .09)); flame(body, (.1, -.3, .9), .8, phase)
    # Driver
    skin, suit = mat("f2b08c", .5), mat("e2a21c", .35, .35); t = joint(body, (0, .3, .82), (4, 0, 3*SIN(phase)))
    torso(t, suit, mat(WHITE), mat("f7c94a", .3, .3), tie=mat("3b2413", .6), wide=1.12)
    for s in (1, -1): arm(t, (s*.32, 0, .36), (-58, -s*6, 0), (-24+8*SIN(phase+.25*s), 0, 0), suit, skin, mat(WHITE))
    tube(dark, t, [(.16*math.cos(q*math.pi/8), -.58+.05*math.sin(q*math.pi/8), .12+.16*math.sin(q*math.pi/8)) for q in range(17)], .022)
    h, m = head(t, skin, "cf8464", at=(0, -.02, .9)); tufts(mat("4a2a16", .5), h, ((0, .08, .08, .4, .34, .32, 0),))
    eyes(h, skin, mat("4a2a16", .5), r=.09, angle=-8 if hurt else 8, lid=0 if hurt else .35, hurt=hurt); mouth(m, W=34, top=4, curve=-9 if hurt else 14, deep=26 if hurt else 15)
    p = m.at(-16, 0, .02); lathe(mat("6b3f1f", .7), m.j, p, [(.024, 0), (.03, .1), (.026, .24)], (100, 0, -24)); ball(mat("ff6a2a", glow=1.4), m.j, p+Vector((-.1, -.215, -.04)), .026)
    hat = joint(h.j, (0, .02, .2), (-6, 12 if hurt else 0, 0)); w = mat("f7f2e6", .6)
    lathe(w, hat, (0, 0, 0), [(.66, .1), (.6, .045), (.45, .01), (.4, .02), (.385, .16), (.35, .33), (.27, .38), (.01, .345)], squash=1); lathe(mat("7a4a20", .5), hat, (0, 0, 0), [(.405, .03), (.398, .1)])
    if hurt: bandage(h, 10, 22)

def boss(phase, mood, hurt=False):
    """A server hall on legs with Ram Altman in the cockpit."""
    hull, dark, steel, black = mat("434b5a", .45, .4), mat("1a1e27", .5), mat("8791a0", .35, .7), mat("0c0d11", .9); up = mood == "special"
    root = joint(None, rot=(0, 0, -50)); bob = .05*abs(SIN(phase))
    # Legs in diagonal pairs
    for sx in (1, -1):
        for sy in (1, -1):
            q = phase+(0 if sx*sy > 0 else .5); lift = max(0, SIN(q)); y = sy*.78-.24*math.cos(2*math.pi*q)
            hip, foot = Vector((sx*.66, sy*.58, 1.12+bob)), Vector((sx*1.08, y, .07+.26*lift)); knee = (hip+foot)/2+Vector((sx*.36, 0, .5))
            ball(steel, root, hip, .17); limb(hull, root, hip, knee, .1, .085); ball(steel, root, knee, .125); limb(dark, root, knee, foot+Vector((0, 0, .1)), .08, .06)
            lathe(steel, root, foot+Vector((0, 0, -.07)), [(.17, 0), (.16, .05), (.07, .14)]); limb(steel, root, hip+Vector((0, 0, .1)), knee+Vector((0, .05, -.03)), .03, .03)
    b = joint(root, (0, 0, 1.0+bob), (2.2*SIN(phase*2), 1.4*SIN(phase), 0))
    box(hull, b, (0, .16, .55), (1.5, 1.75, 1.1), bevel=.08); box(dark, b, (0, .16, 1.12), (1.36, 1.6, .08), bevel=.03); box(dark, b, (0, .16, .03), (1.3, 1.55, .12), bevel=.04)
    # Server racks on the side towards the player
    for i in range(3):
        y = -.4+.55*i; box(black, b, (.752, y, .56), (.03, .46, .88), bevel=.012)
        for k in range(7):
            z = .2+.12*k; box(mat("2d3442", .4, .5), b, (.772, y, z), (.02, .41, .085), bevel=.008)
            for n in range(5):
                on = (i*7+k*3+n*5+int(phase*8)*(1+(k+n) % 3)) % 4
                c = "ffd23f" if up else "ff3b30" if hurt and on < 2 else ("37b6ff", "37b6ff", "45f08a", "1a2230")[on]; box(mat(c, glow=0 if c == "1a2230" else 1.4), b, (.785, y-.15+.055*n, z), (.012, .03, .03), bevel=0)
            box(mat("5b6577", .5), b, (.784, y+.13, z), (.01, .1, .02), bevel=0)
    # Roof: fans, chimneys, cables
    for y in (.42, .86):
        lathe(steel, b, (.3, y, 1.15), [(.2, 0), (.2, .07)]); lathe(black, b, (.3, y, 1.2), [(.17, 0), (.17, .025)])
        for k in range(5): box(steel, joint(b, (.3, y, 1.235), (0, 0, 72*k+phase*72)), (0, .08, 0), (.07, .14, .012), (0, 18, 0), .004)
    for x, y, h in ((-.42, .72, .5), (-.42, .36, .36)):
        lathe(hull, b, (x, y, 1.12), [(.13, 0), (.1, h), (.125, h+.02), (.125, h+.09)]); lathe(mat("e0261c", .4), b, (x, y, 1.12), [(.113, h*.62), (.108, h*.62+.08)]); smoke(b, (x, y, 1.25+h), phase, 4, "3a3b40" if hurt else "8b8f99", 1.15)
    # Mouth on the front. It chews while walking and gapes when it drains power.
    gape = .4 if up else .15+.1*(.5-.5*math.cos(2*math.pi*phase)) if mood == "attack" else .13+.03*SIN(phase)
    f = joint(b, (0, -.7, .5)); box(hull, f, (0, -.16, .25+gape/2), (1.36, .42, .4), bevel=.07); box(hull, f, (0, -.13, -.23-gape/2), (1.3, .46, .26), (10+gape*22, 0, 0), .06)
    box(mat("ffc52e" if up else "5a0f16", .6, glow=1.8 if up else .25), f, (0, .0, 0), (1.16, .16, .3+gape), bevel=.02)
    for i in range(8):
        x = -.49+.14*i
        if hurt and i in (2, 5): continue
        prism(mat("e8edf2", .3, .3), f, [(-.055, 0), (.055, 0), (0, -.15)], .05, (x, -.33, .06+gape/2)); prism(mat("e8edf2", .3, .3), f, [(-.055, 0), (.055, 0), (0, .13)], .05, (x+.05, -.33, -.12-gape/2))
    for s in (1, -1):
        ball(black, f, (s*.38, -.36, .3+gape/2), (.17, .06, .12)); ball(mat("ffd23f" if up else "ff3322", glow=2), f, (s*.38, -.4, .29+gape/2), (.12, .045, .075)); box(dark, f, (s*.38, -.4, .41+gape/2), (.34, .07, .06), (0, s*18, 0), .015)
    if up:
        for i in range(3):
            q = (phase+i/3) % 1; pts = [(.25*math.sin(i*2+j*2.2)*(1-j/5), -.35-(1-q*.5)*(.9-j*.18), .0+.18*math.cos(i*3+j*2.6)*(1-j/5)) for j in range(6)]; tube(mat("fff08a", glow=2.4), f, pts, [.004, .02, .024, .024, .028, .03])
    if hurt:
        for y, z, r in ((-.42, .78, .17), (.62, .36, .2)): ball(black, b, (.77, y, z), (.05, r, r*.85))
        flame(b, (.8, -.42, .74), 1.5, phase); flame(b, (.8, .62, .3), 1.7, phase+.4); flame(b, (.1, .9, 1.15), 1.6, phase+.7); smoke(b, (.8, .5, .7), phase, 5, "2c2d32", 1.3)
        for pts in (((.76, .1, 1.05), (.79, .02, .9), (.79, .12, .78), (.79, .0, .6)), ((.2, -.92, 1.0), (.1, -1.09, .92), (.18, -1.09, .84), (.05, -1.09, .74))): crack(black, b, pts, .02)
    # Cockpit and pilot
    c = joint(b, (0, -.36, 1.12)); lathe(steel, c, (0, 0, 0), [(.42, 0), (.44, .2), (.4, .22)]); skin, hair, knit = mat("f1c3a2", .5), mat("6b4526", .55), mat("8e97a3", .85)
    t = joint(c, (0, 0, .12), (4, 0, 5*SIN(phase))); s = Shell(knit, t, BODY)
    for z in (-.02, .06, .14, .22, .3, .38): s.wrap(mat("7b8490", .9), z-.008, z+.008, -180, 180, .005, n=1, k=48)
    tube(knit, t, [(.14*math.sin(q*math.pi/6), -.13*math.cos(q*math.pi/6), .49) for q in range(13)], .035)
    if up or hurt:
        for x in (1, -1): arm(t, (x*.3, 0, .38), (-16, -x*(140 if up else 118), 0), (0, -x*(16+8*SIN(phase*2)), 0), knit, skin)
    else:
        for x in (1, -1): arm(t, (x*.3, 0, .36), (-46, 0, -x*16), (-40, 0, 0), knit, skin)
        limb(dark, t, (0, -.46, -.05), (.05*SIN(phase), -.46, .16), .022, .022); ball(mat("e0261c", .2), t, (.05*SIN(phase), -.46, .19), .05)
    h, m = head(t, skin, "d59a7a"); import random; rnd = random.Random(9)
    tufts(hair, h, ((0, .1, .15, .4, .335, .33, 0),))
    for i in range(24):
        az, el = rnd.uniform(-180, 180), rnd.uniform(40, 86); ball(hair, h.j, h.at(az, el if abs(az) > 60 else max(el, 48), .02), (rnd.uniform(.08, .12), .07, rnd.uniform(.1, .15)), (rnd.uniform(-40, 40), rnd.uniform(-40, 40), 0))
    eyes(h, skin, hair, r=.11, lid=0, look=(-.1, 0), angle=-14 if hurt else -5, iris="3f7f6b", hurt=hurt); mouth(m, W=36, top=6, curve=-8 if hurt else 15, deep=36 if up or hurt else 15)
