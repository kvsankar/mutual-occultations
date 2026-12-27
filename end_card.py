# SPDX-License-Identifier: MIT
"""Add the BAS logo as the last shot of a video: 3 seconds, white on black.

Usage: uv run end_card.py INPUT.mp4 OUTPUT.mp4

INPUT must be a video from record.py. Run it once per video: a second run adds
a second logo. The video itself is copied, not encoded again.
"""
import pathlib
import subprocess
import sys
import tempfile

LOGO = pathlib.Path(__file__).resolve().parent / "assets" / "bas_logo_white.png"
SECONDS, FPS = 3, 25
# record.py uses the same settings, so that the two parts can be joined.
ENCODE = ["-r", str(FPS), "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart"]


def add_logo(source, target):
    size = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height",
         "-of", "csv=p=0", str(source)], check=True, capture_output=True, text=True).stdout
    width, height = map(int, size.strip().split(","))
    logo = round(width * (0.7 if height > width else 0.38))
    with tempfile.TemporaryDirectory() as tmp:
        card, parts = pathlib.Path(tmp, "card.mp4"), pathlib.Path(tmp, "parts.txt")
        subprocess.run(
            ["ffmpeg", "-v", "error", "-loop", "1", "-framerate", str(FPS), "-t", str(SECONDS), "-i", str(LOGO),
             "-vf", f"scale={logo}:-2:flags=lanczos,pad={width}:{height}:-1:-1:black,setsar=1,fade=in:d=0.4",
             *ENCODE, str(card)], check=True)
        parts.write_text("".join(f"file '{pathlib.Path(p).resolve().as_posix()}'\n" for p in (source, card)))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(parts),
                        "-c", "copy", "-movflags", "+faststart", str(target)], check=True)


if __name__ == "__main__":
    if len(sys.argv) != 3 or pathlib.Path(sys.argv[1]).resolve() == pathlib.Path(sys.argv[2]).resolve():
        sys.exit(__doc__)
    add_logo(sys.argv[1], sys.argv[2])
