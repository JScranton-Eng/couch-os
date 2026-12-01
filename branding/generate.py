#!/usr/bin/env python3
"""
CouchOS branding generator.

Source artwork: branding/source/couchos-logo.png (JR's logo: glowing couch,
"couch" in white, "os" in a cyan->purple->orange gradient, on black).

Builds:
  - Plymouth boot splash assets (logo + loading-bar frames)
  - KDE loading-screen assets (same files)
  - 4K desktop wallpaper
  - Steam library artwork for the CouchOS apps
  - previews in branding/preview/

Run from the repo root:  python3 branding/generate.py
"""
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "branding", "source", "couchos-logo.png")
FONT = os.path.join(ROOT, "branding", "Fredoka.ttf")
PLY = os.path.join(ROOT, "system_files/usr/share/plymouth/themes/couchos")
KSPLASH = os.path.join(ROOT, "system_files/usr/share/plasma/look-and-feel/org.couchos.splash/contents/splash/images")
WALL = os.path.join(ROOT, "system_files/usr/share/backgrounds/couchos")
ART = os.path.join(ROOT, "system_files/usr/share/couch-os/steam-art")
PREVIEW = os.path.join(ROOT, "branding", "preview")

BG = (0, 0, 3)                       # the logo's background
CYAN = (25, 210, 255)               # sampled from the logo
PURPLE = (147, 78, 251)
ORANGE = (255, 165, 65)
FRAMES = 48

# Layout, in source-image pixels (1672x941)
SRC_W, SRC_H = 1672, 941
CROP = (400, 190, 1272, 720)         # logo + glow, with margin
TEXT_LEFT, TEXT_RIGHT, TEXT_BOTTOM = 500, 1171, 664
BAR_GAP = 58                         # bottom of the words -> bar centre
REF_SCALE = 1920 / SRC_W             # source -> 1080p reference

# Loading bar at the 1080p reference
BAR_W = round((TEXT_RIGHT - TEXT_LEFT) * REF_SCALE)   # spans the words
BAR_H = 8
PAD = 18                             # room for the glow around the bar


