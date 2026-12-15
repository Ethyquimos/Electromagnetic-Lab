# -*- coding: utf-8 -*-
"""
ELECTROMAGNETIC LAB - Interactive Electromagnetic Simulation Laboratory
Capacitance and charging-current simulation: Parallel Wire and Coaxial Cable.

Electromagnetic Fields final project (Hayt & Buck, Ch. 6) - Electrical Engineering Education, Faculty of Engineering, UNJ - Group 4
Run with:  streamlit run app.py
"""
import numpy as np
import pandas as pd
import streamlit as st

from core import figures as fg
from core import physics as ph
from core import ui
from core.chatbot import render_emi
from core.theme import inject_css, photo_doc, splash_html, thumb_coax, thumb_compare, thumb_parallel

st.set_page_config(page_title="Electromagnetic Lab", page_icon="⚡", layout="wide", initial_sidebar_state="expanded")
inject_css()

P_HOME, P_PAR, P_COX, P_CMP = "⌂  Home", "∥  Parallel Wire", "◎  Coaxial Cable", "⇄  Comparison"
PAGE_ORDER = [P_HOME, P_PAR, P_COX, P_CMP]
VIEWS = ["2D Simulation", "3D Model", "Calculation"]


# ----------------------------------------------------------------------------- loading screen (only while loading)
def boot():
    """The loading screen appears ONLY on the first session load, while the cache warm-up is really running.
    There is no artificial delay and it never appears when sliders/parameters change."""
    if st.session_state.get("booted"):
        return
    ph_splash = st.empty()
    ph_splash.markdown(splash_html(), unsafe_allow_html=True)
    ui.warm_up()
    st.session_state["booted"] = True
    ph_splash.empty()


def persist(keys):
    """Widgets that are not rendered in one run lose their state; rewrite it so view options are not lost."""
    for k in keys:
        if k in st.session_state:
            st.session_state[k] = st.session_state[k]


# ----------------------------------------------------------------------------- HOME
def page_home():
    c1, c2 = st.columns([1, 1.05], gap="large", vertical_alignment="center")
    with c1:
        st.markdown('<div class="hero-title">ELECTRO<b>MAGNETIC</b> LAB</div>'
                    '<div class="hero-sub">A digital laboratory for simulating the capacitance and electromagnetic behaviour of '
                    'transmission lines: electric field, potential and charging current for parallel wires and coaxial cables.</div>'
                    '<div class="chips"><span>Field &amp; equipotentials</span><span>Interactive 3D models</span>'
                    '<span>C, Ic, Xc calculation</span><span>EMI Assistant</span></div>', unsafe_allow_html=True)
    with c2:
        ui.viz3d({"model": "hero"}, key="hero3d", height=340, show_labels=False)

    st.markdown('<div class="sec"><span>i</span>Know the two systems</div>', unsafe_allow_html=True)

    def feature(col, kind, svg, title, desc, points, btn, target, key):
        with col:
            with st.container(border=True):
                ui.html_frame(photo_doc(kind, svg), height=262)
                items = "".join(f"<li>{t}</li>" for t in points)
                st.markdown(f'<div class="fcard"><div class="ct">{title}</div><div class="cd">{desc}</div>'
                            f'<ul class="pts">{items}</ul></div>', unsafe_allow_html=True)
                st.button(btn, key=key, on_click=ui.navigate, args=(target,))

    r = st.columns(2, gap="medium")
    feature(r[0], "parallel", thumb_parallel(), "Parallel Wire",
            "Two separate conductors run side by side, insulated from each other by air. Typical of overhead lines.",
            ["Two conductors, radius r, centre spacing D", "Electric field spreads through the surrounding space",
             "C′ = πε / arccosh(D/2r)"],
            "Open Parallel Wire simulation", P_PAR, "home_par")
    feature(r[1], "coaxial", thumb_coax(), "Coaxial Cable",
            "One conductor sits inside another, separated by an insulating dielectric. Typical of underground cables.",
            ["Inner conductor (a), dielectric, metallic sheath (b), outer jacket", "Electric field is radial and confined to the dielectric",
             "C′ = 2πε / ln(b/a)"],
            "Open Coaxial Cable simulation", P_COX, "home_cox")
    st.write("")
    with st.container(border=True):
        a, b = st.columns([1, 3.2], vertical_alignment="center")
        a.markdown(f'<div class="thumb" style="background:#F4F6FA;border-radius:12px">{thumb_compare()}</div>', unsafe_allow_html=True)
        with b:
            st.markdown('<div class="fcard"><div class="ct">Comparison</div><div class="cd" style="min-height:0">'
                        'Compare both geometries side by side: C′, total C, Ic, Xc, field and potential distribution, '
                        'with options to equalise εr and conductor radius for a fair comparison.</div></div>', unsafe_allow_html=True)
            st.button("Open Comparison", key="home_cmp", on_click=ui.navigate, args=(P_CMP,))
    st.caption("Photos: Wikimedia Commons (open licences), loaded online; put your own pictures in the assets/ folder to replace them.")


