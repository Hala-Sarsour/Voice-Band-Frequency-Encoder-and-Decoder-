# config.py
import numpy as np

FS = 8000                    # Sampling frequency (Hz)
DURATION = 0.040             # 40 ms per character
N_SAMPLES = int(FS * DURATION)   # 320 samples
AMPLITUDE = 0.8              # avoid clipping when summing 4 sinusoids

# Encoding table: char -> (low, mid, high)
ENCODING = {
    'A': (400, 800, 1600), 'B': (400, 800, 2400), 'C': (400, 800, 4000),
    'D': (400, 1200, 1600), 'E': (400, 1200, 2400), 'F': (400, 1200, 4000),
    'G': (400, 2000, 1600), 'H': (400, 2000, 2400), 'I': (400, 2000, 4000),
    'J': (600, 800, 1600), 'K': (600, 800, 2400), 'L': (600, 800, 4000),
    'M': (600, 1200, 1600), 'N': (600, 1200, 2400), 'O': (600, 1200, 4000),
    'P': (600, 2000, 1600), 'Q': (600, 2000, 2400), 'R': (600, 2000, 4000),
    'S': (1000, 800, 1600), 'T': (1000, 800, 2400), 'U': (1000, 800, 4000),
    'V': (1000, 1200, 1600), 'W': (1000, 1200, 2400), 'X': (1000, 1200, 4000),
    'Y': (1000, 2000, 1600), 'Z': (1000, 2000, 2400),
    ' ': (1000, 2000, 4000),   # space has no case tone
}

# Case tones
LOWER_TONE = 100
UPPER_TONE = 200

# All letter frequencies (for FFT peak search and filter bank)
LETTER_FREQS = sorted({f for v in ENCODING.values() for f in v})
CASE_FREQS = [LOWER_TONE, UPPER_TONE]

# Inverse lookup: (low, mid, high) -> char
INVERSE = {v: k for k, v in ENCODING.items()}