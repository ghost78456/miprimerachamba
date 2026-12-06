"""
theme.py · Identidad visual, fondo 3D de partículas y escena WebGL para Mi Primera Chamba
Compatible con Streamlit Cloud (https://share.streamlit.io/) sin dependencias extra.
"""
from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components

PALETTE = {
    "bg_base": "#080C14",
    "bg_card": "#101622",
    "primary": "#3B82F6",
    "primary_light": "#60A5FA",
    "primary_soft": "#93C5FD",
    "text_main": "#F8FAFC",
    "text_muted": "#94A3B8",
}


def cargar_css(ruta_css: str = "styles.css") -> None:
    """Carga la hoja de estilos externa de forma segura."""
    archivo = Path(__file__).resolve().parent / ruta_css
    if archivo.exists():
        css = archivo.read_text(encoding="utf-8")
        st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def render_fondo_particulas() -> None:
    """Renderiza el campo 3D de puntos detrás de la app sin tapar la interfaz."""
    html = """
    <script>
    (function () {
        try {
            const win = window.parent;
            const doc = win.document;

            if (win.__mpcBgRaf) {
                win.cancelAnimationFrame(win.__mpcBgRaf);
                win.__mpcBgRaf = null;
            }
            const viejo = doc.getElementById("mpc-bg-particles");
            if (viejo) viejo.remove();

            const canvas = doc.createElement("canvas");
            canvas.id = "mpc-bg-particles";
            Object.assign(canvas.style, {
                position: "fixed",
                top: "0",
                left: "0",
                width: "100vw",
                height: "100vh",
                zIndex: "1",
                pointerEvents: "none",
                background: "transparent"
            });

            doc.body.insertBefore(canvas, doc.body.firstChild);
            const root = doc.getElementById("root");
            if (root) {
                root.style.position = "relative";
                root.style.zIndex = "2";
                root.style.background = "transparent";
            }

            const ctx = canvas.getContext("2d");
            const COLORS = ["#3B82F6", "#60A5FA", "#93C5FD", "#F8FAFC"];
            let w = 0, h = 0, dpr = Math.min(win.devicePixelRatio || 1, 2);

            function resize() {
                w = win.innerWidth;
                h = win.innerHeight;
                canvas.width = Math.floor(w * dpr);
                canvas.height = Math.floor(h * dpr);
                ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
            }
            resize();
            if (win.__mpcBgResize) {
                win.removeEventListener("resize", win.__mpcBgResize);
            }
            win.__mpcBgResize = resize;
            win.addEventListener("resize", resize);

            const N = 220;
            const pts = Array.from({ length: N }, (_, i) => {
                const phi = Math.acos(1 - (2 * (i + 0.5)) / N);
                const theta = Math.PI * (1 + Math.sqrt(5)) * i;
                return {
                    sx: Math.sin(phi) * Math.cos(theta),
                    sy: Math.cos(phi),
                    sz: Math.sin(phi) * Math.sin(theta),
                    fx: (Math.random() - 0.5) * 2.4,
                    fy: (Math.random() - 0.5) * 1.8,
                    fz: (Math.random() - 0.5) * 2.0,
                    r: 1.2 + Math.random() * 2.1,
                    col: COLORS[i % COLORS.length],
                    phase: Math.random() * Math.PI * 2
                };
            });

            let t = 0;
            function draw() {
                t += 0.0055;
                ctx.clearRect(0, 0, w, h);

                const scroller = doc.querySelector('[data-testid="stAppViewContainer"]') || doc.documentElement;
                const maxS = Math.max(1, (scroller.scrollHeight || doc.documentElement.scrollHeight) - h);
                const s = Math.min(1, Math.max(0, (scroller.scrollTop || win.scrollY || 0) / maxS));

                const cx = w * 0.5;
                const cy = h * 0.5;
                const scale = Math.min(w, h) * 0.38;
                const cosY = Math.cos(t * 0.7 + s * 1.4);
                const sinY = Math.sin(t * 0.7 + s * 1.4);

                for (const p of pts) {
                    const bx = p.sx * (1 - s) + p.fx * s;
                    const by = p.sy * (1 - s) + p.fy * s + Math.sin(t + p.phase) * 0.04;
                    const bz = p.sz * (1 - s) + p.fz * s;

                    const rx = bx * cosY - bz * sinY;
                    const rz = bx * sinY + bz * cosY;
                    const depth = 2.6 / (2.6 - rz);
                    const px = cx + rx * scale * depth;
                    const py = cy + by * scale * depth;
                    const rad = Math.max(0.7, p.r * depth);
                    const alpha = Math.min(0.82, Math.max(0.14, (depth - 0.55) * 0.72));

                    ctx.beginPath();
                    ctx.fillStyle = p.col;
                    ctx.globalAlpha = alpha;
                    ctx.shadowColor = p.col;
                    ctx.shadowBlur = rad * 3.2;
                    ctx.arc(px, py, rad, 0, Math.PI * 2);
                    ctx.fill();
                }

                ctx.globalAlpha = 1;
                ctx.shadowBlur = 0;
                win.__mpcBgRaf = win.requestAnimationFrame(draw);
            }

            draw();
        } catch (err) {
            console.warn("Fondo de partículas desactivado por política del navegador:", err);
        }
    })();
    </script>
    """
    components.html(html, height=0, width=0, scrolling=False)


