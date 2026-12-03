"""
Socrates AI Tutor — Classic Icon Avatar with Exact Greek Phoneme Lip-Sync (Visemes).

Ζωντανεύει το αυθεντικό εικονίδιο του Σωκράτη (socrates.jpg / socrates_256.png):
- Φυσικό ανοιγόκλειμα ματιών (με το ακριβές χρώμα δέρματος #fab78a) και απαλή κίνηση κεφαλιού.
- Ακριβές ελληνικό lip-sync ανά συλλαβή (aa, ee, oo, mbp, fv, th, sil) συγχρονισμένο
  στο χιλιοστό του δευτερολέπτου με τα WordBoundary timestamps του edge-tts.
- 100% δωρεάν, 0% GPU, 100% self-contained & offline-ready.
"""

from __future__ import annotations

import base64
import json
import os
import unicodedata
from typing import Any, Dict, List, Optional

import streamlit as st

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
AVATAR_ASSETS_DIR = os.path.join(BASE_DIR, "assets", "avatar")


def get_avatar_assets_dir() -> str:
    return AVATAR_ASSETS_DIR


def get_classic_icon_path() -> Optional[str]:
    """Επιστρέφει τη διαδρομή του αυθεντικού εικονιδίου Σωκράτη (socrates.jpg / socrates_256.png)."""
    for name in ("socrates.jpg", "socrates_256.png"):
        candidate = os.path.join(BASE_DIR, name)
        if os.path.isfile(candidate):
            return candidate
    return None


def get_portrait_path() -> Optional[str]:
    """Διατηρείται για συμβατότητα — επιστρέφει το αυθεντικό εικονίδιο του Σωκράτη."""
    return get_classic_icon_path()


