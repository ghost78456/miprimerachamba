"""
theme.py · Diseño a pantalla completa (100vw x 100vh) para Mi Primera Chamba en Streamlit Cloud.
Incluye:
- Fondo 3D de puntos bokeh con morphing por scroll + barra fina de progreso superior.
- Portada 3D WebGL (Three.js r128 PBR) a pantalla completa sin marco ni bordes.
- Marquesina editorial y túnel cinético de borde a borde, métricas deslizantes y abanico 3D.
"""
import base64
from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components

PALETTE = {
    "bg_main": "#080C14",
    "bg_card": "#101622",
    "bg_elevated": "#151E30",
    "primary": "#3B82F6",
    "primary_light": "#60A5FA",
    "primary_soft": "#93C5FD",
    "text_main": "#F8FAFC",
    "text_muted": "#CBD5E1",
    "text_soft": "#94A3B8",
}


def cargar_css(ruta_css: str = "styles.css") -> None:
    """Inyecta la hoja de estilos principal sin errores de ruta en Streamlit Cloud."""
    archivo = Path(__file__).resolve().parent / ruta_css
    if archivo.exists():
        css = archivo.read_text(encoding="utf-8")
        st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def render_fondo_particulas() -> None:
    """
    Inyecta el fondo 3D de puntos luminosos bokeh (morphing por scroll) y la barra fina
    de progreso superior detrás de #root, manteniendo 100% de altura en share.streamlit.io.
    """
    html = r"""
    <script>
    (function () {
        try {
            const win = window.parent;
            const doc = win.document;

            if (win.__mpcBgRaf) {
                win.cancelAnimationFrame(win.__mpcBgRaf);
                win.__mpcBgRaf = null;
            }
            if (win.__mpcBgResize) {
                win.removeEventListener("resize", win.__mpcBgResize);
            }
            if (win.__mpcBgMouse) {
                win.removeEventListener("mousemove", win.__mpcBgMouse);
            }

            const viejoCanvas = doc.getElementById("mpc-bg-particles");
            if (viejoCanvas) viejoCanvas.remove();

            doc.documentElement.style.height = "100%";
            doc.body.style.height = "100%";
            doc.body.style.minHeight = "100vh";
            doc.body.style.backgroundColor = "#080C14";

            const canvas = doc.createElement("canvas");
            canvas.id = "mpc-bg-particles";
            Object.assign(canvas.style, {
                position: "fixed",
                top: "0",
                left: "0",
                width: "100vw",
                height: "100vh",
                zIndex: "0",
                pointerEvents: "none",
                background: "transparent"
            });
            doc.body.insertBefore(canvas, doc.body.firstChild);

            const root = doc.getElementById("root");
            if (root) {
                Object.assign(root.style, {
                    position: "relative",
                    zIndex: "1",
                    width: "100%",
                    height: "100%",
                    minHeight: "100vh",
                    background: "transparent"
                });
            }

            let progressBar = doc.getElementById("mpc-scroll-progress");
            if (!progressBar) {
                progressBar = doc.createElement("div");
                progressBar.id = "mpc-scroll-progress";
                Object.assign(progressBar.style, {
                    position: "fixed",
                    top: "0",
                    left: "0",
                    width: "0%",
                    height: "3px",
                    background: "linear-gradient(90deg, #3B82F6, #93C5FD)",
                    boxShadow: "0 0 12px rgba(59, 130, 246, 0.78)",
                    zIndex: "99999",
                    pointerEvents: "none",
                    transition: "width 0.08s linear"
                });
                doc.body.appendChild(progressBar);
            }

            const ctx = canvas.getContext("2d");
            const prefersReduced = win.matchMedia("(prefers-reduced-motion: reduce)").matches;
            const COLORS = ["#3B82F6", "#3B82F6", "#60A5FA", "#60A5FA", "#93C5FD", "#2563EB", "#F8FAFC"];

            const sprites = COLORS.map((hex) => {
                const sc = doc.createElement("canvas");
                sc.width = 32;
                sc.height = 32;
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

            const COUNT = 760;
            const particles = [];
            for (let i = 0; i < COUNT; i++) {
                const u = Math.random();
                const v = Math.random();
                const theta = u * Math.PI * 2;
                const phi = Math.acos(2 * v - 1);
                const radA = 260 + Math.random() * 440;
                const ax = radA * Math.sin(phi) * Math.cos(theta) * 1.45;
                const ay = radA * Math.cos(phi) * 0.92;
                const az = radA * Math.sin(phi) * Math.sin(theta);

                const layer = i % 10;
                const col = Math.floor(i / 10) % 10;
                const depth = Math.floor(i / 100);
                const bx = (col - 4.5) * 76 + (Math.random() - 0.5) * 8;
                const by = (layer - 4.5) * 56 + (Math.random() - 0.5) * 8;
                const bz = (depth - 3.5) * 76 + (Math.random() - 0.5) * 10;

                const angC = (i / COUNT) * Math.PI * 14;
                const rC = 120 + (i / COUNT) * 620;
                const cx = Math.cos(angC) * rC * 1.3;
                const cy = Math.sin(angC * 0.5) * 260 + (Math.random() - 0.5) * 180;
                const cz = Math.sin(angC) * rC;

                particles.push({
                    x: ax, y: ay, z: az,
                    ax, ay, az,
                    bx, by, bz,
                    cx, cy, cz,
                    size: 1.8 + Math.random() * 4.2,
                    sprite: sprites[i % sprites.length],
                    phase: Math.random() * Math.PI * 2
                });
            }

            let mx = 0, my = 0, tmx = 0, tmy = 0;
            win.__mpcBgMouse = (e) => {
                tmx = (e.clientX / Math.max(1, win.innerWidth) - 0.5) * 0.42;
                tmy = (e.clientY / Math.max(1, win.innerHeight) - 0.5) * 0.28;
            };
            win.addEventListener("mousemove", win.__mpcBgMouse);

            let w = 0, h = 0;
            function resize() {
                const dpr = Math.min(win.devicePixelRatio || 1, 2);
                w = win.innerWidth || 1280;
                h = win.innerHeight || 900;
                canvas.width = Math.floor(w * dpr);
                canvas.height = Math.floor(h * dpr);
                ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
            }
            win.__mpcBgResize = resize;
            win.addEventListener("resize", resize);
            resize();

            function getScrollProgress() {
                const candidates = [
                    doc.querySelector('[data-testid="stMain"]'),
                    doc.querySelector('[data-testid="stAppViewContainer"]'),
                    doc.documentElement
                ].filter(Boolean);
                const scroller = candidates.find(el => el.scrollHeight > el.clientHeight + 8) || doc.documentElement;
                const maxS = Math.max(1, (scroller.scrollHeight || h) - (scroller.clientHeight || h));
                const top = scroller === doc.documentElement ? (win.scrollY || doc.documentElement.scrollTop || 0) : scroller.scrollTop;
                return Math.min(1, Math.max(0, top / maxS));
            }

            function draw(now) {
                ctx.clearRect(0, 0, w, h);

                const scrollP = getScrollProgress();
                if (progressBar) {
                    progressBar.style.width = (scrollP * 100).toFixed(1) + "%";
                }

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

                const fov = 780;
                const cx0 = w * 0.5;
                const cy0 = h * 0.48;

                ctx.globalCompositeOperation = "lighter";

                for (let i = 0; i < COUNT; i++) {
                    const p = particles[i];
                    const tx1 = p.ax + (p.bx - p.ax) * m1;
                    const ty1 = p.ay + (p.by - p.ay) * m1;
                    const tz1 = p.az + (p.bz - p.az) * m1;

                    const tx = tx1 + (p.cx - tx1) * m2;
                    const ty = ty1 + (p.cy - ty1) * m2;
                    const tz = tz1 + (p.cz - tz1) * m2;

                    p.x += (tx - p.x) * 0.055;
                    p.y += (ty - p.y) * 0.055;
                    p.z += (tz - p.z) * 0.055;

                    const wave = prefersReduced ? 0 : Math.sin(now * 0.0012 + p.phase) * 5;
                    const px = p.x;
                    const py = p.y + wave;
                    const pz = p.z;

                    const rx = px * cosY - pz * sinY;
                    const rz1 = px * sinY + pz * cosY;
                    const ry = py * cosX - rz1 * sinX;
                    const rz = py * sinX + rz1 * cosX + 680;

                    if (rz < 60) continue;
                    const scale = fov / rz;
                    const sx = cx0 + rx * scale;
                    const sy = cy0 + ry * scale;

                    if (sx < -40 || sx > w + 40 || sy < -40 || sy > h + 40) continue;

                    const drawSize = p.size * scale * 2.25;
                    const alpha = Math.min(0.86, Math.max(0.08, scale * 0.72));
                    ctx.globalAlpha = alpha;
                    ctx.drawImage(p.sprite, sx - drawSize * 0.5, sy - drawSize * 0.5, drawSize, drawSize);
                }

                ctx.globalAlpha = 1;
                ctx.globalCompositeOperation = "source-over";
                win.__mpcBgRaf = win.requestAnimationFrame(draw);
            }

            win.__mpcBgRaf = win.requestAnimationFrame(draw);
        } catch (err) {
            console.warn("Fondo 3D desactivado:", err);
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


@st.cache_data(show_spinner=False)
def _imagen_a_data_uri(ruta_str: str) -> str:
    p = Path(ruta_str)
    ext = p.suffix.lower().lstrip(".") or "png"
    mime = "jpeg" if ext in ("jpg", "jpeg") else ext
    b64 = base64.b64encode(p.read_bytes()).decode("ascii")
    return f"data:image/{mime};base64,{b64}"


def render_hero_3d(nombre_imagen: str = "image_be8525.png") -> str | None:
    """
    Portada 3D WebGL a pantalla completa (100% ancho x 100vh alto) sin cuadros ni bordes:
    - Mano humana anatómica + mano robótica titanio/carbono en Three.js r128 PBR.
    - Se funde directamente sobre el fondo de partículas sin caja visible.
    """
    encontrada = _buscar_imagen_hero(nombre_imagen)
    foto_uri = _imagen_a_data_uri(str(encontrada)) if encontrada else ""

    hero_html = r"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Atkinson+Hyperlegible:wght@400;700&family=Bricolage+Grotesque:opsz,wght@12..96,600;12..96,700;12..96,800&family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Sora:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
  <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
  <style>
    :root {
      --primary: #3B82F6;
      --primary-light: #60A5FA;
      --text-main: #F8FAFC;
      --text-muted: #CBD5E1;
      --text-soft: #94A3B8;
      --border-soft: rgba(148, 163, 184, 0.20);
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    html, body {
      width: 100%;
      height: 100%;
      overflow: hidden;
      background: transparent;
      color: var(--text-main);
      font-family: 'Atkinson Hyperlegible', system-ui, sans-serif;
      -webkit-font-smoothing: antialiased;
    }

    /* Sin borde, sin border-radius y a pantalla completa */
    .hero-theatre {
      position: relative;
      width: 100%;
      height: 100%;
      min-height: 100vh;
      border-radius: 0;
      border: none;
      box-shadow: none;
      background:
        radial-gradient(ellipse 64% 58% at 50% 48%, rgba(59, 130, 246, 0.13) 0%, rgba(16, 22, 34, 0.16) 55%, transparent 100%);
      overflow: hidden;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      padding: 54px clamp(24px, 4.5vw, 72px) 36px;
      user-select: none;
    }

    #hands3dCanvas {
      position: absolute;
      inset: 0;
      width: 100%;
      height: 100%;
      z-index: 2;
      cursor: grab;
      touch-action: pan-y;
    }
    #hands3dCanvas:active { cursor: grabbing; }

    .photo-hands-layer {
      position: absolute;
      inset: 0;
      z-index: 3;
      pointer-events: none;
      opacity: 0;
      transition: opacity 0.4s ease;
    }
    .photo-hands-layer.active { opacity: 1; }
    .photo-half {
      position: absolute;
      top: 52%;
      height: 76%;
      width: auto;
      max-width: 52%;
      object-fit: contain;
      filter: drop-shadow(0 18px 34px rgba(0, 0, 0, 0.75));
      will-change: transform;
    }
    .photo-half.left { left: 0; }
    .photo-half.right { right: 0; }

    /* Navegación superior */
    .hero-nav {
      position: relative;
      z-index: 10;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      flex-wrap: wrap;
      opacity: 0;
      transform: translateY(-14px);
      transition: opacity 0.9s ease 0.15s, transform 0.9s cubic-bezier(0.16, 1, 0.3, 1) 0.15s;
    }
    .hero-theatre.revealed .hero-nav {
      opacity: 1;
      transform: translateY(0);
    }
    .nav-brand {
      display: inline-flex;
      align-items: center;
      gap: 10px;
      font-family: 'Sora', sans-serif;
      font-weight: 700;
      font-size: 0.98rem;
      color: #F8FAFC;
      padding: 8px 16px;
      border-radius: 999px;
      background: rgba(16, 22, 34, 0.72);
      border: 1px solid rgba(148, 163, 184, 0.22);
      backdrop-filter: blur(10px);
    }
    .nav-dot {
      width: 9px;
      height: 9px;
      border-radius: 50%;
      background: var(--primary-light);
      box-shadow: 0 0 12px var(--primary);
    }
    .nav-pill-group {
      display: flex;
      align-items: center;
      gap: 6px;
      padding: 5px;
      border-radius: 999px;
      background: rgba(16, 22, 34, 0.72);
      border: 1px solid rgba(148, 163, 184, 0.20);
      backdrop-filter: blur(10px);
    }
    .nav-pill-btn {
      background: transparent;
      border: none;
      color: var(--text-muted);
      font-family: 'Sora', sans-serif;
      font-size: 0.84rem;
      font-weight: 600;
      padding: 7px 16px;
      border-radius: 999px;
      cursor: pointer;
      transition: all 0.2s ease;
    }
    .nav-pill-btn:hover,
    .nav-pill-btn.active {
      background: rgba(59, 130, 246, 0.24);
      color: #FFFFFF;
    }

    /* Titular central SIN escudo, tipografía Bricolage Grotesque + aura y onda */
    .hero-headline-layer {
      position: relative;
      z-index: 8;
      text-align: center;
      pointer-events: none;
      margin: auto 0;
      padding: 12px 16px;
      opacity: 0;
      transform: translateY(26px) scale(0.94);
      filter: blur(10px);
      transition:
        opacity 1.1s cubic-bezier(0.16, 1, 0.3, 1),
        transform 1.1s cubic-bezier(0.16, 1, 0.3, 1),
        filter 0.95s ease;
    }
    .hero-theatre.revealed .hero-headline-layer {
      opacity: 1;
      transform: translateY(0) scale(1);
      filter: blur(0);
    }
    .title-aura {
      position: absolute;
      left: 50%;
      top: 50%;
      width: min(760px, 90%);
      height: 210px;
      transform: translate(-50%, -50%) scale(0.8);
      background: radial-gradient(ellipse at center, rgba(59, 130, 246, 0.30) 0%, rgba(96, 165, 250, 0.11) 42%, transparent 72%);
      filter: blur(26px);
      z-index: -1;
      opacity: 0;
      transition: opacity 1.3s ease 0.15s, transform 1.3s cubic-bezier(0.16, 1, 0.3, 1) 0.15s;
    }
    .hero-theatre.revealed .title-aura {
      opacity: 1;
      transform: translate(-50%, -50%) scale(1);
    }
    .hero-headline-layer h1 {
      font-family: 'Bricolage Grotesque', 'Sora', sans-serif;
      font-size: clamp(3.3rem, 6.8vw, 6.0rem);
      font-weight: 800;
      letter-spacing: -0.045em;
      line-height: 0.98;
      margin: 0;
      display: inline-flex;
      flex-wrap: wrap;
      justify-content: center;
      align-items: baseline;
      gap: 0.18em;
      font-optical-sizing: auto;
      filter: drop-shadow(0 18px 40px rgba(4, 8, 18, 0.96)) drop-shadow(0 0 32px rgba(59, 130, 246, 0.34));
      will-change: transform, filter;
    }
    .hero-title-main {
      display: inline-block;
      font-weight: 700;
      letter-spacing: -0.04em;
      background: linear-gradient(180deg, #FFFFFF 18%, #F1F5F9 64%, #CBD5E1 100%);
      -webkit-background-clip: text;
      background-clip: text;
      -webkit-text-fill-color: transparent;
      will-change: transform;
    }
    .hero-title-accent {
      display: inline-block;
      font-weight: 800;
      letter-spacing: -0.05em;
      background: linear-gradient(112deg, #DBEAFE 0%, #60A5FA 28%, #3B82F6 48%, #F8FAFC 62%, #60A5FA 82%, #3B82F6 100%);
      background-size: 220% auto;
      -webkit-background-clip: text;
      background-clip: text;
      -webkit-text-fill-color: transparent;
      animation: titleSheen 5.5s ease-in-out infinite;
      will-change: transform;
    }

    @keyframes titleSheen {
      0%, 100% { background-position: 0% 50%; }
      50% { background-position: 100% 50%; }
    }

    .hero-theatre.title-floating .hero-headline-layer h1 {
      animation: titleFloatY 4.4s ease-in-out infinite;
    }
    .hero-theatre.title-floating .hero-title-main {
      animation: wordWave 3.8s ease-in-out infinite;
    }
    .hero-theatre.title-floating .hero-title-accent {
      animation: titleSheen 5.5s ease-in-out infinite, wordWave 3.8s ease-in-out 0.45s infinite;
    }
    .hero-theatre.title-floating .title-aura {
      animation: auraBreathe 4.4s ease-in-out infinite;
    }
    .hero-theatre.title-floating .title-beam {
      animation: beamPulse 4.4s ease-in-out infinite;
    }
    .hero-theatre.title-floating .hero-tagline {
      animation: taglineFloat 4.4s ease-in-out 0.25s infinite;
    }

    @keyframes titleFloatY {
      0%, 100% {
        transform: translateY(0px);
        filter: drop-shadow(0 16px 38px rgba(3, 6, 16, 0.96)) drop-shadow(0 0 26px rgba(59, 130, 246, 0.28));
      }
      50% {
        transform: translateY(-11px);
        filter: drop-shadow(0 24px 44px rgba(3, 6, 16, 0.92)) drop-shadow(0 0 42px rgba(96, 165, 250, 0.52));
      }
    }
    @keyframes wordWave {
      0%, 100% { transform: translateY(0px); }
      50% { transform: translateY(-5px); }
    }
    @keyframes auraBreathe {
      0%, 100% { opacity: 0.9; transform: translate(-50%, -50%) scale(1); }
      50% { opacity: 1; transform: translate(-50%, -54%) scale(1.1); }
    }
    @keyframes beamPulse {
      0%, 100% { opacity: 0.85; transform: scaleX(1); }
      50% { opacity: 1; transform: scaleX(1.08); }
    }
    @keyframes taglineFloat {
      0%, 100% { transform: translateY(0px); }
      50% { transform: translateY(-4px); }
    }

    .title-beam {
      width: min(380px, 68%);
      height: 2px;
      margin: 20px auto 0;
      border-radius: 999px;
      background: linear-gradient(90deg, transparent 0%, rgba(96, 165, 250, 0.45) 22%, #93C5FD 50%, rgba(96, 165, 250, 0.45) 78%, transparent 100%);
      box-shadow: 0 0 18px rgba(59, 130, 246, 0.78);
      transform: scaleX(0);
      opacity: 0;
      transition: transform 1.05s cubic-bezier(0.16, 1, 0.3, 1) 0.25s, opacity 0.8s ease 0.25s;
    }
    .hero-theatre.revealed .title-beam {
      transform: scaleX(1);
      opacity: 1;
    }
    .hero-tagline {
      display: block;
      margin-top: 16px;
      font-family: 'Plus Jakarta Sans', 'Atkinson Hyperlegible', sans-serif;
      font-size: clamp(1rem, 1.55vw, 1.24rem);
      font-weight: 400;
      letter-spacing: 0.11em;
      color: #CBD5E1;
      text-shadow: 0 2px 16px rgba(4, 8, 18, 0.96);
    }

    /* Barra inferior del hero */
    .hero-bottom-bar {
      position: relative;
      z-index: 10;
      display: flex;
      justify-content: center;
      align-items: center;
      gap: 12px;
      flex-wrap: wrap;
      opacity: 0;
      transform: translateY(16px);
      transition: opacity 0.9s ease 0.3s, transform 0.9s cubic-bezier(0.16, 1, 0.3, 1) 0.3s;
    }
    .hero-theatre.revealed .hero-bottom-bar {
      opacity: 1;
      transform: translateY(0);
    }
    .hero-cta-primary {
      background: linear-gradient(135deg, #2563EB 0%, #3B82F6 100%);
      color: #FFFFFF;
      border: 1px solid rgba(147, 197, 253, 0.55);
      border-radius: 999px;
      padding: 12px 28px;
      font-family: 'Sora', sans-serif;
      font-size: 0.95rem;
      font-weight: 700;
      cursor: pointer;
      box-shadow: 0 12px 30px rgba(59, 130, 246, 0.42);
      transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .hero-cta-primary:hover {
      transform: translateY(-2px);
      box-shadow: 0 16px 38px rgba(59, 130, 246, 0.58);
    }
    .hero-hint-chip {
      font-size: 0.84rem;
      color: var(--text-soft);
      background: rgba(16, 22, 34, 0.72);
      border: 1px solid var(--border-soft);
      border-radius: 999px;
      padding: 9px 16px;
      backdrop-filter: blur(8px);
    }
    .hero-mini-btn {
      font-family: 'Sora', sans-serif;
      font-size: 0.82rem;
      font-weight: 600;
      color: #DBEAFE;
      background: rgba(59, 130, 246, 0.14);
      border: 1px solid rgba(96, 165, 250, 0.35);
      border-radius: 999px;
      padding: 9px 16px;
      cursor: pointer;
      backdrop-filter: blur(8px);
      transition: background 0.2s ease, color 0.2s ease;
    }
    .hero-mini-btn:hover {
      background: var(--primary);
      color: #FFFFFF;
    }

    @media (max-width: 780px) {
      .hero-theatre { padding: 52px 16px 24px; }
      .hero-hint-chip { display: none; }
    }
    @media (prefers-reduced-motion: reduce) {
      * { animation: none !important; transition: none !important; }
    }
  </style>
</head>
<body>
  <section class="hero-theatre" id="heroTheatre">
    <canvas id="hands3dCanvas"></canvas>

    <div class="photo-hands-layer" id="photoHandsLayer">
      <img id="photoLeft" class="photo-half left" alt="Mano humana" />
      <img id="photoRight" class="photo-half right" alt="Mano robótica" />
    </div>

    <header class="hero-nav">
      <div class="nav-brand"><span class="nav-dot"></span> Mi Primera Chamba</div>
      <nav class="nav-pill-group">
        <button class="nav-pill-btn active" type="button" onclick="scrollParentTo('secEscanner')">Escáner</button>
        <button class="nav-pill-btn" type="button" onclick="scrollParentTo('secMetricas')">Respaldo MTPE</button>
        <button class="nav-pill-btn" type="button" onclick="scrollParentTo('secAbanico')">Cómo protege</button>
      </nav>
    </header>

    <div class="hero-headline-layer" id="heroTitleLayer">
      <div class="title-aura" aria-hidden="true"></div>
      <h1><span class="hero-title-main">Mi Primera</span><span class="hero-title-accent">Chamba</span></h1>
      <div class="title-beam" aria-hidden="true"></div>
      <div class="hero-tagline">Escudo contra estafas laborales</div>
    </div>

    <div class="hero-bottom-bar">
      <button class="hero-cta-primary" type="button" onclick="scrollParentTo('secEscanner')">Revisar oferta ahora →</button>
      <div class="hero-hint-chip">Arrastra sobre el fondo para girar la cámara 3D</div>
      <button class="hero-mini-btn" id="btnReplay" type="button">▶ Repetir entrada 3D</button>
      <button class="hero-mini-btn" id="btnTogglePhoto" type="button" style="display:none;">🖼️ Alternar foto real</button>
    </div>
  </section>

  <script>
    const PHOTO_DATA_URI = "__PHOTO_DATA_URI__";

    // Ajusta el iframe del Hero exactamente al 100% del alto y ancho de la pantalla real
    function syncFullScreenFrame() {
      try {
        const win = window.parent;
        const fe = window.frameElement;
        if (fe) {
          const vh = Math.max(600, win.innerHeight || 820);
          fe.style.width = "100%";
          fe.style.height = vh + "px";
          fe.style.display = "block";
          fe.style.border = "none";
          fe.style.margin = "0";
        }
      } catch (e) {}
    }
    syncFullScreenFrame();
    try {
      if (window.parent.__mpcHeroFrameResize) {
        window.parent.removeEventListener("resize", window.parent.__mpcHeroFrameResize);
      }
      window.parent.__mpcHeroFrameResize = syncFullScreenFrame;
      window.parent.addEventListener("resize", syncFullScreenFrame);
    } catch (e) {}

    function scrollParentTo(anchorId) {
      try {
        const el = window.parent.document.getElementById(anchorId);
        if (el) el.scrollIntoView({ behavior: "smooth", block: "start" });
      } catch (e) {}
    }

    function makeSkinAlbedoTexture() {
      const c = document.createElement("canvas");
      c.width = 512; c.height = 512;
      const ctx = c.getContext("2d");
      const grad = ctx.createLinearGradient(0, 0, 512, 512);
      grad.addColorStop(0, "#E7B9A2");
      grad.addColorStop(0.38, "#DDA58B");
      grad.addColorStop(0.72, "#CF9278");
      grad.addColorStop(1, "#C3836A");
      ctx.fillStyle = grad;
      ctx.fillRect(0, 0, 512, 512);
      for (let i = 0; i < 24; i++) {
        const x = Math.random() * 512, y = Math.random() * 512, rad = 32 + Math.random() * 84;
        const rg = ctx.createRadialGradient(x, y, 2, x, y, rad);
        rg.addColorStop(0, i % 4 === 0 ? "rgba(155, 130, 145, 0.08)" : "rgba(218, 118, 98, 0.14)");
        rg.addColorStop(1, "rgba(218, 118, 98, 0)");
        ctx.fillStyle = rg;
        ctx.fillRect(x - rad, y - rad, rad * 2, rad * 2);
      }
      for (let i = 0; i < 8500; i++) {
        ctx.fillStyle = i % 2 === 0 ? "rgba(255,238,228,0.055)" : "rgba(122,68,52,0.05)";
        ctx.fillRect(Math.random() * 512, Math.random() * 512, 1.8, 1.8);
      }
      const tex = new THREE.CanvasTexture(c);
      tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
      return tex;
    }

    function makeSkinBump() {
      const c = document.createElement("canvas");
      c.width = 256; c.height = 256;
      const ctx = c.getContext("2d");
      ctx.fillStyle = "#808080"; ctx.fillRect(0, 0, 256, 256);
      for (let i = 0; i < 6500; i++) {
        const v = 117 + Math.floor(Math.random() * 22);
        ctx.fillStyle = `rgb(${v},${v},${v})`;
        ctx.fillRect(Math.random() * 256, Math.random() * 256, 1.5, 1.5);
      }
      ctx.strokeStyle = "rgba(92,92,92,0.24)";
      ctx.lineWidth = 1;
      for (let y = 14; y < 256; y += 20) {
        ctx.beginPath();
        ctx.moveTo(0, y);
        ctx.bezierCurveTo(85, y + 3, 170, y - 3, 256, y);
        ctx.stroke();
      }
      const tex = new THREE.CanvasTexture(c);
      tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
      return tex;
    }

    function makeNailTexture() {
      const c = document.createElement("canvas");
      c.width = 128; c.height = 128;
      const ctx = c.getContext("2d");
      const g = ctx.createLinearGradient(0, 0, 128, 0);
      g.addColorStop(0, "#F9ECE6");
      g.addColorStop(0.24, "#E9B5A4");
      g.addColorStop(0.80, "#E5B09E");
      g.addColorStop(1, "#F7EAE2");
      ctx.fillStyle = g;
      ctx.fillRect(0, 0, 128, 128);
      return new THREE.CanvasTexture(c);
    }

    function makeBrushedMetalBump() {
      const c = document.createElement("canvas");
      c.width = 256; c.height = 256;
      const ctx = c.getContext("2d");
      ctx.fillStyle = "#808080"; ctx.fillRect(0, 0, 256, 256);
      for (let y = 0; y < 256; y++) {
        const v = 112 + Math.floor(Math.random() * 32);
        ctx.fillStyle = `rgb(${v},${v},${v})`;
        ctx.fillRect(0, y, 256, 1);
      }
      const tex = new THREE.CanvasTexture(c);
      tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
      return tex;
    }

    function createOrganicPhalanxGeo(len, rBase, rTip, isDistal) {
      const pts = [];
      const steps = 20;
      for (let i = 0; i <= steps; i++) {
        const t = i / steps;
        let r = rBase + (rTip - rBase) * t;
        if (!isDistal) {
          r *= (1.0 - 0.085 * Math.sin(t * Math.PI));
          if (t < 0.16) r *= (0.97 + 0.05 * Math.sin((t / 0.16) * Math.PI * 0.5));
          if (t > 0.84) r *= (1.0 + 0.045 * Math.sin(((t - 0.84) / 0.16) * Math.PI * 0.5));
        } else {
          if (t > 0.62) {
            const k = (t - 0.62) / 0.38;
            r = rTip * Math.sqrt(Math.max(0.001, 1 - k * k * 0.965));
          } else {
            r *= (1.0 - 0.04 * Math.sin((t / 0.62) * Math.PI));
          }
        }
        pts.push(new THREE.Vector2(Math.max(0.004, r), t * len));
      }
      const geo = new THREE.LatheGeometry(pts, 32);
      geo.rotateZ(-Math.PI / 2);
      return geo;
    }

    function buildHumanHand3D(skinMat, nailMat) {
      const root = new THREE.Group();
      const joints = [];

      const armPts = [
        new THREE.Vector2(0.50, -3.3),
        new THREE.Vector2(0.45, -2.3),
        new THREE.Vector2(0.38, -1.45),
        new THREE.Vector2(0.315, -0.78),
        new THREE.Vector2(0.33, -0.34),
        new THREE.Vector2(0.39, 0.06),
        new THREE.Vector2(0.43, 0.28)
      ];
      const armGeo = new THREE.LatheGeometry(armPts, 40);
      armGeo.rotateZ(-Math.PI / 2);
      const arm = new THREE.Mesh(armGeo, skinMat);
      arm.scale.set(1.0, 0.62, 1.14);
      arm.position.set(-1.14, -0.22, 0.0);
      arm.rotation.z = 0.15;
      root.add(arm);

      const ulna = new THREE.Mesh(new THREE.SphereGeometry(0.16, 20, 16), skinMat);
      ulna.scale.set(1.3, 0.75, 0.9);
      ulna.position.set(-0.96, -0.02, -0.30);
      root.add(ulna);

      const palmGeo = new THREE.SphereGeometry(0.70, 44, 32);
      const posAttr = palmGeo.attributes.position;
      for (let i = 0; i < posAttr.count; i++) {
        let vx = posAttr.getX(i);
        let vy = posAttr.getY(i);
        let vz = posAttr.getZ(i);
        const widthFactor = 1.0 + 0.24 * (vx / 0.70);
        vz *= 0.94 * widthFactor;
        vx *= 1.16;
        vy *= 0.36;
        const palmHollow = Math.exp(-((vx - 0.05) * (vx - 0.05) * 4.5 + vz * vz * 4.5));
        if (vy < 0) vy += 0.08 * palmHollow;
        else vy += 0.045 * Math.cos(vz * 1.8) * (1 - Math.abs(vx) * 0.4);
        vy += vz * 0.08;
        posAttr.setXYZ(i, vx, vy, vz);
      }
      palmGeo.computeVertexNormals();
      const palm = new THREE.Mesh(palmGeo, skinMat);
      palm.position.set(-0.24, 0.00, 0.0);
      palm.rotation.set(0.06, 0.02, 0.09);
      root.add(palm);

      const thenar = new THREE.Mesh(new THREE.SphereGeometry(0.36, 30, 24), skinMat);
      thenar.scale.set(1.38, 0.62, 0.88);
      thenar.position.set(-0.34, -0.17, 0.33);
      thenar.rotation.set(0.24, 0.24, -0.20);
      root.add(thenar);

      const hypo = new THREE.Mesh(new THREE.SphereGeometry(0.31, 26, 20), skinMat);
      hypo.scale.set(1.42, 0.52, 0.76);
      hypo.position.set(-0.28, -0.15, -0.35);
      hypo.rotation.z = 0.07;
      root.add(hypo);

      const thumbWebCurve = new THREE.CatmullRomCurve3([
        new THREE.Vector3(-0.08, -0.22, 0.42),
        new THREE.Vector3(0.14, -0.06, 0.38),
        new THREE.Vector3(0.36, 0.14, 0.28)
      ]);
      const thumbWeb = new THREE.Mesh(new THREE.TubeGeometry(thumbWebCurve, 16, 0.105, 16, false), skinMat);
      thumbWeb.scale.set(1.0, 0.72, 0.92);
      root.add(thumbWeb);

      const knuckleTargets = [
        [0.44, 0.18, 0.27],
        [0.47, 0.14, 0.05],
        [0.41, 0.07, -0.18],
        [0.31, -0.02, -0.39]
      ];
      knuckleTargets.forEach((kt) => {
        const tCurve = new THREE.CatmullRomCurve3([
          new THREE.Vector3(-0.78, 0.02, kt[2] * 0.42),
          new THREE.Vector3(-0.18, 0.15 + kt[1] * 0.25, kt[2] * 0.78),
          new THREE.Vector3(kt[0] - 0.04, kt[1] + 0.03, kt[2])
        ]);
        const tendon = new THREE.Mesh(new THREE.TubeGeometry(tCurve, 14, 0.068, 12, false), skinMat);
        tendon.scale.set(1.0, 0.55, 1.15);
        root.add(tendon);
      });

      for (let i = 0; i < knuckleTargets.length - 1; i++) {
        const a = knuckleTargets[i], b = knuckleTargets[i + 1];
        const web = new THREE.Mesh(new THREE.SphereGeometry(0.125, 18, 14), skinMat);
        web.scale.set(1.35, 0.55, 1.15);
        web.position.set((a[0] + b[0]) * 0.5 - 0.02, (a[1] + b[1]) * 0.5 - 0.03, (a[2] + b[2]) * 0.5);
        root.add(web);
      }

      function addAnatomicalFinger(basePos, baseRot, segSpecs, isThumb) {
        let parent = root;
        const fingerJoints = [];

        const knuckle = new THREE.Mesh(new THREE.SphereGeometry(segSpecs[0].r1 * 1.14, 24, 18), skinMat);
        knuckle.scale.set(1.18, 0.82, 1.05);
        knuckle.position.set(basePos[0] - 0.07, basePos[1] + 0.01, basePos[2]);
        root.add(knuckle);

        segSpecs.forEach((sp, idx) => {
          const isDistal = idx === segSpecs.length - 1;
          const pivot = new THREE.Group();
          if (idx === 0) {
            pivot.position.set(basePos[0], basePos[1], basePos[2]);
            pivot.rotation.set(baseRot[0], baseRot[1], baseRot[2]);
          } else {
            pivot.position.set(segSpecs[idx - 1].len * 0.91, 0, 0);
            pivot.rotation.z = sp.curl;
          }
          parent.add(pivot);

          const jointBridge = new THREE.Mesh(new THREE.SphereGeometry(sp.r1 * 0.99, 24, 18), skinMat);
          jointBridge.scale.set(1.18, 0.84, 0.96);
          pivot.add(jointBridge);

          const ph = new THREE.Mesh(createOrganicPhalanxGeo(sp.len, sp.r1, sp.r2, isDistal), skinMat);
          ph.scale.set(1.0, 0.83, 1.02);
          pivot.add(ph);

          if (isDistal) {
            const pad = new THREE.Mesh(new THREE.SphereGeometry(sp.r2 * 0.98, 22, 16), skinMat);
            pad.scale.set(1.38, 0.68, 0.95);
            pad.position.set(sp.len * 0.60, -sp.r2 * 0.25, 0);
            pivot.add(pad);

            const nail = new THREE.Mesh(new THREE.SphereGeometry(sp.r2 * 0.78, 22, 16), nailMat);
            nail.scale.set(1.38, 0.16, 0.82);
            nail.position.set(sp.len * 0.67, sp.r2 * 0.64, 0);
            nail.rotation.z = isThumb ? -0.10 : -0.06;
            pivot.add(nail);
          }

          fingerJoints.push({ pivot, baseCurl: idx === 0 ? baseRot[2] : sp.curl });
          parent = pivot;
        });
        joints.push(fingerJoints);
      }

      addAnatomicalFinger([0.44, 0.19, 0.27], [0.02, -0.04, 0.08], [
        { len: 0.78, r1: 0.144, r2: 0.122, curl: 0 },
        { len: 0.56, r1: 0.120, r2: 0.102, curl: -0.07 },
        { len: 0.45, r1: 0.101, r2: 0.084, curl: -0.05 }
      ], false);
      addAnatomicalFinger([0.47, 0.14, 0.05], [0.01, -0.01, -0.15], [
        { len: 0.83, r1: 0.146, r2: 0.124, curl: 0 },
        { len: 0.59, r1: 0.122, r2: 0.104, curl: -0.24 },
        { len: 0.45, r1: 0.102, r2: 0.084, curl: -0.17 }
      ], false);
      addAnatomicalFinger([0.41, 0.06, -0.18], [-0.04, 0.03, -0.33], [
        { len: 0.73, r1: 0.136, r2: 0.116, curl: 0 },
        { len: 0.53, r1: 0.114, r2: 0.096, curl: -0.34 },
        { len: 0.41, r1: 0.094, r2: 0.078, curl: -0.22 }
      ], false);
      addAnatomicalFinger([0.31, -0.03, -0.39], [-0.08, 0.06, -0.46], [
        { len: 0.59, r1: 0.120, r2: 0.102, curl: 0 },
        { len: 0.43, r1: 0.100, r2: 0.084, curl: -0.40 },
        { len: 0.35, r1: 0.082, r2: 0.068, curl: -0.24 }
      ], false);
      addAnatomicalFinger([-0.04, -0.25, 0.48], [0.28, -0.26, -0.15], [
        { len: 0.66, r1: 0.170, r2: 0.146, curl: 0 },
        { len: 0.54, r1: 0.144, r2: 0.120, curl: -0.13 }
      ], true);

      return { root, joints };
    }

    function buildRobotHand3D(titaniumMat, carbonMat, accentMat) {
      const root = new THREE.Group();
      const joints = [];

      const forearmGeo = new THREE.CylinderGeometry(0.36, 0.52, 2.75, 28);
      forearmGeo.rotateZ(Math.PI / 2);
      const forearm = new THREE.Mesh(forearmGeo, titaniumMat);
      forearm.scale.set(1.0, 0.74, 1.08);
      forearm.position.set(1.75, -0.22, 0);
      forearm.rotation.z = -0.16;
      root.add(forearm);

      const wristRing = new THREE.Mesh(new THREE.TorusGeometry(0.34, 0.035, 16, 40), accentMat);
      wristRing.rotation.y = Math.PI / 2;
      wristRing.position.set(0.84, -0.06, 0);
      root.add(wristRing);

      const wristCore = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.30, 0.48, 22), carbonMat);
      wristCore.rotation.z = Math.PI / 2;
      wristCore.position.set(0.78, -0.06, 0);
      root.add(wristCore);

      const chassis = new THREE.Mesh(new THREE.BoxGeometry(1.18, 0.36, 0.98), titaniumMat);
      chassis.position.set(0.16, 0.02, 0);
      chassis.rotation.z = -0.08;
      root.add(chassis);

      const dorsalPlate = new THREE.Mesh(new THREE.SphereGeometry(0.58, 28, 20), titaniumMat);
      dorsalPlate.scale.set(1.16, 0.38, 0.90);
      dorsalPlate.position.set(0.14, 0.12, 0);
      root.add(dorsalPlate);

      const coreNode = new THREE.Mesh(new THREE.SphereGeometry(0.12, 20, 16), accentMat);
      coreNode.scale.set(1.3, 0.4, 1.3);
      coreNode.position.set(0.16, 0.28, 0);
      root.add(coreNode);

      function addMechFinger(basePos, baseRot, segs) {
        let parent = root;
        const fJoints = [];
        segs.forEach((sp, idx) => {
          const pivot = new THREE.Group();
          if (idx === 0) {
            pivot.position.set(basePos[0], basePos[1], basePos[2]);
            pivot.rotation.set(baseRot[0], baseRot[1], baseRot[2]);
          } else {
            pivot.position.set(-segs[idx - 1].len * 0.95, 0, 0);
            pivot.rotation.z = sp.curl;
          }
          parent.add(pivot);

          const servo = new THREE.Mesh(new THREE.CylinderGeometry(sp.r * 0.95, sp.r * 0.95, sp.r * 2.05, 18), carbonMat);
          servo.rotation.x = Math.PI / 2;
          pivot.add(servo);

          const shellGeo = new THREE.CylinderGeometry(sp.r * 0.92, sp.r * 0.80, sp.len * 0.88, 20);
          shellGeo.rotateZ(Math.PI / 2);
          const shell = new THREE.Mesh(shellGeo, titaniumMat);
          shell.scale.set(1.0, 0.86, 1.02);
          shell.position.set(-sp.len * 0.48, 0, 0);
          pivot.add(shell);

          if (idx === segs.length - 1) {
            const tip = new THREE.Mesh(new THREE.SphereGeometry(sp.r * 0.82, 18, 16), titaniumMat);
            tip.scale.set(1.25, 0.84, 0.96);
            tip.position.set(-sp.len * 0.92, 0, 0);
            pivot.add(tip);
          }

          fJoints.push({ pivot, baseCurl: idx === 0 ? baseRot[2] : sp.curl });
          parent = pivot;
        });
        joints.push(fJoints);
      }

      addMechFinger([-0.42, 0.16, 0.27], [0.02, 0.04, -0.07], [
        { len: 0.78, r: 0.135, curl: 0 },
        { len: 0.56, r: 0.115, curl: 0.08 },
        { len: 0.44, r: 0.095, curl: 0.06 }
      ]);
      addMechFinger([-0.46, 0.12, 0.05], [0.01, 0.01, 0.16], [
        { len: 0.83, r: 0.138, curl: 0 },
        { len: 0.59, r: 0.118, curl: 0.24 },
        { len: 0.45, r: 0.098, curl: 0.18 }
      ]);
      addMechFinger([-0.40, 0.05, -0.18], [-0.04, -0.03, 0.34], [
        { len: 0.73, r: 0.128, curl: 0 },
        { len: 0.53, r: 0.108, curl: 0.34 },
        { len: 0.41, r: 0.090, curl: 0.22 }
      ]);
      addMechFinger([-0.30, -0.04, -0.39], [-0.08, -0.06, 0.47], [
        { len: 0.59, r: 0.112, curl: 0 },
        { len: 0.43, r: 0.094, curl: 0.40 },
        { len: 0.35, r: 0.078, curl: 0.24 }
      ]);
      addMechFinger([0.04, -0.24, 0.48], [0.28, 0.26, 0.16], [
        { len: 0.66, r: 0.155, curl: 0 },
        { len: 0.54, r: 0.130, curl: 0.14 }
      ]);

      return { root, joints };
    }

    (function initHero3D() {
      const theatre = document.getElementById("heroTheatre");
      const canvas = document.getElementById("hands3dCanvas");
      const pLayer = document.getElementById("photoHandsLayer");
      const pLeft = document.getElementById("photoLeft");
      const pRight = document.getElementById("photoRight");
      const btnTogglePhoto = document.getElementById("btnTogglePhoto");
      const prefersReduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

      let photoMode = false;
      let alreadyPlayed = false;
      try {
        alreadyPlayed = Boolean(window.parent.__mpcHeroIntroPlayed);
      } catch (e) {}

      let introStart = (alreadyPlayed || prefersReduced) ? (performance.now() - 5000) : performance.now();
      if (alreadyPlayed || prefersReduced) {
        theatre.classList.add("revealed", "title-floating");
      }

      if (PHOTO_DATA_URI && PHOTO_DATA_URI.startsWith("data:image")) {
        const img = new Image();
        img.onload = () => {
          const splitX = Math.floor(img.width * 0.445);
          function cutHalf(sx, sw) {
            const c = document.createElement("canvas");
            c.width = sw; c.height = img.height;
            const ctx = c.getContext("2d");
            ctx.drawImage(img, sx, 0, sw, img.height, 0, 0, sw, img.height);
            const id = ctx.getImageData(0, 0, sw, img.height);
            const d = id.data;
            for (let i = 0; i < d.length; i += 4) {
              const r = d[i], g = d[i + 1], b = d[i + 2];
              const lum = 0.299 * r + 0.587 * g + 0.114 * b;
              const sat = Math.max(r, g, b) - Math.min(r, g, b);
              if (lum > 234 && sat < 22) d[i + 3] = 0;
              else if (lum > 214 && sat < 28) d[i + 3] = Math.round(((234 - lum) / 20) * 255);
            }
            ctx.putImageData(id, 0, 0);
            return c.toDataURL("image/png");
          }
          pLeft.src = cutHalf(0, splitX);
          pRight.src = cutHalf(splitX, img.width - splitX);
          btnTogglePhoto.style.display = "inline-block";
        };
        img.src = PHOTO_DATA_URI;
      }

      function replayIntro() {
        introStart = performance.now();
        if (!prefersReduced) {
          theatre.classList.remove("revealed", "title-floating");
        }
      }

      document.getElementById("btnReplay").addEventListener("click", replayIntro);
      btnTogglePhoto.addEventListener("click", () => {
        photoMode = !photoMode;
        pLayer.classList.toggle("active", photoMode);
        btnTogglePhoto.textContent = photoMode ? "Volver a 3D" : "🖼️ Alternar foto real";
        replayIntro();
      });

      if (typeof THREE === "undefined") {
        theatre.classList.add("revealed", "title-floating");
        return;
      }

      let renderer;
      try {
        renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
      } catch (err) {
        theatre.classList.add("revealed", "title-floating");
        return;
      }

      renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
      renderer.toneMapping = THREE.ACESFilmicToneMapping;
      renderer.toneMappingExposure = 1.15;

      const scene = new THREE.Scene();
      const camera = new THREE.PerspectiveCamera(34, 16 / 9, 0.1, 100);
      camera.position.set(0, 0.22, 10.8);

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

      const skinMat = new THREE.MeshPhysicalMaterial({
        map: makeSkinAlbedoTexture(),
        color: 0xf6d9cb,
        roughness: 0.58,
        metalness: 0.0,
        clearcoat: 0.06,
        clearcoatRoughness: 0.82,
        bumpMap: makeSkinBump(),
        bumpScale: 0.007,
        emissive: 0x451c12,
        emissiveIntensity: 0.28
      });
      const nailMat = new THREE.MeshPhysicalMaterial({
        map: makeNailTexture(),
        color: 0xffffff,
        roughness: 0.18,
        metalness: 0.0,
        clearcoat: 0.88,
        clearcoatRoughness: 0.14
      });
      const titaniumMat = new THREE.MeshPhysicalMaterial({
        color: 0xd8e2f0,
        metalness: 0.82,
        roughness: 0.26,
        clearcoat: 0.55,
        clearcoatRoughness: 0.2,
        bumpMap: makeBrushedMetalBump(),
        bumpScale: 0.012
      });
      const carbonMat = new THREE.MeshStandardMaterial({
        color: 0x162033,
        metalness: 0.45,
        roughness: 0.55
      });
      const accentMat = new THREE.MeshStandardMaterial({
        color: 0x60a5fa,
        emissive: 0x3b82f6,
        emissiveIntensity: 1.8,
        roughness: 0.2
      });

      const human = buildHumanHand3D(skinMat, nailMat);
      const robot = buildRobotHand3D(titaniumMat, carbonMat, accentMat);
      scene.add(human.root);
      scene.add(robot.root);

      const sparkCore = new THREE.Mesh(
        new THREE.SphereGeometry(0.20, 24, 24),
        new THREE.MeshBasicMaterial({ color: 0x93c5fd, transparent: true, opacity: 0 })
      );
      sparkCore.position.set(0, 0.20, 0.25);
      scene.add(sparkCore);

      const waveRing = new THREE.Mesh(
        new THREE.RingGeometry(0.18, 0.24, 48),
        new THREE.MeshBasicMaterial({ color: 0x60a5fa, side: THREE.DoubleSide, transparent: true, opacity: 0 })
      );
      waveRing.position.set(0, 0.20, 0.25);
      scene.add(waveRing);

      const pCount = 95;
      const pGeo = new THREE.BufferGeometry();
      const pPos = new Float32Array(pCount * 3);
      for (let i = 0; i < pCount; i++) {
        pPos[i * 3] = (Math.random() - 0.5) * 18;
        pPos[i * 3 + 1] = (Math.random() - 0.5) * 8;
        pPos[i * 3 + 2] = (Math.random() - 0.5) * 5 - 1.5;
      }
      pGeo.setAttribute("position", new THREE.BufferAttribute(pPos, 3));
      const particles = new THREE.Points(
        pGeo,
        new THREE.PointsMaterial({ color: 0x60a5fa, size: 0.055, transparent: true, opacity: 0.42 })
      );
      scene.add(particles);

      let dragging = false, lastX = 0, lastY = 0;
      let targetYaw = 0, targetPitch = 0, curYaw = 0, curPitch = 0;

      canvas.addEventListener("mousedown", (e) => { dragging = true; lastX = e.clientX; lastY = e.clientY; });
      window.addEventListener("mouseup", () => { dragging = false; });
      window.addEventListener("mousemove", (e) => {
        const rect = theatre.getBoundingClientRect();
        if (dragging) {
          targetYaw = Math.max(-0.45, Math.min(0.45, targetYaw + (e.clientX - lastX) * 0.0045));
          targetPitch = Math.max(-0.28, Math.min(0.28, targetPitch + (e.clientY - lastY) * 0.0035));
          lastX = e.clientX; lastY = e.clientY;
        } else if (e.clientY >= rect.top && e.clientY <= rect.bottom) {
          const nx = ((e.clientX - rect.left) / Math.max(1, rect.width) - 0.5) * 2;
          const ny = ((e.clientY - rect.top) / Math.max(1, rect.height) - 0.5) * 2;
          targetYaw = nx * 0.12;
          targetPitch = ny * 0.08;
        }
      });

      canvas.addEventListener("touchstart", (e) => {
        if (e.touches.length === 1) { dragging = true; lastX = e.touches[0].clientX; lastY = e.touches[0].clientY; }
      }, { passive: true });
      window.addEventListener("touchend", () => { dragging = false; });
      canvas.addEventListener("touchmove", (e) => {
        if (!dragging || e.touches.length !== 1) return;
        targetYaw = Math.max(-0.45, Math.min(0.45, targetYaw + (e.touches[0].clientX - lastX) * 0.005));
        targetPitch = Math.max(-0.28, Math.min(0.28, targetPitch + (e.touches[0].clientY - lastY) * 0.004));
        lastX = e.touches[0].clientX; lastY = e.touches[0].clientY;
      }, { passive: true });

      function resize3D() {
        const w = theatre.clientWidth || window.innerWidth || 1280;
        const h = theatre.clientHeight || window.innerHeight || 720;
        renderer.setSize(w, h, false);
        camera.aspect = w / h;
        camera.updateProjectionMatrix();
      }
      window.addEventListener("resize", resize3D);
      resize3D();

      const easeOutCubic = (x) => 1 - Math.pow(1 - x, 3);
      const easeInOutCubic = (x) => x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;

      function animate(now) {
        const elapsed = (now - introStart) / 1000;

        let reach = 0, openOut = 0, spark = 0;
        if (prefersReduced) {
          openOut = 1;
        } else if (elapsed < 2.1) {
          reach = easeInOutCubic(elapsed / 2.1);
        } else if (elapsed < 2.95) {
          reach = 1;
          const p = (elapsed - 2.1) / 0.85;
          spark = Math.sin(p * Math.PI);
          waveRing.scale.setScalar(1 + p * 6.8);
          waveRing.material.opacity = (1 - p) * 0.72;
        } else {
          const p = Math.min(1, (elapsed - 2.95) / 1.45);
          openOut = easeOutCubic(p);
          reach = 1 - openOut;
          waveRing.material.opacity = 0;
          if (elapsed > 3.08 && !theatre.classList.contains("revealed")) {
            theatre.classList.add("revealed");
            try { window.parent.__mpcHeroIntroPlayed = true; } catch (e) {}
          }
          if (elapsed > 4.25 && !theatre.classList.contains("title-floating")) {
            theatre.classList.add("title-floating");
          }
        }

        // Adapta la apertura lateral al ancho real de la pantalla
        const restDist = Math.max(4.8, Math.min(6.4, 3.25 * camera.aspect));
        const startDist = restDist + 0.9;
        const touchDist = 2.16;
        const dist = (elapsed < 2.95 && !prefersReduced)
          ? startDist - (startDist - touchDist) * reach
          : touchDist + (restDist - touchDist) * openOut - reach * 0.42;

        const bob = Math.sin(now * 0.0014) * 0.05;
        const zDepth = -0.85 * openOut + 0.16 * reach;

        human.root.visible = !photoMode;
        robot.root.visible = !photoMode;

        human.root.position.set(-dist, -0.04 + bob, zDepth);
        robot.root.position.set(dist, -0.04 - bob, zDepth);

        human.root.rotation.set(0.05, 0.24 - reach * 0.18 + openOut * 0.14, -0.05 + reach * 0.05);
        robot.root.rotation.set(0.05, -0.24 + reach * 0.18 - openOut * 0.14, 0.05 - reach * 0.05);

        human.joints.forEach((f, fi) => {
          f.forEach((j, ji) => {
            j.pivot.rotation.z = j.baseCurl + Math.sin(now * 0.0018 + fi * 0.6 + ji * 0.4) * 0.025 + reach * 0.05;
          });
        });
        robot.joints.forEach((f, fi) => {
          f.forEach((j, ji) => {
            j.pivot.rotation.z = j.baseCurl - Math.sin(now * 0.0018 + fi * 0.6 + ji * 0.4) * 0.025 - reach * 0.05;
          });
        });

        sparkCore.material.opacity = spark * 0.92;
        sparkCore.scale.setScalar(0.8 + spark * 1.45);
        sparkLight.intensity = spark * 3.8;
        particles.rotation.y = now * 0.00008;

        curYaw += (targetYaw - curYaw) * 0.06;
        curPitch += (targetPitch - curPitch) * 0.06;
        camera.position.x = Math.sin(curYaw) * 10.8;
        camera.position.z = Math.cos(curYaw) * 10.8;
        camera.position.y = 0.22 - curPitch * 3.2;
        camera.lookAt(0, 0.05, 0);

        if (photoMode && pLeft && pRight) {
          const pxOff = elapsed < 2.95 ? (-110 + reach * 225) : (115 - openOut * 285);
          pLeft.style.transform = `translate3d(${pxOff.toFixed(1)}px, -50%, 0)`;
          pRight.style.transform = `translate3d(${(-pxOff).toFixed(1)}px, -50%, 0)`;
        }

        renderer.render(scene, camera);
        requestAnimationFrame(animate);
      }

      requestAnimationFrame(animate);
    })();
  </script>
</body>
</html>
"""
    components.html(hero_html.replace("__PHOTO_DATA_URI__", foto_uri), height=820, scrolling=False)
    return encontrada.name if encontrada else None


