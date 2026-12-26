#!/usr/bin/env python3
"""Draws the concept v3 SVGs from one 3D model. Run: python3 draw.py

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
MZ = AX - 19      # motor shaft: 24-tooth gear on the screw, 14-tooth on the motor, module 1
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

MOUNT = "#9ad9d0"
def pin(m, dx=0): m.cyl("z", -7 + dx, 0, 1.3, AX - 6.4, AX + 6.4, DARK, n=14)
def hub(m, half=False, dx=0): m.tube(hexa(13), circle(4.7), -20, -2.6, ORANGE, half, dx=dx)
def sleeve(m, half=False, dx=0):
    m.cyl("x", 0, AX, 5, -50 + dx, -28.5 + dx, GOLD)
    m.tube(circle(9.6), circle(.01), -28.5, -26.5, GOLD, half, dx=dx)
    m.tube(circle(9.6), hexa(13.4), -26.5, -10, GOLD, half, dx=dx)
    m.tube(gear, hexa(13.4), -10, -4, GOLD, half, n=192, line=.6, dx=dx)
def knob(m, dx=0):
    m.tube(lambda a: 13 if (a*18/(2*pi)) % 1 < .6 else 12, circle(.01), -61, -50.05, RED, n=108, line=.7, dx=dx)

def pinion(m, dx=0):
    pts = []
    for i in range(140):
        a = 2*pi*(i + .5)/140; r = gear(a, 14, 7); pts.append((r*cos(a), MZ + r*sin(a)))
    m.prism("x", pts, -10 + dx, -4 + dx, GOLD, .6)

def motor(m):
    m.cyl("x", 0, MZ, 1.5, -13, -3.5, STEEL, n=14)
    m.box(-22, -13, -6, 6, MZ-5, MZ+5, BRASS); m.box(-37, -22, -6, 6, MZ-5, MZ+5, STEEL)
    m.box(-39, -37, -6.5, 6.5, MZ-6, MZ+6, PCB); m.cyl("x", 0, MZ, 4, -44, -39, DARK)

def mount(m, cut=False, lift=0, back=0):
    """Printed motor support: face plate, saddle under the motor, strap over it."""
    m.box(-13 + .05, -10.6, -7, 18 if cut else 7, -10, 3.4, MOUNT)
    m.box(-34, -26, -9, 9, -10, MZ-5.05, MOUNT)
    m.box(-34, -26, 6.1, 9, MZ-5.05, MZ+5, MOUNT)
    if not cut: m.box(-34, -26, -9, -6.1, MZ-5.05, MZ+5, MOUNT)
    m.box(-34, -26, -9, 9, MZ+5.1 + lift, MZ+6.7 + lift, MOUNT)
    if not cut:
        for y in (-4.5, 4.5): m.cyl("x", y, MZ, 1.3, -10.5 + back, -9.3 + back, DARK, n=12); m.cyl("x", y, MZ, .8, -13.5 + back, -10.5 + back, STEEL, n=10)
        for y in (-7.6, 7.6): m.cyl("z", -30, y, 1.3, MZ+6.8 + lift, MZ+8 + lift, DARK, n=12)

def yoke(m):
    for s in (1, -1):
        y0, y1 = sorted((11.4*s, 15*s))
        m.prism("y", [(-2,-1), (-2,28), (-20,28), (-20,5), (-12,-1)], y0, y1, TEAL)
        for z in (-7, -15):
            y0, y1 = sorted((15.05*s, 17*s)); m.cyl("y", z, 25.4, 2.3, y0, y1, DARK, n=16)

def controls(m):
    m.cyl("z", -11, -14, 4.8, 36.05, 37.6, GREEN); m.cyl("z", -11, 14, 4.8, 36.05, 37.6, RED)
    m.box(-43, -28, 0, 13, 36.02, 36.4, DARK)

def pod(m):
    m.prism("y", [(36,-1), (36,-45), (33,-48), (-9,-48), (-12,-45), (-12,-1)], -20, 20, TEAL)
    controls(m); yoke(m); knob(m)
    m.cyl("x", 0, AX, 5, -50.04, -48.05, GOLD)
    m.box(-40, -31, 20.2, 20.7, 27.6, 31, DARK)

def section():
    """Pod cut along the middle, seen from the operator's right."""
    m = Model(); vise(m, table=True); pin(m); hub(m, True); sleeve(m, True); knob(m); motor(m); pinion(m); mount(m, cut=True)
    w = lambda pts: m.prism("y", [(z, x) for x, z in pts], 0, 20, TEAL)
    w([(-1,36), (-28,36), (-28,34.4), (-1,34.4)]); w([(-43,36), (-45,36), (-48,33), (-46,32.2), (-44.4,34.4), (-43,34.4)])
    w([(-48,33), (-48,AX+5.3), (-46,AX+5.3), (-46,32.2)]); w([(-48,AX-5.3), (-48,-9), (-46,-8.2), (-46,AX-5.3)])
    w([(-48,-9), (-45,-12), (-44.2,-10), (-46,-8.2)]); w([(-45,-12), (-1,-12), (-1,-10), (-44.2,-10)])
    w([(-1,-10), (-3,-10), (-3,8), (-1,8)]); w([(-3,26), (-3,34.4), (-1,34.4), (-1,26)])
    m.box(-46, -3, 18, 20, -10, 34.4, "#e3f3f0", 0)
    yoke(m); controls(m)
    m.box(-46, -25.5, -6.5, 18, 31, 32.2, PCB); m.box(-43, -28, 0, 13, 32.2, 36, DARK)
    m.box(-40, -31, 11, 18, 27.8, 30.95, STEEL)
    m.cyl("z", -11, 14, 2.5, 28, 36, DARK, n=16)
    m.box(-45, -29, 16, 17.2, 5.5, 25, PCB); m.box(-39, -35, 14.5, 16, 7, 10, DARK)
    return m

