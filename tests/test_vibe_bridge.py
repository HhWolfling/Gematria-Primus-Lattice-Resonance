"""
test_vibe_bridge.py — PyTest verification suite for vibe_bridge.py.
Repository target: HhWolfling/Gematria-Primus-Lattice-Resonance/tests/test_vibe_bridge.py
"""

from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

import pytest

# Ensure src/ is importable when running pytest from repository root
REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from vibe_bridge import (  # noqa: E402
    C2_GROUND_HZ,
    D4_KINETIC_HZ,
    GEMATRIA_PRIMUS,
    GLAGOLITIC_NUMERALS,
    MATRIKA_MODULUS,
    NEWTON_NODE_PRIME,
    RUNE_BY_GLYPH,
    ConcordanceNode,
    MahavidyaDSPProfile,
    build_concordance_table,
    build_state_capsule,
    compute_mahavidya_dsp,
    dispatch_to_ollama,
    export_concordance_table,
    main,
    normalize_to_runes,
    parse_glagolitic_numerals,
    render_concordance_markdown,
    save_capsule,
)


def _is_prime(n: int) -> bool:
    if n < 2:
        return False
    return all(n % d != 0 for d in range(2, math.isqrt(n) + 1))


def test_gematria_primus_table_integrity() -> None:
    """Verify the 29-rune Futhorc table maps strictly increasing primes 2..109."""
    assert len(GEMATRIA_PRIMUS) == 29
    assert len(RUNE_BY_GLYPH) == 29
    assert NEWTON_NODE_PRIME == 1033

    primes = [prime for _, _, prime in GEMATRIA_PRIMUS]
    assert primes[0] == 2
    assert primes[-1] == 109
    assert primes == sorted(primes)
    assert len(set(primes)) == 29
    assert all(_is_prime(p) for p in primes)

    for expected_idx, (glyph, latin, prime) in enumerate(GEMATRIA_PRIMUS):
        assert RUNE_BY_GLYPH[glyph] == (expected_idx, latin, prime)


@pytest.mark.parametrize(
    "seed_text,expected_glyphs,expected_latins,expected_primes",
    [
        ("KING", ["ᚳ", "ᛝ"], ["C", "ING"], [13, 79]),
        ("THEO", ["ᚦ", "ᛇ"], ["TH", "EO"], [5, 41]),
        ("AEON", ["ᚫ", "ᚩ", "ᚾ"], ["AE", "O", "N"], [101, 7, 29]),
        ("EARTH", ["ᛠ", "ᚱ", "ᚦ"], ["EA", "R", "TH"], [109, 11, 5]),
        ("FOE", ["ᚠ", "ᛟ"], ["F", "OE"], [2, 83]),
        ("IAIO", ["ᛡ", "ᛡ"], ["IA", "IA"], [107, 107]),
        ("QU", ["ᚳ", "ᚹ", "ᚢ"], ["C", "W", "U"], [13, 19, 3]),
        ("ᚠᚢᚦᚩᚱᚳ", ["ᚠ", "ᚢ", "ᚦ", "ᚩ", "ᚱ", "ᚳ"], ["F", "U", "TH", "O", "R", "C"], [2, 3, 5, 7, 11, 13]),
    ],
)
def test_futhorc_digraph_and_monograph_tokenization(
    seed_text: str,
    expected_glyphs: list[str],
    expected_latins: list[str],
    expected_primes: list[int],
) -> None:
    """Verify greedy digraph tokenization (ING, TH, EO, OE, AE, IA, EA) and Q->CW expansion."""
    tokens = normalize_to_runes(seed_text)

    assert [t.glyph for t in tokens] == expected_glyphs
    assert [t.latin for t in tokens] == expected_latins
    assert [t.prime for t in tokens] == expected_primes
    for token in tokens:
        assert 0 <= token.mod29_index < 29


