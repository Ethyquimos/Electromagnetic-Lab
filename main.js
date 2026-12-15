/* Electromagnetic Lab - 3D component (Three.js r128).
 * Two parts:
 *  1) Model builder (buildModel) - pure geometry, no DOM, testable in Node.
 *  2) Viewer app (DOM, OrbitControls, tween, labels) + the Streamlit component protocol.
 *
 * Visual unit: 1 scene unit = 100 mm (0.01 per mm) so the CROSS-SECTION (r, D, a, b) is drawn to proportion.
 * The line length L is NOT to scale (illustration only). The coaxial sheath and jacket thicknesses are
 * illustrative only (they are not part of the C' equation).
 */
(function (root) {
  "use strict";

  var SHEATH_T = 0.10, JACKET_T = 0.22;      // relative to b (must match core/figures.py)
  var COLORS = { plus: 0x1e6bff, minus: 0x0b1f3a, copper: 0xc98a4b, diel: 0xbfd7ff, sheath: 0x8a97ab, jacket: 0x26334a, line: 0x0b1f3a };

  function fmt(x) {
    var v = Number(x);
    if (!isFinite(v)) return String(x);
    var a = Math.abs(v);
    if (a !== 0 && (a >= 1e5 || a < 1e-2)) return v.toExponential(3);
    return String(parseFloat(v.toPrecision(4)));
  }

  /* ------------------------------------------------------------------ 2D shapes for extrusion */
  function circleShape(T, r) { var s = new T.Shape(); s.absarc(0, 0, r, 0, Math.PI * 2, false); return s; }
  function ringShape(T, rin, rout) {
    var s = circleShape(T, rout), h = new T.Path(); h.absarc(0, 0, rin, 0, Math.PI * 2, true); s.holes.push(h); return s;
  }
  function sectorShape(T, rin, rout, a0, a1) {
    var s = new T.Shape();
    if (rin <= 1e-12) { s.moveTo(0, 0); s.absarc(0, 0, rout, a0, a1, false); s.lineTo(0, 0); return s; }
    s.moveTo(rin * Math.cos(a0), rin * Math.sin(a0));
    s.lineTo(rout * Math.cos(a0), rout * Math.sin(a0));
    s.absarc(0, 0, rout, a0, a1, false);
    s.lineTo(rin * Math.cos(a1), rin * Math.sin(a1));
    s.absarc(0, 0, rin, a1, a0, true);
    return s;
  }
  function extrude(T, shape, len) {
    var g = new T.ExtrudeGeometry(shape, { depth: len, bevelEnabled: false, curveSegments: 80 });
    g.translate(0, 0, -len / 2);            // line axis = Z axis, centred at the origin
    return g;
  }
  function lineObj(T, pts, color) {
    var g = new T.BufferGeometry().setFromPoints(pts);
    return new T.Line(g, new T.LineBasicMaterial({ color: color }));
  }

  function makeMaterials(T) {
    function std(c, extra) { return new T.MeshStandardMaterial(Object.assign({ color: c, metalness: 0.55, roughness: 0.38 }, extra || {})); }
    return {
      plus: std(COLORS.plus), minus: std(COLORS.minus, { metalness: 0.5 }),
      copper: std(COLORS.copper, { metalness: 0.7, roughness: 0.3 }),
      diel: std(COLORS.diel, { metalness: 0.0, roughness: 0.6 }),
      sheath: std(COLORS.sheath, { metalness: 0.8, roughness: 0.35 }),
      jacket: std(COLORS.jacket, { metalness: 0.05, roughness: 0.7 })
    };
  }

  /* ------------------------------------------------------------------ model: parallel wire */
  function buildParallel(T, s, U, M) {
    var g = new T.Group(), labels = [], notes = [];
    var lab = s.lab || s;
    var D = s.D * U, r = s.r * U, enlarged = false;
    if (r < 0.008 * D) { r = 0.008 * D; enlarged = true; }
    var len = s.len || Math.max(1.5 * (D + 2 * r), 6 * r);
    var cyl = new T.CylinderGeometry(r, r, len, 72, 1, false); cyl.rotateX(Math.PI / 2);
    var c1 = new T.Mesh(cyl, M.plus); c1.position.x = -D / 2; g.add(c1);
    var c2 = new T.Mesh(cyl.clone(), M.minus); c2.position.x = D / 2; g.add(c2);
    var zf = len / 2 + 0.0005 * (D + 2 * r);
    var yd = -(r + 0.07 * D + 0.1 * r);
    // dimension line D
    g.add(lineObj(T, [new T.Vector3(-D / 2, yd, zf), new T.Vector3(D / 2, yd, zf)], COLORS.line));
    g.add(lineObj(T, [new T.Vector3(-D / 2, -r, zf), new T.Vector3(-D / 2, yd - 0.02 * D, zf)], COLORS.line));
    g.add(lineObj(T, [new T.Vector3(D / 2, -r, zf), new T.Vector3(D / 2, yd - 0.02 * D, zf)], COLORS.line));
    // radius line r (on the front face of conductor 1)
    var k = Math.SQRT1_2;
    g.add(lineObj(T, [new T.Vector3(-D / 2, 0, zf), new T.Vector3(-D / 2 - r * k, r * k, zf)], 0xffffff));
    labels.push({ id: "c1", text: "Conductor 1 (+V/2)", anchor: new T.Vector3(-D / 2, r * 0.6, zf), kind: "callout" });
    labels.push({ id: "c2", text: "Conductor 2 (−V/2)", anchor: new T.Vector3(D / 2, r * 0.6, zf), kind: "callout" });
    labels.push({ id: "D", text: "D = " + fmt(lab.D) + " mm", anchor: new T.Vector3(0, yd, zf), kind: "dim" });
    labels.push({ id: "r", text: "r = " + fmt(lab.r) + " mm", anchor: new T.Vector3(-D / 2 - r * k, r * k, zf), kind: "dim" });
    notes.push("Cross-section drawn to proportion (1 unit = 100 mm); line length is not to scale (L = " + fmt(lab.Lkm) + " km).");
    if (enlarged) notes.push("Radius is drawn enlarged to stay visible; physical values are in the labels.");
    return { group: g, labels: labels, notes: notes };
  }

  /* ------------------------------------------------------------------ model: coaxial */
  function buildCoax(T, s, U, M) {
    var g = new T.Group(), labels = [], notes = [];
    var lab = s.lab || s;
    var b = s.b * U, a = s.a * U, enlarged = false;
    if (a < 0.02 * b) { a = 0.02 * b; enlarged = true; }
    if (a > 0.999 * b) a = 0.999 * b;
    var ts = SHEATH_T * b, tj = JACKET_T * b;
    var len = s.len || 7 * (b + ts + tj);
    var cut = !!s.cut, a0 = Math.PI / 2, a1 = Math.PI * 2;
    function layer(rin, rout, mat, isInner) {
      var shape;
      if (isInner) shape = cut ? sectorShape(T, 0, rout, a0, a1) : circleShape(T, rout);
      else shape = cut ? sectorShape(T, rin, rout, a0, a1) : ringShape(T, rin, rout);
      g.add(new T.Mesh(extrude(T, shape, len), mat));
    }
    layer(0, a, M.copper, true);
    layer(a, b, M.diel, false);
    layer(b, b + ts, M.sheath, false);
    layer(b + ts, b + ts + tj, M.jacket, false);
    var zf = len / 2 + 0.0005 * b;
    // radial dimension line for a and b (-Y direction) on the front face
    g.add(lineObj(T, [new T.Vector3(0, 0, zf), new T.Vector3(0, -b, zf)], COLORS.line));
    var th = (215 * Math.PI) / 180, c = Math.cos(th), sn = Math.sin(th);
    function P(rad) { return new T.Vector3(rad * c, rad * sn, zf); }
    labels.push({ id: "inner", text: "Inner conductor (radius a)", anchor: P(a * 0.55), kind: "callout" });
    labels.push({ id: "diel", text: "Dielectric (εr = " + fmt(lab.er) + ")", anchor: P((a + b) / 2), kind: "callout" });
    labels.push({ id: "sheath", text: "Metallic sheath (b = inner radius)", anchor: P(b + ts / 2), kind: "callout" });
    labels.push({ id: "jacket", text: "Outer jacket (illustrative thickness)", anchor: P(b + ts + tj / 2), kind: "callout" });
    labels.push({ id: "a", text: "a = " + fmt(lab.a) + " mm", anchor: new T.Vector3(0, -a, zf), kind: "dim" });
    labels.push({ id: "b", text: "b = " + fmt(lab.b) + " mm", anchor: new T.Vector3(0, -b, zf), kind: "dim" });
    notes.push("Cross-section a, b drawn to proportion (1 unit = 100 mm); cable length (L = " + fmt(lab.Lkm) + " km) is not to scale.");
    notes.push("Sheath and jacket thickness are illustrative only; b is the INNER radius of the outer conductor.");
    if (enlarged) notes.push("Radius a is drawn enlarged to stay visible; physical values are in the labels.");
    return { group: g, labels: labels, notes: notes };
  }

  /* ------------------------------------------------------------------ hero (both models) */
  function buildHero(T, M) {
    var g = new T.Group(), labels = [];
    var p = buildParallel(T, { r: 9, D: 85, len: 2.0, Lkm: 1 }, 0.012, M);
    p.group.position.x = -1.45;
    var q = buildCoax(T, { a: 6, b: 17, er: 2.3, cut: true, len: 2.0, Lkm: 1 }, 0.035, M);
    q.group.position.x = 1.45;
    p.group.name = "heroParallel"; q.group.name = "heroCoax";
    g.add(p.group); g.add(q.group);
    return { group: g, labels: labels, notes: [], parts: [p.group, q.group] };
  }

  function buildModel(T, state, M) {
    var U = 0.01;
    if (state.model === "parallel") return buildParallel(T, state, U, M);
    if (state.model === "coaxial") return buildCoax(T, state, U, M);
    return buildHero(T, M);
  }

  /* ------------------------------------------------------------------ tween (pure, testable) */
  var TWEEN_KEYS = ["r", "D", "a", "b"];
  function tweenStep(cur, tgt, dt, rate) {
    var k = 1 - Math.exp(-dt * (rate || 9)), moving = false;
    TWEEN_KEYS.forEach(function (key) {
      if (typeof tgt[key] !== "number") return;
      if (typeof cur[key] !== "number") cur[key] = tgt[key];
      var d = tgt[key] - cur[key];
      if (Math.abs(d) > 1e-4 * Math.max(Math.abs(tgt[key]), 1e-3)) { cur[key] += d * k; moving = true; }
      else cur[key] = tgt[key];
    });
    return moving;
  }

  var api = { buildModel: buildModel, makeMaterials: makeMaterials, tweenStep: tweenStep, fmt: fmt, SHEATH_T: SHEATH_T, JACKET_T: JACKET_T };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; return; }
  root.EMViz = api;

  /* ================================================================== viewer (browser only) */
  var T = root.THREE;
  var el = function (id) { return document.getElementById(id); };
  var stage = el("stage"), loading = el("loading"), noteEl = el("note"), labelLayer = el("labels"), leaderSvg = el("leaders");

  function sendMsg(type, data) { root.parent.postMessage(Object.assign({ isStreamlitMessage: true, type: type }, data), "*"); }

  var LAWS = [
    ["Coulomb's law", "F = k·q₁q₂ / r²"], ["Gauss's law", "∮ D·dS = Q"], ["Faraday's law", "ε = −dΦ/dt"],
    ["Ampère–Maxwell law", "∇×H = J + ∂D/∂t"], ["Capacitance", "C = Q / V"], ["Charging current", "Ic = 2πfCV"]
  ];
  var lawTimer = null;
  function startLawTicker() {
    var i = 0, nameEl = el("law-name"), eqEl = el("law-eq");
    function tick() { nameEl.textContent = LAWS[i % LAWS.length][0]; eqEl.textContent = LAWS[i % LAWS.length][1]; i++; }
    tick(); lawTimer = setInterval(tick, 1400);
  }
  function showError(msg) {
    if (lawTimer) clearInterval(lawTimer);
    loading.classList.remove("hide");
    loading.innerHTML = '<div class="err">' + msg + "</div>";
  }

  if (!T || !T.OrbitControls) {
    showError("The Three.js library could not be loaded (check the internet connection). The 3D model is unavailable; calculations and 2D charts still work.");
    sendMsg("streamlit:componentReady", { apiVersion: 1 });
    sendMsg("streamlit:setFrameHeight", { height: 200 });
    return;
  }
  startLawTicker();

  var renderer;
  try {
    renderer = new T.WebGLRenderer({ antialias: true, alpha: true });
  } catch (e) {
    showError("WebGL is not available in this browser, so the 3D model cannot be shown.");
    sendMsg("streamlit:componentReady", { apiVersion: 1 });
    sendMsg("streamlit:setFrameHeight", { height: 200 });
    return;
  }
  renderer.setPixelRatio(Math.min(root.devicePixelRatio || 1, 2));
  stage.appendChild(renderer.domElement);

  var scene = new T.Scene();
  var camera = new T.PerspectiveCamera(38, 1, 0.001, 1000);
  scene.add(new T.AmbientLight(0xffffff, 0.75));
  var dl = new T.DirectionalLight(0xffffff, 0.9); dl.position.set(3, 5, 4); scene.add(dl);
  var dl2 = new T.DirectionalLight(0xbcd2ff, 0.35); dl2.position.set(-4, -2, -3); scene.add(dl2);
  var controls = new T.OrbitControls(camera, renderer.domElement);
  controls.enableDamping = false; controls.screenSpacePanning = true;
  var M = makeMaterials(T);

  var args = null, cur = {}, tgt = {}, built = null, fit = 1, needsRender = true, lastT = performance.now();
  var autoRotate = false, structKey = "", camInit = false;

  function frameHeight(h) { sendMsg("streamlit:setFrameHeight", { height: h }); }

  function resize() {
    var w = stage.clientWidth || 600, h = stage.clientHeight || 400;
    renderer.setSize(w, h, false);
    camera.aspect = w / h; camera.updateProjectionMatrix(); needsRender = true;
  }
  if (root.ResizeObserver) new ResizeObserver(resize).observe(stage); else root.addEventListener("resize", resize);

  function disposeGroup(grp) {
    grp.traverse(function (o) { if (o.geometry) o.geometry.dispose(); if (o.isLine && o.material) o.material.dispose(); });
    scene.remove(grp);
  }

  function currentState() {
    var s = Object.assign({}, args.state);
    s.lab = args.state;
    TWEEN_KEYS.forEach(function (k) { if (typeof cur[k] === "number") s[k] = cur[k]; });
    return s;
  }

  var labelEls = {}, leaderEls = {};
  function syncLabels(specs, showLabels) {
    var keep = {};
    specs.forEach(function (sp) {
      keep[sp.id] = true;
      var d = labelEls[sp.id];
      if (!d) { d = document.createElement("div"); labelLayer.appendChild(d); labelEls[sp.id] = d; }
      d.className = "lab " + sp.kind; d.textContent = sp.text;
      if (sp.kind === "callout" && !leaderEls[sp.id]) {
        var ln = document.createElementNS("http://www.w3.org/2000/svg", "line");
        ln.setAttribute("stroke", "#6B7685"); ln.setAttribute("stroke-width", "1"); leaderSvg.appendChild(ln); leaderEls[sp.id] = ln;
      }
    });
    Object.keys(labelEls).forEach(function (id) {
      if (!keep[id]) { labelLayer.removeChild(labelEls[id]); delete labelEls[id]; if (leaderEls[id]) { leaderSvg.removeChild(leaderEls[id]); delete leaderEls[id]; } }
    });
    labelLayer.style.display = showLabels ? "block" : "none"; leaderSvg.style.display = showLabels ? "block" : "none";
    built.labelSpecs = specs;
  }

  var lastCtr = null;
  function rebuild(resetTarget) {
    if (built) disposeGroup(built.group);
    var res = buildModel(T, currentState(), M);
    built = res; scene.add(res.group);
    var box = new T.Box3().setFromObject(res.group), size = box.getSize(new T.Vector3()), ctr = box.getCenter(new T.Vector3());
    var rad = Math.max(size.length() / 2, 1e-6);
    var newFit = rad / Math.sin((camera.fov * Math.PI) / 360) * 1.05;
    var first = !camInit, dir = camera.position.clone().sub(controls.target);
    var ratio = first || !(fit > 0) || dir.length() === 0 ? 1.0 : dir.length() / fit;   // keep the user's zoom
    if (first) { dir.set(0.95, 0.62, 1.35); camInit = true; }
    if (first || resetTarget || !lastCtr) controls.target.copy(ctr);
    else controls.target.add(ctr.clone().sub(lastCtr));                                   // keep the user's pan
    lastCtr = ctr.clone();
    dir.normalize();
    camera.position.copy(controls.target).add(dir.multiplyScalar(newFit * ratio));
    fit = newFit;
    camera.near = newFit / 200; camera.far = newFit * 50; camera.updateProjectionMatrix();
    controls.minDistance = newFit * 0.12; controls.maxDistance = newFit * 6;
    controls.update();
    syncLabels(res.labels, args.showLabels !== false);
    noteEl.innerHTML = res.notes.map(function (t) { return "<div>" + t + "</div>"; }).join("");
    noteEl.style.display = args.showLabels !== false && res.notes.length ? "block" : "none";
    needsRender = true;
  }

  var v3 = new T.Vector3();
  function placeLabels() {
    if (!built || args.showLabels === false) return;
    var w = stage.clientWidth, h = stage.clientHeight, ci = 0;
    var world = built.group;
    world.updateMatrixWorld(true);
    (built.labelSpecs || []).forEach(function (sp) {
      var d = labelEls[sp.id]; if (!d) return;
      v3.copy(sp.anchor); world.localToWorld(v3); v3.project(camera);
      var x = (v3.x * 0.5 + 0.5) * w, y = (-v3.y * 0.5 + 0.5) * h, behind = v3.z > 1;
      if (sp.kind === "callout") {
        var lx = 10, ly = 12 + ci * 26; ci++;
        d.style.left = lx + "px"; d.style.top = ly + "px"; d.style.transform = "none";
        var ln = leaderEls[sp.id];
        if (ln) {
          ln.setAttribute("x1", lx + d.offsetWidth); ln.setAttribute("y1", ly + d.offsetHeight / 2);
          ln.setAttribute("x2", x); ln.setAttribute("y2", y); ln.style.display = behind ? "none" : "block";
        }
      } else {
        d.style.left = x + "px"; d.style.top = y + "px"; d.style.transform = "translate(-50%, 6px)";
        d.style.display = behind ? "none" : "block";
      }
    });
  }

  controls.addEventListener("change", function () { needsRender = true; });

  function frame(now) {
    var dt = Math.min((now - lastT) / 1000, 0.1); lastT = now;
    if (args) {
      if (tweenStep(cur, tgt, dt)) { rebuild(false); }
      if (autoRotate && built && built.parts) { built.parts.forEach(function (p) { p.rotation.y += dt * 0.45; }); needsRender = true; }
      if (needsRender) { renderer.render(scene, camera); placeLabels(); needsRender = false; }
    }
    requestAnimationFrame(frame);
  }

  function onArgs(a) {
    args = a;
    var s = a.state || {};
    var key = [s.model, !!s.cut].join("|"), structural = key !== structKey;
    TWEEN_KEYS.forEach(function (k) { if (typeof s[k] === "number") tgt[k] = s[k]; });
    autoRotate = s.model === "hero";
    if (structural) { structKey = key; TWEEN_KEYS.forEach(function (k) { if (typeof s[k] === "number") cur[k] = s[k]; }); }
    rebuild(structural);                       // geometry follows cur; the frame loop tweens towards tgt
    var h = a.height || 520;
    stage.style.height = h + "px"; frameHeight(h + 2); resize();
    if (!loading.classList.contains("hide")) { loading.classList.add("hide"); if (lawTimer) clearInterval(lawTimer); }
    needsRender = true;
  }

  root.addEventListener("message", function (e) {
    var d = e.data;
    if (d && d.type === "streamlit:render") onArgs(d.args || {});
  });
  sendMsg("streamlit:componentReady", { apiVersion: 1 });
  frameHeight(522);
  requestAnimationFrame(frame);
})(typeof window !== "undefined" ? window : globalThis);
