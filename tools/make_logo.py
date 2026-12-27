#!/usr/bin/env python3
"""Logo Szarej Strefy: oryginalny rysunek wektorowy (SVG). Motyw: kwiat maku polnego w stylu portretow postaci (gruby tusz, dwa tony,
promienie, raster) i tablica z nazwa gry. Uzycie: python3 tools/make_logo.py . katalog_wyjsciowy
Herby osmiu miast (TOWNS) sa zmyslone: kazdy bierze sie z gry slow w nazwie. python3 tools/make_logo.py . katalog --webp zapisuje je od razu do textures/ (rsvg-convert)."""
import json, math, os, random, subprocess, sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
REPO, OUT = sys.argv[1], sys.argv[2]
INK, RED, RED2, RED3, CREAM, YEL, GREEN = "#14100f", "#c3202b", "#a01622", "#7c0f1a", "#f5ecd7", "#ffc20e", "#0b6b43"
F = TTFont(os.path.join(REPO, "fonts/Anton-Regular.ttf")); GS = F.getGlyphSet(); CM = F.getBestCmap(); UPM = F["head"].unitsPerEm

def text(s, x, y, size, track=0, anchor="middle", skew=0.0):
    k = size / UPM; adv = [GS[CM[ord(c)]].width * k + track for c in s]; w = sum(adv) - track
    px = x - (w / 2 if anchor == "middle" else 0); d = []
    for c, a in zip(s, adv):
        p = SVGPathPen(GS); GS[CM[ord(c)]].draw(TransformPen(p, (k, 0, skew * k, -k, px, y))); d.append(p.getCommands()); px += a
    return " ".join(d), w

def halftone(idn, col, step, r0, r1, x0, y0, x1, y1, fn):
    o = []; j = 0; y = y0
    while y < y1:
        x = x0 + (step / 2 if j % 2 else 0)
        while x < x1:
            r = r0 + (r1 - r0) * max(0, min(1, fn(x, y)))
            if r > .8: o.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}"/>')
            x += step
        y += step * .866; j += 1
    return f'<g fill="{col}">' + "".join(o) + "</g>"

# ---- mak polny (rysunek wlasny)
CX, CY = 800, 560
PET, PET_D, PET_L, PET_X = "#e2322a", "#ab1a20", "#ff6e4e", "#7a1018"
LEAF, LEAF_D = "#5f9a3c", "#3d6d2a"

def smooth(p, closed=True):
    """Gladka krzywa przez punkty (Catmull-Rom -> Bezier)."""
    n = len(p); g = (lambda i: p[i % n]) if closed else (lambda i: p[max(0, min(n - 1, i))]); d = f"M{p[0][0]:.1f},{p[0][1]:.1f}"
    for i in range(n if closed else n - 1):
        a, b, c, e = g(i - 1), g(i), g(i + 1), g(i + 2)
        d += f" C{b[0] + (c[0] - a[0]) / 6:.1f},{b[1] + (c[1] - a[1]) / 6:.1f} {c[0] - (e[0] - b[0]) / 6:.1f},{c[1] - (e[1] - b[1]) / 6:.1f} {c[0]:.1f},{c[1]:.1f}"
    return d + (" Z" if closed else "")

def petal(idn, mid, half, R, seed, squash=.90, wd=13, blotch=True):
    """Platek: szeroki wachlarz z pofalowanym brzegiem. mid = kierunek w stopniach (0 w prawo, 90 w dol)."""
    r = random.Random(seed); ph = r.uniform(0, 6.3); f = lambda a, q: (CX + q * math.cos(a), CY + q * math.sin(a) * squash)
    A = lambda u: math.radians(mid + half * u); rim = lambda u: R * (1 - .20 * abs(u) ** 3.2) * (1 + .030 * math.sin(u * 7.5 + ph) + .016 * math.sin(u * 17 + ph * 2))
    us = [-1 + 2 * i / 22 for i in range(23)]; edge = [f(A(u), rim(u)) for u in us]
    d = smooth([f(A(-.35), 26)] + [f(A(-.93), R * .42), f(A(-1.02), R * .66)] + edge + [f(A(1.02), R * .66), f(A(.93), R * .42)] + [f(A(.35), 26)])
    lum = lambda u: math.cos(A(u) - math.radians(222))          # swiatlo z lewej gory
    side = 1 if lum(.8) < lum(-.8) else -1
    sh = smooth([f(A(side * .10), 40), f(A(side * .30), R * .45), f(A(side * .22), R * .72), f(A(side * .46), R * .86), f(A(side * .52), R * 1.15), f(A(side * 1.4), R * 1.25), f(A(side * 1.5), R * .5)])
    hi = smooth([f(A(-side * u), R * q) for u, q in ((.80, .60), (.84, .80), (.62, .925), (.30, .955), (.52, .87), (.70, .74))])
    o = f'<clipPath id="{idn}"><path d="{d}"/></clipPath><path d="{d}" fill="{PET}" stroke="{INK}" stroke-width="{wd}" stroke-linejoin="round"/><g clip-path="url(#{idn})"><path d="{sh}" fill="{PET_D}"/><path d="{hi}" fill="{PET_L}"/>'
    for i in range(9):                                          # faldki od nasady i od brzegu
        u = -.84 + 1.68 * i / 8 + r.uniform(-.05, .05); a = r.uniform(.36, .44); b = r.uniform(.60, .80)
        o += f'<path d="{smooth([f(A(u), R * a), f(A(u * 1.03 + .02), R * (a + b) / 2), f(A(u * 1.02), R * b)], False)}" fill="none" stroke="{PET_X}" stroke-width="{wd * .42:.1f}" stroke-linecap="round" opacity=".8"/>'
        if i % 2: o += f'<path d="{smooth([f(A(u + .06), R * 1.02), f(A(u + .04), R * .93), f(A(u + .05), R * r.uniform(.82, .88))], False)}" fill="none" stroke="{INK}" stroke-width="{wd * .5:.1f}" stroke-linecap="round"/>'
    c = f(A(0), R * .30)
    o += halftone("p", PET_X, 17, 0, 6.6, c[0] - R * .75, c[1] - R * .75, c[0] + R * .75, c[1] + R * .75, lambda x, y: 1.45 - math.hypot(x - CX, (y - CY) / squash) / (R * .46))
    if blotch:
        o += f'<path d="{smooth([f(A(-.42), 20), f(A(-.60), R * .27), f(A(-.40), R * .43), f(A(-.16), R * .415), f(A(0), R * .435), f(A(.18), R * .415), f(A(.42), R * .43), f(A(.60), R * .27), f(A(.42), 20)])}" fill="#17101a"/>'
        o += f'<path d="{smooth([f(A(-.42), R * .30), f(A(-.30), R * .365), f(A(-.20), R * .345)], False)}" fill="none" stroke="#5a3f66" stroke-width="{wd * .55:.1f}" stroke-linecap="round"/>'
    return o + f'</g><path d="{d}" fill="none" stroke="{INK}" stroke-width="{wd}" stroke-linejoin="round"/>'

