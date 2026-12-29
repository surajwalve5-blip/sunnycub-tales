"""Cross-platform automated daily episode generator for SunnyCub Tales (Windows & GitHub Actions Linux)."""
import asyncio
import json
import math
import os
import subprocess
import sys
import wave
import edge_tts
import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw

STUDIO_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(STUDIO_DIR)
CATALOG_PATH = os.path.join(STUDIO_DIR, "episodes_catalog.json")
STORIES_PATH = os.path.join(STUDIO_DIR, "stories.json")
EPISODES_ROOT = os.path.join(BASE_DIR, "episodes")

sys.path.insert(0, STUDIO_DIR)
import artwork as aw
import audio_synth as synth

W, H = 1920, 1080
FPS = 24
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()

VOICES = {
    "narrator": ("en-US-AvaNeural", "-4%"),
    "sunny": ("en-US-AnaNeural", "+2%"),
    "hi_narrator": ("hi-IN-SwaraNeural", "-5%"),
    "hi_sunny": ("hi-IN-MadhurNeural", "+2%"),
}


def make_meadow_bg(palette="day", rainbow=True):
    if palette == "sunset":
        img = aw.draw_vertical_gradient(W, H, (255, 148, 126), (255, 206, 148), (255, 240, 178), mid_pos=0.55)
    elif palette == "night":
        img = aw.draw_vertical_gradient(W, H, (28, 36, 86), (54, 72, 138), (96, 118, 176), mid_pos=0.6)
    else:
        img = aw.draw_vertical_gradient(W, H, (88, 192, 255), (176, 232, 255), (255, 248, 212), mid_pos=0.58)
    d = ImageDraw.Draw(img, "RGBA")
    if palette == "night":
        # Crescent moon + soft dark hills
        d.ellipse([1540, 110, 1700, 270], fill=(255, 244, 176, 255))
        d.ellipse([1582, 95, 1732, 248], fill=(34, 46, 100, 255))
        d.polygon([(0, H), (0, 690), (640, 640), (1320, 700), (W, 650), (W, H)], fill=(54, 96, 68, 255))
        d.polygon([(0, H), (0, 770), (960, 730), (W, 790), (W, H)], fill=(42, 78, 56, 255))
        return img
    if rainbow:
        aw.draw_rainbow(d, W // 2, int(H * 0.72), radius=680, thickness=24, alpha=145)
    aw.draw_hills(d, W, H, palette=palette)
    aw.draw_tree(d, 170, int(H * 0.78), scale=1.35)
    aw.draw_tree(d, W - 165, int(H * 0.77), scale=1.42)
    return img


def make_bedroom_bg():
    img = Image.new("RGBA", (W, H), (255, 234, 196, 255))
    d = ImageDraw.Draw(img, "RGBA")
    for x in range(0, W, 160):
        d.line([(x, 0), (x, H)], fill=(238, 206, 158, 255), width=4)
    d.rectangle([0, 740, W, H], fill=(198, 142, 92, 255))
    d.rectangle([0, 725, W, 748], fill=(166, 112, 66, 255))
    for y in range(790, H, 62):
        d.line([(0, y), (W, y)], fill=(172, 118, 72, 255), width=3)
    d.ellipse([540, 820, 1420, 1020], fill=(248, 192, 146, 255), outline=(228, 134, 96, 255), width=8)
    d.ellipse([650, 850, 1310, 990], fill=(255, 232, 192, 255))
    wx, wy, wr = 1360, 360, 230
    d.ellipse([wx - wr, wy - wr, wx + wr, wy + wr], fill=(116, 212, 255, 255), outline=(146, 94, 54, 255), width=22)
    aw.draw_sun(d, wx + 90, wy - 70, r=52, t=0.0)
    aw.draw_cloud(d, wx - 70, wy + 25, scale=0.85)
    d.chord([wx - wr + 18, wy + 20, wx + wr - 18, wy + wr - 14], start=0, end=180, fill=(104, 198, 86, 255))
    d.line([(wx, wy - wr + 12), (wx, wy + wr - 12)], fill=(146, 94, 54, 255), width=16)
    d.line([(wx - wr + 12, wy), (wx + wr - 12, wy)], fill=(146, 94, 54, 255), width=16)
    d.rounded_rectangle([140, 520, 920, 860], radius=34, fill=(168, 112, 68, 255), outline=aw.OUTLINE, width=6)
    d.rounded_rectangle([160, 620, 900, 845], radius=28, fill=(255, 246, 224, 255), outline=aw.OUTLINE, width=5)
    d.rounded_rectangle([190, 560, 410, 660], radius=38, fill=aw.WHITE, outline=aw.OUTLINE, width=5)
    d.rounded_rectangle([380, 630, 895, 845], radius=28, fill=(116, 198, 238, 255), outline=aw.OUTLINE, width=5)
    for px in range(420, 860, 95):
        d.rectangle([px, 650, px + 68, 718], fill=(255, 212, 112, 255), outline=aw.OUTLINE, width=3)
        d.rectangle([px, 740, px + 68, 810], fill=(248, 146, 138, 255), outline=aw.OUTLINE, width=3)
    d.rounded_rectangle([420, 210, 660, 390], radius=16, fill=(255, 248, 228, 255), outline=(146, 94, 54, 255), width=14)
    aw.draw_sparkle(d, 540, 300, r=58, color=(255, 206, 72, 255))
    return img


BG_DAY = make_meadow_bg("day", rainbow=True)
BG_SUNSET = make_meadow_bg("sunset", rainbow=True)
BG_NIGHT = make_meadow_bg("night", rainbow=False)
BG_ROOM = make_bedroom_bg()


def is_blinking(t):
    return (t % 3.6) > 3.45


def make_thumbnail(story: dict, out_png: str):
    TW, TH = 2560, 1440
    img = aw.draw_vertical_gradient(TW, TH, (62, 182, 255), (168, 230, 255), (255, 244, 178), mid_pos=0.58)
    d = ImageDraw.Draw(img, "RGBA")
    aw.draw_sun(d, 2240, 240, r=125, t=0.1)
    aw.draw_rainbow(d, 1480, 1080, radius=820, thickness=34, alpha=150)
    aw.draw_cloud(d, 380, 230, scale=2.1)
    aw.draw_hills(d, TW, TH, palette="day")
    aw.draw_tree(d, 220, 1060, scale=1.7)
    aw.draw_berry_bush(d, 2300, 1050, scale=1.35)
    aw.draw_soft_shadow(d, 1185, 1272, 210, 36)
    aw.draw_sunny(d, 1185, 900, scale=2.62, mood="happy", wave_angle=0.8)
    aw.draw_soft_shadow(d, 1850, 1218, 155, 30)
    aw.draw_clover(d, 1850, 995, scale=2.22, mood="happy")
    aw.draw_pip(d, 1575, 650, scale=1.9, wing_flap=0.8, facing=-1, mood="happy")
    for sx, sy, sr in [(1440, 520, 34), (1760, 480, 30), (2060, 740, 34)]:
        aw.draw_sparkle(d, sx, sy, r=sr, color=(255, 248, 126, 250))

    d.rounded_rectangle([92, 92, 760, 198], radius=52, fill=(238, 76, 76, 255), outline=aw.WHITE, width=10)
    d.text((426, 145), story.get("badge", "KIDS STORY"), font=aw.get_font(aw.FONT_ROUND, 48), fill=aw.WHITE, anchor="mm")
    aw.draw_outlined_text(d, (555, 330), story.get("line1", "SUNNYCUB"), font=aw.get_font(aw.FONT_ROUND, 134),
                          fill=aw.WHITE, stroke_fill=(64, 38, 22, 255), stroke_width=18)
    aw.draw_outlined_text(d, (555, 495), story.get("line2", "TALES!"), font=aw.get_font(aw.FONT_ROUND, 162),
                          fill=(255, 232, 66, 255), stroke_fill=(64, 38, 22, 255), stroke_width=20)
    img.resize((1280, 720), Image.Resampling.LANCZOS).convert("RGB").save(out_png, "PNG", optimize=True)
    return out_png


def draw_frame(stype: str, ep_num: int, badge: str, local_t: float, dur: float, gt: float, sub: str):
    prog = min(1.0, local_t / max(0.01, dur))

    if stype == "intro":
        img = BG_DAY.copy()
        d = ImageDraw.Draw(img, "RGBA")
        aw.draw_sun(d, 1660, 185, r=82, t=gt)
        aw.draw_cloud(d, (280 + gt * 18) % (W + 300) - 150, 180, scale=1.35)
        bounce = abs(math.sin(local_t * 3.6)) * 18
        aw.draw_soft_shadow(d, 560, 880, 105, 20)
        aw.draw_sunny(d, 560, 700 - bounce, scale=1.32, mood="super_happy", blink=is_blinking(local_t),
                      wave_angle=0.5 + 0.45 * math.sin(local_t * 7), t=gt)
        aw.draw_pip(d, 725, 490 + math.sin(local_t * 5) * 16, scale=0.95, wing_flap=math.sin(local_t * 12), facing=1)
        aw.draw_soft_shadow(d, 1380, 885, 80, 16)
        aw.draw_clover(d, 1380, 755, scale=1.1, mood="super_happy", hop_y=abs(math.sin(local_t * 3.1 + 1)) * 18)
        aw.draw_outlined_text(d, (W // 2, 260), "SunnyCub Tales", font=aw.get_font(aw.FONT_ROUND, 108),
                              fill=(255, 234, 72, 255), stroke_fill=(88, 52, 28, 255), stroke_width=12)
        d.rounded_rectangle([W // 2 - 420, 345, W // 2 + 420, 428], radius=42,
                            fill=(255, 255, 255, 242), outline=(238, 92, 82, 255), width=6)
        d.text((W // 2, 386), f"Episode {ep_num}: {badge.title()}", font=aw.get_font(aw.FONT_ROUND, 46),
               fill=(74, 49, 33, 255), anchor="mm")
        aw.draw_subtitle_pill(d, W, H, sub)
        return img

    elif stype == "bedroom":
        img = BG_ROOM.copy()
        d = ImageDraw.Draw(img, "RGBA")
        aw.draw_soft_shadow(d, 740, 905, 118, 22, alpha=45)
        aw.draw_sunny(d, 740, 700, scale=1.52, mood="happy", blink=is_blinking(local_t),
                      wave_angle=0.5 + 0.3 * math.sin(local_t * 5), t=gt)
        aw.draw_pip(d, 1295, 515 + math.sin(local_t * 4.5) * 10, scale=1.2, wing_flap=math.sin(local_t * 10), facing=-1)
        aw.draw_subtitle_pill(d, W, H, sub)
        return img

    elif stype == "night_stars":
        img = BG_NIGHT.copy()
        d = ImageDraw.Draw(img, "RGBA")
        for i in range(28):
            sx = (i * 173 + 90) % (W - 140) + 70
            sy = (i * 97 + 60) % 440 + 40
            sr = 10 + 6 * math.sin(gt * 3.0 + i * 1.4)
            aw.draw_sparkle(d, sx, sy, r=sr, color=(255, 246, 172, 240))
        aw.draw_sunny(d, 720, 710, scale=1.32, mood="super_happy", blink=is_blinking(local_t), t=gt)
        aw.draw_clover(d, 1080, 748, scale=1.14, mood="super_happy", blink=is_blinking(local_t + 1.0))
        aw.draw_rusty(d, 1340, 755, scale=1.1, mood="super_happy", blink=is_blinking(local_t + 2.0))
        aw.draw_pip(d, 875, 510 + math.sin(local_t * 3.5) * 10, scale=1.05, wing_flap=math.sin(local_t * 8), facing=1)
        aw.draw_subtitle_pill(d, W, H, sub)
        return img

    elif stype in ("count_1_5", "count_6_10"):
        img = BG_DAY.copy()
        d = ImageDraw.Draw(img, "RGBA")
        aw.draw_sun(d, 1660, 175, r=80, t=gt)
        nums = [1, 2, 3, 4, 5] if stype == "count_1_5" else [6, 7, 8, 9, 10]
        colors = [(242, 86, 98, 245), (255, 168, 72, 245), (255, 214, 64, 245), (96, 198, 108, 245), (86, 174, 248, 245)]
        for idx, n in enumerate(nums):
            bx = 340 + idx * 310
            by = 300 + math.sin(gt * 3.0 + idx) * 28
            pop = min(1.0, max(0.0, (prog * 6.0) - idx * 0.85))
            r = int(86 * (0.3 + 0.7 * pop))
            if pop > 0.05:
                d.ellipse([bx - r, by - r, bx + r, by + r], fill=colors[idx], outline=aw.WHITE, width=7)
                d.text((bx, by), str(n), font=aw.get_font(aw.FONT_ROUND, max(24, int(92 * pop))),
                       fill=aw.WHITE, anchor="mm")
        aw.draw_sunny(d, 740, 720 - abs(math.sin(local_t * 4)) * 12, scale=1.32, mood="super_happy", wave_angle=0.8, t=gt)
        aw.draw_clover(d, 1200, 755, scale=1.16, mood="super_happy", hop_y=abs(math.sin(local_t * 4 + 1)) * 14)
        aw.draw_pip(d, 970, 520 + math.sin(local_t * 5) * 14, scale=1.06, wing_flap=math.sin(local_t * 12), facing=1)
        aw.draw_subtitle_pill(d, W, H, sub)
        return img

    elif stype in ("colors_1", "colors_2"):
        img = BG_DAY.copy()
        d = ImageDraw.Draw(img, "RGBA")
        items = [("RED", (238, 64, 72, 255)), ("ORANGE", (248, 142, 48, 255)), ("YELLOW", (255, 218, 62, 255))] \
            if stype == "colors_1" else [("GREEN", (68, 186, 86, 255)), ("BLUE", (58, 162, 242, 255)), ("PURPLE", (156, 108, 232, 255))]
        for idx, (label, col) in enumerate(items):
            bx = 440 + idx * 520
            by = 290 + math.sin(gt * 2.5 + idx) * 20
            d.ellipse([bx - 125, by - 125, bx + 125, by + 125], fill=col, outline=aw.WHITE, width=10)
            aw.draw_outlined_text(d, (bx, by), label, font=aw.get_font(aw.FONT_ROUND, 44),
                                  fill=aw.WHITE, stroke_fill=aw.OUTLINE, stroke_width=5)
        aw.draw_sunny(d, 740, 730, scale=1.32, mood="super_happy", wave_angle=0.75, t=gt)
        aw.draw_rusty(d, 1220, 760, scale=1.12, mood="super_happy")
        aw.draw_pip(d, 980, 520 + math.sin(local_t * 4.5) * 14, scale=1.06, wing_flap=math.sin(local_t * 11), facing=1)
        aw.draw_subtitle_pill(d, W, H, sub)
        return img

    elif stype == "shapes_show":
        img = BG_DAY.copy()
        d = ImageDraw.Draw(img, "RGBA")
        by = 290 + math.sin(gt * 2.6) * 18
        d.ellipse([330, by - 115, 560, by + 115], fill=(238, 76, 86, 255), outline=aw.WHITE, width=10)
        d.text((445, by), "CIRCLE", font=aw.get_font(aw.FONT_ROUND, 38), fill=aw.WHITE, anchor="mm")
        d.rounded_rectangle([845, by - 110, 1075, by + 110], radius=16, fill=(68, 168, 242, 255), outline=aw.WHITE, width=10)
        d.text((960, by), "SQUARE", font=aw.get_font(aw.FONT_ROUND, 38), fill=aw.WHITE, anchor="mm")
        d.polygon([(1475, by - 118), (1350, by + 110), (1600, by + 110)], fill=(255, 206, 52, 255), outline=aw.OUTLINE)
        d.text((1475, by + 40), "TRIANGLE", font=aw.get_font(aw.FONT_ROUND, 34), fill=aw.OUTLINE, anchor="mm")
        aw.draw_sunny(d, 740, 730, scale=1.32, mood="super_happy", wave_angle=0.8, t=gt)
        aw.draw_clover(d, 1220, 755, scale=1.15, mood="super_happy")
        aw.draw_subtitle_pill(d, W, H, sub)
        return img

    elif stype == "outro":
        img = BG_SUNSET.copy()
        d = ImageDraw.Draw(img, "RGBA")
        aw.draw_sun(d, W // 2, 470, r=112, t=gt)
        for i in range(14):
            fx = 180 + (i * 128) % (W - 360) + math.sin(gt * 1.4 + i) * 35
            fy = 260 + (i * 97) % 420 + math.cos(gt * 1.9 + i) * 25
            r = 6 + 4 * math.sin(gt * 4.5 + i * 1.3)
            d.ellipse([fx - r * 2, fy - r * 2, fx + r * 2, fy + r * 2], fill=(255, 244, 150, 75))
            d.ellipse([fx - r, fy - r, fx + r, fy + r], fill=(255, 252, 198, 240))
        aw.draw_sunny(d, 720, 695 - abs(math.sin(local_t * 3.8)) * 12, scale=1.35, mood="super_happy",
                      wave_angle=0.55 + 0.45 * math.sin(local_t * 7.0), t=gt)
        aw.draw_clover(d, 1080, 735, scale=1.16, mood="super_happy", hop_y=abs(math.sin(local_t * 3.8 + 0.9)) * 14)
        aw.draw_rusty(d, 1340, 742, scale=1.12, mood="super_happy")
        aw.draw_pip(d, 875, 495 + math.sin(local_t * 4.6) * 14, scale=1.08, wing_flap=math.sin(local_t * 12), facing=1)
        aw.draw_outlined_text(d, (W // 2, 190), "Thanks for Watching!", font=aw.get_font(aw.FONT_ROUND, 92),
                              fill=(255, 246, 178, 255), stroke_fill=(88, 52, 28, 255), stroke_width=11)
        d.rounded_rectangle([W // 2 - 360, 265, W // 2 + 360, 336], radius=36,
                            fill=(238, 76, 76, 248), outline=aw.WHITE, width=5)
        d.text((W // 2, 300), "Subscribe to SunnyCub Tales!", font=aw.get_font(aw.FONT_ROUND, 38),
               fill=aw.WHITE, anchor="mm")
        aw.draw_subtitle_pill(d, W, H, sub)
        return img

    elif stype == "banner_words":
        img = BG_DAY.copy()
        d = ImageDraw.Draw(img, "RGBA")
        aw.draw_sun(d, 1660, 175, r=80, t=gt)
        for bx, txt, col in [(620, "PLEASE", (238, 86, 98, 255)), (1300, "THANK YOU", (68, 174, 242, 255))]:
            by = 285 + math.sin(gt * 3.0 + bx) * 14
            d.rounded_rectangle([bx - 245, by - 78, bx + 245, by + 78], radius=48, fill=col, outline=aw.WHITE, width=9)
            d.text((bx, by), txt, font=aw.get_font(aw.FONT_ROUND, 58), fill=aw.WHITE, anchor="mm")
        aw.draw_sunny(d, 720, 700, scale=1.35, mood="super_happy", wave_angle=0.85, t=gt)
        aw.draw_clover(d, 1200, 740, scale=1.18, mood="super_happy")
        aw.draw_pip(d, 960, 505 + math.sin(local_t * 5) * 12, scale=1.08, wing_flap=math.sin(local_t * 12), facing=1)
        aw.draw_subtitle_pill(d, W, H, sub)
        return img

    else:  # meadow_walk / shy_talk / heart_idea / sunny_cheer / picnic
        img = BG_DAY.copy()
        d = ImageDraw.Draw(img, "RGBA")
        aw.draw_sun(d, 1660, 175, r=80, t=gt)
        aw.draw_cloud(d, (380 + gt * 16) % (W + 300) - 150, 170, scale=1.2)
        if stype == "picnic":
            d.polygon([(420, 815), (1500, 815), (1660, 960), (260, 960)], fill=(255, 248, 234, 255), outline=aw.OUTLINE)
            for i in range(6):
                if i % 2 == 0:
                    d.polygon([(aw.lerp(420, 1500, i / 6), 815), (aw.lerp(420, 1500, (i + 1) / 6), 815),
                               (aw.lerp(260, 1660, (i + 1) / 6), 960), (aw.lerp(260, 1660, i / 6), 960)],
                              fill=(244, 114, 108, 210))
            aw.draw_basket(d, 960, 820, scale=1.2, full=True)
            aw.draw_rusty(d, 1430, 735 - abs(math.sin(local_t * 4.5 + 2)) * 12, scale=1.12, mood="super_happy")
        mood_s = "shy" if stype == "shy_talk" else "super_happy"
        mood_c = "sad" if stype == "shy_talk" else "super_happy"
        aw.draw_sunny(d, 700, 695 - (abs(math.sin(local_t * 4)) * 14 if stype == "sunny_cheer" else 0),
                      scale=1.36, mood=mood_s, blink=is_blinking(local_t),
                      wave_angle=0.7 + 0.2 * math.sin(local_t * 7), hold_arms=(stype == "shy_talk"), t=gt)
        aw.draw_clover(d, 1210, 735, scale=1.18, mood=mood_c, blink=is_blinking(local_t + 0.8))
        aw.draw_pip(d, 960, 500 + math.sin(local_t * 4.5) * 14, scale=1.08,
                    wing_flap=math.sin(local_t * 12), facing=1, mood="sad" if stype == "shy_talk" else "happy")
        if stype == "heart_idea":
            bx, by = 835, 340 + math.sin(local_t * 2.8) * 10
            d.ellipse([bx - 108, by - 72, bx + 108, by + 72], fill=(255, 255, 255, 240), outline=(248, 176, 176, 255), width=6)
            hr = 32 + 4 * math.sin(local_t * 5)
            d.ellipse([bx - hr, by - hr * 0.85, bx + 4, by + hr * 0.2], fill=(242, 86, 98, 255))
            d.ellipse([bx - 4, by - hr * 0.85, bx + hr, by + hr * 0.2], fill=(242, 86, 98, 255))
            d.polygon([(bx - hr * 0.92, by - hr * 0.1), (bx, by + hr * 0.95), (bx + hr * 0.92, by - hr * 0.1)],
                      fill=(242, 86, 98, 255))
        aw.draw_butterfly(d, 490 + math.sin(local_t * 2) * 50, 560 + math.cos(local_t * 3) * 20,
                          scale=1.1, color=(255, 174, 212, 255), flap=local_t * 10)
        aw.draw_subtitle_pill(d, W, H, sub)
        return img


FALLBACK_VOICE = {
    "hi-IN-MadhurNeural": "hi-IN-SwaraNeural",
    "hi-IN-SwaraNeural": "hi-IN-MadhurNeural",
    "en-US-AnaNeural": "en-US-AvaNeural",
    "en-US-AvaNeural": "en-US-AriaNeural",
}


async def save_tts_with_retry(text: str, voice: str, rate: str, mp3_path: str):
    if os.path.exists(mp3_path) and os.path.getsize(mp3_path) > 1024:
        return
    last_err = None
    for attempt in range(4):
        use_voice = voice if attempt < 2 else FALLBACK_VOICE.get(voice, voice)
        try:
            comm = edge_tts.Communicate(text, use_voice, rate=rate)
            await comm.save(mp3_path)
            if os.path.exists(mp3_path) and os.path.getsize(mp3_path) > 512:
                return
        except Exception as e:
            last_err = e
            print(f"  TTS retry {attempt + 1}/4 ({use_voice}): {e}")
            await asyncio.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"TTS failed after 4 attempts for {mp3_path}: {last_err}")


async def gen_tts(ep_dir: str, scenes: list):
    clips = []
    for i, sc in enumerate(scenes):
        voice, rate = VOICES.get(sc["voice"], VOICES["narrator"])
        mp3_path = os.path.join(ep_dir, f"s{i:02d}.mp3")
        wav_path = os.path.join(ep_dir, f"s{i:02d}.wav")
        await save_tts_with_retry(sc["spoken"], voice, rate, mp3_path)
        await asyncio.sleep(0.35)
        subprocess.run(
            [FFMPEG, "-y", "-i", mp3_path, "-ar", str(synth.SR), "-ac", "1", "-c:a", "pcm_s16le", wav_path],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
        with wave.open(wav_path, "rb") as wf:
            dur = wf.getnframes() / float(wf.getframerate())
        pad = 1.2 if sc["type"] in ("intro", "outro") else 0.55
        clips.append((sc["type"], wav_path, dur, sc["sub"], pad))
    return clips


def enrich_story_scenes(story: dict) -> list:
    """Add interactive warm-up, lesson review & mini-counting moments to boost watch-time & retention (~2-3 min)."""
    scenes = list(story["scenes"])
    is_hi = story.get("language", "en") == "hi"
    badge_clean = story.get("badge", "kindness").replace("!", "").strip().title()

    if is_hi:
        warmup = {
            "type": "sunny_cheer",
            "voice": "hi_sunny",
            "spoken": "नमस्ते नन्हें दोस्त! चलो हाथ हिलाकर सनी, पिप, क्लोवर और रस्टी को हैलो बोलें! एक, दो, तीन — हैलो!",
            "sub": "Haath hila kar sabko HELLO bolo! 1, 2, 3!",
        }
        review = {
            "type": "heart_idea",
            "voice": "hi_narrator",
            "spoken": "रुक कर थोड़ा सोचो! आज हमने क्या प्यारी बात सीखी? शाबाश! हमेशा प्यार, सब्र और मदद से रहना सबको खुश करता है!",
            "sub": "Aaj humne seekha: Pyaar aur Madad sabse zaroori hai!",
        }
        count_bonus = {
            "type": "count_1_5",
            "voice": "hi_narrator",
            "spoken": "चलो जाने से पहले पाँच खुशी के बुलबुले गिनें! एक! दो! तीन! चार! पाँच! वाह, तुमने बहुत बढ़िया किया!",
            "sub": "Bonus Ginti: 1 • 2 • 3 • 4 • 5 !",
        }
    else:
        warmup = {
            "type": "sunny_cheer",
            "voice": "sunny",
            "spoken": "Hi, little friend! Can you wave your hand and say hello to Sunny, Pip, Clover, and Rusty? One, two, three — hello!",
            "sub": "Wave hello to Sunny & friends! 1, 2, 3!",
        }
        review = {
            "type": "heart_idea",
            "voice": "narrator",
            "spoken": f"Pause and smile, little friend! What did we learn today? That's right — {badge_clean}! When we practice kindness every day, everyone feels sunny and happy!",
            "sub": f"Today's Lesson: {badge_clean}!",
        }
        count_bonus = {
            "type": "count_1_5",
            "voice": "narrator",
            "spoken": "Before we wave goodbye, let's count five happy meadow sparkles together! One! Two! Three! Four! Five! Yay, great job!",
            "sub": "Bonus Counting: 1 • 2 • 3 • 4 • 5 !",
        }

    # Insert warm-up after intro, and review + bonus counting right before outro
    if len(scenes) >= 2:
        scenes = [scenes[0], warmup] + scenes[1:-1] + [review, count_bonus, scenes[-1]]
    return scenes


def render_episode(slug: str, ep_num: int, story: dict):
    ep_dir = os.path.join(EPISODES_ROOT, slug)
    os.makedirs(ep_dir, exist_ok=True)
    out_mp4 = os.path.join(ep_dir, f"{slug}.mp4")
    thumb_png = os.path.join(ep_dir, "thumbnail.png")
    meta_json = os.path.join(ep_dir, "metadata.json")

    print(f"Rendering Episode {ep_num}: {story['title']}")
    make_thumbnail(story, thumb_png)
    full_scenes = enrich_story_scenes(story)
    clips = asyncio.run(gen_tts(ep_dir, full_scenes))

    total_dur = sum(dur + pad for _, _, dur, _, pad in clips) + 0.5
    n = int(synth.SR * total_dur)
    voice_mix = np.zeros(n, dtype=np.float32)

    chime_wav = os.path.join(ep_dir, "chime.wav")
    synth.save_sparkle_chime(chime_wav)
    with wave.open(chime_wav, "rb") as wf:
        chime_pcm = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0

    cursor = 0.25
    timeline = []
    for stype, wav_path, dur, sub, pad in clips:
        if stype in ("intro", "outro", "heart_idea"):
            cs = int(max(0.0, cursor - 0.1) * synth.SR)
            ce = min(n, cs + len(chime_pcm))
            voice_mix[cs:ce] += chime_pcm[:ce - cs] * 0.42
        with wave.open(wav_path, "rb") as wf:
            pcm = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
        s = int(cursor * synth.SR)
        e = min(n, s + len(pcm))
        voice_mix[s:e] += pcm[:e - s] * 0.96
        timeline.append((stype, cursor, cursor + dur + pad, sub))
        cursor += dur + pad

    bgm_wav = os.path.join(ep_dir, "bgm.wav")
    synth.synthesize_background_music(total_dur, bgm_wav)
    with wave.open(bgm_wav, "rb") as wf:
        bgm = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    L = min(len(voice_mix), len(bgm))
    final_audio = np.clip(voice_mix[:L] + bgm[:L] * 0.32, -0.98, 0.98)
    master_wav = os.path.join(ep_dir, "master_audio.wav")
    with wave.open(master_wav, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(synth.SR)
        wf.writeframes((final_audio * 32767).astype(np.int16).tobytes())

    cmd = [
        FFMPEG, "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{W}x{H}", "-pix_fmt", "rgb24", "-r", str(FPS),
        "-i", "-",
        "-i", master_wav,
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-shortest",
        "-movflags", "+faststart",
        out_mp4,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    total_frames = int(total_dur * FPS)
    badge = story.get("badge", "Kids Story")

    for fi in range(total_frames):
        gt = fi / FPS
        idx = len(timeline) - 1
        for i, (_, st, en, _) in enumerate(timeline):
            if st <= gt < en:
                idx = i
                break
        stype, st, en, sub = timeline[idx]
        frame = draw_frame(stype, ep_num, badge, max(0.0, gt - st), en - st, gt, sub)
        if idx > 0 and (gt - st) < 0.35:
            pstype, pst, pen, _ = timeline[idx - 1]
            prev = draw_frame(pstype, ep_num, badge, max(0.0, gt - pst), pen - pst, gt, "")
            frame = Image.blend(prev, frame, (gt - st) / 0.35)
        proc.stdin.write(frame.convert("RGB").tobytes())

    proc.stdin.close()
    stderr = proc.stderr.read().decode("utf-8", "replace")
    if proc.wait() != 0:
        raise RuntimeError(f"ffmpeg failed: {stderr[-1000:]}")

    meta = {
        "title": story["title"],
        "description": story["description"],
        "tags": story["tags"],
        "categoryId": "27",
        "language": story.get("language", "en"),
        "publishHourIST": story.get("publishHourIST"),
        "publishMinuteIST": story.get("publishMinuteIST"),
        "videoPath": out_mp4,
        "thumbnailPath": thumb_png,
        "madeForKids": True,
    }
    with open(meta_json, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2, ensure_ascii=False)

    print(f"DONE: {out_mp4} ({os.path.getsize(out_mp4)/1048576:.2f} MB)")
    print(f"METADATA_PATH={meta_json}")
    return meta_json


def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--lang", choices=["en", "hi"], default=None, help="Filter next planned episode by language")
    args = parser.parse_args()

    with open(CATALOG_PATH, "r", encoding="utf-8") as f:
        catalog = json.load(f)
    with open(STORIES_PATH, "r", encoding="utf-8") as f:
        stories = json.load(f)

    next_ep = next(
        (
            e for e in catalog["episodes"]
            if e.get("status") == "planned"
            and e["slug"] in stories
            and (args.lang is None or e.get("language", "en") == args.lang)
        ),
        None,
    )
    if not next_ep:
        print(f"NO_PLANNED_EPISODES_LEFT (lang={args.lang})")
        sys.exit(0)

    slug = next_ep["slug"]
    render_episode(slug, next_ep["ep"], stories[slug])


if __name__ == "__main__":
    main()
