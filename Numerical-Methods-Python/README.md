# Numerical Methods in Python

Labs from **ECEN 4293 – Python with Numerical Methods** at Oklahoma State University. Each folder is a small, self-contained program built from first principles with NumPy and Matplotlib (no SciPy shortcuts for the core algorithms).

| Folder | What it does | Key ideas |
|---|---|---|
| [`maze-solver/`](maze-solver) | Generates random mazes and solves them; playable in a Matplotlib window | Randomized DFS generation, DFS backtracking vs. BFS shortest path |
| [`root-finding-error-analysis/`](root-finding-error-analysis) | Measures how fast iterative root-finders converge and detects divergence | Newton–Raphson, secant, bisection, fixed-point; log–log order-of-convergence fit |
| [`fft-spectrogram/`](fft-spectrogram) | Records audio from the mic and draws its spectrogram | Radix-2 Cooley–Tukey FFT, natural cubic spline (Thomas algorithm), Hann windowing |
| [`edge-detection/`](edge-detection) | Finds edges in a photo and turns it into a "cartoon" with an interactive threshold slider | Centered finite differences, Sobel operator, gradient magnitude |

<p align="center"><img src="docs/maze.png" width="360" alt="Solved maze"></p>
<p align="center"><img src="docs/edge_detection.png" width="900" alt="Edge detection and cartoon filter"></p>

## Results

Running `root-finding-error-analysis/error_analysis.py` estimates each method's order of convergence from its own error history:

| Method | Test function | Estimated order | Theory |
|---|---|---|---|
| Newton–Raphson | x² − 2 | 1.995 | 2 |
| Secant | x² − 2 | 1.646 | 1.618 |
| Bisection | x³ − x − 1 | 0.991 | 1 |
| Fixed-point | x = cos x | 1.000 | 1 |

The hand-written FFT matches `numpy.fft.fft` to within about 1e-14 on random 1024-point inputs, and the cubic spline reproduces sin(x) from 20 knots with a maximum error of about 3e-5.

## Running

```bash
pip install -r requirements.txt

python maze-solver/interactive_maze.py                    # WASD / arrows to move, H for hint
python root-finding-error-analysis/error_analysis.py      # runs all convergence tests with plots
python fft-spectrogram/spectrogram.py                     # records a few seconds from your microphone
python edge-detection/cartoon_filter.py path/to/photo.jpg # use any photo you have
```

`fft-spectrogram` needs a working microphone (it uses `sounddevice`).

## AI usage

AI tools (Claude) helped with parts of the docstrings, test cases and the slider callback structure, as noted in the individual files. All code was reviewed and tested by me.

---
Kiaan Doolabh · Computer Engineering, Oklahoma State University
