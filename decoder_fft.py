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
    fs, data = read(path)
    if data.ndim > 1:
        data = data.mean(axis=1)
    if np.issubdtype(data.dtype, np.integer):
        info = np.iinfo(data.dtype)
        data = data.astype(np.float64) / max(abs(info.min), info.max)
    else:
        data = data.astype(np.float64)

    return fs, data


def split_into_segments(signal, fs, duration=DURATION):

    seg_len = int(round(fs * duration))
    n_segs = len(signal) // seg_len

    segments = []

    for i in range(n_segs):
        start = i * seg_len
        end = (i + 1) * seg_len
        segments.append(signal[start:end])

    return segments, seg_len


def get_frequency_strengths(segment, fs, candidate_freqs):
    segment = segment - np.mean(segment)
    windowed = segment * np.hanning(len(segment))
    N = len(windowed)
    spectrum = np.fft.rfft(windowed)
    magnitudes = np.abs(spectrum)
    fft_freqs = np.fft.rfftfreq(N, d=1.0 / fs)

    strengths = {}

    for target_freq in candidate_freqs:
        center_index = int(np.argmin(np.abs(fft_freqs - target_freq)))
        bandwidth_hz = 25

        low_freq = target_freq - bandwidth_hz
        high_freq = target_freq + bandwidth_hz

        indices = np.where(
            (fft_freqs >= low_freq) &
            (fft_freqs <= high_freq)
        )[0]

        if len(indices) == 0:
            strengths[target_freq] = 0.0
        else:
            strengths[target_freq] = np.max(magnitudes[indices])

    return strengths


def normalize_strengths(strengths):
    if not strengths:
        return {}

    maximum = max(strengths.values())

    if maximum <= 0:
        return {f: 0.0 for f in strengths}

    return {
        f: value / maximum
        for f, value in strengths.items()
    }


def score_character(character, strengths):

    if character == ' ':
        expected = tuple(sorted(ENCODING[' ']))

    else:
        upper = character.upper()

        if upper not in ENCODING:
            return -np.inf
        if character.isupper():
            case_tone = UPPER_TONE
        else:
            case_tone = LOWER_TONE

        expected = (case_tone,) + tuple(ENCODING[upper])
    expected = tuple(sorted(set(expected)))
    expected_set = set(expected)
    score = 0.0
    for frequency in expected:
        score += strengths.get(frequency, 0.0)
    for frequency, strength in strengths.items():
        if frequency not in expected_set:
            score -= 0.35 * strength

    return score


def decode_segment(segment, fs):
    strengths = get_frequency_strengths(
        segment,
        fs,
        ALL_CANDIDATE_FREQS
    )
    strengths = normalize_strengths(strengths)
    space_freqs = tuple(sorted(ENCODING[' ']))

    space_score = 0.0

    for frequency in space_freqs:
        space_score += strengths.get(frequency, 0.0)
    if LOWER_TONE in strengths:
        space_score -= 0.5 * strengths[LOWER_TONE]

    if UPPER_TONE in strengths:
        space_score -= 0.5 * strengths[UPPER_TONE]
    best_character = '?'
    best_score = -np.inf

    for letter in ENCODING:
        if letter == ' ':
            continue

        lowercase_char = letter.lower()
        uppercase_char = letter.upper()
        lower_score = score_character(
            lowercase_char,
            strengths
        )

        if lower_score > best_score:
            best_score = lower_score
            best_character = lowercase_char
        upper_score = score_character(
            uppercase_char,
            strengths
        )
        if upper_score > best_score:
            best_score = upper_score
            best_character = uppercase_char
    if space_score > best_score:
        space_strengths = [
            strengths.get(f, 0.0)
            for f in space_freqs
        ]
        if min(space_strengths) >= 0.25:
            return ' '
    strongest = max(strengths.values()) if strengths else 0.0
    if strongest < 0.05:
        return '?'

    return best_character


def decode_wav(path, verbose=False):

    fs, signal = read_wav_mono(path)

    if fs != FS:
        print(
            f" WAV sample rate {fs} != config FS {FS}. "
            f"Decoding with actual WAV rate {fs}."
        )
    segments, seg_len = split_into_segments(
        signal,
        fs,
        DURATION
    )
    decoded_chars = []
    for i, segment in enumerate(segments):
        character = decode_segment(
            segment,
            fs
        )
        decoded_chars.append(character)
        if verbose:
            strengths = get_frequency_strengths(
                segment,
                fs,
                ALL_CANDIDATE_FREQS
            )
            strengths = normalize_strengths(strengths)
            ranked = sorted(
                strengths.items(),
                key=lambda x: x[1],
                reverse=True
            )

            top_frequencies = [
                f for f, strength in ranked[:4]
            ]


    return ''.join(decoded_chars)


def accuracy(original, decoded):
    if len(original) == 0:
        return 0.0

    correct = 0
    common_length = min(
        len(original),
        len(decoded)
    )
    for i in range(common_length):
        if original[i] == decoded[i]:
            correct += 1

    return correct / len(original)


def main():
    path = input("Enter the .wav file path: ").strip()

    decoded_text = decode_wav(
        path,
        verbose=True
    )

    print(f"\nDecoded string: '{decoded_text}'")


if __name__ == "__main__":
    main()