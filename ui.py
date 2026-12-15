# -*- coding: utf-8 -*-
"""Shared UI components: cards, inputs, result views, the 3D component, calculation steps."""
import math
from pathlib import Path

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from . import figures as fg
from . import physics as ph
from .palette import NAVY

# ----------------------------------------------------------------------------- 3D component (Three.js)
_COMP_DIR = Path(__file__).resolve().parent.parent / "components" / "em_viz"
_viz = components.declare_component("em_viz", path=str(_COMP_DIR))


def html_frame(html, height):
    """Embed a self-contained HTML document. Uses st.iframe (current API); falls back to the older
    components.html (deprecated, removed in newer Streamlit) on versions that do not have st.iframe."""
    if hasattr(st, "iframe"):
        st.iframe(html, height=height)
    else:
        components.html(html, height=height)


def viz3d(state, key, height=520, show_labels=True):
    """Shows the 3D model. 'state' is sent as args to the component; the iframe stays alive across reruns
    so parameter changes are animated (tweened) in the browser."""
    return _viz(state=state, height=height, showLabels=show_labels, key=key, default=None)


# ----------------------------------------------------------------------------- basic elements
def card(label, value, sub="", accent=False):
    cls = "card accent" if accent else "card"
    return f'<div class="{cls}"><div class="lbl">{label}</div><div class="val">{value}</div><div class="sub">{sub}</div></div>'


def page_header(title, sub=""):
    st.markdown(f'<div class="pagehead"><div class="crumb">Electromagnetic Lab</div><div class="ttl">{title}</div>'
                + (f'<div class="sub">{sub}</div>' if sub else "") + "</div>", unsafe_allow_html=True)


def section(n, title):
    st.markdown(f'<div class="sec"><span>{n}</span>{title}</div>', unsafe_allow_html=True)


def navigate(page):
    st.session_state["nav"] = page


# ----------------------------------------------------------------------------- input
DEFAULTS = {
    "parallel": dict(r=10.0, D=1000.0, er=1.0006, L=10.0, V=110000.0, f=50.0),
    "coaxial": dict(a=5.0, b=15.0, er=2.3, L=5.0, V=20000.0, f=50.0),
}
# key -> (label, min, max, step, format)
SPEC = {
    "r": ("Conductor radius r (mm)", 0.01, 1000.0, 0.5, "%.3f"),
    "D": ("Centre-to-centre spacing D (mm)", 0.1, 100000.0, 10.0, "%.3f"),
    "a": ("Inner conductor radius a (mm)", 0.01, 1000.0, 0.5, "%.3f"),
    "b": ("Inner radius of outer conductor b (mm)", 0.02, 2000.0, 0.5, "%.3f"),
    "er": ("Relative permittivity εr", 1.0, 100.0, 0.1, "%.4f"),
    "L": ("Length L (km)", 0.001, 10000.0, 1.0, "%.3f"),
    "V": ("Voltage between conductors V (V)", 0.0, 2e6, 1000.0, "%.1f"),
    "f": ("Frequency f (Hz)", 0.1, 100000.0, 10.0, "%.2f"),
}
ORDER = {"parallel": ["r", "D", "er", "L", "V", "f"], "coaxial": ["a", "b", "er", "L", "V", "f"]}
VIEW_DEFAULTS = dict(t_pot=True, t_eq=True, t_field=True, t_arrows=True, n=16, cut=True, labels=True)


def reset_inputs(prefix, model):
    """Reset-button callback: restore parameters and view options to their defaults."""
    for k, v in DEFAULTS[model].items():
        st.session_state[f"{prefix}_{k}"] = v
    for k, v in VIEW_DEFAULTS.items():
        st.session_state[f"{prefix}_{k}"] = v


def model_inputs(model, prefix, lock=(), keys=None, defaults=None):
    """Vertical inputs (control panel). Widget key: f'{prefix}_{param}'. mm->m and km->m conversion happens here.
    Returns (p_SI, None)."""
    keys = keys or ORDER[model]
    dflt = dict(DEFAULTS[model], **(defaults or {}))
    vals = {}
    for k in keys:
        label, lo, hi, step, fmt = SPEC[k]
        wk = f"{prefix}_{k}"
        st.session_state.setdefault(wk, dflt[k])
        vals[k] = st.number_input(label, lo, hi, step=step, key=wk, format=fmt, disabled=k in lock)
    p = {}
    for k, v in vals.items():
        p[k] = v / 1e3 if k in ("r", "D", "a", "b") else (v * 1e3 if k == "L" else v)
    return p, None


def check_inputs(model, p):
    return ph.validate(model, p)


