// =========================================================================
// cubo.js — cubo unitário da lógica paraconsistente anotada de três variáveis
// (cap. 10). Versão em JavaScript do ProjetoCubo3D, de Luiz Eduardo da Silva
// (Java, 2007; https://github.com/luizedsilva/ProjetoCubo3D).
//
// <div class="sim-cubo" data-valores="0.9 0.4 0.25" data-delta="2">   mu, lambda, epsilon
//   O leitor gira o cubo com o mouse, o dedo ou as setas do teclado, muda os
//   três graus e anima a especialidade: epsilon = 1 - x^delta, x de 0 a 1.
//   Eixos: lambda para a direita, epsilon para cima, mu para a frente.
// =========================================================================
(function () {
  "use strict";
  const { el, svg, botao, numeros, montaTodos } = window.SimBase;
  const A = window.ACO, LARG = 380, ALT = 376, ESC = 190, CY = 207;
  const NOME = {
    V: "verdade", F: "falso", T: "inconsistente", B: "paracompleto", "?": "indeterminado",
    "V-qV": "verdade tendendo a quase-verdade", "T-qV": "inconsistente tendendo a quase-verdade",
    "F-qF": "falso tendendo a quase-falso", "T-qF": "inconsistente tendendo a quase-falso",
    "F-qnV": "falso tendendo a quase-não-verdade", "B-qnV": "paracompleto tendendo a quase-não-verdade",
    "V-qnF": "verdade tendendo a quase-não-falso", "B-qnF": "paracompleto tendendo a quase-não-falso",
  };
  const sigla = (d) => d.replace("-", " → ").replace("T", "⊤").replace("B", "⊥").replace("qn", "q¬");

  // Regiões do plano de altura e, como polígonos de pontos [mu, lambda]
  function regioes(e) {
    const c = [0.5, 0.5];
    const qV = [1, 1 - e], qF = [1 - e, 1], qnV = [0, e], qnF = [e, 0];
    const mV = [(1 + e) / 2, (1 - e) / 2], mF = [(1 - e) / 2, (1 + e) / 2];
    const mT = [1 - e / 2, 1 - e / 2], mB = [e / 2, e / 2];
    return {
      V: [[1, 0], qV, qnF], F: [[0, 1], qF, qnV], T: [[1, 1], qV, qF], B: [[0, 0], qnF, qnV],
      "V-qV": [c, mV, qV], "T-qV": [c, mT, qV], "F-qF": [c, mF, qF], "T-qF": [c, mT, qF],
      "F-qnV": [c, mF, qnV], "B-qnV": [c, mB, qnV], "V-qnF": [c, mV, qnF], "B-qnF": [c, mB, qnF],
    };
  }
  // Os quatro estados extremos, para todos os valores de epsilon, são
  // tetraedros: vértices [mu, lambda, epsilon]
  const SOLIDO = {
    V: [[0, 0, 0], [1, 1, 0], [1, 0, 0], [1, 0, 1]], F: [[0, 0, 0], [1, 1, 0], [0, 1, 0], [0, 1, 1]],
    T: [[1, 0, 1], [0, 1, 1], [1, 1, 1], [1, 1, 0]], B: [[1, 0, 1], [0, 1, 1], [0, 0, 1], [0, 0, 0]],
  };
  const FACES = [[0, 1, 2], [0, 1, 3], [0, 2, 3], [1, 2, 3]];

  function cria(div) {
    const v = numeros(div.dataset.valores || "0.8 0.5 0.3"), RAD = Math.PI / 180;
    const vista = { a: 30, p: 27 };             // giro em torno de epsilon e inclinação, em graus
    div.classList.add("sim-quadro");
    const cx = el("div", "aco-quad", null, div);
    const s = A.tela(cx, LARG, ALT, "Cubo unitário com o plano da especialidade e as regiões dos estados lógicos");
    s.classList.add("arrasta");
    s.setAttribute("tabindex", "0");
    const lado = el("div", "aco-lado", null, cx);
    const ajusta = (rot, x) => A.controle(lado, rot, x, 0, 1, 0.01, () => pinta());
    const mu = ajusta("crença μ", v[0]), la = ajusta("descrença λ", v[1]), ep = ajusta("especialidade ε", v[2] ?? 0.5);
    const de = A.controle(lado, "expoente δ", Number(div.dataset.delta || 2), 0.2, 5, 0.1, () => { ajustaX(); }, 1);
    const marca = {};
    const f = el("div", "sim-form", null, lado);
    for (const [k, texto, ligado] of [["cor", "regiões", true], ["guia", "eixos do ponto", true], ["rot", "rótulos", true]]) {
      const l = el("label", "cubo-marca", null, f), c = el("input", null, null, l);
      c.type = "checkbox"; c.checked = ligado; c.onchange = () => pinta();
      l.append(" " + texto);
      marca[k] = c;
    }
    const ls = el("label", "cubo-marca", "sólido ", lado), sol = el("select", null, null, ls);
    for (const [val, t] of [["", "nenhum"], ["V", "V"], ["F", "F"], ["T", "⊤"], ["B", "⊥"], ["VFTB", "os quatro"]]) el("option", null, t, sol).value = val;
    sol.onchange = () => pinta();
    const res = el("div", "aco-res", null, lado);
    const b = el("div", "sim-form", null, div);
    const bE = botao(b, "Variar ε", () => liga("e"), "sim-principal");
    const bG = botao(b, "Girar", () => liga("g"));
    botao(b, "Posição inicial", () => { vista.a = 30; vista.p = 27; pinta(); });
    botao(b, "Projeção em μ × λ", () => { vista.a = -90; vista.p = 90; pinta(); });

    // projeção ortogonal: devolve x, y na tela e z, a proximidade do leitor
    function proj([m, l, e]) {
      const X = l - 0.5, Y = e - 0.5, Z = m - 0.5, a = vista.a * RAD, p = vista.p * RAD;
      const x = X * Math.cos(a) - Z * Math.sin(a), d = X * Math.sin(a) + Z * Math.cos(a);
      return [LARG / 2 + ESC * x, CY - ESC * (Y * Math.cos(p) - d * Math.sin(p)), Y * Math.sin(p) + d * Math.cos(p)];
    }
    const cam = (pts, fecha) => "M" + pts.map((q) => proj(q).slice(0, 2).map((n) => n.toFixed(1)).join(" ")).join("L") + (fecha ? "Z" : "");
    const linha = (classe, ...pts) => `<path class="${classe}" d="${cam(pts)}"/>`;
    const texto = (classe, q, t, dx = 0, dy = 0) => { const [x, y] = proj(q); return `<text class="${classe}" x="${(x + dx).toFixed(1)}" y="${(y + dy).toFixed(1)}">${t}</text>`; };

    function pinta() {
      const m = mu.valor, l = la.valor, e = ep.valor, d = A.diagnostico(m, l, e), o = [];
      for (let k = 1; k < 20; k++) {            // base rachurada
        const t = k / 10, i = Math.max(0, t - 1), j = Math.min(1, t);
        o.push(linha("cubo-rach", [i, j, 0], [j, i, 0]));
      }
      for (const z of [0, 1]) o.push(`<path class="cubo-aresta" d="${cam([[0, 0, z], [1, 0, z], [1, 1, z], [0, 1, z]], true)}"/>`);
      for (const [i, j] of [[0, 0], [1, 0], [1, 1], [0, 1]]) o.push(linha("cubo-aresta", [i, j, 0], [i, j, 1]));
      o.push(linha("cubo-eixo", [0, 0, 0], [1.18, 0, 0]), linha("cubo-eixo", [0, 0, 0], [0, 1.18, 0]), linha("cubo-eixo", [0, 0, 0], [0, 0, 1.18]));

      const faces = [];
      for (const k of sol.value) for (const g of FACES) {
        const pts = g.map((i) => SOLIDO[k][i]);
        faces.push({ z: pts.reduce((a, q) => a + proj(q)[2], 0), h: `<path class="q${k} cubo-face" d="${cam(pts, true)}"/>` });
      }
      faces.sort((a, c) => a.z - c.z).forEach((q) => o.push(q.h));

      const reg = regioes(e), pt = (q) => [q[0], q[1], e];
      for (const k in reg) o.push(`<path class="${marca.cor.checked ? "q" + k : "cubo-vazio"} cubo-plano${k === d ? " atual" : ""}" d="${cam(reg[k].map(pt), true)}"/>`);
      const P = [m, l, e];
      if (marca.guia.checked) {
        o.push(`<path class="cubo-guia" d="${cam([[0, 0, e], [m, 0, e], P, [0, l, e]], true)}"/>`,
          `<path class="cubo-guia" d="${cam([[m, 0, e], [m, 0, 0], [m, l, 0], [0, l, 0], [0, l, e]])}"/>`, linha("cubo-guia", P, [m, l, 0]));
      }
      if (marca.rot.checked) {
        const centro = (q) => pt([0, 1].map((i) => q.reduce((a, x) => a + x[i], 0) / q.length));
        for (const [k, t] of [["V", "V"], ["F", "F"], ["T", "⊤"], ["B", "⊥"]]) {
          if ((k === "V" || k === "F") ? e < 0.97 : e > 0.03) o.push(texto("aco-canto cubo-rot", centro(reg[k]), t));
        }
        for (const [q, t] of [[[1, 1 - e], "qV"], [[1 - e, 1], "qF"], [[0, e], "q¬V"], [[e, 0], "q¬F"]]) {
          const [x, y] = proj(pt(q)), [cX, cY] = proj(pt([0.5, 0.5])), n = Math.hypot(x - cX, y - cY) || 1;
          o.push(texto("cubo-rot forte", pt(q), t, 13 * (x - cX) / n, 11 * (y - cY) / n));
        }
      }
      o.push(texto("cubo-rot cubo-letra", [1.27, 0, 0], "μ"), texto("cubo-rot cubo-letra", [0, 1.27, 0], "λ"));
      if (vista.p < 80) o.push(texto("cubo-rot cubo-letra", [0, 0, 1.25], "ε"));
      const [x, y] = proj(P);
      o.push(`<circle class="aco-alvo" cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="6"/>`);
      s.innerHTML = o.join("");
      res.innerHTML = `<div>GC = μ − λ = <b>${A.num(m - l)}</b> · GI = μ + λ − 1 = <b>${A.num(m + l - 1)}</b></div>` +
        `<div>limites: |GC| ≥ ${A.num(e)} e |GI| ≥ ${A.num(1 - e)}</div>` +
        `<div class="aco-estado q${d === "?" ? "I" : d}"><b>${sigla(d)}</b> ${NOME[d]}</div>`;
    }

    // animação: "e" varia a especialidade, "g" gira o cubo
    const ativo = { e: false, g: false };
    let x = 0, sentido = 1, antes = 0, quadro = 0;
    function ajustaX() { x = Math.pow(Math.max(0, 1 - ep.valor), 1 / de.valor); }
    function liga(k) {
      ativo[k] = !ativo[k];
      if (k === "e") ajustaX();
      bE.textContent = ativo.e ? "Parar ε" : "Variar ε";
      bG.textContent = ativo.g ? "Parar giro" : "Girar";
      if (!quadro && (ativo.e || ativo.g)) { antes = 0; quadro = requestAnimationFrame(passo); }
    }
    function passo(t) {
      quadro = 0;
      if (!ativo.e && !ativo.g) return;
      const dt = antes ? Math.min(0.1, (t - antes) / 1000) : 0;
      antes = t;
      if (ativo.g) vista.a = (vista.a + 40 * dt) % 360;
      if (ativo.e) {
        x += sentido * dt / 5;
        if (x >= 1) { x = 1; sentido = -1; } else if (x <= 0) { x = 0; sentido = 1; }
        ep.valor = Math.round(100 * (1 - Math.pow(x, de.valor))) / 100;
      }
      pinta();
      quadro = requestAnimationFrame(passo);
    }

    const gira = (da, dp) => { vista.a = (vista.a + da) % 360; vista.p = Math.max(-90, Math.min(90, vista.p + dp)); pinta(); };
    let ult = null;
    s.addEventListener("pointerdown", (e) => { s.setPointerCapture(e.pointerId); ult = [e.clientX, e.clientY]; });
    s.addEventListener("pointermove", (e) => {
      if (!ult || !s.hasPointerCapture(e.pointerId)) return;
      gira((e.clientX - ult[0]) * 0.5, (e.clientY - ult[1]) * 0.5);
      ult = [e.clientX, e.clientY];
    });
    for (const n of ["pointerup", "pointercancel"]) s.addEventListener(n, () => { ult = null; });
    s.addEventListener("keydown", (e) => {
      const g = { ArrowLeft: [-5, 0], ArrowRight: [5, 0], ArrowUp: [0, -5], ArrowDown: [0, 5] }[e.key];
      if (g) { e.preventDefault(); gira(...g); }
    });
    pinta();
    return { mu, la, ep, de, vista, sol, marca, liga, pinta, proj, regioes };
  }
  montaTodos("sim-cubo", cria);
})();