def render_linea_inicio() -> None:
    """Línea luminosa + marquesina editorial a pantalla completa (de borde a borde)."""
    st.markdown(
        """
        <section class="top-line-section" aria-label="Cinta de protección laboral">
          <div class="luminous-hairline"></div>
          <div class="marquee-track">
            <span>Escudo contra estafas laborales</span> · <strong>Mi Primera Chamba</strong> ·
            <span>Normativa oficial MTPE</span> · <strong>Privacidad Ley N.° 29733</strong> ·
            <span>Verificación RUC SUNAT</span> · <strong>Empleo formal seguro</strong> ·
            <span>Escudo contra estafas laborales</span> · <strong>Mi Primera Chamba</strong> ·
            <span>Normativa oficial MTPE</span> · <strong>Privacidad Ley N.° 29733</strong> ·
            <span>Verificación RUC SUNAT</span> · <strong>Empleo formal seguro</strong> ·
          </div>
          <div class="luminous-hairline subtle"></div>
        </section>
        """,
        unsafe_allow_html=True,
    )


def render_tunel_video() -> None:
    """Túnel 3D cinético en Canvas a ancho completo sin bordes laterales."""
    html = r"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <link href="https://fonts.googleapis.com/css2?family=Atkinson+Hyperlegible:wght@400;700&family=Sora:wght@700;800&display=swap" rel="stylesheet" />
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    html, body { width: 100%; height: 100%; background: transparent; overflow: hidden; font-family: 'Atkinson Hyperlegible', sans-serif; }
    .tunnel-banner {
      position: relative;
      width: 100%;
      height: 240px;
      border-radius: 0;
      overflow: hidden;
      background: rgba(8, 12, 20, 0.56);
      border-top: 1px solid rgba(59, 130, 246, 0.22);
      border-bottom: 1px solid rgba(59, 130, 246, 0.22);
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      text-align: center;
      padding: 24px clamp(20px, 5vw, 64px);
    }
    #tunnelCanvas {
      position: absolute;
      inset: 0;
      width: 100%;
      height: 100%;
    }
    .tunnel-word {
      position: relative;
      z-index: 2;
      font-family: 'Sora', sans-serif;
      font-size: clamp(1.85rem, 4.0vw, 2.9rem);
      font-weight: 800;
      letter-spacing: 0.22em;
      text-transform: uppercase;
      color: #F8FAFC;
      text-shadow: 0 0 28px rgba(59, 130, 246, 0.85);
      transition: opacity 0.35s ease, transform 0.35s ease;
    }
    .tunnel-sub {
      position: relative;
      z-index: 2;
      margin-top: 10px;
      font-size: 1.02rem;
      color: #CBD5E1;
      max-width: 680px;
      line-height: 1.5;
    }
  </style>