# ----------------------------------------------------------------------------- results
def result_cards(model, p, container=None):
    cpl, ct, ic, xc = ph.cap_per_length(model, p), ph.total_cap(model, p), ph.charging_current(model, p), ph.reactance(model, p)
    host = container or st
    c = host.columns(4)
    c[0].markdown(card("C′ per unit length", ph.eng(cpl, "F/m"), ph.sci(cpl, "F/m")), unsafe_allow_html=True)
    c[1].markdown(card("Total C", ph.eng(ct, "F"), ph.sci(ct, "F")), unsafe_allow_html=True)
    c[2].markdown(card("Charging current Ic", ph.eng(ic, "A"), ph.sci(ic, "A"), accent=True), unsafe_allow_html=True)
    c[3].markdown(card("Capacitive reactance Xc", ph.eng(xc, "Ω"), "Xc = 1 / (2πfC)"), unsafe_allow_html=True)
    return cpl, ct, ic, xc


def tex(x, digits=4):
    """Number -> LaTeX scientific notation."""
    if x == 0 or not math.isfinite(x):
        return str(x)
    m, e = f"{x:.{digits}e}".split("e")
    return rf"{m}\times10^{{{int(e)}}}"


def calc_steps(model, p):
    """Calculation steps with numeric substitution (LaTeX)."""
    eps = ph.EPS0 * p["er"]
    cpl, ct, ic, xc = ph.cap_per_length(model, p), ph.total_cap(model, p), ph.charging_current(model, p), ph.reactance(model, p)
    s = [("Dielectric permittivity",
          rf"\varepsilon=\varepsilon_0\varepsilon_r=(8.854\times10^{{-12}})({p['er']:g})={tex(eps)}\ \mathrm{{F/m}}")]
    if model == "parallel":
        x = p["D"] / (2 * p["r"])
        s += [("Geometry ratio", rf"\frac{{D}}{{2r}}=\frac{{{p['D']*1e3:g}}}{{2({p['r']*1e3:g})}}={x:.6g}"),
              ("Geometry function", rf"\cosh^{{-1}}\!\left(\frac{{D}}{{2r}}\right)=\cosh^{{-1}}({x:.6g})={math.acosh(x):.6g}"),
              ("Capacitance per unit length",
               rf"C'=\frac{{\pi\varepsilon}}{{\cosh^{{-1}}(D/2r)}}=\frac{{\pi({tex(eps)})}}{{{math.acosh(x):.6g}}}={tex(cpl)}\ \mathrm{{F/m}}")]
    else:
        x = p["b"] / p["a"]
        s += [("Geometry ratio", rf"\frac{{b}}{{a}}=\frac{{{p['b']*1e3:g}}}{{{p['a']*1e3:g}}}={x:.6g}"),
              ("Geometry function", rf"\ln\!\left(\frac{{b}}{{a}}\right)=\ln({x:.6g})={math.log(x):.6g}"),
              ("Capacitance per unit length",
               rf"C'=\frac{{2\pi\varepsilon}}{{\ln(b/a)}}=\frac{{2\pi({tex(eps)})}}{{{math.log(x):.6g}}}={tex(cpl)}\ \mathrm{{F/m}}")]
    s += [("Total capacitance", rf"C=C'L=({tex(cpl)})({p['L']:g})={tex(ct)}\ \mathrm{{F}}"),
          ("Capacitive reactance", rf"X_C=\frac{{1}}{{2\pi fC}}=\frac{{1}}{{2\pi({p['f']:g})({tex(ct)})}}={tex(xc)}\ \Omega"),
          ("Charging current", rf"I_c=2\pi fCV=2\pi({p['f']:g})({tex(ct)})({p['V']:g})={tex(ic)}\ \mathrm{{A}}")]
    if model == "coaxial":
        s.append(("Radial potential (used for the field map)", r"V(\rho)=V\,\frac{\ln(b/\rho)}{\ln(b/a)},\quad a\le\rho\le b"))
    return s


