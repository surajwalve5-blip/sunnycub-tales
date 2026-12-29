"""Official YouTube Data API v3 uploader for SunnyCub Tales (@SunnyCubTalesKids).

Usage:
  # Upload & schedule Episode 1 (auto-picks next 4:30 PM IST weekday / 9:00 AM IST weekend):
  python youtube_upload.py --metadata "D:\\KidsYouTube\\SunnyCubTales\\episodes\\ep01_sunny_learns_to_share\\metadata.json" --set-banner

  # First-time OAuth check (verifies active channel is SunnyCub Tales, never SW.edits18):
  python youtube_upload.py --verify-channel
"""
import argparse
import datetime as dt
import json
import os
import sys
from zoneinfo import ZoneInfo

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaFileUpload

TARGET_CHANNEL_ID = "UCFL8IBsXZ0xYHUfEOpZCMnQ"  # SunnyCub Tales (@SunnyCubTalesKids)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CRED_DIR = os.path.join(BASE_DIR, "credentials")
CLIENT_SECRETS = os.path.join(CRED_DIR, "client_secrets.json")
TOKEN_FILE = os.path.join(CRED_DIR, "token.json")
CATALOG_FILE = os.path.join(BASE_DIR, "studio", "episodes_catalog.json")

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube",
]

IST = ZoneInfo("Asia/Kolkata")


def get_youtube_client():
    os.makedirs(CRED_DIR, exist_ok=True)
    if not os.path.exists(CLIENT_SECRETS):
        raise FileNotFoundError(
            f"Missing OAuth client secrets file: {CLIENT_SECRETS}\n"
            "Download your Desktop App OAuth JSON from Google Cloud Console and save it there."
        )

    creds = None
    if os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(CLIENT_SECRETS, SCOPES)
            creds = flow.run_local_server(port=0, prompt="select_account")
        with open(TOKEN_FILE, "w", encoding="utf-8") as f:
            f.write(creds.to_json())

    return build("youtube", "v3", credentials=creds)


def verify_target_channel(youtube):
    resp = youtube.channels().list(part="snippet,brandingSettings", mine=True).execute()
    items = resp.get("items", [])
    if not items:
        raise RuntimeError("No YouTube channel found on the authorized Google account.")
    ch = items[0]
    cid = ch["id"]
    title = ch["snippet"]["title"]
    handle = ch["snippet"].get("customUrl", "")
    print(f"Authorized channel: {title} ({handle}) — ID: {cid}")
    if cid != TARGET_CHANNEL_ID:
        if os.path.exists(TOKEN_FILE):
            os.remove(TOKEN_FILE)
        raise RuntimeError(
            f"SAFETY STOP: Authorized channel '{title}' ({cid}) is NOT SunnyCub Tales ({TARGET_CHANNEL_ID})! "
            "Removed token.json so you can re-authorize and pick 'SunnyCub Tales' (Brand Account) during sign-in."
        )
    return ch


def next_publish_iso_utc(now_ist: dt.datetime = None, override_hour=None, override_min=None) -> str:
    """Weekdays: 4:30 PM IST (16:30). Weekends: 9:00 AM IST (09:00). Hindi override: 6:30 PM IST (18:30)."""
    now = now_ist or dt.datetime.now(IST)
    if override_hour is not None and override_min is not None:
        target_hour, target_min = int(override_hour), int(override_min)
        candidate = now.replace(hour=target_hour, minute=target_min, second=0, microsecond=0)
        if candidate <= now + dt.timedelta(minutes=15):
            candidate = candidate + dt.timedelta(days=1)
        return candidate.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), candidate.strftime("%Y-%m-%d %I:%M %p IST")
    target_hour, target_min = (9, 0) if now.weekday() >= 5 else (16, 30)
    candidate = now.replace(hour=target_hour, minute=target_min, second=0, microsecond=0)
    if candidate <= now + dt.timedelta(minutes=15):
        candidate = candidate + dt.timedelta(days=1)
        th, tm = (9, 0) if candidate.weekday() >= 5 else (16, 30)
        candidate = candidate.replace(hour=th, minute=tm, second=0, microsecond=0)
    return candidate.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), candidate.strftime("%Y-%m-%d %I:%M %p IST")


def set_channel_banner(youtube, channel_obj, banner_path: str):
    if not os.path.exists(banner_path):
        print(f"Banner file not found: {banner_path}")
        return
    print(f"Uploading channel banner: {banner_path}")
    insert_resp = youtube.channelBanners().insert(
        media_body=MediaFileUpload(banner_path, mimetype="image/png", resumable=False)
    ).execute()
    banner_url = insert_resp["url"]
    branding = channel_obj.get("brandingSettings", {})
    branding.setdefault("image", {})["bannerExternalUrl"] = banner_url
    youtube.channels().update(
        part="brandingSettings",
        body={"id": TARGET_CHANNEL_ID, "brandingSettings": branding},
    ).execute()
    print("Channel banner updated successfully!")


