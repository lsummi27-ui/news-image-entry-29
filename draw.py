#!/usr/bin/env python3
"""Render the 29 November 2026 front page of THE WORLD TODAY (1024x1024).

Pass 2 (revision): flow-based layout with a y cursor so sections can never
overlap; masthead fitted to the page width; shorter lead deck/body and
one-line grid headlines so everything fits above the footer.
"""
import math
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (253, 253, 248)
INK = (17, 17, 17)
NAVY = (26, 42, 74)
RED = (176, 30, 36)
GREY = (85, 85, 85)
MARGIN = 36

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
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


def draw_wrapped(draw, x, y, text, fnt, max_w, leading, fill=INK):
    lines = wrap(draw, text, fnt, max_w)
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


def rule(draw, x0, y, x1, w=2, fill=INK):
    draw.line([(x0, y), (x1, y)], fill=fill, width=w)


def fit_font(draw, path, text, start_size, max_w):
    """Largest size at or below start_size whose text fits max_w."""
    size = start_size
    while size > 10 and draw.textlength(text, font=font(path, size)) > max_w:
        size -= 2
    return font(path, size)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    x0, x1 = MARGIN, W - MARGIN
    cw = x1 - x0  # content width = 952

    # ---- top info line ----
    f_small = font(SANS, 15)
    f_small_b = font(SANS_B, 15)
    d.text((x0, 22), "No. 333", font=f_small, fill=GREY)
    date_txt = "SUNDAY 29 NOVEMBER 2026"
    dw = d.textlength(date_txt, font=f_small_b)
    d.text(((W - dw) / 2, 22), date_txt, font=f_small_b, fill=GREY)
    d.text((x1 - d.textlength("PRICE $2", font=f_small), 22), "PRICE $2",
           font=f_small, fill=GREY)
    rule(d, x0, 48, x1, 2)

    # ---- masthead, fitted to the content width ----
    title = "THE WORLD TODAY"
    f_mast = fit_font(d, SERIF_B, title, 88, cw)
    tw = d.textlength(title, font=f_mast)
    d.text(((W - tw) / 2, 58), title, font=f_mast, fill=NAVY)
    rule(d, x0, 158, x1, 3)
    f_tag = font(SERIF, 20)
    tag = "World news in one page  •  Sunday 29 November 2026"
    tw = d.textlength(tag, font=f_tag)
    d.text(((W - tw) / 2, 168), tag, font=f_tag, fill=GREY)
    rule(d, x0, 200, x1, 1)

    # ---- lead story (flow layout from y = 212) ----
    y = 212
    lead_w = 560
    d.text((x0, y), "EARTHQUAKE  •  SOUTHERN CALIFORNIA",
           font=font(SANS_B, 18), fill=RED)
    y += 30
    f_head = font(SERIF_B, 50)
    d.text((x0, y), "Magnitude 5.0 quake", font=f_head, fill=INK)
    y += 56
    d.text((x0, y), "shakes Los Angeles", font=f_head, fill=INK)
    y += 58
    y = draw_wrapped(d, x0, y,
                     "A Delta jet aborts its landing at LAX; the airport is "
                     "damaged and a refinery burns.",
                     font(SERIF, 22), lead_w, 29, fill=(40, 40, 40))
    y += 6
    y = draw_wrapped(d, x0, y,
                     "A magnitude 5.0 quake struck off the coast near "
                     "Manhattan Beach on Sunday, shaking Los Angeles. "
                     "Aftershocks followed.",
                     font(SANS, 18), lead_w, 25)
    lead_bottom = y

    # seismograph illustration, right of the lead text
    ax0, ay0, ax1, ay1 = 640, 212, x1, 458
    d.rectangle([ax0, ay0, ax1, ay1], outline=INK, width=2,
                fill=(245, 242, 232))
    d.text((ax0 + 12, ay0 + 10), "SEISMOGRAPH — 5.0", font=font(SANS_B, 15),
           fill=GREY)
    d.text((ax0 + 12, ay0 + 32), "OFF MANHATTAN BEACH", font=font(SANS, 14),
           fill=GREY)
    pts = []
    cx = ax0 + 14
    base = ay0 + 150
    while cx < ax1 - 14:
        t = (cx - ax0) / (ax1 - ax0)
        amp = 8 + 70 * math.exp(-((t - 0.45) ** 2) / 0.008)
        yy = base + (amp if int(cx) % 2 == 0 else -amp) * (
            0.4 + 0.6 * abs(math.sin(cx * 0.35)))
        pts.append((cx, yy))
        cx += 6
    d.line(pts, fill=RED, width=3)
    d.line([(ax0 + 10, base), (ax1 - 10, base)], fill=GREY, width=1)
    d.text((ax0 + 12, ay1 - 30), "AFTERSHOCKS FOLLOW", font=font(SANS_B, 14),
           fill=RED)
    d.text((ax0 + 12, ay1 + 8), "LAX landing aborted", font=font(SANS, 15),
           fill=GREY)

    y = max(lead_bottom, ay1 + 30) + 12
    rule(d, x0, y, x1, 2)
    y += 14

    # ---- two mid stories ----
    mid_w = (cw - 24) // 2
    f_mid_head = font(SERIF_B, 26)
    f_mid_body = font(SANS, 17)
    y_mid = y
    y1 = draw_wrapped(d, x0, y_mid, "Macy's 100th parade marches on — two days late",
                      f_mid_head, mid_w, 31)
    y1 = draw_wrapped(d, x0, y1 + 4,
                      "The centenary parade was held on Saturday after the "
                      "storm delay, the first time outside its date.",
                      f_mid_body, mid_w, 23)
    x2 = x0 + mid_w + 24
    y2 = draw_wrapped(d, x2, y_mid, "Eisenkot and Netanyahu to hold coalition talks",
                      f_mid_head, mid_w, 31)
    y2 = draw_wrapped(d, x2, y2 + 4,
                      "The two men meet on Sunday after a rotating-prime-"
                      "minister offer, in a new bid to form a government.",
                      f_mid_body, mid_w, 23)
    y = max(y1, y2) + 12
    rule(d, x0, y, x1, 2)
    y += 14

    # ---- world grid: 2 columns x 3 rows, one-line headlines ----
    stories = [
        ("AUSTRALIA", "Labor crushed in key state vote",
         "Ruling Labor suffered a crushing defeat in a key state election, "
         "a sharp setback for the government."),
        ("BRITAIN", "Pensions department hit by cyber attack",
         "The UK pensions department confirmed a cyber attack, the latest "
         "strike on a government service."),
        ("GULF", "Saudi and Houthis trade strikes",
         "Saudi Arabia intercepted missiles as the Houthis claimed attacks "
         "on Riyadh airport and energy sites."),
        ("UKRAINE WAR", "Russia downs 1,200 drones",
         "Moscow said it shot down 1,200+ Ukrainian drones; Kyiv has hit 40 "
         "Russian oil and arms sites in 50 days."),
        ("MYANMAR", "Airstrikes kill more than 35 civilians",
         "Military airstrikes killed at least 35 civilians, from a school "
         "to a wedding house, in the latest attacks."),
        ("JAPAN", "Births rise for first time in 11 years",
         "Japan's births rose for the first time in eleven years, a rare "
         "bright spot in its long demographic slide."),
    ]
    f_k = font(SANS_B, 15)
    f_h = font(SERIF_B, 20)
    f_b = font(SANS, 15)
    row_top = y
    for i, (kick, head, body) in enumerate(stories):
        col = i % 2
        row = i // 2
        sx = x0 + col * (mid_w + 24)
        sy = row_top + row * 82
        d.text((sx, sy), kick, font=f_k, fill=RED)
        sy = draw_wrapped(d, sx, sy + 18, head, f_h, mid_w, 24)
        draw_wrapped(d, sx, sy + 2, body, f_b, mid_w, 19)
    y = row_top + 3 * 82 + 6
    rule(d, x0, y, x1, 1)
    y += 12

    # ---- one-liner strip (one short block, two lines) ----
    f_one = font(SANS, 13)
    y = draw_wrapped(d, x0, y,
                     "INDIA widens crackdown on infected bottled water  •  "
                     "HONG KONG plans citywide checks after the Tuen Mun fire  •  "
                     "TAIWAN votes in local elections  •  SEOUL watches for a "
                     "Kim visit  •  IRAN used Starlink in attacks on US forces",
                     f_one, cw, 17, fill=GREY)
    assert y < 980, f"content overflows footer: bottom y={y}"

    # ---- footer ----
    rule(d, x0, 992, x1, 1)
    f_foot = font(SANS, 13)
    foot = ("THE WORLD TODAY  •  Sunday 29 November 2026  •  "
            "All the day's news, in one image")
    fw = d.textlength(foot, font=f_foot)
    d.text(((W - fw) / 2, 1000), foot, font=f_foot, fill=GREY)

    img.save("/home/hatch/workspace/makefun-news-image-29/entry/entry.png")
    print("saved entry.png", img.size, "content bottom y =", y)


if __name__ == "__main__":
    main()
