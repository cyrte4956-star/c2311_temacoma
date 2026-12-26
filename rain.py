import math
import os
import sys
import threading
import time
import urllib.request

import cv2
import mediapipe as mp
import numpy as np
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision

CAM_INDEX = int(sys.argv[1]) if len(sys.argv) > 1 else 0
RENDER_H = 720
FULLSCREEN = True
TARGET_FPS = 60
N_DROPS = 320
LIFT_GAIN = 1.0
HAND_REPEL = 1.0
LIGHTNING = False
GRAIN = 1.0
FOG = 1.0


def screen_size():
    try:
        import ctypes
        u = ctypes.windll.user32
        try:
            u.SetProcessDPIAware()
        except Exception:
            pass
        return int(u.GetSystemMetrics(0)), int(u.GetSystemMetrics(1))
    except Exception:
        pass
    try:
        import tkinter
        r = tkinter.Tk()
        r.withdraw()
        size = (r.winfo_screenwidth(), r.winfo_screenheight())
        r.destroy()
        return size
    except Exception:
        return 1920, 1080


SCREEN_W, SCREEN_H = screen_size()
ASPECT = min(max(SCREEN_W / SCREEN_H, 1.2), 2.4) if FULLSCREEN else 16.0 / 9.0
H = RENDER_H
W = int(round(H * ASPECT / 4.0)) * 4
TRACK_W = 384
TRACK_H = int(round(TRACK_W * H / W))

SC = H / 720.0
WIND = -0.10
QS = 4
rng = np.random.default_rng(7)


class Camera(threading.Thread):
    def __init__(self, index):
        super().__init__(daemon=True)
        self.cap = cv2.VideoCapture(index)
        self.cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, W)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, H)
        self.cap.set(cv2.CAP_PROP_FPS, 60)
        self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        self.frame = None
        self.id = 0
        self.running = True

    def run(self):
        while self.running:
            ok, f = self.cap.read()
            if not ok:
                time.sleep(0.01)
                continue
            f = cv2.flip(f, 1)
            h, w = f.shape[:2]
            if abs(w / h - W / H) > 0.01:
                nw = int(h * W / H)
                if nw <= w:
                    x0 = (w - nw) // 2
                    f = f[:, x0:x0 + nw]
                else:
                    nh = int(w * H / W)
                    y0 = (h - nh) // 2
                    f = f[y0:y0 + nh]
            if f.shape[1] != W or f.shape[0] != H:
                f = cv2.resize(f, (W, H), interpolation=cv2.INTER_AREA)
            self.frame = f
            self.id += 1

    def stop(self):
        self.running = False
        time.sleep(0.05)
        self.cap.release()


MODEL_URL = ("https://storage.googleapis.com/mediapipe-models/"
             "hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task")
MODEL_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                          "hand_landmarker.task")


def ensure_model():
    if os.path.exists(MODEL_PATH) and os.path.getsize(MODEL_PATH) > 1000000:
        return
    print("Скачиваю модель рук (один раз)...")
    try:
        urllib.request.urlretrieve(MODEL_URL, MODEL_PATH)
    except Exception as e:
        if os.path.exists(MODEL_PATH):
            os.remove(MODEL_PATH)
        sys.exit("Не удалось скачать модель: %s\nСкачай вручную:\n%s\n"
                 "и положи рядом со скриптом как hand_landmarker.task" % (e, MODEL_URL))


class HandTracker(threading.Thread):
    def __init__(self, cam):
        super().__init__(daemon=True)
        self.cam = cam
        ensure_model()
        options = vision.HandLandmarkerOptions(
            base_options=mp_python.BaseOptions(model_asset_path=MODEL_PATH),
            running_mode=vision.RunningMode.VIDEO,
            num_hands=2,
            min_hand_detection_confidence=0.5,
            min_hand_presence_confidence=0.5,
            min_tracking_confidence=0.5,
        )
        self.landmarker = vision.HandLandmarker.create_from_options(options)
        self.centers = []
        self.stamp = 0.0
        self.running = True

    def run(self):
        last_id = -1
        t0 = time.perf_counter()
        last_ts = -1
        while self.running:
            frame = self.cam.frame
            if frame is None or self.cam.id == last_id:
                time.sleep(0.002)
                continue
            last_id = self.cam.id
            small = cv2.resize(frame, (TRACK_W, TRACK_H),
                               interpolation=cv2.INTER_AREA)
            rgb = np.ascontiguousarray(cv2.cvtColor(small, cv2.COLOR_BGR2RGB))
            image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
            ts = int((time.perf_counter() - t0) * 1000)
            if ts <= last_ts:
                ts = last_ts + 1
            last_ts = ts
            try:
                res = self.landmarker.detect_for_video(image, ts)
            except Exception:
                continue
            c = []
            for hand in res.hand_landmarks:
                pts = [hand[i] for i in (0, 5, 9, 13, 17)]
                c.append((sum(p.x for p in pts) / 5,
                          sum(p.y for p in pts) / 5))
            self.centers = c
            self.stamp = time.perf_counter()

    def stop(self):
        self.running = False
        time.sleep(0.05)
        self.landmarker.close()