def assembled(table):
    m = Model(); vise(m, table); pod(m); return m

def exploded():
    m = Model()
    m.prism("y", [(z, x) for x, z in [(0,2), (10,2), (10,33), (4,28.4), (0,25)]], -13, 13, GREY)
    screw_head(m); m.cyl("z", -7, 0, 1.3, AX + 13, AX + 26, DARK, n=14)
    hub(m, dx=-17); sleeve(m, dx=-40); knob(m, dx=-50)
    return m

def motor_mount():
    m = Model(); motor(m); mount(m, lift=11, back=9); pinion(m, dx=22)
    m.box(-46, -8, -12, 12, -12, -10.05, TEAL)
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
def cutaway():
    v = View((0,-1,0), 5, 640, 420)
    o = v.draw(build(section().items))
    o += rows(40, 128, "USB-C, on your left", ["The ESP32 board's own port.", "Power and programming."]) + lead([(120, 177), (120, 190), (350, 190)], v(-36, 0, 29.4))
    o += rows(265, 128, "Screen on the ESP32", ["One board, under the top."]) + lead([(380, 156)], v(-34, 0, 35))
    o += rows(465, 128, "Close, Open", ["Beside each other,", "behind the screen."]) + lead([(560, 176)], v(-11, 0, 37))
    o += rows(655, 128, "Hub and pin", ["Orange. Pinned through", "the old handle hole."]) + lead([(660, 176)], v(-7, 0, AX+5.6))
    o += rows(870, 128, "Fixed front jaw", ["One casting with the body."]) + lead([(890, 156)], v(17, 0, 32))
    o += rows(1090, 128, "Sliding rear jaw", ["The only part that moves."]) + lead([(1110, 156)], v(48, 0, 32))
    o += rows(40, 322, "Hand knob", ["Pull it out about 8 mm to", "free the gears, then turn."]) + lead([(238, 317), (262, 317)], v(-57, 0, AX+3))
    o += rows(40, 397, "Sleeve with gear", ["Yellow. Slides on the hub", "and always turns with it."]) + lead([(238, 392), (300, 412)], v(-20, 0, AX-8.2))
    o += rows(40, 477, "N20 motor with encoder", ["Below the screw."]) + lead([(238, 472), (262, 472)], v(-32, 0, MZ))
    o += rows(40, 542, "Motor support", ["Face plate with two M1.6", "screws, saddle and strap."]) + lead([(238, 537), (400, 537)], v(-30, 0, -8.3)) + lead([(238, 537), (520, 537)], v(-11.8, 0, -8.6))
    o += rows(300, 610, "Gears, 24 and 14 teeth", ["About 1.7 times the motor's force."]) + lead([(470, 592)], v(-7, 0, MZ-5.5))
    o += rows(1080, 282, "Black clip", ["Holds the screw in place, so", "its head only spins."]) + lead([(1072, 277), (760, 318)], v(11, 0, AX+4))
    o += rows(1080, 542, "Side plates, two M3 bolts", ["Grip the vise's column.", "No drilling."]) + lead([(1072, 537), (800, 537)], v(25.4, 0, -15))
    o += rows(40, 232, "Boards on the side walls", ["INA219 on this far wall, driver", "on the near wall (cut away)."]) + lead([(238, 227), (340, 227), (398, 262)], v(-43.6, 0, 23.4))
    return o

