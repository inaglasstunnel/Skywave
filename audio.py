#!/usr/bin/env python3
"""Skywave — audio.

Two things here are real physics rather than sound design:

  * The guy-wire tone is an aeolian tone from vortex shedding.
    Strouhal:  f = St * V / D,  St ~= 0.2 for a cylinder.
    A 3/4" guy (D = 0.019 m) in a 10-17 m/s wind sings 105-180 Hz,
    and the pitch tracks the gusts because V is in the numerator.

  * The band is simulated skywave: several distant stations on one
    frequency, each with its own slow selective-fading cycle, plus
    heterodyne whistles from carriers a few hundred Hz apart.
"""
import os, subprocess
import numpy as np
from scipy.signal import butter, lfilter, sosfilt
from scipy.io import wavfile

SR = 32000
OUT = "game/audio"
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(23)

def t_of(dur): return np.linspace(0, dur, int(SR*dur), endpoint=False)

def bp(x, lo, hi, order=4):
    sos = butter(order, [lo/(SR/2), hi/(SR/2)], btype="band", output="sos")
    return sosfilt(sos, x)

def lp(x, hi, order=4):
    sos = butter(order, hi/(SR/2), btype="low", output="sos")
    return sosfilt(sos, x)

def hp(x, lo, order=4):
    sos = butter(order, lo/(SR/2), btype="high", output="sos")
    return sosfilt(sos, x)

def norm(x, peak=0.9):
    return x * (peak / (np.max(np.abs(x)) + 1e-9))

def fade(x, ms=60):
    n = int(SR*ms/1000)
    if len(x) > 2*n:
        x[:n] *= np.linspace(0, 1, n)
        x[-n:] *= np.linspace(1, 0, n)
    return x

def loopable(x, ms=400):
    """Crossfade the tail over the head so the file loops without a seam."""
    n = int(SR*ms/1000)
    if len(x) < 3*n: return x
    head, tail = x[:n].copy(), x[-n:].copy()
    r = np.linspace(0, 1, n)
    x = x[:-n]
    x[:n] = head*r + tail*(1-r)
    return x

def save(x, name, bitrate="96k", peak=0.9, loop=False):
    x = norm(np.asarray(x, dtype=float), peak)
    if loop: x = loopable(x)
    else:    x = fade(x)
    wav = f"{OUT}/{name}.wav"
    wavfile.write(wav, SR, (x*32767).astype(np.int16))
    ogg = f"{OUT}/{name}.ogg"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav,
                    "-c:a", "libvorbis", "-b:a", bitrate, ogg], check=True)
    os.remove(wav)
    print(f"  {name}.ogg  {os.path.getsize(ogg)//1024} KB")

# =====================================================================
#  transmitter room: mains hum + harmonics + blower noise
# =====================================================================
def room_hum(dur=20.0, blower_rough=True):
    t = t_of(dur)
    sig = np.zeros_like(t)
    # 60 Hz and its harmonics — magnetics in a big plate transformer
    for h, a in ((1, 0.55), (2, 0.42), (3, 0.24), (4, 0.13), (6, 0.07), (8, 0.04)):
        drift = 1 + 0.0004*np.sin(2*np.pi*0.07*t + h)
        sig += a*np.sin(2*np.pi*60*h*drift*t + rng.random()*6.283)
    # blower: broadband air, band-limited, slow breathing
    air = rng.standard_normal(len(t))
    air = bp(air, 120, 5200)
    air *= 1 + 0.10*np.sin(2*np.pi*0.11*t)
    sig += 0.55*air
    # blower 2 "sounds rough": a low beating rumble
    if blower_rough:
        rough = np.sin(2*np.pi*23.5*t) * (0.5 + 0.5*np.sin(2*np.pi*0.9*t))
        sig += 0.09*lp(rough, 220)
    return sig*0.5

# =====================================================================
#  aeolian tone — vortex shedding off the guy wires
# =====================================================================
def aeolian(dur=24.0):
    t = t_of(dur)
    # gusting wind speed, m/s
    V = 12.0 + 3.4*np.sin(2*np.pi*0.045*t) + 1.7*np.sin(2*np.pi*0.017*t + 1.1)
    V += 0.9*lp(rng.standard_normal(len(t)), 0.7)*3
    V = np.clip(V, 7.0, 19.0)
    St = 0.2
    out = np.zeros_like(t)
    # three guys of slightly different diameter -> a small, unstable chord
    for D, amp in ((0.0191, 1.00), (0.0159, 0.62), (0.0222, 0.48)):
        f = St*V/D                                   # instantaneous Hz
        phase = 2*np.pi*np.cumsum(f)/SR
        tone = np.sin(phase)
        # shedding is not pure: amplitude wanders with the gusts
        env = 0.35 + 0.65*np.clip((V-7)/10, 0, 1)
        out += amp*tone*env
        out += 0.22*amp*np.sin(2*phase)*env          # slight 2nd harmonic
    # broadband wind over the grass and the building corners
    w = rng.standard_normal(len(t))
    w = bp(w, 60, 3000)
    w *= 0.55 + 0.45*np.clip((V-7)/10, 0, 1)
    return 0.30*out + 0.75*w

