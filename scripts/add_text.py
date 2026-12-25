"""Overlay title/subtitle on a post image and save as 1080x1350 (4:5) JPG, sRGB.
Text stays inside an 8% safe margin on every side (docs/post-spec.md).

Usage:
  python3 add_text.py IN OUT "Title" "Subtitle" [--style NAME] [--pos top|bottom] [--footer "text"]

Styles (rotate per post; see .state/design-log.txt — never reuse the previous post's style):
  cream-card     frosted cream rounded card, brown serif title (Crimson), centered
  dark-fade      dark gradient at bottom, white bold sans title (Montserrat, uppercase), left-aligned
  color-label    solid colored label top-left (sage/terracotta/plum...), white Gelasio italic title
  minimal-shadow no box, large white serif text with soft shadow, centered (--accent tints the scrim + adds a short rule)
  ribbon         full-width solid color band, cream italic serif title (Crimson Italic), centered
Options: --accent "#RRGGBB" overrides the style's accent/box color. --pos moves card-type styles.
--title-size N sets the ribbon / color-label title size (e.g. 80-96 for covers). --raise PX shifts the photo up so a
bottom band does not hide the subject (the gap below is filled with a mirrored edge; use with ribbon bottom).
"""
import argparse, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FD = "/usr/share/fonts/truetype/google-fonts/ofl"
FALLBACK = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"

def font(rel, size, wght=None):
    p = os.path.join(FD, rel)
    if not os.path.exists(p):
        return ImageFont.truetype(FALLBACK, size)
    f = ImageFont.truetype(p, size)
    if wght:
        try: f.set_variation_by_axes([wght] if "opsz" not in rel else [14, wght])
        except Exception: pass
    return f

def wrap(d, text, f, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def hexrgb(h): h = h.lstrip("#"); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

ap = argparse.ArgumentParser()
ap.add_argument("inp"); ap.add_argument("out"); ap.add_argument("title"); ap.add_argument("sub")
ap.add_argument("--style", default="cream-card"); ap.add_argument("--pos", default=None)
ap.add_argument("--footer", default=""); ap.add_argument("--accent", default=None)
ap.add_argument("--title-size", type=int, default=None); ap.add_argument("--raise", dest="lift", type=int, default=0)
a = ap.parse_args()

W, H = 1080, 1350
MX, MY = round(W * 0.08), round(H * 0.08)  # 86, 108 safe margins
im = Image.open(a.inp).convert("RGB")
s = max(W / im.width, H / im.height)
im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
l, t = (im.width - W) // 2, (im.height - H) // 2
if a.lift:
    src, top = im.crop((l, 0, l + W, im.height)), t + a.lift
    im = Image.new("RGB", (W, H)); part = src.crop((0, top, W, min(src.height, top + H))); im.paste(part, (0, 0))
    if part.height < H: im.paste(part.transpose(Image.FLIP_TOP_BOTTOM).crop((0, 0, W, H - part.height)), (0, part.height))
    im = im.convert("RGBA")
else:
    im = im.crop((l, t, l + W, t + H)).convert("RGBA")
d0 = ImageDraw.Draw(im)

def draw_block(d, x, y, lines, f, fill, lh, anchor, shadow=None):
    for ln in lines:
        if shadow:
            sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).text((x, y + 3), ln, font=f, fill=shadow, anchor=anchor)
            im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
            d = ImageDraw.Draw(im)
        d.text((x, y), ln, font=f, fill=fill, anchor=anchor); y += lh
    return y

