"""Daily 9:16 Vertical YouTube Short generator (1080x1920 @ 24fps, ~20-30s) for SunnyCub Tales."""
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
SHORTS_CAT = os.path.join(STUDIO_DIR, "shorts_catalog.json")
SHORTS_ROOT = os.path.join(BASE_DIR, "shorts")
os.makedirs(SHORTS_ROOT, exist_ok=True)

sys.path.insert(0, STUDIO_DIR)
import artwork as aw
import audio_synth as synth

W, H = 1080, 1920
FPS = 24
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()


def make_bg(night=False):
    if night:
        img = aw.draw_vertical_gradient(W, H, (24, 34, 82), (52, 70, 134), (88, 112, 168), mid_pos=0.6)
        d = ImageDraw.Draw(img, "RGBA")
        d.ellipse([780, 170, 940, 330], fill=(255, 244, 176, 255))
        d.ellipse([820, 155, 975, 310], fill=(28, 40, 94, 255))
        d.polygon([(0, H), (0, 1460), (540, 1390), (W, 1470), (W, H)], fill=(48, 88, 62, 255))
        return img
    img = aw.draw_vertical_gradient(W, H, (72, 186, 255), (170, 232, 255), (255, 246, 200), mid_pos=0.62)
    d = ImageDraw.Draw(img, "RGBA")
    aw.draw_rainbow(d, W // 2, 1380, radius=560, thickness=22, alpha=145)
    aw.draw_hills(d, W, H, palette="day")
    return img


BG_DAY = make_bg(False)
BG_NIGHT = make_bg(True)


def draw_short_frame(item: dict, stage: str, local_t: float, gt: float, sub: str):
    night = item["visual"] == "night_stars"
    img = (BG_NIGHT if night else BG_DAY).copy()
    d = ImageDraw.Draw(img, "RGBA")

    if not night:
        aw.draw_sun(d, 900, 185, r=68, t=gt)
        aw.draw_cloud(d, (210 + gt * 18) % (W + 240) - 120, 290, scale=1.2)
    else:
        for i in range(18):
            sx = (i * 151 + 80) % (W - 140) + 70
            sy = (i * 113 + 120) % 720 + 140
            aw.draw_sparkle(d, sx, sy, r=12 + 6 * math.sin(gt * 3.5 + i), color=(255, 246, 172, 245))

    # Top vibrant badge pill (cleanly below sun!)
    d.rounded_rectangle([180, 285, 900, 385], radius=50, fill=(238, 76, 76, 255), outline=aw.WHITE, width=8)
    d.text((W // 2, 335), item["badge"], font=aw.get_font(aw.FONT_ROUND, 50), fill=aw.WHITE, anchor="mm")

    # Main visual showcase in upper center
    vis = item["visual"]
    if vis == "count5":
        colors = [(242, 86, 98, 255), (255, 168, 72, 255), (255, 214, 64, 255), (96, 198, 108, 255), (86, 174, 248, 255)]
        positions = [(220, 560), (540, 520), (860, 560), (380, 760), (700, 760)]
        for idx, (bx, by) in enumerate(positions):
            show = True if stage != "mid" else (local_t * 1.4 >= idx * 0.6)
            if show:
                r = 86 + int(8 * math.sin(gt * 4 + idx))
                d.ellipse([bx - r, by - r, bx + r, by + r], fill=colors[idx], outline=aw.WHITE, width=8)
                d.text((bx, by), str(idx + 1), font=aw.get_font(aw.FONT_ROUND, 88), fill=aw.WHITE, anchor="mm")
    elif vis == "color_red":
        aw.draw_strawberry(d, W // 2, 660 + math.sin(gt * 3) * 16, scale=11.0)
        if stage in ("mid", "outro"):
            aw.draw_outlined_text(d, (W // 2, 920), "RED!", font=aw.get_font(aw.FONT_ROUND, 118),
                                  fill=(242, 64, 76, 255), stroke_fill=aw.WHITE, stroke_width=12)
    elif vis == "color_yellow":
        aw.draw_sun(d, W // 2, 650, r=145, t=gt)
        if stage in ("mid", "outro"):
            aw.draw_outlined_text(d, (W // 2, 930), "PEELA!", font=aw.get_font(aw.FONT_ROUND, 112),
                                  fill=(255, 224, 58, 255), stroke_fill=aw.OUTLINE, stroke_width=12)
    elif vis == "pip_quiz":
        aw.draw_pip(d, W // 2, 650 + math.sin(gt * 4) * 24, scale=3.6, wing_flap=math.sin(gt * 12), facing=1)
        if stage in ("mid", "outro"):
            aw.draw_outlined_text(d, (W // 2, 920), "PIP!", font=aw.get_font(aw.FONT_ROUND, 118),
                                  fill=(68, 174, 242, 255), stroke_fill=aw.WHITE, stroke_width=12)
    elif vis == "shape_circle":
        r = 165 + int(8 * math.sin(gt * 3))
        d.ellipse([W // 2 - r, 640 - r, W // 2 + r, 640 + r], fill=(255, 214, 62, 255), outline=aw.WHITE, width=12)
        aw.draw_outlined_text(d, (W // 2, 920), "CIRCLE!" if stage != "intro" else "?", font=aw.get_font(aw.FONT_ROUND, 112),
                              fill=aw.WHITE, stroke_fill=aw.OUTLINE, stroke_width=12)
    elif vis == "night_stars":
        for i, sx in enumerate([270, 540, 810]):
            r = 85 + 10 * math.sin(gt * 4 + i)
            aw.draw_sparkle(d, sx, 640, r=r, color=(255, 242, 128, 255))
            d.text((sx, 780), str(i + 1), font=aw.get_font(aw.FONT_ROUND, 86), fill=aw.WHITE, anchor="mm")
    else:  # magic_word / calm_breath
        d.rounded_rectangle([120, 560, 960, 770], radius=64, fill=(255, 255, 255, 245), outline=(248, 198, 92, 255), width=10)
        aw.draw_outlined_text(d, (W // 2, 665), item["big_text"], font=aw.get_font(aw.FONT_ROUND, 82),
                              fill=(238, 76, 86, 255), stroke_fill=aw.OUTLINE, stroke_width=6)

    # Big bouncy Sunny mascot in lower half!
    bounce = abs(math.sin(gt * 4.2)) * 22
    aw.draw_soft_shadow(d, W // 2, 1525, 160, 28)
    aw.draw_sunny(d, W // 2, 1265 - bounce, scale=2.05, mood="super_happy",
                  wave_angle=0.55 + 0.4 * math.sin(gt * 7), t=gt)
    aw.draw_pip(d, 760, 1020 + math.sin(gt * 5) * 18, scale=1.25, wing_flap=math.sin(gt * 12), facing=-1)

    # Bold high-contrast subtitle pill
    d.rounded_rectangle([68, 1600, W - 68, 1745], radius=42, fill=(255, 252, 240, 245), outline=(248, 198, 92, 255), width=8)
    d.text((W // 2, 1672), sub, font=aw.get_font(aw.FONT_ROUND, 46), fill=(56, 38, 26, 255), anchor="mm")
    return img


async def save_short_tts_retry(text: str, voice: str, rate: str, mp3_path: str):
    alt = "hi-IN-MadhurNeural" if voice == "hi-IN-SwaraNeural" else "en-US-AvaNeural"
    last_err = None
    for attempt in range(4):
        use_voice = voice if attempt < 2 else alt
        try:
            await edge_tts.Communicate(text, use_voice, rate=rate).save(mp3_path)
            if os.path.exists(mp3_path) and os.path.getsize(mp3_path) > 512:
                return
        except Exception as e:
            last_err = e
            await asyncio.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"Short TTS failed after 4 attempts: {last_err}")


async def gen_short_tts(out_dir: str, item: dict):
    is_hi = item["language"] == "hi"
    voice = "hi-IN-SwaraNeural" if is_hi else "en-US-AnaNeural"
    rate = "-2%" if is_hi else "+4%"
    parts = [
        ("intro", item["spoken_intro"], item["sub_intro"], 0.4),
        ("mid", item["spoken_mid"], item["sub_mid"], 0.6),
        ("outro", item["spoken_outro"], item["sub_outro"], 0.8),
    ]
    clips = []
    for key, spoken, sub, pad in parts:
        mp3 = os.path.join(out_dir, f"{key}.mp3")
        wav = os.path.join(out_dir, f"{key}.wav")
        await save_short_tts_retry(spoken, voice, rate, mp3)
        await asyncio.sleep(0.35)
        subprocess.run([FFMPEG, "-y", "-i", mp3, "-ar", str(synth.SR), "-ac", "1", "-c:a", "pcm_s16le", wav],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        with wave.open(wav, "rb") as wf:
            dur = wf.getnframes() / float(wf.getframerate())
        clips.append((key, wav, dur, sub, pad))
    return clips


def main():
    with open(SHORTS_CAT, "r", encoding="utf-8") as f:
        data = json.load(f)
    item = next((s for s in data["shorts"] if s.get("status") == "planned"), None)
    if not item:
        print("NO_PLANNED_SHORTS_LEFT")
        return

    sid = item["id"]
    out_dir = os.path.join(SHORTS_ROOT, sid)
    os.makedirs(out_dir, exist_ok=True)
    out_mp4 = os.path.join(out_dir, f"{sid}.mp4")
    meta_json = os.path.join(out_dir, "metadata.json")

    print(f"Rendering Short: {item['title']}")
    clips = asyncio.run(gen_short_tts(out_dir, item))
    total_dur = sum(d + p for _, _, d, _, p in clips) + 0.4
    n = int(synth.SR * total_dur)
    voice_mix = np.zeros(n, dtype=np.float32)

    cursor = 0.2
    timeline = []
    for key, wav, dur, sub, pad in clips:
        with wave.open(wav, "rb") as wf:
            pcm = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
        s = int(cursor * synth.SR)
        e = min(n, s + len(pcm))
        voice_mix[s:e] += pcm[:e - s] * 0.96
        timeline.append((key, cursor, cursor + dur + pad, sub))
        cursor += dur + pad

    bgm_wav = os.path.join(out_dir, "bgm.wav")
    synth.synthesize_background_music(total_dur, bgm_wav)
    with wave.open(bgm_wav, "rb") as wf:
        bgm = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    L = min(len(voice_mix), len(bgm))
    master_wav = os.path.join(out_dir, "master.wav")
    with wave.open(master_wav, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(synth.SR)
        wf.writeframes((np.clip(voice_mix[:L] + bgm[:L] * 0.30, -0.98, 0.98) * 32767).astype(np.int16).tobytes())

    cmd = [
        FFMPEG, "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-s", f"{W}x{H}", "-pix_fmt", "rgb24", "-r", str(FPS),
        "-i", "-", "-i", master_wav,
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
        out_mp4,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    for fi in range(int(total_dur * FPS)):
        gt = fi / FPS
        key, st, en, sub = timeline[-1]
        for k, s0, e0, sb in timeline:
            if s0 <= gt < e0:
                key, st, en, sub = k, s0, e0, sb
                break
        proc.stdin.write(draw_short_frame(item, key, max(0.0, gt - st), gt, sub).convert("RGB").tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError(proc.stderr.read().decode("utf-8", "replace")[-800:])

    # Mark Short planned->done inside shorts_catalog.json after render succeeds
    item["status"] = "uploaded"
    with open(SHORTS_CAT, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    meta = {
        "title": item["title"],
        "description": f"{item['title']}\n\nDaily fun kids learning Shorts from SunnyCub Tales! Ages 2-6.\n\n#Shorts #KidsLearning #SunnyCubTales",
        "tags": item["tags"],
        "categoryId": "27",
        "language": item["language"],
        "publishHourIST": 8,
        "publishMinuteIST": 0,
        "videoPath": out_mp4,
        "madeForKids": True,
    }
    with open(meta_json, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2, ensure_ascii=False)
    print(f"DONE SHORT: {out_mp4}")
    print(f"METADATA_PATH={meta_json}")


if __name__ == "__main__":
    main()
