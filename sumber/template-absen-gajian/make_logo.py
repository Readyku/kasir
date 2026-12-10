from PIL import Image, ImageDraw, ImageFont
import os
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
TEAL = (14, 124, 110); NAVY = (18, 38, 58); ORANGE = (245, 165, 36); WHITE = (255, 255, 255)
def icon(size=512):
    s = 4; S = size * s
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, S - 1, S - 1], radius=int(S * 0.24), fill=TEAL)
    w = int(S * 0.095); pts = [(S * 0.25, S * 0.53), (S * 0.43, S * 0.70), (S * 0.74, S * 0.34)]
    d.line(pts, fill=WHITE, width=w, joint="curve")
    for p in (pts[0], pts[2]): d.ellipse([p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2], fill=WHITE)
    r = S * 0.075; c = (S * 0.76, S * 0.72)
    d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=ORANGE)
    return im.resize((size, size), Image.LANCZOS)
def lockup(height=120, dark=False):
    s = 4; H = height * s
    f = ImageFont.truetype(os.path.join(HERE, "PJS-800.ttf"), int(H * 0.62)); ic = icon(H)
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    w1 = tmp.textlength("ready", font=f); w2 = tmp.textlength("ku", font=f)
    W = int(H + H * 0.22 + w1 + w2 + H * 0.05)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); im.paste(ic, (0, 0), ic); d = ImageDraw.Draw(im)
    x = H + H * 0.22; y = H * 0.5
    d.text((x, y), "ready", font=f, fill=WHITE if dark else NAVY, anchor="lm")
    d.text((x + w1, y), "ku", font=f, fill=(94, 214, 196) if dark else TEAL, anchor="lm")
    return im.resize((W // s, height), Image.LANCZOS)
if __name__ == "__main__":
    icon(512).save(os.path.join(HERE, "readyku_icon.png"))
    lockup(120).save(os.path.join(HERE, "readyku_logo.png"))
    lockup(120, dark=True).save(os.path.join(HERE, "readyku_logo_dark.png"))
    print("done")
