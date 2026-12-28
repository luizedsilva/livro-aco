// =========================================================================
// ponte.js — experimento da ponte dupla (capítulo 3)
//
// <div class="sim-ponte" data-valores="8 16" data-rho="0" data-controles="completo">
//   valores  comprimentos dos dois ramos (tempo de travessia); formigas, semente
// =========================================================================
(function () {
  "use strict";
  const { Reprodutor, botao, numeros, montaTodos } = window.SimBase;
  const A = window.ACO, TEMPOS = 400, JAN = 40;

  function simula(o) {
    const p = new A.Ponte(o), q = [], serie = [];
    for (let t = 0; t <= TEMPOS; t++) {
      if (t) p.passo();
      const ult = p.escolhas.slice(-JAN);
      const frac = ult.length ? 100 * ult.filter((r) => r === 0).length / ult.length : 50;
      serie.push(frac);
      const soma = [0, 1].map((r) => p.A[0][r] + p.A[1][r]);
      const nome = o.curto === o.longo ? "de cima" : "curto";
      let msg;
      if (t === 0) msg = "Ainda não há feromônio: os dois ramos têm a mesma probabilidade.";
      else if (p.saidas < p.formigas) msg = `As formigas saem do ninho, uma por vez. Quem atravessa logo já reforça o ramo que usou.`;
      else msg = frac >= 90 || frac <= 10
        ? `A colônia convergiu: ${A.num(frac, 0)}% das últimas ${ult.length} escolhas foram pelo ramo ${nome}.`
        : `Das últimas ${ult.length} escolhas, ${A.num(frac, 0)}% foram pelo ramo ${nome}.`;
      q.push({ t, serie, ativas: p.ativas.map((f) => ({ ...f })), soma, msg,
        extra: `tempo ${t} · P(ramo ${nome}) no ninho = <b>${A.num(100 * p.prob(0), 0)}%</b> · feromônio: ${A.num(soma[0], 0)} e ${A.num(soma[1], 0)}` });
    }
    return q;
  }

  function cria(div) {
    const v = numeros(div.dataset.valores || "8 16");
    let o = { curto: v[0], longo: v[1], rho: Number(div.dataset.rho || 0), formigas: Number(div.dataset.formigas || 60), semente: Number(div.dataset.semente || 42) };
    const roda = (tocar) => rep.define(simula(o), tocar);
    const rep = new Reprodutor(div, {
      intervalo: 90,
      formulario(f) {
        const a = A.campo(f, "ramo de cima", o.curto, { min: 4, max: 30, step: 1 });
        const b = A.campo(f, "ramo de baixo", o.longo, { min: 4, max: 30, step: 1 });
        const m = A.campo(f, "formigas", o.formigas, { min: 5, max: 150, step: 5 });
        const r = A.campo(f, "evaporação ρ", o.rho, { min: 0, max: 0.2, step: 0.01 });
        const le = () => { const x = Math.round(a()), y = Math.round(b()); o = { ...o, curto: x, longo: Math.max(x, y), formigas: Math.round(m()), rho: r() }; };
        botao(f, "Simular", () => { le(); roda(true); }, "sim-principal");
        botao(f, "Outro sorteio", () => { le(); o.semente = 1 + Math.floor(Math.random() * 99999); roda(true); });
      },
    });
    const W = 580, H = 230, x0 = 55, x1 = 275, ym = 112;
    const s = A.tela(rep.area, W, H, "Ponte dupla entre o ninho e o alimento, com gráfico das escolhas");
    rep.op.desenha = (q) => {
      const est = A.moldura(s, [W, H], [330, 420]);
      const maxc = Math.max(o.curto, o.longo), alt = [-70 * o.curto / maxc, 70 * o.longo / maxc].map((a) => a * 1.25);
      const meio = (x0 + x1) / 2, total = q.soma[0] + q.soma[1] || 1, out = [];
      const ponto = (r, u) => [(1 - u) ** 2 * x0 + 2 * u * (1 - u) * meio + u * u * x1, (1 - u) ** 2 * ym + 2 * u * (1 - u) * (ym + 2 * alt[r]) + u * u * ym];
      [0, 1].forEach((r) => {
        const d = `M${x0} ${ym}Q${meio} ${ym + 2 * alt[r]} ${x1} ${ym}`;
        out.push(`<path class="aco-caminho" d="${d}"/>`);
        const g = q.soma[r] / total;
        if (q.soma[r]) out.push(`<path class="aco-fero" d="${d}" style="stroke-width:${(2 + 12 * g).toFixed(1)};opacity:${(0.2 + 0.7 * g).toFixed(2)}"/>`);
        out.push(`<text class="aco-peq" x="${meio}" y="${ym + alt[r] + (r ? 19 : -17)}">${r ? "ramo de baixo" : "ramo de cima"}: ${r ? o.longo : o.curto}</text>`);
      });
      q.ativas.forEach((f) => {
        let u = f.pos / (f.ramo ? o.longo : o.curto);
        if (f.ponta === 1) u = 1 - u;
        const [x, y] = ponto(f.ramo, u);
        out.push(`<circle class="aco-formiga${f.ponta ? " volta" : ""}" cx="${x.toFixed(1)}" cy="${(y + (f.ponta ? 3 : -3)).toFixed(1)}" r="3"/>`);
      });
      out.push(`<g class="aco-lugar"><circle cx="${x0}" cy="${ym}" r="15"/><text x="${x0}" y="${ym + 26}">ninho</text></g>`);
      out.push(`<g class="aco-lugar comida"><circle cx="${x1}" cy="${ym}" r="15"/><text x="${x1}" y="${ym + 26}">alimento</text></g>`);
      A.grafico(out, { x: est ? 45 : 355, y: est ? 260 : 40, w: est ? 265 : 205, h: 130, total: TEMPOS + 1, lo: 0, hi: 100, casas: 0, eixo: "tempo",
        titulo: "escolhas pelo ramo de cima (%)", series: [{ v: [50, 50], cls: "ref", semPonto: true }, { v: q.serie.slice(0, q.t + 1), cls: "s1" }] });
      s.innerHTML = out.join("");
    };
    A.aoRedimensionar(s, () => rep.mostra(rep.i, false));
    roda(false);
    return rep;
  }
  window.SimPonte = { simula };
  montaTodos("sim-ponte", cria);
})();
