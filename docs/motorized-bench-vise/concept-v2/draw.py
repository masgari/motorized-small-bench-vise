#!/usr/bin/env python3
"""Draws the concept v2 SVGs from one 3D model. Run: python3 draw.py

Units are mm. x: from the operator into the vise, y: operator's left, z: up.
x=0 is the front face of the vise body, z=0 is the table top.
Vise sizes were scaled from the dimensioned AliExpress photo. Sizes in y are assumed.
"""
import random
from html import escape
from math import cos, sin, pi, radians, sqrt
from pathlib import Path

OUT = Path(__file__).parent
AX = 17.2          # height of the vise screw
MZ = AX - 24       # height of the motor shaft: two 24-tooth, module 1 gears
GREY, LIGHT, STEEL, DARK = "#8d98a3", "#a9b3bc", "#c9d0d6", "#2b333b"
TEAL, RED, GREEN, GOLD, BRASS = "#3aa79b", "#dc3b30", "#2f9e57", "#f2b632", "#d3ad55"
PCB, WOOD, ORANGE = "#23804a", "#e3c795", "#ee8a3a"

# ---------- vectors ----------
def add(a, b): return tuple(p + q for p, q in zip(a, b))
def sub(a, b): return tuple(p - q for p, q in zip(a, b))
def mul(a, k): return tuple(p * k for p in a)
def dot(a, b): return sum(p * q for p, q in zip(a, b))
def cross(a, b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def unit(a):
    n = sqrt(dot(a, a))
    return mul(a, 1 / n) if n > 1e-12 else (0, 0, 0)

# ---------- solids ----------
def to3(axis, u, v, w):
    return {"x": (w, u, v), "y": (v, w, u), "z": (u, v, w)}[axis]

def area(p):
    return sum(a[0]*b[1] - b[0]*a[1] for a, b in zip(p, p[1:] + p[:1])) / 2

def ears(p):
    """Triangulate a counter-clockwise outline."""
    idx, tris = list(range(len(p))), []
    def turn(a, b, c): return (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0])
    while len(idx) > 3:
        for k in range(len(idx)):
            i, j, m = idx[k-1], idx[k], idx[(k+1) % len(idx)]
            a, b, c = p[i], p[j], p[m]
            if turn(a, b, c) <= 1e-9:
                continue
            if any(turn(a, b, p[q]) >= -1e-9 and turn(b, c, p[q]) >= -1e-9 and turn(c, a, p[q]) >= -1e-9
                   for q in idx if q not in (i, j, m)):
                continue
            tris.append((i, j, m)); idx.pop(k)
            break
        else:
            break
    return tris + [tuple(idx)]