def heart(wd=13):
    """Srodek kwiatu: wieniec precikow i makowka z gwiazda znamion."""
    r = random.Random(3); o = ""; f = lambda a, q: (CX + q * math.cos(a), CY + 2 + q * math.sin(a) * .90)
    for ring, n, q0 in ((0, 26, 128), (1, 20, 100)):
        for i in range(n):
            a = 2 * math.pi * (i + ring * .5) / n + r.uniform(-.05, .05); q = q0 + r.uniform(-9, 9); x, y = f(a, q); x0, y0 = f(a + r.uniform(-.1, .1), 40)
            o += f'<path d="M{x0:.0f},{y0:.0f} L{x:.0f},{y:.0f}" stroke="#4b3556" stroke-width="4.5"/><ellipse cx="{x:.1f}" cy="{y:.1f}" rx="12.5" ry="8.5" transform="rotate({math.degrees(a) + 90 + r.uniform(-25, 25):.0f} {x:.1f} {y:.1f})" fill="{"#2c1d35" if ring == 0 else "#3d2a49"}" stroke="{INK}" stroke-width="4"/><circle cx="{x - 3:.1f}" cy="{y - 3:.1f}" r="2.6" fill="#a98bb8"/>'
    pt = [f(2 * math.pi * i / 40, 66 + (4.5 if i % 4 == 0 else -1.5 if i % 4 == 2 else 1)) for i in range(40)]; d = smooth(pt)
    o += f'<clipPath id="cap"><path d="{d}"/></clipPath><path d="{d}" fill="#a9c464" stroke="{INK}" stroke-width="{wd * .9:.1f}"/><g clip-path="url(#cap)"><path d="M{CX + 14},{CY - 80} C{CX + 44},{CY - 20} {CX + 30},{CY + 40} {CX - 30},{CY + 80} L{CX + 90},{CY + 90} L{CX + 90},{CY - 80} Z" fill="#7a9a44"/><path d="M{CX - 50},{CY - 8} C{CX - 46},{CY - 34} {CX - 28},{CY - 48} {CX - 8},{CY - 52}" fill="none" stroke="#d9ea9c" stroke-width="9" stroke-linecap="round"/></g>'
    for i in range(10):
        x, y = f(2 * math.pi * i / 10 - .3, 53); o += f'<path d="M{CX},{CY + 2} L{x:.1f},{y:.1f}" stroke="#2c1d35" stroke-width="10.5" stroke-linecap="round"/>'
    return o + f'<circle cx="{CX}" cy="{CY + 2}" r="11" fill="#2c1d35"/><path d="{d}" fill="none" stroke="{INK}" stroke-width="{wd * .9:.1f}"/>'

def stem(p, w=26, wd=13, hairs=True, seed=1):
    r = random.Random(seed); d = smooth(p, False); o = ""
    if hairs:                                                   # mak polny ma szorstka, owlosiona lodyge
        for (x0, y0), (x1, y1) in zip(p, p[1:]):
            L = math.hypot(x1 - x0, y1 - y0); nx, ny = -(y1 - y0) / L, (x1 - x0) / L
            for i in range(int(L / 20)):
                t = (i + .5) / (L / 20); s = -1 if i % 2 else 1; x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t; h = w * .5 + r.uniform(13, 20)
                o += f'<path d="M{x:.0f},{y:.0f} L{x + nx * s * h:.0f},{y + ny * s * h - 5:.0f}" stroke="{INK}" stroke-width="4.5" stroke-linecap="round"/>'
    return o + f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{w + 2 * wd * .8:.0f}" stroke-linecap="round"/><path d="{d}" fill="none" stroke="{LEAF}" stroke-width="{w}" stroke-linecap="round"/><path d="{d}" fill="none" stroke="{LEAF_D}" stroke-width="{w * .36:.0f}" stroke-linecap="round" transform="translate({w * .28:.0f} 0)"/>'

def leaf(x, y, ang, L, seed, wd=13, flip=1):
    """Pierzasto wcinany lisc."""
    r = random.Random(seed); a = math.radians(ang); T = lambda u, v: (x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a)); bend = lambda u: flip * 46 * (u / L) ** 2 * (L / 330)
    top, bot = [], []; n = 5
    for i in range(n):
        u = L * (.14 + .17 * i); h = L * (.27 - .036 * i) * r.uniform(.9, 1.1); q = L * .038
        top += [T(u - L * .055, bend(u) - q), T(u + L * .115, bend(u + L * .11) - h), T(u + L * .075, bend(u) - q * 1.25)]; bot += [T(u - L * .055, bend(u) + q), T(u + L * .115, bend(u + L * .11) + h), T(u + L * .075, bend(u) + q * 1.25)]
    pt = [T(0, 0)] + top + [T(L, bend(L))] + bot[::-1]; d = "M" + " L".join(f"{p:.1f},{q:.1f}" for p, q in pt) + " Z"
    low = [T(0, 0)] + [T(L * k / 8, bend(L * k / 8)) for k in range(1, 9)] + bot[::-1]; dl = "M" + " L".join(f"{p:.1f},{q:.1f}" for p, q in low) + " Z"; mid = smooth([T(L * k / 6, bend(L * k / 6)) for k in range(6)], False)
    return f'<path d="{d}" fill="{LEAF}" stroke="{INK}" stroke-width="{wd}" stroke-linejoin="round"/><path d="{dl}" fill="{LEAF_D}"/><path d="{d}" fill="none" stroke="{INK}" stroke-width="{wd * .8:.0f}" stroke-linejoin="round"/><path d="{mid}" fill="none" stroke="{INK}" stroke-width="{wd * .5:.1f}" stroke-linecap="round"/>'

def bud(x, y, rot, k=1.0, wd=13):
    """Zwieszony pak: zielone, owlosione dzialki, w szparze widac czerwien."""
    r = random.Random(8); o = f'<g transform="translate({x} {y}) rotate({rot}) scale({k})">'
    for i in range(18):
        a = 2 * math.pi * i / 18; o += f'<path d="M{44 * math.cos(a):.0f},{66 + 70 * math.sin(a):.0f} L{(62 + r.uniform(0, 9)) * math.cos(a):.0f},{66 + (90 + r.uniform(0, 9)) * math.sin(a):.0f}" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>'
    d = "M0,-12 C44,-8 62,44 52,92 C44,130 20,148 0,150 C-20,148 -44,130 -52,92 C-62,44 -44,-8 0,-12 Z"
    return o + f'<path d="{d}" fill="{LEAF}" stroke="{INK}" stroke-width="{wd}"/><path d="M10,-8 C48,0 58,48 49,92 C42,124 20,142 4,146 C28,104 30,40 10,-8 Z" fill="{LEAF_D}"/><path d="M-14,18 C-24,60 -20,108 2,146 C8,110 6,56 -14,18 Z" fill="{PET}" stroke="{INK}" stroke-width="{wd * .6:.0f}" stroke-linejoin="round"/><path d="M-38,40 C-42,58 -42,78 -38,94" fill="none" stroke="#a8d077" stroke-width="8" stroke-linecap="round"/></g>'

def plant(wd=13):
    """Caly kwiat: lodyga, liscie, pak i cztery platki."""
    o = stem([(800, 700), (812, 850), (800, 980), (786, 1240)], 30, wd, seed=2) + stem([(790, 1200), (900, 1010), (1040, 905), (1118, 885), (1150, 925)], 20, wd, seed=5) + bud(1152, 930, -8, .86, wd)
    o += leaf(800, 1010, 206, 330, 4, wd, -1) + leaf(806, 1050, -22, 235, 6, wd, 1)
    o += petal("pb", -90, 74, 372, 11, wd=wd) + petal("pl", 172, 62, 380, 21, wd=wd) + petal("pr", 8, 62, 380, 34, wd=wd) + petal("pf", 90, 66, 338, 47, wd=wd)
    return o + heart(wd)

FR = (412, 118, 776, 1010)                                      # ramka jak przy portretach postaci: x, y, szerokosc, wysokosc
BG, BG2 = "#17706c", "#238a80"