st = a.style
if st == "cream-card":
    ft, fs, ff = font("crimsontext/CrimsonText-Bold.ttf", 78), font("dmsans/DMSans[opsz,wght].ttf", 38), font("dmsans/DMSans[opsz,wght].ttf", 28)
    pad = MX - 20; maxw = W - 2 * pad - 96
    tl, sl = wrap(d0, a.title, ft, maxw), wrap(d0, a.sub, fs, maxw)
    if len(sl) == 2:  # shrink subtitle (down to 32px) to avoid an orphaned last word
        for sz in range(37, 31, -1):
            f2 = font("dmsans/DMSans[opsz,wght].ttf", sz)
            if d0.textlength(a.sub, font=f2) <= maxw: fs, sl = f2, [a.sub]; break
    ch = len(tl) * 98 + 40 + len(sl) * 50 + (44 if a.footer else 0) + 88
    y0 = MY - 20 if (a.pos or "top") == "top" else H - MY + 20 - ch
    box = (pad, y0, W - pad, y0 + ch)
    im.paste(im.crop(box).filter(ImageFilter.GaussianBlur(18)), box[:2])
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(ov).rounded_rectangle(box, 36, fill=(255, 250, 242, 200))
    im.alpha_composite(ov); d = ImageDraw.Draw(im)
    acc = hexrgb(a.accent) if a.accent else (214, 128, 40)
    y = draw_block(d, W / 2, y0 + 40, tl, ft, (92, 52, 24), 98, "ma")
    d.line((W / 2 - 60, y + 12, W / 2 + 60, y + 12), fill=acc, width=4); y += 40
    y = draw_block(d, W / 2, y, sl, fs, (70, 60, 50), 50, "ma")
    if a.footer: d.text((W / 2, y + 6), a.footer, font=ff, fill=(150, 100, 60), anchor="ma")

elif st == "dark-fade":
    ft, fs, ff = font("montserrat/Montserrat[wght].ttf", 70, 800), font("dmsans/DMSans[opsz,wght].ttf", 40), font("dmsans/DMSans[opsz,wght].ttf", 30)
    maxw = W - 2 * MX
    tl, sl = wrap(d0, a.title.upper(), ft, maxw), wrap(d0, a.sub, fs, maxw)
    grad = Image.new("L", (1, 256)); [grad.putpixel((0, i), int(i * 0.85)) for i in range(256)]
    gh = 620; g = grad.resize((W, gh)); ov = Image.new("RGBA", (W, gh), (20, 14, 10, 0)); ov.putalpha(g)
    im.alpha_composite(ov, (0, H - gh)); d = ImageDraw.Draw(im)
    acc = hexrgb(a.accent) if a.accent else (255, 184, 92)
    total = len(tl) * 80 + 34 + len(sl) * 52 + (48 if a.footer else 0)
    y = H - MY - total
    d.rectangle((MX, y - 28, MX + 70, y - 22), fill=acc)
    y = draw_block(d, MX, y, tl, ft, (255, 255, 255), 80, "la"); y += 34
    y = draw_block(d, MX, y, sl, fs, (245, 236, 224), 52, "la")
    if a.footer: d.text((MX, y + 10), a.footer, font=ff, fill=acc, anchor="la")

elif st == "color-label":
    ts = a.title_size or 66; tlh = round(ts * 82 / 66)
    ft, fs, ff = font("gelasio/Gelasio-Italic[wght].ttf", ts, 700), font("dmsans/DMSans[opsz,wght].ttf", 34), font("dmsans/DMSans[opsz,wght].ttf", 28)
    bg = hexrgb(a.accent) if a.accent else (122, 140, 104)  # sage
    maxw = 620 if ts <= 66 else 830
    tl, sl = wrap(d0, a.title, ft, maxw), wrap(d0, a.sub, fs, maxw)
    bw = max([d0.textlength(x, font=ft) for x in tl] + [d0.textlength(x, font=fs) for x in sl] + ([d0.textlength(a.footer, font=ff)] if a.footer else [])) + 96
    bh = len(tl) * tlh + 20 + len(sl) * 46 + (42 if a.footer else 0) + 76
    y0 = MY - 30 if (a.pos or "top") == "top" else H - MY + 30 - bh
    x0 = MX - 30
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(ov).rounded_rectangle((x0, y0, x0 + bw, y0 + bh), 28, fill=bg + (235,))
    im.alpha_composite(ov); d = ImageDraw.Draw(im)
    y = draw_block(d, x0 + 48, y0 + 34, tl, ft, (255, 255, 255), tlh, "la"); y += 20
    y = draw_block(d, x0 + 48, y, sl, fs, (250, 246, 238), 46, "la")
    if a.footer: d.text((x0 + 48, y + 6), a.footer, font=ff, fill=(255, 236, 200), anchor="la")

