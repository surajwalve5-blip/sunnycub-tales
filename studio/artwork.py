"""Reusable adorable storybook 2D illustration & animation primitives for SunnyCub Tales."""
import math
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUTLINE = (74, 49, 33, 255)  # Warm chocolate storybook outline
WHITE = (255, 255, 255, 255)
CREAM = (255, 245, 224, 255)

_FONT_CANDIDATES = [
    r"C:\Windows\Fonts\ARLRDBD.TTF",
    r"C:\Windows\Fonts\comicbd.ttf",
    r"C:\Windows\Fonts\arialbd.ttf",
    "/usr/share/fonts/truetype/quicksand/Quicksand-Bold.ttf",
    "/usr/share/fonts/truetype/nunito/Nunito-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansRounded-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]
FONT_ROUND = next((p for p in _FONT_CANDIDATES if os.path.exists(p)), _FONT_CANDIDATES[-1])
FONT_COMIC_BD = FONT_ROUND
FONT_SEGOE_BLK = FONT_ROUND


def get_font(path: str, size: int):
    for candidate in (path, FONT_ROUND, *_FONT_CANDIDATES):
        if candidate and os.path.exists(candidate):
            try:
                return ImageFont.truetype(candidate, size)
            except Exception:
                continue
    return ImageFont.load_default()


def lerp(a, b, t):
    return a + (b - a) * t


def lerp_color(c1, c2, t):
    t = max(0.0, min(1.0, t))
    return tuple(int(lerp(c1[i], c2[i], t)) for i in range(len(c1)))


def draw_vertical_gradient(w, h, top_rgb, mid_rgb, bot_rgb, mid_pos=0.55):
    img = Image.new("RGBA", (w, h))
    px = img.load()
    # Fast column-strip fill via PIL lines
    d = ImageDraw.Draw(img)
    for y in range(h):
        f = y / max(1, h - 1)
        if f <= mid_pos:
            c = lerp_color(top_rgb, mid_rgb, f / mid_pos)
        else:
            c = lerp_color(mid_rgb, bot_rgb, (f - mid_pos) / max(1e-6, 1 - mid_pos))
        d.line([(0, y), (w, y)], fill=(*c, 255))
    return img


def draw_soft_shadow(draw, cx, cy, rx, ry, alpha=55):
    draw.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(60, 85, 45, alpha))


def draw_cloud(draw, cx, cy, scale=1.0, tint=(255, 255, 255, 245)):
    puffs = [
        (-52, 10, 34),
        (-22, -14, 42),
        (18, -10, 38),
        (48, 12, 30),
        (0, 14, 38),
    ]
    shadow = (max(0, tint[0] - 18), max(0, tint[1] - 12), max(0, tint[2] - 4), tint[3])
    for ox, oy, r in puffs:
        x, y, rr = cx + ox * scale, cy + (oy + 5) * scale, r * scale
        draw.ellipse([x - rr, y - rr, x + rr, y + rr], fill=shadow)
    for ox, oy, r in puffs:
        x, y, rr = cx + ox * scale, cy + oy * scale, r * scale
        draw.ellipse([x - rr, y - rr, x + rr, y + rr], fill=tint)


def draw_sun(draw, cx, cy, r=70, t=0.0):
    # Rotating gentle rays first (under soft center glow)
    num_rays = 12
    for i in range(num_rays):
        ang = t * 0.25 + i * (2 * math.pi / num_rays)
        r1 = r + 10
        r2 = r + 48 + 10 * math.sin(t * 2.5 + i)
        x1, y1 = cx + math.cos(ang) * r1, cy + math.sin(ang) * r1
        x2, y2 = cx + math.cos(ang) * r2, cy + math.sin(ang) * r2
        draw.line([(x1, y1), (x2, y2)], fill=(255, 224, 92, 235), width=max(5, int(r * 0.16)))
    # Soft outer glow rings
    for extra, alpha in [(52, 30), (26, 55)]:
        rr = r + extra + 4 * math.sin(t * 1.8)
        draw.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(255, 236, 132, alpha))
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 214, 64, 255), outline=(245, 174, 34, 255), width=4)
    draw.ellipse([cx - r * 0.72, cy - r * 0.72, cx + r * 0.2, cy + r * 0.2], fill=(255, 240, 148, 125))


