#!/usr/bin/env python3
"""Assemble AI-generated scene clips into a vertical 60–90 second drama episode."""
from __future__ import annotations
import argparse, json, shutil, subprocess, sys
from pathlib import Path

VIDEO_EXTS = {".mp4", ".mov", ".mkv", ".webm", ".m4v"}

def run(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, check=True, text=True, capture_output=True)

def duration(path: Path) -> float:
    p = run(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(path)])
    return float(p.stdout.strip())

def main() -> int:
    ap=argparse.ArgumentParser()
    ap.add_argument("--input",type=Path,default=Path("input"))
    ap.add_argument("--output",type=Path,default=Path("output/episode.mp4"))
    ap.add_argument("--work",type=Path,default=Path("work/drama"))
    ap.add_argument("--title",default="RIKYPEE AI Drama")
    ap.add_argument("--min-duration",type=float,default=60)
    ap.add_argument("--max-duration",type=float,default=90)
    args=ap.parse_args()
    for tool in ("ffmpeg","ffprobe"):
        if not shutil.which(tool): raise RuntimeError(f"Missing required tool: {tool}")
    scenes=sorted(p for p in args.input.iterdir() if p.is_file() and p.suffix.lower() in VIDEO_EXTS and p.name.lower().startswith(("scene","shot")))
    if not scenes: raise RuntimeError("No scene clips found. Add scene-01.mp4, scene-02.mp4, etc. to the source Release.")
    args.work.mkdir(parents=True,exist_ok=True); args.output.parent.mkdir(parents=True,exist_ok=True)
    normalized=[]
    for i,src in enumerate(scenes,1):
        target=args.work/f"scene-{i:03d}.mp4"
        vf="scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,setsar=1,format=yuv420p"
        run(["ffmpeg","-hide_banner","-loglevel","error","-y","-i",str(src),"-map","0:v:0","-an","-vf",vf,"-c:v","libx264","-preset","veryfast","-crf","19","-r","30","-movflags","+faststart",str(target)])
        normalized.append(target)
        print(f"Normalized {src.name} -> {target.name}")
    total=sum(duration(p) for p in normalized)
    if not args.min_duration <= total <= args.max_duration:
        raise RuntimeError(f"Scene duration totals {total:.2f}s; required {args.min_duration:.0f}–{args.max_duration:.0f}s.")
    concat=args.work/"concat.txt"
    concat.write_text("".join("file '"+str(p.resolve()).replace("'","'\\''")+"'"+"\n" for p in normalized),encoding="utf-8")
    silent=args.work/"picture.mp4"
    run(["ffmpeg","-hide_banner","-loglevel","error","-y","-f","concat","-safe","0","-i",str(concat),"-c","copy","-movflags","+faststart",str(silent)])
    voice=args.input/"voice.wav"; music=args.input/"music.mp3"; subs=args.input/"subtitles.srt"
    cmd=["ffmpeg","-hide_banner","-loglevel","error","-y","-i",str(silent)]
    audio_inputs=[]
    if voice.exists(): cmd += ["-i",str(voice)]; audio_inputs.append("voice")
    if music.exists(): cmd += ["-i",str(music)]; audio_inputs.append("music")
    filters=[]
    if len(audio_inputs)==2:
        filters=["[1:a]volume=1.0[v];[2:a]volume=0.18[m];[v][m]amix=inputs=2:duration=first:dropout_transition=2[aout]"]
        cmd += ["-filter_complex",";".join(filters),"-map","0:v:0","-map","[aout]"]
    elif len(audio_inputs)==1:
        cmd += ["-map","0:v:0","-map","1:a:0"]
    else:
        cmd += ["-map","0:v:0","-an"]
    if subs.exists():
        # Subtitle sidecar is retained; burn-in can be enabled in a later style profile.
        pass
    cmd += ["-c:v","libx264","-preset","medium","-crf","19","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",str(args.output)]
    run(cmd)
    final=duration(args.output)
    report={"title":args.title,"output":str(args.output),"duration_seconds":round(final,3),"resolution":"1080x1920","fps":30,"aspect_ratio":"9:16","scenes":[p.name for p in scenes],"voice_track":voice.exists(),"music_track":music.exists(),"subtitle_file":str(subs) if subs.exists() else None,"audio":"voice/music mix" if voice.exists() and music.exists() else ("voice" if voice.exists() else ("music" if music.exists() else "silent"))}
    (args.output.parent/"render-report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    if not args.min_duration <= final <= args.max_duration: raise RuntimeError(f"Final duration outside target: {final:.2f}s")
    print("RENDER_OK "+json.dumps(report))
    return 0

if __name__=="__main__":
    try: raise SystemExit(main())
    except subprocess.CalledProcessError as e:
        print(e.stderr or str(e),file=sys.stderr); raise SystemExit(e.returncode or 1)
    except Exception as e:
        print(f"ERROR: {e}",file=sys.stderr); raise SystemExit(1)