def _buscar_imagen_hero(nombre_imagen: str) -> Path | None:
    base = Path(__file__).resolve().parent
    for candidato in (base / nombre_imagen, base / "assets" / nombre_imagen):
        if candidato.exists() and candidato.is_file():
            return candidato
    return None


def render_hero_3d(nombre_imagen: str = "image_be8525.png") -> str | None:
    """
    Escena 3D WebGL (Three.js PBR):
    Acto 1: Mano humana anatómica + mano robótica acercándose hasta el destello #3B82F6.
    Acto 2: Retirada lateral amplia y revelado flotante de 'Mi Primera Chamba'.
    """
    encontrada = _buscar_imagen_hero(nombre_imagen)

    hero_html = """<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,700;12..96,800&family=Plus+Jakarta+Sans:wght@400;500;600&display=swap" rel="stylesheet">
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body {
    width: 100%;
    height: 100%;
    overflow: hidden;
    background: transparent;
    color: #F8FAFC;
    font-family: 'Plus Jakarta Sans', system-ui, sans-serif;
  }
  .stage {
    position: relative;
    width: 100%;
    height: 540px;
    border-radius: 26px;
    overflow: hidden;
    background:
      radial-gradient(ellipse 68% 60% at 50% 48%, rgba(59, 130, 246, 0.16) 0%, rgba(16, 22, 34, 0.72) 55%, rgba(8, 12, 20, 0.94) 100%);
    border: 1px solid rgba(255, 255, 255, 0.09);
    box-shadow: 0 24px 60px rgba(0, 0, 0, 0.45);
    user-select: none;
  }
  #three-canvas {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    display: block;
    cursor: grab;
  }
  #three-canvas:active { cursor: grabbing; }

  .center-overlay {
    position: absolute;
    inset: 0;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
    padding: 0 28px;
    pointer-events: none;
    opacity: 0;
    transform: translateY(16px) scale(0.96);
    transition: opacity 1.1s cubic-bezier(0.22, 1, 0.36, 1), transform 1.1s cubic-bezier(0.22, 1, 0.36, 1);
    z-index: 3;
  }
  .center-overlay.visible {
    opacity: 1;
    transform: translateY(0) scale(1);
  }
  .title-aura {
    position: absolute;
    width: min(520px, 80vw);
    height: 180px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(59, 130, 246, 0.28) 0%, rgba(59, 130, 246, 0) 70%);
    filter: blur(26px);
    z-index: -1;
    opacity: 0.75;
  }
  .hero-brand {
    font-family: 'Bricolage Grotesque', 'Plus Jakarta Sans', sans-serif;
    font-size: clamp(2.6rem, 6.2vw, 4.7rem);
    font-weight: 800;
    letter-spacing: -0.035em;
    line-height: 1.04;
    text-shadow: 0 10px 34px rgba(8, 12, 20, 0.85);
    display: inline-flex;
    flex-wrap: wrap;
    justify-content: center;
    gap: 0.24em;
  }
  .w-first {
    display: inline-block;
    font-weight: 700;
    background: linear-gradient(180deg, #FFFFFF 0%, #CBD5E1 100%);
    -webkit-background-clip: text;
    background-clip: text;
    -webkit-text-fill-color: transparent;
  }
  .w-second {
    display: inline-block;
    font-weight: 800;
    background: linear-gradient(110deg, #93C5FD 0%, #3B82F6 48%, #60A5FA 100%);
    -webkit-background-clip: text;
    background-clip: text;
    -webkit-text-fill-color: transparent;
    filter: drop-shadow(0 0 22px rgba(59, 130, 246, 0.42));
  }
  .hero-beam {
    width: 0;
    height: 2px;
    margin: 18px auto 16px;
    border-radius: 999px;
    background: linear-gradient(90deg, transparent 0%, #60A5FA 50%, transparent 100%);
    box-shadow: 0 0 16px rgba(96, 165, 250, 0.75);
    transition: width 1.1s cubic-bezier(0.22, 1, 0.36, 1) 0.25s;
  }
  .center-overlay.visible .hero-beam {
    width: min(320px, 60vw);
  }
  .hero-sub {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: clamp(1rem, 1.9vw, 1.24rem);
    font-weight: 400;
    letter-spacing: 0.08em;
    color: #CBD5E1;
    text-shadow: 0 4px 18px rgba(8, 12, 20, 0.9);
  }

  /* Flotación suave que inicia después de apartarse las manos */
  .title-floating .hero-brand {
    animation: titleFloatY 4.6s ease-in-out infinite;
  }
  .title-floating .w-first {
    animation: wordWave 4.6s ease-in-out infinite;
  }
  .title-floating .w-second {
    animation: wordWave 4.6s ease-in-out 0.45s infinite;
  }
  .title-floating .title-aura {
    animation: auraPulse 4.6s ease-in-out infinite;
  }
  @keyframes titleFloatY {
    0%, 100% { transform: translateY(0px); }
    50% { transform: translateY(-9px); }
  }
  @keyframes wordWave {
    0%, 100% { transform: translateY(0px); }
    50% { transform: translateY(-4px); }
  }
  @keyframes auraPulse {
    0%, 100% { opacity: 0.65; transform: scale(1); }
    50% { opacity: 1; transform: scale(1.08); }
  }

  .replay-btn {
    position: absolute;
    right: 18px;
    bottom: 16px;
    z-index: 5;
    background: rgba(16, 22, 34, 0.72);
    color: #CBD5E1;
    border: 1px solid rgba(96, 165, 250, 0.32);
    border-radius: 999px;
    padding: 7px 14px;
    font-size: 0.8rem;
    font-family: 'Plus Jakarta Sans', sans-serif;
    cursor: pointer;
    backdrop-filter: blur(8px);
    transition: background 0.2s, color 0.2s, border-color 0.2s;
  }
  .replay-btn:hover {
    background: rgba(59, 130, 246, 0.24);
    color: #F8FAFC;
    border-color: #60A5FA;
  }

  @media (prefers-reduced-motion: reduce) {
    .title-floating .hero-brand,
    .title-floating .w-first,
    .title-floating .w-second,
    .title-floating .title-aura { animation: none !important; }
  }
</style>
</head>
<body>
  <div class="stage">
    <canvas id="three-canvas"></canvas>
    <div id="overlay" class="center-overlay">
      <div class="title-aura"></div>
      <div class="hero-brand">
        <span class="w-first">Mi Primera</span>
        <span class="w-second">Chamba</span>
      </div>
      <div class="hero-beam"></div>
      <div class="hero-sub">Escudo contra estafas laborales</div>
    </div>
    <button id="replayBtn" class="replay-btn" type="button">↻ Repetir entrada</button>
  </div>

<script type="module">
import * as THREE from 'https://cdn.jsdelivr.net/npm/three@0.164.1/build/three.module.js';

const canvas = document.getElementById('three-canvas');
const overlay = document.getElementById('overlay');
const replayBtn = document.getElementById('replayBtn');

let renderer;
try {
  renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' });
} catch (e) {
  overlay.classList.add('visible', 'title-floating');
  throw e;
}

renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.15;

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(34, 16 / 9, 0.1, 100);
camera.position.set(0, 0.15, 11.2);

function onResize() {
  const rect = canvas.parentElement.getBoundingClientRect();
  const w = Math.max(320, rect.width);
  const h = Math.max(300, rect.height);
  renderer.setSize(w, h, false);
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
}
onResize();
window.addEventListener('resize', onResize);

// Iluminación de estudio equilibrada (cálida a la izquierda para piel, fría/azul a la derecha para titanio)
scene.add(new THREE.AmbientLight(0x94a3b8, 0.55));

const warmKey = new THREE.DirectionalLight(0xffe7d1, 2.2);
warmKey.position.set(-6, 5, 6);
scene.add(warmKey);

const coolKey = new THREE.DirectionalLight(0x93c5fd, 2.1);
coolKey.position.set(6, 4.5, 6);
scene.add(coolKey);

const rimLight = new THREE.DirectionalLight(0x3b82f6, 1.45);
rimLight.position.set(0, -4, -6);
scene.add(rimLight);

const sparkLight = new THREE.PointLight(0x60a5fa, 0, 10);
sparkLight.position.set(0, 0.1, 1.2);
scene.add(sparkLight);

// Textura orgánica de piel para la mano humana
function makeSkinTexture() {
  const c = document.createElement('canvas');
  c.width = 256; c.height = 256;
  const ctx = c.getContext('2d');
  const g = ctx.createLinearGradient(0, 0, 256, 256);
  g.addColorStop(0, '#e3b69b');
  g.addColorStop(0.55, '#d59e80');
  g.addColorStop(1, '#bf8568');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 1800; i++) {
    ctx.fillStyle = i % 2 ? 'rgba(255,235,220,0.05)' : 'rgba(120,65,45,0.045)';
    ctx.fillRect(Math.random() * 256, Math.random() * 256, 2, 2);
  }
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function createOrganicPhalanx(rBase, rTip, length, isTip) {
  const pts = [];
  const steps = 14;
  for (let i = 0; i <= steps; i++) {
    const t = i / steps;
    const y = t * length;
    let r = rBase + (rTip - rBase) * t;
    if (isTip && t > 0.72) {
      const k = (t - 0.72) / 0.28;
      r *= Math.cos(k * Math.PI * 0.48);
    } else if (t < 0.12) {
      r *= 0.92 + 0.08 * (t / 0.12);
    }
    pts.push(new THREE.Vector2(Math.max(0.015, r), y));
  }
  const geo = new THREE.LatheGeometry(pts, 20);
  geo.rotateZ(-Math.PI / 2);
  return geo;
}

function buildHumanHand() {
  const group = new THREE.Group();
  const skinMat = new THREE.MeshStandardMaterial({
    map: makeSkinTexture(),
    roughness: 0.62,
    metalness: 0.02,
  });
  const nailMat = new THREE.MeshStandardMaterial({
    color: 0xf6dcd2,
    roughness: 0.26,
    metalness: 0.05,
  });

  // Antebrazo y muñeca orgánica
  const wrist = new THREE.Mesh(createOrganicPhalanx(0.68, 0.56, 2.3, false), skinMat);
  wrist.position.set(-4.05, -0.18, 0);
  wrist.scale.set(1, 0.78, 1.12);
  group.add(wrist);

  // Palma esculpida con dorso arqueado
  const palmShape = new THREE.Shape();
  palmShape.moveTo(-1.85, -0.58);
  palmShape.quadraticCurveTo(-0.9, -0.78, 0.1, -0.62);
  palmShape.quadraticCurveTo(0.42, -0.35, 0.35, 0.38);
  palmShape.quadraticCurveTo(-0.55, 0.64, -1.8, 0.52);
  palmShape.closePath();

  const palmGeo = new THREE.ExtrudeGeometry(palmShape, {
    depth: 0.48,
    bevelEnabled: true,
    bevelThickness: 0.22,
    bevelSize: 0.18,
    bevelSegments: 8,
    curveSegments: 16
  });
  palmGeo.translate(0, 0, -0.24);
  const palm = new THREE.Mesh(palmGeo, skinMat);
  palm.rotation.x = 0.22;
  group.add(palm);

  // Dedos orgánicos continuos
  const fingers = [
    { y: 0.36, z: 0.26, len: [0.82, 0.56, 0.44], r: 0.175, rotZ: 0.08, curl: [-0.05, -0.14, -0.16] }, // Índice extendido
    { y: 0.10, z: 0.04, len: [0.88, 0.60, 0.45], r: 0.18, rotZ: -0.06, curl: [-0.14, -0.24, -0.24] },
    { y: -0.18, z: -0.18, len: [0.80, 0.54, 0.42], r: 0.17, rotZ: -0.18, curl: [-0.22, -0.30, -0.26] },
    { y: -0.44, z: -0.38, len: [0.64, 0.44, 0.36], r: 0.15, rotZ: -0.28, curl: [-0.28, -0.34, -0.28] },
  ];

  fingers.forEach((f) => {
    const base = new THREE.Group();
    base.position.set(0.32, f.y, f.z);
    base.rotation.z = f.rotZ;

    let parent = base;
    let curR = f.r;
    f.len.forEach((segLen, idx) => {
      const joint = new THREE.Group();
      joint.rotation.z = f.curl[idx];
      const nextR = curR * 0.84;
      const seg = new THREE.Mesh(createOrganicPhalanx(curR, nextR, segLen, idx === 2), skinMat);
      joint.add(seg);

      const knuckle = new THREE.Mesh(new THREE.SphereGeometry(curR * 0.98, 14, 14), skinMat);
      joint.add(knuckle);

      if (idx === 2) {
        const nail = new THREE.Mesh(new THREE.BoxGeometry(segLen * 0.46, 0.04, nextR * 1.18), nailMat);
        nail.position.set(segLen * 0.66, nextR * 0.72, 0);
        nail.rotation.z = -0.12;
        joint.add(nail);
      }

      parent.add(joint);
      const tipAnchor = new THREE.Group();
      tipAnchor.position.set(segLen * 0.94, 0, 0);
      joint.add(tipAnchor);
      parent = tipAnchor;
      curR = nextR;
    });
    group.add(base);
  });

  // Pulgar anatómico
  const thumb = new THREE.Group();
  thumb.position.set(-0.52, -0.54, 0.34);
  thumb.rotation.set(0.35, -0.22, -0.48);
  const t1 = new THREE.Mesh(createOrganicPhalanx(0.24, 0.20, 0.72, false), skinMat);
  thumb.add(t1);
  const t2 = new THREE.Mesh(createOrganicPhalanx(0.19, 0.15, 0.56, true), skinMat);
  t2.position.set(0.68, 0, 0);
  t2.rotation.z = 0.24;
  thumb.add(t2);
  group.add(thumb);

  group.rotation.set(0.08, 0.18, -0.04);
  return group;
}

function buildRobotHand() {
  const group = new THREE.Group();
  const titaniumMat = new THREE.MeshStandardMaterial({
    color: 0xdbeafe,
    roughness: 0.24,
    metalness: 0.84,
  });
  const carbonMat = new THREE.MeshStandardMaterial({
    color: 0x1e293b,
    roughness: 0.48,
    metalness: 0.55,
  });
  const glowMat = new THREE.MeshStandardMaterial({
    color: 0x60a5fa,
    emissive: 0x3b82f6,
    emissiveIntensity: 1.9,
    roughness: 0.2,
  });

  // Antebrazo robótico + anillo LED azul
  const forearm = new THREE.Mesh(new THREE.CylinderGeometry(0.58, 0.72, 2.35, 24), titaniumMat);
  forearm.rotation.z = Math.PI / 2;
  forearm.position.set(2.95, -0.15, 0);
  group.add(forearm);

  const ledRing = new THREE.Mesh(new THREE.TorusGeometry(0.59, 0.045, 12, 32), glowMat);
  ledRing.rotation.y = Math.PI / 2;
  ledRing.position.set(1.88, -0.15, 0);
  group.add(ledRing);

  // Chasis de palma mecanizada
  const core = new THREE.Mesh(new THREE.BoxGeometry(1.75, 1.18, 0.56), carbonMat);
  core.position.set(0.88, -0.05, 0);
  group.add(core);

  const dorsalPlate = new THREE.Mesh(new THREE.BoxGeometry(1.62, 1.04, 0.66), titaniumMat);
  dorsalPlate.position.set(0.88, -0.02, 0.04);
  group.add(dorsalPlate);

  // Dedos articulados con servos y placas de titanio
  const rFingers = [
    { y: 0.36, z: 0.25, len: [0.82, 0.56, 0.44], rotZ: -0.06, curl: [0.06, 0.14, 0.16] },
    { y: 0.08, z: 0.03, len: [0.86, 0.58, 0.45], rotZ: 0.08, curl: [0.16, 0.25, 0.24] },
    { y: -0.19, z: -0.18, len: [0.78, 0.52, 0.41], rotZ: 0.19, curl: [0.24, 0.30, 0.26] },
    { y: -0.44, z: -0.37, len: [0.64, 0.44, 0.34], rotZ: 0.28, curl: [0.30, 0.34, 0.28] },
  ];

  rFingers.forEach((f) => {
    const base = new THREE.Group();
    base.position.set(0.02, f.y, f.z);
    base.rotation.z = f.rotZ;

    let parent = base;
    let r = 0.155;
    f.len.forEach((segLen, idx) => {
      const joint = new THREE.Group();
      joint.rotation.z = f.curl[idx];

      const servo = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.92, r * 0.92, r * 1.9, 14), carbonMat);
      servo.rotation.x = Math.PI / 2;
      joint.add(servo);

      const plate = new THREE.Mesh(new THREE.CapsuleGeometry(r * 0.85, Math.max(0.15, segLen - r * 1.3), 8, 14), titaniumMat);
      plate.rotation.z = Math.PI / 2;
      plate.position.set(-segLen * 0.5, 0, 0);
      joint.add(plate);

      if (idx === 0) {
        const pin = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, r * 2.05, 10), glowMat);
        pin.rotation.x = Math.PI / 2;
        joint.add(pin);
      }

      parent.add(joint);
      const nextAnchor = new THREE.Group();
      nextAnchor.position.set(-segLen * 0.95, 0, 0);
      joint.add(nextAnchor);
      parent = nextAnchor;
      r *= 0.86;
    });
    group.add(base);
  });

  // Pulgar robótico
  const thumb = new THREE.Group();
  thumb.position.set(0.65, -0.54, 0.34);
  thumb.rotation.set(0.32, 0.22, 0.52);
  const rt1 = new THREE.Mesh(new THREE.CapsuleGeometry(0.18, 0.48, 8, 14), titaniumMat);
  rt1.rotation.z = Math.PI / 2;
  rt1.position.set(-0.36, 0, 0);
  thumb.add(rt1);
  const rt2 = new THREE.Mesh(new THREE.CapsuleGeometry(0.15, 0.38, 8, 14), carbonMat);
  rt2.rotation.z = Math.PI / 2;
  rt2.position.set(-0.92, 0.08, 0);
  rt2.rotation.z = Math.PI / 2 - 0.24;
  thumb.add(rt2);
  group.add(thumb);

  group.rotation.set(0.08, -0.18, 0.04);
  return group;
}

const leftHand = buildHumanHand();
const rightHand = buildRobotHand();
scene.add(leftHand, rightHand);

// Destello energético central y onda expansiva
const sparkCore = new THREE.Mesh(
  new THREE.SphereGeometry(0.14, 24, 24),
  new THREE.MeshBasicMaterial({ color: 0x93c5fd, transparent: true, opacity: 0 })
);
sparkCore.position.set(0, 0.22, 0.35);
scene.add(sparkCore);

const shockRing = new THREE.Mesh(
  new THREE.RingGeometry(0.16, 0.22, 48),
  new THREE.MeshBasicMaterial({ color: 0x60a5fa, side: THREE.DoubleSide, transparent: true, opacity: 0 })
);
shockRing.position.set(0, 0.22, 0.35);
scene.add(shockRing);

// Partículas sutiles flotando en la escena 3D
const pCount = 90;
const pPos = new Float32Array(pCount * 3);
for (let i = 0; i < pCount; i++) {
  pPos[i * 3] = (Math.random() - 0.5) * 14;
  pPos[i * 3 + 1] = (Math.random() - 0.5) * 7;
  pPos[i * 3 + 2] = (Math.random() - 0.5) * 6 - 1;
}
const pGeo = new THREE.BufferGeometry();
pGeo.setAttribute('position', new THREE.BufferAttribute(pPos, 3));
const pCloud = new THREE.Points(
  pGeo,
  new THREE.PointsMaterial({ color: 0x60a5fa, size: 0.06, transparent: true, opacity: 0.55 })
);
scene.add(pCloud);

// Interacción suave con mouse/arrastre
let targetRotX = 0, targetRotY = 0;
let isDrag = false, prevX = 0, prevY = 0;

canvas.addEventListener('pointerdown', (e) => { isDrag = true; prevX = e.clientX; prevY = e.clientY; });
window.addEventListener('pointerup', () => { isDrag = false; });
window.addEventListener('pointermove', (e) => {
  if (isDrag) {
    targetRotY = Math.max(-0.45, Math.min(0.45, targetRotY + (e.clientX - prevX) * 0.004));
    targetRotX = Math.max(-0.25, Math.min(0.25, targetRotX + (e.clientY - prevY) * 0.004));
    prevX = e.clientX; prevY = e.clientY;
  }
});

let startTime = performance.now();
function resetIntro() {
  startTime = performance.now();
  overlay.classList.remove('visible', 'title-floating');
}
replayBtn.addEventListener('click', resetIntro);

const easeOutCubic = (x) => 1 - Math.pow(1 - x, 3);
const easeInOutCubic = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);

function animate(now) {
  requestAnimationFrame(animate);
  const t = (now - startTime) / 1000;

  let dist = 5.65;
  let zBack = 0;

  if (t < 1.95) {
    // Acto 1: entrada hacia el centro
    const p = easeOutCubic(Math.min(1, t / 1.95));
    dist = 6.2 - p * 4.02;
  } else if (t < 2.95) {
    // Encuentro casi al toque + destello energético
    const p = (t - 1.95) / 1.0;
    dist = 2.18 - Math.sin(p * Math.PI) * 0.14;
    const pulse = Math.sin(p * Math.PI);
    sparkCore.material.opacity = pulse * 0.92;
    sparkCore.scale.setScalar(0.8 + pulse * 1.4);
    sparkLight.intensity = pulse * 5.2;
    shockRing.material.opacity = Math.max(0, 0.85 - p * 0.85);
    shockRing.scale.setScalar(1 + p * 8.5);
  } else if (t < 4.25) {
    // Acto 2: retirada lateral amplia para dar paso a Mi Primera Chamba
    const p = easeInOutCubic((t - 2.95) / 1.3);
    dist = 2.18 + p * 3.47;
    zBack = -p * 1.2;
    sparkCore.material.opacity = 0;
    shockRing.material.opacity = 0;
    sparkLight.intensity = 0;
    if (t > 3.25) overlay.classList.add('visible');
  } else {
    // Reposo flotante
    dist = 5.65 + Math.sin((t - 4.25) * 1.1) * 0.14;
    zBack = -1.2;
    sparkCore.material.opacity = 0;
    shockRing.material.opacity = 0;
    sparkLight.intensity = 0;
    overlay.classList.add('visible', 'title-floating');
  }

  const idleY = Math.sin(t * 1.35) * 0.08;
  leftHand.position.set(-dist, idleY, zBack);
  rightHand.position.set(dist, -idleY * 0.85, zBack);

  scene.rotation.y += (targetRotY - scene.rotation.y) * 0.08;
  scene.rotation.x += (targetRotX - scene.rotation.x) * 0.08;
  pCloud.rotation.y = t * 0.04;

  renderer.render(scene, camera);
}

requestAnimationFrame(animate);
</script>
</body>
</html>
"""
    components.html(hero_html, height=556, scrolling=False)
    return encontrada.name if encontrada else None