def result_table(model, p, cpl, ct, ic, xc):
    if model == "parallel":
        geo = [("Conductor radius r", f"{p['r']*1e3:g} mm"), ("Centre-to-centre spacing D", f"{p['D']*1e3:g} mm"),
               ("D / 2r", f"{p['D']/(2*p['r']):.5g}"), ("arccosh(D/2r)", f"{math.acosh(p['D']/(2*p['r'])):.6g}")]
    else:
        geo = [("Inner conductor radius a", f"{p['a']*1e3:g} mm"), ("Inner radius of outer conductor b", f"{p['b']*1e3:g} mm"),
               ("b / a", f"{p['b']/p['a']:.5g}"), ("ln(b/a)", f"{math.log(p['b']/p['a']):.6g}")]
    params = geo + [("Relative permittivity εr", f"{p['er']:g}"), ("ε = ε0·εr", ph.sci(ph.EPS0 * p["er"], "F/m")),
                    ("Length L", f"{p['L']/1e3:g} km"), ("Voltage V", f"{p['V']:g} V"), ("Frequency f", f"{p['f']:g} Hz")]
    results = [("C′", ph.sci(cpl, "F/m")), ("Total C", ph.sci(ct, "F")), ("Xc = 1/(2πfC)", ph.sci(xc, "Ω")), ("Ic = 2πfCV", ph.sci(ic, "A"))]
    c1, c2 = st.columns([1.35, 1])
    with c1:
        st.markdown('<div class="minilbl">Parameters and derived quantities</div>', unsafe_allow_html=True)
        st.dataframe(pd.DataFrame(params, columns=["Quantity", "Value"]), hide_index=True)
    with c2:
        st.markdown('<div class="minilbl">Results (SI)</div>', unsafe_allow_html=True)
        st.dataframe(pd.DataFrame(results, columns=["Quantity", "Value"]), hide_index=True)


def model_expander(model):
    with st.expander("Model, equations, and assumptions", expanded=False):
        st.markdown("With ε = ε₀·εr and ε₀ = 8.854 × 10⁻¹² F/m; all calculations are in SI units.")
        if model == "parallel":
            st.latex(r"C' = \frac{\pi\varepsilon}{\cosh^{-1}\!\left(\dfrac{D}{2r}\right)}\ \text{(F/m)},\quad D>2r")
        else:
            st.latex(r"C' = \frac{2\pi\varepsilon}{\ln(b/a)}\ \text{(F/m)},\quad b>a")
        st.latex(r"C = C'\,L,\qquad X_C=\frac{1}{2\pi f C},\qquad I_c = 2\pi f\,C\,V")
        common = (
            "- The results are an **analytic simulation of an ideal model**, not an experimental measurement.\n"
            "- Long straight cylindrical conductors, treated as perfect conductors; end effects are neglected.\n"
            "- Homogeneous, isotropic, linear, lossless dielectric; no corona.\n"
            "- C is assumed independent of f and V; Ic is computed from a sinusoidal rms voltage.\n"
            "- The field map, equipotentials and potential are the **exact analytic solution of this ideal model** (not a numerical approximation).\n")
        if model == "parallel":
            extra = (
                "- **Voltage definition:** V is the voltage BETWEEN the two conductors (+V/2 and −V/2). It is not a phase-to-neutral voltage; for a real "
                "three-phase line, the relation between the two and the capacitance to neutral need a separate model.\n"
                "- Two identical conductors; ground, shield wires and other phases are not modelled.\n"
                "- The arccosh equation is exact for two parallel cylinders; for D ≫ r it approaches C′ ≈ πε / ln(D/r).\n"
                "- The field map uses two equivalent line charges at x = ∓√((D/2)² − r²); field lines are circular arcs through both line charges.\n")
        else:
            extra = (
                "- **Radius definition:** b is the radius of the INNER surface of the outer conductor (metallic sheath), not the radius of the outer protective jacket. "
                "The sheath and jacket drawn here only illustrate the cable construction and do not appear in the C′ equation.\n"
                "- V is the voltage between the inner conductor and the sheath.\n"
                "- The coaxial model is a simplified ideal geometry. The ground is not automatically the dielectric in the coaxial capacitance equation; "
                "the dielectric is the insulation layer between a and b.\n"
                "- Cable length is much larger than b, so the field is purely radial (end effects neglected).\n")
        st.markdown(common + extra)


def show_errors(err, container=None):
    host = container or st
    for e in err:
        host.error(e)
    return bool(err)


@st.cache_data(show_spinner=False, max_entries=64)
def cached_field(model, items, opts):
    """Cache the field figure so interactions (toggles, tabs) do not recompute it."""
    return fg.field_figure(model, dict(items), *opts)


def field_for(model, p, show_pot, show_eq, show_field, show_arrows, n_lines, height=540):
    items = tuple(sorted((k, float(v)) for k, v in p.items() if k in ("r", "D", "a", "b", "V", "er")))
    return cached_field(model, items, (bool(show_pot), bool(show_eq), bool(show_field), bool(show_arrows), int(n_lines), int(height)))


def warm_up():
    """Warm the default caches (real work done while the first session loads)."""
    for model in ("parallel", "coaxial"):
        d = DEFAULTS[model]
        p = {k: (v / 1e3 if k in ("r", "D", "a", "b") else v) for k, v in d.items()}
        field_for(model, p, True, True, True, True, 16)
