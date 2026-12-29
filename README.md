# Voice Band Encoder & Decoder

A voice-frequency character encoding and decoding system that represents every English character (uppercase, lowercase, and space) as a unique combination of tones between 100 and 4000 Hz — inspired by the dual-tone multi-frequency (DTMF) principle behind phone keypads.

## Overview


1. **Encoder** — Converts a text string into a multi-tone audio waveform (40 ms per character), saved as an 8 kHz 16-bit PCM WAV file.
2. **FFT Decoder** — Recovers the original text by identifying dominant spectral peaks in each 40 ms frame using Fourier analysis.
3. **Filter Bank Decoder** — Recovers the original text by passing each frame through a bank of narrowband bandpass filters and measuring output energy.

The project was built as a hands-on application of sinusoidal synthesis, the Nyquist sampling theorem, FFT-based spectral analysis, windowing, and filter design.

## Repository Contents

| File | Description |
|------|-------------|
| `encoder.py` | Synthesizes the multi-tone waveform from an input string and writes a WAV file |
| `decoder_fft.py` | Frequency-domain decoder using FFT peak detection |
| `decoder_2.py` | Time-domain decoder using a bank of bandpass filters |
| `config.py` | Mapping of characters to their assigned frequency combinations |
| `encoded_string.wav` | Example encoded output |
| `test.py` | testing the accuracy of filter decoder |
| `test2.py` | testing the accuracy of fft decoder |
## Encoding Scheme

Each character is represented by **four tones**:

- **Case tone** — distinguishes uppercase from lowercase (100 Hz vs. 160 Hz, plus a space tone)
- **Low band tone** — one of 400 / 600 / 1000 Hz
- **Middle band tone** — one of 800 / 1200 / 2000 Hz
- **High band tone** — one of 1600 / 2400 / 4000 Hz

Spaces use a dedicated three-tone combination.

### Filter Bank Parameters

| Component | Center Frequencies (Hz) | Bandwidth |
|-----------|--------------------------|-----------|
| Low | 400, 600, 1000 | 50 Hz (BPF, order 8) |
| Middle | 800, 1200, 2000 | 50 Hz (BPF, order 8) |
| High | 1600, 2400, 4000* | 50 Hz (BPF, order 8) |
| Case | 100, 160, 200 | 80 Hz (BPF, order 8) |

\* The 4000 Hz tone sits exactly at the Nyquist frequency for an 8 kHz sampling rate, so a highpass filter (cutoff 3800 Hz) is used instead of a bandpass filter for that component.

## Getting Started

### Requirements

- Python 3.8+
- `numpy`
- `scipy`

```bash
pip install numpy scipy
```

### Usage

**Encode a string:**

```bash
python encoder.py "hello this is our project"
```

This produces `encoded_string.wav` (25 characters × 40 ms = 1.000 s duration) and plays it through the default audio device.

**Decode with FFT:**

```bash
python decoder_fft.py encoded_string.wav
```

**Decode with filter bank:**

```bash
python decoder_2.py encoded_string.wav
```

**Run accuracy evaluation for decoder_fft:**

```bash
python test2.py
```

**Run accuracy evaluation for filter decoder:**

```bash
python test.py
```

## Results

| Decoder | Overall Accuracy | Full Alphabet Accuracy |
|---------|------------------|------------------------|
| FFT | 64.29% (63/98 chars) | 69.23% |
| Filter Bank | 64.29% (63/98 chars) | 69.23% |

Both decoders perform identically in accuracy; the only difference is speed.

### The Nyquist Wrinkle

The sampling rate is fixed at 8 kHz, and the highest prescribed tone is **exactly 4000 Hz — the Nyquist frequency**. At this frequency, `sin(2π · 4000 · n / 8000) = sin(πn) = 0` for every integer sample, so the tone contributes **zero samples** and effectively disappears from the encoded signal. Characters using the 4000 Hz high-band component are therefore consistently misdecoded as 1600 Hz.

This is not a bug — it is the sampling theorem doing its job. The decoder was adapted around it (highpass filter at 3800 Hz for that component), and the proposed fix is to **increase the sampling rate to 16 kHz**, which was tested and shown to improve accuracy.

## Evaluation Criteria

Accuracy is defined as:

```
accuracy = (correct characters) / (total characters)
```

Reported per string and aggregated across the full test set to give a single objective number for comparing the two decoder methods and measuring the effect of design improvements.
