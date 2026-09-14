import numpy as np
from scipy.io.wavfile import read

from config import (
    FS, N_SAMPLES, DURATION,
    ENCODING, INVERSE,
    LOWER_TONE, UPPER_TONE,
    LETTER_FREQS, CASE_FREQS,
)


ALL_CANDIDATE_FREQS = sorted(set(LETTER_FREQS) | set(CASE_FREQS))


def read_wav_mono(path):
    """Read a WAV file, return (sample_rate, mono float32 in [-1,1])."""
    fs, data = read(path)
    if data.ndim > 1:
        data = data.mean(axis=1)         

    if np.issubdtype(data.dtype, np.integer):
        data = data.astype(np.float64) / np.iinfo(data.dtype).max
    else:
        data = data.astype(np.float64)
    return fs, data


def split_into_segments(signal, fs, duration=DURATION):

    seg_len = int(round(fs * duration))
    n_segs = len(signal) // seg_len
    return [signal[i * seg_len:(i + 1) * seg_len] for i in range(n_segs)], seg_len


def detect_tones(segment, fs, candidate_freqs, n_peaks=4):

    seg = segment * np.hanning(len(segment))     
    N = len(seg)
    spectrum = np.fft.rfft(seg)
    freqs = np.fft.rfftfreq(N, d=1.0 / fs)
    mags = np.abs(spectrum)


    detected = []
    for f in candidate_freqs:
        idx = int(round(f * N / fs))
        lo = max(0, idx - 1)
        hi = min(len(mags), idx + 2)
        peak = np.max(mags[lo:hi]) if hi > lo else 0.0
        detected.append((f, peak))


    detected.sort(key=lambda x: x[1], reverse=True)
    return detected[:n_peaks]


def decode_segment(segment, fs):

    top = detect_tones(segment, fs, ALL_CANDIDATE_FREQS, n_peaks=4)
    freqs = sorted(f for f, _ in top)

    has_case_tone = any(f in (LOWER_TONE, UPPER_TONE) for f in freqs)

    if not has_case_tone:
        if len(freqs) == 3:
            return ' '
        return '?'


    case_tone = LOWER_TONE if LOWER_TONE in freqs else UPPER_TONE
    other_tones = tuple(sorted(f for f in freqs if f != case_tone))
    letter = INVERSE.get(other_tones, '?')

    if letter == '?':
        return '?'
    if letter == ' ':
        return ' '

    return letter.upper() if case_tone == UPPER_TONE else letter.lower()
def decode_wav(path, verbose=False):

    fs, signal = read_wav_mono(path)

    if fs != FS:
        print(f"[warn] WAV sample rate {fs} != config FS {FS}. "
              f"Decoding with actual WAV rate {fs}.")

    segments, seg_len = split_into_segments(signal, fs)

    decoded_chars = []
    for i, seg in enumerate(segments):
        ch = decode_segment(seg, fs)
        decoded_chars.append(ch)
        if verbose:
            top = detect_tones(seg, fs, ALL_CANDIDATE_FREQS, n_peaks=4)
            top_f = [f for f, _ in top]
            print(f"  seg {i:02d}: top freqs = {top_f} -> '{ch}'")

    return ''.join(decoded_chars)



def accuracy(original, decoded):

    n = min(len(original), len(decoded))
    if n == 0:
        return 0.0
    correct = sum(1 for a, b in zip(original[:n], decoded[:n]) if a == b)
    return correct / len(original)



def main():
    path = input("Enter the .wav file path: ").strip()
    text = decode_wav(path, verbose=True)
    print(f"\nDecoded string: '{text}'")


if __name__ == "__main__":
    main()