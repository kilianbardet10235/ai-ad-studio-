"""Montage « photos » : anime vos photos du véhicule façon spot publicitaire.
Plans, recadrages, mouvements de caméra et effets lumineux calés sur timeline.py."""
import math, os
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance

HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda n: os.path.join(HERE, "photos", n)

# fit : "contain" = voiture entière, bandes haut/bas comblées par un fond flou (zones de titres)
#       "cover"   = recadrage serré centré sur (cx, cy) ; wf = largeur source utilisée (fraction)
# z0/z1 : zoom début/fin ; px/py : dérive horizontale/verticale (fraction de l'écran)
# fx : effets — ignite (allumage des feux), streaks (traînées de vitesse), shake, sweep (reflet), flare
SHOTS = [
    # SCÈNE 1 — LE RÉVEIL
    dict(img="face_avant.jpg", t0=0.0, t1=6.0, fit="contain", z0=1.10, z1=1.22, fx=["ignite"], flare=(0.5, 0.555)),
    # SCÈNE 2 — LE DESIGN
    dict(img="face_avant.jpg", t0=6.0, t1=7.4, fit="cover", cx=0.68, cy=0.60, wf=0.58, z0=1.12, z1=1.0, px=-0.03, fx=["sweep", "flare"], flare=(0.82, 0.555)),
    dict(img="trois_quarts_proche.jpg", t0=7.4, t1=8.6, fit="cover", cx=0.47, cy=0.62, wf=0.50, z0=1.0, z1=1.10, px=-0.03, fx=["flare"], flare=(0.47, 0.64)),
    dict(img="trois_quarts_large.jpg", t0=8.6, t1=9.8, fit="cover", cx=0.60, cy=0.70, wf=0.44, z0=1.08, z1=1.0, px=0.03, fx=["sweep"]),
    dict(img="poste_conduite.jpg", t0=9.8, t1=11.3, fit="cover", cx=0.42, cy=0.55, wf=0.62, z0=1.0, z1=1.09),
    dict(img="interieur_porte_ouverte.jpg", t0=11.3, t1=13.0, fit="cover", cx=0.48, cy=0.60, wf=0.60, z0=1.10, z1=1.0, py=-0.02),
    # SCÈNE 3 — LA CONDUITE (énergie, vitesse)
    dict(img="trois_quarts_proche.jpg", t0=13.0, t1=14.7, fit="cover", cx=0.5, cy=0.58, wf=0.80, z0=1.0, z1=1.28, fx=["streaks", "shake"]),
    dict(img="poste_conduite.jpg", t0=14.7, t1=16.4, fit="cover", cx=0.47, cy=0.48, wf=0.70, z0=1.02, z1=1.22, fx=["shake"]),
    dict(img="interieur_ambiance.jpg", t0=16.4, t1=18.1, fit="cover", cx=0.45, cy=0.5, wf=0.62, z0=1.12, z1=1.0, px=0.05, fx=["shake"]),
    dict(img="trois_quarts_large.jpg", t0=18.1, t1=20.0, fit="cover", cx=0.58, cy=0.68, wf=0.62, z0=1.0, z1=1.25, fx=["streaks", "shake"]),
    # SCÈNE 4 — LA RÉVÉLATION
    dict(img="trois_quarts_large.jpg", t0=20.0, t1=27.0, fit="contain", z0=1.30, z1=1.14, px=0.025, fx=["flare"], flare=(0.40, 0.655)),
]
CUT_XF = 0.10          # micro-fondu entre plans d'une même scène
SCENE_XF = 0.30        # fondu entre scènes
HITS = [6.0, 13.0, 20.0, 22.0]   # éclairs d'exposition calés sur les impacts musicaux

def ease(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)

def grade(im):
    im = ImageEnhance.Contrast(im).enhance(1.10)
    im = ImageEnhance.Color(im).enhance(0.92)
    a = np.asarray(im).astype(np.float32) / 255
    # ombres légèrement froides, hautes lumières neutres : look « luxe nocturne »
    sh = (1 - a.mean(-1, keepdims=True)) ** 2
    a = a * (1 - 0.10 * sh) + sh * 0.10 * np.array([0.10, 0.14, 0.22])
    a = np.clip((a - 0.02) / 0.98, 0, 1)
    return Image.fromarray((a * 255).astype(np.uint8))

