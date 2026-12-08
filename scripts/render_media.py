#!/usr/bin/env python3
"""
Generate editorial launch media for the make.fun bounty:
  "Quote the Launch: Most Engaging Post Wins" (#LaunchPost)

Outputs:
  - media/launch-poster.png (1600x900, 16:9 X feed optimal still)
  - media/launch-clip.mp4   (1280x720, 8s H.264 + AAC motion graphic)

Visual direction:
  - Warm archival paper (#F5F0E6) with carbon ink (#151513) and editorial
    vermilion accent (#C8321A). High contrast (> 5:1 everywhere), crisp
    broadsheet typography, zero generic dark-mode neon gradients.
"""

from __future__ import annotations

import math
import os
import shutil
import struct
import subprocess
import tempfile
import wave
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(__file__).resolve().parent.parent
MEDIA_DIR = REPO_ROOT / "media"

# Palette (2 neutrals + 1 accent)
BG_PAPER = (245, 240, 230)
BG_CARD = (237, 230, 216)
INK = (21, 21, 19)
MUTED = (85, 81, 74)
RULE_LINE = (196, 188, 173)
ACCENT = (200, 50, 26)
ACCENT_SOFT = (232, 212, 204)
WHITE = (252, 250, 246)

FONT_SERIF_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
FONT_SERIF_ITALIC = "/usr/share/fonts/truetype/liberation/LiberationSerif-BoldItalic.ttf"
FONT_SANS_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
FONT_SANS_REG = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
FONT_MONO_BOLD = "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf"
FONT_MONO_REG = "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf"


