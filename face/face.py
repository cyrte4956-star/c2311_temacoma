"""Процедурное объёмное лицо: высоты -> освещение -> символы #."""
import numpy as np
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont, QImage, QPainter

NEUTRAL = dict(gx=0, gy=0, blink_l=0, blink_r=0, jaw=0, smile=0,
               pucker=0, brow=0, yaw=0, pitch=0, roll=0)
Y = [-1.2, -1.1, -.85, -.4, 0, .35, .65, .9, 1.08, 1.18]
W = [0, .42, .68, .81, .82, .76, .64, .46, .27, 0]


def gauss(u, v, x, y, sx, sy):
    return np.exp(-(((u - x) / sx) ** 2 + ((v - y) / sy) ** 2))


def depth(u, v):
    hw = np.maximum(np.interp(v, Y, W), 1e-3)
    z = .6 * np.sqrt(np.clip(1 - (u / hw) ** 2, 0, 1))
    z += .17 * gauss(u, v, 0, -.02, .075, .25) + .2 * gauss(u, v, 0, .18, .11, .09)
    for s in (-1, 1):
        z += .07 * gauss(u, v, s * .11, .21, .06, .055)    # крылья носа
        z += .09 * gauss(u, v, s * .33, -.37, .25, .07)    # надбровья
        z -= .11 * gauss(u, v, s * .34, -.2, .18, .11)     # глазницы
        z += .08 * gauss(u, v, s * .48, .09, .2, .14)      # скулы
        z -= .03 * gauss(u, v, s * .38, .48, .12, .18)     # впадины щёк
    z += .08 * gauss(u, v, 0, .54, .22, .055) + .07 * gauss(u, v, 0, .68, .19, .05)
    z += .1 * gauss(u, v, 0, .94, .2, .12)                 # подбородок
    return z


