"""Generate and render Episode 1: Sunny the Little Bear Learns to Share! (1920x1080 @ 30fps)."""
import asyncio
import math
import os
import subprocess
import sys
import wave
import edge_tts
import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(__file__))
import artwork as aw
import audio_synth as synth

W, H = 1920, 1080
FPS = 30
EP_DIR = r"D:\KidsYouTube\SunnyCubTales\episodes\ep01_sunny_learns_to_share"
OUT_MP4 = os.path.join(EP_DIR, "ep01_sunny_learns_to_share.mp4")
os.makedirs(EP_DIR, exist_ok=True)

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()

# Storyboard: (id, voice, narration_text, subtitle_text, min_extra_pad)
NARRATOR = "en-US-AvaNeural"
SUNNY_VOICE = "en-US-AnaNeural"

SCENES = [
    ("intro", NARRATOR,
     "Welcome to SunnyCub Tales! Today's story is: Sunny the Little Bear Learns to Share.",
     "Sunny the Little Bear Learns to Share!", 1.2),
    ("s1_morning", NARRATOR,
     "One bright sunny morning, little Sunny Bear woke up inside his cozy treehouse cottage. His best friend Pip the bluebird tapped on the window!",
     "One bright morning, Sunny Bear woke up and saw Pip the bluebird!", 0.5),
    ("s1_sunny_hi", SUNNY_VOICE,
     "Good morning, Pip! Let's go explore the berry meadow today!",
     "Sunny: \"Good morning, Pip! Let's explore the berry meadow!\"", 0.5),
    ("s2_berries", NARRATOR,
     "Skip, skip, skip down the sunny path! Suddenly, Sunny spotted a giant green bush overflowing with shiny, juicy red strawberries!",
     "Sunny found a giant bush full of shiny red strawberries!", 0.5),
    ("s3_shy", NARRATOR,
     "Sunny filled his whole basket to the very top. Just then, little Clover the bunny hopped over with a rumbling tummy. Pip flew close, hoping for a berry too. At first, Sunny held his basket tight.",
     "Clover and Pip looked hungry, but Sunny held his basket tight...", 0.6),
    ("s4_realize", NARRATOR,
     "Sunny saw Clover's droopy bunny ears and Pip's quiet eyes. A warm thought popped into his heart: berries are sweet, yet eating alone didn't feel sunny at all.",
     "Eating all alone didn't feel sunny at all...", 0.6),
    ("s5_share_line", SUNNY_VOICE,
     "Wait, friends! There are plenty of yummy strawberries for everyone! Come share my picnic!",
     "Sunny: \"Come share my strawberry picnic, friends!\"", 0.5),
    ("s5_picnic", NARRATOR,
     "Clover hopped for joy! Rusty the little fox cub joined in too! One, two, three, four happy friends laughing together on the checkered picnic blanket.",
     "1, 2, 3, 4 happy friends sharing a yummy picnic!", 0.6),
    ("s6_outro", NARRATOR,
     "Sharing made every strawberry taste twice as sweet! Remember, little friend: kindness turns a good day into a sunny day. Subscribe for a new SunnyCub tale tomorrow! Bye-bye!",
     "Kindness turns a good day into a Sunny Day! Bye-bye!", 1.4),
]