def rays(x, y, R=1300):
    return "".join(f'<path d="M{x},{y} L{x + R * math.cos(t):.0f},{y + R * math.sin(t):.0f} L{x + R * math.cos(t + .16):.0f},{y + R * math.sin(t + .16):.0f} Z" fill="{BG2}"/>' for t in [k * math.pi / 10 + .05 for k in range(20)])

def field(x, y, w, h, bg=None, bg2=None):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{bg or BG}"/>' + rays(CX, CY).replace(BG2, bg2 or BG2) + f'<g opacity=".38">{halftone("f", INK, 23, 0, 9.5, x, y + h * .42, x + w, y + h, lambda a, b: (b - y - h * .45) / (h * .6))}</g>'

def defs():
    x, y, w, h = FR
    return f'<defs><clipPath id="fr"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="34"/></clipPath><clipPath id="low"><path d="M{x},{CY} H{x + w} V{y + h} H{x} Z M0,0 H1700 V{CY} H0 Z M0,{CY} H1700 V{y + h} H0 Z"/></clipPath></defs>'

def badge(wd=13, draw=None, bg=None, bg2=None):
    x, y, w, h = FR; b = lambda g, r, c: f'<rect x="{x - g}" y="{y - g}" width="{w + 2 * g}" height="{h + 2 * g}" rx="{r}" fill="{c}"/>'
    return b(34, 62, INK) + b(22, 52, CREAM) + b(9, 40, INK) + f'<g clip-path="url(#fr)">{field(x, y, w, h, bg, bg2)}</g><g clip-path="url(#low)"><g transform="translate({CX} 600) scale(1.13) translate({-CX} -600)">{(draw or plant)(wd)}</g></g>'

def plate(name="MĄKÓW MAZOWIECKI"):
    rnd = random.Random(4); X0, X1, Y0, Y1 = 62, 1538, 1062, 1356; sk = 26
    pl = lambda g, dx=0, dy=0: f"M{X0-g+sk+dx},{Y0-g+dy} L{X1+g+sk+dx},{Y0-g+dy} L{X1+g-sk+dx},{Y1+g+dy} L{X0-g-sk+dx},{Y1+g+dy} Z"
    t, w = text("SZARA STREFA", 788, 1306, 256, 5, skew=.09)
    cr = []
    for _ in range(15):                                         # pekniecia asfaltu w literach
        x, y = rnd.uniform(130, 1470), rnd.uniform(1090, 1310); a = rnd.uniform(0, 6.3); p = [(x, y)]
        for _ in range(rnd.randint(4, 8)): a += rnd.gauss(0, .7); x += 20 * math.cos(a); y += 20 * math.sin(a); p.append((x, y))
        cr.append("M" + "L".join(f"{a:.0f},{b:.0f}" for a, b in p))
    tw = max(300, text(name, 800, 1431, 46, 7)[1]); a = 800 - tw / 2
    return f'''<path d="{pl(16, 14, 18)}" fill="#000" opacity=".35"/><path d="{pl(16)}" fill="{INK}"/><path d="{pl(4)}" fill="{YEL}"/><path d="{pl(-8)}" fill="{INK}"/><path d="{pl(-14)}" fill="#33373d"/>
<clipPath id="pl"><path d="{pl(-14)}"/></clipPath><g clip-path="url(#pl)">{"".join(f'<circle cx="{rnd.uniform(40,1570):.0f}" cy="{rnd.uniform(1060,1360):.0f}" r="{rnd.uniform(1,2.6):.1f}" fill="{rnd.choice(["#4a4f57","#24272b","#5a606a"])}"/>' for _ in range(900))}</g>
<path d="{t}" transform="translate(9 11)" fill="{INK}" stroke="{INK}" stroke-width="20" stroke-linejoin="round"/><path d="{t}" fill="{INK}" stroke="{INK}" stroke-width="15" stroke-linejoin="round"/><path d="{t}" fill="{CREAM}"/>
<clipPath id="tx"><path d="{t}"/></clipPath><g clip-path="url(#tx)"><path d="M0,1222 H1600 V1400 H0 Z" fill="#cfc4ab"/>{halftone("t", "#cfc4ab", 14, .2, 6.6, 60, 1160, 1545, 1226, lambda x, y: (y - 1160) / 62)}<path d="{' '.join(cr)}" fill="none" stroke="#6d675b" stroke-width="4" stroke-linejoin="round"/></g>
<rect x="{a - 38:.0f}" y="1368" width="{tw + 76:.0f}" height="84" rx="16" fill="{INK}"/><rect x="{a - 30:.0f}" y="1376" width="{tw + 60:.0f}" height="68" rx="11" fill="#fff"/><rect x="{a - 24:.0f}" y="1382" width="{tw + 48:.0f}" height="56" rx="8" fill="{GREEN}"/><path d="{text(name, 800, 1431, 46, 7)[0]}" fill="#fff"/>'''

def svg(body, vb="0 0 1600 1600"):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}">{defs()}{body}</svg>'

def horizontal():
    t, w = text("SZARA STREFA", 1330, 760, 420, 9, anchor="start", skew=.09); b, bw = text("MĄKÓW MAZOWIECKI", 0, 0, 74, 12); x = 1330 + w / 2
    return f'''{badge(14)}<path d="{t}" transform="translate(12 15)" fill="{INK}" stroke="{INK}" stroke-width="26" stroke-linejoin="round"/><path d="{t}" fill="{INK}" stroke="{INK}" stroke-width="22" stroke-linejoin="round"/><path d="{t}" fill="{CREAM}"/>
<clipPath id="th"><path d="{t}"/></clipPath><g clip-path="url(#th)"><path d="M1300,615 H3800 V780 H1300 Z" fill="#cfc4ab"/>{halftone("t", "#cfc4ab", 20, .2, 9.6, 1300, 520, 1360 + w + 60, 620, lambda x, y: (y - 520) / 90)}</g>
<rect x="{x-bw/2-46:.0f}" y="836" width="{bw+92:.0f}" height="128" rx="24" fill="{INK}"/><rect x="{x-bw/2-35:.0f}" y="847" width="{bw+70:.0f}" height="106" rx="16" fill="#fff"/><rect x="{x-bw/2-27:.0f}" y="855" width="{bw+54:.0f}" height="90" rx="11" fill="{GREEN}"/><path d="{text("MĄKÓW MAZOWIECKI", x, 932, 74, 12)[0]}" fill="#fff"/>''', w

def icon():
    """Ikona: sam kwiat na promieniach."""
    x, y, s = 330, 90, 940; r = 180
    return f'<clipPath id="ic"><rect x="{x}" y="{y}" width="{s}" height="{s}" rx="{r}"/></clipPath><g clip-path="url(#ic)">{field(x, y, s, s)}{plant(17)}</g><rect x="{x + 13}" y="{y + 13}" width="{s - 26}" height="{s - 26}" rx="{r - 13}" fill="none" stroke="{INK}" stroke-width="26"/>'

# ---------------------------------------------------------------- herby pozostalych miast: zmyslone, z gry slow w nazwie, ta sama kreska
def pa(d, fill="none", sw=13, st=INK, ex=""):
    return f'<path d="{d}" fill="{fill}" stroke="{st}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round" {ex}/>'

def shape(idn, d, base, inside, wd=13):
    """Ksztalt z cieniami przycietymi do obrysu."""
    return f'<clipPath id="{idn}"><path d="{d}"/></clipPath>' + pa(d, base, wd) + f'<g clip-path="url(#{idn})">{inside}</g>' + pa(d, "none", wd)