elif st == "minimal-shadow":
    ft, fs, ff = font("crimsontext/CrimsonText-SemiBold.ttf", 96), font("dmsans/DMSans[opsz,wght].ttf", 40), font("dmsans/DMSans[opsz,wght].ttf", 30)
    tl, sl = wrap(d0, a.title, ft, W - 2 * MX), wrap(d0, a.sub, fs, W - 2 * MX)
    bar = 30 if a.accent else 0  # optional accent rule between title and subtitle
    total = len(tl) * 104 + 26 + bar + len(sl) * 52 + (48 if a.footer else 0)
    y = MY if (a.pos or "top") == "top" else H - MY - total
    sh_h = total + 260; g = Image.new("L", (1, 256)); [g.putpixel((0, i), int((255 - i) * 0.55)) for i in range(256)]
    g = g.resize((W, sh_h)); 
    if (a.pos or "top") != "top": g = g.transpose(Image.FLIP_TOP_BOTTOM)
    tint = tuple(int(c * 0.45) for c in hexrgb(a.accent)) if a.accent else (30, 20, 12)
    scrim = Image.new("RGBA", (W, sh_h), tint + (0,)); scrim.putalpha(g)
    im.alpha_composite(scrim, (0, 0 if (a.pos or "top") == "top" else H - sh_h))
    d = ImageDraw.Draw(im)
    y = draw_block(d, W / 2, y, tl, ft, (255, 255, 255), 104, "ma", shadow=(0, 0, 0, 170)); y += 26
    if bar:
        acc = hexrgb(a.accent); lt = tuple(min(255, int(c + (255 - c) * 0.45)) for c in acc)
        ImageDraw.Draw(im).rounded_rectangle((W / 2 - 50, y, W / 2 + 50, y + 6), 3, fill=lt); y += bar
    y = draw_block(ImageDraw.Draw(im), W / 2, y, sl, fs, (255, 255, 255), 52, "ma", shadow=(0, 0, 0, 170))
    if a.footer: draw_block(ImageDraw.Draw(im), W / 2, y + 8, [a.footer], ff, (255, 240, 220), 40, "ma", shadow=(0, 0, 0, 170))

elif st == "ribbon":
    ts = a.title_size or 74; tlh = round(ts * 84 / 74)
    ft = font("crimsontext/CrimsonText-BoldItalic.ttf", ts)
    fs, ff = font("dmsans/DMSans[opsz,wght].ttf", 36), font("dmsans/DMSans[opsz,wght].ttf", 28)
    bg = hexrgb(a.accent) if a.accent else (176, 92, 58)  # terracotta
    tl, sl = wrap(d0, a.title, ft, W - 2 * MX), wrap(d0, a.sub, fs, W - 2 * MX)
    bh = len(tl) * tlh + 14 + len(sl) * 48 + (40 if a.footer else 0) + 38 + MY
    y0 = H - bh if (a.pos or "bottom") == "bottom" else 0
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(ov).rectangle((0, y0, W, y0 + bh), fill=bg + (240,))
    im.alpha_composite(ov); d = ImageDraw.Draw(im)
    y = draw_block(d, W / 2, y0 + (38 if (a.pos or "bottom") == "bottom" else MY), tl, ft, (255, 246, 232), tlh, "ma"); y += 14
    y = draw_block(d, W / 2, y, sl, fs, (255, 236, 214), 48, "ma")
    if a.footer: d.text((W / 2, y + 4), a.footer, font=ff, fill=(255, 220, 180), anchor="ma")
else:
    raise SystemExit(f"unknown style {st}")

im.convert("RGB").save(a.out, "JPEG", quality=96, progressive=True)
print(a.out, os.path.getsize(a.out))