# ----------------------------------------------------------------------------- SIMULATION PAGES (shared)
def sim_page(model):
    par = model == "parallel"
    prefix = "par" if par else "cox"
    ui_keys = [f"{prefix}_{k}" for k in ui.VIEW_DEFAULTS] + [f"{prefix}_view"]
    persist(ui_keys)
    for k, v in ui.VIEW_DEFAULTS.items():
        st.session_state.setdefault(f"{prefix}_{k}", v)

    ui.page_header("Parallel Wire" if par else "Coaxial Cable",
                   "Two parallel cylindrical conductors · C′ = πε / arccosh(D/2r)" if par
                   else "Inner conductor and concentric sheath · C′ = 2πε / ln(b/a)")
    ui.model_expander(model)
    view = st.radio("View", VIEWS, horizontal=True, key=f"{prefix}_view", label_visibility="collapsed")
    top = st.container()
    left, right = st.columns([1, 2.4], gap="large")

    with left:
        with st.container(border=True):
            st.markdown('<div class="minilbl">Parameters</div>', unsafe_allow_html=True)
            p, _ = ui.model_inputs(model, prefix)
            st.button("Reset", key=f"{prefix}_reset", on_click=ui.reset_inputs, args=(prefix, model))
        with st.container(border=True):
            st.markdown('<div class="minilbl">Display</div>', unsafe_allow_html=True)
            if view == "2D Simulation":
                st.toggle("Potential distribution", key=f"{prefix}_t_pot")
                st.toggle("Equipotential lines", key=f"{prefix}_t_eq")
                st.toggle("Electric field lines", key=f"{prefix}_t_field")
                st.toggle("Field direction (arrows)", key=f"{prefix}_t_arrows")
                st.slider("Number of field lines", 8, 32, step=2, key=f"{prefix}_n")
            elif view == "3D Model":
                if not par:
                    st.toggle("Cross-section cutaway", key=f"{prefix}_cut")
                st.toggle("Component labels", key=f"{prefix}_labels")
                st.caption("Drag to rotate, scroll/pinch to zoom, right-click/two fingers to pan.")
            else:
                st.caption("Step-by-step calculation with numbers substituted, plus analysis charts.")

    err = ui.check_inputs(model, p)
    if err:
        ui.show_errors(err, top)
        st.stop()
    with top:
        cpl, ct, ic, xc = ui.result_cards(model, p)
    st.session_state["emi_ctx"] = {
        "page": "Parallel Wire" if par else "Coaxial Cable", "view": view,
        "parameters": ({"r_mm": p["r"] * 1e3, "D_mm": p["D"] * 1e3} if par else {"a_mm": p["a"] * 1e3, "b_mm": p["b"] * 1e3})
                     | {"eps_r": p["er"], "L_km": p["L"] / 1e3, "V_volt": p["V"], "f_Hz": p["f"]},
        "results": {"C_per_m_F/m": float(cpl), "C_total_F": float(ct), "Ic_A": float(ic), "Xc_ohm": float(xc)}}

    with right:
        if view == "2D Simulation":
            if par and p["D"] < 3 * p["r"]:
                st.warning("D is only slightly larger than 2r (conductors very close); the model is still valid, but C is very sensitive to D.")
            if p["V"] <= 0:
                st.info("V = 0 V, so there is no electric field to draw.")
            else:
                s = st.session_state
                fig = ui.field_for(model, p, s[f"{prefix}_t_pot"], s[f"{prefix}_t_eq"], s[f"{prefix}_t_field"],
                                   s[f"{prefix}_t_arrows"], s[f"{prefix}_n"])
                st.plotly_chart(fig)
                st.caption("Heatmap = potential φ (V); blue lines = equipotentials; navy lines with arrows = E-field lines (from + to −). "
                           "Exact analytic solution of the ideal model; geometry and values follow the parameters.")
        elif view == "3D Model":
            state = ({"model": "parallel", "r": p["r"] * 1e3, "D": p["D"] * 1e3, "Lkm": p["L"] / 1e3, "er": p["er"]} if par else
                     {"model": "coaxial", "a": p["a"] * 1e3, "b": p["b"] * 1e3, "Lkm": p["L"] / 1e3, "er": p["er"],
                      "cut": bool(st.session_state[f"{prefix}_cut"])})
            ui.viz3d(state, key=f"{prefix}_viz3d", height=540, show_labels=bool(st.session_state[f"{prefix}_labels"]))
        else:
            ui.section(1, "Calculation steps")
            for title, latex in ui.calc_steps(model, p):
                st.caption(title)
                st.latex(latex)
            ui.section(2, "Details")
            ui.result_table(model, p, cpl, ct, ic, xc)
            ui.section(3, "Analysis charts")
            figs = fg.analysis_figures(model, p)
            for tab, (name, fig, cap) in zip(st.tabs([f[0] for f in figs]), figs):
                with tab:
                    st.plotly_chart(fig)
                    st.caption(cap)


