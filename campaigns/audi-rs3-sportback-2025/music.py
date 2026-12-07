#!/usr/bin/env python3
"""Musique instrumentale originale (synthèse procédurale) — 30 s, 120 BPM, La mineur.
Calée sur le montage : impacts aux changements de scène (6 s, 13 s), sur chaque carton noir (20-24 s) et sur la réapparition de la voiture (24,3 s).
Usage : python3 music.py sortie.wav
"""
import sys, wave
import numpy as np
from scipy import signal

SR = 48000
DUR = 30.0
N = int(SR * DUR)
BEAT = 0.5
rng = np.random.default_rng(3)
t_all = np.arange(N) / SR

def hz(m): return 440 * 2 ** ((m - 69) / 12)
def env_ad(n, a, d):
    e = np.ones(n); na = max(1, int(a * SR)); e[:na] = np.linspace(0, 1, na)
    e[na:] = np.exp(-np.arange(n - na) / (d * SR)); return e
def saw(f, n, detune=(0, -0.11, 0.09)):
    t = np.arange(n) / SR
    return sum(2 * ((t * f * 2 ** (c / 12) + rng.random()) % 1) - 1 for c in detune) / len(detune)
def lp(x, fc, order=2):
    sos = signal.butter(order, min(fc, SR * 0.45), "low", fs=SR, output="sos"); return signal.sosfilt(sos, x)
def hp(x, fc):
    sos = signal.butter(2, fc, "high", fs=SR, output="sos"); return signal.sosfilt(sos, x)
def sweep_lp(x, f0, f1):
    out = np.zeros_like(x); blk = 1024; zi = None
    for i in range(0, len(x), blk):
        fc = f0 * (f1 / f0) ** (i / len(x))
        b, a = signal.butter(2, min(fc, SR * 0.45), "low", fs=SR)
        if zi is None: zi = signal.lfilter_zi(b, a) * 0
        out[i:i + blk], zi = signal.lfilter(b, a, x[i:i + blk], zi=zi)
    return out
def place(buf, x, t, g=1.0):
    i = int(t * SR); j = min(len(buf), i + len(x)); buf[i:j] += g * x[:j - i]

L = np.zeros(N); R = np.zeros(N); REV = np.zeros(N)
def add(x, t, g=1.0, pan=0.0, rev=0.2):
    place(L, x, t, g * (1 - pan) ** 0.5 / 0.707 * 0.707); place(R, x, t, g * (1 + pan) ** 0.5 / 0.707 * 0.707)
    place(REV, x, t, g * rev)

def kick(g=1.0, d=0.35):
    n = int(0.6 * SR); t = np.arange(n) / SR
    f = 42 + 110 * np.exp(-t * 30); ph = 2 * np.pi * np.cumsum(f) / SR
    return g * np.tanh(1.6 * np.sin(ph) * np.exp(-t / d))
def impact(size=1.0):
    n = int(4 * SR); t = np.arange(n) / SR
    sub = np.sin(2 * np.pi * np.cumsum(30 + 60 * np.exp(-t * 6)) / SR) * np.exp(-t / (0.9 * size))
    nz = lp(rng.normal(0, 1, n), 1800) * np.exp(-t / 0.35) * 0.5
    return np.tanh(1.4 * (sub + nz))
def clap():
    n = int(0.3 * SR); t = np.arange(n) / SR
    x = signal.sosfilt(signal.butter(2, [900, 4000], "band", fs=SR, output="sos"), rng.normal(0, 1, n))
    e = np.exp(-t / 0.08); e[:int(0.03 * SR)] *= (np.sin(t[:int(0.03 * SR)] * 2 * np.pi * 100) > 0)
    return x * e
def hat(o=False):
    n = int((0.25 if o else 0.05) * SR); return hp(rng.normal(0, 1, n), 7000) * np.exp(-np.arange(n) / ((0.08 if o else 0.012) * SR))
