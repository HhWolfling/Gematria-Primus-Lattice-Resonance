"""
render_gumroad_banners.py — Gumroad Cover (1280x720) & Preview Banner (1920x1080) Renderer.
Repository target: HhWolfling/Gematria-Primus-Lattice-Resonance/scripts/render_gumroad_banners.py

Palette:
  - Void Background : #05050A
  - Neon Cyan       : #00FFCC
  - Neon Magenta    : #FF007F
  - Radiant Gold    : #FFD700
"""

from __future__ import annotations

import argparse
import math
import os
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

from PIL import Image, ImageDraw, ImageFilter, ImageFont

# =============================================================================
# 1. CANONICAL PALETTE & GEMATRIA PRIMUS LATTICE DATA
# =============================================================================

VOID_RGB: Tuple[int, int, int] = (5, 5, 10)          # #05050A
CYAN_RGB: Tuple[int, int, int] = (0, 255, 204)       # #00FFCC
MAGENTA_RGB: Tuple[int, int, int] = (255, 0, 127)    # #FF007F
GOLD_RGB: Tuple[int, int, int] = (255, 215, 0)       # #FFD700
TEXT_RGB: Tuple[int, int, int] = (232, 248, 244)
MUTED_RGB: Tuple[int, int, int] = (128, 160, 154)

GEMATRIA_PRIMUS: Tuple[Tuple[str, str, int], ...] = (
    ("ᚠ", "F", 2),   ("ᚢ", "U", 3),   ("ᚦ", "TH", 5),  ("ᚩ", "O", 7),   ("ᚱ", "R", 11),
    ("ᚳ", "C", 13),  ("ᚷ", "G", 17),  ("ᚹ", "W", 19),  ("ᚻ", "H", 23),  ("ᚾ", "N", 29),
    ("ᛁ", "I", 31),  ("ᛄ", "J", 37),  ("ᛇ", "EO", 41), ("ᛈ", "P", 43),  ("ᛉ", "X", 47),
    ("ᛋ", "S", 53),  ("ᛏ", "T", 59),  ("ᛒ", "B", 61),  ("ᛖ", "E", 67),  ("ᛗ", "M", 71),
    ("ᛚ", "L", 73),  ("ᛝ", "ING", 79),("ᛟ", "OE", 83), ("ᛞ", "D", 89),  ("ᚪ", "A", 97),
    ("ᚫ", "AE", 101),("ᚣ", "Y", 103), ("ᛡ", "IA", 107),("ᛠ", "EA", 109),
)

# Indices possessing single-glyph Glagolitic numerals congruent modulo 29
GLAGOLITIC_ANCHOR_INDICES = {1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 17, 20, 21, 22, 23, 26}


# =============================================================================
# 2. CROSS-PLATFORM FONT LOADER (UNICODE RUNES + MONOSPACE HUD)
# =============================================================================

def _find_font_path(candidates: Sequence[str]) -> Optional[str]:
    win_fonts = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
    linux_dirs = [
        Path("/usr/share/fonts/truetype/dejavu"),
        Path("/usr/share/fonts/truetype/noto"),
        Path("/usr/share/fonts/TTF"),
        Path("/System/Library/Fonts"),
    ]
    for name in candidates:
        p = Path(name)
        if p.exists():
            return str(p)
        win_candidate = win_fonts / name
        if win_candidate.exists():
            return str(win_candidate)
        for d in linux_dirs:
            lin_candidate = d / name
            if lin_candidate.exists():
                return str(lin_candidate)
    return None