class Shot:
    def __init__(self, s, W, H):
        self.s, self.W, self.H = s, W, H
        src = grade(Image.open(P(s["img"])).convert("RGB"))
        sw, sh = src.size
        M = 1.3  # marge pour zoom/dérive
        CW, CH = int(W * M), int(H * M)
        if s["fit"] == "contain":
            # fond : version cover floutée et assombrie
            k = max(CW / sw, CH / sh)
            bg = src.resize((int(sw * k), int(sh * k)), Image.BICUBIC)
            bg = bg.crop(((bg.width - CW) // 2, (bg.height - CH) // 2, (bg.width - CW) // 2 + CW, (bg.height - CH) // 2 + CH))
            bg = ImageEnhance.Brightness(bg.filter(ImageFilter.GaussianBlur(W * 0.03))).enhance(0.35)
            k = CW / sw / M * 1.0
            fg = src.resize((int(sw * k), int(sh * k)), Image.LANCZOS)
            ox, oy = (CW - fg.width) // 2, (CH - fg.height) // 2
            mask = Image.new("L", fg.size, 255)
            fe = int(fg.height * 0.10)  # fondu doux haut/bas
            ma = np.ones((fg.height, fg.width), np.float32)
            ramp = np.linspace(0, 1, fe)[:, None]
            ma[:fe] *= ramp; ma[-fe:] *= ramp[::-1]
            mask = Image.fromarray((ma * 255).astype(np.uint8))
            bg.paste(fg, (ox, oy), mask)
            canvas = bg
        else:
            cw = s["wf"] * sw / M
            ch = cw * H / W
            cw, ch = cw * M, ch * M
            if ch > sh: ch = sh; cw = ch * W / H
            cx = min(max(s["cx"] * sw, cw / 2), sw - cw / 2)
            cy = min(max(s["cy"] * sh, ch / 2), sh - ch / 2)
            canvas = src.crop((int(cx - cw / 2), int(cy - ch / 2), int(cx + cw / 2), int(cy + ch / 2))).resize((CW, CH), Image.LANCZOS)
        # unsharp léger pour compenser l'agrandissement
        self.canvas = canvas.filter(ImageFilter.UnsharpMask(radius=max(1, W // 900), percent=60, threshold=2))
        self.CW, self.CH, self.M = CW, CH, M
        if "ignite" in s.get("fx", []):
            a = np.asarray(self.canvas).astype(np.float32) / 255
            self.arr = a
            self.lum = (a @ np.array([0.3, 0.55, 0.15], np.float32))[..., None]

    def render(self, t):
        s, W, H = self.s, self.W, self.H
        u = (t - s["t0"]) / (s["t1"] - s["t0"])
        ue = 0.5 - 0.5 * math.cos(math.pi * min(max(u, 0), 1))  # mouvement caméra doux
        z = s["z0"] + (s["z1"] - s["z0"]) * ue
        fx = s.get("fx", [])
        cx = self.CW / 2 + s.get("px", 0) * W * (ue - 0.5) * 2
        cy = self.CH / 2 + s.get("py", 0) * H * (ue - 0.5) * 2
        if "shake" in fx:
            cx += W * 0.0025 * (math.sin(t * 31) + 0.6 * math.sin(t * 57))
            cy += H * 0.0018 * (math.sin(t * 43) + 0.5 * math.sin(t * 71))
        vw, vh = self.CW / self.M / z, self.CH / self.M / z
        if "ignite" in fx:
            lt = t - s["t0"]
            thr = 1.0 - 1.05 * ease((lt - 0.7) / 3.6)          # seuil de luminance décroissant
            m = np.clip((self.lum - thr) / 0.12, 0, 1)
            gain = ease((lt - 0.6) / 0.8) * 1.0
            leds = np.clip((self.lum - 0.85) / 0.1, 0, 1) * ease((lt - 0.7) / 0.6)  # feux d'abord
            a = self.arr * np.maximum(m * gain, leds)
            src = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
        else:
            src = self.canvas
        box = (cx - vw / 2, cy - vh / 2, cx + vw / 2, cy + vh / 2)
        im = src.transform((W, H), Image.EXTENT, box, Image.BICUBIC)
        if any(f in fx for f in ("streaks", "sweep", "flare")):
            im = self._light(im, t, fx, z, box)
        return im

    def _light(self, im, t, fx, z, box):
        s, W, H = self.s, self.W, self.H
        lw, lh = W // 4, H // 4
        yy, xx = np.mgrid[0:lh, 0:lw].astype(np.float32)
        xx /= lw; yy /= lh
        add = np.zeros((lh, lw, 3), np.float32)
        lt = t - s["t0"]
        if "sweep" in fx:  # reflet de studio qui glisse sur la carrosserie
            p = lt / (s["t1"] - s["t0"])
            pos = -0.3 + 1.6 * p
            add += (np.exp(-(((xx + 0.5 * yy) - pos - 0.2) / 0.12) ** 2) * 0.09)[..., None]
        if "flare" in s and ("flare" in fx or "ignite" in fx):  # éclat anamorphique sur le phare
            fxp, fyp = s["flare"]
            # position du phare dans l'image courante
            if s["fit"] == "contain":
                X = self.CW / 2 + (fxp - 0.5) * self.CW / self.M
                Y = self._fy
            else:
                X, Y = self.CW * fxp, self.CH * fyp
            sx = (X - box[0]) / (box[2] - box[0]); sy = (Y - box[1]) / (box[3] - box[1])
            pulse = 0.55 + 0.45 * math.sin(lt * 2.2) ** 2
            if "ignite" in fx: pulse = math.exp(-((lt - 2.0) / 0.5) ** 2) * 1.6
            if s["t0"] >= 20: pulse = 0.4 + 1.2 * math.exp(-((t - 22.0) / 0.45) ** 2)
            fl = np.exp(-((yy - sy) / 0.004) ** 2) * np.exp(-((xx - sx) / 0.45) ** 2) * 0.55
            fl += np.exp(-(((xx - sx) * 1.2) ** 2 + ((yy - sy) * 0.68) ** 2) / 0.0012) * 0.35
            add += (fl * pulse)[..., None] * np.array([0.55, 0.75, 1.0], np.float32)
        if "streaks" in fx:  # traînées lumineuses de vitesse au premier plan
            rng = np.random.default_rng(int(s["t0"] * 10))
            for _ in range(30):
                y = rng.uniform(0.05, 0.95); sp = rng.uniform(2.5, 5.0); ln = rng.uniform(0.2, 0.6)
                ph = rng.uniform(0, 3); w = rng.uniform(0.001, 0.003)
                col = [(1.0, 0.75, 0.45), (1, 1, 1), (0.9, 0.2, 0.15), (0.6, 0.75, 1.0)][rng.integers(0, 4)]
                head = 1.4 - ((ph + sp * lt) % 2.8)
                r0, r1 = int(max(0, (y - 0.02) * lh)), int(min(lh, (y + 0.02) * lh))
                sub = xx[r0:r1]
                tr = np.clip(1 - (sub - head) / ln, 0, 1) * (sub >= head)
                add[r0:r1] += (tr * np.exp(-((yy[r0:r1] - y) / w) ** 2) * 1.3)[..., None] * np.array(col, np.float32)
        if add.max() <= 0.002: return im
        a = Image.fromarray((np.clip(add, 0, 1) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
        a = np.asarray(a).astype(np.float32) / 255
        b = np.asarray(im).astype(np.float32) / 255
        return Image.fromarray(((1 - (1 - b) * (1 - a)) * 255).astype(np.uint8))  # mode « écran »

class PhotoEdit:
    def __init__(self, W, H):
        self.W, self.H = W, H
        self.shots = [Shot(s, W, H) for s in SHOTS]
        for sh in self.shots:  # position verticale du phare dans les plans « contain »
            s = sh.s
            if s["fit"] == "contain" and "flare" in s:
                sw, shh = Image.open(P(s["img"])).size
                k = sh.CW / sw / sh.M
                sh._fy = (sh.CH - shh * k) / 2 + s["flare"][1] * shh * k
    def frame(self, t):
        from timeline import SCENES
        scene_starts = [s[1] for s in SCENES[1:]]
        act = []
        for sh in self.shots:
            s = sh.s
            xf = SCENE_XF if s["t1"] in scene_starts else CUT_XF
            xin = SCENE_XF if s["t0"] in scene_starts else CUT_XF
            if s["t0"] - (xin / 2 if s["t0"] > 0 else 0) <= t < s["t1"] + xf / 2:
                act.append((sh, xin))
        im = act[0][0].render(t)
        if len(act) > 1:
            sh, xin = act[1]
            k = ease((t - (sh.s["t0"] - xin / 2)) / xin)
            im = Image.blend(im, sh.render(t), k)
        flash = sum(math.exp(-max(0, t - h) / 0.12) * (t >= h - 0.03) for h in HITS if t - h < 0.6 and t >= h - 0.03)
        if flash > 0.01:
            im = Image.blend(im, Image.new("RGB", im.size, (255, 255, 255)), min(0.35, 0.35 * flash))
        return im
