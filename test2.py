import numpy as np
from scipy.io import wavfile

from config import FS
from encoder import encode_string
from decoder_fft import decode_wav, accuracy

def save_pcm(waveform, filename):
    pcm = np.clip(waveform, -1.0, 1.0) * 32767
    wavfile.write(filename, FS, pcm.astype(np.int16))


def encode_and_save(text, filename="encoded_string.wav"):
    waveform = encode_string(text)
    save_pcm(waveform, filename)
    return filename


def calculate_accuracy(decoded, truth):

    if not truth:
        return 0, 0, 0.0
    correct = sum(d == t for d, t in zip(decoded, truth))
    return correct, len(truth), correct / len(truth)

TEST_STRINGS = [
    "abcdefghijklmnopqrstuvwxyz",
    "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
    "Hello World",
    "Zaina Abu Nimeh",
    "Hala Shawkat Sarsour",
]

def run():
    total_correct = 0
    total = 0
    for s in TEST_STRINGS:
        encode_and_save(s, "encoded_string.wav")
        decoded = decode_wav("encoded_string.wav")

        corr, length, acc = calculate_accuracy(decoded, s)
        total += length
        total_correct += corr

        print(f"\nOriginal : {s!r}")
        print(f"Decoded  : {decoded!r}")
        print(f"Accuracy : {acc:.2%}  ({corr}/{length})")

    overall = total_correct / total if total else 0.0
    print(f"Overall accuracy: {overall:.2%}  ({total_correct}/{total})")



if __name__ == "__main__":
    run()