def draw_rainbow(draw, cx, cy, radius, thickness=22, alpha=165):
    colors = [
        (255, 105, 110),
        (255, 176, 86),
        (255, 230, 96),
        (124, 222, 134),
        (106, 194, 255),
        (168, 142, 255),
    ]
    for i, col in enumerate(colors):
        r = radius - i * (thickness - 2)
        bbox = [cx - r, cy - r, cx + r, cy + r]
        draw.arc(bbox, start=180, end=360, fill=(*col, alpha), width=thickness)


def draw_hills(draw, w, h, palette="day", t=0.0):
    if palette == "sunset":
        far_c = (158, 176, 112, 255)
        mid_c = (128, 166, 82, 255)
        near_c = (104, 152, 68, 255)
    else:
        far_c = (132, 210, 112, 255)
        mid_c = (98, 192, 82, 255)
        near_c = (78, 172, 68, 255)

    # Far hill
    pts_far = [(0, h)]
    for x in range(0, w + 40, 40):
        y = h * 0.59 + math.sin(x / w * math.pi * 2.1 + 0.3) * h * 0.055
        pts_far.append((x, y))
    pts_far.append((w, h))
    draw.polygon(pts_far, fill=far_c)

    # Mid hill
    pts_mid = [(0, h)]
    for x in range(0, w + 40, 40):
        y = h * 0.66 + math.cos(x / w * math.pi * 1.9 - 0.5) * h * 0.05
        pts_mid.append((x, y))
    pts_mid.append((w, h))
    draw.polygon(pts_mid, fill=mid_c)

    # Near meadow
    pts_near = [(0, h)]
    for x in range(0, w + 40, 40):
        y = h * 0.74 + math.sin(x / w * math.pi * 1.3 + 1.0) * h * 0.032
        pts_near.append((x, y))
    pts_near.append((w, h))
    draw.polygon(pts_near, fill=near_c)

    # Soft sunny highlights on grass
    draw.ellipse([w * 0.1, h * 0.76, w * 0.9, h * 1.15], fill=(near_c[0] + 22, near_c[1] + 22, near_c[2] + 10, 90))


def draw_tree(draw, x, base_y, scale=1.0, leaf_color=(68, 168, 76, 255), highlight=(104, 206, 98, 255)):
    tw = 30 * scale
    th = 120 * scale
    draw.rounded_rectangle(
        [x - tw * 0.5, base_y - th - 40 * scale, x + tw * 0.5, base_y],
        radius=int(10 * scale),
        fill=(146, 96, 60, 255),
        outline=OUTLINE,
        width=max(2, int(3 * scale)),
    )
    clusters = [
        (-48, -th - 18, 52),
        (46, -th - 12, 48),
        (-18, -th - 62, 56),
        (24, -th - 56, 52),
        (0, -th - 22, 62),
    ]
    w_out = max(2, int(4 * scale))
    for ox, oy, r in clusters:
        cx, cy, rr = x + ox * scale, base_y + oy * scale, r * scale
        draw.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=OUTLINE)
    for ox, oy, r in clusters:
        cx, cy, rr = x + ox * scale, base_y + oy * scale, r * scale - w_out
        draw.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=leaf_color)
    for ox, oy, r in [(-20, -th - 64, 28), (18, -th - 54, 22), (-44, -th - 26, 20)]:
        cx, cy, rr = x + ox * scale, base_y + oy * scale, r * scale
        draw.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=highlight)


def draw_flower(draw, x, y, scale=1.0, petal_color=(255, 210, 220, 255), sway=0.0):
    top_x = x + math.sin(sway) * 8 * scale
    top_y = y - 28 * scale
    draw.line([(x, y), (top_x, top_y)], fill=(48, 134, 52, 255), width=max(2, int(4 * scale)))
    # Tiny leaves
    draw.ellipse([x - 10 * scale, y - 14 * scale, x, y - 6 * scale], fill=(78, 178, 72, 255))
    pr = 7.5 * scale
    for i in range(5):
        ang = i * (2 * math.pi / 5) + sway * 0.1
        px = top_x + math.cos(ang) * 9 * scale
        py = top_y + math.sin(ang) * 9 * scale
        draw.ellipse([px - pr, py - pr, px + pr, py + pr], fill=petal_color, outline=OUTLINE, width=max(1, int(1.5 * scale)))
    cr = 6 * scale
    draw.ellipse([top_x - cr, top_y - cr, top_x + cr, top_y + cr], fill=(255, 212, 66, 255), outline=OUTLINE, width=max(1, int(1.5 * scale)))