class Model:
    def __init__(self): self.items = []
    def face(self, pts, color):
        n = unit(cross(sub(pts[1], pts[0]), sub(pts[2], pts[1])))
        if n != (0, 0, 0):
            self.items.append(("p", pts, color, n))
    def line(self, a, b, color="#27313a", width=1.0): self.items.append(("s", [a, b], color, width))
    def prism(self, axis, outline, lo, hi, color, line=1.0):
        """Outline is (u, v): y,z for axis x; z,x for axis y; x,y for axis z."""
        p = outline if area(outline) > 0 else outline[::-1]
        top, bot = [to3(axis, u, v, hi) for u, v in p], [to3(axis, u, v, lo) for u, v in p]
        for t in ears(p):
            self.face([top[i] for i in t], color); self.face([bot[i] for i in reversed(t)], color)
        self._sides(p, top, bot, color, line, axis)
    def _sides(self, p, top, bot, color, line, axis, inward=False):
        n, w = len(p), to3(axis, 0, 0, 1)
        norms = []
        for i in range(n):
            j = (i + 1) % n
            q = [bot[i], bot[j], top[j], top[i]]
            if inward: q.reverse()
            self.face(q, color)
            norms.append(unit(cross(sub(q[1], q[0]), sub(q[2], q[1]))))
        if not line: return
        e = 0.05
        for i in range(n):
            j = (i + 1) % n
            for ring, s in ((top, 1), (bot, -1)):
                o = mul(add(norms[i], mul(w, s)), e)
                self.line(add(ring[i], o), add(ring[j], o), width=line)
            if dot(norms[i-1], norms[i]) < 0.85:
                o = mul(add(norms[i-1], norms[i]), e)
                self.line(add(bot[i], o), add(top[i], o), width=line)
    def box(self, x0, x1, y0, y1, z0, z1, color, line=1.0):
        self.prism("z", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1, color, line)
    def cyl(self, axis, u, v, r, lo, hi, color, n=28, line=1.0):
        self.prism(axis, [(u + r*cos(2*pi*i/n), v + r*sin(2*pi*i/n)) for i in range(n)], lo, hi, color, line)
    def tube(self, outer, inner, lo, hi, color, half=False, n=96, line=0.8, dx=0):
        """Ring around the vise screw (axis x). half keeps only y >= 0, for section views."""
        rng = range(n // 2 + 1) if half else range(n)
        ang = [-pi/2 + 2*pi*i/n for i in rng]
        ring = lambda f: [(f(a)*cos(a), AX + f(a)*sin(a)) for a in ang]
        o, i = ring(outer), ring(inner)
        lo, hi = lo + dx, hi + dx
        if half:
            self.prism("x", o + i[::-1], lo, hi, color, line)
            return
        T = lambda p, w: [to3("x", u, v, w) for u, v in p]
        ot, ob, it, ib = T(o, hi), T(o, lo), T(i, hi), T(i, lo)
        for k in range(n):
            m = (k + 1) % n
            self.face([ot[k], ot[m], it[m], it[k]], color); self.face([ob[k], ib[k], ib[m], ob[m]], color)
        self._sides(o, ot, ob, color, line, "x"); self._sides(i, it, ib, color, line, "x", inward=True)

def circle(r): return lambda a: r
def hexa(flat): return lambda a: flat / 2 / cos((a % (pi/3)) - pi/6)
def gear(a, teeth=24, r=12):
    t = (a * teeth / (2*pi)) % 1
    return r + 1 if t < 0.45 else r - 1.2

# ---------- the vise and the pod ----------
def vise(m, table=False, handle=False):
    side = lambda pts: [(z, x) for x, z in pts]
    m.prism("y", side([(0,0), (71.6,0), (71.6,4.4), (10.4,4.4), (10.4,35), (4,28.4), (0,25)]), -13, 13, GREY)
    m.box(10.4, 23.7, -18, 18, 25.8, 36, GREY)
    m.prism("y", side([(.8,0), (23,0), (23,-31.5), (26,-38), (50,-38), (50,-45.3), (14.3,-45.3)]), -11, 11, GREY)
    m.prism("y", side([(54.7,4.5), (73,4.5), (73,27.6), (60,27.6), (54.7,35)]), -13, 13, LIGHT)
    m.box(42.4, 54.7, -18, 18, 26, 36, LIGHT)
    m.box(32.5, 54.7, -6, 6, 4.5, 11, LIGHT)
    m.cyl("x", 0, AX, 4, 11.6, 25, STEEL)
    m.cyl("x", 0, AX, 3.6, 25, 55, STEEL, line=0)
    m.cyl("x", 0, AX, 5.6, 10.45, 11.6, DARK)
    for k in range(24):
        ring = [(25.6 + 1.25*k, 3.9*cos(2*pi*i/20), AX + 3.9*sin(2*pi*i/20)) for i in range(20)]
        for a, b in zip(ring, ring[1:] + ring[:1]): m.line(a, b, "#4b5761", .9)
    up = 12.5 if table else 0
    m.cyl("z", 42.7, 0, 8, -34.5 + up, -32.6 + up, STEEL)
    m.cyl("z", 42.7, 0, 3, -80 + up, -34.5 + up, STEEL)
    m.cyl("z", 42.7, 0, 4.5, -88 + up, -80 + up, STEEL)
    m.cyl("x", 0, -84 + up, 1.4, 24, 62, STEEL)
    m.cyl("x", 0, -84 + up, 3.4, 15, 26, RED); m.cyl("x", 0, -84 + up, 3.4, 60, 71, RED)
    if table: m.box(28.5, 88, -30, 30, -20, -.05, WOOD)
    screw_head(m)

def screw_head(m, dx=0):
    m.cyl("x", 0, AX, 3.4, -2.4 + dx, 0 + dx, STEEL); m.cyl("x", 0, AX, 4.6, -11.7 + dx, -2.4 + dx, STEEL)

def pin(m, dx=0): m.cyl("z", -7 + dx, 0, 1.3, AX - 6.4, AX + 6.4, DARK, n=14)
def hub(m, half=False, dx=0): m.tube(hexa(13), circle(4.7), -20, -2.6, ORANGE, half, dx=dx)
def sleeve(m, half=False, dx=0):
    m.tube(circle(9.6), hexa(13.4), -52, -11, GOLD, half, dx=dx)
    m.tube(gear, hexa(13.4), -11, -5, GOLD, half, n=192, line=.6, dx=dx)
def knob(m, dx=0):
    m.tube(lambda a: 13 if (a*18/(2*pi)) % 1 < .6 else 12, circle(.01), -67, -52.05, RED, n=108, line=.7, dx=dx)

def yoke(m):
    for s in (1, -1):
        y0, y1 = sorted((11.4*s, 15*s))
        m.prism("y", [(-28,-1), (-28,28), (-5,28), (-5,-1)], y0, y1, TEAL)
        for z in (-11, -23):
            y0, y1 = sorted((15.05*s, 17*s)); m.cyl("y", z, 25.4, 2.6, y0, y1, DARK, n=16)

def controls(m):
    m.cyl("z", -36, -9.5, 6.5, 33.05, 36, GREEN); m.cyl("z", -36, 9.5, 6.5, 33.05, 36, RED)

def pod(m):
    m.prism("y", [(33,-1), (33,-46), (29,-50), (-41,-50), (-45,-46), (-45,-1)], -20, 20, TEAL)
    controls(m); yoke(m); knob(m)
    m.tube(circle(9.6), circle(.01), -52, -50.05, GOLD)
    m.box(-50.5, -50.05, -7, 7, -33, -22, DARK)
    m.box(-41, -31, 20.05, 20.6, -38, -33.5, DARK)

def gears_and_motor(m):
    for k in range(1):
        pts = []
        for i in range(192):
            a = 2*pi*(i + .5)/192; r = gear(a + pi/24); pts.append((r*cos(a), MZ + r*sin(a)))
        m.prism("x", pts, -11, -5, GOLD, .6)
    m.cyl("x", 0, MZ, 1.5, -13, -3.5, STEEL, n=14)
    m.box(-22, -13, -6, 6, MZ-5, MZ+5, BRASS); m.box(-37, -22, -6, 6, MZ-5, MZ+5, STEEL)
    m.box(-39, -37, -6.5, 6.5, MZ-6, MZ+6, PCB); m.cyl("x", 0, MZ, 4, -44, -39, DARK)

def section():
    """Pod cut along the middle, seen from the operator's right."""
    m = Model(); vise(m, table=True); pin(m); hub(m, True); sleeve(m, True); knob(m); gears_and_motor(m)
    w = lambda pts: m.prism("y", [(z, x) for x, z in pts], 0, 20, TEAL)
    w([(-1,33), (-46,33), (-46.8,31), (-1,31)]); w([(-46,33), (-50,29), (-48,28.2), (-46.8,31)])
    w([(-50,29), (-50,AX+10), (-48,AX+10), (-48,28.2)]); w([(-50,AX-10), (-50,-41), (-48,-40.2), (-48,AX-10)])
    w([(-50,-41), (-46,-45), (-46,-43), (-48,-40.2)]); w([(-46,-45), (-1,-45), (-1,-43), (-46,-43)])
    w([(-1,-43), (-3,-43), (-3,8), (-1,8)]); w([(-3,26), (-3,31), (-1,31), (-1,26)])
    m.box(-48, -1, 18, 20, -43, 31, "#d5efeb", 0)
    yoke(m); controls(m)
    m.box(-46.6, -45.2, -12.5, 12.5, -39, -16, PCB); m.box(-50.5, -46.6, -6, 6, -33, -22, DARK)
    m.box(-34, -8, -9, 9, -29, -27.6, PCB); m.box(-24, -18, -3, 3, -27.6, -25.6, DARK)
    m.box(-34, -8, -9, 9, -38, -36.6, PCB); m.box(-24, -18, -3, 3, -36.6, -34.6, DARK)
    m.cyl("x", 0, -23, 0.01, -2, -1.9, DARK, n=3, line=0)
    m.box(-43.5, -36.5, 13, 18, -38, -33.5, DARK)
    return m

def assembled(table):
    m = Model(); vise(m, table); pod(m); return m

def exploded():
    m = Model()
    m.prism("y", [(z, x) for x, z in [(0,2), (10,2), (10,33), (4,28.4), (0,25)]], -13, 13, GREY)
    screw_head(m); m.cyl("x", 0, AX, 1.35, 0, 0.01, DARK, n=3, line=0)
    m.cyl("z", -7, 0, 1.3, AX + 13, AX + 26, DARK, n=14)
    hub(m, dx=-17); sleeve(m, dx=-42); knob(m, dx=-54)
    return m

# ---------- hidden-surface removal: BSP tree ----------
def classify(it, n, d, eps=1e-5):
    s = [dot(n, p) - d for p in it[1]]
    f, b = max(s) > eps, min(s) < -eps
    return s, f, b

def split(it, s, eps=1e-5):
    pts, F, B = it[1], [], []
    N = len(pts)
    for i in range(N):
        a, sa = pts[i], s[i]
        if sa >= -eps: F.append(a)
        if sa <= eps: B.append(a)
        if i == N-1 and it[0] == "s": break
        b, sb = pts[(i+1) % N], s[(i+1) % N]
        if (sa > eps and sb < -eps) or (sa < -eps and sb > eps):
            c = add(a, mul(sub(b, a), sa / (sa - sb))); F.append(c); B.append(c)
    k = 3 if it[0] == "p" else 2
    return [(it[0], q, *it[2:]) if len(q) >= k else None for q in (F, B)]

def build(items):
    root, todo = {}, None
    todo = [(items, root)]
    while todo:
        its, node = todo.pop()
        polys = [i for i in its if i[0] == "p"]
        node["on"], node["f"], node["b"], node["n"] = [], None, None, None
        if not polys:
            node["on"] = its; continue
        best = None
        sample = its if len(its) < 60 else random.sample(its, 60)
        for c in random.sample(polys, min(7, len(polys))):
            n, d = c[3], dot(c[3], c[1][0]); sp = f = b = 0
            for i in sample:
                _, x, y = classify(i, n, d); sp += x and y; f += x; b += y
            cost = sp*4 + abs(f-b)
            if best is None or cost < best[0]: best = (cost, n, d)
        _, n, d = best; F, B = [], []
        for i in its:
            s, f, b = classify(i, n, d)
            if f and b:
                x, y = split(i, s)
                if x: F.append(x)
                if y: B.append(y)
            elif f: F.append(i)
            elif b: B.append(i)
            else: node["on"].append(i)
        node["n"] = n
        if F: node["f"] = {}; todo.append((F, node["f"]))
        if B: node["b"] = {}; todo.append((B, node["b"]))
    return root

class View:
    def __init__(self, d, scale, ox, oy, right=None):
        self.d = unit(d); self.r = right or unit(cross((0,0,1), self.d)); self.u = cross(self.d, self.r)
        self.k, self.ox, self.oy = scale, ox, oy
        self.light = unit(add(add(mul(self.d, .8), mul(self.u, .75)), mul(self.r, -.35)))
    def __call__(self, *p): return self.ox + self.k*dot(p, self.r), self.oy - self.k*dot(p, self.u)
    def draw(self, tree):
        out, stack = [], [(tree, 0)]   # out: [style, path data], neighbours with one style share a path
        while stack:
            node, stage = stack.pop()
            if node is None: continue
            if stage:
                for i in sorted(node["on"], key=lambda i: i[0] == "s"):
                    style, path = self.item(i)
                    if not style: continue
                    if out and out[-1][0] == style: out[-1][1] += path
                    else: out.append([style, path])
                continue
            if node["n"] is None: stack.append((node, 1)); continue
            near, far = ("f", "b") if dot(node["n"], self.d) > 0 else ("b", "f")
            stack += [(node[near], 0), (node, 1), (node[far], 0)]
        return '<g stroke-linecap="round" stroke-linejoin="round">' + "".join(f'<path d="{p}" {s}/>' for s, p in out) + "</g>"
    def item(self, i):
        q = [self(*p) for p in i[1]]
        path = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in q)
        if i[0] == "s": return f'stroke="{i[2]}" stroke-width="{i[3]}"', path
        if dot(i[3], self.d) <= 1e-6: return None, None
        s = .62 + .42*max(0, dot(i[3], self.light))
        c = "#" + "".join(f"{min(255, int(int(i[2][k:k+2], 16)*s)):02x}" for k in (1, 3, 5))
        return f'fill="{c}" stroke="{c}" stroke-width=".9"', path + "Z"

