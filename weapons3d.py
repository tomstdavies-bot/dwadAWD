"""Eight 3D weapons in a bold, plated 'model-maker' style: angular silhouettes, bent handles, glowing outlines.
Coordinates are sculpt units (1 unit = 0.5 model units): x = across, y = along the weapon (handle at 0), z = depth."""
import math, random
from shapes3d import *

C = lambda r, g, b: (r, g, b)
E = lambda c: (c, True)          # emissive (ignores baked shading)


class Poly:
    def __init__(self, pts): self.pts = pts

    def inside(self, x, y):
        n, ins = len(self.pts), False
        j = n - 1
        for i in range(n):
            xi, yi = self.pts[i]; xj, yj = self.pts[j]
            if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi + 1e-12) + xi: ins = not ins
            j = i
        return ins

    def dist(self, x, y):
        return min(seg_dist(x, y, self.pts[i], self.pts[(i + 1) % len(self.pts)]) for i in range(len(self.pts)))


def prism(P, hz, bevel=1.5, minz=0.55):
    """Extrude a polygon into depth; thickness fades toward the edges for a faceted look."""
    def f(x, y, z):
        if not P.inside(x, y): return False
        d = P.dist(x, y)
        return abs(z) <= minz + (hz - minz) * min(1.0, d / bevel)
    return f


def chain(S, pts, r, color, rz=None):
    for i in range(len(pts) - 1):
        a = pts[i] if len(pts[i]) == 3 else (pts[i][0], pts[i][1], 0)
        b = pts[i + 1] if len(pts[i + 1]) == 3 else (pts[i + 1][0], pts[i + 1][1], 0)
        S.add(capsule(a, b, r, rz), color)


def mirror(pts): return [(-x, y) for x, y in pts]


# ======================================================================= ANGEL SWORD - holy crystal blade, feathered sunburst guard
def angel_sword():
    S = Sculpt()
    GOLD, GOLDL, WHITE, ICE, ICE2 = C(232, 182, 54), C(255, 228, 124), C(248, 250, 255), C(210, 230, 255), C(150, 202, 250)
    P = Poly([(-4.7, 15), (4.7, 15), (4.7, 35), (0, 44.5), (-4.7, 35)])

    def col(x, y, z):
        d = P.dist(x, y)
        if d < 1.0: return E(GOLDL)
        if abs(x) + abs(y - 39.5) < 2.4 or abs(x) + abs(y - 19.5) < 2.4: return E(C(255, 206, 80))
        if d < 2.1: return ICE2
        band = (x * 0.9 + y * 0.75) % 11
        return WHITE if 4.3 < band < 6.3 else ICE
    S.add(prism(P, 2.5, 1.7), col)
    for side in (-1, 1):                                           # feather sunburst
        for k in range(6):
            a = math.radians(8 + k * 14)
            L = (13.5, 14.5, 14.0, 12.5, 10.5, 8.5)[k]
            root = (side * (3.2 + 0.55 * k), 12.8 + 0.2 * k, -0.4)
            tip = (root[0] + side * L * math.cos(a), root[1] + L * math.sin(a), -1.4 - 0.15 * k)
            trim = k % 2 == 0
            S.add(capsule(root, tip, 1.35, 0.9),
                  (lambda r, t, tr: lambda x, y, z: GOLDL if math.dist((x, y), (t[0], t[1])) < 2.1 else (WHITE if tr else ICE))(root, tip, trim))
    S.add(box(0, 12.6, 0, 3.8, 1.5, 2.2), GOLD)
    S.add(octa(0, 12.6, 2.0, 2.2), E(C(90, 190, 255)))
    S.add(cyl_y(0, 0, 1.35, 2, 11), lambda x, y, z: GOLD if int(y) % 4 < 2 else WHITE)
    S.add(octa(0, 1.4, 0, 3.4), GOLD)
    S.add(octa(0, 1.4, 1.8, 1.3), E(C(90, 190, 255)))
    return S


