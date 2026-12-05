# RIKYPEE Auto Publisher v1.0

Approval-gated, fixed-time publishing to Instagram Reels, Facebook Reels, and YouTube Shorts.

## Important compatibility requirement

The current editor in `src/editor.py` renders a 30-minute, 1920x1080 landscape video. This publisher intentionally rejects that output. Reels/Shorts queue items must be exported as **1080x1920 (9:16), 3–180 seconds**. Create a separate vertical short-form export before adding it to the publisher queue. This publisher does not modify the existing editor.

## Workflow

1. Upload the final MP4 as an asset in a GitHub Release.
2. Review the exact MP4, caption, title, hashtags, and target platforms.
3. Add a post object to `publisher/queue.json` with `approval_status: "pending"` and an empty `approved_sha256`.
4. Open **Actions → Publish Approved Social Videos → Run workflow**, select `prepare_review`, and copy the SHA-256 value printed in the run log.
5. Review the exact MP4, title, caption, hashtags, and destinations. Then set `approval_status` to `"approved"` and paste the matching checksum into `approved_sha256`.
6. Set `scheduled_at` to an ISO-8601 timestamp with an explicit offset, for example `2026-12-10T19:30:00+07:00`.
7. Commit the queue change. The scheduled workflow checks every five minutes and publishes approved, due posts. Use `dry_run` first to validate without uploading.
8. Check `publisher/state.json` and the Actions run log for each platform result.

Changing the video after review invalidates approval because the checksum no longer matches.

## Queue example

```json
{
  "timezone": "Asia/Jakarta",
  "posts": [
    {
      "id": "short-2026-12-10-001",
      "release_tag": "short-2026-12-10-001",
      "asset_name": "short-001.mp4",
      "scheduled_at": "2026-12-10T19:30:00+07:00",
      "approval_status": "pending",
      "approved_sha256": "",
      "platforms": ["instagram", "facebook", "youtube"],
      "title": "Video title",
      "caption": "Caption for social platforms",
      "instagram_caption": "Instagram caption",
      "facebook_description": "Facebook Reel description",
      "youtube_description": "YouTube description",
      "tags": ["shorts", "rikypee"],
      "youtube_category_id": "22",
      "made_for_kids": false,
      "is_ai_generated": false
    }
  ]
}
```

The repository is public. GitHub Release assets used as Instagram `video_url` values are therefore publicly accessible. Do not upload private, confidential, or unlicensed footage. If the repository is made private, provide a separate HTTPS media host that Meta can fetch without GitHub authentication.

## GitHub Actions secrets

Add these under **Repository → Settings → Secrets and variables → Actions**:

| Secret | Purpose |
|---|---|
| `META_ACCESS_TOKEN` | Meta Page access token with the required Instagram and Facebook publishing permissions |
| `IG_USER_ID` | Instagram Professional account ID |
| `FB_PAGE_ID` | Facebook Page ID |
| `YOUTUBE_CLIENT_ID` | Google OAuth client ID |
| `YOUTUBE_CLIENT_SECRET` | Google OAuth client secret |
| `YOUTUBE_REFRESH_TOKEN` | YouTube OAuth refresh token with `youtube.upload` scope |

Never commit access tokens, OAuth client secrets, refresh tokens, or credential JSON files.

## Account prerequisites

- Instagram must be a Professional account connected to a Facebook Page and the Meta app must have the required publishing permissions.
- Facebook publishing targets a Page, not a personal profile. The Meta app/token must be authorized for that Page and its Reels publishing endpoint.
- YouTube Data API v3 must be enabled in a Google Cloud project. OAuth authorization must be completed for the channel that will receive uploads.
- Meta app review / business verification may be required before production publishing, depending on the app mode and account permissions.

## Fixed schedule behavior

GitHub Actions cron is UTC-based and checks every five minutes. The queue timestamp is timezone-aware; examples use Asia/Jakarta (+07:00). Actual publishing may occur up to about five minutes after the target time, plus upload/processing time. GitHub scheduled workflows can be delayed during high load.

## Review and safety

- Only entries with `approval_status: "approved"` are eligible.
- The SHA-256 checksum must match the reviewed video.
- The publisher records per-platform results in `publisher/state.json` and skips platforms already marked published.
- A failed platform is recorded for investigation; the workflow does not silently claim success.
- First test with a short, non-sensitive video and an unlisted/private test YouTube channel where possible. Then enable the production queue.
- Review platform policy, copyright ownership, audience settings, and AI-content disclosure before approval.

## Current implementation boundary

The publisher is implemented as an initial API integration. It has not been authenticated against the user's Meta or Google accounts and has not performed a live upload. Meta API permissions, account IDs, OAuth secrets, and a public release video asset must be configured and tested before production use.
