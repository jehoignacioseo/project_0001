#!/usr/bin/env python3
"""Assemble a faceless long-form video (1920x1080, 30 fps) from per-scene assets.

Inputs (inside an episode folder, see yt-autopilot §2):
  05-scenes.json          [{id, narration, on_screen_text?, pre_silence?, mood?, visual_type?}, ...]
  stills/<id>.png|jpg     one still per scene (Ken Burns is applied), or
  clips/<id>.mp4          an animated clip for that scene (trimmed / looped to the narration length)
  narration/<id>.mp3|wav  one narration file per scene (ElevenLabs / Higgsfield TTS)
  optional: music.wav|mp3 in the episode folder or --music PATH (ducked under the voice)

Outputs:
  final_16x9.mp4, timeline.json (scene start/end seconds, for yt-shorts-multiply), captions.ass

usage: assemble.py <episode_dir> [--music PATH] [--no-captions] [--pad 0.45] [--out final_16x9.mp4]
Design rules baked in: picture changes every scene (6-12 s), zoom alternates in/out, 0.4 s crossfade-free
hard cuts (clean for retention), captions = narration sentence in Pretendard ExtraBold with outline,
big on_screen_text (a number / <=4 words) in the upper third, loudnorm -16 LUFS.
"""
import argparse
import json
import math
import shutil
import subprocess
import sys
from pathlib import Path

W, H, FPS = 1920, 1080, 30
HERE = Path(__file__).resolve()
FONTS_DIR = HERE.parents[3] / "shorts" / "pipeline" / "fonts"   # repo/shorts/pipeline/fonts


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"ffmpeg failed:\n{' '.join(cmd)}\n{r.stderr[-2000:]}")
    return r


def probe_duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", str(path)], capture_output=True, text=True).stdout.strip()
    return float(out) if out else 0.0


def find_asset(folder, sid, exts):
    for ext in exts:
        p = folder / f"{sid}.{ext}"
        if p.exists():
            return p
    return None


