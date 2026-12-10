#!/usr/bin/env python3
"""Generate a six-scene character-consistent visual episode with Cloudflare Workers AI Free."""
from __future__ import annotations
import argparse, base64, json, os, re, subprocess, sys, urllib.error, urllib.request
from pathlib import Path

TEXT_MODEL = "@cf/zai-org/glm-4.7-flash"
IMAGE_MODEL = "@cf/runwayml/stable-diffusion-v1-5-img2img"
API_ROOT = "https://api.cloudflare.com/client/v4/accounts/{account}/ai"

def request_json(url: str, token: str, payload: dict) -> dict:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "Accept": "application/json"
    }, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=240) as response:
            raw = response.read()
            ctype = response.headers.get("Content-Type", "")
            if "image/" in ctype:
                return {"_image_bytes": raw}
            return json.loads(raw.decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")[:1500]
        if exc.code == 429:
            raise RuntimeError("Cloudflare free daily AI allocation/rate limit reached. Stop; do not upgrade or switch provider.") from exc
        if exc.code in (402, 403):
            raise RuntimeError(f"Provider denied the request ({exc.code}). Stop; no paid plan or fallback is permitted. {detail}") from exc
        raise RuntimeError(f"Cloudflare API HTTP {exc.code}: {detail}") from exc

def generate_story(account: str, token: str, idea: str, character: str) -> dict:
    url = API_ROOT.format(account=account) + "/v1/chat/completions"
    system = (
        "You are a cinematic short-drama showrunner. Return valid JSON only, no markdown. "
        "Create exactly six sequential scenes for a 72-second vertical photorealistic drama. "
        "Keep the same named protagonist and visual identity in every scene. "
        "Each scene must contain: scene_number (1-6), duration_seconds (12), "
        "visual_prompt (English, detailed photorealistic image prompt), "
        "dialogue (Indonesian, may be empty), and camera_mood. "
        "Do not change the protagonist's face, age, hairstyle, clothing, or defining accessories. "
        "Include a clear hook, escalation, emotional turn, and ending."
    )
    user = f"Story idea: {idea}\nCharacter identity lock: {character}\nReturn JSON with title, logline, character_bible, and scenes."
    result = request_json(url, token, {
        "model": TEXT_MODEL,
        "messages": [{"role":"system","content":system},{"role":"user","content":user}],
        "temperature": 0.65,
        "max_tokens": 3000
    })
    try:
        content = result["choices"][0]["message"]["content"]
        content = re.sub(r"^\s*```(?:json)?|\s*```\s*$", "", content.strip(), flags=re.I)
        data = json.loads(content)
        scenes = data["scenes"]
        if len(scenes) != 6:
            raise ValueError("Model did not return exactly six scenes")
        for i, scene in enumerate(scenes, 1):
            if int(scene.get("scene_number", i)) != i:
                raise ValueError("Scene numbering is not sequential")
            if not scene.get("visual_prompt"):
                raise ValueError(f"Scene {i} is missing visual_prompt")
        return data
    except Exception as exc:
        raise RuntimeError(f"Story model returned invalid scene JSON: {exc}") from exc

def extract_image(result: dict) -> bytes:
    if isinstance(result.get("_image_bytes"), bytes):
        return result["_image_bytes"]
    candidates = [result.get("result", {}).get("image"), result.get("image")]
    for value in candidates:
        if isinstance(value, str) and value:
            if value.startswith("data:") and "," in value:
                value = value.split(",", 1)[1]
            return base64.b64decode(value)
    raise RuntimeError("Image API response did not contain a recognized image payload")

def generate_image(account: str, token: str, prompt: str, out: Path, reference: Path | None, seed: int) -> None:
    url = API_ROOT.format(account=account) + "/" + IMAGE_MODEL
    payload = {
        "prompt": prompt,
        "negative_prompt": "different person, altered face, different hairstyle, changed clothes, duplicate people, extra fingers, deformed hands, text, watermark, cartoon, anime",
        "width": 576,
        "height": 1024,
        "num_steps": 15,
        "guidance": 7.5,
        "seed": seed
    }
    if reference and reference.exists():
        payload["image_b64"] = base64.b64encode(reference.read_bytes()).decode("ascii")
        payload["strength"] = 0.55
    result = request_json(url, token, payload)
    out.write_bytes(extract_image(result))

def make_motion_clip(image: Path, output: Path, seconds: int = 12) -> None:
    frames = seconds * 30
    vf = (
        "scale=1080:1920:force_original_aspect_ratio=increase,"
        "crop=1080:1920,"
        f"zoompan=z='min(zoom+0.00025,1.09)':"
        "x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
        f"d={frames}:s=1080x1920:fps=30,"
        "setsar=1,format=yuv420p"
    )
    subprocess.run([
        "ffmpeg","-hide_banner","-loglevel","error","-y","-i",str(image),
        "-vf",vf,"-frames:v",str(frames),"-an","-c:v","libx264",
        "-preset","veryfast","-crf","20","-r","30","-movflags","+faststart",str(output)
    ], check=True)

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--idea", required=True)
    ap.add_argument("--character", required=True)
    ap.add_argument("--output-dir", type=Path, default=Path("generated"))
    args = ap.parse_args()

    if os.getenv("DRAMA_AI_FREE_PLAN_ACK") != "I_CONFIRM_CLOUDFLARE_FREE_PLAN":
        raise RuntimeError("Set DRAMA_AI_FREE_PLAN_ACK to I_CONFIRM_CLOUDFLARE_FREE_PLAN only after confirming the account is on Cloudflare Workers Free. Do not use Workers Paid.")
    account = os.getenv("CLOUDFLARE_ACCOUNT_ID", "").strip()
    token = os.getenv("CLOUDFLARE_API_TOKEN", "").strip()
    if not account or not token:
        raise RuntimeError("Missing CLOUDFLARE_ACCOUNT_ID or CLOUDFLARE_API_TOKEN GitHub Secrets.")
    if shutil_which("ffmpeg") is None:
        raise RuntimeError("FFmpeg is required on the GitHub runner.")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    images = args.output_dir / "images"
    images.mkdir(exist_ok=True)
    story = generate_story(account, token, args.idea, args.character)
    (args.output_dir / "episode.json").write_text(json.dumps(story, ensure_ascii=False, indent=2), encoding="utf-8")
    character_bible = story.get("character_bible", args.character)
    reference_prompt = (
        "Photorealistic cinematic character identity reference portrait, single person, neutral simple background, "
        "front-facing three-quarter view, natural realistic skin texture, consistent facial proportions. "
        f"IDENTITY LOCK: {character_bible}. No text, no watermark."
    )
    reference = images / "character-reference.png"
    generate_image(account, token, reference_prompt, reference, None, 1357911)
    for index, scene in enumerate(story["scenes"], 1):
        prompt = (
            "Photorealistic cinematic film still, vertical 9:16 composition. "
            f"Same protagonist identity as the supplied reference image. IDENTITY LOCK: {character_bible}. "
            f"Scene action and environment: {scene['visual_prompt']}. "
            "Preserve exact face, apparent age, hairstyle, hair color, skin tone, clothing and accessories. "
            "Natural anatomy, realistic lighting, cinematic depth of field, no text, no watermark."
        )
        image_path = images / f"scene-{index:02d}.png"
        clip_path = args.output_dir / f"scene-{index:02d}.mp4"
        generate_image(account, token, prompt, image_path, reference, 1357911 + index)
        make_motion_clip(image_path, clip_path, int(scene.get("duration_seconds", 12)))
        print(f"Created {clip_path}")
    print("ASSET_GENERATION_OK")
    return 0

def shutil_which(name: str):
    import shutil
    return shutil.which(name)

if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except subprocess.CalledProcessError as exc:
        print(f"FFmpeg failed: {exc}", file=sys.stderr)
        raise SystemExit(exc.returncode or 1)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