def test_glagolitic_numeral_parsing_and_sums() -> None:
    """Verify historical Glagolitic alphabetic numerals parse accurately across case."""
    # Az(1) + Zemlja(9) + Initial_Izhe(10) + Slovo(200) + Ljudije(50) + On(80) + Vede(3) + On(80) = 433
    tokens = parse_glagolitic_numerals("ⰀⰈⰊⰔⰎⰑⰂⰑ")
    assert len(tokens) == 8
    assert sum(t.value for t in tokens) == 433
    assert [t.name for t in tokens[:3]] == ["Az", "Zemlja", "Initial_Izhe"]

    # Glagoli(4) + Ljudije(50) + Az(1) + Glagoli(4) + On(80) + Ljudije(50) + Izhe(10) = 199
    glagoli_tokens = parse_glagolitic_numerals("ⰃⰎⰀⰃⰑⰎⰉ")
    assert sum(t.value for t in glagoli_tokens) == 199

    # Lowercase Glagolitic glyphs normalize to uppercase numeral values
    upper_tokens = parse_glagolitic_numerals("ⰀⰁⰂⰞ")
    lower_tokens = parse_glagolitic_numerals("ⰰⰱⰲⱎ")
    assert [t.value for t in upper_tokens] == [1, 2, 3, 1000]
    assert [t.value for t in lower_tokens] == [1, 2, 3, 1000]
    assert all(t.mod29_index == t.value % 29 for t in upper_tokens)


@pytest.mark.parametrize(
    "seed_text,glag_text",
    [
        ("DIVINITY WITHIN EMERGENCE", "ⰀⰈⰊⰔⰎⰑⰂⰑ"),
        ("ᚠᚢᚦᚩᚱᚳ", "ⰃⰎⰀⰃⰑⰎⰉ"),
        ("LIBER PRIMUS", "ⰞⰕⰓⰋⰀ"),
        ("URIZEN NEWTON", ""),
        ("", "ⰀⰁⰂⰃⰄ"),
    ],
)
def test_modulo_29_congruence_and_newton_node(seed_text: str, glag_text: str) -> None:
    """Verify additive Modulo 29 congruence across Futhorc and Glagolitic sums."""
    capsule = build_state_capsule(seed_text=seed_text, glagolitic_text=glag_text)

    gp = capsule["gematria_primus"]
    gl = capsule["glagolitic_numerals"]
    bridge = capsule["unified_bridge"]

    assert gp["mod_29_index"] == gp["prime_sum"] % 29
    assert gl["mod_29_index"] == gl["numeric_sum"] % 29
    assert bridge["total_lattice_mass"] == gp["prime_sum"] + gl["numeric_sum"]

    # Modular addition law: (a mod 29 + b mod 29) mod 29 == (a + b) mod 29
    assert bridge["unified_mod_29_index"] == (gp["mod_29_index"] + gl["mod_29_index"]) % 29
    assert bridge["unified_mod_29_index"] == bridge["total_lattice_mass"] % 29

    # Resonant rune matches the unified Modulo 29 index in GEMATRIA_PRIMUS
    expected_glyph, expected_latin, expected_prime = GEMATRIA_PRIMUS[bridge["unified_mod_29_index"]]
    assert bridge["resonant_rune"] == expected_glyph
    assert bridge["resonant_latin"] == expected_latin
    assert bridge["resonant_prime"] == expected_prime

    # 1033 Newton Node residue check
    assert gp["newton_node_1033_residue"] == gp["prime_sum"] % NEWTON_NODE_PRIME


def test_mahavidya_dsp_anchors_and_bounds() -> None:
    """Verify C2 (65.41 Hz) and D4 (293.66 Hz) harmonic anchors and commutator bounds."""
    assert C2_GROUND_HZ == pytest.approx(65.41, abs=1e-6)
    assert D4_KINETIC_HZ == pytest.approx(293.66, abs=1e-6)

    # Index 0 -> zero phase offset from C2 ground
    dsp_zero = compute_mahavidya_dsp(unified_mod29_index=0, resonant_prime=2, total_lattice_mass=0)
    assert isinstance(dsp_zero, MahavidyaDSPProfile)
    assert dsp_zero.c2_ground_hz == 65.41
    assert dsp_zero.d4_kinetic_hz == 293.66
    assert dsp_zero.sideband_lower_hz == 65.41
    assert dsp_zero.phase_angle_rad == 0.0
    assert dsp_zero.commutator_torque == 0.0
    assert dsp_zero.matrika_index_mod50 == 0

    # Index 14 -> exact D4 kinetic carrier alignment
    dsp_center = compute_mahavidya_dsp(unified_mod29_index=14, resonant_prime=47, total_lattice_mass=114)
    assert dsp_center.sideband_upper_hz == 293.66
    assert dsp_center.matrika_index_mod50 == 114 % MATRIKA_MODULUS

    # Sweep all 29 lattice positions
    for idx, (_, _, prime) in enumerate(GEMATRIA_PRIMUS):
        profile = compute_mahavidya_dsp(
            unified_mod29_index=idx,
            resonant_prime=prime,
            total_lattice_mass=prime * 7,
        )
        assert 65.41 <= profile.sideband_lower_hz < 130.82
        assert 260.0 < profile.sideband_upper_hz < 330.0
        assert profile.beat_delta_hz == pytest.approx(
            abs(profile.sideband_upper_hz - profile.sideband_lower_hz),
            abs=1e-3,
        )
        assert -1.0 <= profile.commutator_torque <= 1.0
        assert 0 <= profile.matrika_index_mod50 < MATRIKA_MODULUS