def ass_time(sec):
    h = int(sec // 3600); m = int(sec % 3600 // 60); s = sec % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def esc(text):
    return text.replace("\\", "\\\\").replace("{", "(").replace("}", ")").replace("\n", "\\N")


def wrap(text, max_chars=22):
    """Greedy wrap on spaces; Korean has spaces between eojeol so this is enough."""
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > max_chars and cur:
            lines.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        lines.append(cur)
    return "\\N".join(lines[:3])


def build_ass(events):
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Pretendard ExtraBold,58,&H00FFFFFF,&H00FFFFFF,&H00141414,&H80000000,-1,0,0,0,100,100,0,0,1,5,0,2,120,120,70,1
Style: Big,Pretendard Black,150,&H00FFFFFF,&H00FFFFFF,&H00141414,&H80000000,-1,0,0,0,100,100,0,0,1,10,0,8,80,80,110,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    body = "".join(f"Dialogue: {layer},{ass_time(s)},{ass_time(e)},{style},,0,0,0,,{text}\n"
                   for layer, s, e, style, text in events)
    return head + body


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--music")
    ap.add_argument("--music-vol", type=float, default=0.08)
    ap.add_argument("--pad", type=float, default=0.45, help="silence after each narration (s)")
    ap.add_argument("--no-captions", action="store_true")
    ap.add_argument("--out", default="final_16x9.mp4")
    a = ap.parse_args()

    ep = Path(a.episode).resolve()
    scenes = json.loads((ep / "05-scenes.json").read_text(encoding="utf-8"))
    if isinstance(scenes, dict):
        scenes = scenes.get("scenes", [])
    work = ep / "work_assemble"
    if work.exists():
        shutil.rmtree(work)
    work.mkdir()

    timeline, events, seg_files = [], [], []
    t = 0.0
    for i, sc in enumerate(scenes):
        sid = sc["id"]
        nar = find_asset(ep / "narration", sid, ("wav", "mp3", "m4a"))
        if not nar:
            sys.exit(f"missing narration for scene {sid} (narration/{sid}.mp3|wav)")
        pre = float(sc.get("pre_silence", 0) or 0)
        ndur = probe_duration(nar)
        dur = round(pre + ndur + a.pad, 3)

        still = find_asset(ep / "stills", sid, ("png", "jpg", "jpeg", "webp"))
        clip = find_asset(ep / "clips", sid, ("mp4", "mov", "webm"))
        seg = work / f"seg_{i:03d}.mp4"
        frames = int(round(dur * FPS))
        if clip:
            cdur = probe_duration(clip)
            loops = max(0, math.ceil(dur / max(cdur, 0.1)) - 1)
            vf = (f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
                  f"fps={FPS},setsar=1,format=yuv420p")
            vin = ["-stream_loop", str(loops), "-i", str(clip)]
        elif still:
            # Ken Burns: alternate zoom-in / zoom-out, slow (1.0 -> 1.12 over the scene)
            z_in = (i % 2 == 0)
            zexpr = (f"min(1+0.12*on/{frames},1.12)" if z_in else f"max(1.12-0.12*on/{frames},1.0)")
            vf = (f"scale=2304:1296:force_original_aspect_ratio=increase,crop=2304:1296,"
                  f"zoompan=z='{zexpr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={W}x{H}:fps={FPS},"
                  f"setsar=1,format=yuv420p")
            vin = ["-loop", "1", "-i", str(still)]
        else:
            sys.exit(f"scene {sid}: no stills/{sid}.png and no clips/{sid}.mp4")

        # audio: pre-silence + narration + pad, resampled to 48k stereo
        af = f"adelay={int(pre*1000)}|{int(pre*1000)},apad=whole_dur={dur},aresample=48000,aformat=channel_layouts=stereo"
        run(["ffmpeg", "-y", "-v", "error", *vin, "-i", str(nar),
             "-filter_complex", f"[0:v]{vf},trim=duration={dur}[v];[1:a]{af}[a]",
             "-map", "[v]", "-map", "[a]", "-t", f"{dur}",
             "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS),
             "-c:a", "aac", "-b:a", "192k", "-ar", "48000", str(seg)])
        seg_files.append(seg)

        start, end = t, t + dur
        timeline.append({"id": sid, "start": round(start, 3), "end": round(end, 3), "duration": dur,
                         "visual": "clip" if clip else "still", "narration": sc.get("narration", "")})
        if not a.no_captions:
            cap_s, cap_e = start + pre, start + pre + ndur
            if sc.get("narration"):
                events.append((0, cap_s, cap_e, "Cap", wrap(esc(sc["narration"]))))
            if sc.get("on_screen_text"):
                events.append((1, cap_s + 0.2, cap_e, "Big", esc(sc["on_screen_text"])))
        t = end
        print(f"{sid:>6}  {start:7.2f}-{end:7.2f}  {'clip ' if clip else 'still'}  {sc.get('narration','')[:40]}")

    # concat segments (identical encoding -> stream copy)
    lst = work / "list.txt"
    lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in seg_files), encoding="utf-8")
    body = work / "body.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(body)])

    # final pass: captions + music bed (ducked) + loudnorm
    ass_path = ep / "captions.ass"
    ass_path.write_text(build_ass(events), encoding="utf-8")
    music = Path(a.music) if a.music else next((p for p in (ep / "music.wav", ep / "music.mp3") if p.exists()), None)

    cmd = ["ffmpeg", "-y", "-v", "error", "-i", str(body)]
    fc = []
    vmap = "0:v"
    if not a.no_captions and events:
        fc.append(f"[0:v]subtitles='{ass_path.as_posix()}':fontsdir='{FONTS_DIR.as_posix()}'[v]")
        vmap = "[v]"
    if music:
        cmd += ["-stream_loop", "-1", "-i", str(music)]
        fc.append(f"[1:a]volume={a.music_vol},atrim=duration={t}[m];"
                  f"[m][0:a]sidechaincompress=threshold=0.02:ratio=8:attack=50:release=400[md];"
                  f"[0:a][md]amix=inputs=2:normalize=0:dropout_transition=0,loudnorm=I=-16:TP=-1.5:LRA=11[a]")
        amap = "[a]"
    else:
        fc.append("[0:a]loudnorm=I=-16:TP=-1.5:LRA=11[a]")
        amap = "[a]"
    out = ep / a.out
    cmd += ["-filter_complex", ";".join(fc), "-map", vmap, "-map", amap, "-t", f"{t}",
            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)]
    run(cmd)

    (ep / "timeline.json").write_text(json.dumps(timeline, ensure_ascii=False, indent=2), encoding="utf-8")
    # poster frame for thumbnail fallback
    run(["ffmpeg", "-y", "-v", "error", "-ss", f"{min(1.0, t/2)}", "-i", str(out), "-frames:v", "1",
         str(ep / "poster.jpg")])
    print(f"\nwrote {out}  ({t:.1f}s, {len(scenes)} scenes)  timeline.json  captions.ass  poster.jpg")


if __name__ == "__main__":
    main()
