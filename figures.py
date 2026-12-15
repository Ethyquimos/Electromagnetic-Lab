# -*- coding: utf-8 -*-
"""Plotly figure builders: 2D field maps, analysis charts, comparison charts."""
import math

import numpy as np
import plotly.graph_objects as go

from . import physics as ph
from .palette import BORDER, CYAN, ELECTRIC, FONT, GRAY, NAVY, SLATE

# ILLUSTRATIVE proportions of the coaxial outer layers relative to b (not part of the C' equation)
SHEATH_T = 0.10   # metallic sheath thickness = 0.10 b
JACKET_T = 0.22   # protective jacket thickness = 0.22 b


def _poly_ring(r_in, r_out, n=120):
    """SVG path of a ring (hole via opposite winding direction), in mm."""
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    outer = [(r_out * math.cos(a), r_out * math.sin(a)) for a in t]
    inner = [(r_in * math.cos(a), r_in * math.sin(a)) for a in t[::-1]]
    def sub(pts):
        return "M" + " L".join(f"{x:.5g},{y:.5g}" for x, y in pts) + " Z"
    return sub(outer) + " " + sub(inner)


def _arrow_head(fx, fy, i, size):
    """Two arrow-head segments at index i of a polyline (same units as the axes)."""
    j0, j1 = max(i - 2, 0), min(i + 2, len(fx) - 1)
    dx, dy = fx[j1] - fx[j0], fy[j1] - fy[j0]
    m = math.hypot(dx, dy)
    if m == 0:
        return [], []
    dx, dy = dx / m, dy / m
    tx, ty = fx[i], fy[i]
    xs, ys = [], []
    for s in (+1, -1):
        ang = math.radians(25) * s
        bx = -(dx * math.cos(ang) - dy * math.sin(ang))
        by = -(dx * math.sin(ang) + dy * math.cos(ang))
        xs += [tx + size * bx, tx, None]
        ys += [ty + size * by, ty, None]
    return xs, ys


