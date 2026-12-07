"""Montage « photos » v2 : chaque photo n'apparaît qu'une seule fois.
Recadrage vertical avec mouvements de caméra (cadrage serré, puis panoramique qui révèle la voiture),
transitions en filé (whip pan), flou de vitesse, slam zoom et révélation finale calée sur l'impact musical."""
import math, os
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda n: os.path.join(HERE, "photos", n)

# cam  : caméra (u, v, z) début -> fin. u, v = centre du cadre dans la photo (0-1) ; z = zoom
#        (z = 1 : toute la hauteur de la photo occupe l'écran 9:16)
# contain : voiture entière, bandes haut/bas fondues dans un fond flou (zones de titres)
# trans : transition d'entrée — "flash", "whip" (filé), "black" (noir puis révélation)
# slam  : durée du zoom-choc d'entrée (s)
SHOTS = [
    # SCÈNE 1 — LE RÉVEIL : allumage des feux (inchangé)
    dict(img="face_avant.jpg", t0=0.0, t1=6.0, mode="contain", z0=1.10, z1=1.22, fx=["ignite"], flare=(0.5, 0.555)),
    # SCÈNE 2 — LE DESIGN : serré sur le phare, panoramique qui révèle la voiture
    dict(img="trois_quarts_proche.jpg", t0=6.0, t1=9.8, mode="cam", trans="flash", slam=0.45,
         cam=((0.40, 0.63, 1.55), (0.56, 0.55, 1.03)), fx=["sweep", "flare"], flare=(0.455, 0.64)),
    #   bascule verticale : volant -> sellerie nid d'abeille -> seuil RS3
    dict(img="interieur_porte_ouverte.jpg", t0=9.8, t1=13.0, mode="cam", trans="whip",
         cam=((0.52, 0.38, 1.30), (0.50, 0.66, 1.15)), fx=["sweep"]),
    # SCÈNE 3 — LA CONDUITE : poussée vers le volant + flou de vitesse
    dict(img="poste_conduite.jpg", t0=13.0, t1=16.5, mode="cam", trans="flash", slam=0.35,
         cam=((0.45, 0.50, 1.00), (0.40, 0.56, 1.45)), fx=["zoomblur", "shake"]),
    #   éclairage d'ambiance qui pulse sur le tempo
    dict(img="interieur_ambiance.jpg", t0=16.5, t1=20.0, mode="cam", trans="whip",
         cam=((0.30, 0.45, 1.25), (0.62, 0.62, 1.10)), fx=["pulse", "shake"], out="black"),
    # SCÈNE 4 — cartons noirs (caractéristiques), puis la voiture réapparaît en fondu, sans effet
    dict(img=None, t0=20.0, t1=24.3, mode="black"),
    dict(img="trois_quarts_large.jpg", t0=24.3, t1=30.0, mode="contain", trans="fade",
         z0=1.20, z1=1.12, px=0.015),
]
WHIP = 0.24
HITS = [6.0, 13.0]

