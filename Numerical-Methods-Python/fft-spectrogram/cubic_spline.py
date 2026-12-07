"""Natural cubic spline interpolation."""

import numpy as np


def cubic_spline(x_knots, y_knots, x_eval):
    """Evaluate a natural cubic spline through (x_knots, y_knots) at x_eval.

    Constructs a natural cubic spline where the second derivative is zero at
    both endpoints. The interior second derivatives are found by solving a
    tridiagonal system with the Thomas algorithm.

    :param x_knots: 1-D array-like of knot x-coordinates (strictly increasing).
    :param y_knots: 1-D array-like of knot y-coordinates (same length as x_knots).
    :param x_eval: 1-D array-like of x-values at which to evaluate the spline.
    :returns: numpy array of interpolated y-values at each x_eval point.
    :raises ValueError: If inputs are incompatible.
    """
    x_knots = np.asarray(x_knots, dtype=float)
    y_knots = np.asarray(y_knots, dtype=float)
    x_eval = np.asarray(x_eval, dtype=float)
    n = len(x_knots)

    if len(y_knots) != n:
        raise ValueError("x_knots and y_knots must have the same length.")
    if n < 2:
        raise ValueError("At least 2 data points are required.")

    # ── Step 1: interval widths and divided differences ───────────────
    h = np.diff(x_knots)                  # h[i] = x[i+1] - x[i]
    delta = np.diff(y_knots) / h          # first divided differences

    # ── Step 2: solve tridiagonal system for second derivatives M ─────
    # Natural boundary: M[0] = M[n-1] = 0
    # Interior equations (i = 1 … n-2):
    #   h[i-1]*M[i-1] + 2(h[i-1]+h[i])*M[i] + h[i]*M[i+1] = 6(delta[i]-delta[i-1])
    M = np.zeros(n)
    if n > 2:
        m = n - 2                                      # number of interior unknowns
        diag  = 2.0 * (h[:-1] + h[1:])                # main diagonal,  length m
        lower = h[1:-1].copy()                         # sub-diagonal,   length m-1
        upper = h[1:-1].copy()                         # super-diagonal, length m-1
        rhs   = 6.0 * np.diff(delta)                   # right-hand side, length m

        # Thomas algorithm – forward elimination
        for i in range(1, m):
            w = lower[i - 1] / diag[i - 1]
            diag[i] -= w * upper[i - 1]
            rhs[i]  -= w * rhs[i - 1]

        # Thomas algorithm – back substitution
        M_int = np.empty(m)
        M_int[-1] = rhs[-1] / diag[-1]
        for i in range(m - 2, -1, -1):
            M_int[i] = (rhs[i] - upper[i] * M_int[i + 1]) / diag[i]

        M[1:-1] = M_int

    # ── Step 3: evaluate the spline at each point in x_eval ──────────
    # Clamp lookup indices to the valid interval [0, n-2]
    idx = np.clip(np.searchsorted(x_knots, x_eval, side='right') - 1, 0, n - 2)

    # Vectorised evaluation of the standard cubic spline formula:
    #   S_i(t) = M[i](x[i+1]-t)^3/(6h) + M[i+1](t-x[i])^3/(6h)
    #          + (y[i]/h - M[i]*h/6)(x[i+1]-t)
    #          + (y[i+1]/h - M[i+1]*h/6)(t-x[i])
    hi = h[idx]
    a  = x_knots[idx + 1] - x_eval       # distance to right knot
    b  = x_eval - x_knots[idx]            # distance to left knot
    Mi = M[idx]
    Mi1 = M[idx + 1]

    y_eval = (Mi * a**3 + Mi1 * b**3) / (6.0 * hi) \
           + (y_knots[idx] / hi - Mi * hi / 6.0) * a \
           + (y_knots[idx + 1] / hi - Mi1 * hi / 6.0) * b

    return y_eval


# ---------------------------------------------------------------------------
# Self-test (only runs when this file is executed directly)
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    import matplotlib.pyplot as plt

    xk = np.array([0, 1, 2, 3, 4, 5], dtype=float)
    yk = np.sin(xk)
    xs = np.linspace(0, 5, 300)
    ys = cubic_spline(xk, yk, xs)

    plt.plot(xk, yk, 'o', label='Knots')
    plt.plot(xs, ys, '-', label='Natural cubic spline')
    plt.plot(xs, np.sin(xs), '--', label='sin(x) exact')
    plt.legend()
    plt.title("Cubic Spline Self-Test")
    plt.show()