def ear(x, y, ang, k=1.0, wd=13):
    """Klos zboza."""
    o = f'<g transform="translate({x} {y}) rotate({ang}) scale({k})">' + pa("M0,20 C-6,150 8,260 0,420", sw=30) + pa("M0,20 C-6,150 8,260 0,420", sw=12, st="#b98a2a")
    for i in range(6):
        for s in (-1, 1):
            yy = -150 + i * 34; o += pa(f"M{s * 14},{yy - 6} L{s * (46 + i * 3)},{yy - 118}", sw=5)
    for i in range(6):
        for s in (-1, 1):
            yy = -150 + i * 34; o += f'<g transform="translate({s * 21} {yy}) rotate({s * 24})"><ellipse rx="17" ry="33" fill="#e9b53a" stroke="{INK}" stroke-width="{wd * .75:.1f}"/><path d="M4,-22 C14,-4 12,14 2,26" fill="none" stroke="#b57f1c" stroke-width="7" stroke-linecap="round"/></g>'
    return o + f'<ellipse cx="0" cy="-184" rx="16" ry="34" fill="#f3c955" stroke="{INK}" stroke-width="{wd * .75:.1f}"/></g>'

def bula(wd=13):
    """Bultusk: kajzerka z makiem na dwoch klosach."""
    A, B, C, D = "#e39a3c", "#b9651f", "#ffd083", "#7d3d12"; cy = 545; sq = .86; r = random.Random(5)
    f = lambda a, q: (CX + q * math.cos(a), cy + q * math.sin(a) * sq)
    o = ear(640, 900, -38, 1.0, wd) + ear(960, 900, 38, 1.0, wd); n = 5; R = 352; rim = lambda a: R * (.90 + .13 * abs(math.sin((a + .55) * n / 2)) ** .55)
    out = smooth([f(2 * math.pi * i / 90, rim(2 * math.pi * i / 90)) for i in range(90)]); ins = f'<ellipse cx="{CX + 70}" cy="{cy + 90}" rx="{R * 1.05}" ry="{R * .92}" fill="{A}"/>'
    ins = ""
    for i in range(n):                                          # piec zawinietych plastrow
        a0 = 2 * math.pi * i / n - .55; tw = .95; g = lambda t, da=0.0: f(a0 + da - tw * (1 - t) ** 1.3, 30 + (R * 1.05 - 30) * t)
        seg = smooth([g(t / 8) for t in range(9)] + [f(a0 + 2 * math.pi / n * u, R * 1.12) for u in (.25, .5, .75)] + [g(t / 8, 2 * math.pi / n) for t in range(8, -1, -1)])
        lum = math.cos(a0 + math.pi / n - math.radians(230)); ins += pa(seg, A if lum > -.45 else "#d0832c", wd * .9)
        ins += pa(smooth([g(t / 8, .05) for t in range(1, 9)] + [g(t / 8, .10 + .30 * (t / 8) ** .8) for t in range(8, 0, -1)]), B, 0, "none")
        ins += pa(smooth([g(t, 2 * math.pi / n - .30) for t in (.38, .52, .66, .80)], False), "none", 26, C if lum > -.3 else A)
        ins += pa(smooth([g(t / 8) for t in range(9)], False), "none", wd)
    ins += halftone("b", D, 17, 0, 6.4, CX - R, cy - R, CX + R, cy + R, lambda x, y: ((x - CX) * .55 + (y - cy)) / R - .28)
    for _ in range(120):                                        # mak na skorce
        a, q = r.uniform(0, 6.283), R * math.sqrt(r.uniform(.02, .74)); x, y = f(a, q); ins += f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="7" ry="5" transform="rotate({r.uniform(0, 180):.0f} {x:.0f} {y:.0f})" fill="#2a2433"/>'
    return o + shape("bu", out, A, ins, wd) + f'<ellipse cx="{CX}" cy="{cy}" rx="38" ry="32" fill="{A}" stroke="{INK}" stroke-width="{wd * .9:.1f}"/><path d="M{CX - 18},{cy - 8} C{CX - 8},{cy - 18} {CX + 6},{cy - 18} {CX + 14},{cy - 12}" fill="none" stroke="{C}" stroke-width="8" stroke-linecap="round"/>'

def reed(x, y, h, lean, wd=13):
    """Palka wodna."""
    x2 = x + lean; o = pa(f"M{x},{y} C{x},{y - h * .4:.0f} {x2 - lean * .3:.0f},{y - h * .7:.0f} {x2},{y - h}", sw=34) + pa(f"M{x},{y} C{x},{y - h * .4:.0f} {x2 - lean * .3:.0f},{y - h * .7:.0f} {x2},{y - h}", sw=14, st=LEAF)
    return o + f'<g transform="translate({x2} {y - h}) rotate({lean * .12:.0f})"><path d="M0,-150 V-90" stroke="{INK}" stroke-width="12" stroke-linecap="round"/><rect x="-27" y="-100" width="54" height="172" rx="27" fill="#8a4f22" stroke="{INK}" stroke-width="{wd}"/><path d="M8,-88 C22,-60 22,30 6,60 Z" fill="#5c3010"/><path d="M-11,-70 V10" stroke="#c98445" stroke-width="9" stroke-linecap="round"/></g>'

