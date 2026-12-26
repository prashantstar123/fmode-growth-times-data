"""Pure-NumPy shape-preserving PCHIP and not-a-knot cubic-spline interpolation."""
from __future__ import annotations

import numpy as np


def _pchip_end_slope(h0: float, h1: float, m0: float, m1: float) -> float:
    d = ((2.0 * h0 + h1) * m0 - h0 * m1) / (h0 + h1)
    if np.sign(d) != np.sign(m0):
        return 0.0
    if (np.sign(m0) != np.sign(m1)) and (abs(d) > abs(3.0 * m0)):
        return 3.0 * m0
    return float(d)


def pchip_interpolate(x, y, xq) -> np.ndarray:
    """Evaluate the Fritsch-Carlson PCHIP interpolant matching SciPy's PchipInterpolator."""
    xs = np.asarray(x, dtype=float)
    ys = np.asarray(y, dtype=float)
    xq_arr = np.asarray(xq, dtype=float)
    n = len(xs)
    if n < 2 or not np.all(np.diff(xs) > 0):
        raise ValueError("x must be strictly increasing with at least two points")

    h = np.diff(xs)
    mk = np.diff(ys) / h
    if n == 2:
        d = np.array([mk[0], mk[0]], dtype=float)
    else:
        d = np.zeros(n, dtype=float)
        for k in range(1, n - 1):
            if mk[k - 1] * mk[k] > 0.0:
                w1 = 2.0 * h[k] + h[k - 1]
                w2 = h[k] + 2.0 * h[k - 1]
                d[k] = (w1 + w2) / (w1 / mk[k - 1] + w2 / mk[k])
        d[0] = _pchip_end_slope(h[0], h[1], mk[0], mk[1])
        d[-1] = _pchip_end_slope(h[-1], h[-2], mk[-1], mk[-2])

    idx = np.clip(np.searchsorted(xs, xq_arr, side="right") - 1, 0, n - 2)
    hi = h[idx]
    t = (xq_arr - xs[idx]) / hi
    h00 = (2.0 * t - 3.0) * t * t + 1.0
    h10 = ((t - 2.0) * t + 1.0) * t
    h01 = (-2.0 * t + 3.0) * t * t
    h11 = (t - 1.0) * t * t
    return h00 * ys[idx] + h10 * hi * d[idx] + h01 * ys[idx + 1] + h11 * hi * d[idx + 1]


def cubic_spline_not_a_knot(x, y, xq) -> np.ndarray:
    """Evaluate the not-a-knot cubic spline matching SciPy's CubicSpline."""
    xs = np.asarray(x, dtype=float)
    ys = np.asarray(y, dtype=float)
    xq_arr = np.asarray(xq, dtype=float)
    n = len(xs)
    if n < 4 or not np.all(np.diff(xs) > 0):
        raise ValueError("x must be strictly increasing with at least four points")

    h = np.diff(xs)
    delta = np.diff(ys) / h

    a = np.zeros((n, n), dtype=float)
    b = np.zeros(n, dtype=float)

    # Not-a-knot at x[1]: third derivative continuity d_0 = d_1
    a[0, 0] = h[1] * h[1]
    a[0, 1] = h[1] * h[1] - h[0] * h[0]
    a[0, 2] = -h[0] * h[0]
    b[0] = 2.0 * (h[1] * h[1] * delta[0] - h[0] * h[0] * delta[1])

    # Second-derivative continuity at interior knots x[1 .. n-2]
    for i in range(1, n - 1):
        a[i, i - 1] = h[i]
        a[i, i] = 2.0 * (h[i - 1] + h[i])
        a[i, i + 1] = h[i - 1]
        b[i] = 3.0 * (h[i] * delta[i - 1] + h[i - 1] * delta[i])

    # Not-a-knot at x[n-2]: third derivative continuity d_{n-3} = d_{n-2}
    a[n - 1, n - 3] = h[n - 2] * h[n - 2]
    a[n - 1, n - 2] = h[n - 2] * h[n - 2] - h[n - 3] * h[n - 3]
    a[n - 1, n - 1] = -h[n - 3] * h[n - 3]
    b[n - 1] = 2.0 * (
        h[n - 2] * h[n - 2] * delta[n - 3] - h[n - 3] * h[n - 3] * delta[n - 2]
    )

    s = np.linalg.solve(a, b)
    c = (3.0 * delta - 2.0 * s[:-1] - s[1:]) / h
    d = (s[:-1] + s[1:] - 2.0 * delta) / (h * h)

    idx = np.clip(np.searchsorted(xs, xq_arr, side="right") - 1, 0, n - 2)
    u = xq_arr - xs[idx]
    return ys[idx] + u * (s[idx] + u * (c[idx] + u * d[idx]))
