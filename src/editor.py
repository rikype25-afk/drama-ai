#!/usr/bin/env python3
"""Build a muted 30-minute montage from 3-second segments using FFmpeg."""

from __future__ import annotations

import argparse
import json
import random
import shutil
import subprocess
import sys
from pathlib import Path

CLIP_SECONDS = 3
TARGET_CLIPS = 600
WIDTH = 1920
HEIGHT = 1080
FPS = 30
SUPPORTED = {".mp4", ".mov", ".mkv", ".avi", ".webm", ".m4v"}


def run(command: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, check=True, text=True, capture_output=True)


def require_tools() -> None:
    missing = [name for name in ("ffmpeg", "ffprobe") if shutil.which(name) is None]
    if missing:
        raise RuntimeError("Missing required executable(s): " + ", ".join(missing))


def probe_duration(path: Path) -> float:
    result = run([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path)
    ])
    try:
        return float(result.stdout.strip())
    except ValueError as exc:
        raise RuntimeError(f"Could not read duration for {path.name}") from exc


def discover_inputs(folder: Path) -> list[Path]:
    return sorted(p for p in folder.rglob("*") if p.is_file() and p.suffix.lower() in SUPPORTED)


def segment_source(source: Path, index: int, work: Path) -> list[Path]:
    """Normalize one source, then split at forced 3-second keyframes."""
    source_dir = work / f"source_{index:03d}"
    source_dir.mkdir(parents=True, exist_ok=True)
    pattern = source_dir / "clip_%06d.mp4"
    normalized = (
        f"scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=decrease,"
        f"pad={WIDTH}:{HEIGHT}:(ow-iw)/2:(oh-ih)/2,"
        f"fps={FPS},setsar=1,format=yuv420p"
    )
    command = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-i", str(source), "-map", "0:v:0", "-an",
        "-vf", normalized, "-c:v", "libx264", "-preset", "veryfast",
        "-crf", "20", "-r", str(FPS), "-g", str(FPS * CLIP_SECONDS),
        "-keyint_min", str(FPS * CLIP_SECONDS), "-sc_threshold", "0",
        "-force_key_frames", f"expr:gte(t,n_forced*{CLIP_SECONDS})",
        "-f", "segment", "-segment_time", str(CLIP_SECONDS),
        "-reset_timestamps", "1", "-segment_format", "mp4", str(pattern)
    ]
    run(command)
    clips = []
    for clip in sorted(source_dir.glob("clip_*.mp4")):
        duration = probe_duration(clip)
        # Discard incomplete tail segments; retain only true 3-second clips.
        if abs(duration - CLIP_SECONDS) <= 0.06:
            clips.append(clip)
        else:
            clip.unlink(missing_ok=True)
    return clips


def balanced_shuffle(pools: list[list[Path]], count: int, seed: int | None) -> list[Path]:
    rng = random.Random(seed)
    active = [pool[:] for pool in pools if pool]
    for pool in active:
        rng.shuffle(pool)
    chosen: list[Path] = []
    # Round-robin source pools to avoid one long source dominating the montage.
    while active and len(chosen) < count:
        rng.shuffle(active)
        remaining = []
        for pool in active:
            if pool and len(chosen) < count:
                chosen.append(pool.pop())
            if pool:
                remaining.append(pool)
        active = remaining
    if len(chosen) < count:
        raise RuntimeError(
            f"Only {len(chosen)} complete 3-second clips available; {count} required. "
            "Add more/longer source footage."
        )
    return chosen


def render(clips: list[Path], output: Path, work: Path) -> None:
    concat_file = work / "concat.txt"
    with concat_file.open("w", encoding="utf-8") as handle:
        for clip in clips:
            # ffconcat quoting: escape single quotes in filesystem paths.
            value = str(clip.resolve()).replace("'", "'\\''")
            handle.write(f"file '{value}'\n")
    output.parent.mkdir(parents=True, exist_ok=True)
    run([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-f", "concat", "-safe", "0", "-i", str(concat_file),
        "-an", "-c:v", "copy", "-movflags", "+faststart", str(output)
    ])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path("input"))
    parser.add_argument("--output", type=Path, default=Path("output/random-montage.mp4"))
    parser.add_argument("--work", type=Path, default=Path("work"))
    parser.add_argument("--seed", type=int, default=None, help="Optional seed for reproducible shuffle")
    args = parser.parse_args()

    require_tools()
    sources = discover_inputs(args.input)
    if not sources:
        raise RuntimeError(f"No supported video files found in {args.input.resolve()}")

    args.work.mkdir(parents=True, exist_ok=True)
    pools = []
    source_report = []
    for index, source in enumerate(sources):
        duration = probe_duration(source)
        clips = segment_source(source, index, args.work)
        pools.append(clips)
        source_report.append({
            "file": source.name,
            "duration_seconds": round(duration, 3),
            "usable_clips": len(clips),
        })
        print(f"[{index + 1}/{len(sources)}] {source.name}: {len(clips)} usable clips")

    selection = balanced_shuffle(pools, TARGET_CLIPS, args.seed)
    render(selection, args.output, args.work)
    final_duration = probe_duration(args.output)
    report = {
        "output": str(args.output),
        "duration_seconds": round(final_duration, 3),
        "target_duration_seconds": TARGET_CLIPS * CLIP_SECONDS,
        "resolution": f"{WIDTH}x{HEIGHT}",
        "fps": FPS,
        "clip_seconds": CLIP_SECONDS,
        "clips_used": len(selection),
        "audio": "muted",
        "shuffle": "balanced round-robin",
        "seed": args.seed,
        "sources": source_report,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    (args.output.parent / "render-report.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8"
    )
    if abs(final_duration - TARGET_CLIPS * CLIP_SECONDS) > 1.0:
        raise RuntimeError(f"Rendered duration is {final_duration:.2f}s, expected 1800s")
    print(f"SUCCESS: {args.output} ({final_duration / 60:.2f} minutes)")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except subprocess.CalledProcessError as exc:
        print(exc.stderr or str(exc), file=sys.stderr)
        raise SystemExit(exc.returncode or 1)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
