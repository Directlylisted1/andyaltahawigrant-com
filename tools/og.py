# Generates tools/og.png, the 1200x630 social card, in the Broadside palette.
# Run again after a brand change: python tools/og.py
import os
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "og.png")
W, H = 1200, 630
M = 72

PAPER = (251, 250, 247)
INK = (35, 30, 26)
MUTED = (109, 99, 89)
RED = (181, 64, 42)
BLUE = (28, 66, 140)

img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)

wood = lambda s: ImageFont.truetype(r"C:\Windows\Fonts\impact.ttf", s)
sans_b = lambda s: ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", s)
sans = lambda s: ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", s)


def fit(text, width, maker, lo=20, hi=240):
    """Size the line so it fills the measure exactly, as wood type is fitted."""
    best = lo
    while lo <= hi:
        mid = (lo + hi) // 2
        if maker(mid).getlength(text) <= width:
            best, lo = mid, mid + 1
        else:
            hi = mid - 1
    return maker(best)


MEASURE = W - 2 * M

# the five-point rule over the bill
d.rectangle([M, M, W - M, M + 5], fill=INK)

# the mark: post and lintel, the inner opening struck in vermilion, on its rule
mx, my, s = M, 118, 2.0
d.rectangle([mx, my, mx + 24 * s, my + 24 * s], outline=INK, width=int(3 * s))
d.rectangle([mx + 8 * s, my + 11 * s, mx + 16 * s, my + 24 * s], outline=RED, width=int(3 * s))
d.rectangle([mx - 3, my + 25 * s, mx + 24 * s + 3, my + 25 * s + int(3 * s)], fill=INK)

wm = sans_b(34)
tx = mx + 24 * s + 28
d.text((tx, my + 10), "ANDY ALTAHAWI ", font=wm, fill=INK)
d.text((tx + wm.getlength("ANDY ALTAHAWI "), my + 10), "GRANT", font=wm, fill=RED)

# the two fitted lines, each in its own ink
l1, l2 = "EDUCATION, LEGAL ACCESS,", "ECONOMIC OPPORTUNITY"
f1, f2 = fit(l1, MEASURE, wood), fit(l2, MEASURE, wood)
y = 258
d.text((M, y), l1, font=f1, fill=RED)
y += int(f1.size * 0.86)
d.text((M, y), l2, font=f2, fill=BLUE)
y += int(f2.size * 0.86) + 34

# the small print
d.text((M, y), "A grant-making initiative in formation. No application is open yet.",
       font=sans(27), fill=INK)

# the foot: a hair rule and the address
d.rectangle([M, H - M - 42, W - M, H - M - 41], fill=(214, 209, 200))
d.text((M, H - M - 30), "andyaltahawigrant.com", font=sans_b(23), fill=MUTED)
d.text((W - M - sans(23).getlength("Education. Legal access. Opportunity."), H - M - 30),
       "Education. Legal access. Opportunity.", font=sans(23), fill=MUTED)

img.save(OUT, "PNG", optimize=True)
print("wrote %s (%dx%d)" % (OUT, W, H))


# the home-screen icon, in the same mark
ICON = os.path.join(os.path.dirname(os.path.abspath(__file__)), "icon-192.png")
S = 192
ic = Image.new("RGB", (S, S), PAPER)
di = ImageDraw.Draw(ic)
k = 4.6
ox, oy = 34, 30
di.rectangle([ox, oy, ox + 24 * k, oy + 24 * k], outline=INK, width=int(3 * k))
di.rectangle([ox + 8 * k, oy + 11 * k, ox + 16 * k, oy + 24 * k], outline=RED, width=int(3 * k))
di.rectangle([ox - 6, oy + 25 * k, ox + 24 * k + 6, oy + 25 * k + int(3 * k)], fill=INK)
ic.save(ICON, "PNG", optimize=True)
print("wrote %s (%dx%d)" % (ICON, S, S))
