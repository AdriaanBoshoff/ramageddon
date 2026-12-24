"""The defenders (living PC parts, facing right) and the small props. mood is idle or act; phase is the loop position."""
from machines import *

BLACK, RUBBER = ("20242c", .35), ("17191e", .6)

def blink(phase): return .8 < phase < .9

def feet(root, w=.17, y=-.06, m=None):
    for s in (1, -1): limb(mat(*RUBBER), root, (s*w, 0, .2), (s*w, 0, .1), .06, .06); ball(m or mat(*RUBBER), root, (s*w, y, .07), (.115, .17, .075))

def stub(root, a, b, c, glove=None):
    """A bendy rubber arm with a mitten."""
    tube(mat(*RUBBER), root, [a, b, c], .04); ball(glove or mat("f4f6fa", .5), root, c, .085)

def look(f, phase, hurt, x=11, z=0, r=.095, brow=None, angle=0, lid=0., skin=None, happy=False, iris="1e2430", eye_x=.12):
    """Two cartoon eyes on a flat face. Hurt parts look worried."""
    for s in (1, -1):
        f.eye(s*x, z, r, (eye_x, -.05), 0 if hurt else lid, skin, iris=iris, closed=happy or blink(phase))
        if brow: a = -9 if hurt else angle; f.line(brow, [(s*(x-9), z+14-a*.55), (s*x, z+17), (s*(x+9), z+14+a*.45)], [.017, .024, .014], .05)

def grin(f, z, W=12, deep=9, curve=5, hurt=False):
    """Mouth on a flat face, in hundredths."""
    c = -curve if hurt else curve; t = lambda a: z+c*(a/W)**2; low = lambda a: t(a)-deep*(1-(abs(a)/W)**2.4)
    f.patch(mat("4a0f12", .7), -W, W, t, low, .012); f.patch(mat("fffdf5", .2), -W*.86, W*.86, lambda a: t(a)-.4, lambda a: t(a)-.4-min(4, deep*.45)*(1-(abs(a)/(W*.86))**3), .017)
    if deep > 8: f.patch(mat("e0646a", .5), -W*.5, W*.5, lambda a: low(a)+3*(1-(a*2/W)**2), lambda a: low(a)+.3, .016)

def cracks(parent, lines, r=.013, m=None):
    for pts in lines: tube(m or mat("060708", .9), parent, pts, r)

def fan(parent, at, r, spin, blade, frame, rot=(0, 0, 0), broken=0, n=7):
    j = joint(parent, at, rot); lathe(frame, j, (0, 0, 0), [(r, 0), (r*1.1, .01), (r*1.1, .05), (r, .06), (r*.97, .02)], (90, 0, 0)); lathe(mat("0b0c0f", .8), j, (0, .0, 0), [(r, -.01), (r, .012)], (90, 0, 0))
    for k in range(n):
        if k < broken: continue
        box(blade, joint(j, (0, -.03, 0), (0, 360*k/n+spin, 0)), (0, 0, r*.56), (r*.5, .012, r*.76), (0, 26, 20), .006)
    ball(blade, j, (0, -.045, 0), (r*.26, .03, r*.26)); return j

BOLT = [(.03, .3), (-.13, -.02), (-.02, -.02), (-.06, -.3), (.14, .06), (.03, .06), (.1, .3)]

def psu(phase, mood, hurt=False):
    act = mood == "act"; root = joint(None, rot=(0, 0, 30)); feet(root); b = joint(root, (0, 0, .16)); case = mat(*BLACK); gold = mat("ffb21f", .3, glow=1.6 if act else .55)
    box(case, b, (0, 0, .47), (.7, .5, .92), bevel=.06); box(mat("39404d", .4), b, (0, -.02, .47), (.62, .5, .84), bevel=.04)
    fan(b, (0, -.275, .25), .175, phase*360/7, gold, mat("d99a1c", .3, .6)); f = Plate(b, (0, -.275, .66))
    look(f, phase, hurt, z=2, happy=act, r=.1); grin(f, -10, W=9, deep=9 if act else 6, hurt=hurt)
    y = .05*SIN(phase); prism(mat("ffe02e", .25, glow=1.1 if act else .45), b, BOLT, .09, (0, 0, 1.28+y), (0, 8*SIN(phase), 14), .02) if not (hurt and act) else None
    for i, c in enumerate(("e23b2e", "f2c12c", "2f9be8", "31b35a")): tube(mat(c, .5), b, [(-.34, .04+.05*i, .62-.04*i), (-.5-.02*i, .04, .5), (-.5, -.02+.03*i, .26), (-.44, -.03+.03*i, .12)], .018)
    box(mat("14161a", .5), b, (-.44, .02, .1), (.12, .16, .1), bevel=.015); stub(b, (.34, -.02, .46), (.5, -.08, .38 if not act else .55), (.56, -.14, .5 if not act else .82), mat("ffd23f", .4))
    if hurt: cracks(b, (((-.3, -.28, .92), (-.2, -.285, .82), (-.27, -.285, .74), (-.17, -.285, .62)), ((.33, -.28, .5), (.24, -.285, .42), (.3, -.285, .34)))); smoke(b, (.2, 0, .95), phase, 3, "4a4c52", .8)

