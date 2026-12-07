#!/usr/bin/env python3
"""
Rendu de la publicité Audi RS3 Sportback 2025 (9:16, 27 s).

Modes :
  python3 render.py animatic            -> animatique 4K (arrière-plans de référence + typo + musique)
  python3 render.py final --rushes DIR  -> publicité finale : vos plans véhicule + typo + musique
  python3 render.py overlay             -> habillage typo seul, fond transparent (.mov QuickTime Animation)

Options : --scale 0.5 (aperçu 1080x1920), --out FICHIER, --no-labels
Dans DIR, nommez les plans : scene1_reveil.mp4, scene2_design.mp4, scene3_conduite.mp4,
scene4_revelation.mp4 (.mov accepté). Un plan manquant est remplacé par l'arrière-plan de référence.
"""
import argparse, math, os, subprocess, sys, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from timeline import FPS, DURATION, W as W4K, H as H4K, SCENES, TEXTS, FADE_TO_BLACK

XF = 0.15  # demi-durée des fondus enchaînés entre scènes (s)

def font_path(name):
    p = os.path.join(HERE, "fonts", name)
    return p if os.path.exists(p) else os.path.join("/usr/share/fonts/opentype/inter", name)

# style -> (police, taille relative à W, interlettrage em, opacité max)
STYLES = {
    "hero":     ("InterDisplay-Light.otf",    0.056, 0.16, 1.0),
    "hero_s":   ("InterDisplay-Light.otf",    0.040, 0.22, 0.92),
    "title":    ("InterDisplay-SemiBold.otf", 0.044, 0.24, 1.0),
    "title_xl": ("InterDisplay-Bold.otf",     0.080, 0.10, 1.0),
    "tag":      ("InterDisplay-Regular.otf",  0.030, 0.48, 0.95),
    "spec":     ("InterDisplay-Light.otf",    0.120, 0.04, 1.0),
    "cta":      ("InterDisplay-Medium.otf",   0.034, 0.20, 1.0),
}
ACCENT = (205, 18, 38)  # filet rouge « sport »

def ease_out(x): x = min(max(x, 0.0), 1.0); return 1 - (1 - x) ** 3
def ease_in_out(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)