def mechanical():
    o = text(40, 46, "Mechanical: how the motor turns the vise", 25, True)
    o += text(40, 74, "Pod cut down the middle, seen from your right. Vise sizes scaled from the photo.", 15, color=SOFT)
    o += cutaway()
    o += '<path d="M40 850H1320" stroke="#cbd2d9" stroke-width="2"/>' + text(40, 890, "Drive parts, in the order they go on", 20, True)
    e = View((-.62, -1, .42), 4.6, 640, 1090)
    o += e.draw(build(exploded().items))
    o += rows(590, 1130, "1. Screw head", ["Handle bar removed."])
    o += rows(400, 930, "2. Pin", ["Cut from the old bar."]) + lead([(560, 940)], e(-7, 0, AX+22))
    o += rows(420, 1190, "3. Hex hub", ["13 mm across flats."]) + lead([(470, 1172)], e(-29, 0, AX-6))
    o += rows(210, 1230, "4. Sleeve with gear", ["A magnet or spring", "holds it in."]) + lead([(290, 1212)], e(-60, 0, AX-9))
    o += rows(40, 1010, "5. Hand knob", ["Fixed to the shaft."]) + lead([(110, 1040)], e(-105, 0, AX+12))
    o += '<path d="M790 870V1290" stroke="#cbd2d9" stroke-width="2"/>' + text(820, 890, "How the N20 is held", 20, True)
    g = View((.7, -1, .55), 6.4, 1125, 1100)
    o += g.draw(build(motor_mount().items))
    o += rows(820, 935, "Strap", ["Two small screws."]) + lead([(865, 925), (920, 925)], g(-33, 0, MZ+17.7))
    o += rows(820, 1190, "Saddle", ["Stops the motor twisting."]) + lead([(880, 1172)], g(-32, -9, -8.5))
    o += rows(1040, 1240, "Face plate", ["Takes the gear load."]) + lead([(1080, 1222)], g(-10.6, -4, -8))
    o += rows(1130, 935, "Two M1.6 screws", ["Into the gearbox's own holes."]) + lead([(1160, 960)], g(-.6, 4.5, MZ+1))
    return 1360, 1310, o

def views():
    o = text(40, 46, "Full views", 25, True)
    o += text(40, 74, "All from the same to-scale 3D model. The three flat views share one scale.", 15, color=SOFT)
    t = build(assembled(False).items); t3 = build(assembled(True).items)
    s = View((0,-1,0), 3.6, 330, 350); f = View((-1,0,0), 3.6, 830, 350); p = View((0,0,1), 3.6, 330, 865, right=(1,0,0))
    o += text(60, 125, "From your right", 18, True) + s.draw(t)
    o += text(730, 125, "From the front, where you stand", 18, True) + f.draw(t)
    o += text(60, 740, "From above", 18, True) + p.draw(t)
    y = s(0,0,36)[1] - 32
    o += dim((s(0,0,0)[0], y), (s(73,0,0)[0], y), "73 mm vise") + dim((s(-61,0,0)[0], y), (s(0,0,0)[0], y), "61 mm added")
    x = s(73,0,0)[0] + 30
    o += dim((x, s(0,0,36)[1]), (x, s(0,0,-45.3)[1]), "82 mm", "side")
    x = f(0,-20,0)[0] + 24
    o += dim((x, f(0,0,36)[1]), (x, f(0,0,-12)[1]), "48 mm pod (was 78)", "side")
    y = f(0,0,-88)[1] + 34
    o += dim((f(0,20,0)[0], y), (f(0,-20,0)[0], y), "40 mm pod")
    o += text(690, 215, "USB-C", 14, mid=True) + lead([(690, 222)], f(-36, 20.4, 29.4))
    o += text(p(-36,20,0)[0], p(-36,20,0)[1]-22, "USB-C side", 14, mid=True) + lead([(p(-36,0,0)[0], p(-36,20,0)[1]-16)], p(-36, 20.4, 0))
    o += rows(730, 805, "Buttons", ["Green: Close, on your right", "Red: Open, on your left"])
    o += rows(730, 885, "Sizes to confirm", ["Vise widths front to back are", "assumed: jaws 36, body 26,", "column 22 mm."])
    a = View((-1, .95, .8), 4.3, 290, 1300); b = View((-.75, -1, .7), 4.3, 930, 1300)
    o += text(60, 1030, "3D, from your front left", 18, True) + a.draw(t3) + text(690, 1030, "3D, from your front right", 18, True) + b.draw(t3)
    return 1240, 1610, o