def mouse(phase, mood, hurt=False):
    """A gaming mouse standing on its cable end: two buttons, scroll wheel, side lights and a cannon."""
    act = mood == "act"; k = math.sin(math.pi*phase) if act else 0; root = joint(None, rot=(0, 0, 42)); feet(root, .19); b = joint(root, (0, .06*k, .14), (6*k, 0, 0)); shell, seam, green = mat(*BLACK), mat("08090b", .6), mat("35f06a", .3, glow=1.4)
    h = Head(shell, b, (0, 0, .54), (.44, .3, .54))
    for s in (1, -1): h.patch(mat('aab4c2', .3), min(s*4, s*84), max(s*4, s*84), lambda a: 82, lambda a: 39-abs(a)*.1, .012)  # left and right button
    h.line(seam, [(0, 88), (0, 62), (0, 46), (0, 34)], .011, .002); h.line(seam, [(-88, 24), (-50, 31), (0, 34), (50, 31), (88, 24)], .011, .002)
    lathe(mat("12141a", .5), h.j, h.at(0, 55, -.05)+Vector((-.045, 0, 0)), [(.1, 0), (.1, .09)], (0, 90, 0)); lathe(green, h.j, h.at(0, 55, -.05)+Vector((-.02, 0, 0)), [(.106, 0), (.106, .04)], (0, 90, 0))
    for s in (1, -1): h.line(green, [(s*78, 12), (s*74, -14), (s*60, -36), (s*36, -50)], [.01, .02, .02, .008], .004)
    for s in (1, -1): h.eye(s*24, 12, .1, (0, 0), 0 if hurt else .34, mat("3a4150", .4), closed=blink(phase)); h.line(mat("454d5e", .4), [(s*8, 21 if not hurt else 28), (s*24, 28), (s*40, 30 if not hurt else 23)], [.022, .03, .016], .02)
    c = joint(h.j, (0, -.27+.07*k, -.05)); steel = mat("aeb8c4", .25, .8); lathe(steel, c, (0, 0, 0), [(.12, 0), (.1, .1), (.1, .24), (.135, .26), (.135, .34), (.09, .34)], (90, 0, 0)); lathe(mat("35f06a" if act else "0a0b0d", glow=2 if act else 0), c, (0, -.31, 0), [(.092, 0), (.092, .032)], (90, 0, 0))
    if act and k > .3: ball(mat("9dffb8", glow=2.2), c, (0, -.42, 0), .12*k)
    tube(mat(*RUBBER), b, [(-.05, .28, .22), (-.1, .46, .16), (-.16, .56, .36), (-.12, .48, .56+.03*SIN(phase)), (-.1, .6, .66+.03*SIN(phase))], .028); box(mat("aeb8c4", .3, .8), b, (-.09, .66, .7+.03*SIN(phase)), (.1, .12, .05), (40, 0, 0), .01)
    if hurt: cracks(h.j, ([h.at(a, e, .004) for a, e in ((44, 52), (36, 40), (52, 30), (44, 14))], [h.at(a, e, .004) for a, e in ((-30, 60), (-18, 48), (-34, 40))])); plaster(h, 50, -8); smoke(b, (.1, .1, 1.05), phase, 3, "4a4c52", .8)

