#!/usr/bin/env python3
"""Entry point. Python 3.10+ stdlib. MP4 also uses Node, Playwright, FFmpeg and ffprobe."""

import argparse
import base64
import json
import subprocess
import sys
import shutil
import wave
import zipfile
from pathlib import Path
from datetime import date

sys.dont_write_bytecode = True
import ledger as L  # noqa: E402
from story import build, read, write, example, media_list  # noqa: E402

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent / "assets"


def init(args):
    folder = args.folder
    if folder.exists() and any(folder.iterdir()):
        raise ValueError("Use a new, empty project folder")
    if args.cmd == "demo":
        data = list(example(args.year))
        stop = date(args.year, 12, 31)
    else:
        stop = args.until or min(date.today(), date(args.year, 12, 31))
        if stop.year != args.year:
            raise ValueError("Check --year and --until")
        data = []
        if args.strava and not args.tz:
            raise ValueError("Use --tz for Strava, e.g. Europe/Paris, UTC or +01:00")
        feeds = (
            [(p, L.canonical) for p in args.input]
            + [(p, L.apple) for p in args.apple]
            + [(p, lambda f: L.strava(f, L.tz_for(args.tz))) for p in args.strava]
            + [(p, lambda f: L.strong(f, args.weight)) for p in args.strong]
        )
        for i, (p, loader) in enumerate(feeds, 1):
            n = len(data)
            for j, e in enumerate(loader(p), 1):
                v = L.check(e, args.year, stop)
                if v:
                    data.append(v)
            print("Input", i, "sessions in period", len(data) - n)
        if not data:
            raise ValueError("No sessions in this period. Check the export and dates.")
        data = L.dedup(sorted(data, key=lambda x: (x["date"], x["time"])))
    folder.mkdir(parents=True, exist_ok=True, mode=0o700)
    (folder / "media").mkdir()
    L.save_csv(folder / "review.csv", data)
    L.save_csv(folder / "media.csv", [], ["file", "date", "sport", "place", "role", "x", "y"])
    write(
        folder / "project.json",
        dict(
            year=args.year,
            until=str(stop),
            name=args.name or (("Demo" if args.lang == "en" else "Демо") if args.cmd == "demo" else ""),
            lang=args.lang,
            bpm=args.bpm,
            demo=args.cmd == "demo",
        ),
    )
    print("review.csv", dict(L.collections.Counter(e.get("status", "include") for e in data)))


def run(args, **kw):
    return subprocess.run([str(x) for x in args], check=True, **kw)


def b64(b):
    return base64.b64encode(b).decode("ascii")


def photo(folder, m):
    p = folder / "media" / m["file"]
    if (
        p.is_symlink()
        or (folder / "media").is_symlink()
        or p.suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp"}
    ):
        raise ValueError("Use regular JPG, PNG or WebP photos inside media/")
    # Decode a local still through a pipe. No input tags, EXIF or other streams are copied.
    codec = {".jpg": "mjpeg", ".jpeg": "mjpeg", ".webp": "webp", ".png": "png"}[p.suffix.lower()]
    with p.open("rb") as src:
        pic = run(
            [
                "ffmpeg",
                "-nostdin",
                "-loglevel",
                "error",
                "-f",
                "image2pipe",
                "-c:v",
                codec,
                "-i",
                "pipe:0",
                "-map_metadata",
                "-1",
                "-vf",
                "scale='min(iw,2160)':'min(ih,2560)':force_original_aspect_ratio=decrease",
                "-frames:v",
                "1",
                "-q:v",
                "2",
                "-c:v",
                "mjpeg",
                "-f",
                "image2pipe",
                "pipe:1",
            ],
            stdin=src,
            stdout=subprocess.PIPE,
        ).stdout
    if not pic.startswith(b"\xff\xd8"):
        raise ValueError("Cannot read a selected photo")
    x, y = (float(m.get(n) or 0.5) for n in ("x", "y"))
    if not 0 <= x <= 1 or not 0 <= y <= 1:
        raise ValueError("Photo focus must be 0..1")
    return dict(x=x, y=y, url="data:image/jpeg;base64," + b64(pic))