# ======================================================================= DEMON SWORD - torn flame-wing blade on a spiked hilt
def demon_sword():
    S = Sculpt()
    BONE, RIB, MEM, MEMD, GLOW, GOLD = C(70, 22, 30), C(46, 14, 22), C(176, 30, 42), C(104, 16, 30), C(255, 104, 36), C(232, 180, 52)
    left = [((0, 15), (-10.5, 22.5)), ((0, 21), (-13.5, 30)), ((0, 27), (-11, 38.5)), ((0, 32), (-6, 44))]
    right = [((0, 16), (8.5, 21)), ((0, 22), (11, 28.5)), ((0, 28), (8.5, 36))]
    for ribs, sgn in ((left, 1), (right, 1)):
        for i in range(len(ribs) - 1):
            (a0, t0), (a1, t1) = ribs[i], ribs[i + 1]
            mid = ((t0[0] + t1[0]) / 2 * 0.72, (t0[1] + t1[1]) / 2 - 0.5)       # scalloped, torn trailing edge
            P = Poly([a0, t0, mid, t1, a1])
            S.add(prism(P, 1.4, 1.0, 0.5),
                  (lambda P: lambda x, y, z: E(GLOW) if P.dist(x, y) < 0.8 and abs(x) > 5 else (MEMD if abs(x) < 4 else MEM))(P))
        for (a, t) in ribs: chain(S, [(a[0], a[1]), t], 0.95, RIB, 0.9)
    chain(S, [(0, 12), (0, 44)], 1.15, BONE)
    S.add(box(0, 12.6, 0, 6.2, 1.2, 2.0), C(54, 48, 60))
    for side in (-1, 1):
        chain(S, [(side * 5.5, 12.8, 0), (side * 8.3, 17.5, 2.4), (side * 7.4, 21.5, 4.6)], 1.1, C(160, 26, 38))
        chain(S, [(side * 4.5, 12, 0), (side * 6, 8.5, -1.5)], 0.95, C(54, 48, 60))
    S.add(octa(0, 12.8, 2.1, 1.9), E(GLOW))
    S.add(cyl_y(0, 0, 1.3, 3, 11), lambda x, y, z: C(170, 30, 24) if int(y) % 4 == 0 else GOLD)
    for dx in (-1, 0, 1):
        chain(S, [(0, 2.5, 0), (dx * 3.2, 0.2, dx * 0.5)], 0.95, C(170, 30, 30))
    S.add(sphere(0, 2.4, 0, 2.0), C(60, 20, 26))
    return S


# ======================================================================= SHADOW REAPER - bent scythe with a claw head and glowing blades
def shadow_reaper():
    S = Sculpt()
    DK, SIL, VIO, CYAN, WHT = C(70, 60, 102), C(192, 188, 220), C(150, 110, 255), C(112, 232, 255), C(236, 240, 255)
    H = [(0, 4), (1.8, 11), (-0.8, 19), (1.2, 27), (0.2, 31)]

    def hcol(x, y, z):
        i = int(y / 4.5) % 3
        return E(VIO) if i == 2 else (SIL if i == 1 else DK)
    chain(S, H, 1.45, hcol)
    for h in (9.5, 17):
        S.add(cyl_y(1.2 if h < 14 else 0.0, 0, 2.0, h, h + 1.4), SIL)
    S.add(sphere(0.2, 33, 0, 3.5), C(40, 34, 70))
    S.add(sphere(0.2, 33, 3.0, 1.6), E(CYAN))
    claw = Poly([(0, 30), (-4.5, 35), (-11.5, 38), (-18, 36), (-18.8, 29), (-14.5, 33), (-9.5, 32), (-4.5, 28.5)])
    S.add(prism(claw, 2.6, 1.6), lambda x, y, z: C(70, 60, 102) if claw.dist(x, y) < 1.0 else (WHT if (x + y) % 9 < 2.2 else SIL))
    blades = [Poly([(1.5, 33), (6.5, 36), (12.5, 40), (18.5, 45), (11, 41.5), (4.5, 36)]),
              Poly([(2.5, 31), (8, 33.5), (14.5, 37), (19, 40), (12.5, 37.2), (5, 33.5)]),
              Poly([(3, 29), (9, 30.5), (15.5, 32.5), (12, 31.5), (5.5, 30)])]
    for i, B in enumerate(blades):
        c = (CYAN, VIO, CYAN)[i]
        S.add(prism(B, 2.0, 1.2, 0.7), (lambda B, c: lambda x, y, z: E(WHT) if B.dist(x, y) < 0.8 else E(c))(B, c))
    chain(S, [(0, 3, 0), (-3.2, 0.4, 0)], 1.3, SIL)
    S.add(sphere(0, 2.0, 1.2, 1.2), E(CYAN))
    rng = random.Random(4)
    S.dots([(rng.uniform(-12, 14), rng.uniform(26, 42), rng.choice((-1, 1)) * rng.uniform(3, 5.5)) for _ in range(14)], C(170, 130, 255))
    return S


