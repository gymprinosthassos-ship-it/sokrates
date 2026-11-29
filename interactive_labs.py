"""
interactive_labs.py — 3 Διαδραστικά Μίνι-Εργαστήρια (τύπου Brilliant.org)
για τον «Σωκράτη AI Tutor Γυμνασίου».

Καθαρό HTML/CSS/JS, 0 εξωτερικές βιβλιοθήκες, άμεση απόκριση σε tablets & διαδραστικό πίνακα:
1. ⚖️ Ζυγαριά Εξισώσεων (Άλγεβρα 1ου βαθμού)
2. 🍕 Εργαστήριο Κλασμάτων (Ισοδύναμα κλάσματα & σύγκριση)
3. 📐 Ζωντανό Πυθαγόρειο Τρίγωνο (α² + β² = γ²)
"""

INTERACTIVE_LABS = {
    "equation_balance": "⚖️ Ζυγαριά Εξισώσεων",
    "fractions_lab": "🍕 Εργαστήριο Κλασμάτων",
    "pythagoras_lab": "📐 Πυθαγόρειο Τρίγωνο",
}


def get_equation_balance_lab_html() -> str:
    return """<!DOCTYPE html>
<html lang="el">
<head>
<meta charset="UTF-8">
<style>
  * { box-sizing: border-box; font-family: system-ui, -apple-system, sans-serif; }
  body { margin: 0; padding: 10px; background: #f8fafc; color: #0f172a; }
  .card { background: #ffffff; border: 2px solid #93c5fd; border-radius: 16px; padding: 16px; max-width: 680px; margin: 0 auto; box-shadow: 0 4px 14px rgba(15,52,96,0.08); }
  .header { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px; margin-bottom: 10px; }
  .title { font-size: 1.1rem; font-weight: 800; color: #1e3a8a; }
  .eq-display { text-align: center; font-size: 1.55rem; font-weight: 900; color: #0f172a; background: #eff6ff; border: 2px solid #bfdbfe; border-radius: 12px; padding: 10px; margin-bottom: 14px; letter-spacing: 0.5px; }
  .scale-area { display: flex; justify-content: space-around; align-items: flex-end; min-height: 120px; border-bottom: 6px solid #1e3a8a; border-radius: 4px; padding: 10px 8px 6px 8px; margin-bottom: 6px; background: linear-gradient(180deg, #ffffff 0%, #f1f5f9 100%); }
  .pan { width: 46%; display: flex; flex-wrap: wrap; gap: 6px; justify-content: center; align-items: flex-end; min-height: 85px; padding: 8px; background: #ffffff; border: 2px dashed #cbd5e1; border-radius: 12px; }
  .fulcrum { width: 0; height: 0; border-left: 22px solid transparent; border-right: 22px solid transparent; border-bottom: 24px solid #1e3a8a; margin: 0 auto 14px auto; }
  .box-x { background: linear-gradient(135deg, #3b82f6, #1d4ed8); color: #fff; font-weight: 900; font-size: 1rem; width: 40px; height: 40px; border-radius: 10px; display: inline-flex; align-items: center; justify-content: center; box-shadow: 0 3px 0 #1e3a8a; }
  .box-1 { background: linear-gradient(135deg, #fbbf24, #d97706); color: #fff; font-weight: 800; font-size: 0.88rem; width: 28px; height: 28px; border-radius: 50%; display: inline-flex; align-items: center; justify-content: center; box-shadow: 0 2px 0 #92400e; }
  .controls { display: flex; flex-wrap: wrap; gap: 8px; justify-content: center; margin-top: 10px; }
  .btn { border: none; border-radius: 10px; padding: 9px 14px; font-size: 0.92rem; font-weight: 800; cursor: pointer; transition: transform 0.1s; }
  .btn:active { transform: translateY(1px); }
  .btn-op { background: #dbeafe; color: #1e3a8a; border: 1.5px solid #3b82f6; }
  .btn-op:hover { background: #bfdbfe; }
  .btn-div { background: #f3e8ff; color: #581c87; border: 1.5px solid #9333ea; }
  .btn-div:hover { background: #e9d5ff; }
  .btn-reset { background: #f1f5f9; color: #334155; border: 1.5px solid #94a3b8; }
  .btn-new { background: #1d4ed8; color: #ffffff; }
  .msg { text-align: center; margin-top: 12px; font-weight: 700; font-size: 0.95rem; min-height: 24px; color: #334155; }
  .msg.win { color: #15803d; background: #dcfce7; border: 1.5px solid #22c55e; border-radius: 10px; padding: 8px; }
  .rule { text-align: center; font-size: 0.82rem; color: #475569; margin-bottom: 8px; }
</style>
</head>
<body>
<div class="card">
  <div class="header">
    <div class="title">⚖️ Ζυγαριά Εξισώσεων — Βρες το x!</div>
    <button class="btn btn-new" onclick="nextEq()">🎲 Νέα Εξίσωση</button>
  </div>
  <div class="rule">Χρυσός κανόνας: Ό,τι κάνεις στο αριστερό μέλος, γίνεται ταυτόχρονα και στο δεξί!</div>
  <div class="eq-display" id="eqText">2x + 4 = 10</div>
  <div class="scale-area">
    <div class="pan" id="leftPan"></div>
    <div class="pan" id="rightPan"></div>
  </div>
  <div class="fulcrum"></div>
  <div class="controls">
    <button class="btn btn-op" onclick="addBoth(-1)">−1 και στα δύο</button>
    <button class="btn btn-op" onclick="addBoth(-2)">−2 και στα δύο</button>
    <button class="btn btn-op" onclick="addBoth(1)">+1 και στα δύο</button>
    <button class="btn btn-div" onclick="divBoth(2)">÷2 και στα δύο</button>
    <button class="btn btn-div" onclick="divBoth(3)">÷3 και στα δύο</button>
    <button class="btn btn-div" onclick="divBoth(4)">÷4 και στα δύο</button>
    <button class="btn btn-reset" onclick="resetEq()">↺ Αρχή</button>
  </div>
  <div class="msg" id="msgBox">Δοκίμασε να διώξεις πρώτα τα κίτρινα βαρίδια (+1) από την πλευρά του x!</div>
</div>
<script>
const puzzles = [
  { a: 2, b: 4, c: 10 },
  { a: 3, b: 2, c: 11 },
  { a: 2, b: 6, c: 14 },
  { a: 4, b: 1, c: 9 },
  { a: 3, b: 5, c: 17 }
];
let idx = 0, a = 2, b = 4, c = 10;

function render() {
  let lhs = (a === 1 ? "x" : a + "x") + (b > 0 ? " + " + b : "");
  document.getElementById("eqText").textContent = lhs + " = " + c;

  const lp = document.getElementById("leftPan");
  const rp = document.getElementById("rightPan");
  lp.innerHTML = ""; rp.innerHTML = "";
  for (let i = 0; i < a; i++) lp.innerHTML += '<span class="box-x">x</span>';
  for (let i = 0; i < b; i++) lp.innerHTML += '<span class="box-1">1</span>';
  for (let i = 0; i < c; i++) rp.innerHTML += '<span class="box-1">1</span>';

  const msg = document.getElementById("msgBox");
  if (a === 1 && b === 0) {
    msg.className = "msg win";
    msg.textContent = "🎉 Μπράβο! Η ζυγαριά ισορρόπησε και βρήκες ότι x = " + c + "!";
  } else {
    msg.className = "msg";
  }
}

function addBoth(delta) {
  if (b + delta < 0 || c + delta < 0) {
    document.getElementById("msgBox").textContent = "⚠️ Δεν υπάρχουν αρκετά βαρίδια (1) για να αφαιρέσεις τόσο!";
    return;
  }
  b += delta; c += delta;
  document.getElementById("msgBox").textContent = (delta < 0 ? "Αφαίρεσες " + Math.abs(delta) : "Πρόσθεσες " + delta) + " και από τις δύο πλευρές!";
  render();
}

function divBoth(d) {
  if (b !== 0) {
    document.getElementById("msgBox").textContent = "💡 Καλύτερα διώξε πρώτα τα κίτρινα βαρίδια (1) πριν διαιρέσεις!";
    return;
  }
  if (a % d !== 0 || c % d !== 0) {
    document.getElementById("msgBox").textContent = "🤔 Δεν διαιρείται ακριβώς με το " + d + ". Δοκίμασε άλλον αριθμό!";
    return;
  }
  a /= d; c /= d;
  document.getElementById("msgBox").textContent = "Διαίρεσες και τις δύο πλευρές με το " + d + "!";
  render();
}

function resetEq() {
  a = puzzles[idx].a; b = puzzles[idx].b; c = puzzles[idx].c;
  document.getElementById("msgBox").textContent = "Ξεκινάμε ξανά! Πώς θα αφήσεις μόνο του το x;";
  render();
}

function nextEq() {
  idx = (idx + 1) % puzzles.length;
  resetEq();
}

render();
</script>
</body>
</html>"""