def chrzaszcz(wd=13):
    """Krzasnysz: jelonek w trzcinie."""
    A, B, C = "#8f3a1c", "#5b1f10", "#d9774a"; o = reed(520, 1180, 560, -40, wd) + reed(1075, 1180, 640, 45, wd) + reed(640, 1200, 300, -20, wd)
    for s in (-1, 1):                                           # odnoza i czulki
        for (x0, y0), (x1, y1), (x2, y2), (x3, y3) in (((90, 500), (232, 452), (300, 352), (352, 330)), ((130, 620), (290, 620), (366, 700), (420, 690)), ((110, 740), (246, 806), (290, 926), (344, 968))):
            d = f"M{CX + s * x0},{y0} L{CX + s * x1},{y1} L{CX + s * x2},{y2} L{CX + s * x3},{y3}"; o += pa(d, sw=48) + pa(d, sw=24, st=A) + pa(f"M{CX + s * x1},{y1} L{CX + s * x2},{y2}", sw=9, st=C)
            o += pa(f"M{CX + s * x3},{y3} l{s * 26},-16 M{CX + s * x3},{y3} l{s * 26},18", sw=11)
        o += pa(smooth([(CX + s * 60, 372), (CX + s * 130, 330), (CX + s * 176, 340), (CX + s * 214, 306)], False), sw=15); o += "".join(f'<ellipse cx="{CX + s * (214 + i * 15)}" cy="{306 - i * 14}" rx="17" ry="9" transform="rotate({s * 50} {CX + s * (214 + i * 15)} {306 - i * 14})" fill="{C}" stroke="{INK}" stroke-width="7"/>' for i in range(3))
    for s in (-1, 1):                                           # rogi
        X = lambda v: CX + s * v
        d = smooth([(X(20), 372), (X(66), 330), (X(120), 262), (X(148), 186), (X(134), 112), (X(84), 62), (X(38), 60), (X(60), 84), (X(92), 128), (X(98), 176), (X(52), 168), (X(84), 206), (X(74), 246), (X(40), 288), (X(8), 316)])
        o += shape(f"ro{s}", d, "#a8441f", pa(smooth([(X(30), 372), (X(100), 300), (X(150), 190), (X(134), 110), (X(190), 90), (X(210), 300), (X(80), 420)]), B, 0, "none") if s > 0 else pa(smooth([(X(118), 240), (X(136), 184), (X(124), 126)], False), sw=11, st=C), wd)
    o += shape("gl", smooth([(CX - 92, 392), (CX - 84, 330), (CX, 304), (CX + 84, 330), (CX + 92, 392), (CX, 430)]), A, f'<path d="M{CX + 10},290 H{CX + 120} V440 H{CX + 40} Z" fill="{B}"/>', wd) + "".join(f'<circle cx="{CX + s * 66}" cy="352" r="17" fill="{INK}"/><circle cx="{CX + s * 66 - 5}" cy="346" r="5.5" fill="{CREAM}"/>' for s in (-1, 1))
    ely = smooth([(CX, 470), (CX + 110, 474), (CX + 178, 552), (CX + 186, 690), (CX + 138, 850), (CX, 954), (CX - 138, 850), (CX - 186, 690), (CX - 178, 552), (CX - 110, 474)])
    ins = f'<path d="M{CX + 60},440 C{CX + 150},600 {CX + 110},830 {CX - 20},960 H{CX + 240} V440 Z" fill="{B}"/>' + pa(smooth([(CX - 128, 560), (CX - 142, 660), (CX - 118, 770)], False), sw=28, st=C) + pa(smooth([(CX - 92, 520), (CX - 104, 534)], False), sw=20, st=C) + halftone("e", B, 17, 0, 6.8, CX - 200, 460, CX + 200, 970, lambda x, y: (y - 620) / 330 + (x - CX) / 500)
    for s in (-1, 1): ins += pa(smooth([(CX + s * 62, 500), (CX + s * 84, 660), (CX + s * 40, 880)], False), sw=6, st="#3a120a")
    o += shape("el", ely, A, ins + pa(f"M{CX},470 V960", sw=wd * .8), wd) + pa(smooth([(CX - 34, 470), (CX + 34, 470), (CX, 540)]), "#d9774a", wd * .8)
    pro = smooth([(CX - 146, 482), (CX - 158, 430), (CX - 108, 388), (CX, 376), (CX + 108, 388), (CX + 158, 430), (CX + 146, 482), (CX, 504)])
    return o + shape("pr", pro, "#a8441f", f'<path d="M{CX + 40},360 C{CX + 90},420 {CX + 70},480 {CX + 20},520 H{CX + 200} V360 Z" fill="{B}"/>' + pa(smooth([(CX - 118, 436), (CX - 70, 412), (CX - 14, 406)], False), sw=17, st=C), wd)

def but(wd=13):
    """Piechanow: but piechura w marszu, ze skarpeta i skrzydelkiem."""
    A, B, C = "#b8692b", "#7c3f14", "#eba45c"; o = '<g transform="rotate(-9 800 600)">'
    for i, (l, y) in enumerate(((330, 0), (280, 62), (214, 122))):  # skrzydelko przy cholewce
        d = smooth([(1010, 420 + y * .7), (1090, 330 + y), (1010 + l, 270 + y), (1000 + l, 330 + y), (1100, 440 + y * .8), (1016, 500 + y * .6)]); o += shape(f"sk{i}", d, "#f5ecd7", pa(smooth([(1060, 470 + y * .8), (1160, 400 + y), (1010 + l, 318 + y), (1030 + l, 420 + y)]), "#cfc4ab", 0, "none"), wd)
    so = smooth([(706, 262), (820, 232), (980, 238), (1040, 262), (1040, 380), (700, 380)]); o += shape("sc", so, "#c3202b", "".join(f'<path d="M{700 + i * 34},230 V390" stroke="#7c0f1a" stroke-width="9"/>' for i in range(11)) + f'<rect x="690" y="262" width="360" height="26" fill="{CREAM}"/>', wd)
    up = "M700,330 C730,316 1010,316 1046,330 C1058,440 1052,560 1070,660 C1082,720 1080,760 1076,800 L470,800 C420,800 404,760 420,716 C440,662 520,640 590,606 C660,570 690,440 700,330 Z"
    ins = f'<path d="M1000,310 C980,480 1000,640 960,820 H1120 V310 Z" fill="{B}"/><path d="M400,770 C560,740 760,760 1100,730 V820 H400 Z" fill="{B}"/>' + pa(smooth([(470, 716), (520, 684), (590, 660)], False), sw=24, st=C) + pa("M742,372 C738,420 728,470 716,506", sw=18, st=C) + halftone("bt", B, 17, 0, 6.6, 420, 420, 1090, 800, lambda x, y: (x - 700) / 330 + (y - 760) / 420)
    ins += pa(smooth([(560, 800), (556, 730), (600, 668), (660, 640)], False), sw=wd * .7) + pa("M880,800 C860,720 900,640 1070,630", sw=wd * .7) + pa("M892,790 C876,724 912,656 1066,648", sw=5, st=C, ex='stroke-dasharray="16 12"')
    o += shape("bo", up, A, ins, wd) + pa("M700,330 C730,316 1010,316 1046,330 C1050,352 1050,372 1050,388 C980,374 760,374 694,390 C698,366 700,350 700,330 Z", "#4a4f57", wd)
    to = smooth([(700, 392), (764, 396), (748, 520), (690, 640), (606, 690), (572, 640), (650, 560), (686, 470)]); o += pa(to, "#8c4a1a", wd * .8)
    for i, (x, y, a) in enumerate(((730, 432, 6), (716, 492, 14), (686, 552, 28), (644, 604, 40))):      # sznurowki
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a)); p = [(x - 62 * ca, y - 62 * sa * .6 + 10), (x + 66 * ca, y + 58 * sa - 8)]; d = f"M{p[0][0]:.0f},{p[0][1]:.0f} L{p[1][0]:.0f},{p[1][1]:.0f}"; o += pa(d, sw=34) + pa(d, sw=17, st=YEL) + "".join(f'<circle cx="{q[0]:.0f}" cy="{q[1]:.0f}" r="15" fill="#d7dbe0" stroke="{INK}" stroke-width="7"/>' for q in p)
    for d in (smooth([(742, 400), (640, 330), (580, 380), (650, 420), (742, 404)]), smooth([(746, 400), (800, 470), (870, 470), (840, 410), (746, 398)])): o += pa(d, sw=30) + pa(d, sw=15, st=YEL)
    z = [(396, 792), (1096, 782), (1112, 846)]; x = 1100
    while x > 420: z += [(x, 890), (x - 42, 890), (x - 50, 858), (x - 72, 858)]; x -= 76
    z += [(404, 868), (380, 830)]; o += pa("M" + " L".join(f"{a},{b}" for a, b in z) + " Z", "#33373d", wd) + pa("M410,816 L1092,804", sw=10, st="#6a727c")
    o += "</g>"
    return o

def ziemia(wd=13):
    o = ""
    for x, y, s in ((500, 990, 1), (620, 1000, -1), (980, 1000, 1), (1096, 990, -1)): o += "".join(pa(f"M{x + k * 16},{y} Q{x + k * 20 + s * 8},{y - 60} {x + k * 34 + s * 10},{y - 96 + abs(k) * 18}", sw=24) + pa(f"M{x + k * 16},{y} Q{x + k * 20 + s * 8},{y - 60} {x + k * 34 + s * 10},{y - 96 + abs(k) * 18}", sw=9, st="#8fc060") for k in (-1, 0, 1))
    return o + pa(smooth([(300, 985), (520, 960), (800, 950), (1080, 960), (1300, 985), (1300, 1300), (300, 1300)]), "#a57a45", wd) + "".join(f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r * .6:.0f}" fill="#d2ad74" stroke="{INK}" stroke-width="7"/>' for x, y, r in ((600, 1000, 20), (930, 992, 15), (780, 1012, 12)))