# ----------------------------------------------------------------------------- COMPARISON
def page_compare():
    ui.page_header("Comparison", "Parallel Wire vs Coaxial Cable with the same L, V and f")
    persist(["cmp_sync_er", "cmp_sync_r", "cmp_L", "cmp_V", "cmp_f"])
    with st.expander("Assumptions and how to compare fairly", expanded=False):
        st.markdown(
            "- Both are ideal analytic models (not measurements): homogeneous lossless dielectric, end effects neglected.\n"
            "- **Voltage definition:** V for the parallel wire is the voltage between the two conductors; for the coaxial cable it is the voltage from the "
            "inner conductor to the sheath. In this comparison V, L and f are set equal so the results are comparable.\n"
            "- The **Equalise εr** and **Equalise radius (a = r)** options isolate the effect of geometry. Without them, the difference in results "
            "combines geometry and dielectric material.\n"
            "- b is the inner radius of the outer conductor, not the radius of the protective jacket.\n"
            "- The conclusion only applies to the values entered; no configuration is always larger.")

    ui.section(1, "Parameters")
    with st.container(border=True):
        st.markdown('<div class="minilbl">Shared parameters and fairness options</div>', unsafe_allow_html=True)
        c = st.columns(5)
        for col, k, dflt in ((c[0], "L", 5.0), (c[1], "V", 20000.0), (c[2], "f", 50.0)):
            label, lo, hi, step, fmt = ui.SPEC[k]
            st.session_state.setdefault(f"cmp_{k}", dflt)
            col.number_input(label, lo, hi, step=step, key=f"cmp_{k}", format=fmt)
        c[3].toggle("Equalise εr", key="cmp_sync_er", help="The coaxial cable uses the same εr as the parallel wire.")
        c[4].toggle("Equalise radius (a = r)", key="cmp_sync_r", help="The coaxial inner-conductor radius equals the parallel-wire radius.")
    s = st.session_state
    col1, col2 = st.columns(2, gap="medium")
    with col1:
        with st.container(border=True):
            st.markdown('<div class="minilbl">Parallel Wire</div>', unsafe_allow_html=True)
            pp, _ = ui.model_inputs("parallel", "cmpp", keys=["r", "D", "er"], defaults=dict(D=500.0))
    if s["cmp_sync_er"]:
        s["cmpc_er"] = s["cmpp_er"]
    if s["cmp_sync_r"]:
        s["cmpc_a"] = s["cmpp_r"]
    lock = tuple(k for k, f in (("er", s["cmp_sync_er"]), ("a", s["cmp_sync_r"])) if f)
    with col2:
        with st.container(border=True):
            st.markdown('<div class="minilbl">Coaxial Cable</div>', unsafe_allow_html=True)
            pc, _ = ui.model_inputs("coaxial", "cmpc", keys=["a", "b", "er"], lock=lock)
    L, V, f = s["cmp_L"] * 1e3, s["cmp_V"], s["cmp_f"]
    pp.update(L=L, V=V, f=f)
    pc.update(L=L, V=V, f=f)
    err = ph.validate("parallel", pp) + ph.validate("coaxial", pc)
    if err:
        ui.show_errors(err)
        st.stop()

    cp, cc = ph.cap_per_length("parallel", pp), ph.cap_per_length("coaxial", pc)
    tp, tc = ph.total_cap("parallel", pp), ph.total_cap("coaxial", pc)
    ip, ic = ph.charging_current("parallel", pp), ph.charging_current("coaxial", pc)
    xp, xc = ph.reactance("parallel", pp), ph.reactance("coaxial", pc)
    s["emi_ctx"] = {"page": "Comparison", "shared": {"L_km": L / 1e3, "V_volt": V, "f_Hz": f},
                    "parallel": {"r_mm": pp["r"] * 1e3, "D_mm": pp["D"] * 1e3, "eps_r": pp["er"], "C_total_F": float(tp), "Ic_A": float(ip), "Xc_ohm": float(xp)},
                    "coaxial": {"a_mm": pc["a"] * 1e3, "b_mm": pc["b"] * 1e3, "eps_r": pc["er"], "C_total_F": float(tc), "Ic_A": float(ic), "Xc_ohm": float(xc)}}

    ui.section(2, "Comparison results")
    for name, vals in (("Parallel Wire", (cp, tp, ip, xp)), ("Coaxial Cable", (cc, tc, ic, xc))):
        st.markdown(f'<div class="minilbl">{name}</div>', unsafe_allow_html=True)
        k = st.columns(4)
        k[0].markdown(ui.card("C′", ph.eng(vals[0], "F/m"), ph.sci(vals[0], "F/m")), unsafe_allow_html=True)
        k[1].markdown(ui.card("C total", ph.eng(vals[1], "F"), ph.sci(vals[1], "F")), unsafe_allow_html=True)
        k[2].markdown(ui.card("Ic", ph.eng(vals[2], "A"), ph.sci(vals[2], "A"), accent=True), unsafe_allow_html=True)
        k[3].markdown(ui.card("Xc", ph.eng(vals[3], "Ω"), ph.sci(vals[3], "Ω")), unsafe_allow_html=True)
        st.write("")
    df = pd.DataFrame({
        "Quantity": ["Conductor geometry", "Dielectric", "C′ (F/m)", "Total C (F)", "Ic (A)", "Xc (Ω)", "Field distribution", "Potential"],
        "Parallel Wire": [f"r = {pp['r']*1e3:g} mm, D = {pp['D']*1e3:g} mm", f"εr = {pp['er']:g}", ph.sci(cp), ph.sci(tp), ph.sci(ip), ph.sci(xp),
                          "Spreads through the space around both conductors (circular arcs)", "φ = ±V/2 on the conductors; non-concentric circular equipotentials"],
        "Coaxial Cable": [f"a = {pc['a']*1e3:g} mm, b = {pc['b']*1e3:g} mm", f"εr = {pc['er']:g}", ph.sci(cc), ph.sci(tc), ph.sci(ic), ph.sci(xc),
                          "Radial, confined to the dielectric between a and b", "φ(ρ) = V ln(b/ρ)/ln(b/a); concentric circular equipotentials"]})
    st.dataframe(df, hide_index=True)

    ui.section(3, "Field and potential distribution")
    v1, v2 = st.columns(2, gap="medium")
    with v1:
        st.markdown('<div class="minilbl">Parallel Wire</div>', unsafe_allow_html=True)
        if V > 0:
            st.plotly_chart(ui.field_for("parallel", pp, True, True, True, True, 12, height=420))
    with v2:
        st.markdown('<div class="minilbl">Coaxial Cable</div>', unsafe_allow_html=True)
        if V > 0:
            st.plotly_chart(ui.field_for("coaxial", pc, True, True, True, True, 12, height=420))
    if V <= 0:
        st.info("V = 0 V: there is no electric field to draw.")
    else:
        st.plotly_chart(fg.compare_profiles(pp, pc))

    ui.section(4, "Comparison charts")
    g = st.columns(2)
    g[0].plotly_chart(fg.compare_bars("C′ (pF/m)", "pF/m", [cp * 1e12, cc * 1e12], [ph.eng(cp, "F/m"), ph.eng(cc, "F/m")]))
    g[1].plotly_chart(fg.compare_bars("Total C (nF)", "nF", [tp * 1e9, tc * 1e9], [ph.eng(tp, "F"), ph.eng(tc, "F")]))
    g = st.columns(2)
    g[0].plotly_chart(fg.compare_bars("Charging current Ic (A)", "A", [ip, ic], [ph.eng(ip, "A"), ph.eng(ic, "A")]))
    g[1].plotly_chart(fg.compare_bars("Capacitive reactance Xc (Ω)", "Ω", [xp, xc], [ph.eng(xp, "Ω"), ph.eng(xc, "Ω")]))

    ui.section(5, "Conclusion and characteristics")
    if np.isclose(tp, tc, rtol=1e-3):
        txt = f"With the entered parameters, both configurations have almost the same total capacitance (≈ {ph.eng(tp, 'F')})."
    else:
        big, small = ("Parallel Wire", "Coaxial Cable") if tp > tc else ("Coaxial Cable", "Parallel Wire")
        txt = (f"With the entered parameters, **{big}** has a larger total capacitance than **{small}** "
               f"(ratio ≈ {max(tp, tc) / min(tp, tc):.3g}×; {ph.eng(max(tp, tc), 'F')} versus {ph.eng(min(tp, tc), 'F')}). "
               f"Charging current: {ph.eng(ip, 'A')} (Parallel Wire) and {ph.eng(ic, 'A')} (Coaxial Cable) at V = {V:g} V, f = {f:g} Hz.")
    st.info(txt)
    st.markdown(
        "**Characteristic differences.** In a parallel-wire line the electric field spreads through the space around both conductors, so in a real line "
        "the surroundings (ground, other conductors) also affect the capacitance; this model is an idealisation of two isolated conductors. In a coaxial "
        "cable the field is confined entirely to the dielectric between the core and the sheath and is radial, so the potential falls logarithmically "
        "from V on the core to 0 on the sheath. Which one has the larger C depends on the chosen geometry and εr.")