# ======================================================================= CELESTIAL STAFF - golden scepter holding a star cube
def celestial_staff():
    S = Sculpt()
    GOLD, GOLDL, SKY, WHT, ICE = C(232, 180, 52), C(255, 228, 124), C(110, 170, 255), C(250, 250, 255), C(206, 228, 255)
    chain(S, [(0, 2), (0, 30)], 1.15, lambda x, y, z: SKY if int(y / 4) % 3 == 0 else (WHT if int(y / 4) % 3 == 1 else GOLD))
    for h in (12, 22):
        S.add(octa(0, h, 0, 3.1), GOLD)
        S.add(octa(0, h, 2.0, 1.1), E(SKY))
    S.add(box(0, 1.5, 0, 2.0, 1.6, 2.0), GOLD)
    for side in (-1, 1):
        chain(S, [(0, 30, 0), (side * 4.6, 34, 0), (side * 4.8, 39.5, 0)], 1.0, GOLDL)
        S.add(prism(Poly([(side * 4.0, 36), (side * 9.5, 41), (side * 12.5, 37.5), (side * 8.5, 34.5)]), 1.2, 1.0, 0.5),
              lambda x, y, z: WHT if abs(x) < 10.5 else GOLDL)
    S.add(box(0, 36.5, 0, 4.0, 4.0, 4.0), lambda x, y, z: ICE)

    def face(x, y, z):
        dy = y - 36.5
        if abs(z) > 3.4 and (abs(x) < 0.9 or abs(dy) < 0.8 or abs(abs(x) - abs(dy)) < 0.8): return E(GOLDL)
        if max(abs(x), abs(dy)) > 3.1 or abs(z) > 3.8: return SKY
        return ICE
    S.add(box(0, 36.5, 0, 4.0, 4.0, 4.0), face)
    S.add(box(0, 42, 0, 1.6, 1.6, 1.6), E(C(210, 240, 255)))
    S.add(box(0.8, 45, 0, 1.0, 1.0, 1.0), E(C(200, 170, 255)))
    return S


# ======================================================================= POSEIDON'S TRIDENT - crystal prongs, banded shaft
def poseidons_trident():
    S = Sculpt()
    GOLD, GOLDL, AQ, AQL, TEAL, WHT = C(232, 180, 52), C(255, 226, 130), C(66, 190, 228), C(140, 232, 250), C(40, 168, 164), C(236, 252, 255)
    chain(S, [(0, 2), (0, 28)], 1.2, lambda x, y, z: GOLD if int(y) in (7, 8, 21, 22) else (TEAL if int(y / 3) % 2 == 0 else C(30, 108, 168)))
    S.add(sphere(0, 1.6, 0, 2.1), GOLD); S.add(sphere(0, 1.6, 1.9, 0.9), E(AQL))

    def cup(x, y, z):
        r = math.hypot(x, y - 33.0)
        return 5.0 <= r <= 7.8 and y <= 32.2 and abs(z) <= 1.8
    S.add(cup, lambda x, y, z: GOLDL if y > 29.5 else GOLD)
    S.add(sphere(0, 26.2, 0, 2.3), GOLD)
    prongs = [Poly([(-2.6, 28), (2.6, 28), (2.6, 38), (0, 45.5), (-2.6, 38)]),
              Poly([(-9.6, 31), (-6.2, 31), (-6.2, 38.5), (-8, 43), (-9.8, 38.5), (-11.3, 38.5), (-9.6, 36)]),
              Poly([(6.2, 31), (9.6, 31), (9.6, 36), (11.3, 38.5), (9.8, 38.5), (8, 43), (6.2, 38.5)])]
    for P in prongs:
        S.add(prism(P, 2.0, 1.4, 0.7),
              (lambda P: lambda x, y, z: E(AQL) if P.dist(x, y) < 0.9 else (WHT if (x + y) % 7 < 1.6 else AQ))(P))
    rng = random.Random(5)
    S.dots([(rng.uniform(-10, 10), rng.uniform(6, 42), rng.choice((-1, 1)) * rng.uniform(3, 5.5)) for _ in range(16)], C(190, 245, 255))
    return S