def heatsink(phase, mood, hurt=False, wreck=False):
    """The wall. hurt and wreck are its two damage steps."""
    bad = hurt or wreck; root = joint(None, rot=(0, 0, 20)); feet(root, .2, m=mat("b5642f", .35, .7)); b = joint(root, (0, 0, .14)); alu, cop = mat("ccd6df", .25, .75), mat("c9713a", .28, .75)
    n = 15
    for i in range(n):
        if (hurt and i in (12,)) or (wreck and i in (4, 9, 12, 13)): continue
        tilt = (((i*37) % 11)-5)*(1.6 if wreck else .7 if hurt else 0); box(alu, b, ((((i*13) % 5)-2)*.012*(2 if wreck else 1 if hurt else 0), .06, .14+.074*i), (.98, .52, .028), (0, tilt, 0), .008)
    for x in (-.36, .36):
        for y in (-.04, .18): tube(cop, b, [(x, y, .06), (x, y, .6), (x, y, 1.2 if not (wreck and x > 0) else 1.0)], .034); ball(cop, b, (x, y, 1.2 if not (wreck and x > 0) else 1.0), .036)
    box(cop, b, (0, -.24, .62), (.66, .14, 1.04), bevel=.07); fan(b, (0, -.33, .36), .235, phase*360/7*(0 if wreck else 1), mat("8a4722", .4, .5), mat("e08a4c", .3, .7), broken=3 if wreck else 1 if hurt else 0)
    f = Plate(b, (0, -.315, .87)); brow = mat("7a3b1a", .5, .4)
    look(f, phase, wreck, z=1, r=.11, x=13, angle=9, lid=.36, skin=mat("b8642f", .4, .5), brow=brow, iris="3a1f10", eye_x=.05)
    grin(f, -15, W=10, deep=4 if not bad else 6, curve=-3)
    if bad: cracks(b, (((-.28, -.322, 1.1), (-.2, -.325, .98), (-.29, -.325, .9), (-.22, -.325, .74)), ((.3, -.322, .66), (.22, -.325, .56), (.31, -.325, .46))), .016)
    if wreck: cracks(b, (((.1, -.322, 1.12), (.03, -.325, 1.04), (.1, -.325, .98)), ((-.31, -.322, .3), (-.24, -.325, .2), (-.3, -.325, .13))), .018); smoke(b, (.2, 0, 1.2), phase, 4, "4a4c52", 1.); p = Head(cop, b, (0, 0, -3), (.1, .1, .1))
    if hurt or wreck: j = joint(b, (.2, -.32, 1.06), (0, -28, 0)); box(mat("e9bf8f", .7), j, (0, 0, 0), (.2, .02, .07), bevel=.008); box(mat("fbe3c4", .7), j, (0, -.004, 0), (.06, .022, .066), bevel=.004)

def bsod(phase, mood, hurt=False):
    """idle = asleep and arming, act = armed and ready to blow."""
    on = mood == "act"; root = joint(None, rot=(0, 0, 22)); case = mat(*BLACK); pulse = .5+.5*SIN(phase)
    lathe(case, root, (0, 0, 0), [(.4, .01), (.42, .04), (.36, .09), (.14, .13), (.1, .3)], squash=.75); b = joint(root, (0, 0, .24), (-6, 0, 1.5*SIN(phase) if on else 0)); box(case, b, (0, 0, .42), (1.12, .22, .82), bevel=.09)
    box(mat("1a6cf0" if on else "10141c", .25, glow=.9 if on else 0), b, (0, -.105, .44), (.94, .03, .62), bevel=.05); f = Plate(b, (0, -.125, .46)); white = mat("ffffff" if on else "566072", glow=1.2 if on else .2)
    if on:
        for s in (1, -1): ball(white, f.j, (s*.17, 0, .1), (.045, .014, .075)); f.line(white, [(s*9, 24), (s*17, 25), (s*25, 20)], .014)
        f.line(white, [(-16, -16), (-8, -8), (0, -6), (8, -8), (16, -16)], .02)
    else:
        for s in (1, -1): f.line(white, [(s*24, 8), (s*17, 4), (s*10, 8)], .015)
        f.line(white, [(5*math.cos(q*math.pi/6), -11+5*math.sin(q*math.pi/6)) for q in range(13)], .013)
        for i in range(2):
            q = (phase+i/2) % 1; z = .07+.05*q; tube(mat("9fd0ff", glow=.8), b, [(.36+.1*q, -.12, .82+.38*q+z), (.36+.1*q+z*1.3, -.12, .82+.38*q+z), (.36+.1*q, -.12, .82+.38*q-z*.3), (.36+.1*q+z*1.3, -.12, .82+.38*q-z*.3)], .013)
    lathe(mat("4a5262", .4, .6), b, (0, 0, .82), [(.12, 0), (.12, .05)]); lathe(mat("ff2a1f" if on else "6e1c1a", .2, glow=.3+2*pulse if on else 0), b, (0, 0, .87), [(.095, 0), (.09, .08), (.05, .14), (.005, .155)])

