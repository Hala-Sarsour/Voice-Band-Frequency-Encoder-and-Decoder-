import numpy as np
from scipy.io import wavfile
from config import FS, N_SAMPLES
from encoder import encode_string          
from decoder_2 import decode               

def save_pcm(waveform, filename):
    pcm = np.clip(waveform, -1, 1) * 32767
    wavfile.write(filename, FS, pcm.astype(np.int16))


def encode_and_save(text, filename="encoded_string.wav"):
    result = encode_string(text)
    if isinstance(result, np.ndarray):
        save_pcm(result, filename)
    return filename

def calculate_accuracy(decoded, truth):
    if not truth:
        return 0, 0, 0.0
    correct = sum(d == t for d, t in zip(decoded, truth))
    return correct, len(truth), correct / len(truth)

TEST_STRINGS = [
    "abcdefghijklmnopqrstuvwxyz",
    "Zaina Abu Nimeh",
    "Hala Shawkat Sarsour",
    "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
    "Hello World",
]

def run():
    total_correct = 0
    total = 0

    for s in TEST_STRINGS:
        encode_and_save(s, "encoded_string.wav")
        decoded_string = decode("encoded_string.wav")

        corr, length, acc = calculate_accuracy(decoded_string, s)
        total += length
        total_correct += corr
        print(f"actual string: {s}")
        print(f"decoded string: {decoded_string}   acc = {acc:.2%}")

    overall = total_correct / total if total else 0.0
    print(f"\nOverall accuracy: {overall:.2%}  ({total_correct}/{total})")


if __name__ == "__main__":
    run()