"""Edge detection via numerical gradient approximation.

Provides two gradient approximations for a 2D grayscale image:
    * centered_gradient  - simple centered finite difference (step 3)
    * sobel_gradient     - 3x3 Sobel operator (step 6, custom method)

Both return a pair of numpy arrays (Gx, Gy) the same shape as the input.
Boundary pixels are set to 0 so that the output shape matches the input.

A separate `edge_mask` function turns the gradient pair into a boolean
"edge map" using the Euclidean (L2) norm and a user-supplied threshold.
"""

import numpy as np


def centered_gradient(image):
    """Approximate the gradient of a grayscale image using centered finite
    differences with step size h = 1.

    For an interior pixel (i, j) the partial derivatives are:
        dI/dx approx (I[i, j+1] - I[i, j-1]) / 2
        dI/dy approx (I[i+1, j] - I[i-1, j]) / 2

    Boundary rows and columns are set to 0 since the stencil would fall
    outside the image there.

    Parameters
    ----------
    image : 2D numpy.ndarray
        Grayscale image (luminosity values).

    Returns
    -------
    (Gx, Gy) : tuple of 2D numpy.ndarray
        Approximate partial derivatives in the x (column) and y (row)
        directions, same shape as `image`.
    """
    img = np.asarray(image, dtype=float)
    Gx = np.zeros_like(img)
    Gy = np.zeros_like(img)

    # Vectorized centered differences over interior pixels.
    # x direction: difference across columns.
    Gx[:, 1:-1] = (img[:, 2:] - img[:, :-2]) / 2.0
    # y direction: difference across rows.
    Gy[1:-1, :] = (img[2:, :] - img[:-2, :]) / 2.0

    return Gx, Gy


def sobel_gradient(image):
    """Approximate the gradient using a 3x3 Sobel operator.

    DESIGN NOTES (for step 6 of the lab):
    The centered finite difference only uses the two pixels directly
    horizontal (or vertical) to the target pixel. That makes it very
    sensitive to single-pixel noise and it ignores information from
    off-axis neighbors. The Sobel operator uses all 8 surrounding pixels
    with weights that simultaneously differentiate in one direction and
    smooth (average) in the other:

        Sx = [[-1, 0, +1],        Sy = [[-1, -2, -1],
              [-2, 0, +2],              [ 0,  0,  0],
              [-1, 0, +1]]              [+1, +2, +1]]

    The center row/column of each kernel carries weight 2, which gives
    nearby pixels more influence than corner pixels. The orthogonal
    averaging suppresses noise, so edges look cleaner and thicker and
    speckle pixels (for example JPEG artifacts, skin texture, grass)
    stop lighting up. Qualitatively this produces a much more "cartoon"
    look - strong silhouette lines without the scratchy salt-and-pepper
    edges the simple centered difference tends to produce.

    Boundary pixels are set to 0 so the output matches the input shape.
    """
    img = np.asarray(image, dtype=float)
    Gx = np.zeros_like(img)
    Gy = np.zeros_like(img)

    # Slice views of the 8 neighbors and the center, all the same shape
    # as the interior region. This avoids an explicit Python loop.
    top_left     = img[ :-2,  :-2]
    top          = img[ :-2, 1:-1]
    top_right    = img[ :-2, 2:  ]
    left         = img[1:-1,  :-2]
    right        = img[1:-1, 2:  ]
    bot_left     = img[2:  ,  :-2]
    bot          = img[2:  , 1:-1]
    bot_right    = img[2:  , 2:  ]

    # Sobel kernel applied via weighted sums.
    Gx[1:-1, 1:-1] = (-top_left - 2 * left - bot_left
                      + top_right + 2 * right + bot_right)
    Gy[1:-1, 1:-1] = (-top_left - 2 * top - top_right
                      + bot_left + 2 * bot + bot_right)

    return Gx, Gy


def edge_mask(Gx, Gy, threshold):
    """Return a boolean edge map: True where the gradient magnitude
    (L2 norm) exceeds the given threshold.

    The L2 (Euclidean) norm treats x and y derivatives on equal footing
    and gives a rotation-invariant measure of "how steep" the image is
    at each pixel.

    Parameters
    ----------
    Gx, Gy   : 2D numpy.ndarray
        Partial derivatives from a gradient function above.
    threshold : float
        Magnitude above which a pixel is flagged as an edge.

    Returns
    -------
    numpy.ndarray (bool)
        Same shape as Gx / Gy. True at edge pixels.
    """
    magnitude = np.sqrt(Gx ** 2 + Gy ** 2)
    return magnitude > threshold
