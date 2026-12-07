"""
error_analysis.py

Error analysis for iterative numerical methods with known solutions.
Provides convergence order estimation, error plotting, and divergence
detection.

ECEN 4293 - Python with Numerical Methods

AI tools used: Claude (Anthropic) was used to assist with structuring
the convergence order estimation logic, generating test cases, and
drafting portions of the docstrings and code documentation.
"""

import numpy as np
import matplotlib.pyplot as plt


def error_analysis(true_solution, f, method_generator, stop_param,
                   *args, plot_error=False, plot_convergence=False,
                   title=None):
    """
    Analyze the error of an iterative numerical method.

    Parameters
    ----------
    true_solution : float
        The known true solution the method should converge toward.
    f : callable
        The mathematical function f(x) being analyzed.
    method_generator : generator callable
        A generator function implementing a numerical method that yields
        the current estimate after each iteration.
    stop_param : int or float
        If int: maximum number of iterations.
        If float: tolerance for |x_i - x_{i-1}|.
    *args
        Additional positional arguments passed to method_generator.
    plot_error : bool, optional
        If truthy, show log-linear plot of absolute error vs iteration.
        Default is False.
    plot_convergence : bool, optional
        If truthy, show convergence line plot of (x_{i-1}, x_i) pairs.
        Default is False.
    title : str or None, optional
        Optional label to prepend to plot titles. Default is None.

    Returns
    -------
    float
        Estimated order of convergence (slope of log-log error
        regression).

    Raises
    ------
    ArithmeticError
        If the method diverges (error increases over a sustained
        window of iterations).
    """
    # Create the generator, passing f and any extra args
    gen = method_generator(f, *args)

    iterates = []
    errors = []

    # Determine stopping behavior based on type of stop_param
    if isinstance(stop_param, int):
        max_iter = stop_param
        tol = None
    else:
        max_iter = 10000
        tol = float(stop_param)

    # Track consecutive error increases for divergence detection
    # AI-assisted: Claude suggested using a sliding window approach
    # to detect sustained error growth rather than a single-step check.
    diverge_limit = 15
    diverge_count = 0

    for i in range(max_iter):
        try:
            x_i = next(gen)
        except StopIteration:
            break

        # Guard against NaN / Inf from the method
        if not np.isfinite(x_i):
            raise ArithmeticError(
                f"Method produced non-finite value at iteration {i + 1}."
            )

        iterates.append(x_i)
        current_error = abs(x_i - true_solution)
        errors.append(current_error)

        # Divergence check
        if len(errors) > 1:
            if errors[-1] > errors[-2]:
                diverge_count += 1
            else:
                diverge_count = 0

            if diverge_count >= diverge_limit:
                raise ArithmeticError(
                    f"Method diverged after {i + 1} iterations. "
                    f"Error has been increasing for {diverge_limit} "
                    f"consecutive steps (current error: "
                    f"{errors[-1]:.6e})."
                )

        # Tolerance-based early stop
        if tol is not None and len(iterates) > 1:
            if abs(iterates[-1] - iterates[-2]) < tol:
                break

    if len(iterates) < 2:
        raise ArithmeticError(
            "Method produced fewer than 2 iterates; cannot analyze."
        )

    iterations = list(range(len(errors)))

    # ---- Absolute error plot (log-linear) ----
    if bool(plot_error):
        prefix = f"{title} - " if title else ""
        fig, ax = plt.subplots()
        ax.semilogy(iterations, errors, 'o-', markersize=4)
        ax.set_xlabel("Iteration Number")
        ax.set_ylabel("Absolute Error")
        ax.set_title(f"{prefix}Absolute Error vs. Iteration (Log-Linear Scale)")
        ax.grid(True, which="both", linestyle="--", alpha=0.5)
        plt.tight_layout()
        plt.show()

    # ---- Convergence plot: (x_{i-1}, x_i) ----
    if bool(plot_convergence):
        prefix = f"{title} - " if title else ""
        x_prev = iterates[:-1]
        x_curr = iterates[1:]
        fig, ax = plt.subplots()
        ax.plot(x_prev, x_curr, 'o-', markersize=4, label="Iterates")
        ax.set_xlabel("$x_{i-1}$ (Previous Iterate)")
        ax.set_ylabel("$x_{i}$ (Current Iterate)")
        ax.set_title(f"{prefix}Convergence Plot")
        ax.grid(True, linestyle="--", alpha=0.5)
        # Reference line y = x
        all_vals = list(x_prev) + list(x_curr)
        lo, hi = min(all_vals), max(all_vals)
        margin = 0.05 * (hi - lo) if hi != lo else 0.1
        ref = np.linspace(lo - margin, hi + margin, 100)
        ax.plot(ref, ref, 'k--', alpha=0.3, label="y = x")
        ax.legend()
        plt.tight_layout()
        plt.show()

    # ---- Estimate order of convergence ----
    # e_{i+1} ~ C * (e_i)^p  =>  log(e_{i+1}) = p*log(e_i) + log(C)
    # AI-assisted: Claude helped derive the log-log regression approach
    # for estimating convergence order from error sequences.
    errors_arr = np.array(errors)

    # Filter out near-zero errors to avoid log(0)
    valid_mask = errors_arr > 1e-15
    valid_errors = errors_arr[valid_mask]

    if len(valid_errors) < 3:
        return 1.0

    log_e_prev = np.log(valid_errors[:-1])
    log_e_curr = np.log(valid_errors[1:])

    coeffs = np.polyfit(log_e_prev, log_e_curr, 1)
    order = coeffs[0]

    return order