</head>
<body>
  <section class="tunnel-banner">
    <canvas id="tunnelCanvas"></canvas>
    <div class="tunnel-word" id="tunnelWord">PROTECCIÓN</div>
    <div class="tunnel-sub">Analizamos enlaces sospechosos, RUC, sueldos debajo de ley y señales de engaño en segundos.</div>
  </section>
  <script>
    (function () {
      try {
        const fe = window.frameElement;
        if (fe) { fe.style.width = "100%"; fe.style.display = "block"; fe.style.border = "none"; }
      } catch (e) {}

      const c = document.getElementById("tunnelCanvas");
      const ctx = c.getContext("2d");
      const wordEl = document.getElementById("tunnelWord");
      const words = ["PROTECCIÓN", "VERIFICACIÓN", "EMPLEO FORMAL"];
      let wordIdx = 0;

      setInterval(() => {
        wordIdx = (wordIdx + 1) % words.length;
        wordEl.style.opacity = "0";
        setTimeout(() => {
          wordEl.textContent = words[wordIdx];
          wordEl.style.opacity = "1";
        }, 260);
      }, 2800);

      const stars = Array.from({ length: 95 }, () => ({
        x: (Math.random() - 0.5) * 2.4,
        y: (Math.random() - 0.5) * 2,
        z: Math.random()
      }));

      function draw() {
        const w = c.clientWidth || window.innerWidth || 1280;
        const h = c.clientHeight || 240;
        if (c.width !== w || c.height !== h) { c.width = w; c.height = h; }
        ctx.fillStyle = "rgba(6, 9, 16, 0.36)";
        ctx.fillRect(0, 0, w, h);

        const cx = w / 2, cy = h / 2;
        stars.forEach((s) => {
          s.z -= 0.008;
          if (s.z <= 0.02) { s.x = (Math.random() - 0.5) * 2.4; s.y = (Math.random() - 0.5) * 2; s.z = 1; }
          const px = cx + (s.x / s.z) * (w * 0.22);
          const py = cy + (s.y / s.z) * 130;
          const r = Math.max(0.8, (1 - s.z) * 3.5);
          ctx.fillStyle = `rgba(96, 165, 250, ${(1 - s.z) * 0.85})`;
          ctx.beginPath();
          ctx.arc(px, py, r, 0, Math.PI * 2);
          ctx.fill();
        });
        requestAnimationFrame(draw);
      }
      requestAnimationFrame(draw);
    })();
  </script>