# ---------------------------------------------------------------- typographie
class Sprite:
    def __init__(self, spec, W, H):
        fname, rel, track, self.max_a = STYLES[spec["style"]]
        size = int(rel * W)
        maxw = 0.86 * W
        while True:
            font = ImageFont.truetype(font_path(fname), size)
            tr = track * size
            chars = spec["text"]
            widths = [font.getlength(c) for c in chars]
            tw = sum(widths) + tr * (len(chars) - 1)
            if tw <= maxw or size < 20: break
            size = int(size * 0.96)
        asc, desc = font.getmetrics()
        pad = int(size * 0.8)
        rule_h = int(size * 0.9) if spec.get("rule") else 0
        w, h = int(tw + 2 * pad), int(asc + desc + 2 * pad + rule_h)
        txt = Image.new("L", (w, h), 0)
        d = ImageDraw.Draw(txt)
        x = pad
        for c, cw in zip(chars, widths):
            d.text((x, pad), c, font=font, fill=255)
            x += cw + tr
        # ombre douce pour la lisibilité sur carrosserie blanche
        shadow = txt.filter(ImageFilter.GaussianBlur(size * 0.35)).point(lambda v: int(min(255, v * 1.6) * 0.55))
        img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        img.putalpha(shadow)
        white = Image.new("RGBA", (w, h), (255, 255, 255, 0)); white.putalpha(txt)
        self.img = Image.alpha_composite(img, white)
        self.rule = None
        if rule_h:
            self.rule = (pad + asc + desc + int(size * 0.45), max(3, int(size * 0.06)), min(tw, 0.28 * W))
        self.w, self.h, self.pad = w, h, pad
        self.cx, self.cy = W // 2, int(spec["y"] * H)
        self.spec, self.size, self.W = spec, size, W

    def draw(self, frame, t):
        s = self.spec
        if t < s["t_in"] or (s["t_out"] is not None and t > s["t_out"] + 0.5): return
        a = ease_out((t - s["t_in"]) / s.get("fin", 0.8))
        dy = (1 - a) * self.size * (0.15 if s["style"] == "spec" else 0.45)
        if s["t_out"] is not None and t > s["t_out"]:
            k = ease_in_out((t - s["t_out"]) / 0.45); a *= (1 - k); dy -= k * self.size * 0.25
        a *= self.max_a
        if a <= 0.003: return
        spr = self.img.copy()
        spr.putalpha(spr.getchannel("A").point(lambda v: int(v * a)))
        if self.rule:
            ry, rh, rw = self.rule
            grow = ease_out((t - s["t_in"] - 0.25) / 0.9) * rw
            if grow > 1:
                rd = ImageDraw.Draw(spr)
                x0 = self.w / 2 - grow / 2
                col = ACCENT + (int(255 * a),)
                rd.rectangle([x0, ry, x0 + grow, ry + rh], fill=col)
        frame.alpha_composite(spr, (self.cx - self.w // 2, int(self.cy - self.h / 2 + dy)))

# ---------------------------------------------------------------- arrière-plans de référence (animatique)
LW, LH = 540, 960
YY, XX = np.mgrid[0:LH, 0:LW].astype(np.float32)
XX /= LW; YY /= LH
VIGN = np.clip(1.15 - 0.9 * ((XX - 0.5) ** 2 * 1.4 + (YY - 0.5) ** 2), 0, 1)[..., None]
RNG = np.random.default_rng(7)
STREAKS = [dict(y=RNG.uniform(0.33, 0.72), sp=RNG.uniform(0.6, 2.2), ph=RNG.uniform(0, 3),
                ln=RNG.uniform(0.15, 0.55), w=RNG.uniform(0.0015, 0.004),
                col=[(1.0, 0.72, 0.35), (1.0, 0.95, 0.9), (0.95, 0.15, 0.12), (0.5, 0.7, 1.0)][RNG.integers(0, 4)])
           for _ in range(46)]
BOKEH = [dict(x=RNG.uniform(0, 1), y=RNG.uniform(0.05, 0.5), r=RNG.uniform(0.01, 0.04), sp=RNG.uniform(0.01, 0.05),
              col=[(1.0, 0.75, 0.4), (0.6, 0.75, 1.0), (1, 1, 1)][RNG.integers(0, 3)], a=RNG.uniform(0.15, 0.5))
         for _ in range(40)]

def g(v, s): return np.exp(-(v / s) ** 2)

def bg_scene1(t):
    img = np.zeros((LH, LW, 3), np.float32)
    # ambiance bleu nuit qui se révèle
    amb = ease_in_out((t - 2.2) / 3.0)
    img += amb * np.stack([0.02 + 0.05 * (1 - YY), 0.03 + 0.07 * (1 - YY), 0.06 + 0.12 * (1 - YY)], -1)
    # signature lumineuse LED : allumage séquentiel du centre vers l'extérieur
    on = ease_out((t - 0.8) / 1.2)
    zoom = 1 + 0.06 * t / 6
    yb = 0.52
    for side in (-1, 1):
        x_in, x_out = 0.5 + side * 0.07 * zoom, 0.5 + side * 0.40 * zoom
        lo, hi = min(x_in, x_out), max(x_in, x_out)
        reach = x_in + side * (abs(x_out - x_in) * on)
        lo2, hi2 = (x_in, reach) if side > 0 else (reach, x_in)
        sm = lambda v: 1 / (1 + np.exp(np.clip(-v / 0.006, -60, 60)))
        mask = sm(XX - lo2) * sm(hi2 - XX) if hi2 > lo2 else np.zeros_like(XX)
        bmask = sm((XX - lo2) * 0.25) * sm((hi2 - XX) * 0.25) if hi2 > lo2 else np.zeros_like(XX)
        seg = 0.75 + 0.25 * (np.sin(XX * 220) > -0.6)
        tilt = yb + 0.025 * ((XX - 0.5) * side) * side * 1.0 * np.abs(XX - 0.5) * 8
        core = g(YY - tilt, 0.0035) * mask * seg
        bloom = g(YY - tilt, 0.03) * bmask * 0.35
        refl = g(YY - (2 * 0.62 - tilt), 0.02) * bmask * 0.12 * on  # reflet au sol
        lum = (core + bloom + refl)[..., None]
        img += lum * np.array([0.92, 0.97, 1.0], np.float32)
    # éclat anamorphique à l'allumage complet
    fl = g(t - 2.0, 0.35)
    img += (fl * 0.5 * g(YY - yb, 0.006) * g(XX - 0.5, 0.6))[..., None] * np.array([0.6, 0.8, 1.0], np.float32)
    return img

def bg_scene2(t):
    lt = t - 6.0
    base = 0.05 + 0.10 * g(YY - 0.0, 0.45)  # boîte à lumière zénithale
    img = np.stack([base, base * 1.02, base * 1.06], -1)
    for k in range(3):  # reflets qui balaient la carrosserie (orbite caméra)
        p = (lt - k * 2.3) / 2.3
        if -0.2 < p < 1.2:
            pos = -0.4 + 1.8 * p
            band = g((XX + 0.55 * YY) - pos - 0.3, 0.06) * g(YY - 0.55, 0.28)
            img += (band * 0.55)[..., None]
    img += (g(YY - 0.64, 0.004) * 0.25)[..., None]  # ligne de sol brillant
    return img

def bg_scene3(t):
    lt = t - 13.0
    img = np.stack([0.01 + 0.05 * (1 - YY), 0.015 + 0.06 * (1 - YY), 0.04 + 0.12 * (1 - YY)], -1).astype(np.float32)
    for b in BOKEH:  # lumières urbaines lointaines (parallaxe lente)
        x = (b["x"] - b["sp"] * lt) % 1.2 - 0.1
        rp = b["r"] * LW * 1.3
        cx, cy = x * LW, b["y"] * LH
        x0, x1 = int(max(0, cx - rp)), int(min(LW, cx + rp + 1))
        y0, y1 = int(max(0, cy - rp)), int(min(LH, cy + rp + 1))
        if x1 <= x0 or y1 <= y0: continue
        d = np.sqrt((XX[y0:y1, x0:x1] * LW - cx) ** 2 + (YY[y0:y1, x0:x1] * LH - cy) ** 2) / (b["r"] * LW)
        img[y0:y1, x0:x1] += (np.clip(1.2 - d, 0, 1) * b["a"])[..., None] * np.array(b["col"], np.float32)
    shake = 0.002 * math.sin(lt * 37) + 0.0015 * math.sin(lt * 23)
    for s in STREAKS:  # traînées lumineuses à vitesse élevée
        y = s["y"] + shake
        r0, r1 = int(max(0, (y - 0.03) * LH)), int(min(LH, (y + 0.03) * LH))
        head = 1.3 - ((s["ph"] + s["sp"] * lt * 1.6) % 2.6)
        sub = XX[r0:r1]
        trail = np.clip(1 - (sub - head) / s["ln"], 0, 1) * (sub >= head)
        img[r0:r1] += (trail * g(YY[r0:r1] - y, s["w"]) * 1.4)[..., None] * np.array(s["col"], np.float32)
    img += (g(YY - 0.78, 0.05) * 0.06)[..., None]  # bitume mouillé
    return img

def bg_scene4(t):
    lt = t - 20.0
    z = 1 + 0.08 * lt / 7  # lent travelling avant
    xs = (XX - 0.5) / z + 0.5
    slats = np.clip((np.sin(xs * 2 * math.pi * 7) - 0.45) * 4, 0, 1) * np.clip((0.6 - YY) * 40, 0, 1) * np.clip((YY - 0.05) * 40, 0, 1)
    facade = slats * (0.18 + 0.1 * g(YY - 0.3, 0.3))
    img = np.stack([0.025 + facade * 1.0, 0.022 + facade * 0.82, 0.02 + facade * 0.6], -1)
    img += np.stack([facade[::-1] * 0.25 * (YY > 0.62)] * 3, -1) * np.array([1, 0.82, 0.6], np.float32)  # reflet
    img += (g(YY - 0.61, 0.003) * 0.35)[..., None]
    fl = g(lt - 1.8, 0.5)  # éclat de révélation
    img += (fl * 0.8 * g(YY - 0.5, 0.004) * g(XX - 0.5, 0.5))[..., None] * np.array([0.6, 0.8, 1.0], np.float32)
    return img

BG = [bg_scene1, bg_scene2, bg_scene3, bg_scene4]

def procedural(i, t, W, H, label):
    img = BG[i](t) * VIGN
    img += RNG.normal(0, 0.008, img.shape).astype(np.float32)  # grain
    arr = (np.clip(img, 0, 1) ** (1 / 1.1) * 255).astype(np.uint8)
    im = Image.fromarray(arr).resize((W, H), Image.BICUBIC)
    if label:
        d = ImageDraw.Draw(im)
        f = ImageFont.truetype(font_path("InterDisplay-Medium.otf"), int(W * 0.016))
        names = ["SCÈNE 1 — LE RÉVEIL", "SCÈNE 2 — LE DESIGN", "SCÈNE 3 — LA CONDUITE", "SCÈNE 4 — LA RÉVÉLATION"]
        d.text((int(W * 0.04), int(H * 0.025)), f"ANIMATIQUE · {names[i]} · PLAN VÉHICULE À INSÉRER",
               font=f, fill=(150, 150, 150))
    return im

# ---------------------------------------------------------------- rushes
class Rush:
    """Décode un plan, recadré 9:16 'cover', 30 i/s ; répète la dernière image si trop court."""
    def __init__(self, path, start, dur, W, H):
        self.W, self.H, self.start, self.last = W, H, start, None
        vf = (f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},"
              f"fps={FPS},eq=contrast=1.04:saturation=0.96,vignette=PI/5")
        cmd = ["ffmpeg", "-v", "error", "-i", path, "-t", f"{dur:.3f}", "-vf", vf, "-an",
               "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
        self.p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
        self.n = 0
    def frame_at(self, t):
        want = int(round((t - self.start) * FPS))
        while self.n <= want:
            buf = self.p.stdout.read(self.W * self.H * 3)
            if len(buf) < self.W * self.H * 3: break
            self.last = Image.fromarray(np.frombuffer(buf, np.uint8).reshape(self.H, self.W, 3))
            self.n += 1
        return self.last

def find_rush(d, name):
    if not d: return None
    for ext in (".mp4", ".mov", ".m4v", ".webm"):
        p = os.path.join(d, name + ext)
        if os.path.exists(p): return p
    return None

# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["animatic", "final", "overlay", "photos"])
    ap.add_argument("--rushes")
    ap.add_argument("--scale", type=float, default=1.0)
    ap.add_argument("--out")
    ap.add_argument("--no-labels", action="store_true")
    ap.add_argument("--audio", default=os.path.join(HERE, "output", "musique_rs3.wav"))
    a = ap.parse_args()
    W, H = int(W4K * a.scale) // 2 * 2, int(H4K * a.scale) // 2 * 2
    os.makedirs(os.path.join(HERE, "output"), exist_ok=True)
    suffix = "4K" if a.scale == 1 else f"{W}x{H}"
    out = a.out or os.path.join(HERE, "output", {"animatic": f"animatique_rs3_{suffix}.mp4",
                                                  "final": f"pub_audi_rs3_{suffix}.mp4",
                                                  "photos": f"pub_audi_rs3_photos_{suffix}.mp4",
                                                  "overlay": f"habillage_typo_{suffix}.mov"}[a.mode])
    if a.mode != "overlay" and not os.path.exists(a.audio):
        subprocess.check_call([sys.executable, os.path.join(HERE, "music.py"), a.audio])

    sprites = [Sprite(s, W, H) for s in TEXTS]
    rushes = {}
    if a.mode == "final":
        for i, (name, s0, s1) in enumerate(SCENES):
            p = find_rush(a.rushes, name)
            if p:
                st = max(0.0, s0 - XF)
                rushes[i] = Rush(p, st, min(DURATION, s1 + XF) - st + 0.1, W, H)
                print(f"  {name}: {p}")
            else:
                print(f"  {name}: plan absent -> arrière-plan de référence")

    if a.mode == "overlay":
        enc = ["-c:v", "qtrle", "-pix_fmt", "argb"]
        pix = "rgba"
    else:
        enc = ["-i", a.audio, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow", "-crf", "16",
               "-pix_fmt", "yuv420p", "-profile:v", "high", "-c:a", "aac", "-b:a", "320k",
               "-movflags", "+faststart", "-shortest"]
        pix = "rgb24"
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", pix, "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-"] + enc + [out]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    label = a.mode == "animatic" and not a.no_labels
    photo_edit = None
    if a.mode == "photos":
        from photos import PhotoEdit
        photo_edit = PhotoEdit(W, H)

    def bg(i, t):
        if i in rushes:
            f = rushes[i].frame_at(t)
            if f is not None: return f
        return procedural(i, t, W, H, label and i not in rushes)

    nfr = int(DURATION * FPS)
    for n in range(nfr):
        t = n / FPS
        if a.mode == "overlay":
            frame = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        elif photo_edit:
            frame = photo_edit.frame(t).convert("RGBA")
        else:
            cur = [i for i, (_, s0, s1) in enumerate(SCENES) if s0 - XF <= t < s1 + XF]
            base = bg(cur[0], t)
            if len(cur) > 1:  # fondu enchaîné
                k = ease_in_out((t - (SCENES[cur[1]][1] - XF)) / (2 * XF))
                base = Image.blend(base, bg(cur[1], t), k)
            frame = base.convert("RGBA")
        for s in sprites: s.draw(frame, t)
        if a.mode != "overlay":
            fb = ease_in_out((t - FADE_TO_BLACK[0]) / (FADE_TO_BLACK[1] - FADE_TO_BLACK[0] - 0.15))
            if fb > 0: frame = Image.blend(frame, Image.new("RGBA", (W, H), (0, 0, 0, 255)), fb)
            frame = frame.convert("RGB")
        ff.stdin.write(frame.tobytes())
        if n % 60 == 0: print(f"  {t:5.1f}s / {DURATION:.0f}s", flush=True)
    ff.stdin.close(); ff.wait()
    print("OK ->", out)

if __name__ == "__main__":
    main()