def electronics():
    o = text(40, 46, "Electronics", 25, True)
    P, S = "#c2410c", "#1d4ed8"
    o += f'<path d="M230 40H262" stroke="{P}" stroke-width="3"/>' + text(270, 45, "5 V power") + f'<path d="M370 40H402" stroke="{S}" stroke-width="3"/>' + text(410, 45, "signal")
    B = [(40,90,250,330,"",[]), (380,90,170,76,"Capacitor",["470 µF, 5 V to GND"]), (620,90,220,76,"INA219",["Measures motor current"]),
         (620,220,220,76,"DRV8833 H-bridge",["Drives, and caps current"]), (620,344,220,76,"N20 motor + encoder",["6 V type, about 100:1"]),
         (40,490,118,66,"Close",["GPIO7"]), (172,490,118,66,"Open",["GPIO10"])]
    for x, y, w, h, t, ls in B: o += rect(x, y, w, h) + (rows(x+w/2, y+32, t, ls, True) if t else "")
    o += rows(165, 215, "ESP32-C3 board", ["with 0.42\" OLED screen", "and its own USB-C port,", "the only jack"], True)
    o += text(280, 122, "5 V pin", 13).replace('<text ', '<text text-anchor="end" ')
    for q in ([(290,128),(380,128)], [(550,128),(620,128)], [(790,166),(790,220)], [(730,296),(730,344)]): o += arrow(q, P)
    for q in ([(670,166),(670,192),(290,192)], [(290,258),(620,258)], [(620,382),(290,382)], [(99,490),(99,420)], [(231,490),(231,420)]): o += arrow(q, S, 2)
    o += text(480, 184, "I2C: GPIO5, GPIO6", mid=True) + text(480, 249, "GPIO3, GPIO4", mid=True) + text(480, 373, "GPIO0, GPIO1", mid=True)
    o += f'<rect x="620" y="480" width="220" height="76" rx="7" stroke="{SOFT}" stroke-width="2" stroke-dasharray="7 5"/>' + rows(730, 512, "VL53L4CD, optional", ["Sees the gap from 1 mm"], True)
    o += f'<path d="M620 518H350V192" stroke="{S}" stroke-width="2" stroke-dasharray="7 5"/><circle cx="350" cy="192" r="4" fill="{S}"/>'
    o += rows(40, 610, "Wiring notes", ["There is one INA219. It sits before the H-bridge, so it reads the same way for closing and opening.",
        "Fit sense resistors on the DRV8833. The chip then limits motor current itself, even if the code hangs.",
        "INA219 and encoder logic run on 3.3 V, and so does the DRV8833 sleep pin. All grounds connect.",
        "The screen usually sits on GPIO5 and GPIO6, but some boards differ. Check yours first."])
    return 880, 730, o

