# -*- coding: utf-8 -*-
"""Global CSS, loading screen (pure CSS), icons, static SVG illustrations, and Home photos."""
import base64
from pathlib import Path

import streamlit as st

from .palette import BORDER, CYAN, ELECTRIC, FONT, GRAY, LIGHT, NAVY

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"], .stMarkdown, button, input, textarea {{ font-family: {FONT}; }}
.block-container {{ padding-top: 2rem; padding-bottom: 6rem; max-width: 1240px; }}
#MainMenu, footer {{ visibility: hidden; }}
[data-testid="stSidebar"] {{ border-right: 1px solid {BORDER}; }}
[data-testid="stSidebar"] .block-container {{ padding-top: 1.4rem; }}

.pagehead {{ border-bottom: 1px solid {BORDER}; padding-bottom: .7rem; margin-bottom: .9rem; }}
.pagehead .crumb {{ color: {GRAY}; font-size: .7rem; letter-spacing: .1em; text-transform: uppercase; font-weight: 600; }}
.pagehead .ttl {{ color: {NAVY}; font-size: 1.55rem; font-weight: 700; margin-top: .1rem; line-height: 1.25; }}
.pagehead .sub {{ color: {GRAY}; font-size: .88rem; margin-top: .15rem; }}

.sec {{ display: flex; align-items: center; gap: .6rem; color: {NAVY}; font-weight: 600; font-size: .98rem; margin: 1.5rem 0 .6rem 0; }}
.sec span {{ background: {NAVY}; color: white; min-width: 22px; height: 22px; border-radius: 6px; text-align: center; font-size: .72rem; line-height: 22px; }}
.minilbl {{ color: {NAVY}; font-weight: 600; font-size: .88rem; margin-bottom: .3rem; }}
.hint {{ color: {GRAY}; font-size: .78rem; }}

.card {{ background: white; border: 1px solid {BORDER}; border-radius: 14px; padding: .75rem .95rem; height: 100%; }}
.card .lbl {{ color: {GRAY}; font-size: .68rem; text-transform: uppercase; letter-spacing: .06em; font-weight: 600; }}
.card .val {{ color: {NAVY}; font-size: 1.3rem; font-weight: 700; margin-top: .15rem; transition: color .3s; }}
.card .sub {{ color: {GRAY}; font-size: .7rem; margin-top: .1rem; font-family: ui-monospace, Menlo, Consolas, monospace; }}
.card.accent {{ border-top: 3px solid {CYAN}; }}

/* Home */
.hero-title {{ font-size: 2.7rem; font-weight: 800; color: {NAVY}; line-height: 1.05; letter-spacing: -.02em; }}
.hero-title b {{ color: {ELECTRIC}; font-weight: 800; }}
.hero-sub {{ color: {GRAY}; font-size: 1.02rem; margin: .8rem 0 1.1rem 0; max-width: 34rem; line-height: 1.5; }}
.chips span {{ display: inline-block; font-size: .74rem; color: {NAVY}; background: {LIGHT}; border: 1px solid {BORDER};
               border-radius: 999px; padding: .15rem .65rem; margin: 0 .35rem .35rem 0; }}
