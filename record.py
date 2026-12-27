# SPDX-License-Identifier: MIT

# /// script
# requires-python = ">=3.10"
# ///
"""Record the Stellarium script as an MP4 file.

Usage: uv run record.py [--portrait] [--preview]

Each worker is a separate Stellarium process with a temporary copy of your
profile settings, so your own settings are not changed. Needs Stellarium and ffmpeg.
--portrait records 1080x1920 for phones instead of 1920x1080.
--preview saves one frame per second to a contact sheet instead of a video.
"""
import configparser, io, os, pathlib, shutil, subprocess, sys, tempfile

from end_card import ENCODE, FPS, add_logo

HERE = pathlib.Path(__file__).resolve().parent
EXE = r"C:\Program Files\Stellarium\stellarium.exe"
SRC = HERE / "io-eclipse-2026-12-24.ssc"
STARTS = [0, 350, 700, 1025, 1375, 1725, 2075, 2425]  # each worker records one range of frames
FRAMES = STARTS[-1]
PREVIEW = "--preview" in sys.argv
STEP = FPS if PREVIEW else 1
PORTRAIT = "--portrait" in sys.argv
WIDTH, HEIGHT = (1080, 1920) if PORTRAIT else (1920, 1080)
NAME = "io-eclipse-2026-12-24" + ("-portrait" if PORTRAIT else "") + ".mp4"
BASE = pathlib.Path(os.environ["APPDATA"]) / "Stellarium" / "config.ini"
OVERRIDES = {
    "init_location": {"location": "Bengaluru, India", "last_location": "12.9716, 77.5946"},
    "localization": {"app_locale": "en", "sky_locale": "en"},
    "navigation": {"min_fov": "0.0008"},  # allows a larger view of Io
    "scripts": {"flag_script_allow_write_absolute_path": "true", "flag_allow_screenshots_dir": "true"},
    # A portrait frame is taller than most screens, so the window is half size
    # and Stellarium renders the pictures at full size.
    "main": {"screenshot_custom_size": "true", "screenshot_custom_width": str(WIDTH),
             "screenshot_custom_height": str(HEIGHT)},
    "video": {"fullscreen": "false", "screen_w": str(WIDTH // 2 if PORTRAIT else WIDTH),
              "screen_h": str(HEIGHT // 2 if PORTRAIT else HEIGHT), "screen_x": "40", "screen_y": "40"},
}


def config():
    """Your Stellarium configuration, with the window and script settings changed."""
    c = configparser.RawConfigParser(strict=False)
    c.optionxform = str
    c.read(BASE, encoding="utf-8")
    for section, values in OVERRIDES.items():
        if not c.has_section(section):
            c.add_section(section)
        for key, value in values.items():
            c.set(section, key, value)
    out = io.StringIO()
    c.write(out)
    return out.getvalue()


def start(tmp, shots, n):
    user = tmp / f"user{n}"
    (user / "scripts").mkdir(parents=True)
    (user / "config.ini").write_text(config(), encoding="utf-8")
    text = SRC.read_text(encoding="utf-8")
    for old, new in (
        ("var W = core.getScreenWidth(), H = core.getScreenHeight();", f"var W = {WIDTH}, H = {HEIGHT};"),
        ("var DY = 0;", f"var DY = {HEIGHT // 2 if PORTRAIT else 0};"),
        ('var SHOT_DIR = "";', f'var SHOT_DIR = "{shots.as_posix()}";'),
        ("var FRAME_STEP = 1;", f"var FRAME_STEP = {STEP};"),
        ("var FROM = 0, TO = 1e9;", f"var FROM = {STARTS[n]}, TO = {STARTS[n + 1]};"),
    ):
        assert text.count(old) == 1, old
        text = text.replace(old, new)
    (user / "scripts" / "rec.ssc").write_text(text, encoding="utf-8")
    log = open(user / "run.txt", "w")
    return subprocess.Popen(
        [EXE, "--user-dir", str(user), "--startup-script", "rec.ssc"], stdout=log, stderr=log
    )


def main():
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="io-eclipse-"))
    shots = tmp / "frames"
    shots.mkdir()
    procs = [start(tmp, shots, n) for n in range(len(STARTS) - 1)]
    try:
        for p in procs:
            p.wait(timeout=70 if PREVIEW else 500)
    finally:
        for p in procs:
            if p.poll() is None:
                p.kill()
    got = sorted(shots.glob("f*.png"))
    want = [f"f{i:05d}.png" for i in range(0, FRAMES, STEP)]
    missing = sorted(set(want) - {p.name for p in got})
    print(f"{len(got)} frames in {shots}, missing {len(missing)}: {missing[:10]}")
    listing = tmp / "list.txt"
    listing.write_text("".join(f"file '{p.as_posix()}'\nduration {STEP / FPS}\n" for p in got))
    source = ["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(listing)]
    if PREVIEW:
        out = tmp / "sheet.png"
        subprocess.run(source + ["-vf", f"scale={240 if PORTRAIT else 480}:-1,tile=10x10", "-frames:v", "1", str(out)], check=True)
    else:
        if missing:
            sys.exit("incomplete recording")
        out = HERE / "video" / NAME
        body = tmp / "body.mp4"
        subprocess.run(source + ["-vf", f"scale={WIDTH}:{HEIGHT}", *ENCODE, str(body)], check=True)
        add_logo(body, out)
        shutil.rmtree(tmp)  # the temporary folder made above
    print(out)


main()