async def generate_tts_clips():
    clips = []
    for sid, voice, spoken, sub, pad in SCENES:
        mp3_path = os.path.join(EP_DIR, f"{sid}.mp3")
        wav_path = os.path.join(EP_DIR, f"{sid}.wav")
        if not os.path.exists(mp3_path):
            rate = "-4%" if voice == NARRATOR else "+2%"
            comm = edge_tts.Communicate(spoken, voice, rate=rate)
            await comm.save(mp3_path)
        # Convert to 44.1kHz mono WAV so we get exact sample-accurate timing
        subprocess.run(
            [FFMPEG, "-y", "-i", mp3_path, "-ar", str(synth.SR), "-ac", "1", "-c:a", "pcm_s16le", wav_path],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
        with wave.open(wav_path, "rb") as wf:
            dur = wf.getnframes() / float(wf.getframerate())
        clips.append((sid, wav_path, dur, sub, pad))
    return clips


# ---------- Pre-rendered Static Scene Backdrops ----------

def make_meadow_bg(palette="day", rainbow=False):
    if palette == "sunset":
        img = aw.draw_vertical_gradient(W, H, (255, 148, 126), (255, 206, 148), (255, 240, 178), mid_pos=0.55)
    else:
        img = aw.draw_vertical_gradient(W, H, (88, 192, 255), (176, 232, 255), (255, 248, 212), mid_pos=0.58)
    d = ImageDraw.Draw(img, "RGBA")
    if rainbow:
        aw.draw_rainbow(d, W // 2, int(H * 0.72), radius=680, thickness=24, alpha=145)
    aw.draw_hills(d, W, H, palette=palette)
    aw.draw_tree(d, 170, int(H * 0.78), scale=1.35)
    aw.draw_tree(d, W - 165, int(H * 0.77), scale=1.42)
    return img


def make_bedroom_bg():
    img = Image.new("RGBA", (W, H), (255, 234, 196, 255))
    d = ImageDraw.Draw(img, "RGBA")
    # Warm wooden wall planks
    for x in range(0, W, 160):
        d.line([(x, 0), (x, H)], fill=(238, 206, 158, 255), width=4)
    # Cozy baseboard & floor
    d.rectangle([0, 740, W, H], fill=(198, 142, 92, 255))
    d.rectangle([0, 725, W, 748], fill=(166, 112, 66, 255))
    for y in range(790, H, 62):
        d.line([(0, y), (W, y)], fill=(172, 118, 72, 255), width=3)

    # Cozy round rug
    d.ellipse([540, 820, 1420, 1020], fill=(248, 192, 146, 255), outline=(228, 134, 96, 255), width=8)
    d.ellipse([650, 850, 1310, 990], fill=(255, 232, 192, 255))

    # Big sunny round window on right
    wx, wy, wr = 1360, 360, 230
    d.ellipse([wx - wr, wy - wr, wx + wr, wy + wr], fill=(116, 212, 255, 255), outline=(146, 94, 54, 255), width=22)
    aw.draw_sun(d, wx + 90, wy - 70, r=52, t=0.0)
    aw.draw_cloud(d, wx - 70, wy + 25, scale=0.85)
    # Window green hill peek
    d.chord([wx - wr + 18, wy + 20, wx + wr - 18, wy + wr - 14], start=0, end=180, fill=(104, 198, 86, 255))
    # Window cross mullions
    d.line([(wx, wy - wr + 12), (wx, wy + wr - 12)], fill=(146, 94, 54, 255), width=16)
    d.line([(wx - wr + 12, wy), (wx + wr - 12, wy)], fill=(146, 94, 54, 255), width=16)
    # Cozy curtains
    d.polygon([(wx - wr - 55, wy - wr - 10), (wx - wr + 30, wy - wr - 10), (wx - wr - 20, wy + wr + 60), (wx - wr - 85, wy + wr + 60)],
              fill=(255, 168, 152, 255), outline=aw.OUTLINE)
    d.polygon([(wx + wr - 30, wy - wr - 10), (wx + wr + 55, wy - wr - 10), (wx + wr + 85, wy + wr + 60), (wx + wr + 20, wy + wr + 60)],
              fill=(255, 168, 152, 255), outline=aw.OUTLINE)

    # Cozy bed on left
    d.rounded_rectangle([140, 520, 920, 860], radius=34, fill=(168, 112, 68, 255), outline=aw.OUTLINE, width=6)
    d.rounded_rectangle([160, 620, 900, 845], radius=28, fill=(255, 246, 224, 255), outline=aw.OUTLINE, width=5)
    # Pillow
    d.rounded_rectangle([190, 560, 410, 660], radius=38, fill=(255, 255, 255, 255), outline=aw.OUTLINE, width=5)
    # Patchwork quilt
    d.rounded_rectangle([380, 630, 895, 845], radius=28, fill=(116, 198, 238, 255), outline=aw.OUTLINE, width=5)
    for px in range(420, 860, 95):
        d.rectangle([px, 650, px + 68, 718], fill=(255, 212, 112, 255), outline=aw.OUTLINE, width=3)
        d.rectangle([px, 740, px + 68, 810], fill=(248, 146, 138, 255), outline=aw.OUTLINE, width=3)
    # Framed star picture on wall
    d.rounded_rectangle([420, 210, 660, 390], radius=16, fill=(255, 248, 228, 255), outline=(146, 94, 54, 255), width=14)
    aw.draw_sparkle(d, 540, 300, r=58, color=(255, 206, 72, 255))
    return img


BG_DAY = make_meadow_bg("day", rainbow=True)
BG_DAY_PLAIN = make_meadow_bg("day", rainbow=False)
BG_SUNSET = make_meadow_bg("sunset", rainbow=True)
BG_ROOM = make_bedroom_bg()


def is_blinking(t):
    return (t % 3.6) > 3.45


def draw_scene_frame(sid: str, local_t: float, dur: float, global_t: float, sub: str) -> Image.Image:
    progress = min(1.0, local_t / max(0.01, dur))

    if sid == "intro":
        img = BG_DAY.copy()
        d = ImageDraw.Draw(img, "RGBA")
        aw.draw_sun(d, 1660, 185, r=82, t=global_t)
        aw.draw_cloud(d, (280 + global_t * 18) % (W + 300) - 150, 180, scale=1.35)
        aw.draw_cloud(d, (1180 + global_t * 14) % (W + 300) - 150, 235, scale=1.1)
        for i, fx in enumerate([260, 420, 610, 1340, 1540, 1710]):
            aw.draw_flower(d, fx, 930 + (i % 2) * 35, scale=1.2,
                           petal_color=[(255, 204, 218, 255), (255, 238, 128, 255), (214, 198, 255, 255)][i % 3],
                           sway=global_t * 2.1 + i)
        # Bouncy characters waving!
        bounce = abs(math.sin(local_t * 3.6)) * 18
        aw.draw_soft_shadow(d, 560, 880, 105, 20)
        aw.draw_sunny(d, 560, 700 - bounce, scale=1.32, mood="super_happy", blink=is_blinking(local_t),
                      wave_angle=0.5 + 0.45 * math.sin(local_t * 7), t=global_t)
        aw.draw_pip(d, 725, 490 + math.sin(local_t * 5) * 16, scale=0.95, wing_flap=math.sin(local_t * 12), facing=1)
        aw.draw_soft_shadow(d, 1380, 885, 80, 16)
        aw.draw_clover(d, 1380, 755, scale=1.1, mood="super_happy", hop_y=abs(math.sin(local_t * 3.1 + 1)) * 18)

        # Big joyful title card
        scale_pop = min(1.0, local_t * 2.4)
        alpha = int(255 * scale_pop)
        aw.draw_outlined_text(d, (W // 2, 260), "SunnyCub Tales", font=aw.get_font(aw.FONT_ROUND, 108),
                              fill=(255, 234, 72, alpha), stroke_fill=(88, 52, 28, alpha), stroke_width=12)
        d.rounded_rectangle([W // 2 - 420, 345, W // 2 + 420, 428], radius=42,
                            fill=(255, 255, 255, int(242 * scale_pop)), outline=(238, 92, 82, alpha), width=6)
        d.text((W // 2, 386), "Episode 1: Learn to Share!", font=aw.get_font(aw.FONT_ROUND, 48),
               fill=(74, 49, 33, alpha), anchor="mm")
        for sx, sy in [(620, 230), (1300, 230), (960, 150)]:
            aw.draw_sparkle(d, sx, sy, r=20 + 6 * math.sin(global_t * 5 + sx), color=(255, 246, 136, 245))
        aw.draw_subtitle_pill(d, W, H, sub)
        return img

    elif sid in ("s1_morning", "s1_sunny_hi"):
        img = BG_ROOM.copy()
        d = ImageDraw.Draw(img, "RGBA")
        # Gentle sunbeams from window
        beam = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        bd = ImageDraw.Draw(beam, "RGBA")
        bd.polygon([(1210, 220), (1560, 220), (1180, 960), (620, 960)], fill=(255, 244, 178, 52))
        img = Image.alpha_composite(img, beam)
        d = ImageDraw.Draw(img, "RGBA")

        # Sunny standing by bed waving excitedly
        wave = 0.65 + 0.35 * math.sin(local_t * 7.5) if sid == "s1_sunny_hi" else 0.4 * math.sin(local_t * 3)
        hop = abs(math.sin(local_t * 4.2)) * 12 if sid == "s1_sunny_hi" else 0
        aw.draw_soft_shadow(d, 740, 905, 118, 22, alpha=45)
        aw.draw_sunny(d, 740, 700 - hop, scale=1.52, mood="super_happy" if sid == "s1_sunny_hi" else "happy",
                      blink=is_blinking(local_t), wave_angle=wave, t=global_t)
        # Pip perched / fluttering at sunny windowsill
        pip_y = 515 + math.sin(local_t * 4.8) * (18 if sid == "s1_sunny_hi" else 6)
        aw.draw_pip(d, 1295, pip_y, scale=1.22, wing_flap=math.sin(local_t * 11), facing=-1, mood="happy")
        for sx, sy in [(1120, 320), (1040, 480)]:
            aw.draw_sparkle(d, sx, sy, r=14 + 5 * math.sin(global_t * 4 + sx), color=(255, 246, 168, 220))
        aw.draw_subtitle_pill(d, W, H, sub)
        return img

    elif sid == "s2_berries":
        img = BG_DAY_PLAIN.copy()
        d = ImageDraw.Draw(img, "RGBA")
        aw.draw_sun(d, 260, 175, r=80, t=global_t)
        aw.draw_cloud(d, (540 + global_t * 20) % (W + 300) - 150, 170, scale=1.25)
        aw.draw_cloud(d, (1480 + global_t * 14) % (W + 300) - 150, 220, scale=1.05)

        # Winding sunny dirt path
        d.polygon([(0, 1080), (480, 1080), (1240, 810), (1120, 795), (260, 990), (0, 1030)],
                  fill=(232, 198, 138, 255))
        # Huge sparkling berry bush!
        aw.draw_soft_shadow(d, 1360, 870, 260, 36)
        aw.draw_berry_bush(d, 1360, 720, scale=1.95, show_berries=True)
        for sx, sy in [(1220, 560), (1490, 540), (1380, 480)]:
            aw.draw_sparkle(d, sx, sy, r=18 + 8 * math.sin(global_t * 6 + sx), color=(255, 248, 152, 245))

        # Sunny walks in from left -> stops amazed!
        sx_pos = aw.lerp(280, 680, min(1.0, progress * 1.4))
        walk_bob = abs(math.sin(local_t * 6.5)) * 16 if progress < 0.72 else 0
        aw.draw_soft_shadow(d, sx_pos, 895, 110, 22)
        aw.draw_sunny(d, sx_pos, 710 - walk_bob, scale=1.42,
                      mood="surprised" if progress > 0.55 else "happy", blink=is_blinking(local_t), t=global_t)
        aw.draw_basket(d, sx_pos + 115, 790 - walk_bob, scale=0.82, full=False)
        aw.draw_pip(d, 1040 + math.sin(local_t * 2) * 30, 440 + math.sin(local_t * 5) * 18,
                    scale=1.08, wing_flap=math.sin(local_t * 13), facing=1)
        aw.draw_butterfly(d, 880 + math.sin(local_t * 1.8) * 60, 610 + math.cos(local_t * 2.5) * 28,
                          scale=1.15, color=(255, 200, 88, 255), flap=local_t * 9)
        aw.draw_subtitle_pill(d, W, H, sub)
        return img

    elif sid in ("s3_shy", "s4_realize"):
        img = BG_DAY_PLAIN.copy()
        d = ImageDraw.Draw(img, "RGBA")
        aw.draw_sun(d, 1660, 175, r=76, t=global_t)
        aw.draw_cloud(d, (460 + global_t * 12) % (W + 300) - 150, 175, scale=1.2)
        aw.draw_berry_bush(d, 340, 740, scale=1.15, show_berries=False)

        # Sunny on left hugging full basket tightly
        aw.draw_soft_shadow(d, 640, 895, 120, 22)
        s_mood = "shy" if sid == "s3_shy" else "thinking"
        aw.draw_sunny(d, 640, 710, scale=1.45, mood=s_mood, blink=is_blinking(local_t),
                      hold_arms=True, t=global_t)
        aw.draw_basket(d, 640, 775, scale=1.05, full=True)

        # Clover & Pip wistful on right
        aw.draw_soft_shadow(d, 1280, 895, 86, 18)
        aw.draw_clover(d, 1280, 760, scale=1.25, mood="sad", blink=is_blinking(local_t + 1.2))
        aw.draw_pip(d, 1140, 560 + math.sin(local_t * 2.2) * 8, scale=1.05, wing_flap=0.2, facing=-1, mood="sad")

        # Cute heart thought bubble in s4_realize!
        if sid == "s4_realize":
            bx, by = 835, 360 + math.sin(local_t * 2.8) * 10
            d.ellipse([bx - 115, by - 78, bx + 115, by + 78], fill=(255, 255, 255, 240), outline=(248, 176, 176, 255), width=6)
            d.ellipse([bx - 135, by + 88, bx - 95, by + 128], fill=(255, 255, 255, 235), outline=(248, 176, 176, 255), width=4)
            d.ellipse([bx - 155, by + 142, bx - 128, by + 168], fill=(255, 255, 255, 230), outline=(248, 176, 176, 255), width=3)
            # Little coral heart inside thought bubble
            hr = 34 + 4 * math.sin(local_t * 5)
            d.ellipse([bx - hr, by - hr * 0.85, bx + 4, by + hr * 0.2], fill=(242, 86, 98, 255))
            d.ellipse([bx - 4, by - hr * 0.85, bx + hr, by + hr * 0.2], fill=(242, 86, 98, 255))
            d.polygon([(bx - hr * 0.92, by - hr * 0.1), (bx, by + hr * 0.95), (bx + hr * 0.92, by - hr * 0.1)],
                      fill=(242, 86, 98, 255))
        aw.draw_subtitle_pill(d, W, H, sub)
        return img

    elif sid in ("s5_share_line", "s5_picnic"):
        img = BG_DAY.copy()
        d = ImageDraw.Draw(img, "RGBA")
        aw.draw_sun(d, 1660, 175, r=82, t=global_t)
        aw.draw_cloud(d, (320 + global_t * 16) % (W + 300) - 150, 165, scale=1.25)

        # Checkered red-and-cream picnic blanket!
        bl_pts = [(420, 815), (1500, 815), (1660, 960), (260, 960)]
        d.polygon(bl_pts, fill=(255, 248, 234, 255), outline=aw.OUTLINE)
        for i in range(6):
            if i % 2 == 0:
                x1 = aw.lerp(420, 1500, i / 6)
                x2 = aw.lerp(420, 1500, (i + 1) / 6)
                bx1 = aw.lerp(260, 1660, i / 6)
                bx2 = aw.lerp(260, 1660, (i + 1) / 6)
                d.polygon([(x1, 815), (x2, 815), (bx2, 960), (bx1, 960)], fill=(244, 114, 108, 210))

        # Big joyful group of 4 friends!
        hop1 = abs(math.sin(local_t * 4.5)) * 14
        hop2 = abs(math.sin(local_t * 4.5 + 1.1)) * 18
        hop3 = abs(math.sin(local_t * 4.5 + 2.2)) * 14
        aw.draw_sunny(d, 720, 680 - hop1, scale=1.32, mood="super_happy", blink=is_blinking(local_t),
                      wave_angle=0.75 + 0.2 * math.sin(local_t * 8), t=global_t)
        aw.draw_clover(d, 1190, 720 - hop2, scale=1.18, mood="super_happy", blink=is_blinking(local_t + 0.7))
        if sid == "s5_picnic":
            aw.draw_rusty(d, 1430, 735 - hop3, scale=1.12, mood="super_happy", blink=is_blinking(local_t + 1.5))
        aw.draw_pip(d, 960, 495 + math.sin(local_t * 5) * 14, scale=1.08, wing_flap=math.sin(local_t * 13), facing=1)

        # Overflowing basket right in the middle of the blanket!
        aw.draw_basket(d, 960, 820, scale=1.22, full=True)
        for sx, sy in [(880, 690), (1040, 680), (960, 610), (1320, 620)]:
            aw.draw_sparkle(d, sx, sy, r=15 + 6 * math.sin(global_t * 6 + sx), color=(255, 246, 132, 240))
        aw.draw_butterfly(d, 490 + math.sin(local_t * 2) * 50, 560 + math.cos(local_t * 3) * 20,
                          scale=1.1, color=(255, 174, 212, 255), flap=local_t * 10)
        aw.draw_subtitle_pill(d, W, H, sub)
        return img

    else:  # s6_outro
        img = BG_SUNSET.copy()
        d = ImageDraw.Draw(img, "RGBA")
        aw.draw_sun(d, W // 2, 470, r=112, t=global_t)

        # Twinkling golden fireflies!
        for i in range(14):
            fx = 180 + (i * 128) % (W - 360) + math.sin(global_t * 1.4 + i) * 35
            fy = 260 + (i * 97) % 420 + math.cos(global_t * 1.9 + i) * 25
            r = 6 + 4 * math.sin(global_t * 4.5 + i * 1.3)
            d.ellipse([fx - r * 2, fy - r * 2, fx + r * 2, fy + r * 2], fill=(255, 244, 150, 75))
            d.ellipse([fx - r, fy - r, fx + r, fy + r], fill=(255, 252, 198, 240))

        # All 4 friends waving goodbye together!
        w_ang = 0.55 + 0.45 * math.sin(local_t * 7.0)
        aw.draw_sunny(d, 720, 695 - abs(math.sin(local_t * 3.8)) * 12, scale=1.35, mood="super_happy",
                      wave_angle=w_ang, t=global_t)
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


def build_audio_track(clips, out_wav: str) -> float:
    total_dur = sum(dur + pad for _, _, dur, _, pad in clips) + 0.5
    n = int(synth.SR * total_dur)
    voice_mix = np.zeros(n, dtype=np.float32)

    # Sparkle chimes on intro, share moment, and outro
    chime_wav = os.path.join(EP_DIR, "chime.wav")
    synth.save_sparkle_chime(chime_wav)
    with wave.open(chime_wav, "rb") as wf:
        chime_pcm = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0

    cursor = 0.25
    timeline = []
    for sid, wav_path, dur, sub, pad in clips:
        if sid in ("intro", "s5_share_line", "s6_outro"):
            cs = int(max(0.0, cursor - 0.1) * synth.SR)
            ce = min(n, cs + len(chime_pcm))
            voice_mix[cs:ce] += chime_pcm[:ce - cs] * 0.45
        with wave.open(wav_path, "rb") as wf:
            pcm = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
        s = int(cursor * synth.SR)
        e = min(n, s + len(pcm))
        voice_mix[s:e] += pcm[:e - s] * 0.96
        timeline.append((sid, cursor, cursor + dur + pad, sub))
        cursor += dur + pad

    bgm_wav = os.path.join(EP_DIR, "bgm.wav")
    synth.synthesize_background_music(total_dur, bgm_wav)
    with wave.open(bgm_wav, "rb") as wf:
        bgm = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0

    L = min(len(voice_mix), len(bgm))
    # Gentle music bed underneath crisp narration
    final = np.clip(voice_mix[:L] + bgm[:L] * 0.34, -0.98, 0.98)
    pcm_out = (final * 32767).astype(np.int16)
    with wave.open(out_wav, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(synth.SR)
        wf.writeframes(pcm_out.tobytes())
    return total_dur, timeline


def main():
    print("Generating neural TTS clips...")
    clips = asyncio.run(generate_tts_clips())
    master_wav = os.path.join(EP_DIR, "master_audio.wav")
    print("Mixing narration + original music-box BGM + chimes...")
    total_dur, timeline = build_audio_track(clips, master_wav)
    print(f"Total video duration: {total_dur:.2f}s ({len(timeline)} scenes)")

    # Stream raw RGB24 frames straight into ffmpeg H.264 encoder (zero huge temp frame folders!)
    cmd = [
        FFMPEG, "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{W}x{H}", "-pix_fmt", "rgb24", "-r", str(FPS),
        "-i", "-",
        "-i", master_wav,
        "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-shortest",
        "-movflags", "+faststart",
        OUT_MP4,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    total_frames = int(total_dur * FPS)

    for fi in range(total_frames):
        gt = fi / FPS
        # Pick active scene
        idx = len(timeline) - 1
        for i, (sid, st, en, sub) in enumerate(timeline):
            if st <= gt < en:
                idx = i
                break
        sid, st, en, sub = timeline[idx]
        frame = draw_scene_frame(sid, max(0.0, gt - st), en - st, gt, sub)

        # Smooth 0.35s crossfade into next scene!
        if idx > 0 and (gt - st) < 0.35:
            prev_sid, pst, pen, psub = timeline[idx - 1]
            prev_frame = draw_scene_frame(prev_sid, max(0.0, gt - pst), pen - pst, gt, "")
            alpha = (gt - st) / 0.35
            frame = Image.blend(prev_frame, frame, alpha)

        proc.stdin.write(frame.convert("RGB").tobytes())
        if fi % (FPS * 10) == 0:
            print(f"  Rendered {gt:.1f}s / {total_dur:.1f}s")

    proc.stdin.close()
    stderr = proc.stderr.read().decode("utf-8", "replace")
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"ffmpeg failed ({rc}): {stderr[-1200:]}")
    size_mb = os.path.getsize(OUT_MP4) / (1024 * 1024)
    print(f"DONE! Video saved: {OUT_MP4} ({size_mb:.2f} MB)")


if __name__ == "__main__":
    main()