.fcard .thumb {{ background: linear-gradient(180deg,#FFFFFF,#F1F5FB); border: 1px solid {BORDER}; border-radius: 12px; margin-bottom: .75rem; }}
.fcard .thumb svg {{ width: 100%; height: 150px; display: block; }}
.fcard .ct {{ color: {NAVY}; font-weight: 700; font-size: 1.05rem; }}
.fcard ul.pts {{ margin: 0 0 .8rem 1.1rem; padding: 0; color: {NAVY}; font-size: .84rem; line-height: 1.55; }}
.fcard .cd {{ color: {GRAY}; font-size: .86rem; margin: .25rem 0 .7rem 0; min-height: 2.6em; }}
[data-testid="stVerticalBlockBorderWrapper"] {{ border-radius: 14px; }}

/* view switcher (horizontal radio -> pills) */
div[data-testid="stRadio"] > div[role="radiogroup"] {{ gap: .4rem; }}
.st-key-par_view label, .st-key-cox_view label {{ background: {LIGHT}; border: 1px solid {BORDER}; border-radius: 999px; padding: .2rem .9rem; }}

/* floating EMI Assistant */
.st-key-emi_fab {{ position: fixed !important; right: 24px; bottom: 24px; z-index: 1000001; width: auto !important; }}
.st-key-emi_fab button {{ width: 58px; height: 58px; border-radius: 50%; padding: 0; border: none; color: white; font-size: 1.5rem;
    background: linear-gradient(135deg, {NAVY} 0%, {ELECTRIC} 100%); box-shadow: 0 8px 24px rgba(11,31,58,.35);
    transition: transform .18s ease, box-shadow .18s ease; }}
.st-key-emi_fab button:hover {{ transform: translateY(-2px) scale(1.05); box-shadow: 0 12px 28px rgba(30,107,255,.45); color: white; border: none; }}
.st-key-emi_fab button:focus {{ color: white; border: none; box-shadow: 0 0 0 3px rgba(0,184,217,.45); }}
.st-key-emi_panel {{ position: fixed !important; right: 24px; bottom: 96px; width: 390px; max-width: calc(100vw - 32px);
    z-index: 1000000; background: white; border: 1px solid {BORDER}; border-radius: 16px; overflow: hidden;
    box-shadow: 0 18px 50px rgba(11,31,58,.28); gap: .4rem; padding-bottom: .6rem; }}
.st-key-emi_head {{ background: {NAVY}; padding: .55rem .8rem; align-items: center; }}
.st-key-emi_head p, .st-key-emi_head .emi-title {{ color: white; margin: 0; font-weight: 600; }}
.st-key-emi_head button {{ background: transparent; border: none; color: #CFE0FF; padding: 0 .4rem; min-height: 1.8rem; }}
.st-key-emi_head button:hover {{ color: white; background: rgba(255,255,255,.12); }}
.st-key-emi_body {{ padding: 0 .8rem; }}
.emi-note {{ background: #FFF6E5; border: 1px solid #F3D9A4; color: #6B4A00; border-radius: 10px; padding: .5rem .7rem; font-size: .8rem; }}
@media (max-width: 640px) {{ .st-key-emi_panel {{ right: 12px; bottom: 90px; }} .st-key-emi_fab {{ right: 14px; bottom: 16px; }}
    .hero-title {{ font-size: 2rem; }} }}

/* loading screen (pure CSS) */
.splash {{ position: fixed; inset: 0; z-index: 2000000; background: radial-gradient(circle at 50% 38%, #12305f 0%, #0B1F3A 68%);
    display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 14px; color: #E8EEF9;
    opacity: 0; animation: splashin .25s ease .3s forwards; }}
.splash .bolt {{ width: 64px; height: 64px; filter: drop-shadow(0 0 12px rgba(0,184,217,.7)); animation: flick 1.7s infinite; }}
.splash .title {{ font-weight: 800; letter-spacing: .24em; font-size: 1.05rem; }}
.splash .bar {{ width: 190px; height: 3px; border-radius: 2px; background: rgba(255,255,255,.15); overflow: hidden; }}
.splash .bar i {{ display: block; width: 38%; height: 100%; background: {CYAN}; animation: slide 1.1s infinite ease-in-out; }}
.splash .laws {{ position: relative; height: 3.1rem; width: min(420px, 90vw); text-align: center; }}
.splash .laws div {{ position: absolute; inset: 0; opacity: 0; animation: lawcycle 9s infinite; }}
.splash .laws small {{ display: block; color: #8FB4FF; letter-spacing: .1em; text-transform: uppercase; font-size: .68rem; }}
.splash .laws span {{ font-family: "Cambria Math", Georgia, serif; font-size: 1.05rem; }}
.splash svg.fl {{ position: absolute; inset: 0; width: 100%; height: 100%; opacity: .25; }}
.splash svg.fl path {{ fill: none; stroke: {CYAN}; stroke-width: 1.2; stroke-dasharray: 6 8; animation: dash 3s linear infinite; }}
@keyframes splashin {{ to {{ opacity: 1; }} }}
@keyframes flick {{ 0%,100% {{ opacity: 1; }} 42% {{ opacity: .6; }} 46% {{ opacity: 1; }} 70% {{ opacity: .8; }} }}
@keyframes slide {{ 0% {{ transform: translateX(-100%); }} 100% {{ transform: translateX(270%); }} }}
@keyframes dash {{ to {{ stroke-dashoffset: -28; }} }}
@keyframes lawcycle {{ 0% {{ opacity: 0; }} 3% {{ opacity: 1; }} 14% {{ opacity: 1; }} 17% {{ opacity: 0; }} 100% {{ opacity: 0; }} }}
</style>
"""

LAWS = [("Coulomb's law", "F = k·q₁q₂ / r²"), ("Gauss's law", "∮ D·dS = Q"), ("Faraday's law", "ε = −dΦ/dt"),
        ("Ampère–Maxwell law", "∇×H = J + ∂D/∂t"), ("Capacitance", "C = Q / V"), ("Charging current", "Ic = 2πfCV")]

BOLT = '<svg class="bolt" viewBox="0 0 24 24" fill="#00B8D9" xmlns="http://www.w3.org/2000/svg"><path d="M13 2 4 14h6l-1 8 9-12h-6z"/></svg>'


def inject_css():
    st.markdown(CSS, unsafe_allow_html=True)


def splash_html():
    """Electromagnetic-themed loading screen. Pure CSS animation; no fake percentage."""
    laws = "".join(f'<div style="animation-delay:{i * 1.5}s"><small>{n}</small><span>{e}</span></div>' for i, (n, e) in enumerate(LAWS))
    fl = ('<svg class="fl" viewBox="0 0 400 300" preserveAspectRatio="xMidYMid slice">'
          '<path d="M120 150 C150 60 250 60 280 150"/><path d="M120 150 C150 105 250 105 280 150"/>'
          '<path d="M120 150 C150 195 250 195 280 150"/><path d="M120 150 C150 240 250 240 280 150"/></svg>')
    return (f'<div class="splash">{fl}{BOLT}<div class="title">ELECTROMAGNETIC LAB</div>'
            f'<div class="laws">{laws}</div><div class="bar"><i></i></div></div>')


# ---------------------------------------------------------------- static illustrations (photo fallbacks)
def _svg(inner):
    return f'<svg viewBox="0 0 320 150" xmlns="http://www.w3.org/2000/svg">{inner}</svg>'


def thumb_parallel():
    arcs = "".join(f'<path d="M96 75 C{110} {75 - k} {210} {75 - k} 224 75" fill="none" stroke="{NAVY}" stroke-width="1.2" opacity=".75"/>'
                   f'<path d="M96 75 C{110} {75 + k} {210} {75 + k} 224 75" fill="none" stroke="{NAVY}" stroke-width="1.2" opacity=".75"/>'
                   for k in (14, 34, 56))
    eq = "".join(f'<circle cx="96" cy="75" r="{r}" fill="none" stroke="{ELECTRIC}" stroke-width="1" stroke-dasharray="3 3" opacity=".7"/>'
                 f'<circle cx="224" cy="75" r="{r}" fill="none" stroke="{ELECTRIC}" stroke-width="1" stroke-dasharray="3 3" opacity=".7"/>' for r in (26, 44))
    return _svg(f'{eq}{arcs}<path d="M96 75 H224" stroke="{NAVY}" stroke-width="1.2" opacity=".75"/>'
                f'<circle cx="96" cy="75" r="14" fill="{ELECTRIC}" stroke="{NAVY}" stroke-width="2"/>'
                f'<circle cx="224" cy="75" r="14" fill="{NAVY}" stroke="{NAVY}" stroke-width="2"/>'
                '<text x="96" y="80" text-anchor="middle" font-size="16" fill="white" font-weight="700">+</text>'
                '<text x="224" y="80" text-anchor="middle" font-size="16" fill="white" font-weight="700">−</text>')


def thumb_coax():
    import math
    rad = "".join(f'<line x1="{160 + 22 * math.cos(t):.1f}" y1="{75 + 22 * math.sin(t):.1f}" x2="{160 + 48 * math.cos(t):.1f}" '
                  f'y2="{75 + 48 * math.sin(t):.1f}" stroke="{NAVY}" stroke-width="1.2"/>'
                  for t in [i * math.pi / 6 for i in range(12)])
    return _svg(f'<circle cx="160" cy="75" r="68" fill="#26334A"/><circle cx="160" cy="75" r="58" fill="#8A97AB"/>'
                f'<circle cx="160" cy="75" r="50" fill="#BFD7FF"/>'
                f'<circle cx="160" cy="75" r="40" fill="none" stroke="{ELECTRIC}" stroke-dasharray="3 3"/>'
                f'<circle cx="160" cy="75" r="31" fill="none" stroke="{ELECTRIC}" stroke-dasharray="3 3"/>{rad}'
                f'<circle cx="160" cy="75" r="22" fill="#C98A4B" stroke="{NAVY}" stroke-width="1.5"/>')


def thumb_compare():
    return _svg(f'<rect x="70" y="60" width="44" height="70" rx="4" fill="{ELECTRIC}"/><rect x="138" y="30" width="44" height="100" rx="4" fill="{NAVY}"/>'
                f'<rect x="206" y="85" width="44" height="45" rx="4" fill="{CYAN}"/><path d="M50 132H270" stroke="{GRAY}" stroke-width="1.5"/>')


# ---------------------------------------------------------------- Home photos
ASSET_DIR = Path(__file__).resolve().parent.parent / "assets"
_WM = "https://commons.wikimedia.org/wiki/Special:FilePath/"
PHOTOS = {
    "coaxial": dict(
        stem="coaxial_cable", url=_WM + "3C-2V_cable_5.jpg?width=800", alt="Cross-section of a coaxial cable",
        caption="Coaxial cable, cut end: central conductor, dielectric, braided shield, outer jacket",
        credit="Photo: “3C-2V cable 5.jpg”, Wikimedia Commons (CC0)"),
    "parallel": dict(
        stem="parallel_wire", url=_WM + "Electric_transmission_lines.jpg?width=800", alt="Overhead transmission line conductors",
        caption="Overhead line: conductors strung in parallel, separated by air",
        credit="Photo: Nixdorf, “Electric transmission lines.jpg”, Wikimedia Commons (CC BY-SA 3.0)"),
}


def _local_photo(stem):
    for ext, mime in (("jpg", "jpeg"), ("jpeg", "jpeg"), ("png", "png"), ("webp", "webp")):
        f = ASSET_DIR / f"{stem}.{ext}"
        if f.exists():
            return f"data:image/{mime};base64," + base64.b64encode(f.read_bytes()).decode()
    return None


def photo_doc(kind, fallback_svg):
    """Self-contained HTML (rendered in an iframe) for a photo card.

    Order of preference: local file in assets/ -> online photo (Wikimedia Commons) -> static SVG illustration.
    The iframe is used so the onerror fallback can run (Streamlit's markdown strips event handlers)."""
    ph = PHOTOS[kind]
    local = _local_photo(ph["stem"])
    src = local or ph["url"]
    credit = "" if local else ph["credit"]
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
html,body{{margin:0;font-family:{FONT};background:transparent}}
.wrap{{border:1px solid {BORDER};border-radius:12px;overflow:hidden;background:#F4F6FA}}
img{{display:block;width:100%;height:190px;object-fit:cover}}
.fb{{display:none;height:190px;background:linear-gradient(180deg,#fff,#F1F5FB)}}
.fb svg{{width:100%;height:190px}}
.cap{{font-size:12px;color:{NAVY};padding:6px 10px 0}}
.cr{{font-size:10.5px;color:{GRAY};padding:2px 10px 6px}}
</style></head><body><div class="wrap">
<img src="{src}" alt="{ph['alt']}" loading="lazy" referrerpolicy="no-referrer"
 onerror="this.style.display='none';document.getElementById('fb').style.display='block';document.getElementById('cr').style.display='none'">
<div class="fb" id="fb">{fallback_svg}</div>
<div class="cap">{ph['caption']}</div><div class="cr" id="cr">{credit}</div></div></body></html>"""