# ---------- page helpers ----------
INK, SOFT = "#1f2933", "#52606d"
def text(x, y, s, size=15, bold=False, mid=False, color=INK):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{color}"' + (' font-weight="bold"' if bold else "")
            + (' text-anchor="middle"' if mid else "") + f'>{escape(s)}</text>')
def rows(x, y, title, lines, mid=False):
    return text(x, y, title, 16, True, mid) + "".join(text(x, y + 20*(i+1), l, 15, False, mid) for i, l in enumerate(lines))
def lead(points, to):
    pts = points + [to]
    return (f'<path d="M{"L".join(f"{x:.1f} {y:.1f}" for x, y in pts)}" stroke="#fff" stroke-width="4" stroke-opacity=".7"/>'
            f'<path d="M{"L".join(f"{x:.1f} {y:.1f}" for x, y in pts)}" stroke="{INK}" stroke-width="1.3"/>'
            f'<circle cx="{to[0]:.1f}" cy="{to[1]:.1f}" r="3.5" fill="{INK}"/>')
def dim(a, b, label, side="top"):
    (x0, y0), (x1, y1) = a, b
    o = f'<path d="M{x0:.1f} {y0:.1f}L{x1:.1f} {y1:.1f}" stroke="{SOFT}" stroke-width="1.2"/>'
    for x, y in (a, b):
        o += f'<path d="M{x:.1f} {y-6:.1f}v12" stroke="{SOFT}"/>' if side == "top" else f'<path d="M{x-6:.1f} {y:.1f}h12" stroke="{SOFT}"/>'
    if side == "top": return o + text((x0+x1)/2, y0-8, label, 14, mid=True, color=SOFT)
    return o + text(x0+10, (y0+y1)/2+5, label, 14, color=SOFT)