def smoothstep(a, b, v):
    t = np.clip((v - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def make_template(R, fx, fy):
    c = int(math.ceil(R)) + 2
    s = 2 * c + 1
    jj, ii = np.mgrid[0:s, 0:s].astype(np.float32)
    u = ii - c - fx
    v = jj - c - fy
    d = np.sqrt(u * u + v * v)
    rho = d / R
    a = np.clip(R - d + 0.5, 0.0, 1.0)

    m = 1.4 + 2.6 * rho ** 2
    k = -(1.0 + m) * a
    tm = np.stack([k * u, k * v], axis=-1).astype(np.float32)

    h1 = np.exp(-(((u + 0.40 * R) / (0.20 * R + 0.6)) ** 2 +
                  ((v + 0.45 * R) / (0.12 * R + 0.5)) ** 2) / 2.0)
    h2 = 0.28 * np.exp(-((rho - 0.80) / 0.09) ** 2) * \
        np.clip((u + v) / (1.2 * R), 0.0, 1.0)
    h3 = 0.30 * np.exp(-((u / (0.30 * R + 0.5)) ** 2 +
                         ((v - 0.35 * R) / (0.20 * R + 0.5)) ** 2) / 2.0) * \
        (rho < 0.85)
    fr = 0.10 * np.clip(rho, 0.0, 1.0) ** 6
    pos = (np.clip(h1 + h2 + h3 + fr, 0.0, 1.0) * a * 255.0).astype(np.uint8)

    dark = smoothstep(0.45, 0.98, rho) * \
        (0.55 + 0.45 * np.clip(-v / R, -1.0, 1.0)) * 0.42 * a
    neg = (dark * 255.0).astype(np.uint8)
    return tm, pos, neg, c


RADII = np.array([1.7, 2.3, 3.0, 3.8, 4.7, 5.8, 7.0]) * SC
TPL = [[[make_template(R, qx / QS, qy / QS) for qy in range(QS)]
        for qx in range(QS)] for R in RADII]
CMAX = int(math.ceil(RADII[-1])) + 2


def make_sheet(density, klen, gain):
    n = int(W * H * density)
    img = np.zeros((H, W), np.float32)
    img[rng.integers(0, H, n), rng.integers(0, W, n)] = rng.uniform(0.4, 1.0, n)
    img3 = np.tile(img, (3, 1))
    kh = int(klen * SC)
    kw = 2 * int(abs(WIND) * kh) + 3
    ax = kw // 2
    ker = np.zeros((kh, kw), np.float32)
    for dy in range(kh):
        ker[dy, int(round(ax + WIND * dy))] = 1.0 - dy / kh
    out = cv2.filter2D(img3, -1, ker, anchor=(ax, 0),
                       borderType=cv2.BORDER_REFLECT)[H:2 * H]
    out = cv2.GaussianBlur(out, (0, 0), 0.6)
    t = np.clip(out * 255.0 * gain, 0, 255)
    t3 = np.stack([t * 1.0, t * 0.96, t * 0.92], axis=-1).astype(np.uint8)
    return np.ascontiguousarray(np.vstack([t3, t3]))


z = rng.uniform(0.2, 1.0, N_DROPS)
x = rng.uniform(0, W, N_DROPS)
y = rng.uniform(0, H, N_DROPS)
vy = (700 + 1900 * z) * SC * rng.uniform(0.9, 1.1, N_DROPS)
length = (25 + 135 * z ** 1.5) * SC
phase1 = rng.uniform(0, 6.283, N_DROPS)
phase2 = rng.uniform(0, 6.283, N_DROPS)
size_idx = np.clip(np.round(((z * 0.75 + rng.random(N_DROPS) * 0.25) - 0.2) / 0.8
                            * (len(RADII) - 1)), 0, len(RADII) - 1).astype(np.int32)
parallax = 0.55 + 0.9 * z
MARGIN = 40.0 * SC

grp_far = np.nonzero(z < 0.5)[0]
grp_mid = np.nonzero((z >= 0.5) & (z < 0.8))[0]
grp_near = np.nonzero(z >= 0.8)[0]

gy_, gx_ = np.mgrid[0:H, 0:W]
GRID = np.dstack([gx_, gy_]).astype(np.float32)
mapxy = GRID.copy()
P = np.zeros((H, W), np.uint8)
N = np.zeros((H, W), np.uint8)
layer_fm = np.zeros((H, W, 3), np.uint8)
layer_near = np.zeros((H, W, 3), np.uint8)
_tint = np.array((34, 20, 8), np.float32)[None, None, :] * \
    np.linspace(1.6, 0.8, H, dtype=np.float32)[:, None, None]
TINT = np.ascontiguousarray(
    np.broadcast_to(np.clip(_tint, 0, 255).astype(np.uint8), (H, W, 3)))
del _tint

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r2 = ((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2
VIG = np.clip(1.0 - 0.38 * r2, 0.25, 1.0)
VIG3 = np.ascontiguousarray(np.dstack([VIG] * 3) * 255).astype(np.uint8)
del yy, xx, r2, gy_, gx_

SHEET_A = make_sheet(0.0011, 34, 0.55)
SHEET_B = make_sheet(0.00045, 78, 0.75)


def make_fog():
    def layer(gh, gw, sigma):
        n = rng.random((gh, gw)).astype(np.float32)
        n3 = cv2.GaussianBlur(np.tile(n, (3, 3)), (0, 0), sigma)
        n3 = cv2.resize(n3, (3 * W, 3 * H), interpolation=cv2.INTER_CUBIC)
        n = np.ascontiguousarray(n3[H:2 * H, W:2 * W])
        return (n - n.min()) / (n.max() - n.min() + 1e-6)

    fog = 0.65 * layer(max(H // 24, 4), max(W // 24, 4), 2.0) + \
        0.35 * layer(max(H // 10, 4), max(W // 10, 4), 1.5)
    fog = (fog - fog.min()) / (fog.max() - fog.min() + 1e-6)
    fog = np.clip(fog ** 1.6 * 190.0, 0, 255)
    f3 = np.stack([fog, fog * 0.97, fog * 0.92], axis=-1).astype(np.uint8)
    return np.ascontiguousarray(np.vstack([f3, f3]))


FOG_TEX = make_fog()

NOISE = []
for _ in range(6):
    g_ = rng.normal(0.0, 1.0, (H, W, 1)).astype(np.float32)
    c_ = rng.normal(0.0, 1.0, (H, W, 3)).astype(np.float32)
    NOISE.append(np.clip(128 + (g_ * 0.8 + c_ * 0.4) * 40, 0, 255).astype(np.uint8))
del g_, c_

COL = np.array([255, 244, 232], np.float32)
THK_NEAR = max(1, int(round(2 * SC)))


def seg_pts(idx, Lc, wnd):
    hx = x[idx]
    hy = y[idx]
    l = Lc[idx]
    tx = hx - wnd * l
    ty = hy - l
    mx = (hx + tx) * 0.5
    my = (hy + ty) * 0.5
    n = len(idx)
    head = np.empty((n, 2, 2), np.int32)
    tail = np.empty((n, 2, 2), np.int32)
    head[:, 0, 0] = mx * 16; head[:, 0, 1] = my * 16
    head[:, 1, 0] = hx * 16; head[:, 1, 1] = hy * 16
    tail[:, 0, 0] = tx * 16; tail[:, 0, 1] = ty * 16
    tail[:, 1, 0] = mx * 16; tail[:, 1, 1] = my * 16
    return list(head), list(tail)


def draw_group(img, idx, Lc, k_head, k_tail, thick, wnd):
    if len(idx) == 0:
        return
    head, tail = seg_pts(idx, Lc, wnd)
    cv2.polylines(img, tail, False, tuple(float(v) for v in COL * k_tail),
                  thick, cv2.LINE_AA, 4)
    cv2.polylines(img, head, False, tuple(float(v) for v in COL * k_head),
                  thick, cv2.LINE_AA, 4)


def render_streaks(f_ease, wnd):
    Lc = length * (1.0 - f_ease) + 1.0
    layer_fm.fill(0)
    layer_near.fill(0)
    draw_group(layer_fm, grp_far, Lc, 0.24, 0.08, 1, wnd)
    draw_group(layer_fm, grp_mid, Lc, 0.40, 0.14, 1, wnd)
    draw_group(layer_near, grp_near, Lc, 0.62, 0.22, THK_NEAR, wnd)
    near = cv2.GaussianBlur(layer_near, (0, 0), 1.0 * SC + 0.4)
    rain = cv2.add(layer_fm, near)
    small = cv2.resize(rain, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), 2.0)
    glow = cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR)
    return rain, glow


def render_lens(base):
    np.copyto(mapxy, GRID)
    P.fill(0)
    N.fill(0)
    xs = np.floor(x).astype(np.int32)
    ys = np.floor(y).astype(np.int32)
    qx = ((x - xs) * QS).astype(np.int32)
    qy = ((y - ys) * QS).astype(np.int32)
    vis = np.nonzero((xs > -CMAX) & (xs < W + CMAX) &
                     (ys > -CMAX) & (ys < H + CMAX))[0]
    for i in vis.tolist():
        tm, tp, tn, c = TPL[size_idx[i]][qx[i]][qy[i]]
        s = tm.shape[0]
        x0 = int(xs[i]) - c
        y0 = int(ys[i]) - c
        tx0 = -x0 if x0 < 0 else 0
        ty0 = -y0 if y0 < 0 else 0
        tx1 = s if x0 + s <= W else W - x0
        ty1 = s if y0 + s <= H else H - y0
        if tx1 <= tx0 or ty1 <= ty0:
            continue
        sl = (slice(y0 + ty0, y0 + ty1), slice(x0 + tx0, x0 + tx1))
        ts = (slice(ty0, ty1), slice(tx0, tx1))
        np.add(mapxy[sl], tm[ts], out=mapxy[sl])
        np.maximum(P[sl], tp[ts], out=P[sl])
        np.maximum(N[sl], tn[ts], out=N[sl])
    out = cv2.remap(base, mapxy, None, cv2.INTER_LINEAR,
                    borderMode=cv2.BORDER_REFLECT)
    out = cv2.add(out, cv2.cvtColor(P, cv2.COLOR_GRAY2BGR))
    out = cv2.subtract(out, cv2.cvtColor(N, cv2.COLOR_GRAY2BGR))
    return out


def main():
    global x, y
    cam = Camera(CAM_INDEX)
    cam.start()
    t_wait = time.perf_counter()
    while cam.frame is None:
        if time.perf_counter() - t_wait > 6:
            sys.exit("Не удалось получить кадр с камеры (попробуй другой индекс).")
        time.sleep(0.02)
    tracker = HandTracker(cam)
    tracker.start()

    cv2.namedWindow("Rain", cv2.WINDOW_NORMAL)
    full = FULLSCREEN
    if full:
        cv2.setWindowProperty("Rain", cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
    else:
        cv2.resizeWindow("Rain", W, H)

    f_raw = 0.0
    two_until = -10.0
    hand_y_s = None
    prev_y = None
    inertia = 0.0
    last_pts = []
    offA = offB = offF = 0.0
    flash = 0.0
    start = last = time.perf_counter()
    next_flash = start + rng.uniform(8, 18)

    while True:
        now = time.perf_counter()
        dt = min(max(now - last, 0.001), 0.05)
        last = now
        t = now - start
        frame = cam.frame

        cs = tracker.centers if now - tracker.stamp < 0.25 else []
        two = False
        if len(cs) >= 2:
            (ax_, ay_), (bx_, by_) = cs[0], cs[1]
            if math.hypot(ax_ - bx_, ay_ - by_) > 0.10:
                two = True
        if two:
            two_until = now
            last_pts = [(cs[0][0] * W, cs[0][1] * H), (cs[1][0] * W, cs[1][1] * H)]
        active = (now - two_until) < 0.25

        target = 1.0 if active else 0.0
        rate = 7.0 if target > f_raw else 3.0
        f_raw += (target - f_raw) * (1.0 - math.exp(-dt * rate))
        if f_raw > 0.999:
            f_raw = 1.0
        elif f_raw < 0.001:
            f_raw = 0.0
        f = f_raw * f_raw * (3.0 - 2.0 * f_raw)

        shift = 0.0
        if two:
            hy = (cs[0][1] + cs[1][1]) * 0.5 * H
            if hand_y_s is None:
                hand_y_s = prev_y = hy
            else:
                hand_y_s += (hy - hand_y_s) * (1.0 - math.exp(-dt * 20.0))
        elif not active:
            hand_y_s = prev_y = None
        wgt = min(max((f_raw - 0.5) / 0.4, 0.0), 1.0)
        if hand_y_s is not None and prev_y is not None:
            shift = (hand_y_s - prev_y) * LIFT_GAIN * wgt
            prev_y = hand_y_s

        speed = (1.0 - f) ** 2
        wnd = WIND + 0.035 * math.sin(t * 0.35) + 0.02 * math.sin(t * 1.1 + 1.0)
        y += vy * dt * speed
        x += vy * wnd * dt * speed
        x += np.sin(t * 3.0 + phase1) * 10.0 * SC * dt * speed
        x += np.cos(t * 0.8 + phase1) * 5.0 * SC * f * dt
        y += np.sin(t * 0.9 + phase2) * 4.0 * SC * f * dt

        if shift != 0.0 or (active and wgt > 0):
            y += shift * parallax
            inertia += (shift / dt - inertia) * (1.0 - math.exp(-dt * 10.0))
        else:
            y += inertia * parallax * dt
            inertia *= math.exp(-dt * 2.2)

        if HAND_REPEL > 0 and wgt > 0 and last_pts:
            Rr = 170.0 * SC
            for (hx, hy_) in last_pts:
                dxv = x - hx
                dyv = y - hy_
                d = np.sqrt(dxv * dxv + dyv * dyv) + 1e-3
                push = np.where(d < Rr, (1.0 - d / Rr) ** 2, 0.0) \
                    * 260.0 * SC * dt * HAND_REPEL * wgt
                x += dxv / d * push
                y += dyv / d * push

        over = (y > H + MARGIN) | (y < -MARGIN)
        n_over = int(over.sum())
        if n_over:
            x[over] = rng.uniform(-MARGIN, W + MARGIN, n_over)
        y[:] = (y + MARGIN) % (H + 2 * MARGIN) - MARGIN
        x[:] = (x + MARGIN) % (W + 2 * MARGIN) - MARGIN

        if LIGHTNING:
            if now >= next_flash:
                flash = 1.0
                next_flash = now + rng.uniform(7, 18)
            flash *= math.exp(-dt * 9.0)
            fl = flash * (0.6 + 0.4 * math.sin(t * 90))
        else:
            fl = 0.0

        gray3 = cv2.cvtColor(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY),
                             cv2.COLOR_GRAY2BGR)
        ds = 0.35 + 0.25 * f
        base = cv2.addWeighted(frame, 1.0 - ds, gray3, ds, 0)
        base = cv2.addWeighted(base, 0.74 - 0.05 * f + 0.25 * fl, TINT, 1.0,
                               -4 + 60 * fl)
        base = cv2.multiply(base, VIG3, scale=1.0 / 255.0)
        offF = (offF + 7.0 * SC * dt) % H
        fog = FOG_TEX[int(offF):int(offF) + H]
        base = cv2.addWeighted(base, 1.0, fog,
                               0.16 * FOG * (1.0 - 0.4 * f) + 0.3 * fl, 0)

        out_s = None
        if f < 0.98:
            offA = (offA + 1100 * SC * dt * speed) % H
            offB = (offB + 1750 * SC * dt * speed) % H
            a_amp = 1.0 - f
            sA = SHEET_A[H - int(offA) - 1 if offA else 0:][:H]
            sB = SHEET_B[H - int(offB) - 1 if offB else 0:][:H]
            out_s = cv2.addWeighted(base, 1.0, sA, 0.55 * a_amp * speed + 0.0, 0)
            out_s = cv2.addWeighted(out_s, 1.0, sB, 0.75 * a_amp * speed, 0)
            rain, glow = render_streaks(f, wnd)
            out_s = cv2.add(out_s, rain)
            out_s = cv2.addWeighted(out_s, 1.0, glow, 0.6, 0)

        if f > 0.01:
            out_l = render_lens(base)
            if out_s is None:
                out = out_l
            else:
                out = cv2.addWeighted(out_s, 1.0 - f, out_l, f, 0)
        else:
            out = out_s

        if GRAIN > 0:
            out = cv2.addWeighted(out, 1.0, NOISE[int(rng.integers(0, len(NOISE)))],
                                  0.10 * GRAIN, -12.8 * GRAIN)

        cv2.imshow("Rain", out)
        spare = 1.0 / TARGET_FPS - (time.perf_counter() - now)
        k = cv2.waitKey(max(1, int(spare * 1000))) & 0xFF
        if k in (27, ord("q"), ord("Q")):
            break
        if k in (ord("f"), ord("F")):
            full = not full
            if full:
                cv2.setWindowProperty("Rain", cv2.WND_PROP_FULLSCREEN,
                                      cv2.WINDOW_FULLSCREEN)
            else:
                cv2.setWindowProperty("Rain", cv2.WND_PROP_FULLSCREEN,
                                      cv2.WINDOW_NORMAL)
                cv2.resizeWindow("Rain", W, H)
        if cv2.getWindowProperty("Rain", cv2.WND_PROP_VISIBLE) < 1:
            break

    tracker.stop()
    cam.stop()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