# ======================================================================= FLAME BASHER - volcanic slab cleaver
def flame_basher():
    S = Sculpt()
    ROCK, ROCKL, LAVA, LAVAY, IRON, WOOD = C(52, 42, 50), C(92, 76, 88), C(255, 122, 28), C(255, 224, 96), C(76, 76, 88), C(100, 62, 38)
    P = Poly([(-5.2, 15), (5.2, 15), (5.2, 32), (8.4, 34), (8.4, 40.5), (3.2, 42), (0, 39), (-3.2, 42), (-8.4, 40.5), (-8.4, 34), (-5.2, 32)])

    def col(x, y, z):
        d = P.dist(x, y)
        if d < 1.0: return E(LAVA)
        if d > 1.6:
            v = math.sin(x * 0.95 + y * 0.42) + math.sin(y * 0.78 - x * 0.35) + 0.35 * math.sin(x * 2.0 + y * 1.6)
            if v > 1.4: return E(LAVAY)
            if v > 0.95: return E(LAVA)
        return ROCKL if d < 2.3 else ROCK
    S.add(prism(P, 3.0, 1.8, 1.0), col)
    S.add(prism(Poly([(-5.6, 13), (0, 18.5), (5.6, 13), (0, 7.5)]), 2.2, 1.4, 0.8), IRON)
    S.add(box(0, 13, 0, 8.2, 1.0, 1.6), IRON)
    S.add(octa(0, 13, 2.2, 1.7), E(LAVA))
    S.add(cyl_y(0, 0, 1.3, 3, 8), lambda x, y, z: C(150, 40, 24) if int(y) % 3 == 0 else WOOD)
    S.add(cyl_y(0, 0, 1.8, 7, 8.8), IRON)
    S.add(box(0, 1.8, 0, 2.2, 1.8, 2.2), IRON)
    S.add(octa(0, 1.8, 2.2, 1.1), E(LAVA))
    for sx in (-1, 1): chain(S, [(sx * 2, 2, 0), (sx * 4.2, 0.4, 0)], 0.9, IRON)
    return S


# ======================================================================= LIGHTNING KATANA - the blade is a lightning bolt
def lightning_katana():
    S = Sculpt()
    BOLT, BOLTL, WHT, GOLD, PUR = C(255, 232, 80), C(255, 250, 190), C(232, 244, 255), C(228, 176, 50), C(74, 38, 124)
    path = [(0, 14), (0.4, 21), (-2.4, 24.5), (2.4, 31), (-0.8, 34.5), (3.4, 42), (4.4, 46)]
    rad = [1.9, 1.9, 1.8, 1.7, 1.5, 1.0]

    def dd(x, y):
        return min(seg_dist(x, y, path[i], path[i + 1]) - rad[i] for i in range(len(path) - 1))
    S.add(lambda x, y, z: dd(x, y) <= 0 and abs(z) <= 0.6 + 1.0 * min(1.0, -dd(x, y) / 1.2),
          lambda x, y, z: E(BOLTL) if dd(x, y) > -0.8 else WHT)
    S.add(cyl_y(0, 0, 3.8, 11.4, 13.0), lambda x, y, z: C(150, 104, 24) if math.hypot(x, z) > 3.0 else GOLD)
    for ang in (0, 90, 180, 270):
        a = math.radians(ang)
        S.add(sphere(3.2 * math.cos(a), 12.2, 3.2 * math.sin(a), 0.8), E(BOLT))
    S.add(cyl_y(0, 0, 1.8, 13, 14.8), GOLD)

    def wrap(x, y, z):
        a = math.atan2(z, x)
        k = (int(a / math.pi * 3) + int(y / 1.6)) % 2
        return C(215, 190, 255) if k == 0 and abs(math.sin(a * 3)) < 0.4 else (PUR if k == 0 else C(34, 18, 60))
    S.add(cyl_y(0, 0, 1.35, 2, 11.4), wrap)
    S.add(sphere(0, 1.2, 0, 1.9), GOLD)
    rng = random.Random(21)
    for _ in range(4):
        x, y, z = rng.uniform(-5, 7), rng.uniform(16, 38), rng.choice((-1, 1)) * 2.8
        pts = []
        for _ in range(7):
            pts.append((x, y, z)); x += rng.uniform(-1.4, 1.4); y += rng.uniform(0.3, 1.8)
        S.dots(pts, C(255, 240, 120))
    return S