def rect(x, y, w, h, fill="#fff", stroke="#3e4c59"):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
def arrow(points, color, width=2.4):
    (ax, ay), (x, y) = points[-2:]
    dx, dy = (x > ax) - (x < ax), (y > ay) - (y < ay)
    base = (x - 10*dx, y - 10*dy)
    body = "L".join(f"{p[0]} {p[1]}" for p in points[:-1] + [base])
    return (f'<path d="M{body}" stroke="{color}" stroke-width="{width}"/>'
            f'<path d="M{x} {y}L{base[0]-5*dy} {base[1]-5*dx}L{base[0]+5*dy} {base[1]+5*dx}Z" fill="{color}"/>')

# ---------- sheets: each returns width, height, body ----------
def mechanical():
    o = text(40, 46, "Mechanical: how the motor turns the vise", 25, True)
    o += text(40, 74, "Pod cut down the middle, seen from your right. Vise sizes scaled from the photo.", 15, color=SOFT)
    v = View((0,-1,0), 5, 640, 450)
    o += v.draw(build(section().items))
    # left column
    L = [(150, "Hand knob", ["Replaces the handle.", "Pull it out about 8 mm to", "free the gears, then turn."], [], (-60, 0, AX+4)),
         (262, "Sliding sleeve with gear", ["Yellow. Hex hole inside.", "Turns the hub, and can", "slide along it."], [], (-34, 0, AX+7.6)),
         (488, "N20 motor with encoder", ["Below the screw, parallel", "to it. About 34 mm long."], [], (-30, 0, MZ+1)),
         (589, "Screen and ESP32 board", ["Screen faces you, below", "the knob."], [], (-48.5, 0, -27)),
         (690, "USB-C jack", ["On your left side of the", "pod, so behind this cut."], [], (-40, 0, -36))]
    for y, t, ls, _, p in L: o += rows(40, y, t, ls) + lead([(238, y-5), (262, y-5)], v(*p))
    # top row
    o += rows(300, 128, "Close and Open buttons", ["Side by side on top."]) + lead([(400, 156)], v(-36, 0, 35))
    o += rows(500, 128, "Hub and pin", ["Orange hub over the screw head,", "pinned through the handle hole."]) + lead([(588, 176)], v(-7, 0, AX+5.6))
    o += rows(760, 128, "Fixed front jaw", ["One casting with the body."]) + lead([(800, 156), (740, 230)], v(17, 0, 32))
    o += rows(975, 128, "Sliding rear jaw", ["The only part that moves."]) + lead([(1030, 156), (900, 230)], v(48, 0, 32))
    # right column
    o += rows(1080, 262, "Black clip", ["Keeps the screw captive, so its", "head turns but never moves in", "or out. The motor can stay put."]) + lead([(1072, 257), (760, 345)], v(11, 0, AX+4))
    o += rows(1080, 584, "Side plates and two M3 bolts", ["The pod grips the vise's column.", "No drilling. The table starts", "about 5 mm further out."]) + lead([(1072, 579), (800, 600)], v(25.4, 0, -23))
    o += rows(300, 740, "Motor gear, 1:1", ["24 teeth each, module 1."]) + lead([(420, 722)], v(-8, 0, MZ-9))
    o += rows(500, 740, "Driver and INA219", ["Two small boards."]) + lead([(560, 722)], v(-14, 0, -37))
    # exploded
    o += f'<path d="M40 865H1320" stroke="#cbd2d9" stroke-width="2"/>' + text(40, 905, "The drive parts, in the order they go on", 20, True)
    e = View((-.62, -1, .42), 5.6, 1035, 1155)
    o += e.draw(build(exploded().items))
    o += rows(990, 1200, "1. Screw head", ["Slide the old handle bar out.", "Its cross hole stays."])
    o += rows(720, 940, "2. Pin", ["A piece of the old bar works."]) + lead([(925, 950)], e(-7, 0, AX+22))
    o += rows(715, 1235, "3. Hex hub", ["13 mm across flats."]) + lead([(765, 1217)], e(-29, 0, AX-6))
    o += rows(440, 1290, "4. Sleeve with gear", ["Hex hole slides on the hub.", "A small magnet or spring holds it in."]) + lead([(520, 1272)], e(-72, 0, AX-8))
    o += rows(200, 1150, "5. Hand knob", ["Fixed to the sleeve."]) + lead([(345, 1158)], e(-121, 0, AX))
    return 1360, 1380, o