# ================================================================
# Generator-based numerical methods
# ================================================================

def newton_raphson(f, x0, df):
    """Generator for Newton-Raphson root finding: x_{i+1} = x_i - f/f'."""
    x = x0
    while True:
        fx = f(x)
        dfx = df(x)
        if dfx == 0:
            raise ArithmeticError(
                "Zero derivative encountered in Newton-Raphson."
            )
        x = x - fx / dfx
        yield x


def bisection(f, a, b):
    """Generator for bisection root finding on interval [a, b]."""
    if f(a) * f(b) > 0:
        raise ValueError(
            "f(a) and f(b) must have opposite signs for bisection."
        )
    while True:
        mid = (a + b) / 2.0
        yield mid
        if f(a) * f(mid) < 0:
            b = mid
        elif f(mid) * f(b) < 0:
            a = mid
        else:
            return


def fixed_point(f, x0):
    """Generator for fixed-point iteration x_{i+1} = g(x_i)."""
    x = x0
    while True:
        x = f(x)
        yield x


def secant(f, x0, x1):
    """Generator for the secant method for root finding."""
    x_prev = x0
    x_curr = x1
    while True:
        f_prev = f(x_prev)
        f_curr = f(x_curr)
        denom = f_curr - f_prev
        if denom == 0:
            # Method has converged or stalled; stop iteration
            return
        x_next = x_curr - f_curr * (x_curr - x_prev) / denom
        yield x_next
        x_prev = x_curr
        x_curr = x_next


# ================================================================
# Test program
# ================================================================