def ease(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
def ease_out(x): x = min(max(x, 0.0), 1.0); return 1 - (1 - x) ** 4

def grade(im):
    im = ImageEnhance.Contrast(im).enhance(1.12)
    im = ImageEnhance.Color(im).enhance(0.94)
    a = np.asarray(im).astype(np.float32) / 255
    sh = (1 - a.mean(-1, keepdims=True)) ** 2
    a = a * (1 - 0.10 * sh) + sh * 0.10 * np.array([0.10, 0.14, 0.22])
    return Image.fromarray((np.clip((a - 0.02) / 0.98, 0, 1) * 255).astype(np.uint8))

def hblur(im, amount):
    """Flou de bougé horizontal (filé)."""
    if amount < 0.02: return im
    W, H = im.size
    k = 1 + amount * 40
    return im.resize((max(8, int(W / k)), H), Image.BILINEAR).resize((W, H), Image.BILINEAR)

def zoomblur(im, amount):
    """Flou radial de vitesse : moyenne de copies légèrement agrandies."""
    if amount < 0.02: return im
    W, H = im.size
    acc = np.asarray(im).astype(np.float32)
    n = 4
    for j in range(1, n):
        s = 1 + amount * 0.05 * j
        cw, ch = W / s, H / s
        z = im.transform((W, H), Image.EXTENT, ((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2), Image.BILINEAR)
        acc += np.asarray(z).astype(np.float32)
    return Image.fromarray((acc / n).astype(np.uint8))

def screen(im, add):
    a = np.asarray(add.resize(im.size, Image.BICUBIC)).astype(np.float32) / 255
    b = np.asarray(im).astype(np.float32) / 255
    return Image.fromarray(((1 - (1 - b) * (1 - a)) * 255).astype(np.uint8))

class Shot:
    def __init__(self, s, W, H):
        self.s, self.W, self.H = s, W, H
        if s["mode"] == "black": return
        src = grade(Image.open(P(s["img"])).convert("RGB"))
        self.src = src
        sw, sh = src.size
        if s["mode"] == "contain":
            M = 1.6
            CW, CH = int(W * M), int(H * M)
            k = max(CW / sw, CH / sh)
            bg = src.resize((int(sw * k), int(sh * k)), Image.BICUBIC)
            bg = bg.crop(((bg.width - CW) // 2, (bg.height - CH) // 2, (bg.width - CW) // 2 + CW, (bg.height - CH) // 2 + CH))
            bg = ImageEnhance.Brightness(bg.filter(ImageFilter.GaussianBlur(W * 0.03))).enhance(0.30)
            k = CW / sw / M
            fg = src.resize((int(sw * k), int(sh * k)), Image.LANCZOS)
            fe = int(fg.height * 0.10)
            ma = np.ones((fg.height, fg.width), np.float32)
            ramp = np.linspace(0, 1, fe)[:, None]; ma[:fe] *= ramp; ma[-fe:] *= ramp[::-1]
            bg.paste(fg, ((CW - fg.width) // 2, (CH - fg.height) // 2), Image.fromarray((ma * 255).astype(np.uint8)))
            self.canvas = bg.filter(ImageFilter.UnsharpMask(radius=max(1, W // 900), percent=60, threshold=2))
            self.CW, self.CH, self.M = CW, CH, M
            if "flare" in s:
                self.fpos = (CW / 2 + (s["flare"][0] - 0.5) * CW / M, (CH - sh * k) / 2 + s["flare"][1] * sh * k)
            if "ignite" in s.get("fx", []):
                a = np.asarray(self.canvas).astype(np.float32) / 255
                self.arr = a
                self.lum = (a @ np.array([0.3, 0.55, 0.15], np.float32))[..., None]

    # --- caméra
    def _zoom_at(self, t):
        s = self.s
        u = (t - s["t0"]) / (s["t1"] - s["t0"])
        ue = 0.5 - 0.5 * math.cos(math.pi * min(max(u, 0), 1))
        if s.get("slam"):  # zoom-choc d'entrée puis mouvement lent
            k = ease_out((t - s["t0"]) / s["slam"])
            return k, ue
        return 1.0, ue

    def render(self, t):
        s, W, H = self.s, self.W, self.H
        if s["mode"] == "black": return Image.new("RGB", (W, H))
        fx = s.get("fx", [])
        slam_k, ue = self._zoom_at(t)
        if s["mode"] == "cam":
            (u0, v0, z0), (u1, v1, z1) = s["cam"]
            u, v, z = u0 + (u1 - u0) * ue, v0 + (v1 - v0) * ue, z0 + (z1 - z0) * ue
            if s.get("slam"): z *= 1 + 0.35 * (1 - slam_k)
            sw, sh = self.src.size
            vh = sh / z; vw = vh * W / H
            cx = min(max(u * sw, vw / 2), sw - vw / 2); cy = min(max(v * sh, vh / 2), sh - vh / 2)
            if "shake" in fx:
                cx += vw * 0.004 * (math.sin(t * 31) + 0.6 * math.sin(t * 57))
                cy += vh * 0.003 * (math.sin(t * 43) + 0.5 * math.sin(t * 71))
            box = (cx - vw / 2, cy - vh / 2, cx + vw / 2, cy + vh / 2)
            im = self.src.transform((W, H), Image.EXTENT, box, Image.BICUBIC)
            im = im.filter(ImageFilter.UnsharpMask(radius=max(1, W // 700), percent=70, threshold=2))
            fpos = (s["flare"][0] * sw, s["flare"][1] * sh) if "flare" in s else None
        else:
            if "zend" in s:  # slam puis lente approche
                z = s["z1"] + (s["z0"] - s["z1"]) * (1 - slam_k)
                z = z + (s["zend"] - s["z1"]) * ue
            else:
                z = s["z0"] + (s["z1"] - s["z0"]) * ue
            cx = self.CW / 2 + s.get("px", 0) * W * (ue - 0.5) * 2
            cy = self.CH / 2
            vw, vh = self.CW / self.M / z, self.CH / self.M / z
            if "ignite" in fx:
                lt = t - s["t0"]
                thr = 1.0 - 1.05 * ease((lt - 0.7) / 3.6)
                m = np.clip((self.lum - thr) / 0.12, 0, 1)
                leds = np.clip((self.lum - 0.85) / 0.1, 0, 1) * ease((lt - 0.7) / 0.6)
                a = self.arr * np.maximum(m * ease((lt - 0.6) / 0.8), leds)
                src = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
            else:
                src = self.canvas
            box = (cx - vw / 2, cy - vh / 2, cx + vw / 2, cy + vh / 2)
            im = src.transform((W, H), Image.EXTENT, box, Image.BICUBIC)
            fpos = getattr(self, "fpos", None)
        if "zoomblur" in fx:
            amt = (1 - slam_k) * 1.6 if s.get("slam") else 0
            if s["mode"] == "cam" and s["t0"] >= 13 and s["t0"] < 20:
                amt = max(amt, 0.08 + 0.30 * ue)  # accélération continue
            im = zoomblur(im, amt)
        if "pulse" in fx:  # éclairage d'ambiance qui pulse sur les temps (120 BPM)
            beat = math.exp(-((t - 13.0) % 0.5) / 0.13)
            a = np.asarray(im).astype(np.float32)
            sat = (a.max(-1) - a.min(-1)) / 255
            gain = 1 + 0.55 * beat * np.clip((sat - 0.25) * 2.5, 0, 1)[..., None]
            im = Image.fromarray(np.clip(a * gain, 0, 255).astype(np.uint8))
        return self._light(im, t, fx, box, fpos)

    def _light(self, im, t, fx, box, fpos):
        s, W, H = self.s, self.W, self.H
        lw, lh = W // 4, H // 4
        yy, xx = np.mgrid[0:lh, 0:lw].astype(np.float32)
        xx /= lw; yy /= lh
        add = np.zeros((lh, lw, 3), np.float32)
        lt = t - s["t0"]
        if "sweep" in fx:
            p = lt / (s["t1"] - s["t0"])
            add += (np.exp(-(((xx + 0.5 * yy) - (-0.3 + 1.6 * p) - 0.2) / 0.12) ** 2) * 0.09)[..., None]
        if fpos is not None and ("flare" in fx or "ignite" in fx):
            sx = (fpos[0] - box[0]) / (box[2] - box[0]); sy = (fpos[1] - box[1]) / (box[3] - box[1])
            if "ignite" in fx: pulse = math.exp(-((lt - 2.0) / 0.5) ** 2) * 1.6
            elif s["t0"] >= 20: pulse = 0.35 + 1.4 * math.exp(-((t - 22.0) / 0.45) ** 2) + 1.2 * math.exp(-((t - 20.05) / 0.25) ** 2)
            else: pulse = 0.5 + 1.1 * math.exp(-((lt - 0.15) / 0.35) ** 2)
            fl = np.exp(-((yy - sy) / 0.004) ** 2) * np.exp(-((xx - sx) / 0.45) ** 2) * 0.55
            fl += np.exp(-(((xx - sx) * 1.2) ** 2 + ((yy - sy) * 0.68) ** 2) / 0.0012) * 0.35
            add += (fl * pulse)[..., None] * np.array([0.55, 0.75, 1.0], np.float32)
        if add.max() <= 0.002: return im
        return screen(im, Image.fromarray((np.clip(add, 0, 1) * 255).astype(np.uint8)))

class PhotoEdit:
    def __init__(self, W, H):
        self.W, self.H = W, H
        self.shots = [Shot(s, W, H) for s in SHOTS]
        y = np.linspace(0, 1, H, dtype=np.float32)
        g = 1 - 0.55 * np.clip((0.26 - y) / 0.26, 0, 1) ** 1.5 - 0.55 * np.clip((y - 0.76) / 0.24, 0, 1) ** 1.5
        self.grad = g[:, None, None]  # assombrit haut/bas : lisibilité des titres, look cinéma

    def frame(self, t):
        im = self._frame(t)
        a = np.asarray(im).astype(np.float32) * self.grad
        return Image.fromarray(a.astype(np.uint8))

    def _frame(self, t):
        W, H = self.W, self.H
        idx = max(i for i, sh in enumerate(self.shots) if sh.s["t0"] <= t or i == 0)
        cur = self.shots[idx]
        nxt = self.shots[idx + 1] if idx + 1 < len(self.shots) else None
        # transition en filé : sortie du plan courant / entrée du plan suivant
        if nxt and nxt.s.get("trans") == "whip" and t >= nxt.s["t0"] - WHIP / 2:
            e = (t - (nxt.s["t0"] - WHIP / 2)) / (WHIP / 2)
            im = cur.render(t)
            return hblur(ImageChops.offset(im, int(-(e ** 2) * W * 0.5), 0), e)
        if cur.s.get("trans") == "whip" and t < cur.s["t0"] + WHIP / 2:
            e = 1 - (t - cur.s["t0"]) / (WHIP / 2)
            im = cur.render(t)
            return hblur(ImageChops.offset(im, int((e ** 2) * W * 0.5), 0), e)
        im = cur.render(t)
        if cur.s.get("out") == "black":  # plongée au noir avant la révélation
            k = ease((t - (cur.s["t1"] - 0.35)) / 0.3)
            if k > 0: im = Image.blend(im, Image.new("RGB", im.size), k)
        if cur.s.get("trans") == "fade":  # réapparition douce depuis le noir
            k = ease((t - cur.s["t0"]) / 1.2)
            if k < 1: im = Image.blend(Image.new("RGB", im.size), im, k)
        flash = sum(math.exp(-(t - h) / 0.10) for h in HITS if 0 <= t - h < 0.5)
        if flash > 0.01:
            im = Image.blend(im, Image.new("RGB", im.size, (255, 255, 255)), min(0.55, 0.55 * flash))
        return im
