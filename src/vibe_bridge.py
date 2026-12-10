"""
vibe_bridge.py — Deterministic JSON state capsule & 29-node concordance bridge.
Repository target: HhWolfling/Gematria-Primus-Lattice-Resonance/src/vibe_bridge.py

Bridges:
  1. Gematria Primus Modulo 29 Futhorc runic prime lattice & 1033 Newton Node
  2. Historical Glagolitic (Glagolitsa) alphabetic numerals & mod-29 equivalence classes
  3. Mahavidya acoustic DSP profiles anchored to C2 (65.41 Hz) and D4 (293.66 Hz)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import urllib.error
import urllib.request
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# =============================================================================
# 1. CANONICAL LATTICE TABLES
# =============================================================================

NEWTON_NODE_PRIME: int = 1033
C2_GROUND_HZ: float = 65.41
D4_KINETIC_HZ: float = 293.66
MATRIKA_MODULUS: int = 50

# 29 Anglo-Saxon Futhorc runes mapped to the first 29 primes (index 0..28)
GEMATRIA_PRIMUS: Tuple[Tuple[str, str, int], ...] = (
    ("ᚠ", "F", 2),
    ("ᚢ", "U", 3),
    ("ᚦ", "TH", 5),
    ("ᚩ", "O", 7),
    ("ᚱ", "R", 11),
    ("ᚳ", "C", 13),
    ("ᚷ", "G", 17),
    ("ᚹ", "W", 19),
    ("ᚻ", "H", 23),
    ("ᚾ", "N", 29),
    ("ᛁ", "I", 31),
    ("ᛄ", "J", 37),
    ("ᛇ", "EO", 41),
    ("ᛈ", "P", 43),
    ("ᛉ", "X", 47),
    ("ᛋ", "S", 53),
    ("ᛏ", "T", 59),
    ("ᛒ", "B", 61),
    ("ᛖ", "E", 67),
    ("ᛗ", "M", 71),
    ("ᛚ", "L", 73),
    ("ᛝ", "ING", 79),
    ("ᛟ", "OE", 83),
    ("ᛞ", "D", 89),
    ("ᚪ", "A", 97),
    ("ᚫ", "AE", 101),
    ("ᚣ", "Y", 103),
    ("ᛡ", "IA", 107),
    ("ᛠ", "EA", 109),
)

RUNE_BY_GLYPH: Dict[str, Tuple[int, str, int]] = {
    glyph: (idx, latin, prime)
    for idx, (glyph, latin, prime) in enumerate(GEMATRIA_PRIMUS)
}

# Greedy Latin digraph/monograph mapping for plain-text seeds
LATIN_TO_RUNE_TOKENS: Tuple[Tuple[str, str], ...] = (
    ("ING", "ᛝ"),
    ("TH", "ᚦ"),
    ("EO", "ᛇ"),
    ("OE", "ᛟ"),
    ("AE", "ᚫ"),
    ("IA", "ᛡ"),
    ("IO", "ᛡ"),
    ("EA", "ᛠ"),
    ("F", "ᚠ"),
    ("U", "ᚢ"),
    ("V", "ᚢ"),
    ("O", "ᚩ"),
    ("R", "ᚱ"),
    ("C", "ᚳ"),
    ("K", "ᚳ"),
    ("G", "ᚷ"),
    ("W", "ᚹ"),
    ("H", "ᚻ"),
    ("N", "ᚾ"),
    ("I", "ᛁ"),
    ("J", "ᛄ"),
    ("P", "ᛈ"),
    ("X", "ᛉ"),
    ("S", "ᛋ"),
    ("Z", "ᛋ"),
    ("T", "ᛏ"),
    ("B", "ᛒ"),
    ("E", "ᛖ"),
    ("M", "ᛗ"),
    ("L", "ᛚ"),
    ("D", "ᛞ"),
    ("A", "ᚪ"),
    ("Y", "ᚣ"),
)

# Historical Glagolitic (Glagolitsa) alphabetic numerals (uppercase Unicode block U+2C00..U+2C2E)
GLAGOLITIC_NUMERALS: Dict[str, Tuple[str, int]] = {
    "Ⰰ": ("Az", 1),
    "Ⰱ": ("Buky", 2),
    "Ⰲ": ("Vede", 3),
    "Ⰳ": ("Glagoli", 4),
    "Ⰴ": ("Dobro", 5),
    "Ⰵ": ("Jest", 6),
    "Ⰶ": ("Zhivete", 7),
    "Ⰷ": ("Dzelo", 8),
    "Ⰸ": ("Zemlja", 9),
    "Ⰹ": ("Izhe", 10),
    "Ⰺ": ("Initial_Izhe", 10),
    "Ⰻ": ("I", 20),
    "Ⰼ": ("Djerv", 30),
    "Ⰽ": ("Kako", 40),
    "Ⰾ": ("Ljudije", 50),
    "Ⰿ": ("Myslite", 60),
    "Ⱀ": ("Nash", 70),
    "Ⱁ": ("On", 80),
    "Ⱂ": ("Pokoj", 90),
    "Ⱃ": ("Rci", 100),
    "Ⱄ": ("Slovo", 200),
    "Ⱅ": ("Tvrdo", 300),
    "Ⱆ": ("Uk", 400),
    "Ⱇ": ("Frt", 500),
    "Ⱈ": ("Xer", 600),
    "Ⱉ": ("Ot", 700),
    "Ⱋ": ("Shta", 800),
    "Ⱌ": ("Ci", 800),
    "Ⱍ": ("Chrv", 900),
    "Ⱎ": ("Sha", 1000),
}

_GLAG_UNITS: Dict[int, str] = {
    1: "Ⰰ",
    2: "Ⰱ",
    3: "Ⰲ",
    4: "Ⰳ",
    5: "Ⰴ",
    6: "Ⰵ",
    7: "Ⰶ",
    8: "Ⰷ",
    9: "Ⰸ",
}


# =============================================================================
# 2. DATA STRUCTURES
# =============================================================================

@dataclass(frozen=True)
class RuneToken:
    glyph: str
    latin: str
    mod29_index: int
    prime: int


@dataclass(frozen=True)
class GlagoliticToken:
    glyph: str
    name: str
    value: int
    mod29_index: int


@dataclass(frozen=True)
class MahavidyaDSPProfile:
    c2_ground_hz: float
    d4_kinetic_hz: float
    sideband_lower_hz: float
    sideband_upper_hz: float
    beat_delta_hz: float
    phase_angle_rad: float
    commutator_torque: float
    matrika_index_mod50: int


@dataclass(frozen=True)
class ConcordanceNode:
    mod29_index: int
    futhorc_rune: str
    futhorc_latin: str
    futhorc_prime: int
    canonical_glagolitic_numeral: str
    glagolitic_mod29_equivalents: List[Dict[str, Any]]
    dsp_lower_hz: float
    dsp_upper_hz: float
    commutator_torque: float
    matrika_index_mod50: int


# =============================================================================
# 3. ENCODERS & LATTICE COMPUTATION
# =============================================================================

def normalize_to_runes(seed_text: str) -> List[RuneToken]:
    """Convert Unicode Futhorc runes and/or Latin text into Gematria Primus RuneTokens."""
    tokens: List[RuneToken] = []
    upper = seed_text.upper()
    pos = 0
    length = len(upper)

    while pos < length:
        ch = upper[pos]
        if ch in RUNE_BY_GLYPH:
            idx, latin, prime = RUNE_BY_GLYPH[ch]
            tokens.append(RuneToken(glyph=ch, latin=latin, mod29_index=idx, prime=prime))
            pos += 1
            continue

        if ch == "Q":
            # Classical Futhorc renders Q as C + W (ᚳᚹ)
            for rune_ch in ("ᚳ", "ᚹ"):
                idx, latin, prime = RUNE_BY_GLYPH[rune_ch]
                tokens.append(RuneToken(glyph=rune_ch, latin=latin, mod29_index=idx, prime=prime))
            pos += 1
            continue

        matched = False
        for latin_seq, rune_ch in LATIN_TO_RUNE_TOKENS:
            if upper.startswith(latin_seq, pos):
                idx, latin, prime = RUNE_BY_GLYPH[rune_ch]
                tokens.append(RuneToken(glyph=rune_ch, latin=latin, mod29_index=idx, prime=prime))
                pos += len(latin_seq)
                matched = True
                break

        if not matched:
            pos += 1

    return tokens


def parse_glagolitic_numerals(glagolitic_text: str) -> List[GlagoliticToken]:
    """Extract historical Glagolitic numeric glyphs (handles upper and lowercase)."""
    tokens: List[GlagoliticToken] = []
    for ch in glagolitic_text.upper():
        if ch in GLAGOLITIC_NUMERALS:
            name, val = GLAGOLITIC_NUMERALS[ch]
            tokens.append(
                GlagoliticToken(
                    glyph=ch,
                    name=name,
                    value=val,
                    mod29_index=val % 29,
                )
            )
    return tokens


def compute_mahavidya_dsp(
    unified_mod29_index: int,
    resonant_prime: int,
    total_lattice_mass: int,
) -> MahavidyaDSPProfile:
    """Derive deterministic C2/D4 harmonic sidebands and commutator torque."""
    u = unified_mod29_index / 29.0
    rho = resonant_prime / 109.0

    sideband_low = round(C2_GROUND_HZ * (1.0 + u), 3)
    sideband_high = round(D4_KINETIC_HZ * (1.0 + (unified_mod29_index - 14) / 145.0), 3)
    beat_delta = round(abs(sideband_high - sideband_low), 3)

    phase_rad = round((2.0 * math.pi * unified_mod29_index) / 29.0, 6)
    torque = round(math.sin(phase_rad) * rho, 6)
    matrika_idx = total_lattice_mass % MATRIKA_MODULUS

    return MahavidyaDSPProfile(
        c2_ground_hz=C2_GROUND_HZ,
        d4_kinetic_hz=D4_KINETIC_HZ,
        sideband_lower_hz=sideband_low,
        sideband_upper_hz=sideband_high,
        beat_delta_hz=beat_delta,
        phase_angle_rad=phase_rad,
        commutator_torque=torque,
        matrika_index_mod50=matrika_idx,
    )


# =============================================================================
# 4. 29-NODE FUTHORC + GLAGOLITIC CONCORDANCE BUILDER & EXPORTER
# =============================================================================

def _canonical_glagolitic_spelling(value: int) -> str:
    """Format an integer 0..28 in classical Glagolitic additive notation."""
    if value == 0:
        return "— (mod 29 zero)"
    if 1 <= value <= 9:
        return f"{_GLAG_UNITS[value]} ({value})"
    if value == 10:
        return "Ⰹ (10)"
    if 11 <= value <= 19:
        unit = value - 10
        # Classical Slavonic teens place unit before ten (e.g., ⰄⰉ = 5 + 10 = 15)
        return f"{_GLAG_UNITS[unit]}Ⰹ ({unit}+10)"
    if value == 20:
        return "Ⰻ (20)"
    if 21 <= value <= 28:
        unit = value - 20
        return f"Ⰻ{_GLAG_UNITS[unit]} (20+{unit})"
    raise ValueError(f"Expected residue in 0..28, got {value}")


def build_concordance_table() -> List[ConcordanceNode]:
    """Construct the complete 29-node Futhorc + Glagolitic + Mahavidya DSP table."""
    glag_by_mod29: Dict[int, List[Dict[str, Any]]] = {idx: [] for idx in range(29)}
    for glyph, (name, val) in GLAGOLITIC_NUMERALS.items():
        glag_by_mod29[val % 29].append(
            {
                "glyph": glyph,
                "name": name,
                "value": val,
            }
        )

    nodes: List[ConcordanceNode] = []
    for idx, (rune_glyph, latin, prime) in enumerate(GEMATRIA_PRIMUS):
        equivalents = sorted(glag_by_mod29[idx], key=lambda item: (item["value"], item["name"]))
        total_mass = prime + sum(item["value"] for item in equivalents)
        dsp = compute_mahavidya_dsp(
            unified_mod29_index=idx,
            resonant_prime=prime,
            total_lattice_mass=total_mass,
        )
        nodes.append(
            ConcordanceNode(
                mod29_index=idx,
                futhorc_rune=rune_glyph,
                futhorc_latin=latin,
                futhorc_prime=prime,
                canonical_glagolitic_numeral=_canonical_glagolitic_spelling(idx),
                glagolitic_mod29_equivalents=equivalents,
                dsp_lower_hz=dsp.sideband_lower_hz,
                dsp_upper_hz=dsp.sideband_upper_hz,
                commutator_torque=dsp.commutator_torque,
                matrika_index_mod50=dsp.matrika_index_mod50,
            )
        )
    return nodes


def render_concordance_markdown(nodes: List[ConcordanceNode]) -> str:
    """Render the 29-node concordance table as clean GitHub-flavored Markdown."""
    lines: List[str] = [
        "# 29-Node Futhorc + Glagolitic + Mahavidya DSP Concordance",
        "",
        f"- **Modulus:** `29` (Gematria Primus Prime Ring)",
        f"- **Newton Node Prime:** `{NEWTON_NODE_PRIME}`",
        f"- **Acoustic Anchors:** `C2 = {C2_GROUND_HZ} Hz` (Ground) | `D4 = {D4_KINETIC_HZ} Hz` (Kinetic Carrier)",
        "",
        "| Mod 29 | Rune | Latin | Prime | Canonical Glagolitic (`0..28`) | Single-Glyph Glagolitic (`v ≡ r mod 29`) | Low Band (Hz) | High Band (Hz) | Torque `Φ` | Matrika-50 |",
        "| :---: | :---: | :---: | :---: | :--- | :--- | :---: | :---: | :---: | :---: |",
    ]

    for node in nodes:
        if node.glagolitic_mod29_equivalents:
            eq_str = ", ".join(
                f"{item['glyph']} {item['name']} (`{item['value']}`)"
                for item in node.glagolitic_mod29_equivalents
            )
        else:
            eq_str = "*composite only*"

        lines.append(
            f"| `{node.mod29_index:02d}` | {node.futhorc_rune} | **{node.futhorc_latin}** | "
            f"`{node.futhorc_prime}` | {node.canonical_glagolitic_numeral} | {eq_str} | "
            f"`{node.dsp_lower_hz:.3f}` | `{node.dsp_upper_hz:.3f}` | "
            f"`{node.commutator_torque:+.6f}` | `{node.matrika_index_mod50:02d}` |"
        )

    lines.append("")
    return "\n".join(lines)


def export_concordance_table(
    output_dir: Path,
    base_name: str = "futhorc_glagolitic_concordance",
) -> Tuple[Path, Path, str]:
    """Write both Markdown and JSON files for the 29-node concordance table."""
    output_dir.mkdir(parents=True, exist_ok=True)
    nodes = build_concordance_table()
    node_dicts = [asdict(n) for n in nodes]

    payload: Dict[str, Any] = {
        "schema_version": "1.0.0",
        "repository": "HhWolfling/Gematria-Primus-Lattice-Resonance",
        "modulus": 29,
        "newton_node_prime": NEWTON_NODE_PRIME,
        "c2_ground_hz": C2_GROUND_HZ,
        "d4_kinetic_hz": D4_KINETIC_HZ,
        "node_count": len(node_dicts),
        "nodes": node_dicts,
    }
    canonical_bytes = json.dumps(payload, sort_keys=True, ensure_ascii=False).encode("utf-8")
    concordance_sha256 = hashlib.sha256(canonical_bytes).hexdigest()
    payload["concordance_sha256"] = concordance_sha256

    md_path = output_dir / f"{base_name}.md"
    json_path = output_dir / f"{base_name}.json"

    md_content = render_concordance_markdown(nodes) + (
        f"**Concordance SHA-256:** `{concordance_sha256}`\n"
    )
    md_path.write_text(md_content, encoding="utf-8")
    json_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

    return md_path, json_path, concordance_sha256


# =============================================================================
# 5. STATE CAPSULE SERIALIZER & OLLAMA / HERMES HANDSHAKE
# =============================================================================

def build_state_capsule(
    seed_text: str,
    glagolitic_text: str = "",
    ollama_model: str = "llama3.2",
    intent_tag: str = "lattice_resonance_sync",
) -> Dict[str, Any]:
    """Build a deterministic JSON state capsule for Ollama and Hermes agents."""
    rune_tokens = normalize_to_runes(seed_text)
    glag_tokens = parse_glagolitic_numerals(glagolitic_text)

    rune_prime_sum = sum(t.prime for t in rune_tokens)
    glag_numeric_sum = sum(t.value for t in glag_tokens)
    total_mass = rune_prime_sum + glag_numeric_sum

    rune_mod29 = rune_prime_sum % 29
    glag_mod29 = glag_numeric_sum % 29
    unified_mod29 = total_mass % 29

    res_glyph, res_latin, res_prime = GEMATRIA_PRIMUS[unified_mod29]
    dsp_profile = compute_mahavidya_dsp(unified_mod29, res_prime, total_mass)

    core_state: Dict[str, Any] = {
        "schema_version": "1.0.0",
        "repository": "HhWolfling/Gematria-Primus-Lattice-Resonance",
        "intent_tag": intent_tag,
        "gematria_primus": {
            "source_text": seed_text,
            "rune_stream": "".join(t.glyph for t in rune_tokens),
            "token_count": len(rune_tokens),
            "prime_sum": rune_prime_sum,
            "mod_29_index": rune_mod29,
            "newton_node_1033_residue": rune_prime_sum % NEWTON_NODE_PRIME,
            "tokens": [asdict(t) for t in rune_tokens],
        },
        "glagolitic_numerals": {
            "source_text": glagolitic_text,
            "token_count": len(glag_tokens),
            "numeric_sum": glag_numeric_sum,
            "mod_29_index": glag_mod29,
            "tokens": [asdict(t) for t in glag_tokens],
        },
        "unified_bridge": {
            "total_lattice_mass": total_mass,
            "unified_mod_29_index": unified_mod29,
            "resonant_rune": res_glyph,
            "resonant_latin": res_latin,
            "resonant_prime": res_prime,
        },
        "mahavidya_dsp": asdict(dsp_profile),
    }

    canonical_bytes = json.dumps(core_state, sort_keys=True, ensure_ascii=False).encode("utf-8")
    capsule_sha256 = hashlib.sha256(canonical_bytes).hexdigest()

    system_context = (
        f"[VIBE_BRIDGE_CAPSULE sha256={capsule_sha256[:16]}] "
        f"Unified Mod29={unified_mod29} -> Rune {res_glyph} ({res_latin}, prime={res_prime}) | "
        f"RuneSum={rune_prime_sum}, GlagSum={glag_numeric_sum} | "
        f"DSP Anchors: C2={dsp_profile.c2_ground_hz}Hz, D4={dsp_profile.d4_kinetic_hz}Hz, "
        f"Sidebands=({dsp_profile.sideband_lower_hz}Hz, {dsp_profile.sideband_upper_hz}Hz), "
        f"Torque={dsp_profile.commutator_torque}, Matrika50={dsp_profile.matrika_index_mod50}."
    )

    core_state["capsule_sha256"] = capsule_sha256
    core_state["ollama_payload"] = {
        "model": ollama_model,
        "stream": False,
        "format": "json",
        "system": system_context,
        "prompt": (
            "Ingest the VIBE_BRIDGE_CAPSULE state above and return a concise JSON object "
            "with keys: 'acknowledged_sha256', 'dominant_prime', 'acoustic_ratio', and 'next_action'."
        ),
    }
    core_state["hermes_envelope"] = {
        "protocol": "hermes-state-capsule-v1",
        "target_agent": "hermes",
        "capsule_sha256": capsule_sha256,
        "state_vector": [
            unified_mod29,
            res_prime,
            rune_prime_sum,
            glag_numeric_sum,
            dsp_profile.sideband_lower_hz,
            dsp_profile.sideband_upper_hz,
            dsp_profile.commutator_torque,
            dsp_profile.matrika_index_mod50,
        ],
        "summary_directive": system_context,
    }

    return core_state


def save_capsule(capsule: Dict[str, Any], output_path: Path) -> Path:
    """Write formatted UTF-8 JSON capsule to disk."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(capsule, indent=2, ensure_ascii=False), encoding="utf-8")
    return output_path