@st.cache_data(show_spinner=False)
def _encode_image_data_uri(path: str, mtime: float) -> str:
    _ = mtime
    ext = os.path.splitext(path)[1].lower()
    mime = "image/png" if ext == ".png" else "image/jpeg"
    with open(path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def _safe_classic_icon_uri(fallback_uri: str = "") -> str:
    path = get_classic_icon_path()
    if path and os.path.isfile(path):
        try:
            return _encode_image_data_uri(path, os.path.getmtime(path))
        except Exception:
            pass
    return fallback_uri


def _strip_greek_accents(text: str) -> str:
    nfd = unicodedata.normalize("NFD", text.lower())
    return "".join(ch for ch in nfd if unicodedata.category(ch) != "Mn")


def _word_to_viseme_sequence(word: str) -> List[str]:
    """Μετατρέπει μια ελληνική (ή λατινική) λέξη σε λίστα visemes."""
    s = _strip_greek_accents(word)
    out: List[str] = []
    i = 0
    n = len(s)
    while i < n:
        pair = s[i : i + 2]
        if pair in ("αι", "ει", "οι", "υι"):
            out.append("ee")
            i += 2
            continue
        if pair == "ου":
            out.append("oo")
            i += 2
            continue
        if pair == "αυ":
            out.extend(["aa", "fv"])
            i += 2
            continue
        if pair == "ευ":
            out.extend(["ee", "fv"])
            i += 2
            continue
        if pair == "μπ":
            out.append("mbp")
            i += 2
            continue
        if pair in ("ντ", "γκ", "γγ", "τσ", "τζ", "th", "ch", "sh"):
            out.append("th")
            i += 2
            continue

        ch = s[i]
        i += 1
        if ch in ("α", "a"):
            out.append("aa")
        elif ch in ("ε", "η", "ι", "υ", "e", "i", "y"):
            out.append("ee")
        elif ch in ("ο", "ω", "o", "u"):
            out.append("oo")
        elif ch in ("μ", "π", "m", "p", "b"):
            out.append("mbp")
        elif ch in ("φ", "β", "f", "v"):
            out.append("fv")
        elif ch in ("ψ",):
            out.extend(["mbp", "th"])
        elif ch in ("ξ",):
            out.append("th")
        elif ch.isalpha():
            out.append("th")

    cleaned: List[str] = []
    for v in out:
        if cleaned and cleaned[-1] == v and v not in ("aa", "ee", "oo"):
            continue
        cleaned.append(v)
    return cleaned or ["aa"]


def greek_word_boundaries_to_visemes(word_boundaries: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Μετατρέπει τα WordBoundary events του edge-tts σε timeline [{t, d, v}] σε ms."""
    timeline: List[Dict[str, Any]] = []
    for wb in word_boundaries:
        start_ms = int(wb.get("offset_ms", 0))
        dur_ms = max(60, int(wb.get("duration_ms", 180)))
        text = str(wb.get("text", "")).strip()
        if not text:
            continue

        seq = _word_to_viseme_sequence(text)
        weights = [1.55 if v in ("aa", "ee", "oo") else 0.72 for v in seq]
        total_w = sum(weights) or 1.0
        cursor = float(start_ms)
        for v, w in zip(seq, weights):
            seg_d = max(32.0, dur_ms * (w / total_w))
            timeline.append({"t": round(cursor), "d": round(seg_d), "v": v})
            cursor += seg_d

    return timeline


def build_sidebar_avatar_html(
    is_locked: bool = False,
    initial_state: str = "idle",
    fallback_avatar_uri: str = "",
) -> str:
    """Ζωντανεύει το αυθεντικό εικονίδιο Σωκράτη σε HiDPI Canvas (60 FPS) με ακριβές ελληνικό lip-sync."""
    icon_uri = _safe_classic_icon_uri(fallback_avatar_uri)
    lock_badge_html = (
        '<div class="soc-lock-badge">🚨 Κλειδωμένο</div>' if is_locked else ""
    )

    return f"""<!DOCTYPE html>
<html lang="el">
<head>
<meta charset="utf-8" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 100%;
    height: 100%;
    overflow: hidden;
    background: transparent;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  }}

  .soc-card {{
    background: linear-gradient(180deg, #ffffff 0%, #eff6ff 58%, #dbeafe 100%);
    border: 1.5px solid #3b82f6;
    border-radius: 15px;
    padding: 8px 10px;
    box-shadow:
      inset 0 2px 1px rgba(255, 255, 255, 0.96),
      inset 0 -2px 4px rgba(59, 130, 246, 0.14),
      0 4px 0 #2563eb,
      0 8px 16px rgba(37, 99, 235, 0.18);
    display: flex;
    flex-direction: row;
    align-items: center;
    gap: 11px;
  }}

  .soc-canvas-wrap {{
    position: relative;
    width: 86px;
    height: 86px;
    min-width: 86px;
    border-radius: 50%;
    padding: 3px;
    background: conic-gradient(from 180deg, #2563eb, #38bdf8, #44adc0, #2563eb);
    box-shadow: 0 3px 10px rgba(15, 23, 42, 0.2);
    transition: box-shadow 0.18s ease;
  }}

  .soc-canvas-wrap.talking {{
    background: conic-gradient(from 0deg, #0284c7, #38bdf8, #60a5fa, #0284c7);
    box-shadow: 0 0 0 3px rgba(56, 189, 248, 0.45), 0 0 16px rgba(14, 165, 233, 0.52);
  }}

  .soc-canvas-inner {{
    width: 100%;
    height: 100%;
    border-radius: 50%;
    overflow: hidden;
    background: #44adc0;
  }}

  canvas#soc_classic_canvas {{
    width: 100%;
    height: 100%;
    display: block;
  }}

  .soc-meta {{
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    justify-content: center;
    text-align: left;
    gap: 3px;
    min-width: 0;
  }}

  .soc-name {{
    font-size: 1.15rem;
    font-weight: 800;
    color: #072b52;
    letter-spacing: -0.2px;
    line-height: 1.15;
  }}

  .soc-role {{
    font-size: 0.78rem;
    font-weight: 700;
    color: #1d4ed8;
    line-height: 1.2;
  }}

  .soc-lock-badge {{
    margin-top: 2px;
    background-color: #fee2e2;
    border: 1.5px solid #ef4444;
    border-radius: 6px;
    padding: 1px 8px;
    font-size: 0.68rem;
    font-weight: 800;
    color: #dc2626;
  }}
</style>
</head>
<body>
  <div class="soc-card">
    <div id="soc_wrap" class="soc-canvas-wrap">
      <div class="soc-canvas-inner">
        <canvas id="soc_classic_canvas" width="336" height="336"></canvas>
      </div>
    </div>

    <div class="soc-meta">
      <div class="soc-name">Σωκράτης</div>
      <div class="soc-role">AI Tutor Γυμνασίου</div>
      {lock_badge_html}
    </div>
  </div>

<script>
(function() {{
  const canvas = document.getElementById("soc_classic_canvas");
  const ctx = canvas.getContext("2d");
  const wrap = document.getElementById("soc_wrap");

  const W = 336, H = 336;
  const baseImg = new Image();
  let imgLoaded = false;
  baseImg.onload = function() {{ imgLoaded = true; }};
  baseImg.src = {json.dumps(icon_uri)};

  // Ακριβείς μετρημένες συντεταγμένες στο αυθεντικό socrates.jpg (1024x1024)
  // Crop του εσωτερικού κύκλου (αφαιρούμε το λευκό περιθώριο 9.5% γύρω-γύρω)
  const CROP_PAD = 0.095;
  const CROP_SPAN = 1.0 - 2 * CROP_PAD;

  function normToCanvasX(nx) {{ return ((nx - CROP_PAD) / CROP_SPAN) * W; }}
  function normToCanvasY(ny) {{ return ((ny - CROP_PAD) / CROP_SPAN) * H; }}

  const MOUTH_CX = normToCanvasX(0.4995);
  const MOUTH_CY = normToCanvasY(0.542);
  const L_EYE_X  = normToCanvasX(0.4233);
  const R_EYE_X  = normToCanvasX(0.5752);
  const EYE_Y    = normToCanvasY(0.3906);

  const VISEME_SHAPES = {{
    sil: {{ open: 0.00, width: 0.58, round: 0.00, press: 0.0, teeth: 0.0, tongue: 0.0 }},
    aa:  {{ open: 0.94, width: 0.66, round: 0.22, press: 0.0, teeth: 0.78, tongue: 0.72 }},
    ee:  {{ open: 0.44, width: 0.96, round: 0.00, press: 0.0, teeth: 0.92, tongue: 0.35 }},
    oo:  {{ open: 0.72, width: 0.38, round: 0.95, press: 0.0, teeth: 0.18, tongue: 0.25 }},
    mbp: {{ open: 0.00, width: 0.52, round: 0.00, press: 1.0, teeth: 0.00, tongue: 0.00 }},
    fv:  {{ open: 0.18, width: 0.72, round: 0.00, press: 0.4, teeth: 0.95, tongue: 0.00 }},
    th:  {{ open: 0.36, width: 0.70, round: 0.10, press: 0.0, teeth: 0.68, tongue: 0.78 }}
  }};

  const LABELS = {{
    idle: "Έτοιμος να σε ακούσει",
    talk_explain: "🎙️ Εξηγεί...",
    talk_question: "🎙️ Σε ρωτάει...",
    talking: "🎙️ Ομιλεί...",
    thinking: "🤔 Σκέφτεται...",
    nod: "👏 Εξαιρετικά!"
  }};

  let state = {json.dumps(initial_state)};
  let visemeTimeline = [];
  let currentAudioMs = -1;
  let lastAudioLevel = 0;

  const cur = {{
    open: 0, width: 0.58, round: 0, press: 0, teeth: 0, tongue: 0,
    talkBlend: 0, headTilt: 0, headBob: 0, blink: 0
  }};

  let nextBlinkAt = performance.now() + 2500;
  let blinkPhase = 0;

  function lerp(a, b, f) {{ return a + (b - a) * f; }}

  function lookupVisemeAt(ms) {{
    if (!visemeTimeline || !visemeTimeline.length || ms < 0) return null;
    for (let i = 0; i < visemeTimeline.length; i++) {{
      const seg = visemeTimeline[i];
      if (ms >= seg.t && ms <= seg.t + seg.d) return seg.v;
      if (seg.t > ms) break;
    }}
    return "sil";
  }}

  function setAvatarState(newState, payload) {{
    const normalized = newState || "idle";
    const isTalking = (
      normalized === "talking" ||
      normalized === "talk_explain" ||
      normalized === "talk_question"
    );

    if (payload && typeof payload === "object") {{
      if (Array.isArray(payload.visemes)) visemeTimeline = payload.visemes;
      if (typeof payload.timeMs === "number") currentAudioMs = payload.timeMs;
      if (typeof payload.level === "number") lastAudioLevel = payload.level;
    }} else if (typeof payload === "number") {{
      lastAudioLevel = payload;
    }}

    if (normalized === "idle") {{
      currentAudioMs = -1;
      lastAudioLevel = 0;
    }}

    if (state !== normalized) {{
      state = normalized;
      wrap.classList.toggle("talking", isTalking);
    }}
  }}

  function drawFrame(now) {{
    const tSec = now * 0.001;
    const isTalking = (state === "talking" || state === "talk_explain" || state === "talk_question");
    const isQuestion = (state === "talk_question");

    // 1. Υπολογισμός ακριβούς ελληνικού viseme
    let targetShape = VISEME_SHAPES.sil;
    if (isTalking) {{
      const vKey = lookupVisemeAt(currentAudioMs);
      if (vKey && VISEME_SHAPES[vKey]) {{
        const base = VISEME_SHAPES[vKey];
        const ampBoost = lastAudioLevel > 0.04 ? (0.84 + Math.min(0.30, lastAudioLevel * 0.42)) : 0.94;
        targetShape = {{
          open: Math.min(1, base.open * ampBoost),
          width: base.width,
          round: base.round,
          press: base.press,
          teeth: base.teeth,
          tongue: base.tongue
        }};
      }} else if (lastAudioLevel > 0.05) {{
        const lvl = Math.min(1, lastAudioLevel * 1.15);
        targetShape = {{
          open: lvl * 0.85,
          width: 0.58 + Math.sin(tSec * 14) * 0.14,
          round: Math.max(0, Math.cos(tSec * 11) * 0.45),
          press: lvl < 0.12 ? 0.5 : 0,
          teeth: lvl * 0.65,
          tongue: lvl * 0.45
        }};
      }}
    }}

    const mLerp = isTalking ? 0.46 : 0.24;
    cur.open      = lerp(cur.open, targetShape.open, mLerp);
    cur.width     = lerp(cur.width, targetShape.width, mLerp);
    cur.round     = lerp(cur.round, targetShape.round, mLerp);
    cur.press     = lerp(cur.press, targetShape.press, mLerp);
    cur.teeth     = lerp(cur.teeth, targetShape.teeth, mLerp);
    cur.tongue    = lerp(cur.tongue, targetShape.tongue, mLerp);
    cur.talkBlend = lerp(cur.talkBlend, isTalking ? 1.0 : 0.0, 0.22);

    // 2. Φυσικό βλεφάρισμα
    if (now >= nextBlinkAt && blinkPhase === 0) blinkPhase = 1;
    if (blinkPhase === 1) {{
      cur.blink = lerp(cur.blink, 1.0, 0.48);
      if (cur.blink > 0.92) blinkPhase = 2;
    }} else if (blinkPhase === 2) {{
      cur.blink = lerp(cur.blink, 0.0, 0.36);
      if (cur.blink < 0.05) {{
        cur.blink = 0;
        blinkPhase = 0;
        nextBlinkAt = now + 2600 + Math.random() * 3200;
      }}
    }}

    // 3. Απαλή ζωντανή κίνηση κεφαλιού
    const targetTilt = isTalking
      ? Math.sin(tSec * 2.1) * 0.032 + (isQuestion ? 0.025 : 0)
      : Math.sin(tSec * 0.8) * 0.012;
    const targetBob = isTalking
      ? Math.sin(tSec * 3.4) * 2.2 + cur.open * 1.4
      : Math.sin(tSec * 1.2) * 1.5;
    cur.headTilt = lerp(cur.headTilt, targetTilt, 0.1);
    cur.headBob  = lerp(cur.headBob, targetBob, 0.12);

    // ==================== RENDER ====================
    ctx.clearRect(0, 0, W, H);
    ctx.fillStyle = "#44adc0";
    ctx.fillRect(0, 0, W, H);

    ctx.save();
    ctx.translate(W / 2, H / 2 + cur.headBob);
    ctx.rotate(cur.headTilt);
    ctx.scale(1.03, 1.03);
    ctx.translate(-W / 2, -H / 2);

    if (imgLoaded) {{
      const sx = baseImg.width * CROP_PAD;
      const sy = baseImg.height * CROP_PAD;
      const sw = baseImg.width * CROP_SPAN;
      const sh = baseImg.height * CROP_SPAN;
      ctx.drawImage(baseImg, sx, sy, sw, sh, 0, 0, W, H);
    }}

    // 1. Φυσικά βλέφαρα (στο ακριβές χρώμα δέρματος #fab78a του παλιού εικονιδίου)
    if (cur.blink > 0.04) {{
      const lidH = 22 * cur.blink;
      [L_EYE_X, R_EYE_X].forEach((ex) => {{
        ctx.save();
        ctx.beginPath();
        ctx.ellipse(ex, EYE_Y, 17, 13, 0, 0, Math.PI * 2);
        ctx.clip();

        ctx.fillStyle = "#fab78a";
        ctx.fillRect(ex - 20, EYE_Y - 14, 40, lidH);

        // Καμπύλη γραμμή κλειστού βλεφάρου στο στυλ του καρτούν
        ctx.strokeStyle = "#5c3b28";
        ctx.lineWidth = 2.8;
        ctx.lineCap = "round";
        ctx.beginPath();
        ctx.moveTo(ex - 13, EYE_Y - 13 + lidH);
        ctx.quadraticCurveTo(ex, EYE_Y - 10 + lidH, ex + 13, EYE_Y - 13 + lidH);
        ctx.stroke();
        ctx.restore();
      }});
    }}

    // 2. Ακριβές Αρθρωτό Στόμα (Viseme Lip-Sync) όταν μιλάει ο Σωκράτης
    if (cur.talkBlend > 0.04) {{
      ctx.save();
      ctx.globalAlpha = cur.talkBlend;

      // Αόρατη κάλυψη του στατικού χαμόγελου με το ακριβές χρώμα γενιού (#b9b8b6)
      const patchGrad = ctx.createRadialGradient(MOUTH_CX, MOUTH_CY + 3, 18, MOUTH_CX, MOUTH_CY + 3, 38);
      patchGrad.addColorStop(0, "rgba(185, 184, 182, 1)");
      patchGrad.addColorStop(0.78, "rgba(185, 184, 182, 0.98)");
      patchGrad.addColorStop(1, "rgba(185, 184, 182, 0)");
      ctx.fillStyle = patchGrad;
      ctx.beginPath();
      ctx.ellipse(MOUTH_CX, MOUTH_CY + 3, 40, 26, 0, 0, Math.PI * 2);
      ctx.fill();

      // Παραμετρικό καρτούν στόμα στο στυλ του socrates.jpg
      const mW = 11 + cur.width * 22;   // 11..33 px
      const mH = cur.open * 21;         // 0..21 px
      const roundPull = cur.round * 4;
      const my = MOUTH_CY - 2;

      if (mH > 1.3) {{
        // Εσωτερικό στόματος
        ctx.save();
        ctx.beginPath();
        ctx.moveTo(MOUTH_CX - mW, my);
        ctx.quadraticCurveTo(MOUTH_CX, my - 3 - roundPull * 0.4, MOUTH_CX + mW, my);
        ctx.quadraticCurveTo(MOUTH_CX, my + mH * 1.55 + roundPull, MOUTH_CX - mW, my);
        ctx.closePath();
        ctx.fillStyle = "#6e2626";
        ctx.fill();
        ctx.clip();

        // Άνω λευκά δόντια (όπως στο καρτούν)
        if (cur.teeth > 0.15) {{
          ctx.fillStyle = "#ffffff";
          ctx.beginPath();
          ctx.roundRect(MOUTH_CX - mW * 0.78, my - 2, mW * 1.56, 5 + cur.teeth * 3.8, 3);
          ctx.fill();
        }}

        // Ροζ γλώσσα (στο χρώμα του παλιού εικονιδίου #e87a6b)
        if (cur.tongue > 0.15 && mH > 4) {{
          ctx.fillStyle = "#e87a6b";
          ctx.beginPath();
          ctx.ellipse(MOUTH_CX, my + mH * 1.18, mW * 0.62, mH * 0.56, 0, 0, Math.PI * 2);
          ctx.fill();
        }}
        ctx.restore();

        // Καθαρό καφέ καρτούν περίγραμμα στόματος (ίδιο με το υπόλοιπο εικονίδιο)
        ctx.strokeStyle = "#5c3b28";
        ctx.lineWidth = 3.2;
        ctx.lineJoin = "round";
        ctx.beginPath();
        ctx.moveTo(MOUTH_CX - mW, my);
        ctx.quadraticCurveTo(MOUTH_CX, my - 3 - roundPull * 0.4, MOUTH_CX + mW, my);
        ctx.quadraticCurveTo(MOUTH_CX, my + mH * 1.55 + roundPull, MOUTH_CX - mW, my);
        ctx.closePath();
        ctx.stroke();
      }} else {{
        // Κλειστά χείλη (παύση ή Μ/Π/Β)
        const curve = cur.press > 0.4 ? 0 : 4.5;
        ctx.strokeStyle = "#5c3b28";
        ctx.lineWidth = cur.press > 0.4 ? 4.2 : 3.2;
        ctx.lineCap = "round";
        ctx.beginPath();
        ctx.moveTo(MOUTH_CX - mW * 0.85, my + 4);
        ctx.quadraticCurveTo(MOUTH_CX, my + 4 + curve, MOUTH_CX + mW * 0.85, my + 4);
        ctx.stroke();
      }}

      ctx.restore();
    }}

    ctx.restore();
    requestAnimationFrame(drawFrame);
  }}

  // Σύνδεση BroadcastChannel (60 FPS συγχρονισμός με audio.currentTime)
  try {{
    const ch = new BroadcastChannel("socrates_avatar_sync");
    ch.onmessage = function(ev) {{
      const d = ev && ev.data;
      if (d && d.type === "socrates_avatar_state") {{
        setAvatarState(d.state, d.payload !== undefined ? d.payload : d.level);
      }}
    }};
  }} catch (e) {{}}

  try {{
    window.parent.__socratesSetAvatarState = setAvatarState;
  }} catch (e) {{}}

  requestAnimationFrame(drawFrame);
}})();
</script>
</body>
</html>"""


def render_sidebar_avatar(
    render_html_iframe_fn,
    is_locked: bool = False,
    initial_state: str = "idle",
    fallback_avatar_uri: str = "",
) -> None:
    """Αποδίδει το ζωντανό κλασικό εικονίδιο του Σωκράτη στην κορυφή της πλαϊνής μπάρας."""
    import streamlit.components.v1 as components

    html_code = build_sidebar_avatar_html(
        is_locked=is_locked,
        initial_state=initial_state,
        fallback_avatar_uri=fallback_avatar_uri,
    )
    try:
        components.html(html_code, height=114, scrolling=False)
    except Exception:
        render_html_iframe_fn(html_code, height=114, scrolling=False)
