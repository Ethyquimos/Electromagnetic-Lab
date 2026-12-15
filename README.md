# Electromagnetic Lab

Interactive electromagnetic simulation laboratory for **capacitance and charging current** of a **parallel-wire line** and a **coaxial cable**.
Electromagnetic Fields final project (Hayt & Buck, Ch. 6) · Electrical Engineering Education · Faculty of Engineering · Universitas Negeri Jakarta · Group 4.

## Pages
| Page | What it does |
|---|---|
| **Home** | Dashboard: 3D hero, photos that show what a coaxial cable and a parallel-wire line look like, links to the simulations |
| **Parallel Wire** | `2D Simulation` (potential heatmap, equipotentials, field lines with arrows, toggles, reset) · `3D Model` (Three.js, rotate/zoom/pan, animated parameter changes) · `Calculation` (step-by-step maths, tables, 5 analysis charts) |
| **Coaxial Cable** | Same three views; 3D model has a cross-section cutaway with inner conductor, dielectric, metallic sheath and outer jacket |
| **Comparison** | Both geometries side by side: C′, C, Ic, Xc, field and potential maps, charts, automatic conclusion, options to equalise εr and radius |
| **EMI Assistant** | Floating chat button (bottom-right) on every page; reads the current parameters and results |

## Formulas (unchanged)
ε = ε₀εr, ε₀ = 8.854×10⁻¹² F/m
- Parallel wire: C′ = πε / arccosh(D/2r), needs D > 2r
- Coaxial: C′ = 2πε / ln(b/a), needs b > a; **b is the inner radius of the outer conductor, not of the outer jacket**; V(ρ) = V·ln(b/ρ)/ln(b/a)
- C = C′·L, Xc = 1/(2πfC), Ic = 2πfCV
- V is the voltage **between the two conductors** (parallel wire) or between the inner conductor and the sheath (coaxial). It is not a phase-to-neutral voltage.

The field maps are the **exact analytic solution of the ideal model** (two equivalent line charges for the parallel wire; radial field for the coaxial cable). They are not a numerical approximation, but the model itself is idealised: perfect conductors, homogeneous lossless dielectric, no end effects, no ground or other phases. The ground is not automatically the dielectric of the coaxial cable.

## Project structure
```
electromagnetic_lab/
├── app.py                      # pages and router (Home, Parallel Wire, Coaxial Cable, Comparison)
├── requirements.txt
├── README.md
├── assets/                     # optional local photos (coaxial_cable.jpg, parallel_wire.jpg)
├── .streamlit/
│   ├── config.toml             # light theme
│   └── secrets.toml.example    # template for the EMI Assistant key
├── core/
│   ├── physics.py              # formulas, validation, exact potential/field lines (no Streamlit)
│   ├── figures.py              # Plotly: field maps, analysis and comparison charts
│   ├── ui.py                   # inputs, cards, calculation steps, 3D component wrapper
│   ├── theme.py                # CSS, loading screen, Home photos and fallback illustrations
│   └── chatbot.py              # floating EMI Assistant + Anthropic API call (server side)
├── components/em_viz/          # Three.js 3D component (index.html, main.js)
└── tests/                      # Python + Node tests
```

## Run locally
```bash
python -m venv venv && source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## Deploy to Streamlit Community Cloud
1. Push the folder to a GitHub repository (`app.py` and `requirements.txt` at the repository root; do **not** commit `.streamlit/secrets.toml`).
2. share.streamlit.io → **Create app** → choose the repository, branch and `app.py` → **Deploy**.
3. To update an existing app, just push to the same branch; it redeploys automatically.

## Activate EMI Assistant
The assistant calls the Anthropic Messages API **from the server**; the key never reaches the browser.
1. Create an API key in the Anthropic Console and set a monthly spend limit there.
2. Streamlit Cloud: app → **Settings → Secrets**, paste
   ```toml
   ANTHROPIC_API_KEY = "sk-ant-..."
   # EMI_MODEL = "claude-sonnet-5-5"   # optional, default is claude-haiku-5-5
   ```
   Locally: copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` (or export `ANTHROPIC_API_KEY`).
3. Without a key the panel says the AI integration is not active; it never shows canned answers as if they came from the AI.

Built-in limits per session: 20 messages, 3 s between messages, 500 characters per message, last 8 messages as context, 600 output tokens. Session limits cannot stop abuse across many sessions, so keep the spend limit on the key.

## Photos on Home
Photos are loaded online from Wikimedia Commons (cable cross-section: *3C-2V cable 5.jpg*, CC0; overhead line: *Electric transmission lines.jpg* by Nixdorf, CC BY-SA 3.0). If a photo cannot load, a drawn illustration is shown instead. To use your own pictures, put `coaxial_cable.jpg` and `parallel_wire.jpg` (jpg/png/webp) into `assets/`; they take priority.

## Tests
```bash
python tests/test_physics.py      # formulas, Gauss-law flux check, field lines ⟂ equipotentials
python tests/test_figures.py
python tests/test_chatbot.py      # mocked HTTP: success, 401/404/429/5xx, timeout, limits
python tests/test_app.py          # all pages/views, navigation, validation, reset, comparison, floating chat
cd tests/js && npm install && npm test   # Three.js scene builder + viewer logic (jsdom)
```
