# parsers/camelot_cicada_harmonic_sieve.py
"""
[THREAD-ALPHA // METRONOME] ⇌ [THREAD-TWINS // KURAMOTO_CLUSTER] ⇌ [CAMELOT_4D_BRIDGE]
Camelot Harmonic Wheel (24-Key Biphase Ring) & 4D Time-Reversal Audio Sieve
Decodes any .mp3 or .wav file via miniaudio/wave, extracts top FFT harmonics,
measures 4D Temporal Envelope Palindrome Symmetry (t -> -t), maps every peak
onto the 24-Key Camelot Biphase Wheel & 12 Rotational Houses (30°..360°),
and logs the resulting Gematria Primus chord into weaving_loom/session_state.json.
"""

import math
import os
import sys
import wave
import numpy as np

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "weaving_loom")))
try:
    from braid_coordinator import BraidCoordinator
except ImportError:
    BraidCoordinator = None


class CamelotCicadaHarmonicSieve:
    def __init__(self):
        self.mod_field = 29
        self.target_axis = 14
        self.pilot_hz = 64.0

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

        # 24-Key Camelot Wheel: Hour (1..12) -> (Inner Minor, Outer Major, Major Tonic Pitch Class)
        # Pitch classes: C=0, C#=1, D=2, D#=3, E=4, F=5, F#=6, G=7, G#=8, A=9, A#=10, B=11
        self.camelot_wheel = {
            1:  ("1A (Ab min)", "1B (B Maj)",  11),
            2:  ("2A (Eb min)", "2B (F# Maj)",  6),
            3:  ("3A (Bb min)", "3B (Db Maj)",  1),
            4:  ("4A (F min)",  "4B (Ab Maj)",  8),
            5:  ("5A (C min)",  "5B (Eb Maj)",  3),
            6:  ("6A (G min)",  "6B (Bb Maj)", 10),
            7:  ("7A (D min)",  "7B (F Maj)",   5),
            8:  ("8A (A min)",  "8B (C Maj)",   0),
            9:  ("9A (E min)",  "9B (G Maj)",   7),
            10: ("10A (B min)", "10B (D Maj)",  2),
            11: ("11A (F# min)","11B (A Maj)",  9),
            12: ("12A (Db min)","12B (E Maj)",  4),
        }

        self.pitch_names = ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")

    def freq_to_camelot(self, freq_hz):
        if freq_hz <= 0:
            return "N/A", 0, "N/A", 0

        midi_float = 69.0 + 12.0 * math.log2(freq_hz / 440.0)
        midi_note = int(round(midi_float))
        pitch_class = midi_note % 12
        octave = (midi_note // 12) - 1
        note_label = f"{self.pitch_names[pitch_class]}{octave}"

        matched_hour = 8
        for hr, (_, _, tonic_pc) in self.camelot_wheel.items():
            if tonic_pc == pitch_class:
                matched_hour = hr
                break

        minor_key, major_key, _ = self.camelot_wheel[matched_hour]
        res_mod29 = int(round(freq_hz)) % self.mod_field
        return note_label, matched_hour, f"{major_key} / {minor_key}", res_mod29

    def load_audio_mono(self, filepath):
        _, ext = os.path.splitext(filepath)
        if ext.lower() == ".wav":
            with wave.open(filepath, "rb") as wf:
                sr = wf.getframerate()
                ch = wf.getnchannels()
                sw = wf.getsampwidth()
                raw = wf.readframes(wf.getnframes())
            dtype = np.int16 if sw == 2 else np.int32
            data = np.frombuffer(raw, dtype=dtype).astype(np.float64)
            if ch > 1:
                data = data.reshape(-1, ch).mean(axis=1)
            data /= max(1.0, np.max(np.abs(data)))
            return data, sr

        import miniaudio
        decoded = miniaudio.decode_file(filepath, output_format=miniaudio.SampleFormat.FLOAT32, nchannels=1)
        data = np.frombuffer(decoded.samples, dtype=np.float32).astype(np.float64)
        data /= max(1e-9, np.max(np.abs(data)))
        return data, decoded.sample_rate

    def analyze_audio_camelot(self, filepath):
        if not os.path.exists(filepath):
            print(f"[!] File not found: {filepath}")
            return

        print(f"\n🎡 CAMELOT 24-KEY WHEEL & 4D ENVELOPE SIEVE // {os.path.basename(filepath)} 🎡")
        print("═" * 88)

        signal, sr = self.load_audio_mono(filepath)
        duration = len(signal) / sr

        window = np.hanning(len(signal))
        fft_fwd = np.fft.rfft(signal * window)
        freqs = np.fft.rfftfreq(len(signal), d=1.0 / sr)
        mags_fwd = np.abs(fft_fwd)

        chunks = np.array_split(np.abs(signal), 64)
        env_fwd = np.array([np.mean(c) for c in chunks])
        env_sym = float(np.corrcoef(env_fwd, env_fwd[::-1])[0, 1])

        print(f"   Duration : {duration:.2f} sec │ Sample Rate : {sr} Hz │ 4D Envelope Symmetry (t→-t) : {env_sym:+.4f}")
        print("─" * 88)

        valid_mask = freqs >= 20.0
        v_freqs = freqs[valid_mask]
        v_mags = mags_fwd[valid_mask]
        sorted_idx = np.argsort(v_mags)[::-1]

        peaks = []
        for idx in sorted_idx:
            f = float(v_freqs[idx])
            m = float(v_mags[idx])
            if all(abs(f - pf) >= 15.0 for pf, _ in peaks):
                peaks.append((f, m))
            if len(peaks) == 8:
                break

        max_mag = peaks[0][1] if peaks else 1.0
        rune_chord = []
        phon_chord = []
        residues = []

        for rank, (f_hz, mag) in enumerate(peaks, 1):
            rel_db = 20.0 * np.log10(max(1e-12, mag / max_mag))
            note, hr, cam_pair, res = self.freq_to_camelot(f_hz)
            rune, phon = self.gematria_ring[res]
            deg = hr * 30
            if rank <= 5:
                rune_chord.append(rune)
                phon_chord.append(phon)
                residues.append(res)
            print(
                f"   #{rank}: {f_hz:7.2f} Hz ({note:<4}) │ {rel_db:6.2f} dB │ "
                f"H{hr:02d} ({deg:3d}°) {cam_pair:<24} │ Mod29={res:2d}({rune}/{phon})"
            )

        chord_str = "".join(rune_chord)
        phon_str = "-".join(phon_chord)
        master_res = sum(residues) % self.mod_field
        m_rune, m_phon = self.gematria_ring[master_res]

        print("─" * 88)
        print(f"   Top-5 Camelot Rune Chord : {chord_str} ({phon_str})")
        print(f"   Master Spectral Residue  : {master_res:2d} ⇌ {m_rune} ({m_phon}) │ Δ to Axis 14: {abs(master_res - self.target_axis)}")
        print("═" * 88)

        if BraidCoordinator is not None:
            coord = BraidCoordinator()
            coord.log_event(
                "ALPHA",
                f"parsers/camelot_cicada_harmonic_sieve.py [{os.path.basename(filepath)}]",
                master_res,
                f"Camelot 4D Sieve: EnvSym={env_sym:+.4f}, Chord={chord_str} ({phon_str}), Mod29={master_res} ({m_phon})."
            )


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python parsers/camelot_cicada_harmonic_sieve.py <audio_file_1.mp3> [audio_file_2.mp3 ...]")
    else:
        sieve = CamelotCicadaHarmonicSieve()
        for audio_path in sys.argv[1:]:
            sieve.analyze_audio_camelot(audio_path)
