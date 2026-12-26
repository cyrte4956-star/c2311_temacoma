import itertools
import math
import os
import time
import urllib.request
from collections import deque

import cv2
import numpy as np

MODEL_URL = ("https://storage.googleapis.com/mediapipe-models/hand_landmarker/"
             "hand_landmarker/float16/1/hand_landmarker.task")
MODEL_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                          "hand_landmarker.task")
WINDOW = "Hand Figure"
DET_W = 640
CAM = 3.6
PHI = (1 + 5 ** 0.5) / 2

HAND_CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 4), (0, 5), (5, 6), (6, 7), (7, 8),
    (5, 9), (9, 10), (10, 11), (11, 12), (9, 13), (13, 14), (14, 15),
    (15, 16), (13, 17), (17, 18), (18, 19), (19, 20), (0, 17),
]
TIPS = (8, 12, 16, 20)
PIPS = (6, 10, 14, 18)


def ensure_model():
    if os.path.exists(MODEL_PATH) and os.path.getsize(MODEL_PATH) > 1_000_000:
        return
    print("Скачиваю модель hand_landmarker.task ...")
    tmp = MODEL_PATH + ".part"
    try:
        urllib.request.urlretrieve(MODEL_URL, tmp)
        os.replace(tmp, MODEL_PATH)
    except Exception as ex:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise SystemExit(
            f"Не удалось скачать модель: {ex}\n"
            f"Скачайте вручную:\n{MODEL_URL}\n"
            f"и положите рядом со скриптом под именем hand_landmarker.task")


class Detector:
    def __init__(self):
        import mediapipe as mp
        from mediapipe.tasks import python as mp_tasks
        from mediapipe.tasks.python import vision
        self.mp = mp
        with open(MODEL_PATH, "rb") as f:
            data = f.read()
        options = vision.HandLandmarkerOptions(
            base_options=mp_tasks.BaseOptions(model_asset_buffer=data),
            running_mode=vision.RunningMode.VIDEO,
            num_hands=2,
            min_hand_detection_confidence=0.6,
            min_hand_presence_confidence=0.5,
            min_tracking_confidence=0.5)
        self.lm = vision.HandLandmarker.create_from_options(options)
        self.last_ts = 0

    def __call__(self, frame):
        h, w = frame.shape[:2]
        small = cv2.resize(frame, (DET_W, max(1, int(DET_W * h / w))))
        rgb = np.ascontiguousarray(cv2.cvtColor(small, cv2.COLOR_BGR2RGB))
        img = self.mp.Image(image_format=self.mp.ImageFormat.SRGB, data=rgb)
        ts = int(time.time() * 1000)
        if ts <= self.last_ts:
            ts = self.last_ts + 1
        self.last_ts = ts
        return self.lm.detect_for_video(img, ts).hand_landmarks

    def close(self):
        self.lm.close()


