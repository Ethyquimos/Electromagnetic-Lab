# -*- coding: utf-8 -*-
"""
Core physics (no Streamlit dependency). Everything in SI units.

The capacitance and charging-current formulas are IDENTICAL to the earlier versions:
  parallel wire : C' = pi*eps / arccosh(D / 2r)
  coaxial       : C' = 2*pi*eps / ln(b / a)
  C = C' * L ;  Xc = 1/(2*pi*f*C) ;  Ic = 2*pi*f*C*V

The field part (potential, field lines) is an EXACT ANALYTIC solution of the ideal model
(2D, infinitely long parallel cylindrical conductors, homogeneous dielectric), not a numerical approximation.
"""
import math
from functools import lru_cache

import numpy as np

EPS0 = 8.854e-12  # vacuum permittivity (F/m)


# --------------------------------------------------------------------------- capacitance
def cap_per_length(model, p):
    """Capacitance per unit length C' (F/m). Works with scalars and NumPy arrays."""
    eps = EPS0 * p["er"]
    if model == "parallel":
        return np.pi * eps / np.arccosh(p["D"] / (2.0 * p["r"]))
    return 2.0 * np.pi * eps / np.log(p["b"] / p["a"])


def total_cap(model, p):
    """Total capacitance C = C' x L (F)."""
    return cap_per_length(model, p) * p["L"]


def charging_current(model, p):
    """Charging current Ic = 2*pi*f*C*V (A)."""
    return 2.0 * np.pi * p["f"] * total_cap(model, p) * p["V"]


def reactance(model, p):
    """Capacitive reactance Xc = 1/(2*pi*f*C) (ohm)."""
    c = total_cap(model, p)
    return 1.0 / (2.0 * np.pi * p["f"] * c) if c > 0 else float("inf")


# --------------------------------------------------------------------------- validation
def validate(model, p):
    """Returns a list of error messages (empty if the geometry is valid)."""
    err = []
    if model == "parallel":
        if p["D"] <= 2 * p["r"]:
            err.append(f"Geometry condition not met: D must be greater than 2r "
                       f"(D = {p['D']*1e3:g} mm, 2r = {2*p['r']*1e3:g} mm). Otherwise the conductors "
                       "touch/overlap and arccosh(D/2r) is undefined.")
    else:
        if p["b"] <= p["a"]:
            err.append(f"Geometry condition not met: b must be greater than a "
                       f"(a = {p['a']*1e3:g} mm, b = {p['b']*1e3:g} mm). b is the INNER radius of the "
                       "outer conductor; if b ≤ a then ln(b/a) ≤ 0 and the capacitance has no physical meaning.")
    return err


# --------------------------------------------------------------------------- number formatting
def sci(x, unit="", digits=4):
    """Scientific notation, e.g. 6.0123e-12 F/m."""
    return f"{x:.{digits}e} {unit}".strip()


def eng(x, unit):
    """Format with SI prefixes (pF, nF, uF, mA, A, kA ...)."""
    if x == 0 or not np.isfinite(x):
        return f"{x} {unit}"
    prefixes = [(1e9, "G"), (1e6, "M"), (1e3, "k"), (1, ""), (1e-3, "m"),
                (1e-6, "µ"), (1e-9, "n"), (1e-12, "p"), (1e-15, "f")]
    for f, s in prefixes:
        if abs(x) >= f:
            return f"{x / f:.4g} {s}{unit}"
    return sci(x, unit)


# --------------------------------------------------------------------------- field: parallel wire
# Conductor 1 (+V/2) is centred at x = -D/2 and conductor 2 (-V/2) at x = +D/2.
# Equivalent to two line charges +lambda at x=-c and -lambda at x=+c, c = sqrt((D/2)^2 - r^2).
#   phi(x,y) = V / (4 arccosh(D/2r)) * ln( ((x-c)^2+y^2) / ((x+c)^2+y^2) )
def parallel_const(r, D, V):
    c = math.sqrt(D * D / 4.0 - r * r)
    K = V / (4.0 * math.acosh(D / (2.0 * r)))
    return c, K


