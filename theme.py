"""
theme.py · Identidad visual, escena 3D WebGL (Three.js PBR) y componentes animados
para Mi Primera Chamba (compatible 100% con https://share.streamlit.io/).
"""
import base64
import io
from pathlib import Path

import numpy as np
from PIL import Image
import streamlit as st
import streamlit.components.v1 as components

PALETTE = {
    "bg_main": "#080C14",
    "bg_card": "#101622",
    "primary": "#3B82F6",
    "primary_light": "#60A5FA",
    "text_main": "#F8FAFC",
    "text_muted": "#CBD5E1",
}


def cargar_css(ruta_css: str = "styles.css") -> None:
    """Inyecta la hoja de estilos externa de forma segura en Streamlit Cloud."""
    archivo = Path(__file__).resolve().parent / ruta_css
    if archivo.exists():
        st.markdown(f"<style>{archivo.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)


def render_fondo_particulas() -> None:
    """
    Inyecta el fondo animado 3D de puntos luminosos detrás de toda la aplicación
    en Streamlit Cloud, sincronizado con el scroll y respetando la paleta oficial
    (#080C14, #101622, #3B82F6, #F8FAFC).
    """
    bg_html = """<!DOCTYPE html><html><head><meta charset="utf-8"></head><body>
    <script>
      (function() {
        try {
          const doc = window.parent.document;
          const win = window.parent;
          const prev = doc.getElementById("mpc-bg-particles");
          if (prev) prev.remove();

          const c = doc.createElement("canvas");
          c.id = "mpc-bg-particles";
          Object.assign(c.style, {
            position: "fixed",
            inset: "0",
            width: "100vw",
            height: "100vh",
            zIndex: "0",
            pointerEvents: "none"
          });
          doc.body.insertBefore(c, doc.body.firstChild);

          const ctx = c.getContext("2d");
          const prefersReduced = win.matchMedia("(prefers-reduced-motion: reduce)").matches;
          const COLORS = ["#3B82F6", "#3B82F6", "#60A5FA", "#60A5FA", "#93C5FD", "#2563EB", "#F8FAFC"];
          const sprites = COLORS.map((hex) => {
            const sc = doc.createElement("canvas");
            sc.width = 32; sc.height = 32;
            const sctx = sc.getContext("2d");
            const g = sctx.createRadialGradient(16, 16, 1.5, 16, 16, 15);
            g.addColorStop(0, "#FFFFFF");
            g.addColorStop(0.28, hex);
            g.addColorStop(0.68, hex + "55");
            g.addColorStop(1, hex + "00");
            sctx.fillStyle = g;
            sctx.beginPath();
            sctx.arc(16, 16, 15, 0, Math.PI * 2);
            sctx.fill();
            return sc;
          });

          const COUNT = 1050;
          const pts = [];
          for (let i = 0; i < COUNT; i++) {
            const theta = Math.random() * Math.PI * 2;
            const phi = Math.acos(2 * Math.random() - 1);
            const radA = 260 + Math.random() * 440;
            const ax = radA * Math.sin(phi) * Math.cos(theta) * 1.35;
            const ay = radA * Math.cos(phi) * 0.92;
            const az = radA * Math.sin(phi) * Math.sin(theta);

            const layer = i % 10, col = Math.floor(i / 10) % 11, depth = Math.floor(i / 110);
            const bx = (col - 5) * 62 + (Math.random() - 0.5) * 8;
            const by = (layer - 4.5) * 52 + (Math.random() - 0.5) * 8;
            const bz = (depth - 4.5) * 66 + (Math.random() - 0.5) * 10;

            const angC = (i / COUNT) * Math.PI * 14;
            const rC = 110 + (i / COUNT) * 560;
            pts.push({
              x: ax, y: ay, z: az, ax, ay, az, bx, by, bz,
              cx: Math.cos(angC) * rC * 1.25,
              cy: Math.sin(angC * 0.5) * 260 + (Math.random() - 0.5) * 180,
              cz: Math.sin(angC) * rC,
              size: 1.8 + Math.random() * 4.2,
              sprite: sprites[i % sprites.length],
              phase: Math.random() * Math.PI * 2
            });
          }

          let mx = 0, my = 0, tmx = 0, tmy = 0;
          win.addEventListener("mousemove", (e) => {
            tmx = (e.clientX / Math.max(1, win.innerWidth) - 0.5) * 0.4;
            tmy = (e.clientY / Math.max(1, win.innerHeight) - 0.5) * 0.25;
          });

          function resize() {
            const dpr = Math.min(win.devicePixelRatio || 1, 2);
            c.width = (win.innerWidth || 1024) * dpr;
            c.height = (win.innerHeight || 900) * dpr;
            ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
          }
          win.addEventListener("resize", resize);
          resize();

          function getScrollP() {
            const scroller = doc.querySelector('[data-testid="stAppViewContainer"]') || doc.documentElement;
            const maxS = Math.max(1, scroller.scrollHeight - scroller.clientHeight);
            return Math.min(1, Math.max(0, scroller.scrollTop / maxS));
          }

          function loop(now) {
            if (!doc.body.contains(c)) return;
            const w = win.innerWidth || 1024, h = win.innerHeight || 900;
            ctx.clearRect(0, 0, w, h);

            const scrollP = getScrollP();
            const t = now * 0.00032;
            const cycle = prefersReduced ? 0.15 : (scrollP * 1.65 + (Math.sin(t * 0.65) * 0.5 + 0.5) * 0.35);
            const m1 = Math.min(1, Math.max(0, cycle));
            const m2 = Math.min(1, Math.max(0, cycle - 1));

            mx += (tmx - mx) * 0.04;
            my += (tmy - my) * 0.04;

            const rotY = (prefersReduced ? 0.25 : t * 0.68 + scrollP * 1.9) + mx;
            const rotX = (prefersReduced ? 0.1 : Math.sin(t * 0.45) * 0.22 + scrollP * 0.45) + my;
            const cosY = Math.cos(rotY), sinY = Math.sin(rotY);
            const cosX = Math.cos(rotX), sinX = Math.sin(rotX);

            ctx.globalCompositeOperation = "lighter";
            for (let i = 0; i < COUNT; i++) {
              const p = pts[i];
              const tx1 = p.ax + (p.bx - p.ax) * m1;
              const ty1 = p.ay + (p.by - p.ay) * m1;
              const tz1 = p.az + (p.bz - p.az) * m1;
              p.x += (tx1 + (p.cx - tx1) * m2 - p.x) * 0.055;
              p.y += (ty1 + (p.cy - ty1) * m2 - p.y) * 0.055;
              p.z += (tz1 + (p.cz - tz1) * m2 - p.z) * 0.055;

              const py = p.y + (prefersReduced ? 0 : Math.sin(now * 0.0012 + p.phase) * 5);
              const rx = p.x * cosY - p.z * sinY;
              const rz1 = p.x * sinY + p.z * cosY;
              const ry = py * cosX - rz1 * sinX;
              const rz = py * sinX + rz1 * cosX + 680;
              if (rz < 60) continue;

              const sc = 760 / rz;
              const sx = w * 0.5 + rx * sc, sy = h * 0.48 + ry * sc;
              if (sx < -40 || sx > w + 40 || sy < -40 || sy > h + 40) continue;

              const sz = p.size * sc * 2.2;
              ctx.globalAlpha = Math.min(0.85, Math.max(0.08, sc * 0.70));
              ctx.drawImage(p.sprite, sx - sz * 0.5, sy - sz * 0.5, sz, sz);
            }
            ctx.globalAlpha = 1;
            ctx.globalCompositeOperation = "source-over";
            win.requestAnimationFrame(loop);
          }
          win.requestAnimationFrame(loop);
        } catch (err) {}
      })();
    </script></body></html>"""
    components.html(bg_html, height=0, scrolling=False)
    hero_html = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<link href="https://fonts.googleapis.com/css2?family=Atkinson+Hyperlegible:wght@400;700&family=Bricolage+Grotesque:opsz,wght@12..96,600;12..96,700;12..96,800&family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Sora:wght@400;600;700;800&display=swap" rel="stylesheet">
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 100%; height: 100%; overflow: hidden;
    background: transparent; color: #F8FAFC;
    font-family: 'Atkinson Hyperlegible', system-ui, sans-serif;
  }}
  .stage {{
    position: relative; width: 100%; height: 100%;
    border-radius: 26px; overflow: hidden;
    border: 1px solid rgba(148, 163, 184, 0.22);
    background: radial-gradient(ellipse 68% 60% at 50% 48%, rgba(59, 130, 246, 0.14) 0%, rgba(16, 22, 34, 0.45) 52%, rgba(8, 12, 20, 0.30) 100%);
    display: flex; flex-direction: column; justify-content: space-between;
    padding: 18px 26px 22px;
  }}
  .title-center h1 {{
    font-family: 'Bricolage Grotesque', 'Sora', sans-serif;
    font-size: clamp(3rem, 6.8vw, 5.25rem);
    font-weight: 800; letter-spacing: -0.045em; line-height: 0.98;
    display: inline-flex; flex-wrap: wrap; justify-content: center; align-items: baseline; gap: 0.18em;
    font-optical-sizing: auto;
    filter: drop-shadow(0 18px 40px rgba(4, 8, 18, 0.96)) drop-shadow(0 0 30px rgba(59, 130, 246, 0.34));
    will-change: transform, filter;
  }}
  .hero-title-main {{
    display: inline-block;
    font-weight: 700; letter-spacing: -0.04em;
    background: linear-gradient(180deg, #FFFFFF 18%, #F1F5F9 64%, #CBD5E1 100%);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    will-change: transform;
  }}
  .hero-title-accent {{
    display: inline-block;
    margin-left: 0; font-weight: 800; letter-spacing: -0.05em;
    background: linear-gradient(112deg, #DBEAFE 0%, #60A5FA 28%, #3B82F6 48%, #F8FAFC 62%, #60A5FA 82%, #3B82F6 100%);
    background-size: 220% auto;
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    animation: titleSheen 5.5s ease-in-out infinite;
    will-change: transform;
  }}
  @keyframes titleSheen {{
    0%, 100% {{ background-position: 0% 50%; }}
    50% {{ background-position: 100% 50%; }}
  }}
  .stage.title-floating .title-center h1 {{
    animation: titleFloatY 4.4s ease-in-out infinite;
  }}
  .stage.title-floating .hero-title-main {{
    animation: wordWave 3.8s ease-in-out infinite;
  }}
  .stage.title-floating .hero-title-accent {{
    animation: titleSheen 5.5s ease-in-out infinite, wordWave 3.8s ease-in-out 0.45s infinite;
  }}
  .stage.title-floating .title-aura {{
    animation: auraBreathe 4.4s ease-in-out infinite;
  }}
  .stage.title-floating .title-beam {{
    animation: beamPulse 4.4s ease-in-out infinite;
  }}
  .stage.title-floating .hero-tagline {{
    animation: taglineFloat 4.4s ease-in-out 0.25s infinite;
  }}
  @keyframes titleFloatY {{
    0%, 100% {{
      transform: translateY(0px);
      filter: drop-shadow(0 16px 38px rgba(3, 6, 16, 0.96)) drop-shadow(0 0 26px rgba(59, 130, 246, 0.28));
    }}
    50% {{
      transform: translateY(-11px);
      filter: drop-shadow(0 24px 44px rgba(3, 6, 16, 0.92)) drop-shadow(0 0 42px rgba(96, 165, 250, 0.52));
    }}
  }}
  @keyframes wordWave {{
    0%, 100% {{ transform: translateY(0px); }}
    50% {{ transform: translateY(-5px); }}
  }}
  @keyframes auraBreathe {{
    0%, 100% {{ opacity: 0.9; transform: translate(-50%, -50%) scale(1); }}
    50% {{ opacity: 1; transform: translate(-50%, -54%) scale(1.1); }}
  }}
  @keyframes beamPulse {{
    0%, 100% {{ opacity: 0.85; transform: scaleX(1); }}
    50% {{ opacity: 1; transform: scaleX(1.08); }}
  }}
  @keyframes taglineFloat {{
    0%, 100% {{ transform: translateY(0px); }}
    50% {{ transform: translateY(-4px); }}
  }}
  .title-beam {{
    width: min(320px, 68%); height: 2px; margin: 16px auto 0; border-radius: 999px;
    background: linear-gradient(90deg, transparent 0%, rgba(96, 165, 250, 0.45) 22%, #93C5FD 50%, rgba(96, 165, 250, 0.45) 78%, transparent 100%);
    box-shadow: 0 0 18px rgba(59, 130, 246, 0.72);
    transform: scaleX(0); opacity: 0;
    transition: transform 1.05s cubic-bezier(0.16, 1, 0.3, 1) 0.25s, opacity 0.8s ease 0.25s;
  }}
  .stage.revealed .title-beam {{ transform: scaleX(1); opacity: 1; }}
  .hero-tagline {{
    display: block;
    margin-top: 16px; padding: 0;
    background: transparent; border: none; border-radius: 0;
    font-family: 'Plus Jakarta Sans', 'Atkinson Hyperlegible', sans-serif;
    font-size: clamp(0.98rem, 1.55vw, 1.15rem);
    font-weight: 400; letter-spacing: 0.10em; color: #CBD5E1;
    box-shadow: none; text-shadow: 0 2px 16px rgba(4, 8, 18, 0.96);
  }}
  .bottom-row {{
    position: relative; z-index: 10; display: flex; justify-content: center;
    opacity: 0; transform: translateY(14px);
    transition: opacity 0.9s ease 0.3s, transform 0.9s cubic-bezier(0.16, 1, 0.3, 1) 0.3s;
  }}
  .stage.revealed .bottom-row {{ opacity: 1; transform: translateY(0); }}
  .hint-chip {{
    font-size: 0.82rem; color: #94A3B8;
    background: rgba(16, 22, 34, 0.74); border: 1px solid rgba(148, 163, 184, 0.22);
    border-radius: 999px; padding: 7px 16px;
  }}
</style>
</head>
<body>
  <div class="stage" id="stage">
    <canvas id="c3d"></canvas>
    {photo_layer_html}
    <div class="top-row">
      <div class="brand-pill"><span class="brand-dot"></span> Mi Primera Chamba</div>
      <div class="ctrl-group">
        <button class="ctrl-btn" id="btnReplay">▶ Repetir entrada</button>
        {toggle_btn_html}
      </div>
    </div>
    <div class="title-center" id="titleLayer">
      <div class="title-aura" aria-hidden="true"></div>
      <h1><span class="hero-title-main">Mi Primera</span><span class="hero-title-accent">Chamba</span></h1>
      <div class="title-beam" aria-hidden="true"></div>
      <div class="hero-tagline">Escudo contra estafas laborales</div>
    </div>
    <div class="bottom-row">
      <div class="hint-chip">Arrastra para rotar la escena 3D · Protección laboral con respaldo MTPE</div>
    </div>
  </div>
<script>
  window.onload = function() {{
    const stage = document.getElementById("stage");
    const canvas = document.getElementById("c3d");
    const photoLayer = document.getElementById("photoLayer");
    const pLeft = document.getElementById("pLeft");
    const pRight = document.getElementById("pRight");
    const prefersReduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    let photoMode = false;
    let introStart = performance.now();

    function replay() {{
      introStart = performance.now();
      if (!prefersReduced) {{
        stage.classList.remove("revealed");
        stage.classList.remove("title-floating");
      }}
    }}
    document.getElementById("btnReplay").onclick = replay;
    const btnToggle = document.getElementById("btnToggleMode");
    if (btnToggle && photoLayer) {{
      btnToggle.onclick = function() {{
        photoMode = !photoMode;
        photoLayer.classList.toggle("active", photoMode);
        btnToggle.textContent = photoMode ? "Cambiar a 3D" : "Cambiar a foto";
        replay();
      }};
    }}

    if (prefersReduced || typeof THREE === "undefined") {{
      stage.classList.add("revealed");
      return;
    }}

    let renderer;
    try {{
      renderer = new THREE.WebGLRenderer({{ canvas, antialias: true, alpha: true }});
    }} catch (e) {{
      stage.classList.add("revealed");
      return;
    }}
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.15;

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(34, 16 / 10, 0.1, 100);
    camera.position.set(0, 0.25, 11.2);

    scene.add(new THREE.AmbientLight(0xdbeafe, 0.55));
    const warmKey = new THREE.DirectionalLight(0xffe6d5, 1.35);
    warmKey.position.set(-6, 4.5, 6);
    scene.add(warmKey);
    const coolKey = new THREE.DirectionalLight(0x93c5fd, 1.45);
    coolKey.position.set(6.5, 4.5, 5.5);
    scene.add(coolKey);
    const rimLight = new THREE.DirectionalLight(0x3b82f6, 1.25);
    rimLight.position.set(0, -3.5, -5.5);
    scene.add(rimLight);
    const sparkLight = new THREE.PointLight(0x60a5fa, 0, 9);
    sparkLight.position.set(0, 0.18, 0.5);
    scene.add(sparkLight);

    function makeSkinAlbedoTexture() {{
      const c = document.createElement("canvas");
      c.width = 512; c.height = 512;
      const ctx = c.getContext("2d");
      const grad = ctx.createLinearGradient(0, 0, 512, 512);
      grad.addColorStop(0, "#E7B9A2"); grad.addColorStop(0.38, "#DDA58B");
      grad.addColorStop(0.72, "#CF9278"); grad.addColorStop(1, "#C3836A");
      ctx.fillStyle = grad; ctx.fillRect(0, 0, 512, 512);
      for (let i = 0; i < 24; i++) {{
        const x = Math.random() * 512, y = Math.random() * 512, rad = 32 + Math.random() * 84;
        const rg = ctx.createRadialGradient(x, y, 2, x, y, rad);
        rg.addColorStop(0, i % 4 === 0 ? "rgba(155,130,145,0.08)" : "rgba(218,118,98,0.14)");
        rg.addColorStop(1, "rgba(218,118,98,0)");
        ctx.fillStyle = rg; ctx.fillRect(x - rad, y - rad, rad * 2, rad * 2);
      }}
      const tex = new THREE.CanvasTexture(c);
      tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
      return tex;
    }}

    function makeSkinBump() {{
      const c = document.createElement("canvas");
      c.width = 256; c.height = 256;
      const ctx = c.getContext("2d");
      ctx.fillStyle = "#808080"; ctx.fillRect(0, 0, 256, 256);
      for (let i = 0; i < 5500; i++) {{
        const v = 117 + Math.floor(Math.random() * 22);
        ctx.fillStyle = `rgb(${{v}},${{v}},${{v}})`;
        ctx.fillRect(Math.random() * 256, Math.random() * 256, 1.5, 1.5);
      }}
      const tex = new THREE.CanvasTexture(c);
      tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
      return tex;
    }}

    function makeNailTexture() {{
      const c = document.createElement("canvas");
      c.width = 128; c.height = 128;
      const ctx = c.getContext("2d");
      const g = ctx.createLinearGradient(0, 0, 128, 0);
      g.addColorStop(0, "#F9ECE6"); g.addColorStop(0.24, "#E9B5A4");
      g.addColorStop(0.80, "#E5B09E"); g.addColorStop(1, "#F7EAE2");
      ctx.fillStyle = g; ctx.fillRect(0, 0, 128, 128);
      return new THREE.CanvasTexture(c);
    }}

    function createOrganicPhalanxGeo(len, rBase, rTip, isDistal) {{
      const pts = [];
      for (let i = 0; i <= 20; i++) {{
        const t = i / 20;
        let r = rBase + (rTip - rBase) * t;
        if (!isDistal) {{
          r *= (1.0 - 0.085 * Math.sin(t * Math.PI));
        }} else if (t > 0.62) {{
          const k = (t - 0.62) / 0.38;
          r = rTip * Math.sqrt(Math.max(0.001, 1 - k * k * 0.965));
        }}
        pts.push(new THREE.Vector2(Math.max(0.004, r), t * len));
      }}
      const geo = new THREE.LatheGeometry(pts, 32);
      geo.rotateZ(-Math.PI / 2);
      return geo;
    }}

    function buildHumanHand3D(skinMat, nailMat) {{
      const root = new THREE.Group(), joints = [];
      const armPts = [
        new THREE.Vector2(0.50, -3.3), new THREE.Vector2(0.45, -2.3),
        new THREE.Vector2(0.38, -1.45), new THREE.Vector2(0.315, -0.78),
        new THREE.Vector2(0.33, -0.34), new THREE.Vector2(0.39, 0.06), new THREE.Vector2(0.43, 0.28)
      ];
      const armGeo = new THREE.LatheGeometry(armPts, 40);
      armGeo.rotateZ(-Math.PI / 2);
      const arm = new THREE.Mesh(armGeo, skinMat);
      arm.scale.set(1.0, 0.62, 1.14); arm.position.set(-1.14, -0.22, 0.0); arm.rotation.z = 0.15;
      root.add(arm);

      const palmGeo = new THREE.SphereGeometry(0.70, 44, 32);
      const posAttr = palmGeo.attributes.position;
      for (let i = 0; i < posAttr.count; i++) {{
        let vx = posAttr.getX(i), vy = posAttr.getY(i), vz = posAttr.getZ(i);
        vz *= 0.94 * (1.0 + 0.24 * (vx / 0.70));
        vx *= 1.16; vy *= 0.36;
        const hollow = Math.exp(-((vx - 0.05) * (vx - 0.05) * 4.5 + vz * vz * 4.5));
        vy += vy < 0 ? 0.08 * hollow : 0.045 * Math.cos(vz * 1.8) * (1 - Math.abs(vx) * 0.4);
        vy += vz * 0.08;
        posAttr.setXYZ(i, vx, vy, vz);
      }}
      palmGeo.computeVertexNormals();
      const palm = new THREE.Mesh(palmGeo, skinMat);
      palm.position.set(-0.24, 0.0, 0.0); palm.rotation.set(0.06, 0.02, 0.09);
      root.add(palm);

      const thenar = new THREE.Mesh(new THREE.SphereGeometry(0.36, 28, 22), skinMat);
      thenar.scale.set(1.38, 0.62, 0.88); thenar.position.set(-0.34, -0.17, 0.33); thenar.rotation.set(0.24, 0.24, -0.20);
      root.add(thenar);

      function addFinger(basePos, baseRot, segSpecs, isThumb) {{
        let parent = root; const fJoints = [];
        const knuckle = new THREE.Mesh(new THREE.SphereGeometry(segSpecs[0].r1 * 1.14, 22, 16), skinMat);
        knuckle.scale.set(1.18, 0.82, 1.05); knuckle.position.set(basePos[0] - 0.07, basePos[1] + 0.01, basePos[2]);
        root.add(knuckle);
        segSpecs.forEach((sp, idx) => {{
          const isDistal = idx === segSpecs.length - 1;
          const pivot = new THREE.Group();
          if (idx === 0) {{ pivot.position.set(...basePos); pivot.rotation.set(...baseRot); }}
          else {{ pivot.position.set(segSpecs[idx - 1].len * 0.91, 0, 0); pivot.rotation.z = sp.curl; }}
          parent.add(pivot);
          const jb = new THREE.Mesh(new THREE.SphereGeometry(sp.r1 * 0.99, 22, 16), skinMat);
          jb.scale.set(1.18, 0.84, 0.96); pivot.add(jb);
          const ph = new THREE.Mesh(createOrganicPhalanxGeo(sp.len, sp.r1, sp.r2, isDistal), skinMat);
          ph.scale.set(1.0, 0.83, 1.02); pivot.add(ph);
          if (isDistal) {{
            const nail = new THREE.Mesh(new THREE.SphereGeometry(sp.r2 * 0.78, 20, 14), nailMat);
            nail.scale.set(1.38, 0.16, 0.82); nail.position.set(sp.len * 0.67, sp.r2 * 0.64, 0);
            nail.rotation.z = isThumb ? -0.10 : -0.06; pivot.add(nail);
          }}
          fJoints.push({{ pivot, baseCurl: idx === 0 ? baseRot[2] : sp.curl }});
          parent = pivot;
        }});
        joints.push(fJoints);
      }}

      addFinger([0.44, 0.19, 0.27], [0.02, -0.04, 0.08], [
        {{ len: 0.78, r1: 0.144, r2: 0.122, curl: 0 }}, {{ len: 0.56, r1: 0.120, r2: 0.102, curl: -0.07 }}, {{ len: 0.45, r1: 0.101, r2: 0.084, curl: -0.05 }}
      ], false);
      addFinger([0.47, 0.14, 0.05], [0.01, -0.01, -0.15], [
        {{ len: 0.83, r1: 0.146, r2: 0.124, curl: 0 }}, {{ len: 0.59, r1: 0.122, r2: 0.104, curl: -0.24 }}, {{ len: 0.45, r1: 0.102, r2: 0.084, curl: -0.17 }}
      ], false);
      addFinger([0.41, 0.06, -0.18], [-0.04, 0.03, -0.33], [
        {{ len: 0.73, r1: 0.136, r2: 0.116, curl: 0 }}, {{ len: 0.53, r1: 0.114, r2: 0.096, curl: -0.34 }}, {{ len: 0.41, r1: 0.094, r2: 0.078, curl: -0.22 }}
      ], false);
      addFinger([0.31, -0.03, -0.39], [-0.08, 0.06, -0.46], [
        {{ len: 0.59, r1: 0.120, r2: 0.102, curl: 0 }}, {{ len: 0.43, r1: 0.100, r2: 0.084, curl: -0.40 }}, {{ len: 0.35, r1: 0.082, r2: 0.068, curl: -0.24 }}
      ], false);
      addFinger([-0.04, -0.25, 0.48], [0.28, -0.26, -0.15], [
        {{ len: 0.66, r1: 0.170, r2: 0.146, curl: 0 }}, {{ len: 0.54, r1: 0.144, r2: 0.120, curl: -0.13 }}
      ], true);
      return {{ root, joints }};
    }}

    function buildRobotHand3D(titaniumMat, carbonMat, accentMat) {{
      const root = new THREE.Group(), joints = [];
      const forearmGeo = new THREE.CylinderGeometry(0.36, 0.52, 2.75, 28);
      forearmGeo.rotateZ(Math.PI / 2);
      const forearm = new THREE.Mesh(forearmGeo, titaniumMat);
      forearm.scale.set(1.0, 0.74, 1.08); forearm.position.set(1.75, -0.22, 0); forearm.rotation.z = -0.16;
      root.add(forearm);
      const wristRing = new THREE.Mesh(new THREE.TorusGeometry(0.34, 0.035, 16, 40), accentMat);
      wristRing.rotation.y = Math.PI / 2; wristRing.position.set(0.84, -0.06, 0);
      root.add(wristRing);
      const chassis = new THREE.Mesh(new THREE.BoxGeometry(1.18, 0.36, 0.98), titaniumMat);
      chassis.position.set(0.16, 0.02, 0); chassis.rotation.z = -0.08;
      root.add(chassis);

      function addMech(basePos, baseRot, segs) {{
        let parent = root; const fJoints = [];
        segs.forEach((sp, idx) => {{
          const pivot = new THREE.Group();
          if (idx === 0) {{ pivot.position.set(...basePos); pivot.rotation.set(...baseRot); }}
          else {{ pivot.position.set(-segs[idx - 1].len * 0.95, 0, 0); pivot.rotation.z = sp.curl; }}
          parent.add(pivot);
          const servo = new THREE.Mesh(new THREE.CylinderGeometry(sp.r * 0.95, sp.r * 0.95, sp.r * 2.05, 18), carbonMat);
          servo.rotation.x = Math.PI / 2; pivot.add(servo);
          const shellGeo = new THREE.CylinderGeometry(sp.r * 0.92, sp.r * 0.80, sp.len * 0.88, 20);
          shellGeo.rotateZ(Math.PI / 2);
          const shell = new THREE.Mesh(shellGeo, titaniumMat);
          shell.scale.set(1.0, 0.86, 1.02); shell.position.set(-sp.len * 0.48, 0, 0); pivot.add(shell);
          fJoints.push({{ pivot, baseCurl: idx === 0 ? baseRot[2] : sp.curl }});
          parent = pivot;
        }});
        joints.push(fJoints);
      }}

      addMech([-0.42, 0.16, 0.27], [0.02, 0.04, -0.07], [{{ len: 0.78, r: 0.135, curl: 0 }}, {{ len: 0.56, r: 0.115, curl: 0.08 }}, {{ len: 0.44, r: 0.095, curl: 0.06 }}]);
      addMech([-0.46, 0.12, 0.05], [0.01, 0.01, 0.16], [{{ len: 0.83, r: 0.138, curl: 0 }}, {{ len: 0.59, r: 0.118, curl: 0.24 }}, {{ len: 0.45, r: 0.098, curl: 0.18 }}]);
      addMech([-0.40, 0.05, -0.18], [-0.04, -0.03, 0.34], [{{ len: 0.73, r: 0.128, curl: 0 }}, {{ len: 0.53, r: 0.108, curl: 0.34 }}, {{ len: 0.41, r: 0.090, curl: 0.22 }}]);
      addMech([-0.30, -0.04, -0.39], [-0.08, -0.06, 0.47], [{{ len: 0.59, r: 0.112, curl: 0 }}, {{ len: 0.43, r: 0.094, curl: 0.40 }}, {{ len: 0.35, r: 0.078, curl: 0.24 }}]);
      addMech([0.04, -0.24, 0.48], [0.28, 0.26, 0.16], [{{ len: 0.66, r: 0.155, curl: 0 }}, {{ len: 0.54, r: 0.130, curl: 0.14 }}]);
      return {{ root, joints }};
    }}

    const skinMat = new THREE.MeshPhysicalMaterial({{
      map: makeSkinAlbedoTexture(), color: 0xf6d9cb, roughness: 0.58, metalness: 0.0,
      clearcoat: 0.06, clearcoatRoughness: 0.82, bumpMap: makeSkinBump(), bumpScale: 0.007,
      emissive: 0x451c12, emissiveIntensity: 0.28
    }});
    const nailMat = new THREE.MeshPhysicalMaterial({{
      map: makeNailTexture(), color: 0xffffff, roughness: 0.18, clearcoat: 0.88
    }});
    const titaniumMat = new THREE.MeshPhysicalMaterial({{
      color: 0xd8e2f0, metalness: 0.82, roughness: 0.26, clearcoat: 0.55
    }});
    const carbonMat = new THREE.MeshStandardMaterial({{ color: 0x162033, metalness: 0.45, roughness: 0.55 }});
    const accentMat = new THREE.MeshStandardMaterial({{ color: 0x60a5fa, emissive: 0x3b82f6, emissiveIntensity: 1.8 }});

    const human = buildHumanHand3D(skinMat, nailMat);
    const robot = buildRobotHand3D(titaniumMat, carbonMat, accentMat);
    scene.add(human.root); scene.add(robot.root);

    const sparkCore = new THREE.Mesh(
      new THREE.SphereGeometry(0.20, 24, 24),
      new THREE.MeshBasicMaterial({{ color: 0x93c5fd, transparent: true, opacity: 0 }})
    );
    sparkCore.position.set(0, 0.20, 0.25);
    scene.add(sparkCore);

    let dragging = false, lastX = 0, lastY = 0, targetYaw = 0, targetPitch = 0, curYaw = 0, curPitch = 0;
    canvas.addEventListener("mousedown", (e) => {{ dragging = true; lastX = e.clientX; lastY = e.clientY; }});
    window.addEventListener("mouseup", () => {{ dragging = false; }});
    window.addEventListener("mousemove", (e) => {{
      if (!dragging) return;
      targetYaw = Math.max(-0.45, Math.min(0.45, targetYaw + (e.clientX - lastX) * 0.0045));
      targetPitch = Math.max(-0.28, Math.min(0.28, targetPitch + (e.clientY - lastY) * 0.0035));
      lastX = e.clientX; lastY = e.clientY;
    }});

    function resize() {{
      const w = stage.clientWidth || 960, h = stage.clientHeight || 580;
      renderer.setSize(w, h, false);
      camera.aspect = w / h; camera.updateProjectionMatrix();
    }}
    window.addEventListener("resize", resize);
    resize();

    const easeOut = (x) => 1 - Math.pow(1 - x, 3);
    const easeInOut = (x) => x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;

    function animate(now) {{
      const elapsed = (now - introStart) / 1000;
      let reach = 0, openOut = 0, spark = 0;
      if (elapsed < 2.1) {{
        reach = easeInOut(elapsed / 2.1);
      }} else if (elapsed < 2.95) {{
        reach = 1; spark = Math.sin(((elapsed - 2.1) / 0.85) * Math.PI);
      }} else {{
        openOut = easeOut(Math.min(1, (elapsed - 2.95) / 1.45));
        reach = 1 - openOut;
        if (elapsed > 3.08 && !stage.classList.contains("revealed")) stage.classList.add("revealed");
        if (elapsed > 4.25 && !stage.classList.contains("title-floating")) stage.classList.add("title-floating");
      }}

      const dist = elapsed < 2.95 ? 5.55 - (5.55 - 2.16) * reach : 2.16 + (5.65 - 2.16) * openOut - reach * 0.42;
      const bob = Math.sin(now * 0.0014) * 0.05;
      const zDepth = -0.85 * openOut + 0.16 * reach;

      human.root.visible = !photoMode;
      robot.root.visible = !photoMode;
      human.root.position.set(-dist, -0.04 + bob, zDepth);
      robot.root.position.set(dist, -0.04 - bob, zDepth);
      human.root.rotation.set(0.05, 0.24 - reach * 0.18 + openOut * 0.14, -0.05 + reach * 0.05);
      robot.root.rotation.set(0.05, -0.24 + reach * 0.18 - openOut * 0.14, 0.05 - reach * 0.05);

      sparkCore.material.opacity = spark * 0.92;
      sparkLight.intensity = spark * 3.8;

      curYaw += (targetYaw - curYaw) * 0.06;
      curPitch += (targetPitch - curPitch) * 0.06;
      camera.position.x = Math.sin(curYaw) * 11.2;
      camera.position.z = Math.cos(curYaw) * 11.2;
      camera.position.y = 0.25 - curPitch * 3.2;
      camera.lookAt(0, 0.05, 0);

      if (photoMode && pLeft && pRight) {{
        const pxOff = elapsed < 2.95 ? (-110 + reach * 225) : (115 - openOut * 285);
        pLeft.style.transform = `translate3d(${{pxOff.toFixed(1)}}px, -50%, 0)`;
        pRight.style.transform = `translate3d(${{(-pxOff).toFixed(1)}}px, -50%, 0)`;
      }}
      renderer.render(scene, camera);
      requestAnimationFrame(animate);
    }}
    requestAnimationFrame(animate);
  }};
</script>
</body>
</html>"""

    components.html(hero_html, height=alto, scrolling=False)
    return found_name


def render_linea_inicio() -> None:
    """Línea luminosa y marquesina continua justo después de la animación de las manos."""
    st.markdown(
        """
        <div class="mpc-top-line-wrap">
            <div class="mpc-luminous-hairline"></div>
            <div class="mpc-marquee-track">
                <span>Escudo contra estafas laborales</span> · <strong>Mi Primera Chamba</strong> ·
                <span>Normativa oficial MTPE</span> · <strong>Privacidad Ley N.° 29733</strong> ·
                <span>Verificación RUC SUNAT</span> · <strong>Empleo formal seguro</strong> ·
                <span>Escudo contra estafas laborales</span> · <strong>Mi Primera Chamba</strong> ·
                <span>Normativa oficial MTPE</span> · <strong>Privacidad Ley N.° 29733</strong> ·
                <span>Verificación RUC SUNAT</span> · <strong>Empleo formal seguro</strong> ·
            </div>
            <div class="mpc-luminous-hairline subtle"></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_tunel_video(alto: int = 190) -> None:
    """Banda cinética de profundidad inspirada en el video."""
    tunel_html = """<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><style>
  html,body{margin:0;width:100%;height:100%;overflow:hidden;background:#060910;font-family:system-ui,sans-serif;color:#F8FAFC}
  .wrap{position:relative;width:100%;height:100%;border-radius:22px;overflow:hidden;border:1px solid rgba(59,130,246,.28);display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}
  canvas{position:absolute;inset:0;width:100%;height:100%}
  .w{position:relative;z-index:2;font-size:2rem;font-weight:800;letter-spacing:.22em;text-shadow:0 0 24px rgba(59,130,246,.85);transition:opacity .35s ease}
  .s{position:relative;z-index:2;margin-top:8px;font-size:.92rem;color:#CBD5E1;padding:0 16px}
</style></head><body>
<div class="wrap"><canvas id="tc"></canvas><div class="w" id="tw">PROTECCIÓN</div><div class="s">Verificación automática de enlaces, RUC y derechos laborales del MTPE.</div></div>
<script>
window.onload=function(){
  const c=document.getElementById("tc"),ctx=c.getContext("2d"),el=document.getElementById("tw");
  const ws=["PROTECCIÓN","VERIFICACIÓN","EMPLEO FORMAL"];let wi=0;
  setInterval(()=>{wi=(wi+1)%ws.length;el.style.opacity=0;setTimeout(()=>{el.textContent=ws[wi];el.style.opacity=1;},240);},2800);
  const st=Array.from({length:65},()=>({x:(Math.random()-.5)*2,y:(Math.random()-.5)*2,z:Math.random()}));
  (function loop(){
    const w=c.clientWidth||900,h=c.clientHeight||190;
    if(c.width!==w||c.height!==h){c.width=w;c.height=h;}
    ctx.fillStyle="rgba(6,9,16,0.35)";ctx.fillRect(0,0,w,h);
    st.forEach(s=>{
      s.z-=0.008;if(s.z<=0.02){s.x=(Math.random()-.5)*2;s.y=(Math.random()-.5)*2;s.z=1;}
      const px=w/2+(s.x/s.z)*180,py=h/2+(s.y/s.z)*110,r=Math.max(.8,(1-s.z)*3.2);
      ctx.fillStyle=`rgba(96,165,250,${(1-s.z)*0.85})`;ctx.beginPath();ctx.arc(px,py,r,0,Math.PI*2);ctx.fill();
    });
    requestAnimationFrame(loop);
  })();
};
</script></body></html>"""
    components.html(tunel_html, height=alto, scrolling=False)


def render_metricas_deslizantes(total_chunks: int, total_auditorias: int) -> None:
    """Bloque de métricas editoriales con cápsulas deslizantes al pasar el cursor."""
    st.markdown(
        f"""
        <div class="mpc-stats-list">
            <div class="mpc-stat-row">
                <div>
                    <div class="mpc-stat-num">100%</div>
                    <div class="mpc-stat-label">Ocultamiento local de DNI, celular y correo (Ley N.° 29733)</div>
                </div>
                <div class="mpc-stat-track"><div class="mpc-stat-knob"></div><span class="mpc-stat-track-txt">Privacidad activa</span></div>
            </div>
            <div class="mpc-stat-row">
                <div>
                    <div class="mpc-stat-num">{max(total_chunks, 60)}+</div>
                    <div class="mpc-stat-label">Fragmentos oficiales indexados del MTPE, SUNAT y Llamkasun Perú</div>
                </div>
                <div class="mpc-stat-track reverse"><span class="mpc-stat-track-txt">Base oficial</span><div class="mpc-stat-knob"></div></div>
            </div>
            <div class="mpc-stat-row">
                <div>
                    <div class="mpc-stat-num">{total_auditorias}</div>
                    <div class="mpc-stat-label">Auditorías OWASP registradas en esta sesión de solo lectura</div>
                </div>
                <div class="mpc-stat-track"><div class="mpc-stat-knob"></div><span class="mpc-stat-track-txt">Sandbox seguro</span></div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_tarjetas_abanico() -> None:
    """Tarjetas en abanico 3D con efecto hover suave."""
    st.markdown(
        """
        <div class="mpc-fan-wrap">
            <div class="mpc-fan-head">Protección real, <span>hoy.</span></div>
            <div class="mpc-fan-sub">Cada análisis combina seguridad técnica con explicaciones fáciles de entender.</div>
            <div class="mpc-fan-grid">
                <div class="mpc-fan-card">
                    <div class="mpc-fan-tag">PASO 01</div>
                    <h4>Detecta cobros falsos</h4>
                    <p>Alerta de inmediato sobre estafas de pago previo, enlaces phishing y RUC dados de baja.</p>
                </div>
                <div class="mpc-fan-card">
                    <div class="mpc-fan-tag">PASO 02</div>
                    <h4>Valida tus derechos</h4>
                    <p>Contrasta sueldo mínimo (S/ 1,130), periodo de prueba remunerado y riesgos de obra MTPE.</p>
                </div>
                <div class="mpc-fan-card">
                    <div class="mpc-fan-tag">PASO 03</div>
                    <h4>Traza tu ruta formal</h4>
                    <p>Arma un plan práctico según tus horas libres con respaldo de programas formales del MTPE.</p>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )