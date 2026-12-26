import math
import random

from ursina import *
from PIL import Image

import math
import random

SZ, H, CH = 48, 24, 16
NC = SZ // CH
NT = 32
SLOT_GRAY = (139, 139, 139)
SENS = 40
WALK, SPRINT = 4.3, 5.8
GRAVITY, JUMP = 28.0, 8.6
DAY_LEN = 300.0


def C(r, g, b, a=255):
    return Color(r / 255, g / 255, b / 255, a / 255)


app = Ursina(title='Minecraft', borderless=False)
window.color = C(135, 190, 250)
try:
    window.exit_button.visible = False
except Exception:
    pass
try:
    window.fps_counter.enabled = True
except Exception:
    pass

TILE_NAMES = [
    'grass_top', 'grass_side', 'dirt', 'stone', 'cobble', 'log_side', 'log_top',
    'leaves', 'planks', 'sand', 'coal_ore', 'iron_ore', 'diamond_ore',
    'table_top', 'table_side', 'furnace_front', 'furnace_top',
    'stick', 'wood_pickaxe', 'stone_pickaxe', 'iron_pickaxe', 'diamond_pickaxe',
    'wood_sword', 'stone_sword', 'iron_sword', 'iron_ingot', 'coal', 'diamond', 'meat',
]
T = {n: i for i, n in enumerate(TILE_NAMES)}


