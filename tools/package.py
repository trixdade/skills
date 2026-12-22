"""Create a deterministic ZIP from the public skill files only."""

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo
import sys

root = Path(__file__).resolve().parents[1]
name = "sport-wrapped"
source = root / "skills" / name
files = {
    "SKILL.md",
    "README.md",
    "README.en.md",
    "agents/openai.yaml",
    "assets/player.html",
    "assets/scenes.js",
    "scripts/english.py",
    "scripts/wrap.py",
    "scripts/film.cjs",
    "scripts/ledger.py",
    "scripts/story.py",
    *(f"references/{key}.md" for key in ("data", "design", "run", "sources")),
    *(
        f"assets/fonts/{font}{suffix}"
        for font in ("Unbounded", "GolosText", "Oswald")
        for suffix in (".ttf", "-OFL.txt")
    ),
    *(f"assets/audio/air-{k}.wav" for k in range(1, 5)),
}


def main():
    check = "--check" in sys.argv[1:]
    output = root / "dist" / (name + ".zip")
    contents = {}
    for rel in sorted(files):
        file = source / rel
        if not file.is_file() or file.is_symlink() or not file.resolve().is_relative_to(source.resolve()):
            raise SystemExit("Missing or linked skill resource: " + rel)
        data = file.read_bytes()
        if file.suffix not in (".ttf", ".wav"):
            data = data.decode("utf-8").replace("\r\n", "\n").encode("utf-8")
        contents[name + "/" + rel] = data
    if not check:
        output.parent.mkdir(exist_ok=True)
        with ZipFile(output, "w", compression=ZIP_DEFLATED) as z:
            for path, body in contents.items():
                stamp = ZipInfo(path)
                stamp.create_system = 3
                stamp.external_attr = 0o100644 << 16
                z.writestr(stamp, body, compress_type=ZIP_DEFLATED, compresslevel=9)
    with ZipFile(output) as z:
        if (
            z.testzip()
            or z.namelist() != list(contents)
            or any(z.read(path) != body for path, body in contents.items())
        ):
            raise SystemExit("Rebuild the ZIP from the current skill")
    print(name, len(contents), "verified files,", output.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
