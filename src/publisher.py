#!/usr/bin/env python3
"""Scheduled, approval-gated publisher for Instagram, Facebook and YouTube."""

from __future__ import annotations

import argparse
import hashlib
import json
import mimetypes
import os
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote

import requests

ROOT = Path(__file__).resolve().parents[1]
QUEUE_PATH = ROOT / "publisher" / "queue.json"
STATE_PATH = ROOT / "publisher" / "state.json"
GRAPH_VERSION = os.getenv("META_GRAPH_VERSION", "v27.0")
GRAPH_ROOT = f"https://graph.facebook.com/{GRAPH_VERSION}"
MAX_SHORT_SECONDS = 180
EXPECTED_WIDTH = 1080
EXPECTED_HEIGHT = 1920
TIMEOUT = 90


def read_json(path: Path, default: dict) -> dict:
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def write_state(state: dict) -> None:
    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    STATE_PATH.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")


def parse_time(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("scheduled_at must include a timezone offset, e.g. +07:00")
    return parsed.astimezone(timezone.utc)


def due_posts(queue: dict, now: datetime) -> list[dict]:
    due = []
    for post in queue.get("posts", []):
        if post.get("approval_status") != "approved":
            continue
        if parse_time(post["scheduled_at"]) <= now:
            due.append(post)
    return due


def download_release_asset(post: dict, repo: str, directory: Path) -> Path:
    tag = post["release_tag"]
    asset = post["asset_name"]
    subprocess.run(
        ["gh", "release", "download", tag, "--repo", repo,
         "--pattern", asset, "--dir", str(directory)],
        check=True,
    )
    path = directory / asset
    if not path.is_file():
        raise FileNotFoundError(f"Release asset not found: {asset}")
    return path


def probe_video(path: Path) -> dict:
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=width,height:format=duration",
         "-of", "json", str(path)],
        check=True, capture_output=True, text=True,
    )
    payload = json.loads(result.stdout)
    stream = payload["streams"][0]
    return {
        "width": int(stream["width"]),
        "height": int(stream["height"]),
        "duration": float(payload["format"]["duration"]),
    }


def validate_video(path: Path) -> dict:
    details = probe_video(path)
    if details["width"] != EXPECTED_WIDTH or details["height"] != EXPECTED_HEIGHT:
        raise ValueError(
            f"Shorts/Reels video must be {EXPECTED_WIDTH}x{EXPECTED_HEIGHT}; "
            f"received {details['width']}x{details['height']}. "
            "Render a vertical 9:16 export before publishing."
        )
    if details["duration"] < 3 or details["duration"] > MAX_SHORT_SECONDS:
        raise ValueError(
            f"Shorts/Reels duration must be 3–{MAX_SHORT_SECONDS} seconds; "
            f"received {details['duration']:.1f} seconds."
        )
    return details


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def ensure_approval(post: dict, digest: str) -> None:
    if post.get("approval_status") != "approved":
        raise ValueError("Post is not approved.")
    approved_hash = post.get("approved_sha256")
    if not approved_hash or approved_hash != digest:
        raise ValueError(
            "approved_sha256 is missing or does not match the video. "
            "Review the exact video file and update approved_sha256."
        )


def meta_post(path: str, data: dict) -> dict:
    response = requests.post(path, data=data, timeout=TIMEOUT)
    response.raise_for_status()
    return response.json()


def publish_instagram(post: dict, video_url: str) -> str:
    token = os.environ["META_ACCESS_TOKEN"]
    ig_user_id = os.environ["IG_USER_ID"]
    create = meta_post(
        f"{GRAPH_ROOT}/{ig_user_id}/media",
        {
            "media_type": "REELS",
            "video_url": video_url,
            "caption": post.get("instagram_caption", post.get("caption", "")),
            "share_to_feed": "true",
            "access_token": token,
        },
    )
    container_id = create["id"]

    deadline = time.time() + 600
    while time.time() < deadline:
        response = requests.get(
            f"{GRAPH_ROOT}/{container_id}",
            params={"fields": "status_code,status", "access_token": token},
            timeout=TIMEOUT,
        )
        response.raise_for_status()
        status = response.json().get("status_code")
        if status == "FINISHED":
            break
        if status in {"ERROR", "EXPIRED"}:
            raise RuntimeError(f"Instagram container failed: {response.json()}")
        time.sleep(10)
    else:
        raise TimeoutError("Instagram container did not finish within 10 minutes.")

    published = meta_post(
        f"{GRAPH_ROOT}/{ig_user_id}/media_publish",
        {"creation_id": container_id, "access_token": token},
    )
    return str(published["id"])


def publish_facebook(post: dict, video: Path) -> str:
    token = os.environ["META_ACCESS_TOKEN"]
    page_id = os.environ["FB_PAGE_ID"]
    size = video.stat().st_size

    start = meta_post(
        f"{GRAPH_ROOT}/{page_id}/video_reels",
        {"upload_phase": "START", "access_token": token},
    )
    video_id = str(start["video_id"])
    upload_url = start["upload_url"]

    with video.open("rb") as handle:
        upload = requests.post(
            upload_url,
            headers={
                "Authorization": f"OAuth {token}",
                "offset": "0",
                "file_size": str(size),
                "Content-Type": "application/octet-stream",
            },
            data=handle,
            timeout=TIMEOUT,
        )
    upload.raise_for_status()

    finish = meta_post(
        f"{GRAPH_ROOT}/{page_id}/video_reels",
        {
            "upload_phase": "FINISH",
            "video_id": video_id,
            "video_state": "PUBLISHED",
            "description": post.get("facebook_description", post.get("caption", "")),
            "title": post.get("title", ""),
            "is_ai_generated": str(bool(post.get("is_ai_generated", False))).lower(),
            "access_token": token,
        },
    )
    if finish.get("success") is False:
        raise RuntimeError(f"Facebook Reel publish failed: {finish}")
    return str(finish.get("post_id") or video_id)