def views():
    o = text(40, 46, "Full views", 25, True)
    o += text(40, 74, "All from the same to-scale 3D model. The three flat views share one scale.", 15, color=SOFT)
    t = build(assembled(False).items); t3 = build(assembled(True).items)
    s = View((0,-1,0), 3.6, 330, 370); f = View((-1,0,0), 3.6, 830, 370); p = View((0,0,1), 3.6, 330, 875, right=(1,0,0))
    o += text(60, 125, "From your right", 18, True) + s.draw(t)
    o += text(730, 125, "From the front, where you stand", 18, True) + f.draw(t)
    o += text(60, 750, "From above", 18, True) + p.draw(t)
    y = s(0,0,36)[1] - 30
    o += dim((s(0,0,0)[0], y), (s(73,0,0)[0], y), "73 mm vise") + dim((s(-67,0,0)[0], y), (s(0,0,0)[0], y), "67 mm added")
    x = s(73,0,0)[0] + 30
    o += dim((x, s(0,0,36)[1]), (x, s(0,0,-45.3)[1]), "82 mm", "side")
    x = f(0,-20,0)[0] + 24
    o += dim((x, f(0,0,33)[1]), (x, f(0,0,-45)[1]), "78 mm pod", "side")
    y = f(0,0,-88)[1] + 34
    o += dim((f(0,20,0)[0], y), (f(0,-20,0)[0], y), "40 mm pod")
    o += text(690, 480, "USB-C", 14, mid=True, color=INK) + lead([(690, 488)], f(-36, 20.4, -35.7))
    o += rows(730, 815, "Button colors", ["Green: Close, on your right", "Red: Open, on your left"])
    o += rows(730, 895, "Sizes to confirm", ["Vise widths front to back are", "assumed: jaws 36, body 26,", "column 22 mm."])
    o += text(p(-36,20,0)[0], p(-36,20,0)[1]-22, "USB-C side", 14, mid=True, color=INK) + lead([(p(-36,0,0)[0], p(-36,20,0)[1]-16)], p(-36, 20.4, 0))
    a = View((-1, .95, .72), 4.1, 290, 1285); b = View((-.75, -1, .62), 4.1, 930, 1285)
    o += text(60, 1030, "3D, from your front left", 18, True) + a.draw(t3)
    o += text(690, 1030, "3D, from your front right", 18, True) + b.draw(t3)
    return 1240, 1560, o