def whoosh(dur, up=True):
    n = int(dur * SR); x = rng.normal(0, 1, n)
    x = sweep_lp(x, 300, 9000) if up else sweep_lp(x, 9000, 300)
    e = np.linspace(0, 1, n) ** 2 if up else np.linspace(1, 0, n) ** 2
    return x * e

# --- Scène 1 : nappe sombre qui s'ouvre, impacts à l'allumage des feux
drone_n = int(7 * SR)
drone = sum(saw(hz(m), drone_n) for m in (33, 45, 40)) / 3
drone = sweep_lp(drone, 120, 1400) * np.clip(np.arange(drone_n) / (2.5 * SR), 0, 1) * np.clip((drone_n - np.arange(drone_n)) / (1 * SR), 0, 1)
add(drone, 0.0, 0.35, rev=0.4)
add(impact(0.8), 0.8, 0.55, rev=0.5)
add(np.sin(2 * np.pi * hz(81) * np.arange(int(3 * SR)) / SR) * env_ad(int(3 * SR), 0.01, 0.9) * 0.4, 2.0, 0.25, pan=0.3, rev=0.8)  # « ping » cristallin LED
add(whoosh(1.6), 4.4, 0.25, rev=0.3)

# --- Scène 2 : arpège pulsé (doubles croches) + kick feutré
arp_notes = [57, 60, 64, 69, 64, 60, 57, 64]
prog = {6: 0, 8: 0, 10: -4, 12: -4}  # Am, Am, F, F (par mesure de 2 s)
for k in range(int(7 / 0.125)):
    t0 = 6 + k * 0.125
    sh = prog[6 + int((t0 - 6) // 2) * 2] if 6 + int((t0 - 6) // 2) * 2 in prog else 0
    n = int(0.2 * SR); m = arp_notes[k % 8] + sh
    note = lp(saw(hz(m), n), 900 + 2600 * (t0 - 6) / 7) * env_ad(n, 0.003, 0.07)
    add(note, t0, 0.16, pan=0.4 * np.sin(k), rev=0.35)
for b in range(14):
    add(kick(0.7, 0.25), 6 + b * BEAT, 0.45, rev=0.05)
add(impact(), 6.0, 0.6, rev=0.5)
pad_n = int(7.2 * SR)
pad = sum(saw(hz(m), pad_n, (0, -0.15, 0.15)) for m in (45, 52, 57, 60, 64)) / 5
add(lp(pad, 1500) * np.clip(np.arange(pad_n) / SR, 0, 1) * np.clip((pad_n - np.arange(pad_n)) / (0.6 * SR), 0, 1), 6.0, 0.18, rev=0.5)
add(whoosh(1.2), 11.8, 0.3)

# --- Scène 3 : conduite — rythmique pleine puissance
bass_roots = [33, 33, 29, 29, 36, 36, 31, 31]  # A, F, C, G
for k in range(28):
    t0 = 13 + k * 0.25
    root = bass_roots[(k // 4) % 8]
    n = int(0.24 * SR)
    b = lp(saw(hz(root + (12 if k % 2 else 0)), n, (0, -0.07)), 700) * env_ad(n, 0.004, 0.12)
    b += np.sin(2 * np.pi * hz(root) * np.arange(n) / SR) * env_ad(n, 0.004, 0.15)
    add(np.tanh(1.5 * b), t0, 0.32, rev=0.03)
for b in range(14):
    t0 = 13 + b * BEAT
    add(kick(1.0), t0, 0.75, rev=0.05)
    if b % 2: add(clap(), t0, 0.35, pan=0.05, rev=0.4)
    add(hat(), t0 + 0.25, 0.12, pan=0.35); add(hat(), t0 + 0.125, 0.06, pan=-0.35); add(hat(), t0 + 0.375, 0.06, pan=-0.35)
add(impact(), 13.0, 0.7, rev=0.5)
lead_n = int(7 * SR)
lead = sum(saw(hz(m), lead_n, (0, -0.12, 0.12)) for m in (57, 64, 69)) / 3
add(sweep_lp(lead, 500, 5000) * np.clip(np.arange(lead_n) / (0.4 * SR), 0, 1) * 0.6, 13.0, 0.12, rev=0.4)
# montée en régime (moteur stylisé) puis montée de tension
rev_n = int(1.4 * SR); tr = np.arange(rev_n) / SR
eng = np.sin(2 * np.pi * np.cumsum(55 + 140 * (tr / 1.4) ** 1.5) / SR * 1.0)
eng = lp(np.tanh(3 * eng) + 0.3 * rng.normal(0, 1, rev_n), 1200) * np.sin(np.pi * tr / 1.4) ** 0.5
add(eng, 13.2, 0.22, rev=0.1)
add(whoosh(2.0), 18.0, 0.4, rev=0.4)
riser_n = int(2 * SR); tr = np.arange(riser_n) / SR
add(np.sin(2 * np.pi * np.cumsum(hz(57) * 2 ** (tr * 1.0)) / SR) * (tr / 2) ** 2, 18.0, 0.15, rev=0.6)

# --- Scène 4a : cartons noirs — sobre : un coup grave + une note par carton, nappe sourde
drone_n = int(4.6 * SR)
dr = sum(saw(hz(m), drone_n) for m in (33, 40)) / 2
dr = lp(dr, 380) * np.clip(np.arange(drone_n) / (0.3 * SR), 0, 1) * np.clip((drone_n - np.arange(drone_n)) / (0.6 * SR), 0, 1)
add(dr, 20.0, 0.28, rev=0.3)
for tc, note in ((20.15, 81), (21.55, 84), (22.95, 88)):
    add(kick(0.9, 0.5), tc, 0.55, rev=0.25)
    n = int(2.5 * SR)
    add(np.sin(2 * np.pi * hz(note) * np.arange(n) / SR) * env_ad(n, 0.005, 0.8), tc, 0.16, pan=0.15, rev=0.9)
add(whoosh(0.9), 23.4, 0.22, rev=0.4)

# --- Scène 4b : la voiture réapparaît — impact, accord ample, fin en douceur
add(impact(1.4), 24.3, 0.75, rev=0.7)
pad_n = int(5.7 * SR)
chord = sum(saw(hz(m), pad_n, (0, -0.13, 0.13)) for m in (41, 53, 57, 60, 64, 72)) / 6
fade = np.clip(np.arange(pad_n) / (0.8 * SR), 0, 1) * np.clip((pad_n - np.arange(pad_n)) / (2.2 * SR), 0, 1)
add(sweep_lp(chord, 2500, 900) * fade, 24.3, 0.24, rev=0.6)
add(np.sin(2 * np.pi * hz(81) * np.arange(int(4 * SR)) / SR) * env_ad(int(4 * SR), 0.01, 1.4), 25.2, 0.16, pan=-0.2, rev=0.9)
add(np.sin(2 * np.pi * hz(88) * np.arange(int(3.5 * SR)) / SR) * env_ad(int(3.5 * SR), 0.01, 1.2), 27.0, 0.11, pan=0.2, rev=0.9)

# --- réverbération (convolution IR synthétique), mastering
ir_n = int(2.8 * SR); ti = np.arange(ir_n) / SR
irL = rng.normal(0, 1, ir_n) * np.exp(-ti / 0.7); irR = rng.normal(0, 1, ir_n) * np.exp(-ti / 0.7)
irL, irR = lp(irL, 6000), lp(irR, 6000)
wet = hp(REV, 200)
L += signal.fftconvolve(wet, irL)[:N] * 0.06; R += signal.fftconvolve(wet, irR)[:N] * 0.06
mix = np.stack([L, R], 1)
mix *= np.clip((DUR - t_all) / 0.8, 0, 1)[:, None]  # fin en douceur
mix = np.tanh(mix / np.max(np.abs(mix)) * 1.6) / np.tanh(1.6) * 0.71  # saturation douce, crête -1 dBFS
out = sys.argv[1] if len(sys.argv) > 1 else "musique_rs3.wav"
with wave.open(out, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype("<i2").tobytes())
print("OK ->", out)