def aio(phase, mood, hurt=False):
    """A liquid cooler: radiator body, glass reservoir and an ice nozzle."""
    act = mood == "act"; k = math.sin(math.pi*phase) if act else 0; root = joint(None, rot=(0, 0, 38)); feet(root, m=mat("2b6f9e", .5)); b = joint(root, (0, .05*k, .15), (5*k, 0, 0)); case = mat("dfe7ee", .35); ice = mat("57d8ff", .1, glow=.35)
    box(case, b, (0, 0, .24), (.62, .48, .46), bevel=.06)
    for i in range(7): box(mat("3a4656", .5), b, (-.21+.07*i, -.235, .25), (.028, .03, .3), bevel=.008)
    lathe(mat("3a4656", .4, .5), b, (0, 0, .46), [(.25, 0), (.25, .07)]); h = Head(mat("8fe6ff", .08, glow=.18), b, (0, 0, .84), (.37, .36, .37)); ball(mat("eafaff", .1), h.j, (0, 0, .33), (.18, .18, .07)); lathe(mat("3a4656", .4, .5), b, (0, 0, 1.18), [(.13, 0), (.13, .08), (.09, .1)])
    h.patch(mat("2fb4ee", .1, glow=.3), -179, 179, lambda a: -8+3*math.sin(math.radians(a*3)+2*math.pi*phase), lambda a: -70, .004, n=60)
    for a, e in ((70, 28), (-62, 34), (96, 6), (20, 56)): ball(mat("f4fdff", .05), h.j, h.at(a, e, -.01), .035)
    for s in (1, -1): h.eye(s*24, 12, .1, (0, 0), 0 if hurt else .24, mat("5fc9ec", .3), iris="14506e", closed=blink(phase)); h.line(mat("f4fdff", .4), [(s*8, 28 if not hurt else 34), (s*24, 34), (s*40, 33 if not hurt else 27)], [.02, .03, .014], .03)
    c = joint(h.j, (0, -.3+.06*k, -.08)); lathe(mat("2a313d", .4, .4), c, (0, 0, 0), [(.1, 0), (.08, .1), (.08, .2), (.12, .24), (.12, .3)], (90, 0, 0)); lathe(ice, c, (0, -.27, 0), [(.095, 0), (.095, .035)], (90, 0, 0))
    if act and k > .3:
        for i in range(6): prism(mat("d9f8ff", .1, glow=1), joint(c, (0, -.4, 0), (0, 60*i, 0)), [(-.02, .03), (.02, .03), (0, .17*k)], .03)
        ball(mat("9deeff", glow=1.4), c, (0, -.4, 0), .08*k)
    for s in (1, -1): tube(mat(*RUBBER), b, [(s*.28, .12, .36), (s*.46, .2, .6), (s*.36, .22, .95), (s*.1, .12, 1.2)], .036)
    if hurt:
        cracks(h.j, ([h.at(a, e, .006) for a, e in ((40, 60), (32, 48), (46, 40), (36, 30))], [h.at(a, e, .006) for a, e in ((-30, 62), (-14, 54), (-20, 42))]), .011, mat("f7feff", .3, glow=.4)); plaster(h, 50, -14)
        for i in range(3): q = (phase+i/3) % 1; ball(ice, b, (.3, -.22-.02*i, .62-.55*q), (.025, .025, .04))
        ball(ice, root, (.32, -.24, .02), (.17, .12, .014))

def energy(phase, mood, hurt=False):
    root = joint(None, (0, 0, .03*abs(SIN(phase*2))), (0, 0, 12)); feet(root); b = joint(root, (0, 0, .13), (0, 4*SIN(phase*2), 0)); body = [(.27, 0), (.33, .05), (.33, .88), (.27, .98)]; sh = Shell(mat("16181d", .25, .4), b, body, 1.)
    lathe(mat("d5dbe2", .2, .8), b, (0, 0, .97), [(.275, 0), (.285, .03), (.25, .035), (.25, .01)]); lathe(mat("d5dbe2", .2, .8), b, (0, 0, -.02), [(.25, 0), (.275, .03)]); lime = mat("8cf02a", .3, glow=.25); sh.wrap(lime, .42, .88, -180, 180, .004, n=8, k=60)
    sh.wrap(lime, .05, .42, lambda z: -5-30*abs(math.sin(z*17)), lambda z: 9+22*abs(math.sin(z*13+1)), .004, n=40)
    f = Head(mat("8cf02a"), b, (0, 0, .66), (.33, .33, .6)); f.o.hide_render = True
    for s in (1, -1): f.eye(s*22, 4, .115, (.1*SIN(phase*3+.2*s), .1*SIN(phase*2)), iris="d9201c"); f.line(mat("14200a", .5), [(s*6, 13), (s*22, 20), (s*40, 21)], [.026, .03, .014], .03)
    mouth(f, W=34, top=-9, curve=5, deep=13); 
    for s in (1, -1): stub(b, (s*.31, 0, .5), (s*.52, -.04, .5), (s*.56, -.08, .8+.05*SIN(phase*2+.25*s)))
    foam = mat("f4fff0", .7); lathe(foam, b, (0, 0, 1.0), [(.2, 0), (.22, .05), (.12, .09)])
    for i in range(6): q = (phase*2+i/6) % 1; a = i*2.4; ball(foam, b, (.14*math.cos(a)*(1+q), .12*math.sin(a), 1.06+.3*math.sin(math.pi*q)), .055*(1.1-q*.6))

