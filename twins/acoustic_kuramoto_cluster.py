# twins/acoustic_kuramoto_cluster.py
"""
[THREAD-TWINS // KURAMOTO_CLUSTER] ⇌ [MAGICICADA_4D_AUDIO]
3-Body Acoustic Kuramoto Oscillator Cluster (Instar=25, Interconnectedness=3, Mixtum=7)
Sweeps the three extracted 4D spectral residues across all 12 Rotational Houses
(30°..360°) with 120° triadic phase offsets to find the exact Kuramoto order
parameter R(h) peak and Gematria Primus phase-lock.
"""

import cmath
import math
import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "weaving_loom")))
try:
    from braid_coordinator import BraidCoordinator
except ImportError:
    BraidCoordinator = None


class AcousticKuramotoCluster:
    def __init__(self):
        self.mod_field = 29
        self.target_axis = 14

        self.gematria_ring = {
            0:  ("ᚠ", "F"),     1:  ("ᚢ", "U"),     2:  ("ᚦ", "TH"),    3:  ("ᚩ", "O"),
            4:  ("ᚱ", "R"),     5:  ("ᚪ", "C/K"),   6:  ("ᚷ", "G"),     7:  ("ᚹ", "W"),
            8:  ("ᚻ", "H"),     9:  ("ᚾ", "N"),     10: ("ᛁ", "I"),    11: ("ᛡ", "GER"),
            12: ("ᛄ", "EO"),    13: ("ᛇ", "P"),     14: ("ᛉ", "X"),     15: ("ᛋ", "S"),
            16: ("ᛏ", "T"),     17: ("ᛒ", "B"),     18: ("ᛖ", "E"),     19: ("ᛗ", "M"),
            20: ("ᛚ", "L"),     21: ("ᛝ", "ING"),   22: ("ᛟ", "OE"),    23: ("ᛞ", "D"),
            24: ("ᚪ", "A"),     25: ("ᚫ", "AE"),    26: ("ᚾ", "Y"),     27: ("ᛡ", "IA/IO"),
            28: ("ᛄ", "EA")
        }

        # Three logged 4D acoustic residues:
        # 1. The Instar Emergence (25, forward 1x)
        # 2. Interconnectedness (3, double-turned 2x)
        # 3. Mixtum Output (7, Crab Canon reverse h_crab = 13 - h)
        self.res_instar = 25
        self.res_inter = 3
        self.res_mixtum = 7

    def sweep_12_houses(self):
        print("🌀 3-BODY ACOUSTIC KURAMOTO CLUSTER (INSTAR=25, INTER=3, MIXTUM=7) 🌀")
        print("═" * 84)

        best_r = -1.0
        best_house = 1
        best_chord = ""
        best_sum = 0

        for h in range(1, 13):
            deg = h * 30
            h_crab = 13 - h

            v1 = (self.res_instar * h) % self.mod_field
            v2 = (self.res_inter * (2 * h)) % self.mod_field
            v3 = (self.res_mixtum * h_crab) % self.mod_field

            # Map Z_29 states onto unit circle with 0°, 120°, 240° triadic carrier offsets
            theta1 = (2.0 * math.pi * v1 / self.mod_field)
            theta2 = (2.0 * math.pi * v2 / self.mod_field) + (2.0 * math.pi / 3.0)
            theta3 = (2.0 * math.pi * v3 / self.mod_field) + (4.0 * math.pi / 3.0)

            z = (cmath.exp(1j * theta1) + cmath.exp(1j * theta2) + cmath.exp(1j * theta3)) / 3.0
            r_order = abs(z)

            triad_sum = (v1 + v2 + v3) % self.mod_field
            r1, p1 = self.gematria_ring[v1]
            r2, p2 = self.gematria_ring[v2]
            r3, p3 = self.gematria_ring[v3]
            rs, ps = self.gematria_ring[triad_sum]

            chord = f"{r1}{r2}{r3} ({p1}-{p2}-{p3})"
            marker = " ◄ PEAK" if r_order > best_r else ""
            if r_order > best_r:
                best_r = r_order
                best_house = h
                best_chord = chord
                best_sum = triad_sum

            print(
                f"   House {h:02d} ({deg:3d}°) │ R = {r_order:.4f} │ Triad: {chord:<22} │ "
                f"Sum={triad_sum:2d} ⇌ {rs} ({ps:<5}){marker}"
            )

        b_rune, b_phon = self.gematria_ring[best_sum]
        print("─" * 84)
        print(f"   Peak Coherence Lock : House {best_house:02d} ({best_house * 30}°) │ R = {best_r:.4f}")
        print(f"   Winning Triad Chord : {best_chord} │ Triad Sum = {best_sum:2d} ⇌ {b_rune} ({b_phon}) │ Δ14 = {abs(best_sum - self.target_axis)}")
        print("═" * 84)

        if BraidCoordinator is not None:
            coord = BraidCoordinator()
            coord.log_event(
                "TWINS",
                "twins/acoustic_kuramoto_cluster.py",
                best_sum,
                f"Acoustic Kuramoto Cluster Peak at House {best_house} ({best_house*30}°): R={best_r:.4f}, Chord={best_chord}, Sum={best_sum} ({b_phon})."
            )


if __name__ == "__main__":
    cluster = AcousticKuramotoCluster()
    cluster.sweep_12_houses()