def rleaf(x, y, ang, L, wd=13):
    """Zabkowany lisc rozy."""
    a = math.radians(ang); T = lambda u, v: (x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a)); h = lambda t: L * .30 * math.sin(math.pi * t ** .8)
    side = lambda s: [q for i in range(1, 9) for q in (T(L * (i / 9 - .035), s * h(i / 9) * .90), T(L * (i / 9 + .03), s * h(i / 9) * 1.10))]; pt = [T(0, 0)] + side(-1) + [T(L, 0)] + side(1)[::-1]; d = "M" + " L".join(f"{p:.1f},{q:.1f}" for p, q in pt) + " Z"
    lo = "M" + " L".join(f"{p:.1f},{q:.1f}" for p, q in [T(0, 0), T(L, 0)] + side(1)[::-1]) + " Z"; o = pa(d, LEAF, wd) + f'<path d="{lo}" fill="{LEAF_D}"/>' + pa(d, "none", wd * .8) + pa("M%.0f,%.0f L%.0f,%.0f" % (*T(0, 0), *T(L * .94, 0)), sw=wd * .5)
    return o + "".join(pa("M%.0f,%.0f L%.0f,%.0f" % (*T(L * t, 0), *T(L * (t + .11), s * h(t + .11) * .72)), sw=5) for t in (.2, .38, .56) for s in (-1, 1))

def roza(wd=13):
    """Ruzan: roza z kolcami."""
    A, B, C, D = "#f0567f", "#b3204f", "#ffa3b8", "#7d0f38"; cy = 540; sq = .92; o = pa("M800,820 C812,960 796,1080 786,1260", sw=52) + pa("M800,820 C812,960 796,1080 786,1260", sw=30, st=LEAF) + pa("M808,840 C820,960 804,1080 794,1260", sw=10, st=LEAF_D)
    for x, y, s in ((792, 960, -1), (814, 1010, 1)): o += pa(f"M{x},{y - 22} L{x + s * 44},{y - 16} L{x},{y + 22} Z", "#a8c46a", wd * .7)
    o += rleaf(796, 1000, 203, 330, wd) + rleaf(806, 1010, -24, 320, wd); f = lambda a, q, dx=0, dy=0: (CX + dx + q * math.cos(a), cy + dy + q * math.sin(a) * sq); k = 0
    for ring, (n, R, half, off, dy) in enumerate(((5, 372, 47, -90, 6), (5, 292, 46, -54, 2), (4, 212, 56, -80, -4), (3, 140, 72, -30, -8))):   # kregi platkow od zewnatrz do srodka
        for i in sorted(range(n), key=lambda i: -math.sin(math.radians(off + 360 * i / n)) * (-1)):
            m = math.radians(off + 360 * i / n); H = math.radians(half); P = lambda u, q: f(m + H * u, R * q, 0, dy); lum = math.cos(m - math.radians(228)); k += 1
            rim = [P(u, (1 - .17 * abs(u) ** 3) * (1 + .018 * math.sin(u * 9 + i * 2 + ring))) for u in [-1 + j / 8 for j in range(17)]]; d = smooth([P(-.5, .30), P(-1.02, .62)] + rim + [P(1.02, .62), P(.5, .30)])
            fold = smooth([P(u, .985 * (1 - .17 * abs(u) ** 3)) for u in (-.86, -.5, -.1, .3, .7, .92)] + [P(u, .86 - .07 * math.cos(u * 2)) for u in (.8, .4, 0, -.4, -.8)])      # wywiniety brzeg
            ins = pa(smooth([P(-1.1, .3), P(-1.1, .74), P(-.4, .70), P(.1, .66), P(.6, .70), P(1.1, .76), P(1.1, .3)]), B, 0, "none") + halftone("r", B, 16, 0, 6.2, *(min(q[0] for q in rim) - 60, min(q[1] for q in rim) - 60, max(q[0] for q in rim) + 60, max(q[1] for q in rim) + 60), lambda x, y: 2.3 - math.hypot(x - CX, (y - cy - dy) / sq) / (R * .43))
            o += shape(f"rz{k}", d, A if lum > -.55 else "#dd3f6c", ins + pa(fold, C if lum > -.1 else "#f77f9d", wd * .45), wd)
    sp = [f(.6 + t * .42, 76 - t * 4.1, 0, -10) for t in range(17)]; c = smooth([f(2 * math.pi * i / 16, 84 + 4 * math.sin(i * 2), 0, -10) for i in range(16)])
    return o + shape("rs", c, B, f'<ellipse cx="{CX - 14}" cy="{cy - 26}" rx="62" ry="50" fill="{A}"/>' + pa(smooth(sp, False), sw=wd * .85), wd)

def usta(wd=13):
    """Ustroleka: usta ze zdzblem w zebach."""
    A, B, C, D = "#e02a3c", "#9c1226", "#ff8f8f", "#6b0a18"; cy = 560; o = ""
    op = smooth([(470, 520), (600, 486), (720, 478), (800, 500), (880, 478), (1000, 486), (1130, 520), (1040, 628), (900, 690), (800, 704), (700, 690), (560, 628)])
    te = f'<rect x="440" y="440" width="720" height="300" fill="#3a0a14"/><path d="M500,470 C640,452 960,452 1100,470 C1080,560 960,592 800,594 C640,592 520,560 500,470 Z" fill="{CREAM}" stroke="{INK}" stroke-width="{wd * .7:.1f}"/>' + "".join(pa(f"M{x},460 V{y}", sw=6, st="#8f836c") for x, y in ((590, 556), (658, 578), (728, 590), (800, 594), (872, 590), (942, 578), (1010, 556))) + f'<path d="M620,700 C700,630 900,630 980,700 Z" fill="#e8586a" stroke="{INK}" stroke-width="{wd * .7:.1f}"/>'
    o += shape("ot", op, "#3a0a14", te, wd)
    up = "M392,512 C470,440 590,330 690,322 C740,318 776,346 800,374 C824,346 860,318 910,322 C1010,330 1130,440 1208,512 C1150,520 1090,520 1040,512 C960,500 900,498 860,512 C836,520 818,528 800,528 C782,528 764,520 740,512 C700,498 640,500 560,512 C510,520 450,520 392,512 Z"
    iu = f'<path d="M392,512 C520,470 640,440 720,446 C760,450 780,470 800,474 C820,470 840,450 880,446 C960,440 1080,470 1208,512 V560 H392 Z" fill="{B}"/>' + pa("M560,424 C610,384 652,362 694,360", sw=26, st=C) + pa("M520,456 L532,447", sw=22, st=C) + pa("M880,362 C900,356 920,358 940,364", sw=18, st=C) + halftone("u", D, 17, 0, 6.6, 400, 380, 1210, 540, lambda x, y: (y - 430) / 90 + (x - 1000) / 700)
    lo = "M392,512 C450,524 500,540 552,574 C640,630 720,646 800,646 C880,646 960,630 1048,574 C1100,540 1150,524 1208,512 C1150,650 1010,800 800,804 C590,800 450,650 392,512 Z"
    il = f'<path d="M700,820 C940,800 1080,660 1100,540 L1240,500 V840 H700 Z" fill="{B}"/>' + pa("M578,676 C634,722 700,742 770,744", sw=34, st=C) + pa("M530,634 L540,644", sw=28, st=C) + halftone("l", D, 17, 0, 6.8, 400, 560, 1210, 810, lambda x, y: (y - 690) / 120 + (x - 860) / 520)
    o += shape("lo", lo, A, il, wd) + shape("lu", up, A, iu, wd)
    for x in (640, 720, 800, 880, 960): o += pa(f"M{x},{int(664 + 14 * math.cos((x - 800) / 110))} Q{x + (x - 800) * .06:.0f},700 {x + (x - 800) * .05:.0f},{int(738 - abs(x - 800) * .07)}", sw=5, st=D)
    s = [(850, 566), (960, 612), (1090, 604), (1172, 540), (1192, 470)]; o += pa(smooth(s, False), sw=34) + pa(smooth(s, False), sw=14, st="#c9a53a")      # zdzblo z klosem
    return o + f'<g transform="translate(1192 470) rotate(12) scale(.80)">{ear(0, 0, 0, 1, wd).replace(pa("M0,20 C-6,150 8,260 0,420", sw=30), "").replace(pa("M0,20 C-6,150 8,260 0,420", sw=12, st="#b98a2a"), "")}</g>' + "".join(ear(x, 1030, a, .8, wd) for x, a in ((560, -14), (1040, 14))) + ear(800, 1010, 0, .8, wd)