def gpu(phase, mood, hurt=False):
    """A graphics card with shades and a laser."""
    act = mood == "act"; root = joint(None, rot=(0, 0, 32)); feet(root, .17); b = joint(root, (0, .03 if act else 0, .15), (4 if act else 0, 0, 0)); case, red = mat(*BLACK), mat("e0322a", .3)
    box(case, b, (0, 0, .6), (.7, .28, 1.18), bevel=.05); box(mat("2f6a45", .5), b, (0, .15, .58), (.72, .03, 1.16), bevel=.008); box(red, b, (0, -.02, .6), (.735, .16, .9), bevel=.03); box(mat("cfd6de", .25, .85), b, (0, .02, 1.21), (.74, .34, .03), bevel=.008)
    for i in range(9): box(mat("e9b530", .3, .8), b, (-.37, .15, .2+.045*i), (.05, .034, .03), bevel=0)
    fan(b, (0, -.15, .3), .235, phase*360/7, mat("4a5262", .4), mat("5a6272", .35, .5), broken=2 if hurt else 0); f = Plate(b, (0, -.145, .84)); lens = mat("ff9a1f" if not act else "fff0a0", .06, glow=.3 if not act else 1.6)
    if hurt: look(f, .1, True, z=3, r=.1, x=12, brow=mat("e8edf2", .5)); 
    fr = mat("0a0b0d", .2); g = joint(f.j, (0, -.09, .03 if not hurt else -.05), (0, 0 if not hurt else 14, 0))
    for s in (1, -1): prism(fr, g, [(s*.02, .08), (s*.28, .09), (s*.27, -.04), (s*.2, -.1), (s*.09, -.1), (s*.03, -.02)], .05, bevel=.02); prism(lens, g, [(s*.045, .06), (s*.255, .065), (s*.245, -.03), (s*.19, -.077), (s*.1, -.077), (s*.055, -.015)], .06, bevel=.012)
    box(fr, g, (0, 0, .05), (.1, .05, .04), bevel=.012); grin(f, -14, W=9, deep=7 if act else 4, curve=3, hurt=hurt)
    tube(mat(*RUBBER), b, [(.35, 0, .52), (.5, -.08, .48), (.48, -.26, .56)], .045); c = joint(b, (.46, -.3, .6)); heat = mat("ff6a1f", glow=2.4 if act else .5)
    box(mat("2a2f3a", .35, .4), c, (0, .02, 0), (.16, .34, .18), bevel=.04); lathe(red, c, (0, -.12, 0), [(.07, 0), (.06, .3), (.085, .32), (.085, .38)], (90, 0, 0)); 
    for i in range(3): lathe(heat, c, (0, -.2-.07*i, 0), [(.078, 0), (.078, .025)], (90, 0, 0))
    ball(heat, c, (0, -.5, 0), (.07, .03, .07) if not act else (.13, .13, .13)); ball(mat("f4f6fa", .5), c, (0, .06, -.12), .075)
    if hurt: cracks(b, (((-.3, -.145, 1.14), (-.2, -.15, 1.05), (-.29, -.15, .96), (-.22, -.15, .84)), ((.3, -.145, .62), (.2, -.15, .54), (.29, -.15, .46)))); smoke(b, (.1, 0, 1.22), phase, 3, "4a4c52", .9)

RAINBOW = ("ff4d4d", "ff9f2e", "ffe03a", "56e05a", "35c9ff", "7a6bff", "ff66c8")