def youtube_access_token() -> str:
    response = requests.post(
        "https://oauth2.googleapis.com/token",
        data={
            "client_id": os.environ["YOUTUBE_CLIENT_ID"],
            "client_secret": os.environ["YOUTUBE_CLIENT_SECRET"],
            "refresh_token": os.environ["YOUTUBE_REFRESH_TOKEN"],
            "grant_type": "refresh_token",
        },
        timeout=TIMEOUT,
    )
    response.raise_for_status()
    return response.json()["access_token"]


def publish_youtube(post: dict, video: Path) -> str:
    token = youtube_access_token()
    metadata = {
        "snippet": {
            "title": post["title"],
            "description": post.get("youtube_description", post.get("caption", "")),
            "tags": post.get("tags", []),
            "categoryId": str(post.get("youtube_category_id", "22")),
        },
        "status": {
            "privacyStatus": "public",
            "selfDeclaredMadeForKids": bool(post.get("made_for_kids", False)),
        },
    }
    mime = mimetypes.guess_type(video.name)[0] or "video/mp4"
    size = video.stat().st_size
    start = requests.post(
        "https://www.googleapis.com/upload/youtube/v3/videos",
        params={"uploadType": "resumable", "part": "snippet,status"},
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json; charset=UTF-8",
            "X-Upload-Content-Length": str(size),
            "X-Upload-Content-Type": mime,
        },
        json=metadata,
        timeout=TIMEOUT,
    )
    start.raise_for_status()
    upload_url = start.headers["Location"]

    with video.open("rb") as handle:
        uploaded = requests.put(
            upload_url,
            headers={"Content-Type": mime, "Content-Length": str(size)},
            data=handle,
            timeout=1800,
        )
    uploaded.raise_for_status()
    return str(uploaded.json()["id"])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--print-hashes", action="store_true")
    args = parser.parse_args()

    repo = os.environ.get("GITHUB_REPOSITORY", "")
    if not repo:
        raise RuntimeError("GITHUB_REPOSITORY is required.")
    queue = read_json(QUEUE_PATH, {"posts": []})
    state = read_json(STATE_PATH, {"posts": {}})
    if args.print_hashes:
        with tempfile.TemporaryDirectory(prefix="rikypee-hash-") as temp:
            for item in queue.get("posts", []):
                video = download_release_asset(item, repo, Path(temp))
                print(f"HASH {item['id']} {sha256(video)}")
        return 0

    posts = due_posts(queue, datetime.now(timezone.utc))

    if not posts:
        print("No approved posts are due.")
        return 0

    with tempfile.TemporaryDirectory(prefix="rikypee-publisher-") as temp:
        temp_dir = Path(temp)
        for post in posts:
            post_id = post["id"]
            post_state = state.setdefault("posts", {}).setdefault(
                post_id, {"platforms": {}, "video_sha256": None}
            )
            video = download_release_asset(post, repo, temp_dir)
            details = validate_video(video)
            digest = sha256(video)
            ensure_approval(post, digest)
            if post_state.get("video_sha256") not in (None, digest):
                raise RuntimeError(
                    f"{post_id}: video changed after a previous publication attempt."
                )
            post_state["video_sha256"] = digest

            asset_url = post.get("public_video_url") or (
                f"https://github.com/{repo}/releases/download/"
                f"{quote(post['release_tag'], safe='')}/{quote(post['asset_name'])}"
            )
            print(
                f"{post_id}: approved, due, validated "
                f"({details['width']}x{details['height']}, {details['duration']:.1f}s)"
            )

            if args.dry_run:
                print(f"DRY RUN: would publish {post_id} to all enabled platforms.")
                continue

            actions = {
                "instagram": lambda: publish_instagram(post, asset_url),
                "facebook": lambda: publish_facebook(post, video),
                "youtube": lambda: publish_youtube(post, video),
            }
            enabled = post.get("platforms", ["instagram", "facebook", "youtube"])
            for platform in enabled:
                if platform not in actions:
                    raise ValueError(f"Unsupported platform: {platform}")
                if post_state["platforms"].get(platform, {}).get("status") == "published":
                    print(f"{post_id}: {platform} already published; skipping.")
                    continue
                try:
                    remote_id = actions[platform]()
                    post_state["platforms"][platform] = {
                        "status": "published",
                        "remote_id": remote_id,
                        "published_at": datetime.now(timezone.utc).isoformat(),
                    }
                    write_state(state)
                    print(f"{post_id}: {platform} published ({remote_id}).")
                except Exception as exc:
                    post_state["platforms"][platform] = {
                        "status": "failed",
                        "error": str(exc)[:1000],
                        "failed_at": datetime.now(timezone.utc).isoformat(),
                    }
                    write_state(state)
                    print(f"{post_id}: {platform} failed: {exc}", file=sys.stderr)

    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"PUBLISHER ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