def test_capsule_determinism_and_agent_payloads(tmp_path: Path) -> None:
    """Verify deterministic SHA-256 hashing, UTF-8 JSON persistence, and agent envelopes."""
    cap_a = build_state_capsule(seed_text="DIVINITY WITHIN", glagolitic_text="ⰀⰈⰊ", ollama_model="llama3.2")
    cap_b = build_state_capsule(seed_text="DIVINITY WITHIN", glagolitic_text="ⰀⰈⰊ", ollama_model="llama3.2")

    assert cap_a == cap_b
    assert len(cap_a["capsule_sha256"]) == 64

    # Check Ollama payload contract
    ollama = cap_a["ollama_payload"]
    assert ollama["model"] == "llama3.2"
    assert ollama["format"] == "json"
    assert ollama["stream"] is False
    assert cap_a["capsule_sha256"][:16] in ollama["system"]

    # Check Hermes envelope contract
    hermes = cap_a["hermes_envelope"]
    assert hermes["protocol"] == "hermes-state-capsule-v1"
    assert hermes["capsule_sha256"] == cap_a["capsule_sha256"]
    assert len(hermes["state_vector"]) == 8

    # Check UTF-8 disk round-trip preserves Unicode runes and Glagolitsa
    out_file = save_capsule(cap_a, tmp_path / "nested" / "test_capsule.json")
    assert out_file.exists()
    reloaded = json.loads(out_file.read_text(encoding="utf-8"))
    assert reloaded == cap_a


def test_dispatch_to_ollama_offline_fallback() -> None:
    """Verify unreachable local Ollama endpoint returns structured offline_fallback."""
    capsule = build_state_capsule(seed_text="TEST")
    result = dispatch_to_ollama(
        capsule,
        endpoint="http://127.0.0.1:9/api/generate",
        timeout=0.2,
    )

    assert result["status"] == "offline_fallback"
    assert result["capsule_sha256"] == capsule["capsule_sha256"]
    assert "reason" in result


# =============================================================================
# 29-NODE CONCORDANCE & GLAGOLITIC MOD-29 EQUIVALENCE CLASS TESTS
# =============================================================================

def test_concordance_table_29_nodes_structure() -> None:
    """Verify build_concordance_table returns all 29 Futhorc nodes with valid DSP fields."""
    nodes = build_concordance_table()

    assert len(nodes) == 29
    for idx, node in enumerate(nodes):
        assert isinstance(node, ConcordanceNode)
        expected_rune, expected_latin, expected_prime = GEMATRIA_PRIMUS[idx]
        assert node.mod29_index == idx
        assert node.futhorc_rune == expected_rune
        assert node.futhorc_latin == expected_latin
        assert node.futhorc_prime == expected_prime
        assert 65.41 <= node.dsp_lower_hz < 130.82
        assert 260.0 < node.dsp_upper_hz < 330.0
        assert -1.0 <= node.commutator_torque <= 1.0
        assert 0 <= node.matrika_index_mod50 < MATRIKA_MODULUS


