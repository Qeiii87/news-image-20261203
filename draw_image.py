"""Draw the 3 December 2026 world-news image (1024x1024, Pillow only)."""
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = (246, 241, 227)
NAVY = (20, 38, 74)
GOLD = (201, 162, 39)
RED = (176, 42, 48)
INK = (30, 30, 30)
MUTED = (90, 90, 90)
WHITE = (255, 255, 255)
BORDER = (216, 210, 192)
SKY_TOP = (250, 196, 120)
SKY_MID = (240, 150, 110)
SKY_LOW = (214, 96, 92)

FONT_DIR = "/usr/share/fonts/truetype/dejavu/"
BOLD = FONT_DIR + "DejaVuSans-Bold.ttf"
REG = FONT_DIR + "DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, lines, x, y, fnt, fill, leading):
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


def sky_band(draw, x0, y0, x1, y1, steps=24):
    for i in range(steps):
        t = i / (steps - 1)
        r = int(SKY_TOP[0] + (SKY_LOW[0] - SKY_TOP[0]) * t)
        g = int(SKY_TOP[1] + (SKY_LOW[1] - SKY_TOP[1]) * t)
        b = int(SKY_TOP[2] + (SKY_LOW[2] - SKY_TOP[2]) * t)
        y_a = y0 + (y1 - y0) * i // steps
        y_b = y0 + (y1 - y0) * (i + 1) // steps
        draw.rectangle([x0, y_a, x1, y_b], fill=(r, g, b))


def skyline(draw, x0, y_base, x1, color):
    """Blocky city silhouette with a gate tower in the middle."""
    import random
    rnd = random.Random(7)
    x = x0
    while x < x1:
        bw = rnd.randint(28, 64)
        bh = rnd.randint(30, 95)
        draw.rectangle([x, y_base - bh, x + bw, y_base], fill=color)
        x += bw + rnd.randint(4, 12)
    # gate tower
    gx = (x0 + x1) // 2 - 34
    draw.rectangle([gx, y_base - 118, gx + 68, y_base], fill=color)
    draw.rectangle([gx - 10, y_base - 128, gx + 78, y_base - 118], fill=color)
    draw.rectangle([gx + 24, y_base - 62, gx + 44, y_base], fill=PAPER)


def flag(draw, x, y_top, y_base):
    draw.line([x, y_top, x, y_base], fill=INK, width=3)
    draw.polygon([(x, y_top), (x + 26, y_top + 8), (x, y_top + 16)], fill=RED)


def train_shape(draw, x0, y0, x1, y1):
    draw.rounded_rectangle([x0, y0, x1, y1], radius=10, fill=(28, 28, 34))
    for i in range(5):
        wx = x0 + 14 + i * 52
        draw.rectangle([wx, y0 + 12, wx + 34, y0 + 30], fill=(250, 220, 130))
    draw.ellipse([x1 - 26, y0 + 34, x1 - 6, y0 + 54], fill=(255, 240, 160))
    draw.line([x0 - 8, y1 + 12, x1 + 8, y1 + 12], fill=(70, 70, 70), width=4)
    draw.line([x0 - 8, y1 + 22, x1 + 8, y1 + 22], fill=(120, 120, 120), width=3)


def masthead(draw):
    draw.rectangle([0, 0, W, 118], fill=NAVY)
    draw.text((24, 24), "THE WORLD IN ONE DAY", font=font(BOLD, 52), fill=WHITE)
    draw.text((24, 84), "THURSDAY  \u00b7  3 DECEMBER 2026",
              font=font(REG, 22), fill=(210, 205, 190))
    draw.rectangle([0, 118, W, 124], fill=GOLD)


def lead_card(draw):
    x0, y0, x1, y1 = 24, 140, 1000, 452
    draw.rounded_rectangle([x0, y0, x1, y1], radius=10, fill=WHITE,
                           outline=BORDER, width=2)
    # painted scene on the right
    sx0, sy0, sx1, sy1 = 584, y0 + 14, x1 - 14, y1 - 14
    sky_band(draw, sx0, sy0, sx1, sy1)
    draw.ellipse([sx1 - 96, sy0 + 18, sx1 - 36, sy0 + 78], fill=(255, 236, 170))
    skyline(draw, sx0, sy1 - 58, sx1, (52, 40, 58))
    flag(draw, sx0 + 30, sy0 + 26, sy1 - 58)
    flag(draw, sx1 - 56, sy0 + 40, sy1 - 58)
    train_shape(draw, sx0 + 18, sy1 - 52, sx1 - 18, sy1 - 14)
    # headline text on the left
    tx = x0 + 24
    draw.text((tx, y0 + 22), "LEAD STORY", font=font(BOLD, 20), fill=RED)
    head = wrap(draw, "KIM JONG UN IN BEIJING", font(BOLD, 44), 520)
    y = draw_lines(draw, head, tx, y0 + 52, font(BOLD, 44), INK, 50)
    sub = ("First state visit to China in fifteen years \u2014 "
           "arrives by armoured train for talks with Xi Jinping.")
    lines = wrap(draw, sub, font(REG, 24), 520)
    draw_lines(draw, lines, tx, y + 8, font(REG, 24), MUTED, 30)


CARDS = [
    ("BUFFETT DIES AT 96",
     "Berkshire Hathaway's legendary investor dies; tributes pour in from world finance.",
     (34, 90, 60)),
    ("MICHAEL CAINE DIES AT 93",
     "Two-time Oscar winner, star of Alfie and The Dark Knight, dies aged 93.",
     (90, 60, 110)),
    ("QUAKE OFF ALASKA",
     "Magnitude 7.5 tremor near the Aleutian Islands triggers a tsunami warning.",
     (40, 110, 140)),
    ("UN: WAR CRIMES IN LEBANON",
     "UN report says Israel committed war crimes during its Lebanon campaign.",
     (150, 60, 50)),
    ("IRAN USED STARLINK",
     "Washington Post: Tehran used SpaceX satellites in attacks on US forces.",
     (60, 90, 120)),
    ("MYANMAR BUS CRASH",
     "At least 24 killed, students and staff among them, in a bus crash.",
     (170, 90, 40)),
]


def card(draw, x0, y0, w, h, title, body, chip):
    draw.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=8, fill=WHITE,
                           outline=BORDER, width=2)
    draw.rounded_rectangle([x0 + 16, y0 + 16, x0 + 80, y0 + 80], radius=6,
                           fill=chip)
    draw.text((x0 + 30, y0 + 30), title[0], font=font(BOLD, 34), fill=WHITE)
    tx = x0 + 96
    tlines = wrap(draw, title, font(BOLD, 24), w - 112)
    y = draw_lines(draw, tlines, tx, y0 + 14, font(BOLD, 24), INK, 28)
    blines = wrap(draw, body, font(REG, 20), w - 112)
    draw_lines(draw, blines, tx, y + 4, font(REG, 20), MUTED, 24)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    masthead(draw)
    lead_card(draw)
    xs = [24, 528]
    ys = [472, 644, 816]
    for i, (title, body, chip) in enumerate(CARDS):
        card(draw, xs[i % 2], ys[i // 2], 472, 158, title, body, chip)
    draw.text((W // 2, 988), "Drawn image \u2014 no photographs  \u00b7  "
              "The World in One Day  \u00b7  3 December 2026",
              font=font(REG, 18), fill=MUTED, anchor="ma")
    img.save("entry.png")
    print("wrote entry.png", img.size)


if __name__ == "__main__":
    main()