def electronics():
    o = text(40, 46, "Electronics", 25, True)
    P, S = "#c2410c", "#1d4ed8"
    o += f'<path d="M230 40H262" stroke="{P}" stroke-width="3"/>' + text(270, 45, "5 V power") + f'<path d="M370 40H402" stroke="{S}" stroke-width="3"/>' + text(410, 45, "signal")
    B = [(40,90,190,76,"USB-C jack",["5 V in, 2 A or more"]), (300,90,190,76,"Capacitor",["470 µF, 5 V to GND"]),
         (560,90,220,76,"INA219",["Measures motor current"]), (560,270,220,76,"DRV8833 H-bridge",["Forward and reverse"]),
         (560,450,220,76,"N20 motor + encoder",["6 V type, about 150:1"]), (40,270,250,256,"",[]),
         (40,600,118,66,"Close",["GPIO7"]), (172,600,118,66,"Open",["GPIO10"])]
    for x, y, w, h, t, ls in B: o += rect(x, y, w, h) + (rows(x+w/2, y+32, t, ls, True) if t else "")
    o += rows(165, 370, "ESP32-C3 SuperMini", ["with 0.42\" OLED screen", "Decides when to stop"], True)
    for q in ([(230,128),(300,128)], [(490,128),(560,128)], [(100,166),(100,270)], [(730,166),(730,270)], [(670,346),(670,450)]): o += arrow(q, P)
    for q in ([(290,308),(560,308)], [(560,488),(290,488)], [(99,600),(99,526)], [(231,600),(231,526)], [(610,166),(610,215),(230,215),(230,270)]): o += arrow(q, S, 2)
    o += text(425, 298, "GPIO3, GPIO4", mid=True) + text(425, 478, "GPIO0, GPIO1", mid=True) + text(420, 206, "I2C: GPIO5, GPIO6", mid=True)
    o += rows(340, 600, "Wiring notes", ["All grounds connect together.", "Encoder and INA219 logic run on 3.3 V. DRV8833 sleep pin to 3.3 V.",
        "A bare USB-C jack needs two 5.1 kΩ resistors, CC1 and CC2 to GND.", "Unplug this jack before flashing through the ESP32's own port.", "Pins are a proposal. Check them against the exact board."])
    return 860, 740, o