def assemble(folder):
    import hashlib

    story = read(folder / "story.json")
    media = media_list(folder)
    selected = set()
    bpm = float(story["bpm"])
    if not 45 <= bpm <= 240:
        raise ValueError("BPM must be between 45 and 240")
    pos = [0]
    beats = 0
    if not 1 <= len(story["scenes"]) <= 32:
        raise ValueError("Supply between 1 and 32 scenes")
    for scene in story["scenes"]:
        bars = scene["bars"]
        if not isinstance(bars, int) or bars < 1 or bars > 16:
            raise ValueError("bars must be a positive integer up to 16")
        beats += 4 * bars
        stop = round(beats * 60 * 30 / bpm)
        if stop - pos[-1] < 60:
            raise ValueError("Give every scene at least two seconds. Increase bars or reduce BPM.")
        pos.append(stop)
        refs = [scene.get("image")] + scene.get("images", []) + [c[2] for c in scene.get("cards", [])]
        for i in refs:
            if i is None:
                continue
            if type(i) is not int or not 0 <= i < len(media):
                raise ValueError("Missing media row index")
            selected.add(i)
    story["images"] = {str(i): photo(folder, media[i]) for i in sorted(selected)}
    story["frames"] = pos
    html = (ASSETS / "player.html").read_text(encoding="utf-8")
    for font in ["GolosText", "Unbounded", "Oswald"]:
        html = html.replace("@@" + font + "@@", b64((ASSETS / "fonts" / (font + ".ttf")).read_bytes()))
    payload = (
        json.dumps(story, ensure_ascii=True, allow_nan=False)
        .replace("<", r"\u003c")
        .replace(">", r"\u003e")
        .replace("&", r"\u0026")
    )
    licenses = "\n".join(
        p.read_text(encoding="utf8") for p in sorted((ASSETS / "fonts").glob("*-OFL.txt"))
    )
    html = html.replace("</body>", "<!--\n" + licenses.replace("--", "- -") + "\n--></body>")
    if story.get("lang") == "en":
        html = html.replace('lang="ru"', 'lang="en"')
    html = html.replace("@@DRAW@@", (ASSETS / "scenes.js").read_text(encoding="utf8")).replace(
        "@@DATA@@", payload
    )
    (folder / "preview.html").write_text(html, encoding="utf8")
    plan = dict(
        fps=30,
        bpm=bpm,
        frames=pos,
        duration=pos[-1] / 30,
        scenes=[s["kind"] for s in story["scenes"]],
        project_hash=hashlib.sha256(html.encode()).hexdigest(),
    )
    write(folder / "timeline.json", plan)
    print(
        "preview.html -",
        len(pos) - 1,
        "scenes,",
        pos[-1],
        "frames,",
        round(plan["duration"], 2),
        "s",
        flush=True,
    )
    return plan