def get_fractions_lab_html() -> str:
    return """<!DOCTYPE html>
<html lang="el">
<head>
<meta charset="UTF-8">
<style>
  * { box-sizing: border-box; font-family: system-ui, -apple-system, sans-serif; }
  body { margin: 0; padding: 10px; background: #f8fafc; color: #0f172a; }
  .card { background: #fff; border: 2px solid #93c5fd; border-radius: 16px; padding: 16px; max-width: 680px; margin: 0 auto; box-shadow: 0 4px 14px rgba(15,52,96,0.08); }
  .title { font-size: 1.1rem; font-weight: 800; color: #1e3a8a; text-align: center; margin-bottom: 12px; }
  .grid { display: grid; grid-template-columns: 1fr auto 1fr; gap: 12px; align-items: center; }
  .panel { background: #f8fafc; border: 1.5px solid #cbd5e1; border-radius: 14px; padding: 12px; text-align: center; }
  .frac-big { font-size: 1.65rem; font-weight: 900; color: #1d4ed8; margin-bottom: 6px; }
  .frac-sub { font-size: 0.85rem; color: #475569; margin-bottom: 10px; font-weight: 600; }
  .bar { display: flex; height: 34px; border: 2px solid #1e3a8a; border-radius: 8px; overflow: hidden; margin: 10px 0; background: #e2e8f0; }
  .seg { flex: 1; border-right: 1.5px solid #ffffff; transition: background 0.15s; }
  .seg:last-child { border-right: none; }
  .seg.filled-a { background: #3b82f6; }
  .seg.filled-b { background: #10b981; }
  .slider-row { display: flex; align-items: center; justify-content: space-between; font-size: 0.85rem; font-weight: 700; margin: 6px 0; gap: 6px; }
  input[type=range] { flex: 1; accent-color: #2563eb; }
  .cmp-box { text-align: center; padding: 10px 12px; border-radius: 14px; font-weight: 900; font-size: 1.35rem; min-width: 90px; }
  .cmp-eq { background: #dcfce7; border: 2px solid #22c55e; color: #15803d; }
  .cmp-ne { background: #fef3c7; border: 2px solid #f59e0b; color: #92400e; }
  .cmp-lbl { font-size: 0.78rem; display: block; margin-top: 2px; }
</style>
</head>
<body>
<div class="card">
  <div class="title">🍕 Εργαστήριο Κλασμάτων — Ανακάλυψε τα Ισοδύναμα Κλάσματα!</div>
  <div class="grid">
    <div class="panel">
      <div class="frac-big" id="txtA">1 / 2</div>
      <div class="frac-sub" id="decA">= 0.50 (50%)</div>
      <div class="bar" id="barA"></div>
      <div class="slider-row"><span>Αριθμητής:</span><input type="range" id="numA" min="0" max="12" value="1" oninput="update()"></div>
      <div class="slider-row"><span>Παρονομ.:</span><input type="range" id="denA" min="1" max="12" value="2" oninput="update()"></div>
    </div>
    <div class="cmp-box cmp-eq" id="cmpBox">=<span class="cmp-lbl">ΙΣΟΔΥΝΑΜΑ!</span></div>
    <div class="panel">
      <div class="frac-big" style="color:#059669;" id="txtB">2 / 4</div>
      <div class="frac-sub" id="decB">= 0.50 (50%)</div>
      <div class="bar" id="barB"></div>
      <div class="slider-row"><span>Αριθμητής:</span><input type="range" id="numB" min="0" max="12" value="2" oninput="update()"></div>
      <div class="slider-row"><span>Παρονομ.:</span><input type="range" id="denB" min="1" max="12" value="4" oninput="update()"></div>
    </div>
  </div>
</div>
<script>
function drawBar(elId, num, den, cls) {
  const el = document.getElementById(elId);
  el.innerHTML = "";
  for (let i = 0; i < den; i++) {
    const d = document.createElement("div");
    d.className = "seg" + (i < num ? " " + cls : "");
    el.appendChild(d);
  }
}
function update() {
  let nA = parseInt(document.getElementById("numA").value);
  let dA = parseInt(document.getElementById("denA").value);
  if (nA > dA) { nA = dA; document.getElementById("numA").value = nA; }
  document.getElementById("numA").max = dA;

  let nB = parseInt(document.getElementById("numB").value);
  let dB = parseInt(document.getElementById("denB").value);
  if (nB > dB) { nB = dB; document.getElementById("numB").value = nB; }
  document.getElementById("numB").max = dB;

  const vA = nA / dA, vB = nB / dB;
  document.getElementById("txtA").textContent = nA + " / " + dA;
  document.getElementById("decA").textContent = "= " + vA.toFixed(2) + " (" + Math.round(vA*100) + "%)";
  document.getElementById("txtB").textContent = nB + " / " + dB;
  document.getElementById("decB").textContent = "= " + vB.toFixed(2) + " (" + Math.round(vB*100) + "%)";

  drawBar("barA", nA, dA, "filled-a");
  drawBar("barB", nB, dB, "filled-b");

  const cb = document.getElementById("cmpBox");
  if (nA * dB === nB * dA) {
    cb.className = "cmp-box cmp-eq";
    cb.innerHTML = '=<span class="cmp-lbl">🎉 ΙΣΟΔΥΝΑΜΑ!</span>';
  } else if (vA > vB) {
    cb.className = "cmp-box cmp-ne";
    cb.innerHTML = '&gt;<span class="cmp-lbl">Μεγαλύτερο το Α</span>';
  } else {
    cb.className = "cmp-box cmp-ne";
    cb.innerHTML = '&lt;<span class="cmp-lbl">Μεγαλύτερο το Β</span>';
  }
}
update();
</script>
</body>
</html>"""