def field_figure(model, p, show_pot=True, show_eq=True, show_field=True, show_arrows=True,
                 n_lines=16, height=540):
    """2D map: potential distribution (heatmap), equipotentials (contours), field lines + direction (arrows).

    Everything comes from the exact analytic solution of the ideal model (see core.physics)."""
    V = p["V"]
    fig = go.Figure()
    mm = 1e3

    if model == "parallel":
        r, D = p["r"], p["D"]
        hx, hy = ph.parallel_extent(r, D)
        xs, ys = np.linspace(-hx, hx, 260), np.linspace(-hy, hy, 190)
        X, Y = np.meshgrid(xs, ys)
        Z = ph.parallel_potential(X, Y, r, D, V)
        inside = (np.hypot(X + D / 2, Y) < r) | (np.hypot(X - D / 2, Y) < r)
        Z = np.where(inside, np.nan, np.clip(Z, -V / 2, V / 2))
        if show_pot:
            fig.add_trace(go.Heatmap(
                x=xs * mm, y=ys * mm, z=Z, zmin=-V / 2, zmax=V / 2, zsmooth="best",
                colorscale=[[0, "#8EA6C9"], [0.5, "#FFFFFF"], [1, "#6FA3FF"]],
                colorbar=dict(title="φ (V)", thickness=12, len=0.75, tickformat=".3s"),
                hovertemplate="x=%{x:.4g} mm<br>y=%{y:.4g} mm<br>φ=%{z:.4g} V<extra></extra>"))
        if show_eq:
            step = V / 12.0
            fig.add_trace(go.Contour(
                x=xs * mm, y=ys * mm, z=Z, showscale=False, hoverinfo="skip", connectgaps=False,
                contours=dict(coloring="none", start=-V / 2 + step / 2, end=V / 2 - step / 2, size=step),
                line=dict(color=ELECTRIC, width=1.3)))
        if show_field:
            ax, ay = [], []
            hxa, hya = [], []
            size = 0.05 * hy * mm
            for fx, fy, ia in ph.parallel_field_lines(r, D, n_lines):
                ax += list(fx * mm) + [None]
                ay += list(fy * mm) + [None]
                if show_arrows:
                    a, b = _arrow_head(fx * mm, fy * mm, ia, size)
                    hxa += a
                    hya += b
            fig.add_trace(go.Scatter(x=ax, y=ay, mode="lines", line=dict(color=NAVY, width=1.3),
                                     hoverinfo="skip", name="E-field lines"))
            if show_arrows:
                fig.add_trace(go.Scatter(x=hxa, y=hya, mode="lines", line=dict(color=NAVY, width=2),
                                         hoverinfo="skip"))
        for xc, col, sgn in ((-D / 2, ELECTRIC, "+"), (D / 2, NAVY, "−")):
            fig.add_shape(type="circle", x0=(xc - r) * mm, x1=(xc + r) * mm, y0=-r * mm, y1=r * mm,
                          fillcolor=col, line=dict(color=NAVY, width=1.5), layer="above")
            fig.add_annotation(x=xc * mm, y=0, text=f"<b>{sgn}</b>", showarrow=False,
                               font=dict(color="white", size=max(9, min(18, 220 * r / hx))))
        # dimensions D and r
        yd = -(r + 0.16 * hy) * mm
        fig.add_annotation(x=(D / 2) * mm, y=yd, ax=(-D / 2) * mm, ay=yd, xref="x", yref="y", axref="x", ayref="y",
                           showarrow=True, arrowhead=2, arrowsize=1, arrowwidth=1.3, arrowcolor=GRAY, text="")
        fig.add_annotation(x=(-D / 2) * mm, y=yd, ax=(D / 2) * mm, ay=yd, xref="x", yref="y", axref="x", ayref="y",
                           showarrow=True, arrowhead=2, arrowsize=1, arrowwidth=1.3, arrowcolor=GRAY, text="")
        fig.add_annotation(x=0, y=yd, yshift=-12, text=f"D = {D*mm:.4g} mm", showarrow=False,
                           font=dict(size=12, color=NAVY), bgcolor="rgba(255,255,255,.85)")
        fig.add_annotation(x=(-D / 2 - r * 0.7) * mm, y=(r * 0.7) * mm, ax=-D / 2 * mm, ay=0, axref="x", ayref="y",
                           showarrow=True, arrowhead=0, arrowcolor="white", arrowwidth=1.5, text="")
        fig.add_annotation(x=(-D / 2) * mm, y=(r) * mm, yshift=14, text=f"r = {r*mm:.4g} mm", showarrow=False,
                           font=dict(size=12, color=NAVY), bgcolor="rgba(255,255,255,.85)")
        rng_x, rng_y = hx, hy
    else:
        a, b = p["a"], p["b"]
        ts, tj = SHEATH_T * b, JACKET_T * b
        hx = 1.95 * b
        hy = (1 + SHEATH_T + JACKET_T) * b * 1.08
        xs, ys = np.linspace(-b * 1.02, b * 1.02, 240), np.linspace(-b * 1.02, b * 1.02, 240)
        X, Y = np.meshgrid(xs, ys)
        rho = np.hypot(X, Y)
        Z = np.where((rho < a) | (rho > b), np.nan, ph.coax_potential(rho, a, b, V))
        if show_pot:
            fig.add_trace(go.Heatmap(
                x=xs * mm, y=ys * mm, z=Z, zmin=0, zmax=V, zsmooth="best",
                colorscale=[[0, "#FFFFFF"], [1, "#6FA3FF"]],
                colorbar=dict(title="φ (V)", thickness=12, len=0.75, tickformat=".3s"),
                hovertemplate="x=%{x:.4g} mm<br>y=%{y:.4g} mm<br>φ=%{z:.4g} V<extra></extra>"))
        if show_eq:
            step = V / 10.0
            fig.add_trace(go.Contour(
                x=xs * mm, y=ys * mm, z=Z, showscale=False, hoverinfo="skip", connectgaps=False,
                contours=dict(coloring="none", start=step, end=V - step, size=step),
                line=dict(color=ELECTRIC, width=1.3)))
        if show_field:
            ax_, ay_, hxa, hya = [], [], [], []
            nl = max(8, int(n_lines) // 2 * 2)
            size = 0.12 * (b - a) * mm
            for k in range(nl):
                t = 2 * math.pi * k / nl
                fx = np.array([a * math.cos(t), b * math.cos(t)]) * mm
                fy = np.array([a * math.sin(t), b * math.sin(t)]) * mm
                ax_ += list(fx) + [None]
                ay_ += list(fy) + [None]
                if show_arrows:
                    mid_x, mid_y = (fx[0] + fx[1]) / 2, (fy[0] + fy[1]) / 2
                    ex, ey = math.cos(t), math.sin(t)
                    for s in (+1, -1):
                        ang = math.radians(25) * s
                        bx = -(ex * math.cos(ang) - ey * math.sin(ang))
                        by = -(ex * math.sin(ang) + ey * math.cos(ang))
                        hxa += [mid_x + size * bx, mid_x, None]
                        hya += [mid_y + size * by, mid_y, None]
            fig.add_trace(go.Scatter(x=ax_, y=ay_, mode="lines", line=dict(color=NAVY, width=1.3), hoverinfo="skip"))
            if show_arrows:
                fig.add_trace(go.Scatter(x=hxa, y=hya, mode="lines", line=dict(color=NAVY, width=2), hoverinfo="skip"))
        # metallic sheath and jacket (rings) + inner conductor
        fig.add_shape(type="path", path=_poly_ring(b * mm, (b + ts) * mm), fillcolor="#8A97AB",
                      line=dict(color=NAVY, width=1), layer="above")
        fig.add_shape(type="path", path=_poly_ring((b + ts) * mm, (b + ts + tj) * mm), fillcolor="#26334A",
                      line=dict(color=NAVY, width=1), layer="above")
        fig.add_shape(type="circle", x0=-a * mm, x1=a * mm, y0=-a * mm, y1=a * mm, fillcolor="#C98A4B",
                      line=dict(color=NAVY, width=1.5), layer="above")
        labels = [
            (a * 0.7071, a * 0.7071, 1.28 * b, 0.97 * b, "Inner conductor (radius a)"),
            (b * 0.5, -b * 0.5 * 0.7, 1.28 * b, 0.2 * b, f"Dielectric (εr = {p['er']:g})"),
            ((b + ts / 2) * 0.7071, -(b + ts / 2) * 0.7071, 1.28 * b, -0.45 * b, "Metallic sheath (b = inner radius)"),
            ((b + ts + tj / 2) * 0.7071, -(b + ts + tj / 2) * 0.7071, 1.28 * b, -1.0 * b, "Outer jacket (illustrative thickness)"),
        ]
        for tx, ty, lx, ly, txt in labels:
            fig.add_annotation(x=tx * mm, y=ty * mm, ax=lx * mm, ay=ly * mm, axref="x", ayref="y",
                               showarrow=True, arrowhead=0, arrowwidth=1, arrowcolor=GRAY,
                               text=txt, xanchor="left", font=dict(size=11, color=NAVY), align="left")
        # sizes a and b
        fig.add_annotation(x=a * mm, y=0, ax=0, ay=0, axref="x", ayref="y", showarrow=True, arrowhead=2,
                           arrowwidth=1.5, arrowcolor="white", text="")
        fig.add_annotation(x=a * mm / 2, y=0, yshift=9, text="a", showarrow=False, font=dict(size=12, color="white"))
        fig.add_annotation(x=0, y=0, ax=-b * 0.7071 * mm, ay=-b * 0.7071 * mm, axref="x", ayref="y", showarrow=False, text="")
        fig.add_annotation(x=-b * 0.7071 * mm, y=-b * 0.7071 * mm, ax=0, ay=0, axref="x", ayref="y", showarrow=True,
                           arrowhead=2, arrowwidth=1.2, arrowcolor=NAVY, text="")
        fig.add_annotation(x=-b * 0.35 * mm, y=-b * 0.35 * mm, xshift=-14, yshift=-6, text=f"b = {b*mm:.4g} mm",
                           showarrow=False, font=dict(size=12, color=NAVY), bgcolor="rgba(255,255,255,.8)")
        fig.add_annotation(x=a * mm * 0.5, y=0, yshift=-18, text=f"a = {a*mm:.4g} mm", showarrow=False,
                           font=dict(size=11, color="white"))
        rng_x, rng_y = hx, hy

    fig.update_layout(
        template="plotly_white", height=height, margin=dict(l=10, r=10, t=10, b=10), showlegend=False,
        font=dict(family=FONT), plot_bgcolor="white",
        xaxis=dict(title="x (mm)", range=[-rng_x * mm, rng_x * mm], zeroline=False, showgrid=False),
        yaxis=dict(title="y (mm)", range=[-rng_y * mm, rng_y * mm], zeroline=False, showgrid=False,
                   scaleanchor="x", scaleratio=1),
    )
    return fig


# --------------------------------------------------------------------------- grafik analisis
def _line(x, y, xt, yt, title, x0, y0):
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=x, y=y, mode="lines", name="Calculated", line=dict(color=ELECTRIC, width=3)))
    fig.add_trace(go.Scatter(x=[x0], y=[y0], mode="markers", name="Current parameters",
                             marker=dict(color=CYAN, size=12, line=dict(color=NAVY, width=2))))
    fig.update_layout(title=dict(text=title, font=dict(size=14)), xaxis_title=xt, yaxis_title=yt,
                      template="plotly_white", height=360, margin=dict(l=10, r=10, t=50, b=10),
                      font=dict(family=FONT), legend=dict(orientation="h", y=-0.22), hovermode="x unified")
    return fig


