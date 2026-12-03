"""Draw the 3 December 2026 world-news image (1024x1024 PNG).

Own layout, written from scratch for this edition: ink-blue broadsheet,
gold masthead, one lead story, six cards in two columns, one footer line.
No photos, no network: everything is drawn with Pillow primitives and text.
Run:  python3 draw_image.py   ->  writes entry.png next to this file.
"""

import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024
MARGIN = 36

INK = (13, 27, 46)
PANEL = (22, 40, 63)
GOLD = (232, 184, 75)
PAPER = (245, 245, 240)
MIST = (178, 194, 210)
FAINT = (140, 158, 178)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def load_font(size, bold=False):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


def wrap_text(draw, text, font, max_width):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    lines, current = [], ""
    for word in text.split(" "):
        trial = word if not current else current + " " + word
        if draw.textlength(trial, font=font) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def fit_lines(draw, text, font, max_width, max_lines):
    """Wrap text; shrink the font until it fits in max_lines."""
    size = font.size
    while size > 12:
        lines = wrap_text(draw, text, font, max_width)
        if len(lines) <= max_lines:
            return lines, font
        size -= 2
        font = load_font(size, bold=True)
    return wrap_text(draw, text, font, max_width), font


def draw_lines(draw, x, y, lines, font, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


def panel(draw, box, fill=PANEL):
    draw.rounded_rectangle(box, radius=10, fill=fill)


def paint_masthead(draw):
    title_font = load_font(62, bold=True)
    date_font = load_font(28, bold=True)
    draw.text((MARGIN, 26), "THE WORLD IN ONE DAY", font=title_font, fill=PAPER)
    draw.text((MARGIN, 102), "THURSDAY, 3 DECEMBER 2026",
              font=date_font, fill=GOLD)
    # Small globe motif at the top right: gold ring with meridian arcs.
    cx, cy, r = 922, 66, 36
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=GOLD, width=3)
    draw.arc([cx - r, cy - r, cx + r, cy + r], start=300, end=60,
             fill=GOLD, width=2)
    draw.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], outline=GOLD, width=2)
    draw.line([(MARGIN, 146), (W - MARGIN, 146)], fill=GOLD, width=3)


def paint_lead(draw):
    box = (MARGIN, 166, W - MARGIN, 396)
    panel(draw, box)
    draw.rectangle([MARGIN, 166, MARGIN + 8, 396], fill=GOLD)
    x = MARGIN + 28
    draw.text((x, 186), "LEAD  ·  CHINA — NORTH KOREA",
              font=load_font(20, bold=True), fill=GOLD)
    head_font = load_font(54, bold=True)
    draw.text((x, 216), "Kim Jong Un in Beijing",
              font=head_font, fill=PAPER)
    stand = ("First state visit to China in fifteen years — Xi Jinping "
             "welcomes him in Beijing and pledges stronger economic "
             "and diplomatic ties.")
    body_font = load_font(24)
    lines = wrap_text(draw, stand, body_font, W - MARGIN - x - 24)
    draw_lines(draw, x, 286, lines, body_font, MIST, 30)


CARDS = [
    ("UKRAINE", (224, 96, 110),
     "Strikes kill 24 across Ukraine",
     "Russian missiles and drones hit Kyiv; the German embassy is damaged."),
    ("INDIA", (232, 184, 75),
     "Lok Sabha passes delimitation bill",
     "363 votes for 850 seats and a 33% women's quota in parliament."),
    ("EUROPE", (96, 165, 224),
     "Estonia shuts its Russia border",
     "Crossings closed indefinitely over alleged sabotage and arson plots."),
    ("AFRICA", (64, 190, 178),
     "Boat capsizes off Mauritania",
     "At least 50 migrants dead and dozens missing after the sinking."),
    ("CALIFORNIA", (170, 140, 220),
     "Los Angeles faces flash floods",
     "Life-threatening warnings as a powerful winter storm hits the coast."),
    ("WASHINGTON", (120, 190, 110),
     "House votes on Epstein files",
     "Bill to force release of more files heads to President Trump's desk."),
]


def paint_card(draw, box, accent, kicker, headline, detail):
    panel(draw, box)
    draw.rectangle([box[0], box[1], box[2], box[1] + 6], fill=accent)
    x = box[0] + 20
    inner = box[2] - box[0] - 40
    draw.text((x, box[1] + 18), kicker,
              font=load_font(17, bold=True), fill=accent)
    head_font = load_font(25, bold=True)
    lines, head_font = fit_lines(draw, headline, head_font, inner, 2)
    y = draw_lines(draw, x, box[1] + 44, lines, head_font, PAPER, 30)
    body_font = load_font(19)
    detail_lines = wrap_text(draw, detail, body_font, inner)
    draw_lines(draw, x, y + 4, detail_lines[:2], body_font, MIST, 24)


def paint_grid(draw):
    col_w, row_h, gap = 456, 160, 20
    y0 = 416
    for i, (kicker, accent, headline, detail) in enumerate(CARDS):
        row, col = divmod(i, 2)
        x0 = MARGIN + col * (col_w + gap)
        y = y0 + row * (row_h + gap)
        paint_card(draw, (x0, y, x0 + col_w, y + row_h),
                   accent, kicker, headline, detail)


def paint_footer(draw):
    draw.line([(MARGIN, 952), (W - MARGIN, 952)], fill=GOLD, width=2)
    foot_font = load_font(19, bold=True)
    draw.text((MARGIN, 966), "ALSO · Oxford names 'slopaganda' Word of the Year 2026",
              font=foot_font, fill=GOLD)
    src_font = load_font(17)
    src = "BBC · WSJ · CNN · The Hindu"
    draw.text((W - MARGIN - draw.textlength(src, font=src_font), 968),
              src, font=src_font, fill=FAINT)


def main():
    img = Image.new("RGB", (W, H), INK)
    draw = ImageDraw.Draw(img)
    paint_masthead(draw)
    paint_lead(draw)
    paint_grid(draw)
    paint_footer(draw)
    img.save(OUT, format="PNG")
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()