def draw_strawberry(draw, cx, cy, scale=1.0):
    r = 14 * scale
    pts = [
        (cx, cy + r * 1.15),
        (cx - r * 0.95, cy - r * 0.05),
        (cx - r * 0.72, cy - r * 0.78),
        (cx, cy - r * 0.62),
        (cx + r * 0.72, cy - r * 0.78),
        (cx + r * 0.95, cy - r * 0.05),
    ]
    draw.polygon(pts, fill=(238, 56, 68, 255), outline=OUTLINE)
    # Rounded cheeks
    draw.ellipse([cx - r * 0.96, cy - r * 0.72, cx + r * 0.96, cy + r * 0.65], fill=(242, 64, 76, 255), outline=OUTLINE, width=max(1, int(2.2 * scale)))
    # Tip overlap
    draw.polygon([(cx - r * 0.75, cy + r * 0.12), (cx, cy + r * 1.05), (cx + r * 0.75, cy + r * 0.12)], fill=(242, 64, 76, 255))
    # Tiny glossy highlight
    draw.ellipse([cx - r * 0.55, cy - r * 0.42, cx - r * 0.18, cy + r * 0.05], fill=(255, 165, 170, 220))
    # Seeds
    for sx, sy in [(-0.35, 0.15), (0.0, 0.35), (0.35, 0.12), (-0.15, -0.15), (0.28, -0.2)]:
        px, py = cx + sx * r, cy + sy * r
        draw.ellipse([px - 1.8 * scale, py - 2.6 * scale, px + 1.8 * scale, py + 2.6 * scale], fill=(255, 228, 128, 255))
    # Leafy cap
    draw.polygon([
        (cx, cy - r * 1.15),
        (cx - r * 0.25, cy - r * 0.78),
        (cx - r * 0.72, cy - r * 0.85),
        (cx - r * 0.28, cy - r * 0.55),
        (cx, cy - r * 0.38),
        (cx + r * 0.28, cy - r * 0.55),
        (cx + r * 0.72, cy - r * 0.85),
        (cx + r * 0.25, cy - r * 0.78),
    ], fill=(64, 176, 72, 255), outline=OUTLINE)


def draw_berry_bush(draw, cx, cy, scale=1.0, show_berries=True):
    w_out = max(2, int(4 * scale))
    blobs = [
        (-90, 12, 66),
        (88, 14, 62),
        (-45, -36, 70),
        (42, -32, 68),
        (0, 16, 74),
    ]
    for ox, oy, r in blobs:
        draw.ellipse([cx + (ox - r) * scale, cy + (oy - r) * scale, cx + (ox + r) * scale, cy + (oy + r) * scale], fill=OUTLINE)
    for ox, oy, r in blobs:
        rr = r * scale - w_out
        draw.ellipse([cx + ox * scale - rr, cy + oy * scale - rr, cx + ox * scale + rr, cy + oy * scale + rr], fill=(56, 158, 68, 255))
    for ox, oy, r in [(-46, -42, 34), (36, -38, 30), (-6, 0, 32)]:
        draw.ellipse([cx + (ox - r) * scale, cy + (oy - r) * scale, cx + (ox + r) * scale, cy + (oy + r) * scale], fill=(92, 194, 88, 255))
    if show_berries:
        berry_pos = [
            (-92, 0), (-58, -42), (-22, -10), (14, -48),
            (54, -22), (90, 8), (-42, 30), (18, 28), (64, 34),
            (-10, -56), (-76, 36),
        ]
        for bx, by in berry_pos:
            draw_strawberry(draw, cx + bx * scale, cy + by * scale, scale=scale * 1.15)