def blawatek(wd=13):
    """Blawa: blawatek (chaber)."""
    A, B, C, D = "#4a6fe8", "#26409f", "#9db8ff", "#16266b"; cy = 530; sq = .92; o = pa("M800,800 C806,960 798,1080 790,1260", sw=48) + pa("M800,800 C806,960 798,1080 790,1260", sw=26, st="#7f9f6a") + pa("M808,820 C814,960 806,1080 798,1260", sw=9, st="#55754a")
    for x, y, tx, ty, s in ((798, 1120, 470, 800, -1), (800, 1090, 1130, 830, 1)):
        d = smooth([(x, y), (x + s * 120, y - 60), ((x + tx) / 2 + s * 40, (y + ty) / 2 - 20), (tx, ty), ((x + tx) / 2 + s * 70, (y + ty) / 2 + 42), (x + s * 110, y + 6)]); o += shape(f"bl{s}", d, "#7f9f6a", pa(smooth([(x, y), ((x + tx) / 2 + s * 55, (y + ty) / 2 + 12), (tx, ty), (tx, ty + 200), (x, y + 60)]), "#55754a", 0, "none"), wd)
    f = lambda a, q: (CX + q * math.cos(a), cy + q * math.sin(a) * sq); k = 0
    for ring, (n, R, w, r0) in enumerate(((9, 392, .30, 60), (7, 262, .30, 40))):        # lejkowate kwiatki z zabkami
        for i in sorted(range(n), key=lambda i: math.sin(2 * math.pi * i / n + ring * .4 - 1.57)):
            m = 2 * math.pi * i / n + ring * .4 - 1.57; k += 1; lum = math.cos(m - math.radians(228)); P = lambda u, q: f(m + w * u * (.35 + .75 * q), R * q)
            tip = []; T = 5
            for j in range(T): u = -1 + 2 * (j + .5) / T; tip += [P(u - .17, .80 - .03 * abs(u)), P(u, 1.03 - .15 * abs(u) ** 1.5), P(u + .17, .80 - .03 * abs(u))]
            pt = [P(-.42, .14), P(-.62, .40), P(-1.0, .66)] + tip + [P(1.0, .66), P(.62, .40), P(.42, .14)]; d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pt) + " Z"
            s = 1 if math.cos(m + .3 - math.radians(228)) < math.cos(m - .3 - math.radians(228)) else -1
            ins = pa(smooth([P(s * .05, .1), P(s * .25, .5), P(s * .30, .8), P(s * .5, 1.1), P(s * 1.6, 1.1), P(s * 1.4, .1)]), B, 0, "none") + "".join(pa("M%.0f,%.0f L%.0f,%.0f" % (*P(u * .5, .34), *P(u, .82)), sw=5, st=D) for u in (-.7, -.35, 0, .35, .7)) + pa("M%.0f,%.0f L%.0f,%.0f" % (*P(-s * .72, .60), *P(-s * .70, .80)), sw=15, st=C)
            x0, y0 = P(0, .5); ins += halftone("c", D, 16, 0, 6, x0 - 170, y0 - 170, x0 + 170, y0 + 170, lambda x, y: 1.7 - math.hypot(x - CX, (y - cy) / sq) / (R * .34))
            o += shape(f"ch{k}", d, A if lum > -.5 else "#3b5cd0", ins, wd)
    r = random.Random(4)
    for ring, (n, q) in enumerate(((15, 128), (11, 86), (6, 42))):   # fioletowy srodek z pylnikami
        for i in range(n):
            a = 2 * math.pi * i / n + ring * .3; x, y = f(a, q + r.uniform(-8, 8)); x0, y0 = f(a, q * .3); o += pa(f"M{x0:.0f},{y0:.0f} L{x:.0f},{y:.0f}", sw=26) + pa(f"M{x0:.0f},{y0:.0f} L{x:.0f},{y:.0f}", sw=12, st="#8a3fb0") + f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="19" ry="13" transform="rotate({math.degrees(a):.0f} {x:.0f} {y:.0f})" fill="{"#5a2480" if ring == 0 else "#7a35a4"}" stroke="{INK}" stroke-width="6"/><circle cx="{x - 4:.0f}" cy="{y - 4:.0f}" r="4" fill="#f0c8ff"/>'
    return o

def galaz(wd=13):
    o = ""
    br = "M330,905 C520,870 760,888 960,864 C1090,850 1180,870 1290,840"; o += pa(br, sw=78) + pa(br, sw=52, st="#8a5a34") + pa("M340,920 C520,888 760,906 960,882 C1090,868 1180,888 1290,858", sw=16, st="#5a3517") + rleaf(540, 868, -112, 130, wd) + rleaf(1060, 880, 62, 120, wd)
    return o

