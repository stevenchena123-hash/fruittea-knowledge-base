"""Overlay a title card on a post image and save as 1104x1472 JPG.
Usage: python3 add_text.py IN OUT "Title" "Subtitle" [--pos top|bottom] [--footer "text"]
"""
import argparse, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONT_DIRS = "/usr/share/fonts/truetype/google-fonts/ofl"
def font(cands, size):
    for c in cands:
        p = os.path.join(FONT_DIRS, c)
        if os.path.exists(p):
            f = ImageFont.truetype(p, size)
            return f
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", size)

def wrap(draw, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

ap = argparse.ArgumentParser()
ap.add_argument("inp"); ap.add_argument("out"); ap.add_argument("title"); ap.add_argument("sub")
ap.add_argument("--pos", default="top"); ap.add_argument("--footer", default="")
a = ap.parse_args()

W, H = 1104, 1472
im = Image.open(a.inp).convert("RGB")
s = max(W / im.width, H / im.height)
im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
l, t = (im.width - W) // 2, (im.height - H) // 2
im = im.crop((l, t, l + W, t + H))

d0 = ImageDraw.Draw(im)
ft = font(["crimsontext/CrimsonText-Bold.ttf", "gelasio/Gelasio[wght].ttf"], 78)
fs = font(["dmsans/DMSans[opsz,wght].ttf", "opensans/OpenSans[wdth,wght].ttf"], 38)
ff = font(["dmsans/DMSans[opsz,wght].ttf"], 28)
pad, maxw = 56, W - 2 * 56 - 2 * 48
tl = wrap(d0, a.title, ft, maxw); sl = wrap(d0, a.sub, fs, maxw)
th = len(tl) * 98 + 40 + len(sl) * 50 + (44 if a.footer else 0)
ch = th + 2 * 44
y0 = 64 if a.pos == "top" else H - 64 - ch

# frosted card
box = (pad, y0, W - pad, y0 + ch)
region = im.crop(box).filter(ImageFilter.GaussianBlur(18))
im.paste(region, box[:2])
ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
od.rounded_rectangle(box, 36, fill=(255, 250, 242, 200))
im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
mask = Image.new("L", (W, H), 0); ImageDraw.Draw(mask).rounded_rectangle(box, 36, fill=255)
d = ImageDraw.Draw(im)
y = y0 + 40
for ln in tl:
    d.text((W / 2, y), ln, font=ft, fill=(92, 52, 24), anchor="ma"); y += 98
d.line((W / 2 - 60, y + 12, W / 2 + 60, y + 12), fill=(214, 128, 40), width=4); y += 40
for ln in sl:
    d.text((W / 2, y), ln, font=fs, fill=(70, 60, 50), anchor="ma"); y += 50
if a.footer:
    d.text((W / 2, y + 6), a.footer, font=ff, fill=(150, 100, 60), anchor="ma")
im.save(a.out, "JPEG", quality=86, progressive=True)
print(a.out, os.path.getsize(a.out))