# ======================================================================= OBSIDIAN GREATSWORD - glowing dark crystal blade
def obsidian_greatsword():
    S = Sculpt()
    OBS, OBSL, MAG, MAGL, PUR = C(34, 20, 56), C(96, 54, 154), C(222, 86, 252), C(255, 170, 255), C(126, 62, 196)
    P = Poly([(-5.8, 15), (5.8, 15), (5.8, 34), (0, 44.5), (-5.8, 34)])

    def col(x, y, z):
        d = P.dist(x, y)
        if d < 1.0: return E(MAG)
        if abs(x) + abs(y - 38.5) < 2.5 or abs(x) + abs(y - 19.5) < 2.5: return E(MAGL)
        if d < 2.2: return OBSL
        band = (x * 0.9 + y * 0.75) % 12
        return C(150, 80, 220) if 4.6 < band < 6.2 else OBS
    S.add(prism(P, 2.9, 1.9), col)
    S.add(box(0, 12.6, 0, 3.0, 1.6, 2.6), OBS)
    S.add(octa(0, 12.6, 2.4, 2.1), E(MAG))
    for side in (-1, 1):
        for a, L in ((-18, 9.5), (8, 12.5), (34, 11.5), (60, 8.5)):
            r = math.radians(a)
            tip = (side * (3 + L * math.cos(r)), 12.6 + L * math.sin(r), 0)
            S.add(capsule((side * 2.6, 12.6, 0), tip, 1.35, 1.7),
                  (lambda t: lambda x, y, z: OBSL if math.dist((x, y), (t[0], t[1])) > 3.0 else PUR)(tip))
    S.add(cyl_y(0, 0, 1.5, 3, 11), lambda x, y, z: E(PUR) if int(y) % 4 == 0 else OBS)
    S.add(octa(0, 1.7, 0, 3.7), MAG)
    return S


WEAPONS = {
    "angel_sword": angel_sword, "demon_sword": demon_sword, "shadow_reaper": shadow_reaper,
    "celestial_staff": celestial_staff, "poseidons_trident": poseidons_trident, "flame_basher": flame_basher,
    "lightning_katana": lightning_katana, "obsidian_greatsword": obsidian_greatsword,
}


def build_all(outdir):
    import os, json
    models, texs = [], []
    for wid, fn in WEAPONS.items():
        S = fn()
        S.shade()
        tp = f'{outdir}/assets/charms/textures/item/{wid}.png'
        m = S.to_model(tp, f"charms:item/{wid}", HANDHELD)
        json.dump(m, open(f'{outdir}/assets/charms/models/item/{wid}.json', 'w'), separators=(',', ':'))
        print(wid, len(S.vox), 'voxels', len(m['elements']), 'boxes')
        models.append(m)
        texs.append(Image.open(tp).convert('RGBA'))
    return models, texs


if __name__ == '__main__':
    import os
    d = 'wtest'
    for sub in ('textures', 'models'):
        os.makedirs(f'{d}/assets/charms/{sub}/item', exist_ok=True)
    models, texs = build_all(d)
    preview(models, 'out/weapons3d_a.png', texs, view=(0, 0), scale_px=11)
    preview(models, 'out/weapons3d_b.png', texs, view=(-34, 16), scale_px=11)
