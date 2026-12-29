"""Generate crisp supersampled channel avatar, banner, and Episode 1 thumbnail for SunnyCub Tales."""
import os
import math
from PIL import Image, ImageDraw
import sys

sys.path.insert(0, os.path.dirname(__file__))
import artwork as aw

ASSETS_DIR = r"D:\KidsYouTube\SunnyCubTales\assets"
os.makedirs(ASSETS_DIR, exist_ok=True)


def make_avatar():
    # Render at 2x (1600x1600) then downscale to 800x800 for buttery-smooth edges
    S = 1600
    img = aw.draw_vertical_gradient(S, S, (92, 198, 255), (176, 232, 255), (255, 246, 200), mid_pos=0.68)
    d = ImageDraw.Draw(img, "RGBA")

    aw.draw_sun(d, 1300, 260, r=120, t=0.2)
    aw.draw_cloud(d, 260, 320, scale=2.6)
    aw.draw_cloud(d, 1280, 1260, scale=2.4)

    # Cozy soft circle halo behind Sunny
    d.ellipse([180, 180, 1420, 1420], fill=(255, 255, 255, 85))

    # Sparkles
    for sx, sy, sr in [(320, 560, 34), (1260, 540, 28), (380, 1180, 24), (1180, 1080, 32)]:
        aw.draw_sparkle(d, sx, sy, r=sr, color=(255, 238, 120, 240))

    # Sunny waving close-up (centered for circular crop!)
    aw.draw_sunny(d, 790, 960, scale=4.2, mood="happy", wave_angle=0.85, t=0.0)

    # Pip perched happily on Sunny's head!
    aw.draw_pip(d, 900, 300, scale=2.4, wing_flap=0.6, facing=-1, mood="happy")

    out = img.resize((800, 800), Image.Resampling.LANCZOS).convert("RGB")
    path = os.path.join(ASSETS_DIR, "avatar.png")
    out.save(path, "PNG", optimize=True)
    return path


