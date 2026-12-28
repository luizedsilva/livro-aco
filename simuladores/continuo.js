// =========================================================================
// continuo.js — colônia de formigas no domínio contínuo, uma variável (cap. 7)
//
// <div class="sim-continuo" data-funcao="vales|parabola" data-k="10"
//      data-formigas="2" data-q="0.2" data-csi="0.85" data-iteracoes="30">
// =========================================================================
(function () {
  "use strict";
  const { Reprodutor, botao, montaTodos } = window.SimBase;
  const A = window.ACO;
  const F = {
    vales: { nome: "vários vales", f: (x) => 0.15 * (x - 6.5) ** 2 + 1.5 * (1 - Math.cos(2.4 * (x - 6.5))) },
    parabola: { nome: "um vale", f: (x) => 0.3 * (x - 6.5) ** 2 },
  };

  function densidade(c, x) {
    return c.arq.reduce((s, a, i) => {
      const sg = Math.max(0.02, c.sigma(i, 0));
      return s + c.p[i] * Math.exp(-((x - a.x[0]) ** 2) / (2 * sg * sg)) / (sg * Math.sqrt(2 * Math.PI));
    }, 0);
  }
  function quadros(nome, o) {
    const f = F[nome].f, c = new A.ColoniaContinua((x) => f(x[0]), [[0, 10]], o), q = [];
    const foto = () => ({ arq: c.arq.map((a) => ({ x: a.x[0], f: a.f })), dens: Array.from({ length: 201 }, (_, i) => densidade(c, i / 20)) });
    const extra = () => `melhor: x = <b>${A.num(c.arq[0].x[0], 3)}</b>, f(x) = <b>${A.num(c.arq[0].f, 3)}</b>`;
    q.push({ ...foto(), msg: `O arquivo começa com ${c.k} soluções sorteadas, ordenadas pelo valor de f. A curva de baixo é a densidade com que a próxima solução será sorteada.`, extra: extra() });
    for (let t = 1; t <= o.N; t++) {
      const antes = foto(), e = extra(), novas = c.gera();
      q.push({ ...antes, novas: novas.map((a) => ({ x: a.x[0], f: a.f })), extra: e,
        msg: `Iteração ${t}: ` + novas.map((a, i) => `a formiga ${i + 1} partiu da solução ${a.guia + 1} do arquivo e gerou x = ${A.num(a.x[0])}`).join("; ") + "." });
      const fora = c.atualiza(novas), entraram = novas.filter((a) => !fora.includes(a)).length;
      q.push({ ...foto(), extra: extra(), msg: `As ${c.k + c.m} soluções são ordenadas e as ${c.m} piores saem. ` + (entraram ? `Entraram no arquivo: ${entraram}.` : "Nenhuma das novas entrou no arquivo.") });
    }
    return q;
  }

  function cria(div) {
    const D = div.dataset;
    let nome = D.funcao || "vales";
    const o = { k: Number(D.k || 10), m: Number(D.formigas || 2), q: Number(D.q || 0.2), csi: Number(D.csi || 0.85), N: Number(D.iteracoes || 30), semente: Number(D.semente || 42) };
    const roda = (tocar) => rep.define(quadros(nome, o), tocar);
    const rep = new Reprodutor(div, {
      intervalo: 600,
      formulario(f) {
        const sf = A.seletor(f, "função", Object.entries(F).map(([k, v]) => [k, v.nome]), nome);
        const ck = A.campo(f, "arquivo k", o.k, { min: 3, max: 50, step: 1 });
        const cm = A.campo(f, "formigas", o.m, { min: 1, max: 6, step: 1 });
        const cq = A.campo(f, "q", o.q, { min: 0.01, max: 2, step: 0.01 });
        const cc = A.campo(f, "ξ", o.csi, { min: 0.05, max: 2, step: 0.05 });
        const le = () => { nome = sf.value; Object.assign(o, { k: Math.round(ck()), m: Math.round(cm()), q: cq(), csi: cc() }); };
        botao(f, "Simular", () => { le(); roda(true); }, "sim-principal");
        botao(f, "Outro sorteio", () => { le(); o.semente = 1 + Math.floor(Math.random() * 99999); roda(true); });
      },
    });
    const W = 560, X = 40, L = 500, px = (x) => X + (x / 10) * L;
    const s = A.tela(rep.area, W, 330, "Função a minimizar, soluções do arquivo e densidade de probabilidade");
    rep.op.desenha = (q) => {
      const f = F[nome].f, out = [], pts = Array.from({ length: 201 }, (_, i) => f(i / 20)), mx = Math.max(...pts);
      const py = (v) => 195 - (v / mx) * 165, my = Math.max(...q.dens, 0.3), pd = (v) => 300 - (v / my) * 65;
      out.push(`<text class="aco-tit" x="${X}" y="14">f(x)</text><text class="aco-tit" x="${X}" y="224">densidade</text>`);
      out.push(`<path class="aco-eixo" d="M${X} 200H${X + L}M${X} 300H${X + L}"/>`);
      for (let i = 0; i <= 10; i += 2) out.push(`<text class="aco-peq" x="${px(i)}" y="314">${i}</text>`);
      out.push(`<polyline class="aco-linha curva" points="${pts.map((v, i) => px(i / 20) + "," + py(v).toFixed(1)).join(" ")}"/>`);
      out.push(`<polygon class="aco-dens" points="${X},300 ${q.dens.map((v, i) => px(i / 20) + "," + pd(v).toFixed(1)).join(" ")} ${X + L},300"/>`);
      q.arq.slice().reverse().forEach((a, i) => out.push(`<circle class="aco-sol${i === q.arq.length - 1 ? " melhor" : ""}" cx="${px(a.x).toFixed(1)}" cy="${py(a.f).toFixed(1)}" r="5"/>`));
      (q.novas || []).forEach((a) => out.push(`<path class="aco-guia" d="M${px(a.x).toFixed(1)} 300V${py(a.f).toFixed(1)}"/><circle class="aco-sol nova" cx="${px(a.x).toFixed(1)}" cy="${py(a.f).toFixed(1)}" r="5.5"/>`));
      s.innerHTML = out.join("");
    };
    roda(false);
    return rep;
  }
  window.SimContinuo = { quadros, F };
  montaTodos("sim-continuo", cria);
})();
