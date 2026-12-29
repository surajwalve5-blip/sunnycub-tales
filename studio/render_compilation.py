"""Weekly Sunday Compilation builder (stitches 4 uploaded stories into a longer binge-watch video!)."""
import datetime as dt
import json
import os
import subprocess
import sys
import imageio_ffmpeg
from PIL import Image, ImageDraw
from zoneinfo import ZoneInfo

STUDIO_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(STUDIO_DIR)
STORIES_PATH = os.path.join(STUDIO_DIR, "stories.json")
COMP_ROOT = os.path.join(BASE_DIR, "compilations")
os.makedirs(COMP_ROOT, exist_ok=True)

sys.path.insert(0, STUDIO_DIR)
import artwork as aw
import render_daily as rd

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
IST = ZoneInfo("Asia/Kolkata")


def make_comp_thumbnail(out_png: str, lang="en"):
    TW, TH = 2560, 1440
    img = aw.draw_vertical_gradient(TW, TH, (255, 168, 86), (255, 224, 138), (255, 248, 200), mid_pos=0.58)
    d = ImageDraw.Draw(img, "RGBA")
    aw.draw_rainbow(d, 1400, 1140, radius=820, thickness=34, alpha=165)
    aw.draw_hills(d, TW, TH, palette="day")
    aw.draw_sunny(d, 1235, 920, scale=2.45, mood="happy", wave_angle=0.8)
    aw.draw_clover(d, 1735, 1005, scale=2.1, mood="happy")
    aw.draw_rusty(d, 2145, 1015, scale=2.0, mood="happy")
    aw.draw_pip(d, 1485, 620, scale=1.8, wing_flap=0.8, facing=1)

    d.rounded_rectangle([92, 92, 860, 204], radius=56, fill=(238, 68, 68, 255), outline=aw.WHITE, width=10)
    d.text((476, 148), "SUNDAY SPECIAL • 4 STORIES!", font=aw.get_font(aw.FONT_ROUND, 46), fill=aw.WHITE, anchor="mm")
    aw.draw_outlined_text(d, (540, 340), "BEST KIDS", font=aw.get_font(aw.FONT_ROUND, 134),
                          fill=aw.WHITE, stroke_fill=aw.OUTLINE, stroke_width=18)
    aw.draw_outlined_text(d, (540, 505), "STORIES!", font=aw.get_font(aw.FONT_ROUND, 162),
                          fill=(255, 232, 66, 255), stroke_fill=aw.OUTLINE, stroke_width=20)
    img.resize((1280, 720), Image.Resampling.LANCZOS).convert("RGB").save(out_png, "PNG", optimize=True)


def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--force", action="store_true", help="Run even if today is not Sunday IST")
    args = parser.parse_args()

    now = dt.datetime.now(IST)
    if not args.force and now.weekday() != 6:  # 6 = Sunday
        print("NOT_SUNDAY_SKIPPING_COMPILATION")
        return

    with open(STORIES_PATH, "r", encoding="utf-8") as f:
        stories = json.load(f)

    # Rotate 4 English stories based on week-of-year so every Sunday is a fresh combo!
    en_slugs = [k for k, v in stories.items() if v.get("language", "en") == "en"]
    week = now.isocalendar()[1]
    start_idx = (week * 2) % max(1, len(en_slugs) - 3)
    chosen = en_slugs[start_idx:start_idx + 4]
    if len(chosen) < 4:
        chosen = en_slugs[:4]

    stamp = now.strftime("%Y%m%d")
    out_dir = os.path.join(COMP_ROOT, f"sunday_{stamp}")
    os.makedirs(out_dir, exist_ok=True)
    mp4_parts = []
    titles_list = []

    for i, slug in enumerate(chosen, 1):
        st = stories[slug]
        titles_list.append(f"{i}. {st['title'].split('|')[0].strip()}")
        meta_path = rd.render_episode(f"comp_{stamp}_{slug}", i, st)
        with open(meta_path, "r", encoding="utf-8") as f:
            mp4_parts.append(json.load(f)["videoPath"])

    concat_txt = os.path.join(out_dir, "concat.txt")
    with open(concat_txt, "w", encoding="utf-8") as f:
        for p in mp4_parts:
            safe_p = p.replace("'", "'\\''")
            f.write(f"file '{safe_p}'\n")

    out_mp4 = os.path.join(out_dir, f"sunnycub_sunday_compilation_{stamp}.mp4")
    subprocess.run(
        [FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", concat_txt, "-c", "copy", "-movflags", "+faststart", out_mp4],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    thumb_png = os.path.join(out_dir, "thumbnail.png")
    make_comp_thumbnail(thumb_png)

    meta = {
        "title": f"4 Best Bedtime Moral Stories for Kids! | SunnyCub Tales Sunday Compilation",
        "description": "Cozy nonstop storytime! Enjoy 4 heartwarming SunnyCub Tales animated adventures back-to-back:\n\n"
                       + "\n".join(titles_list)
                       + "\n\nPerfect for toddlers, preschoolers, quiet playtime, and bedtime listening (ages 2-6).\n\n#KidsStoriesCompilation #BedtimeStoriesForKids #MoralStories #SunnyCubTales",
        "tags": ["kids stories compilation", "bedtime stories compilation", "moral stories for kids", "nonstop kids stories", "SunnyCub Tales", "made for kids"],
        "categoryId": "27",
        "language": "en",
        "publishHourIST": 10,
        "publishMinuteIST": 0,
        "videoPath": out_mp4,
        "thumbnailPath": thumb_png,
        "madeForKids": True,
    }
    meta_json = os.path.join(out_dir, "metadata.json")
    with open(meta_json, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
    print(f"DONE COMPILATION: {out_mp4}")
    print(f"METADATA_PATH={meta_json}")


if __name__ == "__main__":
    main()