def dispatch_to_ollama(
    capsule: Dict[str, Any],
    endpoint: str = "http://localhost:11434/api/generate",
    timeout: float = 15.0,
) -> Dict[str, Any]:
    """Send the serialized capsule payload to a local Ollama endpoint with offline fallback."""
    payload_bytes = json.dumps(capsule["ollama_payload"]).encode("utf-8")
    req = urllib.request.Request(
        endpoint,
        data=payload_bytes,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8")
            return {"status": "ok", "endpoint": endpoint, "response": json.loads(raw)}
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        return {
            "status": "offline_fallback",
            "endpoint": endpoint,
            "reason": str(exc),
            "capsule_sha256": capsule["capsule_sha256"],
        }


# =============================================================================
# 6. CLI ENTRYPOINT & VERIFICATION
# =============================================================================

def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Serialize Gematria Primus, Glagolitic numerals, and Mahavidya DSP anchors."
    )
    parser.add_argument(
        "--text",
        default="DIVINITY WITHIN EMERGENCE",
        help="Latin or Unicode Futhorc rune seed string.",
    )
    parser.add_argument(
        "--glagolitic",
        default="ⰀⰈⰊⰔⰎⰑⰂⰑ",
        help="Optional Glagolitic glyph string for alphabetic numeral summation.",
    )
    parser.add_argument(
        "--model",
        default="llama3.2",
        help="Local Ollama model tag (default: llama3.2).",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=Path("capsules/vibe_capsule.json"),
        help="Output JSON file path (default: capsules/vibe_capsule.json).",
    )
    parser.add_argument(
        "--ollama",
        action="store_true",
        help="POST generated capsule to http://localhost:11434/api/generate.",
    )
    parser.add_argument(
        "--export-concordance",
        action="store_true",
        help="Export the full 29-node Futhorc + Glagolitic concordance as Markdown and JSON.",
    )
    parser.add_argument(
        "--concordance-dir",
        type=Path,
        default=Path("concordance"),
        help="Target directory for concordance exports (default: concordance/).",
    )
    args = parser.parse_args(argv)

    if args.export_concordance:
        md_path, json_path, conc_sha = export_concordance_table(args.concordance_dir)
        print("[vibe_bridge] 29-Node Futhorc + Glagolitic Concordance Exported:")
        print(f"  Markdown : {md_path}")
        print(f"  JSON     : {json_path}")
        print(f"  SHA-256  : {conc_sha}")
        return 0

    capsule = build_state_capsule(
        seed_text=args.text,
        glagolitic_text=args.glagolitic,
        ollama_model=args.model,
    )
    saved = save_capsule(capsule, args.out)

    bridge = capsule["unified_bridge"]
    dsp = capsule["mahavidya_dsp"]
    print(f"[vibe_bridge] Capsule written -> {saved}")
    print(f"  SHA-256      : {capsule['capsule_sha256']}")
    print(f"  Rune Stream  : {capsule['gematria_primus']['rune_stream']} (sum={capsule['gematria_primus']['prime_sum']})")
    print(f"  Glagolitic   : sum={capsule['glagolitic_numerals']['numeric_sum']} (mod29={capsule['glagolitic_numerals']['mod_29_index']})")
    print(f"  Unified Mod29: {bridge['unified_mod_29_index']} -> {bridge['resonant_rune']} ({bridge['resonant_latin']}, prime={bridge['resonant_prime']})")
    print(f"  Mahavidya DSP: C2={dsp['c2_ground_hz']} Hz | D4={dsp['d4_kinetic_hz']} Hz | Sidebands=({dsp['sideband_lower_hz']} Hz, {dsp['sideband_upper_hz']} Hz)")

    if args.ollama:
        result = dispatch_to_ollama(capsule)
        print(f"  Ollama Dispatch: {result['status']}")
        if result["status"] == "ok":
            print(f"  Ollama Reply   : {result['response'].get('response', '')}")
        else:
            print(f"  Fallback Note  : {result['reason']}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
