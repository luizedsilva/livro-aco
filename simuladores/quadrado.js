// =========================================================================
// quadrado.js — quadrado unitário da lógica paraconsistente anotada (cap. 10)
//
// <div class="sim-quadrado" data-valores="0.9 0.4 0.5">   mu, lambda, epsilon
//   O leitor arrasta o ponto ou usa os controles; as regiões são pintadas com a
//   própria função diagnostico.
// =========================================================================
(function () {
  "use strict";
  const { el, svg, numeros, montaTodos } = window.SimBase;
  const A = window.ACO, X = 45, Y = 15, L = 300, N = 150;
  const NOME = {
    V: ["V", "verdade"], F: ["F", "falso"], T: ["⊤", "inconsistente"], B: ["⊥", "paracompleto"], "?": ["?", "indeterminado"],
    "V-qV": ["V → qV", "verdade tendendo a quase-verdade"], "T-qV": ["⊤ → qV", "inconsistente tendendo a quase-verdade"],
    "F-qF": ["F → qF", "falso tendendo a quase-falso"], "T-qF": ["⊤ → qF", "inconsistente tendendo a quase-falso"],
    "F-qnV": ["F → q¬V", "falso tendendo a quase-não-verdade"], "B-qnV": ["⊥ → q¬V", "paracompleto tendendo a quase-não-verdade"],
    "V-qnF": ["V → q¬F", "verdade tendendo a quase-não-falso"], "B-qnF": ["⊥ → q¬F", "paracompleto tendendo a quase-não-falso"],
  };

  function cria(div) {
    const v = numeros(div.dataset.valores || "0.9 0.4 0.5");
    div.classList.add("sim-quadro");
    const cx = el("div", "aco-quad", null, div);
    const s = A.tela(cx, 370, 350, "Quadrado unitário com as regiões dos estados lógicos");
    s.classList.add("arrasta");
    const lado = el("div", "aco-lado", null, cx);
    const mu = A.controle(lado, "crença μ", v[0], 0, 1, 0.01, () => pinta());
    const la = A.controle(lado, "descrença λ", v[1], 0, 1, 0.01, () => pinta());
    const ep = A.controle(lado, "especialidade ε", v[2] ?? 0.5, 0, 1, 0.01, () => pinta());
    const res = el("div", "aco-res", null, lado);
    res.setAttribute("aria-live", "polite");
    const gReg = svg("g", { "shape-rendering": "crispEdges" }, s), gFixo = svg("g", {}, s), gPt = svg("g", {}, s);
    const px = (m) => X + m * L, py = (l) => Y + (1 - l) * L;
    gFixo.innerHTML = `<rect class="aco-borda" x="${X}" y="${Y}" width="${L}" height="${L}"/>` +
      `<path class="aco-diag" d="M${X} ${Y}L${X + L} ${Y + L}M${X} ${Y + L}L${X + L} ${Y}"/>` +
      [0, 0.5, 1].map((t) => `<text class="aco-peq" x="${px(t)}" y="${Y + L + 13}">${A.num(t, 1)}</text><text class="aco-esc" x="${X - 6}" y="${py(t)}">${A.num(t, 1)}</text>`).join("") +
      `<text class="aco-peq" x="${X + L / 2}" y="${Y + L + 28}">crença μ</text>` +
      `<text class="aco-peq" transform="translate(12 ${Y + L / 2}) rotate(-90)">descrença λ</text>` +
      [["V", 0.95, 0.04], ["F", 0.05, 0.96], ["⊤", 0.95, 0.96], ["⊥", 0.05, 0.04]].map(([t, a, b]) => `<text class="aco-canto" x="${px(a)}" y="${py(b)}">${t}</text>`).join("");
    let ultimo = null;
    function regioes(e) {
      if (e === ultimo) return;
      ultimo = e;
      const o = [], c = L / N;
      for (let i = 0; i < N; i++) {
        let ini = 0, est = null;
        for (let j = 0; j <= N; j++) {
          const d = j < N ? A.diagnostico((j + 0.5) / N, (i + 0.5) / N, e) : null;
          if (d !== est) {
            if (est) o.push(`<rect class="q${est === "?" ? "I" : est}" x="${X + ini * c}" y="${Y + L - (i + 1) * c}" width="${(j - ini) * c}" height="${c}"/>`);
            est = d; ini = j;
          }
        }
      }
      gReg.innerHTML = o.join("");
    }
    function pinta() {
      const m = mu.valor, l = la.valor, e = ep.valor, d = A.diagnostico(m, l, e);
      regioes(e);
      gPt.innerHTML = `<path class="aco-guia" d="M${px(m)} ${Y + L}V${py(l)}H${X}"/><circle class="aco-alvo" cx="${px(m)}" cy="${py(l)}" r="7"/>`;
      res.innerHTML = `<div>grau de certeza: GC = μ − λ = <b>${A.num(m - l)}</b></div><div>grau de incerteza: GI = μ + λ − 1 = <b>${A.num(m + l - 1)}</b></div>` +
        `<div>limites: |GC| ≥ ${A.num(e)} e |GI| ≥ ${A.num(1 - e)}</div>` +
        `<div class="aco-estado q${d === "?" ? "I" : d}"><b>${NOME[d][0]}</b> ${NOME[d][1]}</div>`;
    }
    const leva = (e) => {
      const c = s.createSVGPoint(); c.x = e.clientX; c.y = e.clientY;
      const p = c.matrixTransform(s.getScreenCTM().inverse()), lim = (x) => Math.round(100 * Math.min(1, Math.max(0, x))) / 100;
      mu.valor = lim((p.x - X) / L); la.valor = lim(1 - (p.y - Y) / L);
      pinta();
    };
    s.addEventListener("pointerdown", (e) => { s.setPointerCapture(e.pointerId); leva(e); });
    s.addEventListener("pointermove", (e) => { if (s.hasPointerCapture(e.pointerId)) leva(e); });
    pinta();
    return { mu, la, ep, pinta };
  }
  montaTodos("sim-quadrado", cria);
})();