if __name__ == "__main__":

    # ----------------------------------------------------------
    # TEST 1: Newton-Raphson  (expected order ~ 2)
    # ----------------------------------------------------------
    print("=" * 60)
    print("TEST 1: Newton-Raphson on f(x) = x^2 - 2")
    print("  True root = sqrt(2), expected order ~ 2")
    print("=" * 60)

    f1 = lambda x: x**2 - 2
    df1 = lambda x: 2 * x
    true1 = np.sqrt(2)

    order1 = error_analysis(
        true1, f1, newton_raphson, 50,
        1.0, df1,
        plot_error=True, plot_convergence=True,
        title="Test 1: Newton-Raphson"
    )
    print(f"  Estimated order: {order1:.4f}\n")

    # ----------------------------------------------------------
    # TEST 2: Bisection  (expected order ~ 1)
    # ----------------------------------------------------------
    print("=" * 60)
    print("TEST 2: Bisection on f(x) = x^3 - x - 1")
    print("  True root ~ 1.3247, expected order ~ 1")
    print("=" * 60)

    f2 = lambda x: x**3 - x - 1
    true2 = 1.3247179572447460

    order2 = error_analysis(
        true2, f2, bisection, 50,
        1.0, 2.0,
        plot_error=True, plot_convergence=True,
        title="Test 2: Bisection"
    )
    print(f"  Estimated order: {order2:.4f}\n")

    # ----------------------------------------------------------
    # TEST 3: Fixed-point  (expected order ~ 1)
    # ----------------------------------------------------------
    print("=" * 60)
    print("TEST 3: Fixed-point g(x) = cos(x)")
    print("  True fixed point ~ 0.7391, expected order ~ 1")
    print("=" * 60)

    g3 = lambda x: np.cos(x)
    true3 = 0.7390851332151607

    order3 = error_analysis(
        true3, g3, fixed_point, 100,
        0.5,
        plot_error=True, plot_convergence=True,
        title="Test 3: Fixed-Point"
    )
    print(f"  Estimated order: {order3:.4f}\n")

    # ----------------------------------------------------------
    # TEST 4: Secant method  (expected order ~ 1.618)
    # ----------------------------------------------------------
    print("=" * 60)
    print("TEST 4: Secant method on f(x) = x^2 - 2")
    print("  True root = sqrt(2), expected order ~ 1.618")
    print("=" * 60)

    order4 = error_analysis(
        true1, f1, secant, 50,
        1.0, 2.0,
        plot_error=True, plot_convergence=True,
        title="Test 4: Secant"
    )
    print(f"  Estimated order: {order4:.4f}\n")

    # ----------------------------------------------------------
    # TEST 5: Divergence detection
    # ----------------------------------------------------------
    print("=" * 60)
    print("TEST 5: Divergence detection")
    print("  Newton-Raphson on f(x) = x^2 + 1 (no real root)")
    print("=" * 60)

    f5 = lambda x: x**2 + 1
    df5 = lambda x: 2 * x

    try:
        error_analysis(
            0.0, f5, newton_raphson, 200,
            1.0, df5,
            plot_error=False, plot_convergence=False
        )
        print("  FAIL: Should have raised ArithmeticError!")
    except ArithmeticError as e:
        print(f"  PASS: Caught divergence -> {e}")
    print()

    # ----------------------------------------------------------
    # TEST 6: Tolerance-based stopping
    # ----------------------------------------------------------
    print("=" * 60)
    print("TEST 6: Newton-Raphson on f(x) = e^x - 3x (tol=1e-12)")
    print("  True root ~ 1.5121, expected order ~ 2")
    print("=" * 60)

    f6 = lambda x: np.exp(x) - 3 * x
    df6 = lambda x: np.exp(x) - 3
    true6 = 1.5121345516578424

    order6 = error_analysis(
        true6, f6, newton_raphson, 1e-12,
        2.0, df6,
        plot_error=True, plot_convergence=False,
        title="Test 6: Newton-Raphson (tol)"
    )
    print(f"  Estimated order: {order6:.4f}\n")

    # ----------------------------------------------------------
    # TEST 7: No plots (both flags False)
    # ----------------------------------------------------------
    print("=" * 60)
    print("TEST 7: No plots (plot_error=False, plot_convergence=False)")
    print("=" * 60)

    order7 = error_analysis(
        true1, f1, newton_raphson, 30,
        1.5, df1,
        plot_error=False, plot_convergence=False
    )
    print(f"  Estimated order: {order7:.4f}")
    print("  PASS: No plots displayed.\n")

    print("=" * 60)
    print("All tests complete.")
    print("=" * 60)