def keyboard(phase, mood, hurt=False):
    """A mechanical keyboard that lobs its own keycaps with a spring."""
    act = mood == "act"; k = math.sin(math.pi*min(1, phase*1.4)) if act else 0; root = joint(None, rot=(0, 0, 30)); feet(root, .2); b = joint(root, (0, 0, .15), (-8*k, 0, 0)); case = mat(*BLACK)
    box(case, b, (0, 0, .52), (.84, .24, 1.0), bevel=.07); box(mat("343b48", .4), b, (0, -.03, .52), (.74, .22, .9), bevel=.05); missing = {(0, 1), (2, 4), (1, 5)} if hurt else set()
    for r in range(3):
        for c in range(6):
            if (r, c) in missing: continue
            col = RAINBOW[(c+r+int(phase*7)) % 7]; j = joint(b, (-.28+.112*c, -.14, .12+.118*r)); box(mat(col, .3, glow=.35), j, (0, -.02, 0), (.096, .07, .1), bevel=.022); box(mat(col, .3, glow=.55), j, (0, -.055, .004), (.066, .02, .068), bevel=.012)
    f = Plate(b, (0, -.145, .78)); look(f, phase, hurt, z=3, r=.115, x=13); grin(f, -10, W=11, deep=9 if act else 6, hurt=hurt)
    s = joint(b, (0, .02, 1.02), (16-60*k if act else 14+3*SIN(phase), 0, 0)); L = .3+.16*k; tube(mat("c5ced8", .25, .8), s, [(.07*math.cos(q*1.05), .07*math.sin(q*1.05), L*q/30) for q in range(31)], .013); lathe(mat("e0322a", .4), s, (0, 0, L), [(.13, 0), (.13, .03)])
    if not act or phase < .25: keycap_at(s, (0, 0, L+.1), "ff66c8")
    tube(mat(*RUBBER), b, [(-.4, .08, .3), (-.56, .14, .2), (-.6, .1, .42), (-.52, .1, .5)], .026); stub(b, (.41, 0, .5), (.55, -.08, .42), (.56, -.14, .58+.03*SIN(phase)))
    if hurt: cracks(b, (((-.33, -.142, .96), (-.24, -.146, .88), (-.32, -.146, .8)), ((.34, -.142, .7), (.27, -.146, .62), (.34, -.146, .55)))); smoke(b, (.24, 0, 1.03), phase, 3, "4a4c52", .8)

# ---------- Props ----------

def keycap_at(parent, at, color, s=1.):
    j = joint(parent, at); lathe(mat(color, .3, glow=.15), j, (0, 0, 0), [(.135*s, -.08*s), (.13*s, -.05*s), (.095*s, .07*s), (.08*s, .085*s)], (0, 0, 45), n=4); return j

def keycap(phase, mood): j = joint(None, (0, 0, .5), (24, 0, 20)); box(mat("ff66c8", .3, glow=.15), j, (0, 0, 0), (.66, .66, .3), bevel=.1); box(mat("ff9adb", .3, glow=.25), j, (0, 0, .15), (.46, .46, .06), bevel=.028); prism(mat("ffffff", .4, glow=.4), j, [(-.12, -.12), (-.05, -.12), (0, .0), (.05, -.12), (.12, -.12), (.03, .14), (-.03, .14)], .02, (0, 0, .185), (-90, 0, 0), .004)
def coolant(phase, mood):
    j = joint(None, (0, 0, .5)); ball(mat("4fd2ff", .08, glow=.4), j, (0, 0, 0), .27); ball(mat("e8fbff", .05, glow=.8), j, (-.09, -.2, .11), (.07, .05, .06))
    for i in range(7): a = 2*math.pi*i/7; prism(mat("c9f4ff", .1, glow=.6), joint(j, (0, .05, 0), (0, 360*i/7, 0)), [(-.06, .22), (.06, .22), (0, .42)], .08)
def click(phase, mood):
    j = joint(None, (0, 0, .5)); ball(mat("35f06a", .15, glow=.6), j, (0, 0, 0), .33); prism(mat("ffffff", .3, glow=1), j, [(-.11, .2), (-.11, -.14), (-.03, -.07), (.03, -.2), (.09, -.17), (.03, -.04), (.14, -.04)], .06, (0, -.32, 0), (0, 0, 0), .008)
def volt(phase, mood):
    j = joint(None, (0, 0, .5), (0, 0, 14)); gold = mat("f6bd2b", .2, .7); lathe(gold, j, (0, .06, 0), [(.4, 0), (.44, .02), (.44, .1), (.4, .12), (.36, .09)], (90, 0, 0)); lathe(mat("7a4d08", .4, .4), j, (0, .02, 0), [(.37, 0), (.37, .04)], (90, 0, 0)); prism(mat("ffe72e", .2, glow=1.1), j, BOLT, .1, (0, -.05, 0), (0, 0, 0), .02)