def draw_basket(draw, cx, cy, scale=1.0, full=True):
    w_out = max(2, int(4 * scale))
    # Handle
    draw.arc([cx - 56 * scale, cy - 108 * scale, cx + 56 * scale, cy + 4 * scale], start=180, end=360, fill=OUTLINE, width=int(18 * scale))
    draw.arc([cx - 56 * scale, cy - 108 * scale, cx + 56 * scale, cy + 4 * scale], start=180, end=360, fill=(198, 142, 82, 255), width=int(10 * scale))
    if full:
        for bx, by in [(-38, -26), (-12, -34), (18, -32), (40, -22), (-22, -12), (4, -18), (28, -10)]:
            draw_strawberry(draw, cx + bx * scale, cy + by * scale, scale=scale * 1.05)
    # Woven body
    pts = [
        (cx - 66 * scale, cy - 12 * scale),
        (cx + 66 * scale, cy - 12 * scale),
        (cx + 48 * scale, cy + 52 * scale),
        (cx - 48 * scale, cy + 52 * scale),
    ]
    draw.polygon(pts, fill=(214, 158, 92, 255), outline=OUTLINE)
    for y_off in [4, 20, 36]:
        draw.line([(cx - (60 - y_off * 0.25) * scale, cy + y_off * scale),
                   (cx + (60 - y_off * 0.25) * scale, cy + y_off * scale)],
                  fill=(162, 108, 56, 255), width=max(2, int(3 * scale)))
    for x_off in [-32, 0, 32]:
        draw.line([(cx + x_off * scale, cy - 10 * scale), (cx + x_off * 0.75 * scale, cy + 50 * scale)],
                  fill=(162, 108, 56, 255), width=max(2, int(3 * scale)))
    # Top rim
    draw.rounded_rectangle([cx - 72 * scale, cy - 22 * scale, cx + 72 * scale, cy - 2 * scale],
                           radius=int(10 * scale), fill=(228, 174, 104, 255), outline=OUTLINE, width=w_out)


def draw_eyes(draw, cx, ey, spacing, r, blink=False, mood="happy"):
    for side in (-1, 1):
        ex = cx + side * spacing
        if blink:
            draw.arc([ex - r, ey - r * 0.6, ex + r, ey + r * 0.7], start=10, end=170, fill=OUTLINE, width=max(2, int(r * 0.4)))
        elif mood == "super_happy":
            draw.arc([ex - r * 1.1, ey - r * 0.7, ex + r * 1.1, ey + r * 0.9], start=190, end=350, fill=OUTLINE, width=max(2, int(r * 0.42)))
        else:
            # Big sparkling cartoon eye
            draw.ellipse([ex - r, ey - r * 1.12, ex + r, ey + r * 1.12], fill=(42, 28, 20, 255))
            draw.ellipse([ex - r * 0.48, ey - r * 0.78, ex + r * 0.16, ey - r * 0.12], fill=WHITE)
            draw.ellipse([ex + r * 0.1, ey + r * 0.25, ex + r * 0.42, ey + r * 0.56], fill=(255, 255, 255, 210))