def rot_x(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def rot_y(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def rot_z(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


class Shape:
    def __init__(self, verts, segs, name="", size=1.0, nodes=None,
                 show_nodes=False, dyn=None):
        verts = np.asarray(verts, float)
        self.dyn = dyn
        if dyn is None:
            r = np.linalg.norm(verts, axis=1).max()
            verts = verts / (r if r > 0 else 1.0)
        self.verts = verts
        self.segs = np.asarray(segs, np.int32).reshape(-1, 2)
        self.name = name
        self.size = size
        self.nodes = None if nodes is None else np.asarray(nodes, np.int32)
        self.show_nodes = show_nodes

    def current(self, t):
        return self.dyn(t) if self.dyn is not None else self.verts


def edges_by_distance(v, d, tol=1e-3):
    D = np.linalg.norm(v[:, None] - v[None], axis=2)
    i, j = np.where(np.triu(np.abs(D - d) < tol * max(1.0, d), 1))
    return np.stack([i, j], 1)


def poly(v, d, name, size=1.0):
    v = np.asarray(v, float)
    return Shape(v, edges_by_distance(v, d), name=name, size=size,
                 nodes=np.arange(len(v)))


def from_paths(paths, name="", size=1.0, nodes=None, show_nodes=False):
    verts, segs, off = [], [], 0
    for p in paths:
        p = np.asarray(p, float)
        n = len(p)
        verts.append(p)
        i = np.arange(off, off + n - 1)
        segs.append(np.stack([i, i + 1], 1))
        off += n
    return Shape(np.concatenate(verts), np.concatenate(segs), name=name,
                 size=size, nodes=nodes, show_nodes=show_nodes)


def circle(r, n=64, plane="xz", y=0.0):
    t = np.linspace(0, 2 * np.pi, n + 1)
    c, s = r * np.cos(t), r * np.sin(t)
    z = np.full_like(t, y)
    if plane == "xz":
        return np.stack([c, z, s], 1)
    if plane == "xy":
        return np.stack([c, s, z], 1)
    return np.stack([z, c, s], 1)


def cylinder():
    n = 24
    top = circle(0.9, n, "xz", 0.75)
    bot = circle(0.9, n, "xz", -0.75)
    verts = np.concatenate([top, bot])
    m = n + 1
    segs = [(i, i + 1) for i in range(n)]
    segs += [(m + i, m + i + 1) for i in range(n)]
    segs += [(i, m + i) for i in range(0, n, 2)]
    return Shape(verts, segs, name="Цилиндр")


def line_seg():
    return Shape([[-1, 0, 0], [1, 0, 0]], [(0, 1)], name="Отрезок",
                 size=1.15, nodes=[0, 1], show_nodes=True)


def rectangle():
    v = [[-0.62, -1, 0], [0.62, -1, 0], [0.62, 1, 0], [-0.62, 1, 0]]
    return Shape(v, [(0, 1), (1, 2), (2, 3), (3, 0)], name="Плоскость",
                 size=1.05, nodes=[0, 1, 2, 3])


def tetrahedron():
    v = [[1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1]]
    return poly(v, 2 * 2 ** 0.5, "Тетраэдр", 1.1)


def cube():
    v = list(itertools.product((-1, 1), repeat=3))
    return poly(v, 2.0, "Куб", 1.1)


def octahedron():
    v = [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]]
    return poly(v, 2 ** 0.5, "Октаэдр", 1.1)


def _icosa_raw():
    v = []
    for s1, s2 in itertools.product((-1, 1), repeat=2):
        v += [(0, s1, s2 * PHI), (s1, s2 * PHI, 0), (s2 * PHI, 0, s1)]
    v = np.array(v, float)
    return v, edges_by_distance(v, 2.0)


def icosahedron():
    v, e = _icosa_raw()
    return Shape(v, e, name="Икосаэдр", size=1.1, nodes=np.arange(12))


def dodecahedron():
    v = list(itertools.product((-1, 1), repeat=3))
    for a, b in itertools.product((-1, 1), repeat=2):
        v += [(0, a / PHI, b * PHI), (a / PHI, b * PHI, 0), (a * PHI, 0, b / PHI)]
    return poly(v, 2 / PHI, "Додекаэдр", 1.1)


def stella_octangula():
    a = np.array([[1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1]], float)
    return poly(np.vstack([a, -a]), 2 * 2 ** 0.5, "Звезда Кеплера", 1.1)


def bipyramid():
    k = np.arange(6) * np.pi / 3
    ring = np.stack([np.cos(k), np.zeros(6), np.sin(k)], 1)
    v = np.vstack([ring, [[0, 1.3, 0], [0, -1.3, 0]]])
    segs = [(i, (i + 1) % 6) for i in range(6)]
    segs += [(6, i) for i in range(6)] + [(7, i) for i in range(6)]
    return Shape(v, segs, name="Бипирамида", size=1.1, nodes=np.arange(8))


def cuboctahedron():
    v = []
    for zero in range(3):
        for a, b in itertools.product((-1, 1), repeat=2):
            p = [a, b]
            p.insert(zero, 0)
            v.append(p)
    return poly(v, 2 ** 0.5, "Кубооктаэдр", 1.1)


def spiky_icosa():
    v, e = _icosa_raw()
    v = v / np.linalg.norm(v, axis=1, keepdims=True)
    es = {tuple(x) for x in e}
    faces = [f for f in itertools.combinations(range(12), 3)
             if (f[0], f[1]) in es and (f[1], f[2]) in es and (f[0], f[2]) in es]
    centers = []
    for f in faces:
        c = v[list(f)].mean(0)
        centers.append(c / np.linalg.norm(c) * 1.8)
    verts = np.vstack([v, centers])
    segs = [tuple(x) for x in e]
    segs += [(12 + k, vi) for k, f in enumerate(faces) for vi in f]
    return Shape(verts, segs, name="Икосаэдр-ёж", size=1.1,
                 nodes=np.arange(12, len(verts)))


def _rot4(v, i, j, a):
    c, s = math.cos(a), math.sin(a)
    vi, vj = v[:, i].copy(), v[:, j].copy()
    v[:, i] = c * vi - s * vj
    v[:, j] = s * vi + c * vj


def tesseract():
    p4 = np.array(list(itertools.product((-1, 1), repeat=4)), float)
    segs = edges_by_distance(p4, 2.0)

    def raw(t):
        v = p4.copy()
        _rot4(v, 0, 3, t * 0.55)
        _rot4(v, 1, 3, t * 0.37)
        _rot4(v, 2, 3, t * 0.23)
        k = 1.0 / (3.4 - v[:, 3])
        return v[:, :3] * k[:, None]

    mx = max(np.linalg.norm(raw(t), axis=1).max() for t in np.linspace(0, 60, 90))

    def dyn(t):
        return raw(t) / mx

    return Shape(dyn(0), segs, name="Тессеракт", size=1.15,
                 nodes=np.arange(16), dyn=dyn)


def lissajous():
    t = np.linspace(0, 2 * np.pi, 360)
    p = np.stack([np.sin(3 * t + np.pi / 2), np.sin(2 * t), np.sin(5 * t + 0.4)], 1)
    return from_paths([p], name="Кривая Лиссажу", size=1.1)


def mobius():
    def f(u, v):
        w = 1 + 0.5 * v * np.cos(u / 2)
        return np.stack([w * np.cos(u), w * np.sin(u), 0.5 * v * np.sin(u / 2)], -1)
    paths = []
    for v in np.linspace(-1, 1, 5):
        u = np.linspace(0, 2 * np.pi, 110)
        paths.append(f(u, np.full_like(u, v)))
    for u0 in np.linspace(0, 2 * np.pi, 44, endpoint=False):
        v = np.linspace(-1, 1, 6)
        paths.append(f(np.full_like(v, u0), v))
    return from_paths(paths, name="Лист Мёбиуса", size=1.1)


def braid_knot():
    n, strands = 240, 3
    t = np.linspace(0, 2 * np.pi, n + 1)
    R, r = 1.0, 0.42
    P = np.stack([(R + r * np.cos(3 * t)) * np.cos(2 * t),
                  (R + r * np.cos(3 * t)) * np.sin(2 * t),
                  r * np.sin(3 * t)], 1)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    C = np.stack([R * np.cos(2 * t), R * np.sin(2 * t), 0 * t], 1)
    N = P - C
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    B = np.cross(T, N)
    B /= np.linalg.norm(B, axis=1, keepdims=True)
    paths = []
    for k in range(strands):
        phi = 2 * np.pi * k / strands + 6 * t
        paths.append(P + 0.12 * (np.cos(phi)[:, None] * N + np.sin(phi)[:, None] * B))
    return from_paths(paths, name="Плетёный узел", size=1.1)


def torus():
    R, r = 1.0, 0.42

    def f(u, v):
        return np.stack([(R + r * np.cos(v)) * np.cos(u), r * np.sin(v),
                         (R + r * np.cos(v)) * np.sin(u)], -1)
    paths = []
    for u0 in np.linspace(0, 2 * np.pi, 24, endpoint=False):
        v = np.linspace(0, 2 * np.pi, 21)
        paths.append(f(np.full_like(v, u0), v))
    for v0 in np.linspace(0, 2 * np.pi, 10, endpoint=False):
        u = np.linspace(0, 2 * np.pi, 61)
        paths.append(f(u, np.full_like(u, v0)))
    return from_paths(paths, name="Тор", size=1.1)


def klein():
    def f(u, v):
        r = 2.0 + np.cos(u / 2) * np.sin(v) - np.sin(u / 2) * np.sin(2 * v)
        return np.stack([r * np.cos(u), r * np.sin(u),
                         np.sin(u / 2) * np.sin(v) + np.cos(u / 2) * np.sin(2 * v)], -1)
    paths = []
    for u0 in np.linspace(0, 2 * np.pi, 16, endpoint=False):
        v = np.linspace(0, 2 * np.pi, 41)
        paths.append(f(np.full_like(v, u0), v))
    for v0 in np.linspace(0, 2 * np.pi, 9, endpoint=False):
        u = np.linspace(0, 2 * np.pi, 48)
        paths.append(f(u, np.full_like(u, v0)))
    return from_paths(paths, name="Бутылка Клейна", size=1.15)


def saturn():
    paths = []
    r = 0.5
    for lat in np.linspace(-np.pi / 2, np.pi / 2, 9)[1:-1]:
        paths.append(circle(r * math.cos(lat), 40, "xz", r * math.sin(lat)))
    for lon in np.linspace(0, 2 * np.pi, 10, endpoint=False):
        la = np.linspace(-np.pi / 2, np.pi / 2, 30)
        paths.append(np.stack([r * np.cos(la) * np.cos(lon), r * np.sin(la),
                               r * np.cos(la) * np.sin(lon)], 1))
    for rr in (0.75, 0.85, 1.0, 1.08):
        paths.append(circle(rr, 72, "xz"))
    tilt = rot_x(0.45) @ rot_z(0.3)
    paths = [p @ tilt.T for p in paths]
    return from_paths(paths, name="Сатурн", size=1.15)


def galaxy():
    rng = np.random.default_rng(7)
    paths = []
    for a in range(4):
        t = np.linspace(0, 1, 100)
        ang = a * np.pi / 2 + t * 4.2
        rad = 0.08 + 0.95 * t ** 0.9
        paths.append(np.stack([rad * np.cos(ang), 0.12 * np.sin(t * 9 + a),
                               rad * np.sin(ang)], 1))
    paths.append(circle(0.1, 24, "xz"))
    shape = from_paths(paths, name="Галактика", size=1.15)
    shape.nodes = rng.choice(len(shape.verts), 110, replace=False)
    shape.show_nodes = True
    return shape


def atom():
    paths = []
    t = np.linspace(0, 2 * np.pi, 72)
    base = np.stack([np.cos(t), 0.38 * np.sin(t), 0 * t], 1)
    electrons, off = [], 0
    for k in range(3):
        m = rot_y(k * np.pi / 3) @ rot_x(0.9)
        paths.append(base @ m.T)
        electrons.append(off + 14 + 20 * k)
        off += len(t)
    r = 0.16
    for lat in np.linspace(-np.pi / 2, np.pi / 2, 5)[1:-1]:
        paths.append(circle(r * math.cos(lat), 18, "xz", r * math.sin(lat)))
    for lon in np.linspace(0, np.pi, 4, endpoint=False):
        la = np.linspace(-np.pi / 2, np.pi / 2, 14)
        paths.append(np.stack([r * np.cos(la) * np.cos(lon), r * np.sin(la),
                               r * np.cos(la) * np.sin(lon)], 1))
    return from_paths(paths, name="Атом", size=1.1, nodes=electrons,
                      show_nodes=True)


def dna():
    n = 90
    t = np.linspace(0, 3 * 2 * np.pi, n)
    y = np.linspace(-1, 1, n)
    h1 = np.stack([0.5 * np.cos(t), y, 0.5 * np.sin(t)], 1)
    h2 = np.stack([0.5 * np.cos(t + np.pi), y, 0.5 * np.sin(t + np.pi)], 1)
    verts = np.vstack([h1, h2])
    segs = [(i, i + 1) for i in range(n - 1)]
    segs += [(n + i, n + i + 1) for i in range(n - 1)]
    rungs = list(range(2, n - 1, 5))
    segs += [(i, n + i) for i in rungs]
    nodes = rungs + [n + i for i in rungs]
    return Shape(verts, segs, name="ДНК", size=1.15, nodes=nodes,
                 show_nodes=True)


def gyroscope():
    base = [circle(r, 72, "xy") for r in (1.0, 0.8, 0.6)]
    n = len(base[0])
    segs = []
    for k in range(3):
        segs += [(k * n + i, k * n + i + 1) for i in range(n - 1)]

    def dyn(t):
        m = [rot_y(0.8 * t) @ rot_z(0.4),
             rot_x(1.1 * t + 1.0),
             rot_z(1.5 * t) @ rot_x(0.9 * t + 2.0)]
        return np.vstack([b @ mm.T for b, mm in zip(base, m)])

    return Shape(dyn(0), segs, name="Гироскоп", size=1.15, dyn=dyn)


def heart():
    t = np.linspace(0, 2 * np.pi, 65)
    hx = 16 * np.sin(t) ** 3 / 17.0
    hy = (13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)) / 17.0
    zs = np.linspace(-0.55, 0.55, 11)
    slices = []
    for z in zs:
        s = max(0.0, 1 - (z / 0.6) ** 2) ** 0.5
        slices.append(np.stack([hx * s, hy * s, np.full_like(t, z)], 1))
    paths = list(slices)
    for k in range(0, 64, 8):
        paths.append(np.array([s[k] for s in slices]))
    return from_paths(paths, name="Сердце 3D", size=1.15)


SETS = [
    dict(name="Классика",
         palette=[(225, 235, 255), (90, 255, 210), (90, 255, 140),
                  (255, 230, 70), (255, 150, 60), (255, 80, 200)],
         shapes=[cylinder, line_seg, rectangle, tetrahedron, cube, dodecahedron]),
    dict(name="Кристаллы",
         palette=[(210, 230, 255), (110, 210, 255), (120, 160, 255),
                  (160, 120, 255), (215, 100, 255), (255, 110, 190)],
         shapes=[stella_octangula, bipyramid, octahedron, icosahedron,
                 cuboctahedron, spiky_icosa]),
    dict(name="Математика",
         palette=[(255, 245, 215), (255, 210, 90), (255, 160, 60),
                  (255, 110, 90), (255, 80, 150), (190, 90, 255)],
         shapes=[tesseract, lissajous, mobius, braid_knot, torus, klein]),
    dict(name="Космос",
         palette=[(255, 255, 255), (90, 225, 255), (110, 255, 190),
                  (255, 235, 100), (255, 150, 255), (255, 100, 130)],
         shapes=[saturn, galaxy, atom, dna, gyroscope, heart]),
]

GLOW_LEVELS = [0.0, 0.7, 1.2, 1.9]
DIM_LEVELS = [1.0, 0.75, 0.55, 0.35]

def analyze(lm, W, H):
    pts = np.array([[p.x * W, p.y * H] for p in lm], float)
    wrist = pts[0]
    size = max(float(np.linalg.norm(pts[9] - wrist)), 20.0)
    ext = []
    for t, p in zip(TIPS, PIPS):
        if np.linalg.norm(pts[t] - wrist) > np.linalg.norm(pts[p] - wrist) * 1.10:
            ext.append(t)
    if np.linalg.norm(pts[4] - pts[5]) > 0.5 * size:
        ext.append(4)
    palm = pts[[0, 5, 9, 13, 17]].mean(0)
    return dict(
        pts=pts, size=size, count=len(ext), ext=ext, wrist=wrist, palm=palm,
        top=float(pts[:, 1].min()),
        pinch=float(np.linalg.norm(pts[4] - pts[8])),
        roll=math.atan2(pts[9][0] - wrist[0], -(pts[9][1] - wrist[1])))


def pick_hands(hands):
    if not hands:
        return None, None
    if len(hands) == 1:
        return hands[0], None
    hs = sorted(hands, key=lambda h: h["wrist"][0])
    return hs[-1], hs[0]


def project(verts, ax, ay, az, cx, cy, R):
    M = rot_z(az) @ rot_y(ay) @ rot_x(ax)
    v = verts @ M.T
    depth = v[:, 2] + CAM
    k = (CAM / depth) * R
    p = np.empty((len(v), 2))
    p[:, 0] = cx + v[:, 0] * k
    p[:, 1] = cy - v[:, 1] * k
    return p, depth


def draw_segs(layer, p2d, segs, color, thick, aa=True):
    if len(segs) == 0:
        return
    pts = np.rint(np.clip(p2d[segs], -20000, 20000) * 16).astype(np.int32)
    cv2.polylines(layer, pts, False, color, thick,
                  cv2.LINE_AA if aa else cv2.LINE_8, 4)


def sc(color, k):
    return tuple(int(max(0, min(255, c * k))) for c in color)


def ease_out_back(t):
    t = max(0.0, min(1.0, t))
    c1 = 1.70158
    c3 = c1 + 1
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2


class Sparks:
    N = 600

    def __init__(self):
        n = self.N
        self.pos = np.zeros((n, 2))
        self.vel = np.zeros((n, 2))
        self.life = np.zeros(n)
        self.maxl = np.ones(n)
        self.i = 0

    def emit(self, p2d, segs, n, R):
        if n <= 0 or len(segs) == 0:
            return
        si = np.random.randint(0, len(segs), n)
        t = np.random.rand(n, 1)
        a, b = p2d[segs[si, 0]], p2d[segs[si, 1]]
        idx = (self.i + np.arange(n)) % self.N
        self.i = (self.i + n) % self.N
        self.pos[idx] = a + (b - a) * t
        self.vel[idx] = np.random.randn(n, 2) * 0.18 * R + np.array([0, -0.35 * R])
        self.maxl[idx] = np.random.uniform(0.5, 1.2, n)
        self.life[idx] = self.maxl[idx]

    def step(self, dt):
        self.pos += self.vel * dt
        self.life -= dt

    def draw(self, layer, color):
        ids = np.nonzero(self.life > 0)[0]
        if len(ids) == 0:
            return False
        h, w = layer.shape[:2]
        x = self.pos[ids, 0].astype(int)
        y = self.pos[ids, 1].astype(int)
        ok = (x >= 0) & (x < w - 1) & (y >= 0) & (y < h - 1)
        ids, x, y = ids[ok], x[ok], y[ok]
        if len(ids) == 0:
            return False
        inten = np.clip(self.life[ids] / self.maxl[ids], 0, 1)[:, None]
        col = ((np.array(color, float)[None] * 0.5 + 127) * inten).astype(np.uint8)
        for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
            layer[y + dy, x + dx] = np.maximum(layer[y + dy, x + dx], col)
        return True


class App:
    def __init__(self):
        self.set_idx = 0
        self.count = 4
        self.count_hist = deque(maxlen=4)
        self.shapes = {}
        self.cx = self.cy = 0.0
        self.R = 100.0
        self.ax, self.ay, self.az = 0.4, 0.3, 0.0
        self.evx = self.evy = 0.0
        self.scale = 1.0
        self.vis = 0.0
        self.appear = 1.0
        self.hist = deque(maxlen=40)
        self.sparks = Sparks()
        self.prev_palm = None
        self.fist_t = 0.0
        self.fist_fired = False
        self.glow_idx = 1
        self.dim_idx = 1
        self.layer = None
        self.t0 = time.time()
        self.opts = dict(trails=True, sparks=False, nodes=False, skeleton=True,
                         rainbow=False, pulse=False, auto=True, demo=False)

    def shape(self):
        key = (self.set_idx, self.count)
        if key not in self.shapes:
            self.shapes[key] = SETS[self.set_idx]["shapes"][self.count]()
        return self.shapes[key]

    def base_color(self, now):
        if self.opts["rainbow"]:
            hue = int((now * 50 + self.count * 30) % 180)
            bgr = cv2.cvtColor(np.uint8([[[hue, 200, 255]]]), cv2.COLOR_HSV2BGR)[0, 0]
            return (int(bgr[0]), int(bgr[1]), int(bgr[2]))
        r, g, b = SETS[self.set_idx]["palette"][self.count]
        return (b, g, r)

    def change_set(self, idx, now):
        self.set_idx = idx % len(SETS)
        self.appear = 0.0

    def set_count(self, c):
        if c != self.count:
            self.count = c
            self.appear = 0.0

    def toggle(self, name):
        self.opts[name] = not self.opts[name]

    def reset(self):
        self.scale = 1.0
        self.ax, self.ay, self.az = 0.4, 0.3, 0.0
        self.evx = self.evy = 0.0

    def update(self, lead, second, W, H, dt, now):
        o = self.opts
        demo = o["demo"] and lead is None
        present = lead is not None or demo

        if lead is not None:
            if self.vis < 0.05:
                self.count = lead["count"]
                self.appear = 0.0
                self.count_hist.clear()
            self.count_hist.append(lead["count"])
            if (len(self.count_hist) == self.count_hist.maxlen
                    and len(set(self.count_hist)) == 1):
                self.set_count(self.count_hist[-1])
            tx = lead["palm"][0]
            ty = lead["top"] - lead["size"] * 1.25
            tr = lead["size"] * 0.95
        elif demo:
            if self.vis < 0.05:
                self.appear = 0.0
            self.set_count(int((now - self.t0) / 3.5) % 6)
            tx, ty, tr = W / 2, H * 0.42, min(W, H) * 0.2
        else:
            self.count_hist.clear()

        if present:
            ty = max(ty, 0.08 * H)
            if self.vis < 0.05:
                self.cx, self.cy, self.R = tx, ty, tr
            a = 1 - math.exp(-dt * 14)
            self.cx += (tx - self.cx) * a
            self.cy += (ty - self.cy) * a
            self.R += (tr - self.R) * (1 - math.exp(-dt * 8))

        tvx = tvy = 0.0
        target_az = 0.0
        if lead is not None:
            if self.prev_palm is not None:
                v = (lead["palm"] - self.prev_palm) / max(dt, 1e-3) / lead["size"]
                tvy = max(-9.0, min(9.0, v[0] * 0.9))
                tvx = max(-9.0, min(9.0, v[1] * 0.9))
            self.prev_palm = lead["palm"].copy()
            target_az = lead["roll"] * 0.8
        else:
            self.prev_palm = None
        k = 1 - math.exp(-dt * 7)
        self.evx += (tvx - self.evx) * k
        self.evy += (tvy - self.evy) * k

        base_y, base_x = (0.85, 0.4) if o["auto"] else (0.0, 0.0)
        self.ay += (base_y + self.evy) * dt
        self.ax += (base_x + self.evx) * dt
        self.az += (target_az - self.az) * (1 - math.exp(-dt * 9))

        if second is not None:
            if second["count"] == 0:
                self.fist_t += dt
                if self.fist_t > 0.8 and not self.fist_fired:
                    self.change_set(self.set_idx + 1, now)
                    self.fist_fired = True
            else:
                self.fist_t = 0.0
                self.fist_fired = False
                r = second["pinch"] / max(second["size"], 1.0)
                target = 0.3 + (r - 0.12) / (1.15 - 0.12) * 2.7
                target = max(0.3, min(3.0, target))
                self.scale += (target - self.scale) * (1 - math.exp(-dt * 10))
        else:
            self.fist_t = 0.0
            self.fist_fired = False

        target_vis = 1.0 if present else 0.0
        self.vis += (target_vis - self.vis) * (1 - math.exp(-dt * (10 if present else 6)))
        self.appear = min(1.0, self.appear + dt / 0.45)

        pulse = 1 + 0.06 * math.sin(now * 3.2) if o["pulse"] else 1.0
        self.Rtot = self.R * self.scale * ease_out_back(self.appear) * pulse
        self.hist.append((self.cx, self.cy, self.Rtot, self.ax, self.ay, self.az))
        self.sparks.step(dt)

    def draw_skeleton(self, frame, hand, strong):
        ov = frame.copy()
        pts = np.rint(hand["pts"]).astype(np.int32)
        for a, b in HAND_CONNECTIONS:
            cv2.line(ov, tuple(pts[a]), tuple(pts[b]), (255, 255, 255), 1, cv2.LINE_AA)
        for p in pts:
            cv2.circle(ov, tuple(p), 2, (255, 255, 255), -1, cv2.LINE_AA)
        a = 0.55 if strong else 0.38
        cv2.addWeighted(ov, a, frame, 1 - a, 0, frame)

    def render(self, frame, lead, second, now, dt):
        H, W = frame.shape[:2]
        o = self.opts
        if self.layer is None or self.layer.shape != frame.shape:
            self.layer = np.zeros_like(frame)
        layer = self.layer
        layer.fill(0)
        drawn = False

        if self.dim_idx > 0:
            frame = cv2.convertScaleAbs(frame, alpha=DIM_LEVELS[self.dim_idx])

        if o["skeleton"]:
            if second is not None:
                self.draw_skeleton(frame, second, False)
            if lead is not None:
                self.draw_skeleton(frame, lead, True)

        color = self.base_color(now)
        shape = self.shape()
        thick = 1 if W < 900 else 2

        if self.vis > 0.02 and self.hist:
            bright = self.vis * (1 + 0.8 * max(0.0, 1 - self.appear * 3))
            verts = shape.current(now - self.t0)
            cur = self.hist[-1]
            n_echo = 0
            if o["trails"]:
                n_echo = 8 if len(shape.segs) < 450 else 5
            for k in range(n_echo, 0, -1):
                idx = -1 - k * 2
                if len(self.hist) < -idx:
                    continue
                st = self.hist[idx]
                p2d, _ = project(verts, st[3], st[4], st[5], st[0], st[1],
                                 st[2] * shape.size)
                fade = (1 - k / (n_echo + 1)) ** 1.5 * 0.5
                draw_segs(layer, p2d, shape.segs, sc(color, fade * bright), 1)
                drawn = True

            p2d, depth = project(verts, cur[3], cur[4], cur[5], cur[0], cur[1],
                                 cur[2] * shape.size)
            sd = depth[shape.segs].mean(1)
            t = (sd - sd.min()) / (sd.max() - sd.min() + 1e-6)
            bucket = np.minimum((t * 3).astype(int), 2)
            for b, lvl in enumerate((1.0, 0.72, 0.5)):
                draw_segs(layer, p2d, shape.segs[bucket == b],
                          sc(color, lvl * bright), thick)
            drawn = True

            if o["nodes"] or shape.show_nodes:
                nodes = shape.nodes
                if nodes is None:
                    step = max(1, len(verts) // 60)
                    nodes = np.arange(0, len(verts), step)
                rad = max(2, int(cur[2] * 0.035))
                for i in nodes:
                    cv2.circle(layer, (int(p2d[i, 0]), int(p2d[i, 1])), rad,
                               sc(color, bright), -1, cv2.LINE_AA)

            if o["sparks"]:
                self.sparks.emit(p2d, shape.segs, max(1, int(260 * dt)), cur[2])
            if lead is not None:
                for t_i in lead["ext"]:
                    p = lead["pts"][t_i]
                    cv2.circle(layer, (int(p[0]), int(p[1])), 4,
                               sc(color, 1.0), -1, cv2.LINE_AA)
                    drawn = True

        if o["sparks"] and self.sparks.draw(layer, color):
            drawn = True

        if second is not None and second["count"] > 0:
            a = second["pts"][4].astype(int)
            b = second["pts"][8].astype(int)
            mid = ((a + b) // 2)
            cv2.line(layer, tuple(a), tuple(b), sc(color, 0.8), 1, cv2.LINE_AA)
            cv2.circle(layer, tuple(mid), max(3, int(np.linalg.norm(a - b) / 2)),
                       sc(color, 0.5), 1, cv2.LINE_AA)
            drawn = True

        lv = GLOW_LEVELS[self.glow_idx]
        if drawn:
            frame = cv2.add(frame, layer)
            if lv > 0:
                sw, sh = max(2, W // 4), max(2, H // 4)
                small = cv2.resize(layer, (sw, sh), interpolation=cv2.INTER_AREA)
                g1 = cv2.GaussianBlur(small, (0, 0), 2.5)
                g2 = cv2.GaussianBlur(small, (0, 0), 7.0)
                g = cv2.addWeighted(g1, 1.4 * lv, g2, 1.8 * lv, 0)
                frame = cv2.add(frame, cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR))

        return frame

def main():
    ensure_model()
    det = Detector()
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    if not cap.isOpened():
        det.close()
        raise SystemExit("Не удалось открыть камеру")

    app = App()
    cv2.namedWindow(WINDOW, cv2.WINDOW_NORMAL)
    t_prev = time.time()

    while True:
        ok, frame = cap.read()
        if not ok:
            break
        frame = cv2.flip(frame, 1)
        H, W = frame.shape[:2]
        now = time.time()
        dt = max(1 / 120, min(0.1, now - t_prev))
        t_prev = now

        hands = [analyze(lm, W, H) for lm in det(frame)]
        lead, second = pick_hands(hands)
        app.update(lead, second, W, H, dt, now)
        frame = app.render(frame, lead, second, now, dt)

        cv2.imshow(WINDOW, frame)
        k = cv2.waitKey(1) & 0xFF
        if k in (27, ord('q'), ord('Q')):
            break
        ch = chr(k).lower() if 32 <= k < 127 else ""
        if ch == 'n':
            app.change_set(app.set_idx + 1, now)
        elif ch == 'm':
            app.change_set(app.set_idx - 1, now)
        elif ch and ch in "1234":
            app.change_set(int(ch) - 1, now)
        elif ch == 't':
            app.toggle("trails")
        elif ch == 'f':
            app.toggle("sparks")
        elif ch == 'v':
            app.toggle("nodes")
        elif ch == 'k':
            app.toggle("skeleton")
        elif ch == 'h':
            app.toggle("rainbow")
        elif ch == 'u':
            app.toggle("pulse")
        elif ch == 'a':
            app.toggle("auto")
        elif ch == 'd':
            app.toggle("demo")
        elif ch == 'g':
            app.glow_idx = (app.glow_idx + 1) % len(GLOW_LEVELS)
        elif ch == 'b':
            app.dim_idx = (app  .dim_idx + 1) % len(DIM_LEVELS)
        elif ch == 'r':
            app.reset()
        elif ch == 'p':
            cv2.imwrite(f"hologram_{int(time.time())}.png", frame)
        if cv2.getWindowProperty(WINDOW, cv2.WND_PROP_VISIBLE) < 1:
            break

    cap.release()
    det.close()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
