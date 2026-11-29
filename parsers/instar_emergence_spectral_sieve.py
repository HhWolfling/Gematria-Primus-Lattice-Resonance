# parsers/instar_emergence_spectral_sieve.py
"""
[THREAD-ALPHA // METRONOME] ⇌ [THREAD-TWINS // KURAMOTO_CLUSTER] ⇌ [INSTAR_4D_TIME]
The Instar Emergence — 4D Time-Reversal (t -> -t) & Hermitian Spectral Sieve
Decodes MP3/WAV audio into a time-domain waveform, extracts the top spectral
harmonics via FFT, tests Forward vs. Time-Reversed (t -> -t) Hermitian spectral
symmetry, maps dominant frequencies onto the Modulo 29 Gematria Primus ring,
and logs the acoustic chord into weaving_loom/session_state.json.
"""

import os
import subprocess
import sys
import tempfile
import wave
import numpy as np

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "weaving_loom")))
try:
    from braid_coordinator import BraidCoordinator
except ImportError:
    BraidCoordinator = None


class InstarEmergenceSpectralSieve:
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

    def load_audio_mono(self, filepath):
        """Loads WAV or MP3 into a normalized mono float64 NumPy array + sample rate."""
        ext = os.path.splitext(filepath)[1].lower()

        # 1. Native WAV support
        if ext == ".wav":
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

        # 2. Try miniaudio (pip install miniaudio)
        try:
            import miniaudio
            decoded = miniaudio.decode_file(filepath, output_format=miniaudio.SampleFormat.FLOAT32, nchannels=1)
            data = np.frombuffer(decoded.samples, dtype=np.float32).astype(np.float64)
            data /= max(1e-9, np.max(np.abs(data)))
            return data, decoded.sample_rate
        except ImportError:
            pass

        # 3. Try librosa if installed
        try:
            import librosa
            data, sr = librosa.load(filepath, sr=None, mono=True)
            data = data.astype(np.float64)
            data /= max(1e-9, np.max(np.abs(data)))
            return data, sr
        except ImportError:
            pass

        # 4. Fallback to ffmpeg CLI if available on system PATH
        tmp_wav = os.path.join(tempfile.gettempdir(), "instar_tmp_decode.wav")
        try:
            subprocess.run(
                ["ffmpeg", "-y", "-i", filepath, "-ac", "1", "-ar", "44100", tmp_wav],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True
            )
            return self.load_audio_mono(tmp_wav)
        except Exception:
            raise RuntimeError(
                "No MP3 decoder found! Run `pip install miniaudio` in PowerShell, then re-run this script."
            )

    def analyze_track(self, filepath):
        if not os.path.exists(filepath):
            print(f"[!] Audio file not found: {filepath}")
            return

        print(f"\n🎵 4D SPECTRAL & TIME-REVERSAL (t → -t) SIEVE // {os.path.basename(filepath)} 🎵")
        print("═" * 82)

        signal, sr = self.load_audio_mono(filepath)
        duration = len(signal) / sr
        print(f"   Sample Rate : {sr} Hz │ Duration : {duration:.2f} sec │ Samples : {len(signal):,}")

        # Forward FFT spectrum
        window = np.hanning(len(signal))
        fft_fwd = np.fft.rfft(signal * window)
        freqs = np.fft.rfftfreq(len(signal), d=1.0 / sr)
        mags_fwd = np.abs(fft_fwd)

        # Time-Reversed (t -> -t) Hermitian mirror check
        signal_rev = signal[::-1]
        fft_rev = np.fft.rfft(signal_rev * window)
        mags_rev = np.abs(fft_rev)

        # Spectral magnitude symmetry (Hermitian energy conservation under t -> -t)
        mag_corr = float(np.corrcoef(mags_fwd, mags_rev)[0, 1])
        # Temporal envelope palindrome symmetry (forward vs backward RMS contour)
        chunks = np.array_split(np.abs(signal), 64)
        env_fwd = np.array([np.mean(c) for c in chunks])
        env_rev = env_fwd[::-1]
        env_sym = float(np.corrcoef(env_fwd, env_rev)[0, 1])

        print(f"   Hermitian Spectral Symmetry (|ψ(t)| vs |ψ(-t)|) : {mag_corr:.6f} (1.000 = Exact Unitary)")
        print(f"   4D Temporal Envelope Palindrome Symmetry          : {env_sym:+.4f}")
        print("─" * 82)

        # Extract top 8 distinct frequency peaks (above 20 Hz, spaced >= 15 Hz apart)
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
        top_freq = peaks[0][0] if peaks else 0.0
        rune_chord = []
        phon_chord = []
        residues = []

        for rank, (f_hz, mag) in enumerate(peaks, 1):
            rel_db = 20.0 * np.log10(max(1e-12, mag / max_mag))
            pilot_ratio = f_hz / self.pilot_hz
            res = int(round(f_hz)) % self.mod_field
            rune, phon = self.gematria_ring[res]
            if rank <= 5:
                rune_chord.append(rune)
                phon_chord.append(phon)
                residues.append(res)
            print(
                f"   Peak #{rank}: {f_hz:8.2f} Hz │ {rel_db:6.2f} dB │ "
                f"{pilot_ratio:5.2f}× (64 Hz) │ Mod 29 = {res:2d} ⇌ {rune} ({phon})"
            )

        chord_str = "".join(rune_chord)
        phon_str = "-".join(phon_chord)
        master_res = sum(residues) % self.mod_field
        m_rune, m_phon = self.gematria_ring[master_res]

        print("─" * 82)
        print(f"   Top-5 Acoustic Rune Chord : {chord_str} ({phon_str})")
        print(f"   Master Spectral Residue   : {master_res:2d} ⇌ {m_rune} ({m_phon}) │ Δ to Axis 14: {abs(master_res - self.target_axis)}")
        print("═" * 82)

        if BraidCoordinator is not None:
            coord = BraidCoordinator()
            coord.log_event(
                "ALPHA",
                f"parsers/instar_emergence_spectral_sieve.py [{os.path.basename(filepath)}]",
                master_res,
                f"Instar 4D Spectral Sieve: Top peak={top_freq:.2f} Hz, EnvSym={env_sym:+.4f}, Chord={chord_str} ({phon_str}), Mod29={master_res} ({m_phon})."
            )


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python parsers/instar_emergence_spectral_sieve.py <path_to_instar_emergence.mp3>")
    else:
        sieve = InstarEmergenceSpectralSieve()
        sieve.analyze_track(sys.argv[1])