def draw_sunny(draw, cx, cy, scale=1.0, mood="happy", blink=False, wave_angle=0.0, hold_arms=False, head_only=False, t=0.0):
    """Draw Sunny the adorable golden-brown bear cub wearing a coral-red knitted scarf."""
    FUR = (206, 138, 72, 255)
    FUR_DARK = (176, 108, 48, 255)
    FUR_LIGHT = (248, 222, 180, 255)
    SCARF = (238, 86, 78, 255)
    SCARF_STRIPE = (255, 168, 122, 255)
    w_out = max(2, int(4.5 * scale))

    if not head_only:
        # Feet
        for side in (-1, 1):
            fx = cx + side * 38 * scale
            fy = cy + 128 * scale
            draw.ellipse([fx - 26 * scale, fy - 18 * scale, fx + 26 * scale, fy + 18 * scale],
                         fill=FUR_DARK, outline=OUTLINE, width=w_out)
            draw.ellipse([fx - 13 * scale, fy - 8 * scale, fx + 13 * scale, fy + 10 * scale],
                         fill=(238, 188, 152, 255))

        # Arms
        if hold_arms:
            # Hugging inward arms
            for side in (-1, 1):
                ax = cx + side * 66 * scale
                ay = cy + 44 * scale
                draw.ellipse([ax - 24 * scale, ay - 38 * scale, ax + 24 * scale, ay + 36 * scale],
                             fill=FUR, outline=OUTLINE, width=w_out)
        else:
            # Left arm gentle sway
            lx = cx - 78 * scale
            ly = cy + 44 * scale + math.sin(t * 2.5) * 4 * scale
            draw.ellipse([lx - 22 * scale, ly - 40 * scale, lx + 22 * scale, ly + 42 * scale],
                         fill=FUR, outline=OUTLINE, width=w_out)
            # Right arm waving!
            wy = cy + (18 - wave_angle * 48) * scale
            wx = cx + (82 + wave_angle * 16) * scale
            draw.ellipse([wx - 22 * scale, wy - 44 * scale, wx + 22 * scale, wy + 34 * scale],
                         fill=FUR, outline=OUTLINE, width=w_out)

        # Round cozy torso
        draw.ellipse([cx - 72 * scale, cy - 8 * scale, cx + 72 * scale, cy + 126 * scale],
                     fill=FUR, outline=OUTLINE, width=w_out)
        # Cream tummy patch
        draw.ellipse([cx - 46 * scale, cy + 20 * scale, cx + 46 * scale, cy + 108 * scale],
                     fill=FUR_LIGHT)

        # Swaying scarf tail
        tail_sway = math.sin(t * 3.0) * 8 * scale
        pts_tail = [
            (cx + 22 * scale, cy + 6 * scale),
            (cx + 48 * scale, cy + 6 * scale),
            (cx + 58 * scale + tail_sway, cy + 72 * scale),
            (cx + 28 * scale + tail_sway, cy + 66 * scale),
        ]
        draw.polygon(pts_tail, fill=SCARF, outline=OUTLINE)
        draw.line([(cx + 30 * scale + tail_sway * 0.7, cy + 48 * scale),
                   (cx + 52 * scale + tail_sway * 0.7, cy + 51 * scale)],
                  fill=SCARF_STRIPE, width=max(2, int(6 * scale)))

    # Head center
    hc_y = cy - 72 * scale if not head_only else cy + 10 * scale

    # Ears
    for side in (-1, 1):
        ex = cx + side * 64 * scale
        ey = hc_y - 62 * scale
        draw.ellipse([ex - 30 * scale, ey - 30 * scale, ex + 30 * scale, ey + 30 * scale],
                     fill=FUR, outline=OUTLINE, width=w_out)
        draw.ellipse([ex - 16 * scale, ey - 16 * scale, ex + 16 * scale, ey + 16 * scale],
                     fill=(242, 168, 162, 255))

    # Scarf collar
    draw.rounded_rectangle([cx - 58 * scale, hc_y + 52 * scale, cx + 58 * scale, hc_y + 84 * scale],
                           radius=int(16 * scale), fill=SCARF, outline=OUTLINE, width=w_out)
    draw.line([(cx - 42 * scale, hc_y + 68 * scale), (cx + 42 * scale, hc_y + 68 * scale)],
              fill=SCARF_STRIPE, width=max(2, int(5 * scale)))

    # Round adorable head
    draw.ellipse([cx - 86 * scale, hc_y - 74 * scale, cx + 86 * scale, hc_y + 72 * scale],
                 fill=FUR, outline=OUTLINE, width=w_out)
    # Soft head fur highlight
    draw.ellipse([cx - 44 * scale, hc_y - 64 * scale, cx + 16 * scale, hc_y - 34 * scale],
                 fill=(226, 164, 96, 120))
    # Cream muzzle
    draw.ellipse([cx - 38 * scale, hc_y + 2 * scale, cx + 38 * scale, hc_y + 56 * scale],
                 fill=FUR_LIGHT)
    # Rosy cheeks
    for side in (-1, 1):
        rx = cx + side * 54 * scale
        draw.ellipse([rx - 14 * scale, hc_y + 8 * scale, rx + 14 * scale, hc_y + 26 * scale],
                     fill=(255, 152, 146, 155))
    # Nose
    draw.ellipse([cx - 13 * scale, hc_y + 4 * scale, cx + 13 * scale, hc_y + 22 * scale],
                 fill=(72, 42, 28, 255))
    draw.ellipse([cx - 7 * scale, hc_y + 6 * scale, cx - 1 * scale, hc_y + 11 * scale],
                 fill=(255, 255, 255, 190))

    # Eyes
    draw_eyes(draw, cx, hc_y - 12 * scale, 34 * scale, 11 * scale, blink=blink, mood=mood)

    # Mouth
    if mood in ("happy", "super_happy"):
        draw.arc([cx - 22 * scale, hc_y + 16 * scale, cx + 22 * scale, hc_y + 42 * scale],
                 start=12, end=168, fill=OUTLINE, width=max(2, int(4 * scale)))
    elif mood == "surprised":
        draw.ellipse([cx - 10 * scale, hc_y + 24 * scale, cx + 10 * scale, hc_y + 44 * scale],
                     fill=(186, 86, 86, 255), outline=OUTLINE, width=max(2, int(3 * scale)))
    elif mood == "shy":
        draw.arc([cx - 14 * scale, hc_y + 28 * scale, cx + 14 * scale, hc_y + 40 * scale],
                 start=200, end=340, fill=OUTLINE, width=max(2, int(3.5 * scale)))
    elif mood == "thinking":
        draw.line([(cx - 12 * scale, hc_y + 32 * scale), (cx + 12 * scale, hc_y + 30 * scale)],
                  fill=OUTLINE, width=max(2, int(3.5 * scale)))