</body>
</html>
"""
    components.html(html, height=244, scrolling=False)


def render_metricas_deslizantes(total_chunks: int, total_auditorias: int) -> None:
    """Métricas grandes con cápsulas deslizantes a ancho completo."""
    st.markdown(
        f"""
        <section class="stats-list" id="secMetricas">
          <div class="stat-row">
            <div>
              <div class="stat-num">100%</div>
              <div class="stat-label">Ocultamiento local de DNI, celular y correo antes de analizar (Ley N.° 29733)</div>
            </div>
            <div class="stat-track">
              <div class="stat-knob"></div>
              <span class="stat-track-txt">Privacidad activa</span>
            </div>
          </div>

          <div class="stat-row">
            <div>
              <div class="stat-num">{total_chunks}+</div>
              <div class="stat-label">Fragmentos verificados del MTPE, SUNAT y Llamkasun Perú</div>
            </div>
            <div class="stat-track reverse">
              <span class="stat-track-txt">Base oficial</span>
              <div class="stat-knob"></div>
            </div>
          </div>

          <div class="stat-row">
            <div>
              <div class="stat-num">{total_auditorias} reg. · 3 pasos</div>
              <div class="stat-label">Auditoría OWASP en vivo y lectura simple para jóvenes y adultos mayores</div>
            </div>
            <div class="stat-track">
              <div class="stat-knob"></div>
              <span class="stat-track-txt">Diseño accesible</span>
            </div>
          </div>
        </section>
        """,
        unsafe_allow_html=True,
    )


def render_tarjetas_abanico() -> None:
    """Sección 'Protección real, hoy.' con las 3 tarjetas inclinadas en abanico 3D a ancho completo."""
    st.markdown(
        """
        <section class="fan-section" id="secAbanico">
          <h2 class="fan-title">Protección real, <span>hoy.</span></h2>
          <p class="fan-sub">Cada consulta combina verificación técnica con lenguaje claro y directo.</p>
          <div class="fan-grid">
            <article class="fan-card">
              <div class="fan-tag">PASO 01</div>
              <h4>Detecta cobros falsos</h4>
              <p>Identifica al instante estafas de paga-para-trabajar, enlaces phishing y empresas fantasma.</p>
            </article>
            <article class="fan-card">
              <div class="fan-tag">PASO 02</div>
              <h4>Valida tus derechos</h4>
              <p>Contrasta sueldo mínimo (S/ 1,130), periodo de prueba remunerado y riesgos de obra MTPE.</p>
            </article>
            <article class="fan-card">
              <div class="fan-tag">PASO 03</div>
              <h4>Traza tu ruta formal</h4>
              <p>Crea un plan corto según tus horas libres y muestra empleos temporales formales disponibles.</p>
            </article>
          </div>
        </section>
        """,
        unsafe_allow_html=True,
    )