# =====================================================================
#  skywave: the graveyard channels after dark
# =====================================================================
def speech_like(dur, lo=320, hi=2900, rate=3.6, seed_shift=0.0):
    """Band-limited noise with a syllabic envelope: a voice you can't resolve."""
    t = t_of(dur)
    n = rng.standard_normal(len(t))
    n = bp(n, lo, hi)
    syl = 0.5 + 0.5*np.sin(2*np.pi*rate*t + seed_shift)
    syl = np.clip(syl, 0, 1)**1.6
    # phrase-level gaps: people stop talking
    phrase = 0.5 + 0.5*np.sin(2*np.pi*0.13*t + seed_shift*2)
    phrase = np.clip(phrase*1.4 - 0.2, 0, 1)
    return n*syl*phrase

def music_like(dur, root=196.0, seed_shift=0.0):
    """A few sustained partials — a hymn or a country tune, badly received."""
    t = t_of(dur)
    out = np.zeros_like(t)
    for k, a in ((1, 0.7), (1.25, 0.45), (1.5, 0.5), (2, 0.3)):
        out += a*np.sin(2*np.pi*root*k*t + seed_shift + rng.random())
    out *= 0.5 + 0.5*np.sin(2*np.pi*0.5*t + seed_shift)
    return bp(out, 200, 2600)*0.8

def fading(dur, rate, depth=0.95, phase=0.0):
    """Selective fading: slow, deep, and not quite periodic."""
    t = t_of(dur)
    f = 0.5 + 0.5*np.sin(2*np.pi*rate*t + phase)
    f *= 0.6 + 0.4*(0.5 + 0.5*np.sin(2*np.pi*rate*0.37*t + phase*1.7))
    return (1-depth) + depth*np.clip(f, 0, 1)**1.5

def atmospherics(dur, rate=9.0):
    """Static crashes — distant lightning, which is most of the AM band at night."""
    t = t_of(dur)
    out = np.zeros_like(t)
    n_pop = int(dur*rate)
    for _ in range(n_pop):
        i = rng.integers(0, len(t)-800)
        ln = rng.integers(60, 700)
        pop = rng.standard_normal(ln)*np.exp(-np.linspace(0, 9, ln))
        out[i:i+ln] += pop*rng.uniform(0.2, 1.0)
    return hp(out, 900)*0.5

def band(dur=26.0):
    t = t_of(dur)
    mix = np.zeros_like(t)
    # five distant stations, each fading on its own schedule
    stations = [
        ("speech", dict(rate=3.9, seed_shift=0.0), 0.052, 0.0,  0.95),
        ("music",  dict(root=196.0, seed_shift=1.2), 0.031, 2.0, 0.85),
        ("speech", dict(rate=3.1, lo=400, hi=2400, seed_shift=2.4), 0.071, 4.1, 0.90),
        ("music",  dict(root=246.9, seed_shift=0.4), 0.043, 1.0, 0.80),
        ("speech", dict(rate=4.4, lo=280, hi=3100, seed_shift=3.3), 0.024, 5.5, 0.92),
    ]
    for kind, kw, rate, ph, depth in stations:
        src = speech_like(dur, **kw) if kind == "speech" else music_like(dur, **kw)
        mix += src*fading(dur, rate, depth, ph)*rng.uniform(0.5, 1.0)
    # heterodynes: carriers a few hundred Hz apart beating against each other
    for f0, a, rate, ph in ((1000.0, 0.055, 0.038, 0.5), (612.0, 0.040, 0.026, 2.2),
                            (1720.0, 0.026, 0.055, 4.0)):
        mix += a*np.sin(2*np.pi*f0*t)*fading(dur, rate, 0.9, ph)
    mix += atmospherics(dur, 8.0)
    mix += 0.05*bp(rng.standard_normal(len(t)), 200, 4000)   # noise floor
    return bp(mix, 150, 4200)

# =====================================================================
#  our own carrier, with the thing underneath it
# =====================================================================
def carrier(dur=26.0):
    t = t_of(dur)
    # program audio: a quiet overnight music bed, heavily band-limited (AM)
    prog = music_like(dur, root=174.6, seed_shift=0.8)*0.5
    prog += speech_like(dur, 300, 2600, rate=3.4, seed_shift=1.9)*0.20
    prog = bp(prog, 180, 3400)
    # the thing: 11 s up, 11 s down, low, right at the bottom of the audio
    period = 22.0
    ph = 2*np.pi*t/period
    env = (0.5 - 0.5*np.cos(ph))**1.3
    low = np.sin(2*np.pi*67.0*t) + 0.5*np.sin(2*np.pi*134.0*t + 0.4)
    low += 0.3*np.sin(2*np.pi*33.5*t)
    thing = lp(low, 300)*env*0.30
    hiss = bp(rng.standard_normal(len(t)), 300, 5000)*0.035
    return prog*0.7 + thing + hiss