def how():
    o = text(40, 46, "How it works", 25, True)
    S = [("Press Close", ["Closes, and slows down near", "the last part's size.", "Stops on contact."]), ("Press Close again", ["Tightens slowly to the", "set grip, then motor off.", "The screw holds."]),
         ("Press Open", ["Backs off about 3 mm.", "Hold it to open fully."])]
    for i, (t, ls) in enumerate(S):
        x = 40 + i*275
        o += rect(x, 80, 235, 112) + rows(x+14, 110, t, ls)
        if i < 2: o += arrow([(x+235, 136), (x+275, 136)], SOFT)
    o += rect(40, 225, 372, 92, "#fff4f2", "#b3261e") + rows(56, 255, "Any press while it moves", ["Stops the motor. This is the stop for", "fingers, so keep it in every version."])
    o += rect(453, 225, 372, 92) + rows(469, 255, "No power?", ["Pull the knob out to free the gears,", "then turn it by hand."])
    o += rows(40, 365, "Is the sensor fast enough?", ["Yes. A reading takes about 1 ms, and the jaw moves roughly 3 mm per second.",
        "Even 3 ms late, the jaw has moved only about 0.01 mm.",
        "The motor's own spin is the bigger problem: it keeps turning after power is cut.", "Arriving slowly fixes that."])
    o += rows(40, 485, "Three layers that stop it", ["1. The driver chip caps the current by itself.", "2. The ESP32 stops when current rises.",
        "3. The encoder shows the motor slowing, which confirms contact.", "No current PID needed. A simple speed loop helps keep the slow approach steady."])
    return 880, 600, o

