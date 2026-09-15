import numpy as np
from scipy.io.wavfile import write
import sounddevice as sd

from config import (
    FS, DURATION, N_SAMPLES, AMPLITUDE,
    ENCODING, LOWER_TONE, UPPER_TONE,
)


def make_time_vector():
    return np.arange(N_SAMPLES) / FS


def generate_char_segment(char):

    t = make_time_vector()

    if char == ' ':
        freqs = ENCODING[' ']        
    else:
        upper = char.upper()
        if upper not in ENCODING:
            raise ValueError(f"Unsupported character: {char!r}")
        case_tone = UPPER_TONE if char.isupper() else LOWER_TONE
        freqs = (case_tone,) + ENCODING[upper]   

    
    signal = np.zeros(N_SAMPLES, dtype=np.float64)
    for f in freqs:
        signal += np.sin(2 * np.pi * f * t)

    peak = np.max(np.abs(signal))
    if peak > 0:
        signal = signal / peak * AMPLITUDE

    return signal


def encode_string(text):
    segments = [generate_char_segment(ch) for ch in text]
    return np.concatenate(segments)


def save_wav(path, waveform):
    pcm = np.int16(np.clip(waveform, -1.0, 1.0) * 32767)
    write(path, FS, pcm)


def play_wav(waveform):
    sd.play(waveform, FS)
    sd.wait()


def main():
    text = input("enter a string:")
    waveform = encode_string(text)
    out_path = "encoded_string.wav"
    save_wav(out_path, waveform)
    print(f" {len(text)}  -> {out_path}")
    print(f"Duration = {len(waveform)/FS:.3f} s")
    play_wav(waveform)



if __name__ == "__main__":
    main()