# =====================================================================
#  one-shots
# =====================================================================
def door():
    t = t_of(1.5)
    n = rng.standard_normal(len(t))
    body = lp(n, 700)*np.exp(-t*7)
    clunk = np.sin(2*np.pi*82*t)*np.exp(-t*11) + np.sin(2*np.pi*143*t)*np.exp(-t*15)
    squeal = bp(n, 1600, 3200)*np.exp(-t*3)*0.25*(t < 0.55)
    return body*0.8 + clunk*0.7 + squeal

def relay():
    t = t_of(1.9)
    out = np.zeros_like(t)
    for i, (delay, amp) in enumerate(((0.0, 1.0), (0.055, 0.7), (0.10, 0.45))):
        k = int(SR*delay)
        seg = t[:len(t)-k]
        clack = (np.sin(2*np.pi*128*seg)*np.exp(-seg*26) +
                 lp(rng.standard_normal(len(seg)), 2400)*np.exp(-seg*34))
        out[k:] += amp*clack
    ring = np.sin(2*np.pi*54*t)*np.exp(-t*3.4)*0.35     # the building notices
    return out*0.8 + ring

def mic_open():
    t = t_of(2.6)
    click = lp(rng.standard_normal(len(t)), 3000)*np.exp(-t*80)*0.5
    pre = bp(rng.standard_normal(len(t)), 200, 6000)*0.05
    hum = 0.02*np.sin(2*np.pi*60*t)
    return click + pre + hum

def phone_ring():
    t = t_of(6.0)
    tone = (np.sin(2*np.pi*440*t) + np.sin(2*np.pi*480*t))*0.5
    cad = ((t % 6.0) < 2.0).astype(float)
    cad = lp(cad, 40)
    return bp(tone*cad, 300, 3000)

def transmitter_off():
    dur = 7.0
    t = t_of(dur)
    # hum and blowers decaying, pitch falling as the machine spins down
    decay = np.exp(-t*0.55)
    spin = np.clip(1 - t/5.2, 0.06, 1)
    sig = np.zeros_like(t)
    for h, a in ((1, 0.6), (2, 0.4), (3, 0.2)):
        ph = 2*np.pi*np.cumsum(60*h*spin)/SR
        sig += a*np.sin(ph)
    air = bp(rng.standard_normal(len(t)), 120, 5200)*spin
    sig = (sig*0.5 + air*0.6)*decay
    # the contactor dropping out at the top
    k = relay()[:int(SR*1.9)]
    sig[:len(k)] += k*0.6
    return sig

def drive():
    dur = 14.0
    t = t_of(dur)
    rumble = lp(rng.standard_normal(len(t)), 180)*1.0
    road = bp(rng.standard_normal(len(t)), 200, 2600)*0.35
    road *= 1 + 0.12*np.sin(2*np.pi*0.23*t)
    eng = np.sin(2*np.pi*47*t)*0.10 + np.sin(2*np.pi*94*t)*0.05
    return rumble*0.8 + road + eng

def dawn_bed():
    dur = 30.0
    t = t_of(dur)
    out = np.zeros_like(t)
    for f, a, r in ((110.0, 0.5, 0.031), (164.8, 0.34, 0.019),
                    (220.0, 0.26, 0.043), (329.6, 0.14, 0.026)):
        out += a*np.sin(2*np.pi*f*t)*(0.45 + 0.55*np.sin(2*np.pi*r*t + f))
    air = bp(rng.standard_normal(len(t)), 300, 4000)*0.10
    # a last, very faint pass of the band, going away
    away = band(dur)*np.clip(1 - t/dur, 0, 1)**2*0.10
    return lp(out*0.5 + air + away, 5000)

# =====================================================================
print("rendering audio...")
save(room_hum(20.0),        "hum",     peak=0.55, loop=True)
save(aeolian(24.0),         "wind",    peak=0.80, loop=True)
save(band(26.0),            "band",    peak=0.85, loop=True)
save(carrier(26.0),         "carrier", peak=0.82, loop=True)
save(drive(),               "drive",   peak=0.70, loop=True)
save(dawn_bed(),            "dawn",    peak=0.62, loop=True)
save(door(),                "door",    peak=0.85)
save(relay(),               "relay",   peak=0.88)
save(mic_open(),            "mic",     peak=0.55)
save(phone_ring(),          "phone",   peak=0.70, loop=True)
save(transmitter_off(),     "off",     peak=0.85)
print("audio done")
