// =========================================================================
// despacho.js — despacho econômico com três geradores (capítulo 13)
//
// <div class="sim-despacho" data-valores="350 300 200">   potências iniciais (MW)
//   O leitor divide a demanda de 850 MW ou pede a busca à colônia (ACO_R).
// =========================================================================
(function () {
  "use strict";
  const { el, botao, numeros, montaTodos } = window.SimBase;
  const A = window.ACO, G = A.TRES, PD = 850;
  const custo = (p, valvula) => G.reduce((s, g, i) => s + A.custoUnidade(g, p[i], valvula), 0);
  const soma = (p) => p.reduce((a, b) => a + b, 0);

  // A formiga escolhe P1 e P2; P3 fecha o balanço. O que passar dos limites de P3 é penalizado.
  const tres = ([a, b]) => [a, b, PD - a - b];
  function avalia(x) {
    const p = tres(x), g = G[2], fora = Math.max(0, g.min - p[2], p[2] - g.max);
    return custo(p, true) + 1500 * fora;
  }
  function busca(semente, reinicios = 40, iteracoes = 150) {
    let m = null;
    for (let r = 0; r < reinicios; r++) {
      const c = new A.ColoniaContinua(avalia, G.slice(0, 2).map((g) => [g.min, g.max]), { k: 30, m: 4, q: 0.1, csi: 0.85, semente: semente + 7919 * r });
      for (let t = 0; t < iteracoes; t++) c.atualiza(c.gera());
      if (!m || c.arq[0].f < m.f) m = c.arq[0];
    }
    return { p: tres(m.x), f: m.f };
  }

  function cria(div) {
    const v = numeros(div.dataset.valores || "350 300 200");
    let semente = 42;
    div.classList.add("sim-quadro");
    const f = el("div", "sim-form", null, div);
    const d = G.map((g, i) => A.controle(f, `P${i + 1} (${g.min} a ${g.max} MW)`, v[i], g.min, g.max, 0.01, () => pinta(), 2));
    const linha = el("div", "sim-form", null, div);
    const lv = el("label", "sim-rot", null, linha), cv = el("input", null, null, lv);
    cv.type = "checkbox"; cv.checked = true; cv.onchange = () => pinta();
    lv.append(" ponto de válvula");
    const poe = (p) => { p.forEach((x, i) => { d[i].valor = x; }); pinta(); };
    botao(linha, "Fechar a demanda com P3", () => { poe([d[0].valor, d[1].valor, PD - d[0].valor - d[1].valor]); });
    botao(linha, "Buscar com a colônia", () => {
      cv.checked = true;
      const r = busca(semente); semente += 1;
      poe(r.p);
      msg.textContent = `A colônia testou 24.000 soluções e a melhor custou ${A.num(r.f)} $/h, com P1 = ${A.num(r.p[0])}, P2 = ${A.num(r.p[1])} e P3 = ${A.num(r.p[2])} MW. ` +
        `Os controles mostram os valores arredondados a 0,01 MW.`;
    }, "sim-principal");
    const s = A.tela(el("div", "sim-area", null, div), 580, 225, "Curvas de custo dos três geradores com o ponto de operação");
    const extra = el("div", "sim-extra", null, div), msg = el("div", "sim-msg", null, div);
    msg.setAttribute("aria-live", "polite");
    function pinta() {
      const p = d.map((x) => x.valor), val = cv.checked, o = [];
      const est = A.moldura(s, [580, 225], [300, 610]), yb = est ? 590 : 205;
      G.forEach((g, i) => {
        const x0 = est ? 50 : 45 + i * 190, w = est ? 230 : 135, h = 130, y0 = est ? 30 + i * 192 : 30, pts = Array.from({ length: 161 }, (_, k) => g.min + (k / 160) * (g.max - g.min));
        const ys = pts.map((x) => A.custoUnidade(g, x, val)), lo = Math.min(...ys), hi = Math.max(...ys);
        const px = (x) => x0 + ((x - g.min) / (g.max - g.min)) * w, py = (y) => y0 + h - ((y - lo) / (hi - lo)) * h;
        o.push(`<text class="aco-tit" x="${x0}" y="${y0 - 14}">gerador ${i + 1}</text><path class="aco-eixo" d="M${x0} ${y0}V${y0 + h}H${x0 + w}"/>`);
        o.push(`<text class="aco-esc" x="${x0 - 4}" y="${y0 + 4}">${A.num(hi, 0)}</text><text class="aco-esc" x="${x0 - 4}" y="${y0 + h}">${A.num(lo, 0)}</text>`);
        o.push(`<text class="aco-peq" x="${x0}" y="${y0 + h + 13}">${g.min}</text><text class="aco-peq" x="${x0 + w}" y="${y0 + h + 13}">${g.max}</text>`);
        o.push(`<polyline class="aco-linha curva" points="${pts.map((x, k) => px(x).toFixed(1) + "," + py(ys[k]).toFixed(1)).join(" ")}"/>`);
        const c = A.custoUnidade(g, p[i], val);
        o.push(`<path class="aco-guia" d="M${px(p[i])} ${y0 + h}V${py(c)}"/><circle class="aco-sol melhor" cx="${px(p[i])}" cy="${py(c)}" r="5"/>`);
        o.push(`<text class="aco-peq forte" x="${x0 + w / 2}" y="${y0 + h + 30}">${A.num(p[i], 2)} MW → ${A.num(c, 1)} $/h</text>`);
      });
      const t = soma(p), dif = t - PD, ok = Math.abs(dif) < 0.005, larg = est ? 230 : 490, xb = est ? 50 : 45;
      o.push(`<rect class="aco-trilho" x="${xb}" y="${yb}" width="${larg}" height="10"/><rect class="aco-carga${ok ? " ok" : ""}" x="${xb}" y="${yb}" width="${(larg * Math.min(1, t / 1200)).toFixed(1)}" height="10"/>`);
      o.push(`<path class="aco-meta" d="M${xb + larg * PD / 1200} ${yb - 5}v20"/>`);
      s.innerHTML = o.join("");
      extra.innerHTML = `custo total = <b>${A.num(custo(p, val))}</b> $/h · geração = <b>${A.num(t, 2)}</b> de ${PD} MW`;
      msg.textContent = ok ? "A demanda está atendida e os limites foram respeitados: a solução é viável. Tente baixar o custo."
        : dif < 0 ? `Faltam ${A.num(-dif, 2)} MW para atender a demanda: a solução é inviável.` : `Sobram ${A.num(dif, 2)} MW: a solução não respeita o balanço de energia.`;
    }
    A.aoRedimensionar(s, pinta);
    pinta();
    return { d, pinta };
  }
  window.SimDespacho = { busca, custo };
  montaTodos("sim-despacho", cria);
})();