def lerp(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def gradient_color(t):
    """Same sweep as the logo: cyan -> purple -> orange."""
    mid = 0.55
    return lerp(CYAN, PURPLE, t / mid) if t < mid else lerp(PURPLE, ORANGE, (t - mid) / (1 - mid))


def horizontal_gradient(w, h):
    g = Image.new("RGB", (w, 1))
    for x in range(w):
        g.putpixel((x, 0), gradient_color(x / max(1, w - 1)))
    return g.resize((w, h))


def logo_cutout(scale):
    """The logo region, scaled, with edges feathered into transparency."""
    src = Image.open(SRC).convert("RGB")
    crop = src.crop(CROP)
    w, h = round(crop.width * scale), round(crop.height * scale)
    crop = crop.resize((w, h), Image.LANCZOS)
    if scale > 1.2:
        crop = crop.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    feather = max(8, round(40 * scale))
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rectangle([feather, feather, w - feather, h - feather], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(feather / 2))
    out = crop.convert("RGBA")
    out.putalpha(mask)
    return out


def bar_frame(fill, w=BAR_W, h=BAR_H, pad=PAD):
    """One loading-bar frame. fill is 0..1."""
    W, H = w + 2 * pad, h + 2 * pad
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    r = h // 2

    # Track: faint glassy groove
    d = ImageDraw.Draw(out)
    d.rounded_rectangle([pad, pad, pad + w - 1, pad + h - 1], radius=r,
                        fill=(255, 255, 255, 22), outline=(255, 255, 255, 34), width=1)

    fw = round(w * fill)
    if fw <= 0:
        return out
    fw = max(fw, h)                     # never thinner than a dot
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).rounded_rectangle([pad, pad, pad + fw - 1, pad + h - 1], radius=r, fill=255)
    grad = Image.new("RGB", (W, H), BG)
    grad.paste(horizontal_gradient(w, h), (pad, pad))   # colour fixed by position, like the logo

    # Glow
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    glow.paste(grad, (0, 0), mask)
    glow = glow.filter(ImageFilter.GaussianBlur(max(3, h * 0.9)))
    glow.putalpha(glow.getchannel("A").point(lambda v: min(255, int(v * 1.6))))
    out.alpha_composite(glow)

    # Fill with a soft top highlight
    body = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    body.paste(grad, (0, 0), mask)
    hl = Image.new("L", (W, H), 0)
    ImageDraw.Draw(hl).rounded_rectangle([pad + 1, pad, pad + fw - 2, pad + h // 2 - 1], radius=r, fill=60)
    hl = Image.composite(hl, Image.new("L", (W, H), 0), mask)
    white = Image.new("RGBA", (W, H), (255, 255, 255, 0))
    white.putalpha(hl)
    body.alpha_composite(white)
    out.alpha_composite(body)

    # Leading-edge spark while loading
    if fill < 1:
        cx, cy = pad + fw - r, pad + h / 2
        spark = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(spark).ellipse([cx - r - 3, cy - r - 3, cx + r + 3, cy + r + 3], fill=(255, 255, 255, 200))
        out.alpha_composite(spark.filter(ImageFilter.GaussianBlur(3)))
    return out


def layout(screen_w, screen_h):
    """Where the logo and bar go on a screen (same maths as the boot splash)."""
    s = min(screen_w / 1920, screen_h / 1080) * REF_SCALE   # source px -> screen px
    comp_x = (screen_w - SRC_W * s) / 2
    comp_y = (screen_h - SRC_H * s) / 2
    logo_xy = (round(comp_x + CROP[0] * s), round(comp_y + CROP[1] * s))
    bar_xy = (round(comp_x + TEXT_LEFT * s), round(comp_y + (TEXT_BOTTOM + BAR_GAP) * s))  # left, centre-y
    return s, logo_xy, bar_xy


def scene(screen_w, screen_h, fill, logo=None, frame=None):
    s, logo_xy, bar_xy = layout(screen_w, screen_h)
    k = s / REF_SCALE
    canvas = Image.new("RGBA", (screen_w, screen_h), BG + (255,))
    canvas.alpha_composite(logo or logo_cutout(s), logo_xy)
    if fill is not None:
        f = frame or bar_frame(fill)
        if k != 1:
            f = f.resize((round(f.width * k), round(f.height * k)), Image.LANCZOS)
        canvas.alpha_composite(f, (bar_xy[0] - round(PAD * k), bar_xy[1] - f.height // 2))
    return canvas


def font(size, weight=500):
    f = ImageFont.truetype(FONT, size)
    try:
        f.set_variation_by_axes([weight, 100])
    except Exception:
        pass
    return f


def couch_icon(height):
    """Just the couch from the logo, for small artwork."""
    src = Image.open(SRC).convert("RGB")
    c = src.crop((570, 240, 1100, 548))
    c = c.resize((round(c.width * height / c.height), height), Image.LANCZOS)
    out = c.convert("RGBA")
    out.putalpha(c.convert("L").point(lambda v: min(255, v * 3)))
    return out


def icon_mask(kind, size):
    """White-on-black line icon, drawn at 4x and scaled down for smooth edges."""
    S = size * 4
    m = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(m)
    lw = round(S * 0.085)
    c = S / 2
    r = S * 0.36
    box = [c - r, c - r, c + r, c + r]
    if kind == "shutdown":
        d.arc(box, start=-50, end=230, fill=255, width=lw)
        d.line([c, c - r - lw * 0.3, c, c - r * 0.15], fill=255, width=lw)
        d.ellipse([c - lw / 2, c - r - lw * 0.8, c + lw / 2, c - r + lw * 0.2], fill=255)
    elif kind == "restart":
        d.arc(box, start=-60, end=250, fill=255, width=lw)
        # arrow head at the end of the arc (top right)
        import math
        a = math.radians(-60)
        ex, ey = c + r * math.cos(a), c + r * math.sin(a)
        L = lw * 2.4
        d.polygon([(ex + L * 0.95, ey - L * 0.2), (ex - L * 0.55, ey - L * 0.75), (ex - L * 0.15, ey + L * 0.95)], fill=255)
    elif kind == "update":
        d.line([c, S * 0.14, c, S * 0.62], fill=255, width=lw)
        d.polygon([(c - S * 0.2, S * 0.46), (c + S * 0.2, S * 0.46), (c, S * 0.7)], fill=255)
        d.line([S * 0.18, S * 0.66, S * 0.18, S * 0.84, S * 0.82, S * 0.84, S * 0.82, S * 0.66], fill=255, width=lw, joint="curve")
    elif kind == "wifi":
        cy = S * 0.8
        for rr in (0.62, 0.42, 0.22):
            R = S * rr
            d.arc([c - R, cy - R, c + R, cy + R], start=225, end=315, fill=255, width=lw)
        d.ellipse([c - lw * 0.9, cy - lw * 0.9, c + lw * 0.9, cy + lw * 0.9], fill=255)
    elif kind == "bluetooth":
        t, b, x0, x1 = S * 0.12, S * 0.88, S * 0.32, S * 0.68
        mid = (t + b) / 2
        d.line([(x0, S * 0.32), (x1, S * 0.68), (c, b), (c, t), (x1, S * 0.32), (x0, S * 0.68)],
               fill=255, width=lw, joint="curve")
    elif kind == "family":
        # adult (left, larger) and child (right, smaller)
        for cx, top, sc in ((S * 0.38, S * 0.14, 1.0), (S * 0.7, S * 0.36, 0.72)):
            hr = S * 0.12 * sc
            d.ellipse([cx - hr, top, cx + hr, top + 2 * hr], fill=255)
            bw, bh = S * 0.24 * sc, S * 0.3 * sc
            by = top + 2 * hr + S * 0.04 * sc
            d.rounded_rectangle([cx - bw, by, cx + bw, by + bh * 1.6], radius=round(bw), fill=255)
        d.rectangle([0, S * 0.86, S, S], fill=0)
    elif kind == "tv":
        d.rounded_rectangle([S * 0.1, S * 0.18, S * 0.9, S * 0.7], radius=S * 0.06, outline=255, width=lw)
        d.line([S * 0.36, S * 0.84, S * 0.64, S * 0.84], fill=255, width=lw)
        d.line([c, S * 0.7, c, S * 0.84], fill=255, width=lw)
    elif kind == "phone":
        d.rounded_rectangle([S * 0.3, S * 0.08, S * 0.7, S * 0.92], radius=S * 0.08, outline=255, width=lw)
        d.ellipse([c - lw * 0.7, S * 0.78 - lw * 0.7, c + lw * 0.7, S * 0.78 + lw * 0.7], fill=255)
    elif kind == "gamepad":
        d.rounded_rectangle([S * 0.08, S * 0.3, S * 0.92, S * 0.74], radius=S * 0.2, outline=255, width=lw)
        d.line([S * 0.24, S * 0.52, S * 0.4, S * 0.52], fill=255, width=lw)
        d.line([S * 0.32, S * 0.44, S * 0.32, S * 0.6], fill=255, width=lw)
        for bx, by in ((0.66, 0.46), (0.76, 0.56)):
            d.ellipse([S * bx - lw, S * by - lw, S * bx + lw, S * by + lw], fill=255)
    elif kind == "grid":
        g = S * 0.08
        cell = (S * 0.84 - g * 2) / 3
        for r in range(3):
            for q in range(3):
                x = S * 0.08 + q * (cell + g)
                y = S * 0.08 + r * (cell + g)
                d.rounded_rectangle([x, y, x + cell, y + cell], radius=cell * 0.2, fill=255)
    elif kind == "atom":
        for ang in (0, 60, 120):
            e = Image.new("L", (S, S), 0)
            ImageDraw.Draw(e).ellipse([S * 0.1, S * 0.36, S * 0.9, S * 0.64], outline=255, width=round(lw * 0.8))
            m.paste(255, (0, 0), e.rotate(ang, resample=Image.BICUBIC))
        d.ellipse([c - lw * 1.1, c - lw * 1.1, c + lw * 1.1, c + lw * 1.1], fill=255)
    elif kind == "package":
        d.polygon([(c, S * 0.1), (S * 0.88, S * 0.3), (S * 0.88, S * 0.72), (c, S * 0.92), (S * 0.12, S * 0.72), (S * 0.12, S * 0.3)], outline=255, width=lw)
        d.line([(S * 0.12, S * 0.3), (c, S * 0.5), (S * 0.88, S * 0.3)], fill=255, width=lw)
        d.line([c, S * 0.5, c, S * 0.92], fill=255, width=lw)
    elif kind == "undo":
        d.arc([S * 0.2, S * 0.22, S * 0.86, S * 0.86], start=200, end=90, fill=255, width=lw)
        L = lw * 2.6
        d.polygon([(S * 0.1, S * 0.46), (S * 0.1 + L, S * 0.46 - L * 0.9), (S * 0.1 + L * 1.3, S * 0.46 + L * 0.5)], fill=255)
    elif kind == "chip":
        d.rounded_rectangle([S * 0.24, S * 0.24, S * 0.76, S * 0.76], radius=S * 0.06, outline=255, width=lw)
        d.rectangle([S * 0.4, S * 0.4, S * 0.6, S * 0.6], fill=255)
        for t in (0.36, 0.5, 0.64):
            for a, b in (((t, 0.08), (t, 0.24)), ((t, 0.76), (t, 0.92)), ((0.08, t), (0.24, t)), ((0.76, t), (0.92, t))):
                d.line([S * a[0], S * a[1], S * b[0], S * b[1]], fill=255, width=round(lw * 0.7))
    elif kind == "help":
        d.ellipse(box, outline=255, width=lw)
        fnt = ImageFont.truetype(FONT, round(S * 0.5))
        try:
            fnt.set_variation_by_axes([700, 100])
        except Exception:
            pass
        tw = d.textlength("?", font=fnt)
        d.text((c - tw / 2, S * 0.2), "?", font=fnt, fill=255)
    elif kind == "remote":
        d.ellipse(box, outline=255, width=lw)
        d.ellipse([c - r * 0.45, c - r, c + r * 0.45, c + r], outline=255, width=round(lw * 0.8))
        d.line([c - r, c, c + r, c], fill=255, width=round(lw * 0.8))
        d.line([c, c - r, c, c + r], fill=255, width=round(lw * 0.8))
    return m.resize((size, size), Image.LANCZOS)


def gradient_icon(kind, size):
    mask = icon_mask(kind, size)
    grad = Image.new("RGB", (size, size))
    for y in range(size):
        for x in range(size):
            grad.putpixel((x, y), gradient_color(min(1, max(0, (x * 0.8 + y * 0.2) / size))))
    pad = size // 4
    out = Image.new("RGBA", (size + 2 * pad, size + 2 * pad), (0, 0, 0, 0))
    glow = Image.new("RGBA", out.size, (0, 0, 0, 0))
    glow.paste(grad, (pad, pad), mask)
    glow = glow.filter(ImageFilter.GaussianBlur(size * 0.06))
    out.alpha_composite(glow)
    out.alpha_composite(glow)
    body = Image.new("RGBA", out.size, (0, 0, 0, 0))
    body.paste(grad, (pad, pad), mask)
    out.alpha_composite(body)
    return out


def steam_tile(w, h, name, icon_kind=None):
    img = Image.new("RGBA", (w, h), BG + (255,))
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([-w * 0.2, h * 0.35, w * 0.6, h * 1.3], fill=CYAN + (70,))
    gd.ellipse([w * 0.2, h * 0.5, w * 0.8, h * 1.3], fill=PURPLE + (60,))
    gd.ellipse([w * 0.5, h * 0.35, w * 1.2, h * 1.3], fill=ORANGE + (55,))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(min(w, h) * 0.18)))

    portrait = h > w
    if icon_kind:
        isz = round(h * (0.17 if portrait else 0.26))
        icon = gradient_icon(icon_kind, isz)
        iy = round(h * (0.22 if portrait else 0.12))
        img.alpha_composite(icon, ((w - icon.width) // 2, iy - isz // 4))
        icon_h = isz
    else:
        icon = couch_icon(round(h * (0.16 if portrait else 0.26)))
        iy = round(h * (0.24 if portrait else 0.14))
        img.alpha_composite(icon, ((w - icon.width) // 2, iy))
        icon_h = icon.height

    d = ImageDraw.Draw(img)
    size = round(w * (0.15 if portrait else 0.095))
    f = font(size, 600)
    while d.textlength(name, font=f) > w * 0.86:
        size -= 2
        f = font(size, 600)
    tw = d.textlength(name, font=f)
    ty = iy + icon_h + round(h * (0.08 if portrait else 0.07))
    d.text(((w - tw) / 2, ty), name, font=f, fill=(245, 247, 250))

    bw = round(w * (0.5 if portrait else 0.36))
    bar = bar_frame(1.0, w=bw, h=max(6, round(h * 0.012)), pad=14)
    img.alpha_composite(bar, ((w - bar.width) // 2, ty + round(size * 1.35)))

    small = font(round(size * 0.32), 500)
    lw = d.textlength("couch os", font=small)
    d.text(((w - lw) / 2, h - round(h * 0.09)), "couch os", font=small, fill=(150, 160, 185))
    return img.convert("RGB")


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def ease_out(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def make_intro(path_webm, preview_gif, w=1920, h=1080, fps=30, seconds=5.0):
    """Steam Big Picture startup movie: couch glows in, words rise, bar fills."""
    import subprocess
    import tempfile
    s, logo_xy, bar_xy = layout(w, h)
    logo = logo_cutout(s)
    split = round((552 - CROP[1]) * s)              # between couch and words
    couch = logo.copy()
    couch.paste((0, 0, 0, 0), (0, split, logo.width, logo.height))
    words = logo.copy()
    words.paste((0, 0, 0, 0), (0, 0, logo.width, split))
    k = s / REF_SCALE
    frames_dir = tempfile.mkdtemp(prefix="couchos-intro-")
    n = int(fps * seconds)
    small = []
    for i in range(n):
        t = i / fps
        canvas = Image.new("RGBA", (w, h), BG + (255,))
        # couch: fade + gentle zoom in (0.4s - 1.5s)
        a = ease((t - 0.4) / 1.1)
        if a > 0:
            z = 0.9 + 0.1 * ease_out((t - 0.4) / 1.3)
            cw, ch = round(couch.width * z), round(couch.height * z)
            c = couch.resize((cw, ch), Image.BILINEAR)
            c.putalpha(c.getchannel("A").point(lambda v, a=a: int(v * a)))
            cx = logo_xy[0] + (couch.width - cw) // 2
            cy = logo_xy[1] + (couch.height - ch) // 2
            canvas.alpha_composite(c, (cx, cy))
        # words: rise + fade (1.1s - 2.0s)
        a = ease((t - 1.1) / 0.9)
        if a > 0:
            dy = round((1 - ease_out((t - 1.1) / 0.9)) * 40 * k)
            wl = words.copy()
            wl.putalpha(wl.getchannel("A").point(lambda v, a=a: int(v * a)))
            canvas.alpha_composite(wl, (logo_xy[0], logo_xy[1] + dy))
        # bar: track fades in at 1.6s, fills 1.8s - 3.6s, flash at the end
        ta = ease((t - 1.6) / 0.4)
        if ta > 0:
            fill = ease((t - 1.8) / 1.8)
            fr = bar_frame(fill)
            if k != 1:
                fr = fr.resize((round(fr.width * k), round(fr.height * k)), Image.LANCZOS)
            fr.putalpha(fr.getchannel("A").point(lambda v, a=ta: int(v * a)))
            bx, by = bar_xy[0] - round(PAD * k), bar_xy[1] - fr.height // 2
            canvas.alpha_composite(fr, (bx, by))
            flash = max(0.0, 1 - abs(t - 3.75) / 0.3) if t > 3.45 else 0
            if flash > 0:
                glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
                gd = ImageDraw.Draw(glow)
                gd.rounded_rectangle([bar_xy[0] - 10, bar_xy[1] - 10, bar_xy[0] + round(BAR_W * k) + 10, bar_xy[1] + 10],
                                     radius=10, fill=(255, 255, 255, int(160 * flash)))
                canvas.alpha_composite(glow.filter(ImageFilter.GaussianBlur(14)))
        # fade out (4.4s - 5.0s)
        fo = ease((t - 4.4) / 0.6)
        frame = canvas.convert("RGB")
        if fo > 0:
            frame = Image.blend(frame, Image.new("RGB", (w, h), BG), fo)
        frame.save(os.path.join(frames_dir, f"f{i:04d}.png"))
        if i % 3 == 0:
            small.append(frame.resize((640, 360), Image.LANCZOS))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps),
                    "-i", os.path.join(frames_dir, "f%04d.png"),
                    "-c:v", "libvpx-vp9", "-b:v", "0", "-crf", "30", "-row-mt", "1",
                    "-pix_fmt", "yuv420p", path_webm], check=True)
    small[0].save(preview_gif, save_all=True, append_images=small[1:], duration=100, loop=0, optimize=True)
    for f in os.listdir(frames_dir):
        os.remove(os.path.join(frames_dir, f))
    os.rmdir(frames_dir)


def make_login_wallpaper(path, w=3840, h=2160):
    """Login screen: ambient brand glow with a small logo low on the screen,
    leaving the middle clear for the sign-in box."""
    img = Image.new("RGBA", (w, h), BG + (255,))
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([-w * 0.25, h * 0.45, w * 0.45, h * 1.35], fill=CYAN + (60,))
    gd.ellipse([w * 0.25, h * 0.6, w * 0.75, h * 1.4], fill=PURPLE + (55,))
    gd.ellipse([w * 0.55, h * 0.45, w * 1.25, h * 1.35], fill=ORANGE + (45,))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(h * 0.16)))
    s = (h / 1080) * REF_SCALE * 0.42
    logo = logo_cutout(s)
    # "Screen" blend: the logo's black backing disappears, only its light shows
    from PIL import ImageChops
    layer = Image.new("RGB", (w, h), (0, 0, 0))
    lx, ly = (w - logo.width) // 2, h - logo.height - round(h * 0.05)
    layer.paste(logo.convert("RGB"), (lx, ly), logo.getchannel("A"))
    ImageChops.screen(img.convert("RGB"), layer).save(path, optimize=True)


def main():
    for d in (PLY, KSPLASH, WALL, ART, PREVIEW):
        os.makedirs(d, exist_ok=True)
    for d in (PLY, KSPLASH):          # clear old assets
        for f in os.listdir(d):
            if f.endswith(".png"):
                os.remove(os.path.join(d, f))

    logo = logo_cutout(REF_SCALE)
    frames = [bar_frame(i / FRAMES) for i in range(FRAMES + 1)]
    for d in (PLY, KSPLASH):
        logo.save(os.path.join(d, "logo.png"), optimize=True)
        for i, fr in enumerate(frames):
            fr.save(os.path.join(d, f"bar-{i:02d}.png"), optimize=True)

    # 4K wallpaper: logo only, no bar
    s4k = layout(3840, 2160)[0]
    scene(3840, 2160, None, logo=logo_cutout(s4k)).convert("RGB").save(os.path.join(WALL, "couchos.png"), optimize=True)

    tiles = [("chrome", "Google Chrome", None), ("moonlight", "Moonlight", None),
             ("retrodeck", "RetroDECK", None), ("youtube", "YouTube", None),
             ("update", "Update CouchOS", "update"), ("restart", "Restart", "restart"),
             ("shutdown", "Shut Down", "shutdown"), ("wifi", "Wi-Fi", "wifi"),
             ("bluetooth", "Bluetooth", "bluetooth"), ("remote", "Remote Access", "remote"),
             ("spotify", "Spotify", None), ("family", "Family Settings", "family")]
    # Couch apps (websites) from system_files/usr/share/couch-os/webapps
    for line in open(os.path.join(ROOT, "system_files/usr/share/couch-os/webapps"), encoding="utf-8"):
        parts = [p.strip() for p in line.split("|")]
        if len(parts) == 3 and parts[0] and not parts[0].startswith("#"):
            tiles.append((parts[0], parts[1], None))
    for f in os.listdir(ART):
        os.remove(os.path.join(ART, f))
    for key, name, icon_kind in tiles:
        steam_tile(600, 900, name, icon_kind).save(os.path.join(ART, f"{key}-portrait.png"), optimize=True)
        steam_tile(920, 430, name, icon_kind).save(os.path.join(ART, f"{key}-landscape.png"), optimize=True)

    # CouchOS Control Center icons
    center = os.path.join(ROOT, "system_files/usr/share/couch-os/center")
    os.makedirs(center, exist_ok=True)
    for kind in ("tv", "update", "restart", "shutdown", "wifi", "bluetooth", "phone", "remote",
                 "gamepad", "grid", "atom", "package", "undo", "chip", "help"):
        gradient_icon(kind, 112).save(os.path.join(center, f"{kind}.png"), optimize=True)
    couch_icon(256).save(os.path.join(center, "couchos.png"), optimize=True)
    steam_tile(600, 900, "Control Center", "grid").save(os.path.join(ART, "center-portrait.png"), optimize=True)
    steam_tile(920, 430, "Control Center", "grid").save(os.path.join(ART, "center-landscape.png"), optimize=True)
    steam_tile(600, 900, "ProtonUp-Qt", "atom").save(os.path.join(ART, "protonup-portrait.png"), optimize=True)
    steam_tile(920, 430, "ProtonUp-Qt", "atom").save(os.path.join(ART, "protonup-landscape.png"), optimize=True)

    # Login screen wallpaper and Steam startup movie
    make_login_wallpaper(os.path.join(WALL, "couchos-login.png"))
    movies = os.path.join(ROOT, "system_files/usr/share/couch-os/movies")
    os.makedirs(movies, exist_ok=True)
    make_intro(os.path.join(movies, "couchos-intro.webm"), os.path.join(PREVIEW, "intro.gif"))

    # Previews
    scene(1920, 1080, 0.62, logo=logo, frame=frames[round(0.62 * FRAMES)]).convert("RGB").save(
        os.path.join(PREVIEW, "boot-still.png"))
    gif = []
    for i in list(range(0, FRAMES + 1)) + [FRAMES] * 10:
        gif.append(scene(1920, 1080, i / FRAMES, logo=logo, frame=frames[i]).convert("RGB").resize((960, 540), Image.LANCZOS))
    gif[0].save(os.path.join(PREVIEW, "boot-animation.gif"), save_all=True, append_images=gif[1:],
                duration=[70] * (FRAMES + 1) + [120] * 10, loop=0, optimize=True)

    _, lxy, bxy = layout(1920, 1080)
    geo = (f"reference 1920x1080\nlogo {logo.width}x{logo.height} at {lxy}\n"
           f"bar frame {frames[0].width}x{frames[0].height} (bar {BAR_W}x{BAR_H}, pad {PAD})\n"
           f"bar left, centre-y {bxy}\nbackground {BG}\n")
    with open(os.path.join(ROOT, "branding", "geometry.txt"), "w") as fh:
        fh.write(geo)
    print(geo)


if __name__ == "__main__":
    main()