def update_catalog(slug_or_title: str, video_id: str, publish_label: str):
    if not os.path.exists(CATALOG_FILE):
        return
    with open(CATALOG_FILE, "r", encoding="utf-8") as f:
        cat = json.load(f)
    updated = False
    for ep in cat.get("episodes", []):
        if ep.get("slug") in slug_or_title or ep.get("title") == slug_or_title:
            ep["status"] = "uploaded"
            ep["videoId"] = video_id
            ep["videoUrl"] = f"https://www.youtube.com/watch?v={video_id}"
            ep["scheduledPublishIST"] = publish_label
            updated = True
            break
    if updated:
        with open(CATALOG_FILE, "w", encoding="utf-8") as f:
            json.dump(cat, f, indent=2)
        print(f"Updated catalog: {CATALOG_FILE}")


def upload_video(youtube, ep_data: dict, publish_now: bool = False):
    video_path = ep_data["videoPath"]
    if not os.path.exists(video_path):
        raise FileNotFoundError(f"Video file not found: {video_path}")

    status_body = {
        "selfDeclaredMadeForKids": True,
    }
    if publish_now:
        status_body["privacyStatus"] = "public"
        publish_label = "Public (immediate)"
    else:
        publish_utc, publish_label = next_publish_iso_utc(
            override_hour=ep_data.get("publishHourIST"),
            override_min=ep_data.get("publishMinuteIST"),
        )
        status_body["privacyStatus"] = "private"
        status_body["publishAt"] = publish_utc

    lang = ep_data.get("language", "en")
    body = {
        "snippet": {
            "title": ep_data["title"][:100],
            "description": ep_data["description"],
            "tags": ep_data.get("tags", []),
            "categoryId": ep_data.get("categoryId", "27"),  # 27 = Education
            "defaultLanguage": lang,
            "defaultAudioLanguage": lang,
        },
        "status": status_body,
    }

    print(f"Uploading video: {video_path}")
    print(f"  Title: {body['snippet']['title']}")
    print(f"  Schedule: {publish_label}")
    print("  Made for Kids: True")

    media = MediaFileUpload(video_path, mimetype="video/mp4", chunksize=4 * 1024 * 1024, resumable=True)
    req = youtube.videos().insert(part="snippet,status", body=body, media_body=media)

    resp = None
    while resp is None:
        status, resp = req.next_chunk()
        if status:
            print(f"  Upload progress: {int(status.progress() * 100)}%")

    video_id = resp["id"]
    url = f"https://www.youtube.com/watch?v={video_id}"
    print(f"VIDEO UPLOADED! URL: {url}")

    # Upload custom thumbnail if provided
    thumb_path = ep_data.get("thumbnailPath")
    if thumb_path and os.path.exists(thumb_path):
        try:
            youtube.thumbnails().set(
                videoId=video_id,
                media_body=MediaFileUpload(thumb_path, mimetype="image/png", resumable=False),
            ).execute()
            print(f"Custom thumbnail uploaded: {thumb_path}")
        except HttpError as e:
            print(
                f"WARNING: Custom thumbnail could not be set ({e.resp.status}). "
                "Verify your phone number in YouTube Studio -> Settings -> Channel -> Feature eligibility."
            )

    update_catalog(os.path.dirname(video_path), video_id, publish_label)
    return video_id, url, publish_label


def main():
    parser = argparse.ArgumentParser(description="Upload episodes to SunnyCub Tales via YouTube Data API v3")
    parser.add_argument("--verify-channel", action="store_true", help="Authorize & verify target channel ID only")
    parser.add_argument("--metadata", help="Path to episode metadata.json")
    parser.add_argument("--set-banner", action="store_true", help="Also upload channel banner.png")
    parser.add_argument("--banner-path", default=os.path.join(BASE_DIR, "assets", "banner.png"))
    parser.add_argument("--publish-now", action="store_true", help="Publish immediately instead of scheduling")
    args = parser.parse_args()

    youtube = get_youtube_client()
    ch = verify_target_channel(youtube)

    if args.set_banner:
        set_channel_banner(youtube, ch, args.banner_path)

    if args.verify_channel and not args.metadata:
        print("Channel verification complete! Ready for automated daily uploads.")
        return

    if args.metadata:
        with open(args.metadata, "r", encoding="utf-8") as f:
            raw = json.load(f)
        ep_data = raw.get("episode_01", raw)  # supports ep01 nested format or flat episode metadata
        video_id, url, sched = upload_video(youtube, ep_data, publish_now=args.publish_now)
        print(f"SUCCESS -> {url} ({sched})")
    elif not args.set_banner:
        parser.print_help()


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
