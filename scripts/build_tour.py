#!/usr/bin/env python3
"""Build the 21-second website tour from the three build 54 App Store screenshots."""
import argparse
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
FONTS = "/System/Library/Fonts/Avenir Next.ttc"
SLIDES = [
    ("welcome", "Walk to unlock an app.",
     ["Every 250 steps earns 5 minutes", "on a new install."],
     "Choose the apps you want to protect."),
    ("activity", "See what you earned.",
     ["Activity shows your steps and", "earned minutes for each day."],
     "Use your minutes for one timed session."),
    ("stats", "Follow your progress.",
     ["Tap a day on the Stats chart", "to see your progress."],
     "Your first three timed sessions are included."),
]


def draw_slide(name, title, body, note):
    slide = Image.new("RGB", (1200, 675), "#f5f6f9")
    draw = ImageDraw.Draw(slide)
    ink, muted, blue = "#18212e", "#46566d", "#0865d5"
    def font(size, index=7):
        return ImageFont.truetype(FONTS, size, index=index)
    icon = Image.open(ASSETS / "app-icon-64.webp").convert("RGBA").resize((48, 48))
    slide.paste(icon, (62, 54), icon)
    draw.text((126, 59), "FeedFare", font=font(25, 0), fill=ink)
    draw.text((62, 176), title, font=font(51, 0), fill=ink)
    for i, text in enumerate(body):
        draw.text((65, 279 + 44*i), text, font=font(33), fill=muted)
    draw.text((65, 420), note, font=font(23), fill=blue)
    draw.text((65, 596), "Version 2026.11.11  ·  Simulator example", font=font(17), fill=muted)
    screen = Image.open(ASSETS / f"{name}-build54-800.webp").convert("RGB")
    screen.thumbnail((278, 602), Image.Resampling.LANCZOS)
    mask = Image.new("L", screen.size)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, screen.width-1, screen.height-1), radius=23, fill=255)
    x, y = 832, (675 - screen.height) // 2
    draw.rounded_rectangle((x-4, y-4, x+screen.width+3, y+screen.height+3), radius=27, fill="#cbd8e8")
    slide.paste(screen, (x, y), mask)
    return slide


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ffmpeg", default="ffmpeg", help="Path to an FFmpeg build with libx264")
    args = parser.parse_args()
    with TemporaryDirectory() as tmp:
        directory = Path(tmp)
        for index, slide in enumerate(SLIDES):
            frame = draw_slide(*slide)
            frame.save(directory / f"slide-{index}.png")
            if index == 0:
                frame.save(ASSETS / "build54-tour-poster.webp", quality=77, method=6)
        # One closing frame sets the end timestamp for the final seven-second slide.
        (directory / "slide-3.png").hardlink_to(directory / "slide-2.png")
        subprocess.run([
            args.ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-framerate", "1/7",
            "-i", str(directory / "slide-%d.png"), "-vf", "scale=1280:720:flags=lanczos,fps=24",
            "-t", "21", "-c:v", "libx264", "-profile:v", "main", "-pix_fmt", "yuv420p",
            "-crf", "20", "-preset", "slow", "-movflags", "+faststart", str(ASSETS / "build54-tour.mp4")
        ], check=True)
    captions = ["WEBVTT", ""]
    for i, (_, title, body, note) in enumerate(SLIDES):
        captions.extend([f"00:00:{i*7:02}.000 --> 00:00:{(i+1)*7:02}.000",
                         title, " ".join(body), note, ""])
    (ASSETS / "build54-tour.vtt").write_text("\n".join(captions))


if __name__ == "__main__":
    main()
