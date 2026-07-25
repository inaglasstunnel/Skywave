#!/usr/bin/env python3
"""Skywave — procedural art. Near-black plains night; the only light is
instruments, a desk lamp, and a beacon."""
import os, math, json, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

W, H = 1280, 720
OUT = "game/images"
os.makedirs(OUT, exist_ok=True)
random.seed(70)

FONT_DIR = "/usr/share/fonts/truetype/google-fonts"
def font(name, size):
    for cand in (name, f"{FONT_DIR}/{name}", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if os.path.exists(cand):
            try: return ImageFont.truetype(cand, size)
            except Exception: pass
    return ImageFont.load_default()

MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
SERIF = "Lora-Variable.ttf"
SANS = "Poppins-SemiBold.ttf"

# ---------- palette ----------
NIGHT   = (10, 12, 16)
NIGHT2  = (16, 19, 25)
STEEL   = (36, 41, 49)
DUST    = (58, 62, 68)
GLOW    = (126, 208, 190)     # meter lamp, cyan-green
AMBER   = (232, 163, 74)      # desk lamp
RED     = (196, 54, 43)       # beacon
PAPER   = (196, 186, 166)
INK     = (36, 32, 28)

def canvas(c=NIGHT):
    return Image.new("RGB", (W, H), c)

def grain(img, amount=8):
    n = Image.effect_noise((W, H), amount).convert("L")
    return ImageChops.overlay(img, Image.merge("RGB", (n, n, n))).convert("RGB")

def vignette(img, strength=0.85, soft=340):
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    d.ellipse([-W*0.30, -H*0.42, W*1.30, H*1.42], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(soft))
    black = Image.new("RGB", (W, H), (0, 0, 0))
    return Image.blend(black, img, 1.0).point(lambda x: x) if False else \
           Image.composite(img, Image.blend(img, black, strength), m)

def glow_blob(img, x, y, r, color, power=1.0):
    """Additive radial light."""
    layer = Image.new("RGB", (W, H), (0, 0, 0))
    d = ImageDraw.Draw(layer)
    steps = 26
    for i in range(steps, 0, -1):
        f = i / steps
        rr = r * f
        a = (1 - f) ** 2 * power
        d.ellipse([x-rr, y-rr, x+rr, y+rr],
                  fill=(int(color[0]*a), int(color[1]*a), int(color[2]*a)))
    layer = layer.filter(ImageFilter.GaussianBlur(r*0.16))
    return ImageChops.add(img, layer)

def finish(img, vig=0.85, gr=8):
    img = vignette(img, vig)
    img = grain(img, gr)
    return img

def save(img, name):
    img.save(f"{OUT}/{name}.png")
    print(f"  {name}.png")

# =====================================================================
#  analog meter
# =====================================================================
def draw_meter(d, cx, cy, r, label, frac, ticks=11, face=(22, 26, 32), lamp=True, needle=True):
    """A round panel meter. frac 0..1 along a 240-degree arc."""
    # bezel
    d.ellipse([cx-r-8, cy-r-8, cx+r+8, cy+r+8], fill=(26, 29, 35), outline=(52, 58, 66), width=3)
    d.ellipse([cx-r, cy-r, cx+r, cy+r], fill=face)
    a0, a1 = 150, 390          # degrees
    # scale arc
    d.arc([cx-r*0.78, cy-r*0.78, cx+r*0.78, cy+r*0.78], a0, a1, fill=(150, 172, 168), width=3)
    for i in range(ticks):
        t = i / (ticks - 1)
        ang = math.radians(a0 + (a1 - a0) * t)
        long = (i % 5 == 0)
        r1 = r * (0.62 if long else 0.70)
        r2 = r * 0.78
        d.line([cx + r1*math.cos(ang), cy + r1*math.sin(ang),
                cx + r2*math.cos(ang), cy + r2*math.sin(ang)],
               fill=(178, 200, 194) if long else (110, 128, 124), width=3 if long else 2)
    # red zone at the top of the scale
    d.arc([cx-r*0.78, cy-r*0.78, cx+r*0.78, cy+r*0.78],
          a0 + (a1-a0)*0.86, a1, fill=(150, 52, 44), width=4)
    # needle
    if not needle:
        d.ellipse([cx-6, cy-6, cx+6, cy+6], fill=(200, 210, 208))
        f = font(MONO, 17)
        tw = d.textlength(label, font=f)
        d.text((cx - tw/2, cy + r*0.30), label, font=f, fill=(140, 168, 162))
        return
    ang = math.radians(a0 + (a1 - a0) * frac)
    nx, ny = cx + r*0.66*math.cos(ang), cy + r*0.66*math.sin(ang)
    d.line([cx, cy, nx, ny], fill=(228, 236, 232), width=3)
    d.ellipse([cx-6, cy-6, cx+6, cy+6], fill=(200, 210, 208))
    # label
    f = font(MONO, 17)
    tw = d.textlength(label, font=f)
    d.text((cx - tw/2, cy + r*0.30), label, font=f, fill=(140, 168, 162))

def meter_glass(img, cx, cy, r):
    """Faint curved highlight across the glass."""
    layer = Image.new("RGB", (W, H), (0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.pieslice([cx-r, cy-r, cx+r, cy+r], 186, 250, fill=(22, 26, 30))
    layer = layer.filter(ImageFilter.GaussianBlur(9))
    return ImageChops.add(img, layer)

# =====================================================================
#  backgrounds
# =====================================================================
def horizon(img, y, col_sky_top, col_sky_bot, col_ground):
    d = ImageDraw.Draw(img)
    for i in range(y):
        t = i / max(1, y)
        c = tuple(int(col_sky_top[k] + (col_sky_bot[k]-col_sky_top[k])*t) for k in range(3))
        d.line([(0, i), (W, i)], fill=c)
    d.rectangle([0, y, W, H], fill=col_ground)
    return img

def add_stars(img, n=170, ymax=380):
    d = ImageDraw.Draw(img)
    for _ in range(n):
        x, y = random.randrange(W), random.randrange(ymax)
        b = random.randint(40, 130)
        d.point((x, y), fill=(b, b, int(b*1.05)))
    return img

def tower_shape(d, x, base_y, top_y, halfw_base, halfw_top, col, lattice=True):
    """Lattice mast: two rails + X bracing."""
    n = 26
    pts = []
    for i in range(n+1):
        t = i/n
        y = base_y + (top_y - base_y)*t
        hw = halfw_base + (halfw_top - halfw_base)*t
        pts.append((y, hw))
    for i in range(n):
        y0, h0 = pts[i]; y1, h1 = pts[i+1]
        d.line([x-h0, y0, x-h1, y1], fill=col, width=2)
        d.line([x+h0, y0, x+h1, y1], fill=col, width=2)
        if lattice:
            d.line([x-h0, y0, x+h1, y1], fill=col, width=1)
            d.line([x+h0, y0, x-h1, y1], fill=col, width=1)
            d.line([x-h1, y1, x+h1, y1], fill=col, width=1)

# ---- title ----
def bg_title():
    img = canvas(NIGHT)
    img = horizon(img, 560, (7, 9, 14), (17, 21, 30), (6, 7, 10))
    img = add_stars(img, 200, 520)
    d = ImageDraw.Draw(img)
    for x, s in ((300, 0.55), (640, 1.0), (980, 0.55)):
        top = 560 - int(300*s)
        tower_shape(d, x, 560, top, int(16*s), int(5*s), (24, 27, 33))
    img = glow_blob(img, 640, 260, 26, RED, 0.9)
    img = glow_blob(img, 300, 392, 15, RED, 0.5)
    img = glow_blob(img, 980, 392, 15, RED, 0.5)
    d = ImageDraw.Draw(img)
    d.ellipse([637, 257, 643, 263], fill=(255, 120, 100))
    return finish(img, 0.9)

# ---- road ----
def bg_road():
    img = canvas((6, 7, 10))
    img = horizon(img, 430, (6, 8, 13), (14, 17, 24), (5, 6, 8))
    img = add_stars(img, 130, 400)
    d = ImageDraw.Draw(img)
    # headlight cone
    layer = Image.new("RGB", (W, H), (0, 0, 0))
    dl = ImageDraw.Draw(layer)
    dl.polygon([(560, 430), (720, 430), (1010, 720), (270, 720)], fill=(46, 42, 33))
    layer = layer.filter(ImageFilter.GaussianBlur(52))
    img = ImageChops.add(img, layer)
    d = ImageDraw.Draw(img)
    for i in range(9):                       # centre line dashes
        y = 470 + i*i*3.4 + i*8
        h = 5 + i*2.0
        w = 2 + i*0.9
        d.rectangle([640-w, y, 640+w, y+h], fill=(96, 92, 74))
    for x, s in ((252, 0.30), (300, 0.26)):  # distant towers
        img = glow_blob(img, x, 372, 8, RED, 0.5)
    return finish(img, 0.92)

# ---- lot ----
def bg_lot():
    img = canvas((6, 7, 11))
    img = horizon(img, 600, (6, 8, 13), (13, 16, 23), (5, 6, 9))
    img = add_stars(img, 150, 540)
    d = ImageDraw.Draw(img)
    for x, s in ((250, 1.0), (640, 1.0), (1030, 1.0)):
        tower_shape(d, x, 600, 90, 20, 6, (22, 25, 31))
    for x in (250, 640, 1030):
        img = glow_blob(img, x, 96, 22, RED, 0.85)
        img = glow_blob(img, x, 330, 12, RED, 0.42)
    d = ImageDraw.Draw(img)
    for x in (250, 640, 1030):
        d.ellipse([x-3, 93, x+3, 99], fill=(255, 130, 110))
    # building
    d.rectangle([520, 560, 760, 640], fill=(15, 17, 21), outline=(30, 34, 40))
    img = glow_blob(img, 700, 596, 40, AMBER, 0.5)
    d = ImageDraw.Draw(img)
    d.rectangle([690, 586, 706, 606], fill=(120, 88, 44))
    return finish(img, 0.9)

# ---- transmitter room ----
def _room(dim=False):
    base = (11, 13, 17) if not dim else (8, 9, 12)
    img = canvas(base)
    d = ImageDraw.Draw(img)
    # equipment racks
    for i, x in enumerate((90, 330, 570)):
        d.rectangle([x, 120, x+200, 660], fill=(17, 20, 25), outline=(34, 38, 45), width=2)
        for j in range(7):
            y = 150 + j*68
            d.rectangle([x+14, y, x+186, y+50], fill=(21, 24, 30), outline=(38, 43, 50))
            if (i + j) % 3 == 0:
                d.ellipse([x+160, y+18, x+172, y+30], fill=(48, 110, 96))
    # big transmitter cabinet on the right
    d.rectangle([820, 90, 1200, 690], fill=(15, 18, 23), outline=(38, 43, 52), width=3)
    d.rectangle([850, 130, 1170, 300], fill=(12, 14, 18), outline=(34, 39, 46), width=2)
    # two meters on the cabinet
    for cx in (940, 1080):
        draw_meter(d, cx, 214, 62, "", 0.62)
    for cx in (940, 1080):
        img = glow_blob(img, cx, 214, 78, GLOW, 0.30 if not dim else 0.22)
        img = meter_glass(img, cx, 214, 62)
    d = ImageDraw.Draw(img)
    # blower grilles
    for gy in (420, 520):
        d.rectangle([870, gy, 1150, gy+66], fill=(13, 15, 19), outline=(31, 35, 42))
        for k in range(14):
            gx = 880 + k*19
            d.line([gx, gy+6, gx, gy+60], fill=(26, 30, 36), width=3)
    # a couple of pilot lamps
    for lx, lc in ((870, (60, 130, 110)), (900, (150, 60, 48))):
        img = glow_blob(img, lx, 110, 16, lc, 0.55)
    img = glow_blob(img, 260, 300, 220, GLOW, 0.10 if not dim else 0.05)
    return finish(img, 0.9 if not dim else 0.95)

def bg_room():     return _room(False)
def bg_room_dim(): return _room(True)

# ---- desk ----
def bg_desk():
    img = canvas((9, 10, 14))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 470, W, H], fill=(19, 17, 15))     # desktop
    d.rectangle([0, 462, W, 476], fill=(30, 27, 23))
    img = glow_blob(img, 430, 430, 300, AMBER, 0.42)   # lamp pool
    d = ImageDraw.Draw(img)
    # open log book
    d.polygon([(250, 500), (760, 486), (800, 690), (206, 700)], fill=(150, 141, 122))
    d.line([(505, 493), (503, 695)], fill=(120, 110, 94), width=3)
    fr = font(MONO, 13)
    for i in range(9):                                  # ruled lines + faint entries
        y = 520 + i*19
        d.line([(270, y), (490, y-2)], fill=(126, 118, 102), width=1)
        d.line([(520, y-1), (780, y-3)], fill=(126, 118, 102), width=1)
        if i < 7:
            d.text((276, y-14), f"{20+i:02d}00   4.15   1.02   8.6", font=fr, fill=(64, 58, 48))
    # phone, face down
    d.rounded_rectangle([880, 540, 1060, 630], 14, fill=(14, 15, 18), outline=(40, 44, 50), width=2)
    # pen
    d.line([(820, 500), (868, 560)], fill=(46, 44, 40), width=6)
    return finish(img, 0.88)

# ---- the instrument panel (hero image) ----
METERS = {   # name -> (cx, cy, r)  — exported for clickable hotspots
    "plate":  (250, 210, 96),
    "common": (520, 210, 96),
    "ratio":  (790, 210, 96),
    "phase":  (355, 500, 120),
    "listen": (900, 500, 150),
}
def bg_panel():
    img = canvas((10, 12, 15))
    d = ImageDraw.Draw(img)
    d.rectangle([40, 60, 1240, 680], fill=(16, 19, 24), outline=(44, 50, 58), width=3)
    d.line([40, 360, 1240, 360], fill=(38, 43, 50), width=2)
    for k in ("plate", "common", "ratio"):
        cx, cy, r = METERS[k]
        draw_meter(d, cx, cy, r, {"plate": "PLATE V / I", "common": "COMMON PT",
                                  "ratio": "RATIO  T2"}[k],
                   {"plate": 0.60, "common": 0.55, "ratio": 0.70}[k],
                   needle=(k != "ratio"))
    # antenna monitor: three small phase windows
    cx, cy, r = METERS["phase"]
    d.rectangle([cx-235, cy-105, cx+235, cy+105], fill=(13, 15, 19), outline=(46, 52, 60), width=2)
    f = font(MONO, 18)
    d.text((cx-222, cy-98), "ANTENNA MONITOR   PHASE", font=f, fill=(120, 150, 145))
    for i, lab in enumerate(("T1", "T2", "T3")):
        bx = cx - 200 + i*150
        d.rectangle([bx, cy-52, bx+128, cy+58], fill=(9, 11, 14), outline=(40, 46, 54), width=2)
        d.text((bx+8, cy-46), lab, font=font(MONO, 16), fill=(110, 138, 133))
        if i == 1:
            continue                      # tower 2 value is drawn live by Ren'Py
        val = ("REF", "", "-0.2")[i]
        fv = font(MONO, 34)
        tw = d.textlength(val, font=fv)
        d.text((bx + 64 - tw/2, cy-6), val, font=fv, fill=(150, 200, 190))
    # receiver
    cx, cy, r = METERS["listen"]
    d.rectangle([cx-165, cy-110, cx+165, cy+110], fill=(14, 16, 20), outline=(46, 52, 60), width=2)
    d.text((cx-152, cy-102), "MONITOR RCVR", font=f, fill=(120, 150, 145))
    d.rectangle([cx-140, cy-64, cx+140, cy-16], fill=(8, 10, 13), outline=(38, 44, 52), width=2)
    fv = font(MONO, 40)
    tw = d.textlength("970", font=fv)
    d.text((cx - tw/2, cy-62), "970", font=fv, fill=(150, 200, 190))
    for k in range(19):                       # tuning scale
        sx = cx - 140 + k*15
        d.line([sx, cy+4, sx, cy+(20 if k % 5 == 0 else 12)], fill=(80, 98, 96), width=2)
    d.ellipse([cx+86, cy+40, cx+140, cy+94], fill=(20, 23, 28), outline=(52, 58, 66), width=3)
    # lamp glows over everything
    for k in ("plate", "common", "ratio"):
        cx2, cy2, r2 = METERS[k]
        img = glow_blob(img, cx2, cy2, r2*1.35, GLOW, 0.34)
        img = meter_glass(img, cx2, cy2, r2)
    cx, cy, r = METERS["phase"]
    img = glow_blob(img, cx, cy, 220, GLOW, 0.20)
    img = glow_blob(img, cx-50+150, cy, 90, (226, 122, 96), 0.22)   # T2 window runs warm
    cx, cy, r = METERS["listen"]
    img = glow_blob(img, cx, cy-40, 150, GLOW, 0.22)
    return finish(img, 0.82, 7)

# ---- needle sprite (for ATL rotation) ----
def needle_sprite():
    s = 260
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.polygon([(s//2 - 4, s//2), (s//2 + 4, s//2), (s//2 + 1, 24), (s//2 - 1, 24)],
              fill=(232, 240, 236, 255))
    d.ellipse([s//2-9, s//2-9, s//2+9, s//2+9], fill=(206, 216, 212, 255))
    img.save(f"{OUT}/needle.png")
    print("  needle.png")

# ---- field / outside ----
def bg_field():
    img = canvas((5, 6, 9))
    img = horizon(img, 470, (5, 7, 11), (11, 14, 20), (4, 5, 7))
    img = add_stars(img, 190, 430)
    d = ImageDraw.Draw(img)
    for _ in range(2600):                       # wind-bent grass
        x = random.randrange(-40, W)
        y = random.randint(470, H)
        ln = random.randint(10, 30) * (0.4 + (y-470)/260)
        lean = random.uniform(4, 13) * (0.5 + (y-470)/300)
        c = random.randint(13, 30)
        d.line([x, y, x+lean, y-ln], fill=(c, c+2, c), width=1)
    for x in (300, 690, 1080):
        img = glow_blob(img, x, 120, 14, RED, 0.5)
    return finish(img, 0.92)

# ---- tower base ----
def bg_base():
    img = canvas((6, 7, 10))
    img = horizon(img, 430, (5, 7, 11), (12, 15, 21), (4, 5, 7))
    img = add_stars(img, 90, 400)
    d = ImageDraw.Draw(img)
    tower_shape(d, 640, 620, 40, 78, 30, (26, 30, 36))
    # base insulator: stacked porcelain
    for i in range(4):
        y = 600 - i*26
        d.ellipse([600, y-16, 680, y+16], fill=(148, 148, 142), outline=(96, 98, 96), width=2)
    d.rectangle([580, 616, 700, 646], fill=(22, 25, 30), outline=(44, 48, 54))
    img = glow_blob(img, 640, 560, 120, (150, 160, 170), 0.16)
    d = ImageDraw.Draw(img)
    for x in range(180, 1120, 42):              # fence
        d.line([x, 600, x, 690], fill=(24, 27, 32), width=3)
    for yy in (614, 652, 686):
        d.line([180, yy, 1100, yy], fill=(22, 25, 30), width=2)
    return finish(img, 0.9)

# ---- looking up the tower ----
def bg_tower():
    img = canvas((5, 6, 9))
    img = horizon(img, 690, (4, 5, 9), (10, 12, 18), (4, 5, 7))
    img = add_stars(img, 220, 640)
    d = ImageDraw.Draw(img)
    tower_shape(d, 640, 720, 60, 150, 12, (20, 23, 29))
    for gy in (300, 480):                        # guy wires
        d.line([640-90, gy, 120, 720], fill=(20, 23, 28), width=2)
        d.line([640+90, gy, 1160, 720], fill=(20, 23, 28), width=2)
    img = glow_blob(img, 640, 66, 26, RED, 0.95)
    d = ImageDraw.Draw(img)
    d.ellipse([636, 62, 644, 70], fill=(255, 140, 120))
    return finish(img, 0.93)

# ---- the beacon, close ----
def bg_beacon():
    img = canvas((4, 5, 8))
    img = add_stars(img, 260, H)
    d = ImageDraw.Draw(img)
    tower_shape(d, 640, 720, 210, 60, 26, (17, 20, 25))
    d.rectangle([600, 200, 680, 226], fill=(20, 23, 28), outline=(38, 42, 48))
    img = glow_blob(img, 640, 186, 120, RED, 1.0)
    img = glow_blob(img, 640, 186, 44, (255, 170, 150), 0.7)
    d = ImageDraw.Draw(img)
    d.ellipse([626, 172, 654, 200], fill=(255, 190, 170))
    return finish(img, 0.95)

# ---- log book, close ----
def bg_logbook():
    img = canvas((8, 8, 10))
    d = ImageDraw.Draw(img)
    img = glow_blob(img, 640, 380, 460, AMBER, 0.5)
    d = ImageDraw.Draw(img)
    d.polygon([(120, 90), (1160, 76), (1200, 700), (86, 712)], fill=(178, 168, 148))
    d.polygon([(120, 90), (1160, 76), (1200, 700), (86, 712)], outline=(140, 130, 112))
    d.line([(642, 82), (640, 706)], fill=(150, 139, 120), width=4)
    f = font(MONO, 15)
    hdr = font(MONO, 13)
    cols = ["TIME", "PLATE V", "PLATE I", "COMMON", "T1", "T2", "T3", "LT", "OP"]
    xs = [150, 226, 306, 386, 468, 522, 576, 630, 676]
    for x, c in zip(xs, cols):
        d.text((x, 118), c, font=hdr, fill=(112, 102, 86))
    d.line([(140, 136), (700, 133)], fill=(126, 116, 100), width=2)
    rows = [("1900", "4.15", "1.02", "8.60", "REF", "+0.4", "-0.1", "OK", "DM"),
            ("2000", "4.15", "1.02", "8.60", "REF", "+1.1", "-0.1", "OK", "DM"),
            ("2100", "4.14", "1.02", "8.60", "REF", "+1.4", "-0.2", "OK", "DM"),
            ("2200", "4.15", "1.01", "8.60", "REF", "+1.8", "-0.2", "OK", "DM"),
            ("2300", "4.15", "1.02", "8.59", "REF", "+2.1", "-0.2", "OK", "DM"),
            ("0000", "4.15", "1.02", "8.60", "REF", "+2.3", "-0.2", "OK", "DM"),
            ("0100", "4.14", "1.02", "8.60", "REF", "+2.6", "-0.2", "OK", "DM")]
    for i, r in enumerate(rows):
        y = 160 + i*30
        d.line([(140, y+20), (700, y+18)], fill=(150, 140, 122), width=1)
        for x, val in zip(xs, r):
            d.text((x, y), val, font=f, fill=(52, 46, 38))
    # right-hand page: mostly empty, one word in the margin
    for i in range(15):
        y = 160 + i*33
        d.line([(700, y+20), (1180, y+16)], fill=(150, 140, 122), width=1)
    d.text((980, 300), "Nothing.", font=font(SERIF, 30), fill=(58, 50, 40))
    return finish(img, 0.86, 6)

# ---- dawn ----
def bg_dawn():
    img = canvas()
    img = horizon(img, 470, (34, 44, 66), (176, 142, 108), (14, 14, 16))
    d = ImageDraw.Draw(img)
    img = glow_blob(img, 900, 470, 330, (236, 176, 110), 0.55)
    d = ImageDraw.Draw(img)
    for x in (250, 640, 1030):
        tower_shape(d, x, 470, 130, 16, 5, (18, 19, 22))
    d.rectangle([520, 430, 760, 500], fill=(14, 15, 18))
    return finish(img, 0.7, 6)

# =====================================================================
print("rendering art...")
save(bg_title(), "bg_title")
save(bg_road(), "bg_road")
save(bg_lot(), "bg_lot")
save(bg_room(), "bg_room")
save(bg_room_dim(), "bg_room_dim")
save(bg_desk(), "bg_desk")
save(bg_panel(), "bg_panel")
save(bg_field(), "bg_field")
save(bg_base(), "bg_base")
save(bg_tower(), "bg_tower")
save(bg_beacon(), "bg_beacon")
save(bg_logbook(), "bg_logbook")
save(bg_dawn(), "bg_dawn")
needle_sprite()
json.dump(METERS, open(f"{OUT}/../meters.json", "w"), indent=1)
print("art done — meter hotspots exported to game/meters.json")