def analysis_figures(model, p):
    """Five analysis charts (tab title, figure, caption)."""
    par = model == "parallel"
    k_far = "D" if par else "b"
    k_rad = "r" if par else "a"
    n = 200

    def vary(key, arr):
        q = dict(p)
        q[key] = arr
        return q

    out = []
    if par:
        x = np.linspace(2.02 * p["r"], max(6 * p["D"], 4 * p["r"]), n)
        name, xt = "Centre-to-centre spacing D", "D (mm)"
    else:
        x = np.linspace(1.02 * p["a"], max(5 * p["b"], 2 * p["a"]), n)
        name, xt = "Sheath inner radius b", "b (mm)"
    y = ph.total_cap(model, vary(k_far, x)) * 1e9
    out.append(("Spacing / outer radius → C", _line(x * 1e3, y, xt, "Total C (nF)", f"{name} vs total capacitance",
                p[k_far] * 1e3, ph.total_cap(model, p) * 1e9),
                f"As {'D' if par else 'b'} increases, the argument of {'arccosh(D/2r)' if par else 'ln(b/a)'} grows, the denominator increases and C decreases "
                "(non-linear): the field must span a larger distance."))

    if par:
        hi, lo, xt, name = min(0.98 * p["D"] / 2, 6 * p["r"]), max(0.05 * p["r"], 1e-5), "r (mm)", "Conductor radius r"
    else:
        hi, lo, xt, name = min(0.98 * p["b"], 6 * p["a"]), max(0.05 * p["a"], 1e-5), "a (mm)", "Inner conductor radius a"
    if hi <= lo:
        hi = lo * 1.5
    x = np.linspace(lo, hi, n)
    y = ph.total_cap(model, vary(k_rad, x)) * 1e9
    out.append(("Conductor radius → C", _line(x * 1e3, y, xt, "Total C (nF)", f"{name} vs total capacitance",
                p[k_rad] * 1e3, ph.total_cap(model, p) * 1e9),
                f"A larger conductor reduces {'arccosh(D/2r)' if par else 'ln(b/a)'}, so C increases; the effective dielectric gap "
                "becomes narrower."))

    x = np.linspace(0.05 * p["L"], 2.0 * p["L"], n)
    y = ph.total_cap(model, vary("L", x)) * 1e9
    out.append(("Length → total C", _line(x / 1e3, y, "L (km)", "Total C (nF)", "Line length vs total capacitance",
                p["L"] / 1e3, ph.total_cap(model, p) * 1e9),
                "C = C′ × L and C′ is constant for a fixed geometry: the relation is linear."))

    x = np.linspace(1.0, max(2 * p["f"], 100.0), n)
    y = ph.charging_current(model, vary("f", x))
    out.append(("Frequency → Ic", _line(x, y, "f (Hz)", "Ic (A)", "Frequency vs charging current",
                p["f"], ph.charging_current(model, p)),
                "Ic = 2πfCV is proportional to f (capacitive reactance Xc = 1/2πfC decreases as f increases)."))

    x = np.linspace(0.0, 2 * p["V"], n)
    y = ph.charging_current(model, vary("V", x))
    out.append(("Voltage → Ic", _line(x / 1e3, y, "V (kV)", "Ic (A)", "Voltage vs charging current",
                p["V"] / 1e3, ph.charging_current(model, p)),
                "Ic is proportional to V for fixed C and f (linear model, no corona/dielectric loss)."))
    return out