def draw_pip(draw, cx, cy, scale=1.0, wing_flap=0.0, facing=1, mood="happy"):
    """Draw Pip the tiny round bright blue songbird."""
    BODY = (68, 174, 242, 255)
    BELLY = (214, 242, 255, 255)
    WING = (38, 134, 206, 255)
    BEAK = (255, 192, 54, 255)
    w_out = max(2, int(3.5 * scale))

    # Tail feathers
    tx = cx - facing * 34 * scale
    draw.polygon([(tx, cy), (tx - facing * 22 * scale, cy - 14 * scale), (tx - facing * 18 * scale, cy + 8 * scale)],
                 fill=WING, outline=OUTLINE)
    # Little legs
    for ox in (-8, 8):
        draw.line([(cx + ox * scale, cy + 28 * scale), (cx + ox * scale, cy + 44 * scale)],
                  fill=(238, 146, 56, 255), width=max(2, int(4 * scale)))
    # Round body
    draw.ellipse([cx - 34 * scale, cy - 30 * scale, cx + 34 * scale, cy + 32 * scale],
                 fill=BODY, outline=OUTLINE, width=w_out)
    # Head tuft crest
    draw.ellipse([cx - 8 * scale, cy - 42 * scale, cx + 8 * scale, cy - 22 * scale],
                 fill=BODY, outline=OUTLINE, width=w_out)
    # Belly
    draw.ellipse([cx - 20 * scale, cy - 2 * scale, cx + 22 * scale, cy + 28 * scale], fill=BELLY)
    # Wing (flapping!)
    wy = cy - wing_flap * 20 * scale
    wx0, wx1 = cx - facing * 28 * scale, cx + facing * 4 * scale
    draw.ellipse([min(wx0, wx1), wy - 8 * scale, max(wx0, wx1), wy + 18 * scale],
                 fill=WING, outline=OUTLINE, width=w_out)
    # Beak
    bx = cx + facing * 30 * scale
    draw.polygon([(bx - facing * 2 * scale, cy - 8 * scale),
                  (bx + facing * 18 * scale, cy - 2 * scale),
                  (bx - facing * 2 * scale, cy + 6 * scale)],
                 fill=BEAK, outline=OUTLINE)
    # Eye
    ex = cx + facing * 14 * scale
    ey = cy - 8 * scale
    if mood == "sad":
        draw.ellipse([ex - 6 * scale, ey - 6 * scale, ex + 6 * scale, ey + 6 * scale], fill=(32, 24, 20, 255))
        draw.ellipse([ex - 3 * scale, ey - 4 * scale, ex + 1 * scale, ey], fill=WHITE)
        draw.line([(ex - 8 * scale, ey - 10 * scale), (ex + 8 * scale, ey - 14 * scale)],
                  fill=OUTLINE, width=max(2, int(3 * scale)))
    else:
        draw.ellipse([ex - 6.5 * scale, ey - 6.5 * scale, ex + 6.5 * scale, ey + 6.5 * scale], fill=(32, 24, 20, 255))
        draw.ellipse([ex - 3 * scale, ey - 4.5 * scale, ex + 1 * scale, ey - 0.5 * scale], fill=WHITE)
    # Rosy cheek
    draw.ellipse([cx + facing * 4 * scale - 6 * scale, cy + 2 * scale, cx + facing * 4 * scale + 6 * scale, cy + 12 * scale],
                 fill=(255, 162, 168, 175))