def load_font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def ease_out_cubic(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def blend(c1: tuple[int, int, int], c2: tuple[int, int, int], alpha: float) -> tuple[int, int, int]:
    a = max(0.0, min(1.0, alpha))
    return (
        int(round(c1[0] + (c2[0] - c1[0]) * a)),
        int(round(c1[1] + (c2[1] - c1[1]) * a)),
        int(round(c1[2] + (c2[2] - c1[2]) * a)),
    )


def draw_signal_emblem(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    scale: float,
    pulse_phase: float,
    alpha: float = 1.0,
) -> None:
    """Draw a crisp geometric broadcast / launch signal mark."""
    ink_c = blend(BG_CARD, INK, alpha)
    acc_c = blend(BG_CARD, ACCENT, alpha)

    # Outer anchor circle
    r_core = 14 * scale
    draw.ellipse(
        [cx - r_core, cy - r_core, cx + r_core, cy + r_core],
        fill=acc_c,
    )

    # Three crisp concentric arcs radiating right-upward
    for idx in range(3):
        base_r = (36 + idx * 24) * scale
        wave_boost = 0.6 + 0.4 * math.sin(pulse_phase * 2.0 * math.pi - idx * 0.9)
        arc_color = blend(BG_CARD, ACCENT if idx == 0 else ink_c, alpha * wave_boost)
        width = max(2, int(round((5.5 - idx * 0.9) * scale)))
        bbox = [cx - base_r, cy - base_r, cx + base_r, cy + base_r]
        draw.arc(bbox, start=-52, end=52, fill=arc_color, width=width)


def render_canvas(
    width: int,
    height: int,
    t_sec: float | None = None,
    supersample: int = 2,
) -> Image.Image:
    """
    Render either the static poster (t_sec=None) or an animation frame at t_sec.
    """
    ss = supersample
    W, H = width * ss, height * ss
    img = Image.new("RGB", (W, H), BG_PAPER)
    draw = ImageDraw.Draw(img)

    # Scale factor relative to 1600x900 baseline
    s = (W / 1600.0)

    # Animation progress helpers (1.0 when static)
    if t_sec is None:
        p_header = 1.0
        p_line1 = 1.0
        p_line2 = 1.0
        p_line3 = 1.0
        p_sub = 1.0
        p_card = 1.0
        p_prompt = 1.0
        pulse = 0.25
    else:
        p_header = ease_out_cubic(t_sec / 0.45)
        p_line1 = ease_out_cubic((t_sec - 0.25) / 0.50)
        p_line2 = ease_out_cubic((t_sec - 0.55) / 0.50)
        p_line3 = ease_out_cubic((t_sec - 0.85) / 0.55)
        p_sub = ease_out_cubic((t_sec - 1.35) / 0.55)
        p_card = ease_out_cubic((t_sec - 1.75) / 0.65)
        p_prompt = ease_out_cubic((t_sec - 2.35) / 0.55)
        pulse = t_sec / 2.2

    margin_x = 84 * s
    margin_y = 64 * s

    # Outer editorial framing rules (top double rule, bottom single rule)
    top_y = margin_y
    draw.rectangle(
        [margin_x, top_y, margin_x + (W - 2 * margin_x) * p_header, top_y + 4 * s],
        fill=INK,
    )
    draw.rectangle(
        [margin_x, top_y + 10 * s, margin_x + (W - 2 * margin_x) * p_header, top_y + 12 * s],
        fill=INK,
    )

    # Masthead strip
    f_mono_sm = load_font(FONT_MONO_BOLD, int(round(20 * s)))
    f_mono_xs = load_font(FONT_MONO_REG, int(round(17 * s)))
    f_serif_xl = load_font(FONT_SERIF_BOLD, int(round(88 * s)))
    f_sans_md = load_font(FONT_SANS_REG, int(round(26 * s)))
    f_sans_md_b = load_font(FONT_SANS_BOLD, int(round(26 * s)))
    f_sans_sm_b = load_font(FONT_SANS_BOLD, int(round(20 * s)))
    f_sans_sm = load_font(FONT_SANS_REG, int(round(19 * s)))
    f_serif_md = load_font(FONT_SERIF_ITALIC, int(round(30 * s)))

    hdr_color = blend(BG_PAPER, INK, p_header)
    hdr_muted = blend(BG_PAPER, MUTED, p_header)
    hdr_accent = blend(BG_PAPER, ACCENT, p_header)

    meta_y = top_y + 24 * s
    draw.text((margin_x, meta_y), "LAUNCH DISPATCH", font=f_mono_sm, fill=hdr_color)
    draw.text((margin_x + 245 * s, meta_y), "DEC 08, 2026  /  OPEN ESCROW", font=f_mono_xs, fill=hdr_muted)

    # Right-aligned #LaunchPost stamp in masthead
    tag_text = "#LaunchPost"
    tb = draw.textbbox((0, 0), tag_text, font=f_mono_sm)
    tag_w = tb[2] - tb[0]
    tag_h = tb[3] - tb[1]
    pad_x, pad_y = 16 * s, 8 * s
    tag_x1 = W - margin_x
    tag_x0 = tag_x1 - tag_w - 2 * pad_x
    tag_y0 = meta_y - 6 * s
    tag_y1 = tag_y0 + tag_h + 2 * pad_y
    draw.rectangle([tag_x0, tag_y0, tag_x1, tag_y1], fill=hdr_accent)
    draw.text((tag_x0 + pad_x, tag_y0 + pad_y - 2 * s), tag_text, font=f_mono_sm, fill=WHITE)

    # Divider below masthead
    div_y = top_y + 72 * s
    draw.line([(margin_x, div_y), (W - margin_x, div_y)], fill=RULE_LINE, width=max(1, int(round(2 * s))))

    # Left column: Headline + concrete subhead
    left_x = margin_x
    col_split_x = W * 0.615
    max_left_w = col_split_x - left_x - 42 * s

    hl_y0 = div_y + 56 * s
    line_step = 104 * s

    headlines = [
        ("SHIP IT LOUD.", p_line1, INK),
        ("LET THE TIMELINE", p_line2, INK),
        ("DECIDE.", p_line3, ACCENT),
    ]
    for idx, (text, prog, color) in enumerate(headlines):
        bb = draw.textbbox((0, 0), text, font=f_serif_xl)
        if (bb[2] - bb[0]) > max_left_w:
            raise ValueError(f"Headline line {text!r} exceeds left column width")
        offset_y = (1.0 - prog) * 28 * s
        c = blend(BG_PAPER, color, prog)
        draw.text((left_x, hl_y0 + idx * line_step + offset_y), text, font=f_serif_xl, fill=c)

    # Short horizontal vermilion bar under headline
    bar_y = hl_y0 + 3 * line_step + 22 * s
    draw.rectangle(
        [left_x, bar_y, left_x + 128 * s * p_sub, bar_y + 6 * s],
        fill=blend(BG_PAPER, ACCENT, p_sub),
    )

    # Concrete human subcopy
    sub_y = bar_y + 36 * s
    sub_offset = (1.0 - p_sub) * 18 * s
    draw.text(
        (left_x, sub_y + sub_offset),
        "Most launches vanish in the feed or fake reach with bots.",
        font=f_sans_md_b,
        fill=blend(BG_PAPER, INK, p_sub),
    )
    draw.text(
        (left_x, sub_y + 42 * s + sub_offset),
        "This one puts real USDC in open escrow for public signal.",
        font=f_sans_md,
        fill=blend(BG_PAPER, MUTED, p_sub),
    )

    # Vertical column rule
    draw.line(
        [(col_split_x, div_y + 36 * s), (col_split_x, H - margin_y - 84 * s)],
        fill=RULE_LINE,
        width=max(1, int(round(2 * s))),
    )

    # Right column: Editorial Launch Scorecard Ticket
    card_x0 = col_split_x + 36 * s
    card_x1 = W - margin_x
    card_y0 = div_y + 44 * s + (1.0 - p_card) * 24 * s
    card_y1 = H - margin_y - 96 * s + (1.0 - p_card) * 24 * s

    card_bg = blend(BG_PAPER, BG_CARD, p_card)
    card_border = blend(BG_PAPER, INK, p_card)
    draw.rectangle([card_x0, card_y0, card_x1, card_y1], fill=card_bg, outline=card_border, width=max(2, int(round(3 * s))))

    # Top accent header band inside card
    band_h = 54 * s
    draw.rectangle([card_x0, card_y0, card_x1, card_y0 + band_h], fill=card_border)
    draw.text(
        (card_x0 + 24 * s, card_y0 + 16 * s),
        "SCORING RULE / PUBLIC X",
        font=f_mono_sm,
        fill=blend(BG_PAPER, WHITE, p_card),
    )

    # Signal emblem inside card
    emblem_cx = card_x0 + 62 * s
    emblem_cy = card_y0 + band_h + 78 * s
    draw_signal_emblem(draw, emblem_cx, emblem_cy, s * 0.90, pulse, alpha=p_card)

    # Metric breakdown beside emblem
    tx = card_x0 + 166 * s
    ty = card_y0 + band_h + 36 * s
    draw.text((tx, ty), "SCORE =", font=f_mono_xs, fill=blend(BG_CARD, MUTED, p_card))
    draw.text((tx, ty + 28 * s), "LIKES +", font=f_sans_md_b, fill=blend(BG_CARD, INK, p_card))
    draw.text((tx, ty + 62 * s), "REPOSTS +", font=f_sans_md_b, fill=blend(BG_CARD, INK, p_card))
    draw.text((tx, ty + 96 * s), "QUOTES", font=f_sans_md_b, fill=blend(BG_CARD, ACCENT, p_card))

    # Card inner rule
    mid_y = card_y0 + band_h + 178 * s
    draw.line([(card_x0 + 24 * s, mid_y), (card_x1 - 24 * s, mid_y)], fill=RULE_LINE, width=max(1, int(round(2 * s))))

    # Three factual pillars (no fabricated stats)
    rows = [
        ("WINDOW", "24H PUBLIC SPRINT"),
        ("PRIZES", "TOP 3 / ON-CHAIN ESCROW"),
        ("SIGNAL", "REAL REACH ONLY, NO BOTS"),
    ]
    row_y = mid_y + 22 * s
    for label, val in rows:
        draw.text((card_x0 + 24 * s, row_y), label, font=f_mono_xs, fill=blend(BG_CARD, MUTED, p_card))
        draw.text((card_x0 + 120 * s, row_y - 2 * s), val, font=f_sans_sm_b, fill=blend(BG_CARD, INK, p_card))
        row_y += 40 * s

    # Highlighted reply/quote prompt strip inside bottom of card
    cta_y0 = row_y + 16 * s
    cta_y1 = card_y1 - 20 * s
    if cta_y1 > cta_y0 + 36 * s:
        draw.rectangle(
            [card_x0 + 20 * s, cta_y0, card_x1 - 20 * s, cta_y1],
            fill=blend(BG_CARD, ACCENT_SOFT, p_prompt),
            outline=blend(BG_CARD, ACCENT, p_prompt),
            width=max(1, int(round(2 * s))),
        )
        draw.text(
            (card_x0 + 36 * s, cta_y0 + 16 * s),
            "YOUR MOVE",
            font=f_mono_xs,
            fill=blend(BG_CARD, ACCENT, p_prompt),
        )
        draw.text(
            (card_x0 + 36 * s, cta_y0 + 44 * s),
            "Quote this with what you shipped",
            font=f_sans_sm_b,
            fill=blend(BG_CARD, INK, p_prompt),
        )
        draw.text(
            (card_x0 + 36 * s, cta_y0 + 72 * s),
            "this week so builders find it.",
            font=f_sans_sm,
            fill=blend(BG_CARD, MUTED, p_prompt),
        )

    # Bottom footer strip
    foot_y = H - margin_y - 54 * s
    draw.line([(margin_x, foot_y), (W - margin_x, foot_y)], fill=INK, width=max(1, int(round(2 * s))))
    draw.text(
        (margin_x, foot_y + 16 * s),
        "Quote the Launch  |  Real voices, real builders.",
        font=f_serif_md,
        fill=blend(BG_PAPER, INK, p_prompt),
    )

    right_foot = "#LaunchPost"
    rf_box = draw.textbbox((0, 0), right_foot, font=f_mono_sm)
    draw.text(
        (W - margin_x - (rf_box[2] - rf_box[0]), foot_y + 22 * s),
        right_foot,
        font=f_mono_sm,
        fill=blend(BG_PAPER, ACCENT, p_prompt),
    )

    if ss > 1:
        img = img.resize((width, height), Image.Resampling.LANCZOS)
    return img


def synthesize_audio(wav_path: Path, duration_sec: float = 8.0, sample_rate: int = 44100) -> None:
    """Create a subtle, clean editorial percussion + warm chord bed (no jarring beeps)."""
    total_samples = int(duration_sec * sample_rate)
    # Soft warm chord hits aligned with visual beats (0.25s, 0.85s, 1.75s, 2.35s, 4.5s)
    notes = [
        (0.20, 220.0, 1.4, 0.16),   # A3
        (0.55, 277.18, 1.3, 0.14),  # C#4
        (0.85, 329.63, 1.5, 0.16),  # E4
        (1.75, 440.0, 1.8, 0.15),   # A4
        (2.35, 329.63, 2.2, 0.13),  # E4
        (2.35, 493.88, 2.2, 0.11),  # B4
        (4.40, 220.0, 2.6, 0.14),   # A3 warm resolve
        (4.40, 329.63, 2.6, 0.12),  # E4
        (4.40, 440.0, 2.6, 0.10),   # A4
    ]

    buf = bytearray()
    for i in range(total_samples):
        t = i / sample_rate
        val = 0.0
        for start, freq, decay, amp in notes:
            dt = t - start
            if 0.0 <= dt < decay * 2.5:
                env = min(1.0, dt / 0.015) * math.exp(-dt / (decay * 0.45))
                # Warm fundamental + gentle 2nd harmonic
                sig = math.sin(2.0 * math.pi * freq * dt) + 0.22 * math.sin(4.0 * math.pi * freq * dt)
                val += amp * env * sig
        # Smooth fade out over last 0.6s
        if t > duration_sec - 0.6:
            val *= max(0.0, (duration_sec - t) / 0.6)
        sample = max(-0.85, min(0.85, val))
        buf.extend(struct.pack("<h", int(sample * 32767)))

    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(bytes(buf))


def render_video(out_mp4: Path, fps: int = 24, duration_sec: float = 8.0) -> None:
    """Render an 8-second 1280x720 H.264 + AAC launch clip via ffmpeg."""
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg is required to render media/launch-clip.mp4")

    total_frames = int(fps * duration_sec)
    with tempfile.TemporaryDirectory(prefix="launch_clip_") as tmp:
        tmp_dir = Path(tmp)
        wav_path = tmp_dir / "bed.wav"
        synthesize_audio(wav_path, duration_sec=duration_sec)

        for idx in range(total_frames):
            t_sec = idx / fps
            frame = render_canvas(1280, 720, t_sec=t_sec, supersample=1)
            frame.save(tmp_dir / f"frame_{idx:04d}.png", optimize=False)

        cmd = [
            ffmpeg,
            "-y",
            "-framerate",
            str(fps),
            "-i",
            str(tmp_dir / "frame_%04d.png"),
            "-i",
            str(wav_path),
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-profile:v",
            "main",
            "-crf",
            "21",
            "-movflags",
            "+faststart",
            "-c:a",
            "aac",
            "-b:a",
            "128k",
            "-shortest",
            str(out_mp4),
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def main() -> None:
    MEDIA_DIR.mkdir(parents=True, exist_ok=True)
    poster_path = MEDIA_DIR / "launch-poster.png"
    clip_path = MEDIA_DIR / "launch-clip.mp4"

    poster = render_canvas(1600, 900, t_sec=None, supersample=2)
    poster.save(poster_path, format="PNG", optimize=True)
    print(f"Wrote {poster_path} ({poster_path.stat().st_size} bytes)")

    render_video(clip_path, fps=24, duration_sec=8.0)
    print(f"Wrote {clip_path} ({clip_path.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