def plug(phase, mood):
    j = joint(None, (0, 0, .5), (0, -38, 14)); black, steel = mat(*BLACK), mat("cfd6de", .2, .85); box(black, j, (0, 0, .12), (.36, .26, .34), bevel=.07); lathe(black, j, (0, 0, -.2), [(.07, 0), (.1, .16)]); tube(mat(*RUBBER), j, [(0, 0, -.18), (.02, 0, -.34), (.14, 0, -.46)], .05)
    for s in (1, -1): box(steel, j, (s*.09, 0, .4), (.06, .03, .24), bevel=.012)
    glove = mat("ffc928", .5); [ball(glove, j, (.0+.0*i, -.15, .24-.09*i), (.2, .075, .055)) for i in range(4)]; ball(glove, j, (.2, -.02, .1), (.09, .16, .19)); ball(glove, j, (-.15, -.17, .02), (.08, .07, .15), (0, 24, 0))
def chute(phase, mood):
    j = joint(None, (0, 0, .1), (0, 0, 20)); n = 10
    for i in range(n):
        a0, a1 = 2*math.pi*i/n, 2*math.pi*(i+1)/n; vs, fs = [], []; K = 10; M = 8
        for u in range(K+1):
            e = u/K*math.pi/2
            for v in range(M+1): a = a0+(a1-a0)*v/M; puff = 1+.05*math.sin(math.pi*v/M)*math.cos(e); r = .95*math.cos(e)*puff; vs.append((r*math.cos(a), r*math.sin(a), 1.0+.62*math.sin(e)-.07*(1-math.sin(math.pi*v/M))*math.cos(e)**4))
        fs = [(u*(M+1)+v, u*(M+1)+v+1, (u+1)*(M+1)+v+1, (u+1)*(M+1)+v) for u in range(K) for v in range(M)]; me = bpy.data.meshes.new("c"); me.from_pydata(vs, [], fs); o = bpy.data.objects.new("c", me); bpy.context.collection.objects.link(o); _smooth_place(o, mat("f6bd2b" if i % 2 else "ffe08a", .35, .25), j); tube(mat("e9dfc4", .6), j, [(.95*math.cos(a0), .95*math.sin(a0), .94), (.5*math.cos(a0), .5*math.sin(a0), .47), (0, 0, 0)], .008)
def _smooth_place(o, m, parent):
    for p in o.data.polygons: p.use_smooth = True
    o.data.materials.append(m); o.parent = parent; k = o.modifiers.new("s", "SOLIDIFY"); k.thickness = .015

def ram(phase, mood, hurt=False):
    """A DDR5 stick in its motherboard slot. act = scared because an enemy is close."""
    scared = mood == "act"; b = joint(None, (0, 0, 0), (0, 0, 14)); case, gold = mat("1b1f29", .3, .5), mat("f1b936", .25, .85)
    box(mat("14161c", .5), b, (0, 0, .07), (2.0, .2, .14), bevel=.025)
    for s in (1, -1): box(mat("e9edf2", .4), b, (s*1.03, 0, .17), (.1, .2, .34), (0, s*(6+10*scared), 0), .03)
    m = joint(b, (.012*SIN(phase*4) if scared else 0, 0, .05), (0, 0, 0)); box(mat("1f6b45", .5), m, (0, 0, .3), (1.86, .05, .56), bevel=.006)
    for i in range(46):
        if i not in (25, 26): box(gold, m, (-.89+.0396*i, -.028, .08), (.024, .012, .12), bevel=0)
    prism(case, m, [(-.93, .16), (.93, .16), (.93, .56), (.8, .64), (.3, .64), (.22, .59), (-.22, .59), (-.3, .64), (-.8, .64), (-.93, .56)], .15, bevel=.018)
    for s in (1, -1): prism(mat("3c4558", .3, .6), m, [(s*.86, .22), (s*.5, .22), (s*.38, .52), (s*.86, .52)], .02, (0, -.08, 0), bevel=.006); prism(mat("ff4d5e" if scared else "39d98a", .3, glow=.8), m, [(s*.8, .27), (s*.74, .27), (s*.63, .47), (s*.69, .47)], .02, (0, -.09, 0), bevel=.003)
    import colorsys
    for i in range(18):
        c = colorsys.hsv_to_rgb((i/18+phase) % 1, .72, 1) if not scared else (1, .16+.2*(.5+.5*SIN(phase*2)), .14); box(mat("%02x%02x%02x" % tuple(int(v*255) for v in c), .3, glow=1.1), m, (-.8+.0941*i, 0, .665 if abs(i-8.5) > 2.6 else .635), (.0945, .12, .075), bevel=0)
    f = Plate(m, (0, -.08, .42)); look(f, phase, scared, x=10, z=2, r=.075, eye_x=.25 if not scared else .35); grin(f, -8, W=7, deep=5 if not scared else 6, curve=3, hurt=scared)