class FontBank:
    """Caches scaled TrueType fonts for geometric UI, monospace code, and Unicode runes."""

    def __init__(self, scale: int = 2) -> None:
        self.scale = scale
        self.ui_bold_path = _find_font_path(
            ["segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf", "Helvetica.ttc"]
        )
        self.mono_path = _find_font_path(
            ["consolab.ttf", "consola.ttf", "DejaVuSansMono-Bold.ttf", "DejaVuSansMono.ttf"]
        )
        self.symbol_path = _find_font_path(
            ["seguisym.ttf", "NotoSansRunic-Regular.ttf", "DejaVuSans.ttf"]
        )
        self._cache: Dict[Tuple[str, int], ImageFont.FreeTypeFont | ImageFont.ImageFont] = {}

    def get(self, kind: str, size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
        scaled_size = max(10, int(size * self.scale))
        key = (kind, scaled_size)
        if key in self._cache:
            return self._cache[key]

        path_map = {
            "ui": self.ui_bold_path,
            "mono": self.mono_path,
            "symbol": self.symbol_path,
        }
        chosen = path_map.get(kind) or self.ui_bold_path or self.symbol_path
        if chosen:
            font = ImageFont.truetype(chosen, scaled_size)
        else:
            font = ImageFont.load_default()
        self._cache[key] = font
        return font


# =============================================================================
# 3. PROCEDURAL TOROIDAL LATTICE & MAHAVIDYA DSP ARTWORK
# =============================================================================

def _lerp_color(
    c1: Tuple[int, int, int],
    c2: Tuple[int, int, int],
    t: float,
) -> Tuple[int, int, int]:
    t = max(0.0, min(1.0, t))
    return (
        int(c1[0] + (c2[0] - c1[0]) * t),
        int(c1[1] + (c2[1] - c1[1]) * t),
        int(c1[2] + (c2[2] - c1[2]) * t),
    )


def _node_xy(
    idx: int,
    cx: float,
    cy: float,
    major_r: float,
    minor_r: float,
    tilt_rad: float = 0.42,
) -> Tuple[float, float, float]:
    """Project Modulo 29 toroidal node k onto 2D canvas with depth z."""
    theta = (2.0 * math.pi * idx) / 29.0 - math.pi * 0.5
    phi = (2.0 * math.pi * ((idx * 3) % 29)) / 29.0
    radial = major_r + minor_r * math.cos(phi)
    x = cx + radial * math.cos(theta)
    y = cy + radial * math.sin(theta) * math.cos(tilt_rad) - minor_r * math.sin(phi) * math.sin(tilt_rad)
    z = math.sin(theta) * math.sin(tilt_rad) + 0.35 * math.cos(phi)
    return x, y, z


def draw_toroidal_lattice(
    base_img: Image.Image,
    fonts: FontBank,
    cx: float,
    cy: float,
    major_r: float,
    minor_r: float,
    scale: int,
    show_all_runes: bool = True,
) -> None:
    """Render glowing raymarched-style Modulo 29 torus, chords, Newton Node, and 29 runes."""
    w, h = base_img.size
    glow_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sharp_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    g_draw = ImageDraw.Draw(glow_layer)
    s_draw = ImageDraw.Draw(sharp_layer)

    # 1. Background polar grid & 29 radial phase spokes
    for ring_mult, col, alpha in [
        (1.48, CYAN_RGB, 34),
        (1.24, MAGENTA_RGB, 38),
        (0.76, CYAN_RGB, 30),
        (0.42, GOLD_RGB, 46),
    ]:
        rx = major_r * ring_mult
        ry = rx * 0.88
        s_draw.ellipse(
            [cx - rx, cy - ry, cx + rx, cy + ry],
            outline=(*col, alpha),
            width=max(1, scale),
        )

    for k in range(29):
        ang = (2.0 * math.pi * k) / 29.0 - math.pi * 0.5
        r_in = major_r * 0.25
        r_out = major_r * 1.46
        x0, y0 = cx + r_in * math.cos(ang), cy + r_in * math.sin(ang) * 0.88
        x1, y1 = cx + r_out * math.cos(ang), cy + r_out * math.sin(ang) * 0.88
        spoke_col = GOLD_RGB if k in (0, 14, 28) else CYAN_RGB
        spoke_alpha = 65 if k in (0, 14, 28) else 22
        s_draw.line([(x0, y0), (x1, y1)], fill=(*spoke_col, spoke_alpha), width=max(1, scale))

    # 2. Continuous toroidal poloidal ribbons (360-step harmonic torus curves)
    ribbon_steps = 420
    for ribbon_idx, (phase_shift, c_start, c_end, alpha) in enumerate([
        (0.0, CYAN_RGB, MAGENTA_RGB, 145),
        (2.094, MAGENTA_RGB, GOLD_RGB, 115),
        (4.188, CYAN_RGB, GOLD_RGB, 115),
    ]):
        pts: List[Tuple[float, float]] = []
        for step in range(ribbon_steps + 1):
            t = (2.0 * math.pi * step) / ribbon_steps
            u = t - math.pi * 0.5
            v = 3.0 * t + phase_shift
            radial = major_r + minor_r * math.cos(v)
            px = cx + radial * math.cos(u)
            py = cy + radial * math.sin(u) * math.cos(0.42) - minor_r * math.sin(v) * math.sin(0.42)
            pts.append((px, py))

        for i in range(len(pts) - 1):
            frac = i / len(pts)
            col = _lerp_color(c_start, c_end, 0.5 + 0.5 * math.sin(frac * 2.0 * math.pi + ribbon_idx))
            g_draw.line([pts[i], pts[i + 1]], fill=(*col, alpha), width=max(2, 3 * scale))
            s_draw.line([pts[i], pts[i + 1]], fill=(*col, min(255, alpha + 55)), width=max(1, scale))

    # 3. Compute 29 projected nodes and draw prime-step chords (+7 and +11 mod 29)
    nodes_2d = [_node_xy(k, cx, cy, major_r, minor_r) for k in range(29)]

    for k in range(29):
        x0, y0, _ = nodes_2d[k]
        x1, y1, _ = nodes_2d[(k + 1) % 29]
        x7, y7, _ = nodes_2d[(k + 7) % 29]
        x11, y11, _ = nodes_2d[(k + 11) % 29]

        s_draw.line([(x0, y0), (x1, y1)], fill=(*CYAN_RGB, 120), width=max(1, int(1.5 * scale)))
        g_draw.line([(x0, y0), (x7, y7)], fill=(*MAGENTA_RGB, 72), width=max(1, int(1.5 * scale)))
        s_draw.line([(x0, y0), (x11, y11)], fill=(*GOLD_RGB, 48), width=max(1, scale))

    # 4. Central 1033 Newton Node Core + Golden Spokes to Anchor Nodes (00, 14, 28)
    for anchor_idx in (0, 14, 28):
        ax, ay, _ = nodes_2d[anchor_idx]
        g_draw.line([(cx, cy), (ax, ay)], fill=(*GOLD_RGB, 180), width=max(2, 2 * scale))
        s_draw.line([(cx, cy), (ax, ay)], fill=(*GOLD_RGB, 235), width=max(1, int(1.5 * scale)))

    core_r = 26 * scale
    g_draw.ellipse(
        [cx - core_r * 1.9, cy - core_r * 1.9, cx + core_r * 1.9, cy + core_r * 1.9],
        fill=(*GOLD_RGB, 145),
    )
    s_draw.ellipse(
        [cx - core_r, cy - core_r, cx + core_r, cy + core_r],
        fill=(12, 12, 22, 240),
        outline=(*GOLD_RGB, 255),
        width=max(2, 2 * scale),
    )
    newton_font = fonts.get("mono", 12)
    s_draw.text((cx, cy), "1033", fill=(*GOLD_RGB, 255), font=newton_font, anchor="mm")

    # 5. Render the 29 Futhorc Node Orbs & Rune Labels (depth-sorted back-to-front)
    rune_font = fonts.get("symbol", 16)
    rune_font_lg = fonts.get("symbol", 21)
    idx_font = fonts.get("mono", 10)

    ordered = sorted(enumerate(nodes_2d), key=lambda item: item[1][2])
    for k, (nx, ny, _) in ordered:
        glyph, latin, prime = GEMATRIA_PRIMUS[k]
        is_anchor = k in (0, 14, 28)
        is_glag = k in GLAGOLITIC_ANCHOR_INDICES

        node_col = GOLD_RGB if is_anchor else (CYAN_RGB if is_glag else MAGENTA_RGB)
        orb_r = (11.5 if is_anchor else 7.2) * scale

        g_draw.ellipse(
            [nx - orb_r * 2.2, ny - orb_r * 2.2, nx + orb_r * 2.2, ny + orb_r * 2.2],
            fill=(*node_col, 165 if is_anchor else 110),
        )
        s_draw.ellipse(
            [nx - orb_r, ny - orb_r, nx + orb_r, ny + orb_r],
            fill=(*VOID_RGB, 245),
            outline=(*node_col, 255),
            width=max(2, 2 * scale),
        )
        s_draw.ellipse(
            [nx - orb_r * 0.42, ny - orb_r * 0.42, nx + orb_r * 0.42, ny + orb_r * 0.42],
            fill=(*node_col, 255),
        )

        if show_all_runes or is_anchor:
            ang = math.atan2(ny - cy, nx - cx)
            offset = (23 if is_anchor else 18) * scale
            lx = nx + math.cos(ang) * offset
            ly = ny + math.sin(ang) * offset
            fnt = rune_font_lg if is_anchor else rune_font
            s_draw.text((lx, ly), glyph, fill=(*node_col, 255), font=fnt, anchor="mm")
            if is_anchor:
                tag = f"{k:02d}:{prime}"
                s_draw.text(
                    (lx, ly + 15 * scale),
                    tag,
                    fill=(*GOLD_RGB, 240),
                    font=idx_font,
                    anchor="mm",
                )

    blurred_glow = glow_layer.filter(ImageFilter.GaussianBlur(radius=9 * scale))
    base_img.alpha_composite(blurred_glow)
    base_img.alpha_composite(sharp_layer)


def draw_dsp_waveform_box(
    draw: ImageDraw.ImageDraw,
    fonts: FontBank,
    box: Tuple[float, float, float, float],
    scale: int,
) -> None:
    """Draw a vector dual-sideband Mahavidya C2/D4 oscilloscope card."""
    x0, y0, x1, y1 = box
    draw.rounded_rectangle(
        [x0, y0, x1, y1],
        radius=8 * scale,
        fill=(8, 10, 18, 220),
        outline=(*CYAN_RGB, 95),
        width=max(1, int(1.5 * scale)),
    )

    pad = 14 * scale
    header_font = fonts.get("mono", 11)
    draw.text(
        (x0 + pad, y0 + pad),
        "MAHAVIDYA DSP // C2 65.41 Hz + D4 293.66 Hz",
        fill=(*CYAN_RGB, 240),
        font=header_font,
    )

    wave_top = y0 + 36 * scale
    wave_bot = y1 - 14 * scale
    wave_mid = 0.5 * (wave_top + wave_bot)
    amp = 0.42 * (wave_bot - wave_top)
    steps = 220

    cyan_pts: List[Tuple[float, float]] = []
    mag_pts: List[Tuple[float, float]] = []
    for i in range(steps + 1):
        u = i / steps
        px = (x0 + pad) + u * ((x1 - x0) - 2 * pad)
        phase = u * 6.0 * math.pi
        y_c = wave_mid + math.sin(phase * 1.5 + 0.8 * math.sin(phase)) * amp
        y_m = wave_mid + math.cos(phase * 2.25) * (amp * 0.72)
        cyan_pts.append((px, y_c))
        mag_pts.append((px, y_m))

    draw.line(mag_pts, fill=(*MAGENTA_RGB, 195), width=max(2, 2 * scale))
    draw.line(cyan_pts, fill=(*CYAN_RGB, 240), width=max(2, 2 * scale))


def draw_badge(
    draw: ImageDraw.ImageDraw,
    fonts: FontBank,
    x: float,
    y: float,
    text: str,
    accent: Tuple[int, int, int],
    scale: int,
) -> float:
    """Draw a neon pill badge and return its right-edge X coordinate."""
    fnt = fonts.get("mono", 12)
    bbox = draw.textbbox((0, 0), text, font=fnt)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    pad_x = 12 * scale
    pad_y = 7 * scale
    w = tw + 2 * pad_x
    h = th + 2 * pad_y

    draw.rounded_rectangle(
        [x, y, x + w, y + h],
        radius=5 * scale,
        fill=(*accent, 26),
        outline=(*accent, 190),
        width=max(1, int(1.5 * scale)),
    )
    draw.text((x + pad_x, y + pad_y - 1 * scale), text, fill=(*accent, 255), font=fnt)
    return x + w


# =============================================================================
# 4. COVER (1280x720) & PREVIEW BANNER (1920x1080) COMPOSITORS
# =============================================================================

def render_gumroad_cover(output_path: Path, scale: int = 2) -> Path:
    """Render 1280x720 Gumroad product cover thumbnail."""
    target_w, target_h = 1280, 720
    w, h = target_w * scale, target_h * scale
    canvas = Image.new("RGBA", (w, h), (*VOID_RGB, 255))

    # Right-offset Modulo 29 Toroidal Lattice
    draw_toroidal_lattice(
        base_img=canvas,
        fonts=FontBank(scale=scale),
        cx=w * 0.70,
        cy=h * 0.50,
        major_r=h * 0.27,
        minor_r=h * 0.11,
        scale=scale,
        show_all_runes=True,
    )

    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    fonts = FontBank(scale=scale)

    # Subtle outer frame border
    margin = 20 * scale
    draw.rounded_rectangle(
        [margin, margin, w - margin, h - margin],
        radius=12 * scale,
        outline=(*CYAN_RGB, 75),
        width=max(1, int(1.5 * scale)),
    )

    left_x = 56 * scale
    draw_badge(draw, fonts, left_x, 54 * scale, "HHWOLFLING // MATHEMATICAL & DSP ENGINE", GOLD_RGB, scale)

    title_font = fonts.get("ui", 50)
    sub_font = fonts.get("mono", 17)
    rune_banner_font = fonts.get("symbol", 22)

    draw.text((left_x, 118 * scale), "GEMATRIA", fill=(*CYAN_RGB, 255), font=title_font)
    draw.text((left_x, 174 * scale), "PRIMUS", fill=(*GOLD_RGB, 255), font=title_font)
    draw.text((left_x, 230 * scale), "LATTICE", fill=(*TEXT_RGB, 255), font=title_font)
    draw.text((left_x, 286 * scale), "RESONANCE", fill=(*MAGENTA_RGB, 255), font=title_font)

    draw.text(
        (left_x, 366 * scale),
        "MODULO 29 FUTHORC  ×  GLAGOLITIC NUMERALS",
        fill=(*TEXT_RGB, 235),
        font=sub_font,
    )
    draw.text(
        (left_x, 394 * scale),
        "MAHAVIDYA C2/D4 DSP  ×  WEBGL1 + PYTHON 3.13",
        fill=(*MUTED_RGB, 235),
        font=sub_font,
    )

    # Sample rune + Glagolitic glyph strip
    draw.text(
        (left_x, 442 * scale),
        "ᚠ ᚢ ᚦ ᚩ ᚱ ᚳ  ·  1033  ·  Ⰰ Ⰸ Ⰺ Ⱄ Ⰾ Ⱁ Ⰲ Ⱁ",
        fill=(*GOLD_RGB, 235),
        font=rune_banner_font,
    )

    # Bottom feature pills
    bx = left_x
    by = 508 * scale
    bx = draw_badge(draw, fonts, bx, by, "4K WEBGL TORUS", CYAN_RGB, scale) + 12 * scale
    draw_badge(draw, fonts, bx, by, "C2 / D4 SYNTH", MAGENTA_RGB, scale)

    by2 = 556 * scale
    bx2 = left_x
    bx2 = draw_badge(draw, fonts, bx2, by2, "OLLAMA & HERMES JSON", GOLD_RGB, scale) + 12 * scale
    draw_badge(draw, fonts, bx2, by2, "ZERO DEPS", CYAN_RGB, scale)

    canvas.alpha_composite(overlay)
    final_img = canvas.convert("RGB").resize((target_w, target_h), Image.Resampling.LANCZOS)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    final_img.save(output_path, format="PNG", optimize=True)
    return output_path


def render_gumroad_preview(output_path: Path, scale: int = 2) -> Path:
    """Render 1920x1080 widescreen Gumroad preview banner."""
    target_w, target_h = 1920, 1080
    w, h = target_w * scale, target_h * scale
    canvas = Image.new("RGBA", (w, h), (*VOID_RGB, 255))
    fonts = FontBank(scale=scale)

    # Left-center expansive 29-node Toroidal Lattice
    draw_toroidal_lattice(
        base_img=canvas,
        fonts=fonts,
        cx=w * 0.34,
        cy=h * 0.52,
        major_r=h * 0.285,
        minor_r=h * 0.115,
        scale=scale,
        show_all_runes=True,
    )

    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    margin = 28 * scale
    draw.rounded_rectangle(
        [margin, margin, w - margin, h - margin],
        radius=14 * scale,
        outline=(*CYAN_RGB, 70),
        width=max(1, int(1.5 * scale)),
    )

    # Right-hand Architectural Telemetry & Spec Card
    card_x0 = w * 0.62
    card_x1 = w - 58 * scale
    card_y0 = 58 * scale
    card_y1 = h - 58 * scale

    draw.rounded_rectangle(
        [card_x0, card_y0, card_x1, card_y1],
        radius=12 * scale,
        fill=(7, 8, 16, 224),
        outline=(*GOLD_RGB, 95),
        width=max(1, int(1.5 * scale)),
    )

    px = card_x0 + 34 * scale
    py = card_y0 + 32 * scale

    draw_badge(draw, fonts, px, py, "HHWOLFLING.GUMROAD.COM // v1.0", GOLD_RGB, scale)

    title_font = fonts.get("ui", 44)
    sec_font = fonts.get("mono", 16)
    body_font = fonts.get("mono", 14)
    sym_font = fonts.get("symbol", 18)

    draw.text((px, py + 56 * scale), "GEMATRIA PRIMUS", fill=(*CYAN_RGB, 255), font=title_font)
    draw.text((px, py + 106 * scale), "LATTICE RESONANCE", fill=(*MAGENTA_RGB, 255), font=title_font)

    draw.line(
        [(px, py + 168 * scale), (card_x1 - 34 * scale, py + 168 * scale)],
        fill=(*CYAN_RGB, 75),
        width=max(1, scale),
    )

    specs: List[Tuple[str, str, Tuple[int, int, int]]] = [
        ("01 // MODULO 29 PRIME RING", "29 Futhorc runes (ᚠ=2 .. ᛠ=109) + 1033 Newton Node", GOLD_RGB),
        ("02 // GLAGOLITIC BRIDGE", "Historical numerals (Ⰰ=1 .. Ⱎ=1000) mod 29 classes", CYAN_RGB),
        ("03 // MAHAVIDYA DSP ENGINE", "4-voice Web Audio: C2 (65.41 Hz) & D4 (293.66 Hz)", MAGENTA_RGB),
        ("04 // AI STATE CAPSULES", "Deterministic SHA-256 JSON for Ollama & Hermes", CYAN_RGB),
        ("05 // STANDALONE TOOLKIT", "Zero-dependency Python 3.13 + 4K WebGL1 Visualizer", GOLD_RGB),
    ]

    cur_y = py + 190 * scale
    for heading, desc, accent in specs:
        draw.text((px, cur_y), heading, fill=(*accent, 255), font=sec_font)
        draw.text((px, cur_y + 24 * scale), desc, fill=(*TEXT_RGB, 225), font=body_font)
        cur_y += 66 * scale

    # Concordance equation & glyph bar
    draw.text(
        (px, cur_y + 6 * scale),
        "r = (Σ_runes + Σ_glag) mod 29   |   ᚠᚢᚦᚩᚱᚳ  ↔  ⰀⰈⰊⰔⰎⰑⰂⰑ",
        fill=(*GOLD_RGB, 240),
        font=sym_font,
    )

    # Embedded dual-sideband oscilloscope at bottom of right card
    draw_dsp_waveform_box(
        draw=draw,
        fonts=fonts,
        box=(px, cur_y + 52 * scale, card_x1 - 34 * scale, card_y1 - 32 * scale),
        scale=scale,
    )

    canvas.alpha_composite(overlay)
    final_img = canvas.convert("RGB").resize((target_w, target_h), Image.Resampling.LANCZOS)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    final_img.save(output_path, format="PNG", optimize=True)
    return output_path


# =============================================================================
# 5. CLI ENTRYPOINT
# =============================================================================

def main() -> int:
    parser = argparse.ArgumentParser(
        description="Render Gumroad 1280x720 cover and 1920x1080 preview banner."
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=Path("assets"),
        help="Output directory for rendered PNGs (default: assets/).",
    )
    parser.add_argument(
        "--supersample",
        type=int,
        default=2,
        choices=[1, 2, 3],
        help="Supersampling factor for anti-aliasing (default: 2).",
    )
    args = parser.parse_args()

    cover_path = render_gumroad_cover(args.out_dir / "gumroad_cover_1280x720.png", scale=args.supersample)
    preview_path = render_gumroad_preview(args.out_dir / "gumroad_preview_1920x1080.png", scale=args.supersample)

    print(f"[render_gumroad_banners] Cover   (1280x720)  -> {cover_path}")
    print(f"[render_gumroad_banners] Preview (1920x1080) -> {preview_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