def draw_clover(draw, cx, cy, scale=1.0, mood="happy", blink=False, hop_y=0.0):
    """Draw Clover the fluffy cream-white bunny."""
    FUR = (252, 248, 240, 255)
    PINK = (255, 186, 198, 255)
    w_out = max(2, int(4 * scale))
    cy = cy - hop_y

    # Feet
    for side in (-1, 1):
        fx = cx + side * 24 * scale
        draw.ellipse([fx - 18 * scale, cy + 78 * scale, fx + 18 * scale, cy + 100 * scale],
                     fill=FUR, outline=OUTLINE, width=w_out)
    # Body
    draw.ellipse([cx - 46 * scale, cy + 4 * scale, cx + 46 * scale, cy + 92 * scale],
                 fill=FUR, outline=OUTLINE, width=w_out)
    # Cute green bow/scarf accent
    draw.ellipse([cx - 22 * scale, cy + 4 * scale, cx + 22 * scale, cy + 24 * scale],
                 fill=(116, 208, 128, 255), outline=OUTLINE, width=max(2, int(3 * scale)))
    # Ears (droopy when sad!)
    for side in (-1, 1):
        if mood == "sad":
            ex = cx + side * 42 * scale
            ey = cy - 48 * scale
            draw.ellipse([ex - 18 * scale, ey - 10 * scale, ex + 18 * scale, ey + 56 * scale],
                         fill=FUR, outline=OUTLINE, width=w_out)
            draw.ellipse([ex - 9 * scale, ey, ex + 9 * scale, ey + 42 * scale], fill=PINK)
        else:
            ex = cx + side * 24 * scale
            ey = cy - 118 * scale
            draw.ellipse([ex - 17 * scale, ey, ex + 17 * scale, ey + 82 * scale],
                         fill=FUR, outline=OUTLINE, width=w_out)
            draw.ellipse([ex - 8 * scale, ey + 14 * scale, ex + 8 * scale, ey + 66 * scale], fill=PINK)
    # Head
    draw.ellipse([cx - 56 * scale, cy - 72 * scale, cx + 56 * scale, cy + 18 * scale],
                 fill=FUR, outline=OUTLINE, width=w_out)
    # Cheeks
    for side in (-1, 1):
        rx = cx + side * 34 * scale
        draw.ellipse([rx - 10 * scale, cy - 22 * scale, rx + 10 * scale, cy - 8 * scale], fill=(255, 168, 178, 150))
    # Eyes
    draw_eyes(draw, cx, cy - 34 * scale, 22 * scale, 8 * scale, blink=blink,
              mood="super_happy" if mood == "super_happy" else "normal")
    # Tiny pink nose
    draw.ellipse([cx - 7 * scale, cy - 22 * scale, cx + 7 * scale, cy - 12 * scale], fill=(246, 138, 154, 255))
    # Mouth
    if mood == "sad":
        draw.arc([cx - 12 * scale, cy - 6 * scale, cx + 12 * scale, cy + 8 * scale],
                 start=190, end=350, fill=OUTLINE, width=max(2, int(3 * scale)))
    else:
        draw.arc([cx - 14 * scale, cy - 12 * scale, cx + 14 * scale, cy + 4 * scale],
                 start=10, end=170, fill=OUTLINE, width=max(2, int(3 * scale)))


def draw_rusty(draw, cx, cy, scale=1.0, mood="happy", blink=False):
    """Draw Rusty the cheerful orange fox cub."""
    ORANGE = (238, 132, 54, 255)
    w_out = max(2, int(4 * scale))

    # Fluffy tail
    draw.ellipse([cx + 26 * scale, cy + 32 * scale, cx + 96 * scale, cy + 82 * scale],
                 fill=ORANGE, outline=OUTLINE, width=w_out)
    draw.ellipse([cx + 68 * scale, cy + 38 * scale, cx + 96 * scale, cy + 72 * scale], fill=WHITE)
    # Feet
    for side in (-1, 1):
        draw.ellipse([cx + side * 24 * scale - 16 * scale, cy + 78 * scale,
                      cx + side * 24 * scale + 16 * scale, cy + 98 * scale],
                     fill=(92, 54, 34, 255), outline=OUTLINE, width=w_out)
    # Body
    draw.ellipse([cx - 46 * scale, cy + 4 * scale, cx + 46 * scale, cy + 90 * scale],
                 fill=ORANGE, outline=OUTLINE, width=w_out)
    draw.ellipse([cx - 26 * scale, cy + 20 * scale, cx + 26 * scale, cy + 78 * scale], fill=CREAM)
    # Pointy fox ears
    for side in (-1, 1):
        pts = [
            (cx + side * 14 * scale, cy - 62 * scale),
            (cx + side * 48 * scale, cy - 104 * scale),
            (cx + side * 56 * scale, cy - 42 * scale),
        ]
        draw.polygon(pts, fill=ORANGE, outline=OUTLINE)
        inner = [
            (cx + side * 22 * scale, cy - 58 * scale),
            (cx + side * 44 * scale, cy - 88 * scale),
            (cx + side * 48 * scale, cy - 48 * scale),
        ]
        draw.polygon(inner, fill=(255, 226, 200, 255))
    # Head
    draw.ellipse([cx - 58 * scale, cy - 70 * scale, cx + 58 * scale, cy + 16 * scale],
                 fill=ORANGE, outline=OUTLINE, width=w_out)
    # White cheek tufts
    draw.ellipse([cx - 56 * scale, cy - 26 * scale, cx + 56 * scale, cy + 14 * scale], fill=CREAM)
    # Eyes
    draw_eyes(draw, cx, cy - 34 * scale, 22 * scale, 8.5 * scale, blink=blink, mood=mood)
    # Nose
    draw.ellipse([cx - 8 * scale, cy - 20 * scale, cx + 8 * scale, cy - 9 * scale], fill=(58, 36, 24, 255))
    # Smile
    draw.arc([cx - 15 * scale, cy - 12 * scale, cx + 15 * scale, cy + 6 * scale],
             start=10, end=170, fill=OUTLINE, width=max(2, int(3 * scale)))