def swishes(plan, out):
    sr = 44100
    with wave.open(str(out), "wb") as dst:
        dst.setparams((2, 2, sr, 0, "NONE", "NONE"))

        def silence(n):
            while n > 0:
                m = min(sr, n)
                dst.writeframesraw(bytes(m * 4))
                n -= m

        cursor = 0
        for j, frame in enumerate(plan["frames"][1:-1]):
            at = frame * (sr // 30) - round(0.60 * sr)
            silence(at - cursor)
            with wave.open(str(ASSETS / "audio" / f"air-{1 + j % 4}.wav"), "rb") as src:
                assert (src.getnchannels(), src.getframerate(), src.getsampwidth()) == (2, sr, 2)
                dst.writeframesraw(src.readframes(src.getnframes()))
                cursor = at + src.getnframes()
        silence(plan["frames"][-1] * (sr // 30) - cursor)


def info(path):
    return json.loads(
        run(
            ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path],
            stdout=subprocess.PIPE,
        ).stdout
    )


def check_audio(path, length, offset):
    if not path.is_file() or path.suffix.lower() not in (".wav", ".mp3", ".m4a", ".flac", ".aac", ".ogg"):
        raise ValueError("Provide a local audio file")
    probe = info(path)
    s = next(x for x in probe["streams"] if x["codec_type"] == "audio")
    avail = float(s.get("duration") or probe["format"]["duration"])
    if not 0 <= offset <= avail - length + 0.03:
        raise ValueError(
            "Music excerpt too short. Choose an earlier beat, shorten the story or export with swishes only."
        )


def mux(folder, plan, music, offset):
    dur = plan["duration"]
    temp = folder / "video-only.mp4"
    fx = folder / "swishes.wav"
    swishes(plan, fx)
    cmd = ["ffmpeg", "-v", "error", "-nostdin", "-y", "-i", temp, "-i", fx]
    if music:
        check_audio(music, dur, offset)
        cmd += [
            "-ss",
            str(offset),
            "-t",
            str(dur),
            "-i",
            music,
            "-filter_complex",
            f"[2:a:0]aresample=44100,aformat=channel_layouts=stereo,loudnorm=I=-16:TP=-2:LRA=10,aresample=44100,afade=t=in:d=0.04,afade=t=out:st={dur - 0.8}:d=0.8[m];[1:a:0]volume=0.85[f];[f][m]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.87:level=0:latency=1[a]",
            "-map",
            "0:v",
            "-map",
            "[a]",
        ]
    else:
        cmd += ["-map", "0:v", "-map", "1:a"]
    dest = folder / ("sport-wrapped.mp4" if music else "sport-wrapped-sfx.mp4")
    tmp = folder / "verified-next.mp4"
    run(
        cmd
        + [
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-ar",
            "44100",
            "-ac",
            "2",
            "-b:a",
            "256k",
            "-map_metadata",
            "-1",
            "-movflags",
            "+faststart",
            tmp,
        ]
    )
    probe = info(tmp)
    v, a = probe["streams"]
    if (
        v["codec_name"],
        v["width"],
        v["height"],
        v["avg_frame_rate"],
        int(v["nb_frames"]),
        a["codec_name"],
        a["channels"],
        v["color_space"],
    ) != ("h264", 1080, 1920, "30/1", plan["frames"][-1], "aac", 2, "bt709") or abs(
        float(a["duration"]) - dur
    ) > 0.05:
        raise ValueError("Export validation failed")
    run(
        [
            "ffmpeg",
            "-xerror",
            "-v",
            "error",
            "-nostdin",
            "-i",
            tmp,
            "-map",
            "0:v",
            "-map",
            "0:a",
            "-f",
            "null",
            "-",
        ]
    )
    tmp.replace(dest)
    print("Verified", dest.name, dest.stat().st_size, "bytes")


def render(a):
    plan = assemble(a.folder)
    if a.music and not a.video:
        raise ValueError("Use --video with --music")
    if a.video or a.proof:
        if a.music:
            check_audio(a.music, plan["duration"], a.offset)
        run(["node", HERE / "film.cjs", a.folder.resolve(), "film" if a.video else "proof"])
        if a.video:
            mux(a.folder, plan, a.music, a.offset)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    options = p.add_subparsers(dest="cmd", required=True)
    for cmd in ("prepare", "story", "render", "demo", "remix", "doctor"):
        q = options.add_parser(cmd)
        if cmd == "doctor":
            continue
        q.add_argument("folder", type=Path)
        if cmd in ("demo", "prepare"):
            q.add_argument("--year", type=int, required=cmd == "prepare", default=2024)
            q.add_argument("--name", default="")
            q.add_argument("--lang", choices=("en", "ru"), default="ru")
            q.add_argument("--bpm", type=float, default=126)
        if cmd == "prepare":
            for name in ("input", "strava", "apple", "strong"):
                q.add_argument("--" + name, type=Path, action="append", default=[])
            q.add_argument("--tz")
            q.add_argument("--weight", choices=["kg", "lb"])
            q.add_argument("--until", type=date.fromisoformat)
        if cmd == "story":
            q.add_argument("--replace-story", action="store_true")
        if cmd in ("demo", "render", "remix"):
            q.add_argument("--music", type=Path)
            q.add_argument("--offset", type=float, default=0)
            if cmd != "remix":
                q.add_argument("--video", action="store_true")
                q.add_argument("--proof", action="store_true")
    a = p.parse_args()
    if a.cmd == "doctor":
        print("Python", sys.version.split()[0], "— ready for CSV and HTML")
        for t in ["node", "ffmpeg", "ffprobe"]:
            print(t, "found" if shutil.which(t) else "missing")
        if shutil.which("node"):
            run(["node", HERE / "film.cjs", "--doctor"])
        return
    if a.cmd in ("demo", "prepare"):
        init(a)
    if a.cmd in ("demo", "story"):
        build(a.folder, getattr(a, "replace_story", False))
    if a.cmd in ("demo", "render"):
        render(a)
    if a.cmd == "remix":
        old = read(a.folder / "film.json")
        plan = assemble(a.folder)
        if old["project_hash"] != plan["project_hash"]:
            raise ValueError("Video and preview differ. Render --video first.")
        mux(a.folder, plan, a.music, a.offset)


if __name__ == "__main__":
    try:
        main()
    except (
        ValueError,
        KeyError,
        OSError,
        StopIteration,
        subprocess.CalledProcessError,
        zipfile.BadZipFile,
    ) as ex:
        sys.exit("Sport Wrapped: " + str(ex))