def how():
    o = text(40, 46, "How it works", 25, True)
    S = [("Press Close", ["Jaws close with a low current", "limit and stop on contact."]), ("Press Close again", ["Tightens to the set grip.", "Motor off, the screw holds."]),
         ("Press Open", ["Backs off about 3 mm.", "Hold it to open fully."])]
    for i, (t, ls) in enumerate(S):
        x = 40 + i*275
        o += rect(x, 80, 235, 100) + rows(x+14, 110, t, ls)
        if i < 2: o += arrow([(x+235, 130), (x+275, 130)], SOFT)
    o += rect(40, 215, 372, 100, "#fff4f2", "#b3261e") + rows(56, 245, "Any press while it moves", ["Stops the motor. This is the stop for", "fingers, so keep it in every version."])
    o += rect(453, 215, 372, 100) + rows(469, 245, "No power?", ["Pull the knob out to free the gears,", "then turn it by hand."])
    o += rows(40, 365, "Feeling stiffness", ["When the jaws touch the part, the motor slows and draws more current.",
        "The ESP32 watches both. It ignores the first 200 ms, when starting also", "draws a spike. No pressure sensor needed."])
    return 860, 460, o

# ---------- output ----------
def save(name, title, w, h, body):
    (OUT / name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'font-family="Helvetica, Arial, sans-serif" fill="none" role="img"><title>{escape(title)}</title>'
        f'<rect width="{w}" height="{h}" fill="#fff"/>{body}</svg>\n', encoding="utf-8")

def main():
    random.seed(4)
    m, v, e, h = mechanical(), views(), electronics(), how()
    save("mechanical.svg", "Motorized mini vise: mechanical section and drive parts", *m)
    save("views.svg", "Motorized mini vise: side, front, top and 3D views", *v)
    save("electronics.svg", "Motorized mini vise: electronics blocks", *e)
    save("how-it-works.svg", "Motorized mini vise: how it works", *h)
    at = lambda x, y, s: f'<g transform="translate({x} {y})">{s[2]}</g>'
    top = 90
    body = text(40, 58, "Motorized mini vise: concept v2", 34, True) + at(0, top, m) + at(m[0], top, v)
    y = top + max(m[1], v[1])
    body += at(0, y, e) + at(e[0] + 60, y, h)
    save("overview.svg", "Motorized mini vise: concept v2 overview", m[0] + v[0], y + e[1], body)

if __name__ == "__main__":
    main()