def make_atlas():
    rnd = random.Random(42)
    img = Image.new('RGBA', (NT * 16, 16), (0, 0, 0, 0))
    px = img.load()

    def cl(v):
        return max(0, min(255, int(v)))

    def put(t, x, y, c):
        if 0 <= x < 16 and 0 <= y < 16:
            px[t * 16 + x, y] = (cl(c[0]), cl(c[1]), cl(c[2]), 255)

    def fill(t, base, var):
        for y in range(16):
            for x in range(16):
                v = rnd.randint(-var, var) if var else 0
                put(t, x, y, (base[0] + v, base[1] + v, base[2] + v))

    def cobble(t):
        for y in range(16):
            for x in range(16):
                cx = (x + (y // 5) * 2) // 5
                cy = y // 5
                g = 88 + ((cx * 7 + cy * 13) % 5) * 11 + rnd.randint(-5, 5)
                if (x + (y // 5) * 2) % 5 == 0 or y % 5 == 0:
                    g -= 35
                put(t, x, y, (g, g, g))

    fill(T['grass_top'], (106, 170, 58), 14)

    t = T['dirt']
    fill(t, (134, 96, 67), 12)
    for _ in range(14):
        put(t, rnd.randint(0, 15), rnd.randint(0, 15), (108, 76, 50))

    t = T['grass_side']
    fill(t, (134, 96, 67), 12)
    for x in range(16):
        d = 3 + rnd.randint(0, 2)
        for y in range(d):
            v = rnd.randint(-14, 14)
            put(t, x, y, (106 + v, 170 + v, 58 + v))

    fill(T['stone'], (127, 127, 127), 11)
    cobble(T['cobble'])

    t = T['furnace_front']
    cobble(t)
    for y in range(7, 14):
        for x in range(3, 13):
            put(t, x, y, (35, 35, 35))
    for x, y in ((6, 12), (7, 12), (8, 12), (9, 12), (7, 11), (8, 11), (8, 10)):
        put(t, x, y, (255, 160 + rnd.randint(-30, 30), 40))
    for y in range(2, 4):
        for x in range(4, 12):
            put(t, x, y, (60, 60, 60))

    t = T['furnace_top']
    cobble(t)
    for i in range(16):
        for tt in (0, 15):
            put(t, i, tt, (70, 70, 70))
            put(t, tt, i, (70, 70, 70))

    t = T['log_side']
    for x in range(16):
        stripe = rnd.randint(-14, 6)
        for y in range(16):
            v = stripe + rnd.randint(-5, 5)
            put(t, x, y, (104 + v, 82 + v, 50 + v))

    t = T['log_top']
    for y in range(16):
        for x in range(16):
            d = max(abs(x - 7.5), abs(y - 7.5))
            if d > 6.5:
                c = (88, 68, 40)
            else:
                c = (176, 142, 88) if int(d) % 2 == 0 else (152, 120, 72)
            v = rnd.randint(-4, 4)
            put(t, x, y, (c[0] + v, c[1] + v, c[2] + v))

    t = T['leaves']
    fill(t, (48, 112, 24), 20)
    for _ in range(24):
        put(t, rnd.randint(0, 15), rnd.randint(0, 15), (28, 78, 14))

    t = T['planks']
    fill(t, (160, 130, 82), 7)
    for y in (3, 7, 11, 15):
        for x in range(16):
            put(t, x, y, (110, 84, 48))
    for y0 in range(0, 16, 4):
        jx = (5 + y0 * 3) % 14 + 1
        for y in range(y0, y0 + 3):
            put(t, jx, y, (122, 94, 56))

    fill(T['sand'], (219, 207, 163), 7)

    def ore(name, spot):
        tt = T[name]
        fill(tt, (127, 127, 127), 10)
        for _ in range(6):
            cx, cy = rnd.randint(1, 13), rnd.randint(1, 13)
            for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
                if rnd.random() < 0.8:
                    v = rnd.randint(-15, 15)
                    put(tt, cx + dx, cy + dy, (spot[0] + v, spot[1] + v, spot[2] + v))

    ore('coal_ore', (35, 35, 35))
    ore('iron_ore', (216, 175, 147))
    ore('diamond_ore', (93, 219, 213))

    t = T['table_top']
    fill(t, (160, 130, 82), 6)
    for y in range(16):
        for x in range(16):
            if x % 5 == 0 or y % 5 == 0:
                put(t, x, y, (105, 76, 42))

    t = T['table_side']
    fill(t, (160, 130, 82), 6)
    for y in range(4):
        for x in range(16):
            put(t, x, y, (95 + rnd.randint(-5, 5), 66, 36))
    for x in range(16):
        put(t, x, 4, (70, 48, 26))
    for x in range(2, 14):
        put(t, x, 9, (200, 170, 110))

    for name in ('stick', 'wood_pickaxe', 'stone_pickaxe', 'iron_pickaxe', 'diamond_pickaxe',
                 'wood_sword', 'stone_sword', 'iron_sword', 'iron_ingot', 'coal', 'diamond', 'meat'):
        fill(T[name], SLOT_GRAY, 0)

    brown = (121, 85, 48)

    t = T['stick']
    for k in range(10):
        put(t, 3 + k, 12 - k, brown)
        put(t, 4 + k, 12 - k, (140, 100, 58))

    def pickaxe(name, col):
        tt = T[name]
        dark = (col[0] * 0.7, col[1] * 0.7, col[2] * 0.7)
        for k in range(10):
            put(tt, 3 + k, 13 - k, brown)
        for x, y in ((5, 3), (6, 2), (7, 2), (8, 2), (9, 2), (10, 3), (11, 4), (12, 5), (13, 6), (13, 7)):
            put(tt, x, y, col)
        for x, y in ((6, 3), (7, 3), (8, 3), (9, 3), (10, 4), (11, 5), (12, 6)):
            put(tt, x, y, dark)

    def sword(name, col):
        tt = T[name]
        dark = (col[0] * 0.75, col[1] * 0.75, col[2] * 0.75)
        for x, y in ((3, 14), (4, 13)):
            put(tt, x, y, brown)
        for x, y in ((3, 10), (4, 11), (5, 12), (6, 13)):
            put(tt, x, y, (90, 65, 40))
        for k in range(8):
            put(tt, 5 + k, 11 - k, col)
            put(tt, 6 + k, 11 - k, dark)

    tiers = {'wood': (160, 120, 60), 'stone': (150, 150, 150),
             'iron': (230, 230, 230), 'diamond': (90, 230, 225)}
    for n, col in tiers.items():
        pickaxe(n + '_pickaxe', col)
    for n in ('wood', 'stone', 'iron'):
        sword(n + '_sword', tiers[n])

    t = T['iron_ingot']
    for y in range(6, 10):
        for x in range(3, 13):
            c = (232, 232, 232)
            if y == 9:
                c = (170, 170, 170)
            if x == 3:
                c = (255, 255, 255)
            put(t, x, y, c)

    t = T['coal']
    for y in range(16):
        for x in range(16):
            if ((x - 8) / 5) ** 2 + ((y - 8) / 4) ** 2 < 1:
                v = rnd.randint(-10, 10)
                put(t, x, y, (38 + v, 38 + v, 38 + v))

    t = T['diamond']
    for y in range(16):
        for x in range(16):
            d = abs(x - 7.5) + abs(y - 7.5)
            if d < 6:
                put(t, x, y, (180, 250, 250) if d < 3 else (92, 219, 213))

    t = T['meat']
    for y in range(16):
        for x in range(16):
            if ((x - 8) / 5.5) ** 2 + ((y - 8) / 4) ** 2 < 1:
                put(t, x, y, (205 + rnd.randint(-8, 8), 90, 90))
    for x, y in ((2, 7), (2, 8), (3, 7), (3, 8)):
        put(t, x, y, (240, 240, 230))

    Texture.default_filtering = None
    tex = Texture(img)
    try:
        tex.filtering = None
    except Exception:
        pass
    return tex


atlas = make_atlas()

ID = {'grass': 1, 'dirt': 2, 'stone': 3, 'cobble': 4, 'log': 5, 'leaves': 6, 'planks': 7,
      'sand': 8, 'coal_ore': 9, 'iron_ore': 10, 'diamond_ore': 11, 'crafting_table': 12,
      'furnace': 13}
NAME_OF = {v: k for k, v in ID.items()}

FACE_TILES = {
    1: (T['grass_top'], T['grass_side'], T['dirt']),
    2: (T['dirt'],) * 3,
    3: (T['stone'],) * 3,
    4: (T['cobble'],) * 3,
    5: (T['log_top'], T['log_side'], T['log_top']),
    6: (T['leaves'],) * 3,
    7: (T['planks'],) * 3,
    8: (T['sand'],) * 3,
    9: (T['coal_ore'],) * 3,
    10: (T['iron_ore'],) * 3,
    11: (T['diamond_ore'],) * 3,
    12: (T['table_top'], T['table_side'], T['planks']),
    13: (T['furnace_top'], T['furnace_front'], T['cobble']),
}

BINFO = {1: (0.7, False, 0), 2: (0.6, False, 0), 3: (3.0, True, 1), 4: (3.5, True, 1),
         5: (2.0, False, 0), 6: (0.25, False, 0), 7: (1.6, False, 0), 8: (0.6, False, 0),
         9: (4.0, True, 1), 10: (5.0, True, 2), 11: (5.5, True, 3), 12: (1.6, False, 0),
         13: (3.5, True, 1)}
SPEEDS = [1, 2.5, 4, 6, 8]

ICON = {n: FACE_TILES[i][1] for n, i in ID.items()}
for _n in ('stick', 'wood_pickaxe', 'stone_pickaxe', 'iron_pickaxe', 'diamond_pickaxe', 'wood_sword',
           'stone_sword', 'iron_sword', 'iron_ingot', 'coal', 'diamond', 'meat'):
    ICON[_n] = T[_n]
ICON['crafting_table'] = T['table_top']

PICK_TIER = {'wood_pickaxe': 1, 'stone_pickaxe': 2, 'iron_pickaxe': 3, 'diamond_pickaxe': 4}
SWORD_DMG = {'wood_sword': 4, 'stone_sword': 5, 'iron_sword': 7}

RECIPE_DEFS = [
    (('L',), {'L': 'log'}, 'planks', 4),
    (('P', 'P'), {'P': 'planks'}, 'stick', 4),
    (('PP', 'PP'), {'P': 'planks'}, 'crafting_table', 1),
    (('CCC', 'C C', 'CCC'), {'C': 'cobble'}, 'furnace', 1),
    (('PPP', ' S ', ' S '), {'P': 'planks', 'S': 'stick'}, 'wood_pickaxe', 1),
    (('CCC', ' S ', ' S '), {'C': 'cobble', 'S': 'stick'}, 'stone_pickaxe', 1),
    (('III', ' S ', ' S '), {'I': 'iron_ingot', 'S': 'stick'}, 'iron_pickaxe', 1),
    (('DDD', ' S ', ' S '), {'D': 'diamond', 'S': 'stick'}, 'diamond_pickaxe', 1),
    (('P', 'P', 'S'), {'P': 'planks', 'S': 'stick'}, 'wood_sword', 1),
    (('C', 'C', 'S'), {'C': 'cobble', 'S': 'stick'}, 'stone_sword', 1),
    (('I', 'I', 'S'), {'I': 'iron_ingot', 'S': 'stick'}, 'iron_sword', 1),
]
RECIPES = []
for _pat, _key, _out, _qty in RECIPE_DEFS:
    RECIPES.append(([[_key.get(ch) for ch in row] for row in _pat], _out, _qty))


def maxstack(n):
    return 1 if (n.endswith('pickaxe') or n.endswith('sword')) else 64


def match_recipe(items):
    rows = [r for r in range(3) if any(items[r * 3 + c] for c in range(3))]
    cols = [c for c in range(3) if any(items[r * 3 + c] for r in range(3))]
    if not rows:
        return None
    sub = [[items[r * 3 + c] for c in range(cols[0], cols[-1] + 1)] for r in range(rows[0], rows[-1] + 1)]
    for pat, out, qty in RECIPES:
        if sub == pat or sub == [row[::-1] for row in pat]:
            return out, qty
    return None


world = bytearray(SZ * SZ * H)
heights = [[0] * SZ for _ in range(SZ)]


def get(x, y, z):
    if 0 <= x < SZ and 0 <= z < SZ and 0 <= y < H:
        return world[(x * SZ + z) * H + y]
    return 0


def solid(x, y, z):
    if y < 0:
        return True
    if y >= H:
        return False
    if x < 0 or z < 0 or x >= SZ or z >= SZ:
        return True
    return world[(x * SZ + z) * H + y] != 0


def inb(x, y, z):
    return 0 <= x < SZ and 0 <= z < SZ and 0 <= y < H


def top_y(x, z):
    x = max(0, min(SZ - 1, int(x)))
    z = max(0, min(SZ - 1, int(z)))
    base = (x * SZ + z) * H
    for y in range(H - 1, -1, -1):
        if world[base + y]:
            return y + 1
    return 1


def gen_world():
    rnd = random.Random(1234)
    ph = [rnd.uniform(0, 6.28) for _ in range(6)]
    for x in range(SZ):
        for z in range(SZ):
            h = (9 + 3.2 * math.sin(x * 0.11 + ph[0]) + 2.6 * math.sin(z * 0.09 + ph[1])
                 + 2.0 * math.sin((x + z) * 0.06 + ph[2])
                 + 1.2 * math.sin(x * 0.3 + ph[3]) * math.sin(z * 0.27 + ph[4]))
            h = int(max(3, min(H - 8, h)))
            heights[x][z] = h
            sandy = h <= 7
            base = (x * SZ + z) * H
            for y in range(h):
                if y == h - 1:
                    b = ID['sand'] if sandy else ID['grass']
                elif y >= h - 4:
                    b = ID['sand'] if sandy else ID['dirt']
                else:
                    b = ID['stone']
                world[base + y] = b

    stone = ID['stone']
    for x in range(SZ):
        for z in range(SZ):
            for y in range(1, heights[x][z] - 3):
                if world[(x * SZ + z) * H + y] != stone:
                    continue
                r = rnd.random()
                ore = 0
                if y <= 5 and r < 0.007:
                    ore = ID['diamond_ore']
                elif y <= 11 and r < 0.016:
                    ore = ID['iron_ore']
                elif r < 0.032:
                    ore = ID['coal_ore']
                if ore:
                    world[(x * SZ + z) * H + y] = ore
                    for _ in range(3):
                        nx, ny, nz = x + rnd.randint(-1, 1), y + rnd.randint(-1, 1), z + rnd.randint(-1, 1)
                        if inb(nx, ny, nz) and get(nx, ny, nz) == stone and rnd.random() < 0.6:
                            world[(nx * SZ + nz) * H + ny] = ore

    for _ in range(9):
        cx, cz, cy = rnd.randint(6, SZ - 7), rnd.randint(6, SZ - 7), rnd.randint(3, 8)
        r = rnd.uniform(1.8, 3.2)
        for x in range(int(cx - r) - 1, int(cx + r) + 2):
            for z in range(int(cz - r) - 1, int(cz + r) + 2):
                for y in range(int(cy - r) - 1, int(cy + r) + 2):
                    if not inb(x, y, z) or y < 1 or y >= heights[x][z] - 2:
                        continue
                    if (x - cx) ** 2 + (z - cz) ** 2 + (y - cy) ** 2 <= r * r:
                        world[(x * SZ + z) * H + y] = 0

    trees = []
    for _ in range(300):
        if len(trees) >= 22:
            break
        x, z = rnd.randint(3, SZ - 4), rnd.randint(3, SZ - 4)
        h = heights[x][z]
        if get(x, h - 1, z) != ID['grass']:
            continue
        if math.hypot(x - SZ / 2, z - SZ / 2) < 5:
            continue
        if any(abs(x - tx) < 4 and abs(z - tz) < 4 for tx, tz in trees):
            continue
        trees.append((x, z))
        th = rnd.randint(4, 5)
        top = h + th
        for dy in range(-2, 2):
            rad = 2 if dy < 0 else 1
            for dx in range(-rad, rad + 1):
                for dz in range(-rad, rad + 1):
                    if abs(dx) == rad and abs(dz) == rad and (rad == 2 or dy == 1) and rnd.random() < 0.6:
                        continue
                    lx, ly, lz = x + dx, top + dy, z + dz
                    if inb(lx, ly, lz) and get(lx, ly, lz) == 0:
                        world[(lx * SZ + lz) * H + ly] = ID['leaves']
        for y in range(h, top):
            world[(x * SZ + z) * H + y] = ID['log']


EPS_U = 0.25 / (NT * 16)
EPS_V = 0.25 / 16
SHADES = {s: Color(s, s, s, 1) for s in (1.0, 0.8, 0.65, 0.5)}
FACES = [
    ((0, 1, 0), [(0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)], [(0, 0), (0, 1), (1, 1), (1, 0)], 1.0, 0),
    ((0, -1, 0), [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)], [(0, 0), (1, 0), (1, 1), (0, 1)], 0.5, 2),
    ((1, 0, 0), [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)], [(0, 0), (0, 1), (1, 1), (1, 0)], 0.8, 1),
    ((-1, 0, 0), [(0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)], [(0, 0), (1, 0), (1, 1), (0, 1)], 0.8, 1),
    ((0, 0, 1), [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)], [(0, 0), (1, 0), (1, 1), (0, 1)], 0.65, 1),
    ((0, 0, -1), [(0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0)], [(0, 0), (0, 1), (1, 1), (1, 0)], 0.65, 1),
]
QUAD = (0, 1, 2, 0, 2, 3)


def opaque(x, y, z):
    if y < 0:
        return True
    if y >= H:
        return False
    if x < 0 or z < 0 or x >= SZ or z >= SZ:
        return True
    return world[(x * SZ + z) * H + y] != 0


def build_chunk(cx, cz):
    verts, uvs, cols = [], [], []
    x0, z0 = cx * CH, cz * CH
    for x in range(x0, x0 + CH):
        for z in range(z0, z0 + CH):
            base = (x * SZ + z) * H
            for y in range(H):
                b = world[base + y]
                if not b:
                    continue
                tiles = FACE_TILES[b]
                for (dx, dy, dz), vs, us, shade, which in FACES:
                    if opaque(x + dx, y + dy, z + dz):
                        continue
                    t = tiles[which]
                    u0, u1 = t / NT + EPS_U, (t + 1) / NT - EPS_U
                    v0, v1 = EPS_V, 1 - EPS_V
                    col = SHADES[shade]
                    for i in QUAD:
                        vx, vy, vz = vs[i]
                        verts.append((x + vx, y + vy, z + vz))
                        a, c = us[i]
                        uvs.append((u1 if a else u0, v1 if c else v0))
                        cols.append(col)
    return Mesh(vertices=verts, uvs=uvs, colors=cols)


chunks = {}
dirty = set()


def mark_dirty(x, z):
    cx, cz = x // CH, z // CH
    dirty.add((cx, cz))
    if x % CH == 0 and cx > 0:
        dirty.add((cx - 1, cz))
    if x % CH == CH - 1 and cx < NC - 1:
        dirty.add((cx + 1, cz))
    if z % CH == 0 and cz > 0:
        dirty.add((cx, cz - 1))
    if z % CH == CH - 1 and cz < NC - 1:
        dirty.add((cx, cz + 1))


def set_block(x, y, z, b):
    world[(x * SZ + z) * H + y] = b
    mark_dirty(x, z)


def rebuild(cx, cz):
    mesh = build_chunk(cx, cz)
    if (cx, cz) in chunks:
        chunks[(cx, cz)].model = mesh
    else:
        chunks[(cx, cz)] = Entity(model=mesh, texture=atlas, double_sided=True)


gen_world()
for _cx in range(NC):
    for _cz in range(NC):
        rebuild(_cx, _cz)

sky = Sky()


def box_hit(px, py, pz, hw, hh):
    for x in range(math.floor(px - hw + 1e-3), math.floor(px + hw - 1e-3) + 1):
        for z in range(math.floor(pz - hw + 1e-3), math.floor(pz + hw - 1e-3) + 1):
            for y in range(math.floor(py + 1e-3), math.floor(py + hh - 1e-3) + 1):
                if solid(x, y, z):
                    return True
    return False


def move_box(p, v, hw, hh, dt):
    hit = False
    nx = p[0] + v[0] * dt
    if box_hit(nx, p[1], p[2], hw, hh):
        v[0] = 0
        hit = True
    else:
        p[0] = nx
    nz = p[2] + v[2] * dt
    if box_hit(p[0], p[1], nz, hw, hh):
        v[2] = 0
        hit = True
    else:
        p[2] = nz
    ny = p[1] + v[1] * dt
    ground = False
    if box_hit(p[0], ny, p[2], hw, hh):
        if v[1] < 0:
            ground = True
            p[1] = math.floor(ny) + 1
        v[1] = 0
    else:
        p[1] = ny
    return ground, hit


def raycast_block(o, d, maxd):
    x, y, z = math.floor(o[0]), math.floor(o[1]), math.floor(o[2])
    sx, sy, sz = (1 if d[0] > 0 else -1), (1 if d[1] > 0 else -1), (1 if d[2] > 0 else -1)

    def init(oc, dc, c):
        if dc == 0:
            return 1e30, 1e30
        nxt = c + 1 if dc > 0 else c
        return (nxt - oc) / dc, abs(1 / dc)

    tmx, tdx = init(o[0], d[0], x)
    tmy, tdy = init(o[1], d[1], y)
    tmz, tdz = init(o[2], d[2], z)
    prev = None
    t = 0.0
    while t <= maxd:
        if get(x, y, z):
            return (x, y, z), prev, t
        prev = (x, y, z)
        if tmx < tmy and tmx < tmz:
            x += sx
            t = tmx
            tmx += tdx
        elif tmy < tmz:
            y += sy
            t = tmy
            tmy += tdy
        else:
            z += sz
            t = tmz
            tmz += tdz
    return None, None, maxd


class S:
    pass


S.hp = 20
S.P = [SZ / 2 + 0.5, top_y(SZ // 2, SZ // 2) + 0.05, SZ / 2 + 0.5]
S.spawn = list(S.P)
S.V = [0.0, 0.0, 0.0]
S.ground = False
S.yaw = 0.0
S.pitch = 0.0
S.paused = False
S.gui = None
S.fpos = None
S.entries = []
S.sel = 0
S.target = (None, None, 0)
S.mine_pos = None
S.mine_t = 0.0
S.mine_lock = 0.0
S.hurt_t = 0.0
S.regen = 0.0
S.spawn_t = 10.0
S.clock = 0.1 * DAY_LEN
S.light = 1.0

inv = [[None, 0] for _ in range(36)]
grid = [[None, 0] for _ in range(9)]
outc = [None, 0]
cursor = [None, 0]
furnaces = {}


def add_item(n, c=1):
    m = maxstack(n)
    for s in inv:
        if c <= 0:
            break
        if s[0] == n and s[1] < m:
            mv = min(m - s[1], c)
            s[1] += mv
            c -= mv
    for s in inv:
        if c <= 0:
            break
        if s[0] is None:
            mv = min(m, c)
            s[0], s[1] = n, mv
            c -= mv
    return c


def clear(s):
    s[0], s[1] = None, 0


def held():
    return inv[S.sel][0]


def use_held():
    s = inv[S.sel]
    s[1] -= 1
    if s[1] <= 0:
        clear(s)


player = Entity()
pivot = Entity(parent=player, y=1.62)
camera.parent = pivot
camera.position = (0, 0, 0)
camera.rotation = (0, 0, 0)
camera.fov = 85
try:
    camera.clip_plane_near = 0.05
except Exception:
    pass

highlight = Entity(model='cube', color=Color(0, 0, 0, 0.25), scale=1.004, enabled=False)


def icon(parent, name, x, y, size, z=0):
    t = ICON[name]
    return Entity(parent=parent, model='quad', texture=atlas, texture_scale=(1 / NT, 1),
                  texture_offset=(t / NT, 0), scale=size, position=(x, y, z))


class VSlot:
    def __init__(self, parent, x, y, size=0.074):
        self.border = Entity(parent=parent, model='quad', color=C(40, 40, 40), scale=size + 0.008,
                             position=(x, y, 0.1))
        self.bg = Entity(parent=parent, model='quad', color=C(*SLOT_GRAY), scale=size, position=(x, y, 0.05))
        self.ic = icon(parent, 'dirt', x, y, size * 0.8, 0)
        self.ic.enabled = False
        self.cnt = Text('', parent=parent, origin=(0, 0), position=(x + size * 0.28, y - size * 0.3, -0.1),
                        scale=0.9)
        self.last = None

    def show(self, s):
        want = s[0] is not None
        if self.ic.enabled != want:
            self.ic.enabled = want
        key = (s[0], s[1])
        if key != self.last:
            self.last = key
            if want:
                self.ic.texture_offset = (ICON[s[0]] / NT, 0)
                self.cnt.text = str(s[1]) if s[1] > 1 else ''
            else:
                self.cnt.text = ''


hud = Entity(parent=camera.ui)
Entity(parent=hud, model='quad', color=color.white, scale=(0.003, 0.02), z=-0.5)
Entity(parent=hud, model='quad', color=color.white, scale=(0.02, 0.003), z=-0.5)
bar = Entity(parent=hud, model='quad', color=C(255, 255, 255, 200), scale=(0.0001, 0.006),
             origin=(-.5, 0), position=(-0.05, -0.04, -0.5))
hearts = [Entity(parent=hud, model='quad', color=C(220, 30, 30), scale=0.03,
                 position=(-0.36 + i * 0.036, -0.375, 0)) for i in range(10)]
hud_slots = [VSlot(hud, (i - 4) * 0.08, -0.44) for i in range(9)]

hurt = Entity(parent=camera.ui, model='quad', color=Color(1, 0, 0, 0), scale=(3, 2), z=0.9)

panel = Entity(parent=camera.ui, enabled=False)
Entity(parent=panel, model='quad', scale=(3, 2), color=Color(0, 0, 0, 0.45), z=0.5)
Entity(parent=panel, model='quad', scale=(0.86, 0.76), color=C(198, 198, 198), position=(0, 0.02, 0.3))
Entity(parent=panel, model='quad', scale=(0.058, 0.014), color=C(110, 110, 110), position=(0.05, 0.219, 0.1))

PITCH = 0.082
inv_v = []
for _i in range(36):
    if _i < 9:
        _x, _y = (_i - 4) * PITCH, -0.265
    else:
        _x, _y = ((_i - 9) % 9 - 4) * PITCH, 0.01 - ((_i - 9) // 9) * PITCH
    inv_v.append((VSlot(panel, _x, _y), _x, _y))

g2 = Entity(parent=panel)
g3 = Entity(parent=panel)
gf = Entity(parent=panel)

g2_cells = []
for _k, _idx in enumerate((0, 1, 3, 4)):
    _x, _y = -0.12 + (_k % 2) * PITCH, 0.26 - (_k // 2) * PITCH
    g2_cells.append((_idx, VSlot(g2, _x, _y), _x, _y))
out2 = VSlot(g2, 0.14, 0.219)

g3_cells = []
for _idx in range(9):
    _x, _y = -0.2 + (_idx % 3) * PITCH, 0.30 - (_idx // 3) * PITCH
    g3_cells.append((_idx, VSlot(g3, _x, _y), _x, _y))
out3 = VSlot(g3, 0.14, 0.219)

fin_v = VSlot(gf, -0.04, 0.30)
ffuel_v = VSlot(gf, -0.04, 0.136)
fout_v = VSlot(gf, 0.14, 0.219)
fbar = Entity(parent=gf, model='quad', color=C(255, 140, 30), scale=(0.0001, 0.014), origin=(-.5, 0),
              position=(0.021, 0.219, -0.05))

cur_ic = icon(camera.ui, 'dirt', 0, 0, 0.06, -0.5)
cur_ic.enabled = False
cur_cnt = Text('', parent=camera.ui, origin=(0, 0), position=(0, 0, -0.6), scale=0.9)
cur_last = [None]


def update_craft():
    items = [g[0] for g in grid]
    res = match_recipe(items)
    if res:
        outc[0], outc[1] = res
    else:
        clear(outc)


def refresh_ui():
    for i, v in enumerate(hud_slots):
        v.show(inv[i])
        v.border.color = color.white if i == S.sel else C(40, 40, 40)
    for i, h in enumerate(hearts):
        h.color = C(220, 30, 30) if S.hp >= 2 * (i + 1) else (C(235, 130, 40) if S.hp == 2 * i + 1 else C(60, 20, 20))
    if S.gui:
        for e in S.entries:
            e[3].show(e[0])


def build_entries(mode):
    ent = [(inv[i], x, y, v, 'n') for i, (v, x, y) in enumerate(inv_v)]
    if mode == 'inv':
        ent += [(grid[i], x, y, v, 'n') for i, v, x, y in g2_cells]
        ent.append((outc, 0.14, 0.219, out2, 'co'))
    elif mode == 'table':
        ent += [(grid[i], x, y, v, 'n') for i, v, x, y in g3_cells]
        ent.append((outc, 0.14, 0.219, out3, 'co'))
    else:
        fs = furnaces[S.fpos]['s']
        ent.append((fs[0], -0.04, 0.30, fin_v, 'fin'))
        ent.append((fs[1], -0.04, 0.136, ffuel_v, 'ffuel'))
        ent.append((fs[2], 0.14, 0.219, fout_v, 'fo'))
    return ent


def open_gui(mode, pos=None):
    S.gui = mode
    S.fpos = pos
    panel.enabled = True
    hud.enabled = False
    g2.enabled = mode == 'inv'
    g3.enabled = mode == 'table'
    gf.enabled = mode == 'furnace'
    mouse.locked = False
    S.entries = build_entries(mode)
    update_craft()
    refresh_ui()


def close_gui():
    for g in grid:
        if g[0]:
            add_item(g[0], g[1])
            clear(g)
    if cursor[0]:
        add_item(cursor[0], cursor[1])
        clear(cursor)
    clear(outc)
    S.gui = None
    S.fpos = None
    panel.enabled = False
    hud.enabled = True
    cur_ic.enabled = False
    cur_cnt.text = ''
    cur_last[0] = None
    mouse.locked = True
    refresh_ui()


def consume_craft():
    for g in grid:
        if g[0]:
            g[1] -= 1
            if g[1] <= 0:
                clear(g)


def slot_click(s, kind, right):
    cur = cursor
    if kind in ('co', 'fo'):
        if s[0] is None:
            return
        if cur[0] is None or (cur[0] == s[0] and cur[1] + s[1] <= maxstack(s[0])):
            if cur[0] is None:
                cur[0], cur[1] = s[0], 0
            cur[1] += s[1]
            if kind == 'co':
                consume_craft()
            else:
                clear(s)
        return
    if cur[0] is not None:
        if kind == 'fin' and cur[0] != 'iron_ore':
            return
        if kind == 'ffuel' and cur[0] != 'coal':
            return
    if not right:
        if cur[0] is None:
            if s[0] is not None:
                cur[0], cur[1] = s[0], s[1]
                clear(s)
        elif s[0] is None:
            s[0], s[1] = cur[0], cur[1]
            clear(cur)
        elif s[0] == cur[0]:
            mv = min(maxstack(s[0]) - s[1], cur[1])
            s[1] += mv
            cur[1] -= mv
            if cur[1] <= 0:
                clear(cur)
        else:
            s[0], cur[0] = cur[0], s[0]
            s[1], cur[1] = cur[1], s[1]
    else:
        if cur[0] is None:
            if s[0] is not None:
                half = (s[1] + 1) // 2
                cur[0], cur[1] = s[0], half
                s[1] -= half
                if s[1] <= 0:
                    clear(s)
        elif s[0] is None:
            s[0], s[1] = cur[0], 1
            cur[1] -= 1
            if cur[1] <= 0:
                clear(cur)
        elif s[0] == cur[0] and s[1] < maxstack(s[0]):
            s[1] += 1
            cur[1] -= 1
            if cur[1] <= 0:
                clear(cur)
        else:
            s[0], cur[0] = cur[0], s[0]
            s[1], cur[1] = cur[1], s[1]


def gui_click(right):
    mx, my = mouse.x, mouse.y
    for s, x, y, v, kind in S.entries:
        if abs(mx - x) < 0.041 and abs(my - y) < 0.041:
            slot_click(s, kind, right)
            break
    if S.gui in ('inv', 'table'):
        update_craft()
    refresh_ui()


def tick_furnaces(dt):
    for f in furnaces.values():
        fi, ff, fo = f['s']
        can = fi[0] == 'iron_ore' and (fo[0] is None or (fo[0] == 'iron_ingot' and fo[1] < 64))
        if can:
            if f['burn'] <= 0 and ff[0] == 'coal':
                ff[1] -= 1
                if ff[1] <= 0:
                    clear(ff)
                f['burn'] = 40.0
            if f['burn'] > 0:
                f['burn'] -= dt
                f['prog'] += dt
                if f['prog'] >= 5:
                    f['prog'] = 0
                    fi[1] -= 1
                    if fi[1] <= 0:
                        clear(fi)
                    fo[0] = 'iron_ingot'
                    fo[1] += 1
            else:
                f['prog'] = 0
        else:
            f['prog'] = 0


def mix(col, to, k):
    return tuple(col[i] * (1 - k) + to[i] * k for i in range(3))


mobs = []


class Mob:
    def __init__(self, kind, x, z):
        self.kind = kind
        self.hw, self.hh = (0.3, 1.9) if kind == 'zombie' else (0.4, 0.9)
        self.hp = 20 if kind == 'zombie' else 10
        self.p = [x, top_y(x, z) + 0.05, z]
        self.v = [0.0, 0.0, 0.0]
        self.heading = random.uniform(0, 6.28)
        self.timer = 0.0
        self.moving = False
        self.cool = 0.5
        self.knock = 0.0
        self.flash = 0.0
        self.walk = 0.0
        self.burning = False
        self.fire = []
        self.fire_t = 0.0
        self.parts = []
        self.legs = []
        self.root = Entity(position=tuple(self.p))
        if kind == 'zombie':
            skin, shirt, pants = (70, 130, 70), (40, 90, 160), (50, 50, 130)
            for sx in (-1, 1):
                self.leg(sx * 0.14, 0, 0.7, 0.25, pants)
                self.cube(skin, (0.18, 0.18, 0.65), (sx * 0.34, 1.3, 0.3))
                self.cube((20, 20, 20), (0.1, 0.08, 0.02), (sx * 0.12, 1.68, 0.26))
            self.cube(shirt, (0.5, 0.7, 0.28), (0, 1.05, 0))
            self.cube(skin, (0.5, 0.5, 0.5), (0, 1.65, 0))
        else:
            pink, dark = (240, 160, 160), (225, 140, 145)
            for sx in (-1, 1):
                for sz in (-1, 1):
                    self.leg(sx * 0.2, sz * 0.3, 0.3, 0.2, dark)
                self.cube((20, 20, 20), (0.07, 0.07, 0.02), (sx * 0.12, 0.8, 0.83))
            self.cube(pink, (0.6, 0.55, 0.95), (0, 0.58, 0))
            self.cube(pink, (0.46, 0.46, 0.4), (0, 0.72, 0.62))
            self.cube((225, 125, 135), (0.24, 0.16, 0.08), (0, 0.64, 0.86))

    def cube(self, col, scale, pos, parent=None):
        e = Entity(parent=parent or self.root, model='cube', color=C(*col), scale=scale, position=pos)
        self.parts.append((e, col))
        return e

    def leg(self, x, z, h, w, col):
        pv = Entity(parent=self.root, position=(x, h, z))
        self.cube(col, (w, h, w), (0, -h / 2, 0), parent=pv)
        self.legs.append((pv, 1 if (x * (z + 0.01)) > 0 else -1))

    def hit(self, dmg, kx, kz):
        self.hp -= dmg
        self.v[0], self.v[2], self.v[1] = kx * 7, kz * 7, 5
        self.knock = 0.3
        self.flash = 0.18
        for e, col in self.parts:
            e.color = C(*mix(col, (255, 40, 40), 0.65))

    def update(self, dt):
        px, py, pz = S.P
        dx, dz = px - self.p[0], pz - self.p[2]
        dist = math.hypot(dx, dz)
        speed = 0.0
        if self.kind == 'zombie' and dist < 18 and abs(py - self.p[1]) < 6:
            self.heading = math.atan2(dx, dz)
            speed = 2.6 if dist > 0.9 else 0.0
            if dist < 1.2 and abs(py - self.p[1]) < 1.6:
                self.cool -= dt
                if self.cool <= 0:
                    damage(3)
                    self.cool = 1.0
        else:
            self.timer -= dt
            if self.timer <= 0:
                self.timer = random.uniform(1.5, 4.0)
                self.moving = random.random() < 0.6
                self.heading = random.uniform(0, 6.28)
            speed = 1.3 if self.moving else 0.0
        if self.knock > 0:
            self.knock -= dt
            self.v[0] *= 0.93
            self.v[2] *= 0.93
        else:
            self.v[0] = math.sin(self.heading) * speed
            self.v[2] = math.cos(self.heading) * speed
        self.v[1] = max(self.v[1] - GRAVITY * dt, -28)
        ground, blocked = move_box(self.p, self.v, self.hw, self.hh, dt)
        if ground and blocked and speed > 0:
            self.v[1] = 8.0
        self.root.position = (self.p[0], self.p[1], self.p[2])
        self.root.rotation_y = math.degrees(self.heading)
        if speed > 0:
            self.walk += dt * 8
        sw = math.sin(self.walk) * 35 if speed > 0 else 0
        for pv, s in self.legs:
            pv.rotation_x = sw * s
        if self.flash > 0:
            self.flash -= dt
            if self.flash <= 0:
                for e, col in self.parts:
                    e.color = C(*col)

    def burn_update(self, dt, daylight):
        exposed = daylight and self.kind == 'zombie' and sky_exposed(self.p[0], self.p[1] + self.hh, self.p[2])
        if exposed:
            if not self.burning:
                self.burning = True
                if not self.fire:
                    for _ in range(5):
                        self.fire.append(Entity(parent=self.root, model='cube', color=C(255, 160, 30), scale=0.22))
                for f in self.fire:
                    f.enabled = True
            self.hp -= 4 * dt
            self.fire_t -= dt
            if self.fire_t <= 0:
                self.fire_t = 0.1
                for f in self.fire:
                    f.position = (random.uniform(-0.3, 0.3), random.uniform(0.1, self.hh), random.uniform(-0.3, 0.3))
                    f.color = C(255, random.randint(80, 210), 20)
                if self.flash <= 0:
                    for e, col in self.parts:
                        e.color = C(*mix(col, (255, 110, 20), 0.45))
        elif self.burning:
            self.burning = False
            for f in self.fire:
                f.enabled = False
            if self.flash <= 0:
                for e, col in self.parts:
                    e.color = C(*col)

    def kill(self):
        if self.kind == 'pig':
            add_item('meat', random.randint(1, 2))
            refresh_ui()
        destroy(self.root)


def sky_exposed(x, y, z):
    xi, zi = math.floor(x), math.floor(z)
    for yy in range(math.floor(y), H):
        if get(xi, yy, zi):
            return False
    return True


def light_level(p):
    if p < 0.55:
        return 1.0
    if p < 0.65:
        return 1.0 - (p - 0.55) / 0.1 * 0.65
    if p < 0.93:
        return 0.35
    return 0.35 + (p - 0.93) / 0.07 * 0.65


def apply_light(b):
    k = (b - 0.35) / 0.65
    sky.color = Color(0.12 + 0.88 * k, 0.14 + 0.86 * k, 0.28 + 0.72 * k, 1)
    window.color = Color(0.05 + 0.5 * k, 0.07 + 0.7 * k, 0.15 + 0.85 * k, 1)
    tint = Color(b, b, min(1, b * 1.12), 1)
    for e in chunks.values():
        e.color = tint


def spawn_mob(kind, min_dist):
    for _ in range(15):
        x, z = random.uniform(2, SZ - 3), random.uniform(2, SZ - 3)
        if math.hypot(x - S.P[0], z - S.P[2]) >= min_dist:
            mobs.append(Mob(kind, x, z))
            return


for _ in range(6):
    spawn_mob('pig', 5)


def damage(n):
    S.hp -= n
    S.hurt_t = 0.3
    if S.hp <= 0:
        S.hp = 20
        S.P[:] = S.spawn
        S.V[:] = [0, 0, 0]
    refresh_ui()


def view_dir():
    yaw, pit = math.radians(S.yaw), math.radians(S.pitch)
    return (math.sin(yaw) * math.cos(pit), -math.sin(pit), math.cos(yaw) * math.cos(pit))


def eye():
    return (S.P[0], S.P[1] + 1.62, S.P[2])


def attack():
    o, d = eye(), view_dir()
    _, _, bt = raycast_block(o, d, 4.0)
    best, best_t = None, 4.0
    for m in mobs:
        cx, cy, cz = m.p[0] - o[0], m.p[1] + m.hh / 2 - o[1], m.p[2] - o[2]
        t = cx * d[0] + cy * d[1] + cz * d[2]
        if t <= 0 or t > min(3.8, bt + 0.6) or t > best_t:
            continue
        px, py, pz = cx - d[0] * t, cy - d[1] * t, cz - d[2] * t
        if math.sqrt(px * px + py * py + pz * pz) < m.hw + 0.35:
            best, best_t = m, t
    if best:
        k = math.hypot(best.p[0] - S.P[0], best.p[2] - S.P[2]) or 1
        best.hit(SWORD_DMG.get(held(), 1), (best.p[0] - S.P[0]) / k, (best.p[2] - S.P[2]) / k)
        S.mine_lock = 0.4
        if best.hp <= 0:
            best.kill()
            mobs.remove(best)
        return True
    return False


def break_block(pos):
    x, y, z = pos
    b = get(x, y, z)
    base_t, pick, need = BINFO[b]
    tier = PICK_TIER.get(held(), 0)
    drop = None
    if not pick or tier >= need:
        name = NAME_OF[b]
        drop = {'grass': 'dirt', 'stone': 'cobble', 'coal_ore': 'coal'}.get(name, name)
        if name == 'leaves':
            drop = 'stick' if random.random() < 0.25 else None
    if b == ID['furnace'] and pos in furnaces:
        for s in furnaces.pop(pos)['s']:
            if s[0]:
                add_item(s[0], s[1])
    set_block(x, y, z, 0)
    if drop:
        add_item(drop)
    refresh_ui()


def right_click():
    hit, prev, _ = S.target
    if hit and inb(*hit):
        b = get(*hit)
        if b == ID['crafting_table']:
            open_gui('table')
            return
        if b == ID['furnace'] and hit in furnaces:
            open_gui('furnace', hit)
            return
    item = held()
    if item is None:
        return
    if item == 'meat':
        if S.hp < 20:
            use_held()
            S.hp = min(20, S.hp + 6)
            refresh_ui()
        return
    if item not in ID or not hit or not prev:
        return
    x, y, z = prev
    if not inb(x, y, z) or get(x, y, z) != 0:
        return
    px, py, pz = S.P
    if x < px + 0.3 and x + 1 > px - 0.3 and y < py + 1.8 and y + 1 > py and z < pz + 0.3 and z + 1 > pz - 0.3:
        return
    set_block(x, y, z, ID[item])
    if item == 'furnace':
        furnaces[(x, y, z)] = {'s': [[None, 0], [None, 0], [None, 0]], 'prog': 0.0, 'burn': 0.0}
    use_held()
    refresh_ui()


def input(key):
    if key == 'escape':
        if S.gui:
            close_gui()
        else:
            S.paused = not S.paused
            mouse.locked = not S.paused
        return
    if S.paused:
        if key == 'left mouse down':
            S.paused = False
            mouse.locked = True
        return
    if S.gui:
        if key == 'e':
            close_gui()
        elif key == 'left mouse down':
            gui_click(False)
        elif key == 'right mouse down':
            gui_click(True)
        return
    if key == 'e':
        open_gui('inv')
    elif key == 'left mouse down':
        attack()
    elif key == 'right mouse down':
        right_click()
    elif len(key) == 1 and key in '123456789':
        S.sel = int(key) - 1
        refresh_ui()
    elif key == 'scroll up':
        S.sel = (S.sel - 1) % 9
        refresh_ui()
    elif key == 'scroll down':
        S.sel = (S.sel + 1) % 9
        refresh_ui()


def update():
    dt = min(time.dt, 0.04)

    for _ in range(2):
        if dirty:
            cx, cz = dirty.pop()
            rebuild(cx, cz)

    if S.hurt_t > 0:
        S.hurt_t -= dt
    hurt.color = Color(1, 0, 0, max(0, S.hurt_t) * 0.8)

    tick_furnaces(dt)

    if S.gui:
        cur_ic.position = (mouse.x, mouse.y, -0.5)
        cur_cnt.position = (mouse.x + 0.016, mouse.y - 0.018, -0.6)
        key = (cursor[0], cursor[1])
        want = cursor[0] is not None
        if cur_ic.enabled != want:
            cur_ic.enabled = want
        if key != cur_last[0]:
            cur_last[0] = key
            if want:
                cur_ic.texture_offset = (ICON[cursor[0]] / NT, 0)
                cur_cnt.text = str(cursor[1]) if cursor[1] > 1 else ''
            else:
                cur_cnt.text = ''
        if S.gui == 'furnace':
            f = furnaces.get(S.fpos)
            if f:
                fbar.scale_x = max(0.0001, 0.058 * f['prog'] / 5)
                for e in S.entries[36:]:
                    e[3].show(e[0])
        return

    if S.paused:
        return

    S.clock += dt
    b = light_level((S.clock / DAY_LEN) % 1)
    if abs(b - S.light) > 0.01:
        S.light = b
        apply_light(b)

    S.yaw += mouse.velocity[0] * SENS
    S.pitch = max(-89, min(89, S.pitch - mouse.velocity[1] * SENS))
    player.rotation_y = S.yaw
    pivot.rotation_x = S.pitch

    yaw = math.radians(S.yaw)
    fx, fz = math.sin(yaw), math.cos(yaw)
    rx, rz = math.cos(yaw), -math.sin(yaw)
    f = held_keys['w'] - held_keys['s']
    r = held_keys['d'] - held_keys['a']
    mx, mz = fx * f + rx * r, fz * f + rz * r
    ln = math.hypot(mx, mz)
    spd = SPRINT if held_keys['left shift'] else WALK
    if ln > 0:
        S.V[0], S.V[2] = mx / ln * spd, mz / ln * spd
    else:
        S.V[0] = S.V[2] = 0
    S.V[1] = max(S.V[1] - GRAVITY * dt, -28)
    if held_keys['space'] and S.ground:
        S.V[1] = JUMP
    S.ground, _ = move_box(S.P, S.V, 0.3, 1.8, dt)
    player.position = (S.P[0], S.P[1], S.P[2])

    hit, prev, t = raycast_block(eye(), view_dir(), 5.5)
    S.target = (hit, prev, t)
    S.mine_lock = max(0, S.mine_lock - dt)
    if hit and inb(*hit):
        highlight.enabled = True
        highlight.position = (hit[0] + 0.5, hit[1] + 0.5, hit[2] + 0.5)
        if held_keys['left mouse'] and S.mine_lock <= 0:
            if S.mine_pos == hit:
                S.mine_t += dt
            else:
                S.mine_pos, S.mine_t = hit, dt
            b = get(*hit)
            base_t, pick, need = BINFO[b]
            tier = PICK_TIER.get(held(), 0)
            need_t = (base_t / SPEEDS[tier] if tier >= need else base_t * 2.5) if pick else base_t
            bar.scale_x = max(0.0001, 0.1 * min(1, S.mine_t / need_t))
            if S.mine_t >= need_t:
                break_block(hit)
                S.mine_pos, S.mine_t = None, 0
                bar.scale_x = 0.0001
        else:
            S.mine_pos, S.mine_t = None, 0
            bar.scale_x = 0.0001
    else:
        highlight.enabled = False
        S.mine_pos, S.mine_t = None, 0
        bar.scale_x = 0.0001

    day = S.light > 0.75
    for m in mobs[:]:
        m.update(dt)
        m.burn_update(dt, day)
        if m.hp <= 0:
            m.kill()
            mobs.remove(m)
    S.spawn_t -= dt
    if S.spawn_t <= 0:
        night = S.light < 0.6
        S.spawn_t = 3 if night else 12
        if night and sum(1 for m in mobs if m.kind == 'zombie') < 8:
            spawn_mob('zombie', 16)
        if sum(1 for m in mobs if m.kind == 'pig') < 6:
            spawn_mob('pig', 8)

    if S.hp < 20:
        S.regen += dt
        if S.regen >= 4:
            S.regen = 0
            S.hp += 1
            refresh_ui()


refresh_ui()
mouse.locked = True
app.run()