def test_glagolitic_mod29_equivalence_classes() -> None:
    """Verify every Glagolitic numeral maps into its exact Modulo 29 equivalence class."""
    nodes = build_concordance_table()

    # Total single-glyph entries across all 29 classes equals len(GLAGOLITIC_NUMERALS)
    total_entries = sum(len(n.glagolitic_mod29_equivalents) for n in nodes)
    assert total_entries == len(GLAGOLITIC_NUMERALS)

    # Every entry inside node r satisfies value % 29 == r and is sorted by (value, name)
    for node in nodes:
        eqs = node.glagolitic_mod29_equivalents
        assert eqs == sorted(eqs, key=lambda item: (item["value"], item["name"]))
        for item in eqs:
            assert item["value"] % 29 == node.mod29_index
            assert GLAGOLITIC_NUMERALS[item["glyph"]] == (item["name"], item["value"])

    # Index 0 has no single-glyph Glagolitic multiple of 29
    assert nodes[0].glagolitic_mod29_equivalents == []

    # Index 1 collects Az (1), Djerv (30), and Chrv (900)
    assert nodes[1].glagolitic_mod29_equivalents == [
        {"glyph": "Ⰰ", "name": "Az", "value": 1},
        {"glyph": "Ⰼ", "name": "Djerv", "value": 30},
        {"glyph": "Ⱍ", "name": "Chrv", "value": 900},
    ]

    # Index 10 collects Initial_Izhe (10), Izhe (10), and Tvrdo (300)
    assert nodes[10].glagolitic_mod29_equivalents == [
        {"glyph": "Ⰺ", "name": "Initial_Izhe", "value": 10},
        {"glyph": "Ⰹ", "name": "Izhe", "value": 10},
        {"glyph": "Ⱅ", "name": "Tvrdo", "value": 300},
    ]

    # Index 17 collects Ci (800) and Shta (800)
    assert nodes[17].glagolitic_mod29_equivalents == [
        {"glyph": "Ⱌ", "name": "Ci", "value": 800},
        {"glyph": "Ⱋ", "name": "Shta", "value": 800},
    ]


def test_canonical_glagolitic_additive_spellings() -> None:
    """Verify classical Slavonic additive numeral formatting across 0..28."""
    nodes = build_concordance_table()

    assert nodes[0].canonical_glagolitic_numeral == "— (mod 29 zero)"
    assert nodes[5].canonical_glagolitic_numeral == "Ⰴ (5)"
    assert nodes[10].canonical_glagolitic_numeral == "Ⰹ (10)"
    # Classical Slavonic teens place unit glyph before ten glyph (e.g., 5 + 10)
    assert nodes[15].canonical_glagolitic_numeral == "ⰄⰉ (5+10)"
    assert nodes[20].canonical_glagolitic_numeral == "Ⰻ (20)"
    assert nodes[28].canonical_glagolitic_numeral == "ⰋⰇ (20+8)"


def test_concordance_markdown_and_json_export(tmp_path: Path) -> None:
    """Verify Markdown table rendering, JSON export, and SHA-256 checksum integrity."""
    nodes = build_concordance_table()
    md_text = render_concordance_markdown(nodes)

    assert "# 29-Node Futhorc + Glagolitic + Mahavidya DSP Concordance" in md_text
    assert "| `00` | ᚠ | **F** | `2` |" in md_text
    assert "| `28` | ᛠ | **EA** | `109` |" in md_text
    assert "*composite only*" in md_text

    md_path, json_path, conc_sha = export_concordance_table(tmp_path)
    assert md_path.exists()
    assert json_path.exists()
    assert len(conc_sha) == 64

    written_md = md_path.read_text(encoding="utf-8")
    assert f"**Concordance SHA-256:** `{conc_sha}`" in written_md

    payload = json.loads(json_path.read_text(encoding="utf-8"))
    assert payload["modulus"] == 29
    assert payload["newton_node_prime"] == NEWTON_NODE_PRIME
    assert payload["node_count"] == 29
    assert len(payload["nodes"]) == 29

    # Recompute canonical SHA-256 excluding the checksum field itself
    stored_sha = payload.pop("concordance_sha256")
    recomputed_sha = hashlib.sha256(
        json.dumps(payload, sort_keys=True, ensure_ascii=False).encode("utf-8")
    ).hexdigest()
    assert stored_sha == conc_sha == recomputed_sha


def test_cli_export_concordance_flag(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """Verify --export-concordance CLI entrypoint writes files and exits cleanly."""
    exit_code = main(
        [
            "--export-concordance",
            "--concordance-dir",
            str(tmp_path),
        ]
    )
    assert exit_code == 0

    captured = capsys.readouterr().out
    assert "29-Node Futhorc + Glagolitic Concordance Exported" in captured
    assert (tmp_path / "futhorc_glagolitic_concordance.md").exists()
    assert (tmp_path / "futhorc_glagolitic_concordance.json").exists()


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))