def render_linea_inicio() -> None:
    """Línea luminosa #3B82F6 y marquesina continua justo después de la portada 3D."""
    html = """
    <style>
      * { box-sizing: border-box; margin: 0; padding: 0; }
      body { background: transparent; overflow: hidden; font-family: 'Plus Jakarta Sans', system-ui, sans-serif; }
      .wrap { padding: 8px 0 4px; }
      .beam {
        height: 2px;
        width: 100%;
        background: linear-gradient(90deg, transparent 0%, rgba(59,130,246,0.25) 15%, #60A5FA 50%, rgba(59,130,246,0.25) 85%, transparent 100%);
        box-shadow: 0 0 18px rgba(59, 130, 246, 0.55);
        margin-bottom: 14px;
      }
      .marquee {
        display: flex;
        width: max-content;
        gap: 38px;
        animation: scrollLine 26s linear infinite;
      }
      .marquee:hover { animation-play-state: paused; }
      .item {
        color: #94A3B8;
        font-size: 0.92rem;
        letter-spacing: 0.09em;
        text-transform: uppercase;
        white-space: nowrap;
        display: inline-flex;
        align-items: center;
        gap: 14px;
      }
      .dot {
        width: 6px;
        height: 6px;
        border-radius: 50%;
        background: #3B82F6;
        box-shadow: 0 0 10px #60A5FA;
      }
      @keyframes scrollLine {
        from { transform: translateX(0); }
        to { transform: translateX(-50%); }
      }
      @media (prefers-reduced-motion: reduce) {
        .marquee { animation: none; }
      }
    </style>
    <div class="wrap">
      <div class="beam"></div>
      <div class="marquee">
        <span class="item"><span class="dot"></span>Validación RUC SUNAT</span>
        <span class="item"><span class="dot"></span>Escáner Anti-Phishing</span>
        <span class="item"><span class="dot"></span>Normativa MTPE Oficial</span>
        <span class="item"><span class="dot"></span>Privacidad Ley N.° 29733</span>
        <span class="item"><span class="dot"></span>Auditoría OWASP LLM</span>
        <span class="item"><span class="dot"></span>Empleo Formal Llamkasun</span>
        <span class="item"><span class="dot"></span>Validación RUC SUNAT</span>
        <span class="item"><span class="dot"></span>Escáner Anti-Phishing</span>
        <span class="item"><span class="dot"></span>Normativa MTPE Oficial</span>
        <span class="item"><span class="dot"></span>Privacidad Ley N.° 29733</span>
        <span class="item"><span class="dot"></span>Auditoría OWASP LLM</span>
        <span class="item"><span class="dot"></span>Empleo Formal Llamkasun</span>
      </div>
    </div>
    """
    components.html(html, height=58, scrolling=False)