def sroka(wd=13):
    """Sorock: sroka z cudza obraczka."""
    K, G, Bl, W = "#23262e", "#1f7f74", "#2f62c9", "#f7f2e6"; o = ""
    for i, (dx, c) in enumerate(((58, "#174f6b"), (30, G), (0, Bl))):    # dlugi ogon
        d = smooth([(960 + dx * .2, 740), (1050 + dx, 860), (1130 + dx * 1.2, 1010), (1164 + dx * 1.2, 1130), (1110 + dx, 1140), (1010 + dx * .6, 1000), (900, 820)]); o += shape(f"og{i}", d, c, pa(smooth([(940, 800), (1040 + dx, 960), (1110 + dx, 1140), (1000, 1150), (880, 900)]), K, 0, "none"), wd)
    bd = smooth([(610, 400), (690, 392), (800, 440), (920, 540), (1000, 680), (990, 800), (900, 872), (770, 884), (660, 830), (590, 720), (566, 590), (570, 480)])
    ins = pa(smooth([(560, 380), (700, 380), (800, 460), (700, 560), (600, 610), (540, 560)]), K, 0, "none") + pa(smooth([(700, 900), (840, 850), (930, 760), (1040, 700), (1040, 920)]), "#cfc4ab", 0, "none") + pa(smooth([(800, 900), (900, 820), (980, 760), (1060, 860), (900, 960)]), K, 0, "none") + halftone("sb", "#b9ad92", 16, 0, 6, 600, 640, 960, 890, lambda x, y: (y - 700) / 200)
    o += shape("cb", bd, W, ins, wd)
    wi = smooth([(700, 520), (800, 486), (920, 560), (1010, 680), (1080, 830), (1040, 850), (930, 800), (800, 740), (716, 640)])
    iw = pa(smooth([(700, 500), (820, 470), (900, 560), (840, 610), (730, 600)]), W, 0, "none") + pa(smooth([(780, 640), (900, 640), (1010, 740), (1100, 860), (1000, 870), (840, 780)]), Bl, 0, "none") + pa(smooth([(860, 720), (960, 760), (1090, 860), (980, 880), (840, 790)]), G, 0, "none")
    for (a, b, c, e) in ((740, 630, 950, 660), (770, 680, 1010, 750), (830, 730, 1050, 820)): iw += pa(f"M{a},{b} Q{(a + c) // 2},{(b + e) // 2 - 26} {c},{e}", sw=wd * .7)
    o += shape("sw", wi, K, iw + pa("M806,618 C850,612 890,622 920,642", sw=11, st="#8fb4ff"), wd)
    for x in (742, 826): o += pa(f"M{x},872 L{x - 6},936 M{x - 6},936 l-40,18 M{x - 6},936 l4,30 M{x - 6},936 l36,14", sw=30) + pa(f"M{x},872 L{x - 6},936 M{x - 6},936 l-40,18 M{x - 6},936 l4,30 M{x - 6},936 l36,14", sw=12, st="#6a6f78")
    hd = smooth([(520, 300), (560, 226), (650, 196), (742, 226), (786, 310), (776, 410), (700, 476), (600, 470), (536, 400)])
    o += shape("he", hd, K, pa(smooth([(600, 470), (560, 380), (620, 420), (720, 420), (800, 330), (800, 500)]), "#12141a", 0, "none") + pa(smooth([(590, 262), (640, 236), (700, 244)], False), sw=20, st="#5d7fd6") + pa("M734,280 L742,298", sw=16, st="#5d7fd6") + halftone("sh", "#3d56a0", 16, 0, 5.4, 520, 200, 790, 420, lambda x, y: 1 - math.hypot(x - 640, y - 250) / 150), wd)
    o += f'<circle cx="622" cy="318" r="34" fill="{CREAM}" stroke="{INK}" stroke-width="9"/><circle cx="614" cy="320" r="19" fill="{INK}"/><circle cx="607" cy="312" r="6.5" fill="#fff"/>' + pa("M582,282 Q622,258 664,290", sw=12)
    rg = '<g transform="rotate(14 392 452)"><ellipse cx="392" cy="466" rx="62" ry="70" fill="none" stroke="#14100f" stroke-width="42"/><ellipse cx="392" cy="466" rx="62" ry="70" fill="none" stroke="#ffc20e" stroke-width="20"/><path d="M340,432 C350,410 368,398 388,396" fill="none" stroke="#fff3b8" stroke-width="8" stroke-linecap="round"/></g>'
    o += pa(smooth([(534, 366), (450, 372), (372, 404), (440, 412), (548, 412)]), "#3a3f49", wd) + rg + pa(smooth([(530, 300), (450, 316), (360, 366), (338, 404), (440, 384), (540, 376)]), "#565d69", wd) + pa("M446,338 C420,346 396,358 378,374", sw=9, st="#98a1ae")
    g = "M392,560 L450,584 L436,630 L392,676 L348,630 L334,584 Z"; return o + f'<g transform="rotate(14 392 452) translate(0 -22)">{pa(g, "#7fd8f0", wd * .8)}<path d="M392,560 L450,584 L436,630 L392,676 Z" fill="#3fa6cf"/>{pa(g + " M334,584 H450 M372,584 L392,676 L412,584", "none", 7)}</g>' + "".join(pa(f"M{x},{y - r} L{x + r * .25:.0f},{y - r * .25:.0f} L{x + r},{y} L{x + r * .25:.0f},{y + r * .25:.0f} L{x},{y + r} L{x - r * .25:.0f},{y + r * .25:.0f} L{x - r},{y} L{x - r * .25:.0f},{y - r * .25:.0f} Z", "#fff", 7) for x, y, r in ((300, 520, 34), (486, 690, 26)))

def fit(draw, k, dx=0, dy=0, back=None):
    """Motyw zmniejszony i przesuniety w ramce; back = tlo motywu (ziemia, galaz) przyciete do ramki."""
    return lambda wd=13: (f'<clipPath id="in"><rect x="457" y="0" width="686" height="1300"/></clipPath><g clip-path="url(#in)">{back(wd)}</g>' if back else "") + f'<g transform="translate({800 + dx} {560 + dy}) scale({k}) translate(-800 -560)">{draw(wd / k)}</g>'

TOWNS = {  # id miasta: nazwa, motyw, tlo, promienie
    "makow": ("MĄKÓW MAZOWIECKI", plant, BG, BG2), "pultusk": ("BUŁTUSK", bula, "#234a86", "#2f62a8"), "przasnysz": ("KRZASNYSZ", fit(chrzaszcz, .84, 0, 42), "#d3951a", "#e8b23a"), "ciechanow": ("PIECHANÓW", fit(but, .80, -58, 4, ziemia), "#2f7049", "#3f8a5c"),
    "rozan": ("RUŻAN", roza, "#3a2f6d", "#4e4190"), "ostroleka": ("USTROŁĘKA", fit(usta, .86, -14, -24), "#1b7fa8", "#2f9cc6"), "mlawa": ("BŁAWA", fit(blawatek, .93, 0, 14), "#db8530", "#ee9f4c"), "serock": ("SOROCK", fit(sroka, .80, 44, 6, galaz), "#b3392f", "#cb5142")}

os.makedirs(OUT, exist_ok=True)
open(f"{OUT}/logo.svg", "w").write(svg(badge() + plate(), "20 74 1560 1406"))
open(f"{OUT}/ikona.svg", "w").write(svg(icon(), "330 90 940 940"))
h, w = horizontal(); open(f"{OUT}/logo_poziome.svg", "w").write(svg(h, f"340 60 {1330 + w + 60 - 340:.0f} 1130"))
for k, (nm, draw, b1, b2) in TOWNS.items():                       # winieta menu (herb i tablica) oraz sam herb do list
    open(f"{OUT}/logo_{k}.svg", "w").write(svg(badge(13, draw, b1, b2) + plate(nm), "20 74 1560 1406"))
    open(f"{OUT}/herb_{k}.svg", "w").write(svg(badge(13, draw, b1, b2), "340 30 920 1150"))
if "--webp" in sys.argv:
    from PIL import Image
    def png(n, h):
        subprocess.run(["rsvg-convert", "--unlimited", "-h", str(h), f"{OUT}/{n}.svg", "-o", f"{OUT}/{n}_{h}.png"], check=True); return Image.open(f"{OUT}/{n}_{h}.png").convert("RGBA")
    at = Image.new("RGBA", (8 * 256, 400))                      # textures/herby.webp: rzad duzych (256 x 320) i rzad malych (64 x 80), kolejnosc jak TOWNS
    for i, k in enumerate(TOWNS):
        png(f"logo_{k}", 812).save(f"{REPO}/textures/logo_{k}.webp", lossless=True, quality=90); at.paste(png(f"herb_{k}", 320), (i * 256, 0)); at.paste(png(f"herb_{k}", 1280).resize((64, 80), Image.LANCZOS), (i * 64, 320))
    at.save(f"{REPO}/textures/herby.webp", lossless=True, quality=90)