def parallel_potential(X, Y, r, D, V):
    """Potential phi (V) on a NumPy grid (X, Y in metres)."""
    c, K = parallel_const(r, D, V)
    A = (X - c) ** 2 + Y ** 2
    B = (X + c) ** 2 + Y ** 2
    return K * (np.log(A) - np.log(B))


def parallel_efield(x, y, r, D, V):
    """Electric field components E = -grad(phi) (V/m) at point (x, y)."""
    c, K = parallel_const(r, D, V)
    a = (x - c) ** 2 + y ** 2
    b = (x + c) ** 2 + y ** 2
    ex = -K * (2 * (x - c) / a - 2 * (x + c) / b)
    ey = -K * (2 * y / a - 2 * y / b)
    return ex, ey


def parallel_extent(r, D):
    """Half width/height of the plotting window (m)."""
    return D + r, 0.6 * D + r


@lru_cache(maxsize=256)
def parallel_field_lines(r, D, n_lines=16, n_samp=500):
    """EXACT field lines of two opposite line charges.

    The field line leaving the +lambda charge at (-c,0) with launch angle beta is a circular arc
    through both line charges (-c,0) and (+c,0), centred at (0, y0) with y0 = -c*cot(beta).
    Equally spaced beta => equal flux per line (line density ~ field strength).

    Returns a tuple of (x, y, arrow_idx): x, y arrays (metres) and arrow_idx the middle index.
    """
    n_lines = max(4, int(n_lines) // 2 * 2)              # even count -> no beta = pi exactly
    c = math.sqrt(D * D / 4.0 - r * r)
    hx, hy = parallel_extent(r, D)
    out = []
    for k in range(n_lines):
        beta = 2.0 * math.pi * (k + 0.5) / n_lines
        y0 = -c / math.tan(beta)
        R = math.hypot(c, y0)
        ts = math.atan2(-y0, -c)
        te = math.atan2(-y0, c)
        tang = (-math.sin(ts), math.cos(ts))              # ccw direction at the start point
        ccw = tang[0] * math.cos(beta) + tang[1] * math.sin(beta) > 0
        sweep = (te - ts) % (2 * math.pi) if ccw else -((ts - te) % (2 * math.pi))
        th = ts + sweep * np.linspace(0.0, 1.0, n_samp)
        x, y = R * np.cos(th), y0 + R * np.sin(th)
        d1 = np.hypot(x + D / 2.0, y)
        d2 = np.hypot(x - D / 2.0, y)
        out_box = (np.abs(x) > hx) | (np.abs(y) > hy)
        # start point: first exit from conductor 1
        idx0 = np.nonzero(d1 >= r)[0]
        if idx0.size == 0:
            continue
        i0 = int(idx0[0])
        # end point: entering conductor 2 or leaving the window (whichever comes first)
        stop = np.nonzero((d2[i0:] <= r) | out_box[i0:])[0]
        i1 = i0 + (int(stop[0]) if stop.size else len(x) - 1 - i0)
        if i1 - i0 < 3:
            continue
        xs, ys = x[i0:i1 + 1], y[i0:i1 + 1]
        out.append((xs, ys, len(xs) // 2))
    return tuple(out)


# --------------------------------------------------------------------------- field: coaxial
def coax_potential(rho, a, b, V):
    """phi(rho) = V ln(b/rho) / ln(b/a), a <= rho <= b (V on the core, 0 on the sheath)."""
    return V * np.log(b / np.maximum(rho, 1e-300)) / math.log(b / a)


def coax_efield_magnitude(rho, a, b, V):
    """|E|(rho) = V / (rho ln(b/a)) (V/m)."""
    return V / (rho * math.log(b / a))
