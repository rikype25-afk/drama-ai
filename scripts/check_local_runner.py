#!/usr/bin/env python3
"""Read-only preflight checks for a DRAMA-AI self-hosted Linux runner."""
from __future__ import annotations

import importlib.util
import json
import platform
import shutil
import subprocess
import sys


def version(command: list[str]) -> str | None:
    try:
        result = subprocess.run(command, check=True, capture_output=True, text=True, timeout=15)
        return (result.stdout or result.stderr).strip().splitlines()[0][:240]
    except (OSError, subprocess.SubprocessError, IndexError):
        return None


def main() -> int:
    report = {
        "platform": platform.platform(),
        "python": platform.python_version(),
        "architecture": platform.machine(),
        "tools": {
            "ffmpeg": version(["ffmpeg", "-version"]),
            "ffprobe": version(["ffprobe", "-version"]),
            "git": version(["git", "--version"]),
            "blender": version(["blender", "--version"])
        },
        "python_modules": {
            name: importlib.util.find_spec(name) is not None
            for name in ("torch", "diffusers", "transformers", "cv2")
        },
        "gpu": {"nvidia_smi": version(["nvidia-smi"])},
        "status": "diagnostic_only"
    }
    try:
        import torch  # type: ignore
        report["gpu"]["pytorch_cuda_available"] = bool(torch.cuda.is_available())
        if torch.cuda.is_available():
            report["gpu"]["pytorch_device"] = torch.cuda.get_device_name(0)
    except Exception as exc:
        report["gpu"]["pytorch_probe_note"] = str(exc)[:200]

    print(json.dumps(report, indent=2))
    missing = [tool for tool in ("ffmpeg", "ffprobe") if report["tools"][tool] is None]
    if missing:
        print("PREFLIGHT_BLOCKED: missing required tools: " + ", ".join(missing), file=sys.stderr)
        return 2
    print("PREFLIGHT_OK: FFmpeg render prerequisites are present.")
    print("AI model readiness is not certified by this basic preflight.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