def vacuum(phase, mood, hurt=False):
    """A robot vacuum. idle = asleep in its dock, act = awake, angry and driving right."""
    on = mood == "act"; b = joint(None, (0, 0, .03+(.012*SIN(phase*2) if on else 0)), (0, 0, 34)); white, dark = mat("eef1f5", .25), mat("23272f", .4); led = mat("ff3a2a" if on else "2fd6c8", .2, glow=1.5 if on else .5)
    lathe(dark, b, (0, 0, 0), [(.6, .0), (.66, .04), (.67, .1), (.66, .3)]); lathe(led, b, (0, 0, .295), [(.668, 0), (.668, .022)]); lathe(white, b, (0, 0, .315), [(.66, 0), (.645, .05), (.6, .075), (.5, .082), (.01, .084)])
    lathe(mat("c9d0d9", .3), b, (0, 0, .398), [(.5, 0), (.49, .008), (.01, .01)]); lathe(dark, b, (0, .2, .4), [(.15, 0), (.15, .07)]); lathe(led, b, (0, .2, .425), [(.153, 0), (.153, .022)]); lathe(white, b, (0, .2, .47), [(.16, 0), (.155, .025), (.12, .035), (.01, .037)])
    f = Head(dark, b, (0, 0, .15), (.675, .675, .42)); f.o.hide_render = True
    f.patch(mat("090b0f", .12), -42, 42, lambda a: 20, lambda a: -14, .012)
    for s in (1, -1):
        if on: f.patch(led, s*20-9, s*20+9, lambda a, s=s: 12+s*(a-s*20)*.7, lambda a: -9, .02); 
        else: f.line(led, [(s*20-9, 6), (s*20, -3), (s*20+9, 6)], .018, .02)
    if not on:
        lathe(mat("2fd6c8", .2, glow=.3+.5*(.5+.5*SIN(phase))), b, (0, -.3, .405), [(.05, 0), (.05, .01)])
        for i in range(2): q = (phase+i/2) % 1; z = .07+.05*q; j = joint(None, (.25+.18*q, -.3, .62+.4*q)); tube(mat("dff6ff", glow=.9), j, [(0, 0, z), (z*1.3, 0, z), (0, 0, -z*.4), (z*1.3, 0, -z*.4)], .016)
    for k in range(3): box(mat("f2a52c", .6), joint(b, (.46, -.42, .02), (0, 0, 120*k+(360*phase if on else 20))), (.11, 0, 0), (.2, .035, .015), (0, 0, 0), .005)
    if on:
        for i in range(4): q = (phase+i/4) % 1; ball(mat("d9d2c4", .95, alpha=.8*(1-q)+.05), b, (.12*math.sin(i*3), .75+.5*q, .08+.16*q), .07+.1*q)

def dock(phase, mood, hurt=False):
    b = joint(None, (0, 0, 0), (0, 0, 34)); white, dark = mat("e4e8ee", .25), mat("23272f", .45)
    prism(dark, joint(b, (0, 0, 0), (0, 0, 90)), [(-.5, 0), (.82, 0), (.82, .06), (.5, .05), (-.5, .012)], 1.0, bevel=.008)
    box(dark, b, (0, .86, .46), (.94, .26, .9), bevel=.09); box(white, b, (0, .84, .5), (.8, .27, .78), bevel=.1); box(mat("2b303a", .3), b, (0, .7, .2), (.62, .05, .22), bevel=.02)
    for s in (1, -1): box(mat("e8b93a", .2, .85), b, (s*.13, .67, .17), (.09, .03, .05), bevel=.008)
    box(mat("39e08a", glow=1.6), b, (0, .7, .72), (.34, .02, .045), bevel=.01); prism(mat("39e08a", glow=1.6), b, [(x*.42, z*.42) for x, z in BOLT], .02, (0, .7, .55), bevel=.002)