def make_banner():
    # 2560x1440 exact YouTube banner dimensions; all characters + text safely inside center 1546x423
    W, H = 2560, 1440
    img = aw.draw_vertical_gradient(W, H, (86, 188, 255), (178, 232, 255), (255, 246, 206), mid_pos=0.62)
    d = ImageDraw.Draw(img, "RGBA")

    aw.draw_rainbow(d, W // 2, int(H * 0.78), radius=760, thickness=28, alpha=145)
    aw.draw_sun(d, 2180, 290, r=92, t=0.4)
    aw.draw_cloud(d, 380, 260, scale=1.9)
    aw.draw_cloud(d, 1780, 240, scale=1.6)
    aw.draw_cloud(d, 860, 220, scale=1.3)
    aw.draw_hills(d, W, H, palette="day")

    # Background trees on sides
    aw.draw_tree(d, 280, 1020, scale=1.6)
    aw.draw_tree(d, 2280, 1040, scale=1.65)
    aw.draw_berry_bush(d, 580, 1080, scale=0.85)
    aw.draw_berry_bush(d, 2000, 1090, scale=0.85)

    # Flowers along foreground
    for fx, fy, fc in [
        (360, 1220, (255, 202, 214, 255)), (520, 1260, (255, 240, 142, 255)),
        (760, 1240, (214, 202, 255, 255)), (1800, 1240, (255, 212, 224, 255)),
        (2020, 1260, (255, 236, 130, 255)), (2190, 1220, (206, 238, 255, 255)),
    ]:
        aw.draw_flower(d, fx, fy, scale=1.4, petal_color=fc)

    # Characters inside safe area (y roughly 508..931, x roughly 507..2053)
    aw.draw_soft_shadow(d, 740, 912, 110, 20)
    aw.draw_sunny(d, 740, 740, scale=1.22, mood="happy", wave_angle=0.7, t=0.2)
    aw.draw_pip(d, 875, 560, scale=0.95, wing_flap=0.7, facing=1, mood="happy")

    aw.draw_soft_shadow(d, 1740, 882, 80, 16)
    aw.draw_clover(d, 1740, 775, scale=1.08, mood="happy")
    aw.draw_soft_shadow(d, 1915, 882, 82, 16)
    aw.draw_rusty(d, 1915, 780, scale=1.05, mood="happy")

    # Butterflies & sparkles
    aw.draw_butterfly(d, 560, 560, scale=1.15, color=(255, 202, 92, 255), flap=0.4)
    aw.draw_butterfly(d, 1840, 565, scale=1.05, color=(255, 162, 206, 255), flap=1.1)
    for sx, sy, sr in [(1010, 560, 18), (1545, 555, 18), (1280, 520, 22)]:
        aw.draw_sparkle(d, sx, sy, r=sr, color=(255, 246, 160, 245))

    # Crisp centered channel title & tagline pill inside safe area
    font_title = aw.get_font(aw.FONT_ROUND, 108)
    font_tag = aw.get_font(aw.FONT_ROUND, 36)
    aw.draw_outlined_text(d, (1280, 675), "SunnyCub", font=font_title,
                          fill=(255, 232, 78, 255), stroke_fill=(96, 54, 28, 255), stroke_width=12)
    aw.draw_outlined_text(d, (1280, 775), "TALES", font=aw.get_font(aw.FONT_ROUND, 78),
                          fill=(255, 114, 96, 255), stroke_fill=(255, 255, 255, 255), stroke_width=10)
    # Soft ribbon badge
    d.rounded_rectangle([945, 835, 1615, 898], radius=32, fill=(255, 255, 255, 238), outline=(248, 198, 92, 255), width=5)
    d.text((1280, 867), "Daily Kids Stories  •  Ages 2–6", font=font_tag, fill=(74, 49, 33, 255), anchor="mm")

    out = img.convert("RGB")
    path = os.path.join(ASSETS_DIR, "banner.png")
    out.save(path, "PNG", optimize=True)
    return path


def make_ep01_thumbnail():
    # Render at 2x (2560x1440) -> 1280x720 crisp high-CTR YouTube thumbnail
    W, H = 2560, 1440
    img = aw.draw_vertical_gradient(W, H, (62, 182, 255), (168, 230, 255), (255, 244, 178), mid_pos=0.58)
    d = ImageDraw.Draw(img, "RGBA")

    aw.draw_sun(d, 2240, 240, r=125, t=0.1)
    aw.draw_rainbow(d, 1480, 1080, radius=820, thickness=34, alpha=150)
    aw.draw_cloud(d, 380, 230, scale=2.1)
    aw.draw_cloud(d, 1820, 220, scale=1.6)
    aw.draw_hills(d, W, H, palette="day")
    aw.draw_tree(d, 220, 1060, scale=1.7)
    aw.draw_berry_bush(d, 2300, 1050, scale=1.35)

    # Big vibrant characters on right/bottom (clear of title text!)
    aw.draw_soft_shadow(d, 1185, 1272, 210, 36)
    aw.draw_sunny(d, 1185, 900, scale=2.62, mood="happy", wave_angle=0.4, hold_arms=True)
    aw.draw_basket(d, 1185, 1085, scale=2.25, full=True)

    aw.draw_soft_shadow(d, 1850, 1218, 155, 30)
    aw.draw_clover(d, 1850, 995, scale=2.22, mood="happy")
    aw.draw_pip(d, 1575, 650, scale=1.9, wing_flap=0.8, facing=-1, mood="happy")

    for sx, sy, sr in [(1440, 520, 34), (1760, 480, 30), (2060, 740, 34)]:
        aw.draw_sparkle(d, sx, sy, r=sr, color=(255, 248, 126, 250))

    # High-contrast upper-left title badge!
    d.rounded_rectangle([92, 92, 740, 198], radius=52, fill=(238, 76, 76, 255), outline=aw.WHITE, width=10)
    d.text((416, 145), "BEDTIME MORAL STORY", font=aw.get_font(aw.FONT_ROUND, 48), fill=aw.WHITE, anchor="mm")

    aw.draw_outlined_text(d, (545, 330), "LEARN TO", font=aw.get_font(aw.FONT_ROUND, 144),
                          fill=aw.WHITE, stroke_fill=(64, 38, 22, 255), stroke_width=18)
    aw.draw_outlined_text(d, (545, 495), "SHARE!", font=aw.get_font(aw.FONT_ROUND, 200),
                          fill=(255, 232, 66, 255), stroke_fill=(64, 38, 22, 255), stroke_width=22)

    out = img.resize((1280, 720), Image.Resampling.LANCZOS).convert("RGB")
    path = os.path.join(ASSETS_DIR, "ep01_thumbnail.png")
    out.save(path, "PNG", optimize=True)
    return path


if __name__ == "__main__":
    print("AVATAR:", make_avatar())
    print("BANNER:", make_banner())
    print("THUMB:", make_ep01_thumbnail())
