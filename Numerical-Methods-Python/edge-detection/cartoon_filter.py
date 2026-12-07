"""Cartoon-filter program.

Usage:
    python cartoon_filter.py                   # prompts for a filename
    python cartoon_filter.py path/to/image.jpg # uses the given file

Loads a color image, runs edge detection on its grayscale version,
masks black lines onto the color image where edges were found, and
shows the result with a matplotlib slider so the threshold can be
tuned interactively. The gradient is computed once; the slider only
re-thresholds the stored gradient.
"""

import sys
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider

from preprocessing import read_image, luma_transform
from edge_detection import sobel_gradient, edge_mask


# Default threshold used on startup. Sobel magnitudes are larger than
# centered-difference magnitudes (kernel weights sum to 8 rather than 2)
# so this is tuned for the Sobel gradient.
DEFAULT_THRESHOLD = 80.0
# Range of threshold values the slider can select.
MIN_THRESHOLD = 0.0
MAX_THRESHOLD = 400.0


def load_color_image(filename):
    """Read an image file and return it as a uint8 RGB array.

    Raises FileNotFoundError if the path does not exist and ValueError
    if the file cannot be decoded as an image.
    """
    path = Path(filename)
    if not path.is_file():
        raise FileNotFoundError(f"No such image file: {filename!r}")

    try:
        img = read_image(str(path))
    except Exception as exc:
        # matplotlib / Pillow raise a variety of exceptions for bad files
        raise ValueError(f"Could not read {filename!r} as an image: {exc}") from exc

    # matplotlib returns floats in [0, 1] for some formats (e.g. PNG) and
    # uint8 in [0, 255] for others (e.g. JPG). Normalize to uint8 so the
    # mask-drawing step below has consistent behavior.
    if img.dtype != np.uint8:
        img = np.clip(img * 255.0, 0, 255).astype(np.uint8)

    # Drop an alpha channel if one is present.
    if img.ndim == 3 and img.shape[2] == 4:
        img = img[..., :3]

    # If the image is already grayscale, promote it to 3-channel so the
    # mask-drawing code works uniformly.
    if img.ndim == 2:
        img = np.stack([img, img, img], axis=-1)

    return img


def apply_edge_mask(color_image, mask):
    """Return a copy of `color_image` with black pixels wherever
    `mask` is True."""
    out = color_image.copy()
    out[mask] = [0, 0, 0]
    return out


def prompt_for_filename():
    """Ask the user for a filename until they provide one that loads."""
    while True:
        filename = input("Enter image filename: ").strip()
        if not filename:
            print("  (no filename entered, try again)")
            continue
        try:
            return filename, load_color_image(filename)
        except (FileNotFoundError, ValueError) as exc:
            print(f"  {exc}")
            print("  Please try a different filename.")


def main(argv):
    # Let the user pass a filename on the command line, or prompt for it.
    if len(argv) >= 2:
        filename = argv[1]
        try:
            color = load_color_image(filename)
        except (FileNotFoundError, ValueError) as exc:
            print(exc)
            filename, color = prompt_for_filename()
    else:
        filename, color = prompt_for_filename()

    # One-time setup: grayscale and gradient.
    gray = luma_transform(color)
    Gx, Gy = sobel_gradient(gray)

    # Initial mask and masked image at the default threshold.
    mask = edge_mask(Gx, Gy, DEFAULT_THRESHOLD)
    masked = apply_edge_mask(color, mask)

    # Matplotlib layout: image on top, slider across the bottom.
    fig, ax = plt.subplots(figsize=(8, 6))
    plt.subplots_adjust(bottom=0.18)
    im = ax.imshow(masked)
    ax.set_title(f"Cartoon filter: {Path(filename).name}")
    ax.axis('off')

    slider_ax = plt.axes([0.15, 0.06, 0.7, 0.04])
    slider = Slider(
        ax=slider_ax,
        label='Edge threshold',
        valmin=MIN_THRESHOLD,
        valmax=MAX_THRESHOLD,
        valinit=DEFAULT_THRESHOLD,
    )

    def on_threshold_change(new_threshold):
        # Reuse the stored gradient; only the boolean mask is recomputed.
        new_mask = edge_mask(Gx, Gy, new_threshold)
        im.set_data(apply_edge_mask(color, new_mask))
        fig.canvas.draw_idle()

    slider.on_changed(on_threshold_change)

    # Keep the slider alive as long as the window is open.
    fig._cartoon_slider = slider

    plt.show()


if __name__ == "__main__":
    main(sys.argv)