# ----------------------------------------------------------------------------- MAIN
boot()
st.session_state.setdefault("nav", P_HOME)
if st.session_state["nav"] not in PAGE_ORDER:
    st.session_state["nav"] = P_HOME

with st.sidebar:
    st.markdown(f'<div style="display:flex;align-items:center;gap:.55rem">'
                f'<div style="width:34px;height:34px;border-radius:10px;background:linear-gradient(135deg,#0B1F3A,#1E6BFF);display:flex;align-items:center;justify-content:center">'
                f'<svg viewBox="0 0 24 24" width="20" height="20" fill="#00B8D9"><path d="M13 2 4 14h6l-1 8 9-12h-6z"/></svg></div>'
                f'<div class="brand">Electromagnetic Lab<small>Interactive simulation laboratory</small></div></div>', unsafe_allow_html=True)
    st.write("")
    st.radio("Navigation", PAGE_ORDER, key="nav", label_visibility="collapsed")
    st.write("")
    st.markdown('<div class="sidefoot">Electromagnetic Fields<br>Electrical Engineering Education · Faculty of Engineering<br>'
                'Universitas Negeri Jakarta · Group 4</div>', unsafe_allow_html=True)

{P_HOME: page_home, P_PAR: lambda: sim_page("parallel"), P_COX: lambda: sim_page("coaxial"), P_CMP: page_compare}[st.session_state["nav"]]()
st.caption("Analytic simulation of an ideal model (Hayt & Buck, Ch. 6) — not a direct experimental measurement.")
render_emi()