def render_tunel_video() -> None:
    """Sección editorial breve de transición con profundidad sutil."""
    st.markdown(
        """
        <div class="mpc-stat-row" style="margin: 0.8rem 0 1.4rem; text-align:center;">
            <div style="color:#60A5FA;font-family:'Plus Jakarta Sans',sans-serif;font-size:0.85rem;letter-spacing:0.14em;text-transform:uppercase;margin-bottom:6px;">
                Verificación en lenguaje claro
            </div>
            <div style="font-family:'Bricolage Grotesque','Sora',sans-serif;font-size:1.65rem;font-weight:700;color:#F8FAFC;line-height:1.25;">
                Revisa cualquier oferta, contrato o enlace antes de enviar tus datos personales.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_metricas_deslizantes(total_chunks: int, total_auditorias: int) -> None:
    """Bloque de 3 métricas grandes legibles para jóvenes y adultos mayores."""
    st.markdown(
        f"""
        <div class="kpi-strip">
            <div class="kpi-item">
                <div>
                    <div class="kpi-label">Privacidad PII (Ley 29733)</div>
                    <div class="kpi-value">100% Activa</div>
                </div>
                <span class="kpi-badge dot-green">Anonimizado local</span>
            </div>
            <div class="kpi-item">
                <div>
                    <div class="kpi-label">Base oficial MTPE</div>
                    <div class="kpi-value">{total_chunks} fragmentos</div>
                </div>
                <span class="kpi-badge dot-green">Fuentes verificadas</span>
            </div>
            <div class="kpi-item">
                <div>
                    <div class="kpi-label">Auditorías OWASP</div>
                    <div class="kpi-value">{total_auditorias} registros</div>
                </div>
                <span class="kpi-badge dot-coral">Sandbox solo lectura</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_tarjetas_abanico() -> None:
    """Tarjetas interactivas de los 3 pilares de protección."""
    st.markdown(
        """
        <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:18px;margin-bottom:1.8rem;">
            <div class="mpc-fan-card">
                <div style="color:#60A5FA;font-family:'Sora',sans-serif;font-size:0.8rem;font-weight:700;letter-spacing:0.14em;margin-bottom:6px;">01 · ESCUDO</div>
                <div style="font-family:'Sora',sans-serif;font-size:1.18rem;font-weight:700;color:#F8FAFC;margin-bottom:6px;">Detecta engaños</div>
                <div style="color:#94A3B8;font-size:0.96rem;line-height:1.55;">
                    Revisa enlaces sospechosos, RUC fantasma, cobros previos ilegales y sueldos debajo de ley.
                </div>
            </div>
            <div class="mpc-fan-card">
                <div style="color:#60A5FA;font-family:'Sora',sans-serif;font-size:0.8rem;font-weight:700;letter-spacing:0.14em;margin-bottom:6px;">02 · RUTA FORMAL</div>
                <div style="font-family:'Sora',sans-serif;font-size:1.18rem;font-weight:700;color:#F8FAFC;margin-bottom:6px;">Plan a tu horario</div>
                <div style="color:#94A3B8;font-size:0.96rem;line-height:1.55;">
                    Organiza tus horas libres, identifica brechas técnicas y consulta empleos Llamkasun Perú.
                </div>
            </div>
            <div class="mpc-fan-card">
                <div style="color:#60A5FA;font-family:'Sora',sans-serif;font-size:0.8rem;font-weight:700;letter-spacing:0.14em;margin-bottom:6px;">03 · PRIVACIDAD</div>
                <div style="font-family:'Sora',sans-serif;font-size:1.18rem;font-weight:700;color:#F8FAFC;margin-bottom:6px;">Datos protegidos</div>
                <div style="color:#94A3B8;font-size:0.96rem;line-height:1.55;">
                    Oculta DNI, celular y correo localmente antes de consultar la IA, con registro auditable.
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )