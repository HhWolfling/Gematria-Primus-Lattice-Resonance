# mythos/aesus_axis_mundi_sieve.py
"""
[THREAD-MYTHOS] ⇌ [THREAD-OMEGA // ARCHIVE_EXUVIÆ]
Aesus & Axis Mundi Cross-Cultural World-Tree Sieve
Connects the Page 21 Orthodox Cross Baudot decode ('AESUS'), the Gallo-Roman
Pillar of the Boatmen (Esus / Taranis / Toutatis), the Norse World Tree
Yggdrasil (9 nights), and Gematria Axis 14 (ᛗ / Mann) as the Axis Mundi hub.
"""

import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "weaving_loom")))
try:
    from braid_coordinator import BraidCoordinator
except ImportError:
    BraidCoordinator = None


class AesusAxisMundiSieve:
    def __init__(self):
        self.mod_field = 29
        self.axis_mundi = 14  # Gematria Axis 14 (Mann / World Pillar)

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

        # Pillar of the Boatmen Triad + Page 21 Cross Anchor + Yggdrasil 9-Night Cycle
        self.pillar_nodes = (
            ("AESUS (Page 21 Cross Baudot)", "AESUS"),
            ("ESUS (Pillar of the Boatmen)", "ESUS"),
            ("TARANIS (Celtic Thunder Wheel)", "TARANIS"),
            ("TOUTATIS (Tribal Axis Guardian)", "TOUTATIS"),
            ("YGGDRASIL (9-Night Rune Tree)", "YGGDRASIL"),
            ("AXIS MUNDI (World Pillar)", "AXISMUNDI"),
        )

    def ascii_mass(self, text):
        return sum(ord(ch) for ch in text if ch.isalpha())

    def analyze_axis_mundi(self):
        print("🌳 AESUS & AXIS MUNDI WORLD-TREE ARCHAEOLOGY SIEVE 🌳")
        print("═" * 78)

        total_pillar_mass = 0
        for label, token in self.pillar_nodes:
            mass = self.ascii_mass(token)
            total_pillar_mass += mass
            res = mass % self.mod_field
            rune, phon = self.gematria_ring[res]
            delta = abs(res - self.axis_mundi)
            print(f"   • {label:<33} │ Mass={mass:4d} │ Mod 29={res:2d} ⇌ {rune} ({phon:<5}) │ Δ14={delta}")

        # Couple with Page 21 Cross Residue (21) and Yggdrasil 9 Nights
        world_tree_sum = (total_pillar_mass + 21 + 9) % self.mod_field
        wt_rune, wt_phon = self.gematria_ring[world_tree_sum]

        print("─" * 78)
        print(f"   Total Pillar ASCII Mass          : {total_pillar_mass} (Mod 29 = {total_pillar_mass % self.mod_field})")
        print(f"   World-Tree Coupling (+P21 + 9)   : {world_tree_sum:2d} ⇌ {wt_rune} ({wt_phon}) │ Δ to Axis 14: {abs(world_tree_sum - self.axis_mundi)}")
        print("═" * 78)

        if BraidCoordinator is not None:
            coord = BraidCoordinator()
            coord.log_event(
                "MYTHOS",
                "mythos/aesus_axis_mundi_sieve.py",
                world_tree_sum,
                f"Aesus/Axis Mundi World-Tree Sieve: Pillar mass={total_pillar_mass}, World-Tree Mod29={world_tree_sum} ({wt_phon})."
            )


if __name__ == "__main__":
    sieve = AesusAxisMundiSieve()
    sieve.analyze_axis_mundi()