def a4():
    """One A4 landscape page. 1958 units = 297 mm, so 15-unit text prints at about 6.5 pt."""
    P, S = "#c2410c", "#1d4ed8"
    rule = lambda d: f'<path d="{d}" stroke="#cbd2d9" stroke-width="2"/>'
    o = text(46, 62, "Motorized mini vise: concept v3", 30, True)
    o += text(530, 62, "Cutaway seen from your right. Sizes scaled from the photo, vise widths assumed.", 15, color=SOFT)
    o += f'<g transform="translate(6 -8)">{cutaway()}</g>'
    o += rule("M1352 90V806") + rule("M46 822H1912") + rule("M655 842V1338") + rule("M1020 842V1338") + rule("M1512 842V1338")

    # views
    t = build(assembled(False).items); k = 2.1
    s = View((0,-1,0), k, 1510, 206); f = View((-1,0,0), k, 1785, 206); p = View((0,0,1), k, 1510, 474, right=(1,0,0))
    o += text(1380, 88, "Side", 16, True) + text(1743, 88, "Front", 16, True) + text(1380, 418, "Top", 16, True)
    o += s.draw(t) + f.draw(t) + p.draw(t)
    y = s(0,0,36)[1] - 12
    o += dim((s(-61,0,0)[0], y), (s(0,0,0)[0], y), "61 mm") + dim((s(0,0,0)[0], y), (s(73,0,0)[0], y), "73 mm")
    x = f(0,-20,0)[0] + 14
    o += dim((x, f(0,0,36)[1]), (x, f(0,0,-12)[1]), "48 mm", "side")
    o += rows(1743, 440, "Buttons", ["Green closes.", "Red opens."])
    a = View((-1, .95, .8), 1.9, 1500, 676); b = View((-.75, -1, .7), 1.9, 1775, 676)
    o += text(1380, 548, "3D, front left", 16, True) + text(1660, 548, "3D, front right", 16, True) + a.draw(t) + b.draw(t)   # no table: it would cross the margins

    # drive parts
    o += text(46, 860, "Drive parts, in order", 20, True)
    e = View((-.62, -1, .42), 3.6, 545, 1070); o += e.draw(build(exploded().items))
    o += rows(270, 915, "2. Pin", ["Cut from the old handle bar."]) + lead([(470, 920)], e(-7, 0, AX+22))
    o += rows(46, 985, "5. Hand knob", ["Fixed to the shaft."]) + lead([(110, 1014)], e(-105, 0, AX+12))
    o += rows(455, 1165, "1. Screw head", ["Handle bar removed."])
    o += rows(300, 1235, "3. Hex hub", ["13 mm across flats."]) + lead([(350, 1217)], e(-29, 0, AX-6))
    o += rows(80, 1235, "4. Sleeve with gear", ["A magnet or spring", "holds it in."]) + lead([(170, 1217)], e(-60, 0, AX-9))

    # motor mount
    o += text(680, 860, "How the N20 is held", 20, True)
    g = View((.7, -1, .55), 4.4, 895, 1085); o += g.draw(build(motor_mount().items))
    o += text(680, 925, "Strap", 16, True) + lead([(728, 920), (750, 920)], g(-33, 0, MZ+17.7))
    o += text(850, 925, "Two M1.6 screws", 16, True) + lead([(920, 934)], g(-.6, 4.5, MZ+1))
    o += rows(680, 1190, "Saddle", ["Stops twisting."]) + lead([(710, 1172)], g(-32, -9, -8.5))
    o += rows(850, 1190, "Face plate", ["Takes the gear load."]) + lead([(885, 1172)], g(-10.6, -4, -8))

    # electronics
    o += text(1045, 860, "Electronics", 20, True)
    o += f'<path d="M1215 854H1245" stroke="{P}" stroke-width="3"/>' + text(1252, 859, "5 V") + f'<path d="M1310 854H1340" stroke="{S}" stroke-width="3"/>' + text(1347, 859, "signal")
    o += rect(1045, 885, 165, 290) + rows(1127, 985, "ESP32-C3", ["0.42\" OLED screen", "USB-C, the only jack"], True)
    for x, y, w, t1, l in ((1310, 885, 180, "INA219", "Motor current"), (1310, 999, 180, "DRV8833", "H-bridge, current cap"),
                           (1310, 1113, 180, "N20 + encoder", "6 V, about 100:1"), (1045, 1225, 76, "Close", "GPIO7"), (1134, 1225, 76, "Open", "GPIO10")):
        o += rect(x, y, w, 62) + rows(x + w/2, y + 27, t1, [l], True)
    o += f'<rect x="1310" y="1225" width="180" height="62" rx="7" stroke="{SOFT}" stroke-width="2" stroke-dasharray="7 5"/>' + rows(1400, 1252, "VL53L4CD", ["Optional distance"], True)
    for q in ([(1210,905),(1310,905)], [(1440,947),(1440,999)], [(1400,1061),(1400,1113)]): o += arrow(q, P)
    for q in ([(1360,947),(1360,970),(1210,970)], [(1210,1030),(1310,1030)], [(1310,1144),(1210,1144)], [(1083,1225),(1083,1175)], [(1172,1225),(1172,1175)]): o += arrow(q, S, 2)
    o += f'<path d="M1310 1256H1226V970" stroke="{S}" stroke-width="2" stroke-dasharray="7 5"/><circle cx="1226" cy="970" r="4" fill="{S}"/>'
    for y, l in ((898, "470 µF cap"), (962, "GPIO5, 6"), (1022, "GPIO3, 4"), (1136, "GPIO0, 1")): o += text(1266, y, l, 14, mid=True)
    o += text(1045, 1315, "Logic and the DRV8833 sleep pin run on 3.3 V. Join all grounds.", 14) + text(1045, 1335, "Fit the DRV8833 sense resistors, so it caps motor current itself.", 14)

    # how it works
    o += text(1537, 860, "How it works", 20, True)
    y = 897
    for t1, ls in (("Press Close", ["Slows near the last part's size, then", "stops on contact."]),
                   ("Press Close again", ["Tightens to the set grip, then motor off.", "The screw holds."]),
                   ("Press Open", ["Backs off about 3 mm. Hold to open fully."]),
                   ("Any press while it moves", ["Stops the motor. The stop for fingers."]),
                   ("No power?", ["Pull the knob out 8 mm, then turn by hand."]),
                   ("Feeling contact", ["Motor current rises and the encoder shows", "the motor slowing."])):
        o += (rect(1525, y - 24, 387, 58, "#fff4f2", "#b3261e") if t1.startswith("Any") else "") + rows(1537, y, t1, ls)
        y += 32 + 20*len(ls) + (6 if t1 in ("Press Open", "Any press while it moves") else 0)
    return 1958, 1384.4, o

# ---------- output ----------
def save(name, title, w, h, body, size=None):
    pw, ph = size or (w, h)
    (OUT / name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{pw}" height="{ph}" '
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
    save("overview-a4.svg", "Motorized mini vise: concept v3, A4 landscape", *a4(), size=("297mm", "210mm"))
    top = 90
    body = text(40, 58, "Motorized mini vise: concept v3", 34, True) + at(0, top, m) + at(m[0], top, v)
    y = top + max(m[1], v[1])
    body += at(0, y, e) + at(e[0] + 60, y, h)
    save("overview.svg", "Motorized mini vise: concept v3 overview", m[0] + v[0], y + e[1], body)

if __name__ == "__main__":
    main()