def draw_butterfly(draw, cx, cy, scale=1.0, color=(255, 194, 86, 255), flap=1.0):
    w = 18 * scale * max(0.3, abs(math.cos(flap)))
    h = 14 * scale
    draw.ellipse([cx - w - 3 * scale, cy - h, cx - 1 * scale, cy + h * 0.4], fill=color, outline=OUTLINE, width=max(1, int(2 * scale)))
    draw.ellipse([cx + 1 * scale, cy - h, cx + w + 3 * scale, cy + h * 0.4], fill=color, outline=OUTLINE, width=max(1, int(2 * scale)))
    draw.ellipse([cx - w * 0.7 - 2 * scale, cy + 1 * scale, cx, cy + h * 0.95], fill=color, outline=OUTLINE, width=max(1, int(2 * scale)))
    draw.ellipse([cx, cy + 1 * scale, cx + w * 0.7 + 2 * scale, cy + h * 0.95], fill=color, outline=OUTLINE, width=max(1, int(2 * scale)))
    draw.line([(cx, cy - 8 * scale), (cx, cy + 10 * scale)], fill=OUTLINE, width=max(2, int(3 * scale)))


def draw_sparkle(draw, cx, cy, r=14, color=(255, 244, 148, 255)):
    pts = [
        (cx, cy - r), (cx + r * 0.28, cy - r * 0.28),
        (cx + r, cy), (cx + r * 0.28, cy + r * 0.28),
        (cx, cy + r), (cx - r * 0.28, cy + r * 0.28),
        (cx - r, cy), (cx - r * 0.28, cy - r * 0.28),
    ]
    draw.polygon(pts, fill=color)


def draw_outlined_text(draw, xy, text, font, fill=(255, 255, 255, 255), stroke_fill=OUTLINE, stroke_width=6, anchor="mm"):
    draw.text(xy, text, font=font, fill=fill, stroke_width=stroke_width, stroke_fill=stroke_fill, anchor=anchor)


def draw_subtitle_pill(draw, w, h, text, font_size=40):
    if not text:
        return
    font = get_font(FONT_ROUND, font_size)
    # Word wrap to max 1480px
    words = text.split()
    lines = []
    cur = ""
    max_w = w - 280
    for wd in words:
        test = (cur + " " + wd).strip()
        bb = draw.textbbox((0, 0), test, font=font)
        if bb[2] - bb[0] <= max_w:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)

    line_h = font_size + 14
    total_h = len(lines) * line_h + 26
    widths = [draw.textbbox((0, 0), ln, font=font)[2] - draw.textbbox((0, 0), ln, font=font)[0] for ln in lines]
    pill_w = min(w - 140, max(widths) + 74)
    x0 = (w - pill_w) // 2
    y0 = h - total_h - 46
    # Drop shadow
    draw.rounded_rectangle([x0 + 4, y0 + 6, x0 + pill_w + 4, y0 + total_h + 6],
                           radius=32, fill=(38, 28, 20, 95))
    # Cream pill background
    draw.rounded_rectangle([x0, y0, x0 + pill_w, y0 + total_h],
                           radius=32, fill=(255, 252, 240, 236), outline=(248, 198, 92, 255), width=5)
    for idx, ln in enumerate(lines):
        ly = y0 + 13 + idx * line_h + line_h // 2
        draw.text((w // 2, ly), ln, font=font, fill=(56, 38, 26, 255), anchor="mm")
