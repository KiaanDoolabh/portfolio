"""Cooley-Tukey radix-2 Fast Fourier Transform implementation."""

import numpy as np


def fft(x):
    """Compute the Discrete Fourier Transform using the Cooley-Tukey algorithm.

    Implements the radix-2 decimation-in-time FFT. The input length must be
    a power of 2; a ValueError is raised otherwise (EAFP approach).

    :param x: Array-like sequence of time-domain samples.
    :returns: numpy array of complex frequency-domain coefficients.
    :raises ValueError: If the input length is not a power of 2.
    """
    x = np.asarray(x, dtype=complex)
    N = x.shape[0]

    # EAFP: attempt the power-of-2 check and raise if it fails
    try:
        if N < 1 or (N & (N - 1)) != 0:
            raise ValueError
    except (ValueError, TypeError):
        raise ValueError(
            f"Input length must be a positive power of 2, got {N}."
        )

    return _fft_recursive(x)


def _fft_recursive(x):
    """Recursive radix-2 decimation-in-time FFT (internal helper).

    :param x: Complex numpy array whose length is a power of 2.
    :returns: Complex numpy array of DFT coefficients.
    """
    N = len(x)

    # Base case: DFT of a single element is itself
    if N == 1:
        return x.copy()

    # Split into even-indexed and odd-indexed subsequences
    X_even = _fft_recursive(x[::2])
    X_odd = _fft_recursive(x[1::2])

    # Twiddle factors: e^{-2 pi j k / N} for k = 0, 1, ..., N/2 - 1
    half = N // 2
    k = np.arange(half)
    twiddle = np.exp(-2j * np.pi * k / N)

    # Butterfly combination
    t = twiddle * X_odd
    X = np.empty(N, dtype=complex)
    X[:half] = X_even + t
    X[half:] = X_even - t
    return X


# ---------------------------------------------------------------------------
# Self-test (only runs when this file is executed directly)
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    print("=== FFT self-test ===")

    signal = np.random.randn(512)
    result_mine = fft(signal)
    result_np = np.fft.fft(signal)
    max_err = np.max(np.abs(result_mine - result_np))
    print(f"Max error vs numpy.fft.fft (512 samples): {max_err:.2e}")

    # Verify that non-power-of-2 raises ValueError
    try:
        fft(np.array([1, 2, 3]))
        print("ERROR: should have raised ValueError for length 3")
    except ValueError as e:
        print(f"Correctly raised ValueError for length 3: {e}")
