"""Record a short audio clip, interpolate the waveform with a cubic spline,
compute an FFT-based spectrogram, and display both plots in one figure."""

from windowing import hann
from fft import fft
from cubic_spline import cubic_spline
import numpy as np
import matplotlib.pyplot as plt
import sounddevice as sd

# ── Configuration ─────────────────────────────────────────────────────
SAMPLE_RATE = 44100   # samples per second
DURATION = 3          # seconds of audio to record
N = 1024              # samples per FFT window (power of 2)
INTERP_FACTOR = 2     # interpolation density multiplier


def record_audio(duration=DURATION, fs=SAMPLE_RATE):
    """Record mono audio from the default microphone.

    Records in stereo and discards the right channel to produce mono audio.

    :param duration: Recording length in seconds.
    :param fs: Sample rate in Hz.
    :returns: 1-D numpy array of mono audio samples.
    """
    print(f"*** RECORDING — speak now ({duration} seconds) ***")
    audio = sd.rec(
        int(duration * fs), samplerate=fs, channels=2, dtype="float64"
    )
    sd.wait()  # block until recording is finished
    print("*** RECORDING COMPLETE ***")

    # Discard the right channel → mono
    return audio[:, 0]


def interpolate_audio(samples, fs=SAMPLE_RATE, factor=INTERP_FACTOR):
    """Interpolate the audio waveform with a natural cubic spline.

    A decimated set of knots is used so the spline solve stays fast even
    for long recordings.

    :param samples: 1-D numpy array of audio samples.
    :param fs: Original sample rate (used to build the time axis).
    :param factor: How many output points per original sample.
    :returns: (t_interp, y_interp) — new time axis (seconds) and values.
    """
    n = len(samples)
    t_all = np.arange(n) / fs  # time axis in seconds

    # Pick every `step`-th sample as a spline knot (cap at ~5000 knots)
    step = max(1, n // 5000)
    knot_idx = np.arange(0, n, step)
    if knot_idx[-1] != n - 1:
        knot_idx = np.append(knot_idx, n - 1)

    t_knots = t_all[knot_idx]
    y_knots = samples[knot_idx]

    t_interp = np.linspace(t_all[0], t_all[-1], n * factor)
    y_interp = cubic_spline(t_knots, y_knots, t_interp)
    return t_interp, y_interp


def build_spectrogram(samples):
    """Build a PSD spectrogram from the audio using the custom FFT.

    :param samples: 1-D numpy array of audio samples.
    :returns: 2-D numpy array of PSD values (frequency bins × time frames).
    """
    psds = []
    for chunk in hann(samples, N):
        # Custom FFT → keep only positive-frequency half
        X = fft(chunk)[0:N // 2]

        # Power spectral density: 10·log10(|X|²), with floor to avoid log(0)
        psd = 10 * np.log10(np.abs(X) ** 2 + 1e-12)
        psds.append(psd)

    return np.array(psds).transpose()


if __name__ == "__main__":
    # ── 1. Record audio ──────────────────────────────────────────────
    audio = record_audio()

    # ── 2. Interpolate the waveform ──────────────────────────────────
    t_interp, y_interp = interpolate_audio(audio)

    # ── 3. Compute the spectrogram ───────────────────────────────────
    psds = build_spectrogram(audio)

    # Axis limits
    total_time = len(audio) / SAMPLE_RATE   # seconds
    nyquist = SAMPLE_RATE / 2               # max frequency (Hz)

    # ── 4. Plot both subplots with a shared x-axis ───────────────────
    fig, (ax_wave, ax_spec) = plt.subplots(
        nrows=2, ncols=1,
        sharex=True,
        gridspec_kw={"height_ratios": [1, 3]},
        figsize=(10, 6),
    )

    # Top subplot — interpolated waveform (smaller)
    ax_wave.plot(t_interp, y_interp, linewidth=0.35, color="steelblue")
    ax_wave.set_ylabel("Amplitude")
    ax_wave.set_title("Interpolated Audio Waveform")

    # Bottom subplot — spectrogram (larger)
    ax_spec.imshow(
        psds,
        aspect="auto",
        origin="lower",
        extent=[0, total_time, 0, nyquist],
        cmap="inferno",
    )
    ax_spec.set_xlabel("Time (s)")
    ax_spec.set_ylabel("Frequency (Hz)")
    ax_spec.set_title("Power Spectral Density Spectrogram")

    plt.tight_layout()
    plt.show()