class AsciiFace:
    def __init__(self):
        self.masks = {}

    def mask(self, cw, ch):
        if (cw, ch) not in self.masks:
            image = QImage(cw, ch, QImage.Format_Grayscale8)
            image.fill(0)
            painter = QPainter(image)
            font = QFont("Consolas")
            font.setPixelSize(ch + 1)
            font.setBold(True)
            painter.setFont(font)
            painter.setPen(QColor("white"))
            painter.drawText(image.rect(), Qt.AlignCenter, "#")
            painter.end()
            data = np.frombuffer(image.constBits(), np.uint8)
            self.masks[cw, ch] = data.reshape(ch, image.bytesPerLine())[:, :cw].astype(np.uint16)
        return self.masks[cw, ch]

    def render(self, width, height, p, scale):
        ch = max(6, height // 115)
        cw = max(5, round(ch * .75))
        cols, rows = max(1, width // cw), max(1, height // ch)
        unit = min(height / 2.6, width / 2.0) * scale
        X = (np.arange(cols) - (cols - 1) / 2) * cw / unit - p["yaw"] * .12
        Yg = (np.arange(rows) - (rows - 1) / 2) * ch / unit + p["pitch"] * .1
        X, Yg = np.meshgrid(X, Yg)
        c, s = np.cos(p["roll"]), np.sin(p["roll"])
        X, Yg = X * c - Yg * s, X * s + Yg * c
        yaw = float(np.clip(p["yaw"], -.65, .65))
        pitch = float(np.clip(p["pitch"], -.5, .5))
        u, v = X, Yg
        for _ in range(4):  # обратная проекция поворота головы
            z = depth(u, v) - .35
            u = (u + (X - z * np.sin(yaw)) / np.cos(yaw)) / 2
            v = (v + (Yg + z * np.sin(pitch)) / np.cos(pitch)) / 2
        jaw = p["jaw"]
        t = np.clip((v - .5) / .3, 0, 1)
        vs = v - jaw * .14 * t * t * (3 - 2 * t)  # опускание челюсти

        z = depth(u, vs)
        e = .012
        dx = (depth(u + e, vs) - z) / e
        dy = (depth(u, vs + e) - z) / e
        light = (.42 * dx + .52 * dy + .74) / np.sqrt(dx * dx + dy * dy + 1)
        lum = .12 + .68 * np.clip(light, 0, 1)
        hw = np.interp(vs, Y, W)
        head = (np.abs(u) < hw) & (vs > -1.2) & (vs < 1.18)
        lum[(np.abs(u) > hw - .035)] = .72                      # контур
        hair = vs < -.83 + .28 * u * u
        lum[hair] = .2 + .22 * np.sin(u[hair] * 38 + vs[hair] * 13) ** 2

        for side, key in ((-1, "blink_l"), (1, "blink_r")):
            x = u - side * .34
            d = x / .19
            open_ = float(np.clip(1 - p[key] * 1.35, 0, 1))
            arch = np.clip(1 - d * d, 0, 1)
            top, bottom = -.2 - .09 * arch * open_, -.2 + .065 * arch * open_
            near = np.abs(d) < 1
            eye = near & (vs > top) & (vs < bottom)
            lum[eye] = .72
            r = np.hypot(x - p["gx"] * .1, vs + .205 - p["gy"] * .05)
            lum[eye & (r < .08)] = .34
            lum[eye & (r < .042)] = 0
            lum[eye & (np.hypot(x - p["gx"] * .1 + .025, vs + .23 - p["gy"] * .05) < .018)] = 1
            lum[near & (np.abs(vs - top) < .017)] = 1            # веко, ресницы
            lum[near & (np.abs(vs - bottom) < .009)] = .55
            lum[near & (np.abs(vs - (-.2 - .14 * arch)) < .009)] = .25
            bx = (u * side - .35) / .25
            by = -.385 - p["brow"] * .07 + .07 * bx * bx - .015 * bx
            brow = (np.abs(bx) < 1) & (np.abs(vs - by) < .034 * (1.1 - .5 * np.clip(bx, 0, 1)))
            lum[brow] = .82 + .18 * np.sin(u[brow] * 90 + side * vs[brow] * 60)
            lum[gauss(u, vs, side * .075, .26, .042, .023) > .45] = 0   # ноздри
            wing = np.hypot((u - side * .12) / .065, (vs - .21) / .065)
            lum[(np.abs(wing - 1) < .16) & (u * side > .12)] = .22

        half = .28 * (1 + .18 * p["smile"] - .3 * p["pucker"])
        d = u / half
        a = np.clip(1 - d * d, 0, 1)
        near = np.abs(d) < 1
        mid = .55 - p["smile"] * .08 * (d * d - .4) + jaw * .02
        top, bottom = mid - jaw * .06 * a, mid + jaw * .2 * a
        upper = top - .07 * a ** .6 * (1 - .25 * np.exp(-(d / .18) ** 2))
        lum[near & (vs > upper) & (vs <= top)] = .48
        low = near & (vs >= bottom) & (vs < bottom + .095 * a ** .6)
        lum[low] = .66
        lum[low & (np.abs(u) < .1) & (np.abs(vs - bottom - .045) < .016)] = .86
        inside = near & (vs > top) & (vs < bottom)
        lum[inside] = .03
        if jaw > .12:
            lum[inside & (vs < top + .035) & (np.abs(d) < .7)] = .9
        lum[near & ((np.abs(vs - top) < .009) | (np.abs(vs - bottom) < .009))] = .16

        levels = (np.where(head, np.clip(lum, .07, 1), 0) * 255).astype(np.uint16)
        pix = levels[:, None, :, None] * self.mask(cw, ch)[None, :, None, :] // 255
        pix = np.ascontiguousarray(pix.reshape(rows * ch, cols * cw), np.uint8)
        # прозрачно вокруг головы, чтобы было видно фото
        alpha = np.repeat(np.repeat(head, ch, 0), cw, 1).astype(np.uint8) * 225
        rgba = np.dstack((pix, pix, pix, np.maximum(alpha, pix)))
        rgba = np.ascontiguousarray(rgba)
        return QImage(rgba.data, cols * cw, rows * ch, cols * cw * 4,
                      QImage.Format_RGBA8888).copy()