# --------------------------------------------------------------------------- perbandingan
def compare_bars(title, ytitle, vals, texts):
    fig = go.Figure()
    fig.add_bar(x=["Parallel Wire", "Coaxial Cable"], y=vals, marker_color=[ELECTRIC, NAVY], text=texts, textposition="outside")
    fig.update_layout(title=dict(text=title, font=dict(size=14)), yaxis_title=ytitle, template="plotly_white", height=320,
                      margin=dict(l=10, r=10, t=50, b=10), font=dict(family=FONT))
    return fig


def compare_profiles(pp, pc):
    """Potential along the path between conductors for both geometries (V and geometry from the inputs)."""
    fig = go.Figure()
    # parallel wire: along the line joining the centres, x from -D/2 + r .. D/2 - r
    r, D, V = pp["r"], pp["D"], pp["V"]
    x = np.linspace(-D / 2 + r, D / 2 - r, 400)
    phi = ph.parallel_potential(x, np.zeros_like(x), r, D, V)
    s_par = (x - x[0]) / (x[-1] - x[0])
    fig.add_trace(go.Scatter(x=s_par, y=phi, name="Parallel Wire (V between conductors)", line=dict(color=ELECTRIC, width=3)))
    a, b = pc["a"], pc["b"]
    rho = np.linspace(a, b, 400)
    s_cox = (rho - a) / (b - a)
    fig.add_trace(go.Scatter(x=s_cox, y=ph.coax_potential(rho, a, b, pc["V"]) - pc["V"] / 2, name="Coaxial Cable (shifted by −V/2)",
                             line=dict(color=NAVY, width=3, dash="dash")))
    fig.update_layout(title=dict(text="Potential profile across the gap between conductors (normalised 0 → 1)", font=dict(size=14)),
                      xaxis_title="normalised position from the + conductor surface to the − conductor/sheath",
                      yaxis_title="φ (V)", template="plotly_white", height=340, margin=dict(l=10, r=10, t=50, b=10),
                      font=dict(family=FONT), legend=dict(orientation="h", y=-0.3))
    return fig