def get_pythagoras_lab_html() -> str:
    return """<!DOCTYPE html>
<html lang="el">
<head>
<meta charset="UTF-8">
<style>
  * { box-sizing: border-box; font-family: system-ui, -apple-system, sans-serif; }
  body { margin: 0; padding: 10px; background: #f8fafc; color: #0f172a; }
  .card { background: #fff; border: 2px solid #93c5fd; border-radius: 16px; padding: 16px; max-width: 680px; margin: 0 auto; box-shadow: 0 4px 14px rgba(15,52,96,0.08); }
  .title { font-size: 1.1rem; font-weight: 800; color: #1e3a8a; text-align: center; margin-bottom: 10px; }
  .layout { display: grid; grid-template-columns: 1.1fr 1fr; gap: 14px; align-items: center; }
  .svg-box { background: #f8fafc; border: 1.5px solid #cbd5e1; border-radius: 12px; padding: 8px; text-align: center; }
  .formula { background: #eff6ff; border: 2px solid #bfdbfe; border-radius: 12px; padding: 10px 12px; font-size: 1.02rem; font-weight: 800; color: #1e3a8a; margin-bottom: 10px; line-height: 1.5; }
  .slider-row { margin: 8px 0; font-size: 0.9rem; font-weight: 700; }
  input[type=range] { width: 100%; accent-color: #2563eb; }
  .presets { display: flex; gap: 6px; flex-wrap: wrap; margin-top: 8px; }
  .pbtn { background: #f3e8ff; border: 1.5px solid #9333ea; color: #581c87; font-weight: 800; font-size: 0.8rem; border-radius: 8px; padding: 5px 10px; cursor: pointer; }
  .pbtn:hover { background: #e9d5ff; }
</style>
</head>
<body>
<div class="card">
  <div class="title">📐 Ζωντανό Πυθαγόρειο Θεώρημα (α² + β² = γ²)</div>
  <div class="layout">
    <div class="svg-box">
      <svg id="pySvg" viewBox="0 0 260 220" width="100%" height="210"></svg>
    </div>
    <div>
      <div class="formula" id="fBox">3² + 4² = 9 + 16 = 25<br>⇒ γ = √25 = 5</div>
      <div class="slider-row">Κάθετη πλευρά α = <span id="valA" style="color:#2563eb;">3</span>
        <input type="range" id="slA" min="1" max="12" value="3" oninput="drawPy()">
      </div>
      <div class="slider-row">Κάθετη πλευρά β = <span id="valB" style="color:#059669;">4</span>
        <input type="range" id="slB" min="1" max="12" value="4" oninput="drawPy()">
      </div>
      <div class="presets">
        <button class="pbtn" onclick="setAB(3,4)">Τριάδα 3-4-5</button>
        <button class="pbtn" onclick="setAB(6,8)">Τριάδα 6-8-10</button>
        <button class="pbtn" onclick="setAB(5,12)">Τριάδα 5-12-13</button>
      </div>
    </div>
  </div>
</div>
<script>
function setAB(a, b) {
  document.getElementById("slA").value = a;
  document.getElementById("slB").value = b;
  drawPy();
}
function drawPy() {
  const a = parseInt(document.getElementById("slA").value);
  const b = parseInt(document.getElementById("slB").value);
  const c2 = a*a + b*b;
  const c = Math.sqrt(c2);
  const cStr = Number.isInteger(c) ? c.toString() : c.toFixed(2);
  document.getElementById("valA").textContent = a;
  document.getElementById("valB").textContent = b;
  document.getElementById("fBox").innerHTML =
    `<span style="color:#2563eb;">${a}²</span> + <span style="color:#059669;">${b}²</span> = ${a*a} + ${b*b} = <span style="color:#9333ea;">${c2}</span><br>` +
    `⇒ Υποτείνουσα γ = √${c2} = <span style="color:#9333ea;">${cStr}</span>`;

  const scale = 140 / Math.max(a, b, 6);
  const w = b * scale, h = a * scale;
  const x0 = 55, y0 = 185;
  const x1 = x0 + w, y1 = y0;
  const x2 = x0, y2 = y0 - h;

  const svg = document.getElementById("pySvg");
  svg.innerHTML = `
    <polygon points="${x0},${y0} ${x1},${y1} ${x2},${y2}" fill="#dbeafe" stroke="#1e3a8a" stroke-width="3"/>
    <rect x="${x0}" y="${y0-12}" width="12" height="12" fill="none" stroke="#1e3a8a" stroke-width="2"/>
    <text x="${x0-16}" y="${(y0+y2)/2 + 5}" font-size="14" font-weight="800" fill="#2563eb" text-anchor="middle">α=${a}</text>
    <text x="${(x0+x1)/2}" y="${y0+20}" font-size="14" font-weight="800" fill="#059669" text-anchor="middle">β=${b}</text>
    <text x="${(x1+x2)/2 + 24}" y="${(y1+y2)/2 - 6}" font-size="14" font-weight="900" fill="#9333ea" text-anchor="middle">γ=${cStr}</text>
  `;
}
drawPy();
</script>
</body>
</html>"""


def get_lab_html(lab_id: str) -> str:
    if lab_id == "equation_balance":
        return get_equation_balance_lab_html()
    if lab_id == "fractions_lab":
        return get_fractions_lab_html()
    if lab_id == "pythagoras_lab":
        return get_pythagoras_lab_html()
    return get_equation_balance_lab_html()
