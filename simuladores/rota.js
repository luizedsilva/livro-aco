// =========================================================================
// rota.js — vizinho mais próximo seguido de 2-opt (capítulo 2)
//
// <div class="sim-rota" data-tamanho="15" data-semente="7" data-controles="completo">
//   tamanho  6 = as seis cidades do livro; outro número = cidades sorteadas
// =========================================================================
(function () {
  "use strict";
  const { Reprodutor, el, botao, montaTodos } = window.SimBase;
  const A = window.ACO, T = 300, M = 18;

  const mapa = (c) => {
    const k = (T - 2 * M) / Math.max(10, ...c.flat());
    return c.map(([x, y]) => [M + x * k, T - M - y * k]);
  };
  const ehSeis = (c) => c === A.SEIS;

  function quadros(cid, inicio) {
    const d = A.distancias(cid), q = [];
    const nome = (i) => i + 1;
    q.push({ rota: [inicio], msg: `A rota começa na cidade ${nome(inicio)}. A cada passo, vai para a cidade mais próxima ainda não visitada.` });
    const nn = A.vizinhoMaisProximo(d, inicio, (t, i, j) =>
      q.push({ rota: t, nova: [i, j], msg: `De ${nome(i)}, a cidade não visitada mais próxima é ${nome(j)}, à distância ${A.num(d[i][j])}.` }));
    const L0 = A.comprimento(d, nn);
    q.push({ rota: nn, fechada: true, L: L0, msg: `Todas foram visitadas. A volta à cidade ${nome(inicio)} fecha a rota, com comprimento ${A.num(L0)}.` });
    let trocas = 0;
    const fim = A.doisOpt(d, nn, (antes, depois, [a, b, c, e], ganho) => {
      trocas++;
      q.push({ rota: antes, fechada: true, L: A.comprimento(d, antes), sai: [[a, b], [c, e]], entra: [[a, c], [b, e]],
        msg: `2-opt: trocar ${nome(a)}–${nome(b)} e ${nome(c)}–${nome(e)} (vermelho) por ${nome(a)}–${nome(c)} e ${nome(b)}–${nome(e)} (verde) encurta a rota em ${A.num(ganho)}.` });
      q.push({ rota: depois, fechada: true, L: A.comprimento(d, depois), msg: `O trecho entre as duas arestas foi invertido. Novo comprimento: ${A.num(A.comprimento(d, depois))}.` });
    });
    const L1 = A.comprimento(d, fim);
    q.push({ rota: fim, fechada: true, L: L1, msg: trocas
      ? `Nenhuma troca de duas arestas melhora a rota: é um ótimo local. De ${A.num(L0)} para ${A.num(L1)}, uma redução de ${A.num(100 * (1 - L1 / L0), 1)}%.`
      : `Nenhuma troca de duas arestas melhora a rota do vizinho mais próximo: ela já é um ótimo local.` });
    q.forEach((x) => { x.extra = x.L ? `comprimento = <b>${A.num(x.L)}</b>` : `cidades visitadas: <b>${x.rota.length}</b> de ${cid.length}`; });
    return q;
  }

  function cria(div) {
    let n = Number(div.dataset.tamanho || 15), sem = Number(div.dataset.semente || 7), ini = Number(div.dataset.inicial || 1) - 1;
    let cid;
    const gera = () => { cid = n === 6 ? A.SEIS : A.cidadesSorteadas(n, sem); };
    const roda = (tocar) => { gera(); rep.define(quadros(cid, Math.min(ini, cid.length - 1)), tocar); };
    const rep = new Reprodutor(div, {
      formulario(f) {
        const cn = A.campo(f, "cidades", n, { min: 5, max: 40, step: 1 });
        const ci = A.campo(f, "cidade inicial", ini + 1, { min: 1, max: 40, step: 1 });
        botao(f, "Montar rota", () => { n = Math.round(cn()); ini = Math.min(n, Math.round(ci())) - 1; roda(true); }, "sim-principal");
        botao(f, "Sortear cidades", () => { n = Math.round(cn()); if (n === 6) n = 7; ini = Math.min(n, Math.round(ci())) - 1; sem = 1 + Math.floor(Math.random() * 99999); roda(false); });
        el("span", "col-dica", "6 = exemplo do livro", f);
      },
    });
    const s = A.tela(rep.area, T, T, "Mapa das cidades com a rota em construção");
    rep.op.desenha = (q) => {
      const p = mapa(cid), o = [];
      const lin = ([a, b], c) => o.push(`<line class="${c}" x1="${p[a][0]}" y1="${p[a][1]}" x2="${p[b][0]}" y2="${p[b][1]}"/>`);
      const sai = new Set((q.sai || []).map((e) => e.slice().sort((a, b) => a - b).join()));
      const lados = q.rota.slice(1).map((b, i) => [q.rota[i], b]);
      if (q.fechada) lados.push([q.rota[q.rota.length - 1], q.rota[0]]);
      lados.forEach((e) => lin(e, sai.has(e.slice().sort((a, b) => a - b).join()) ? "aco-sai" : q.nova && e[0] === q.nova[0] && e[1] === q.nova[1] ? "aco-entra" : "aco-rota"));
      (q.entra || []).forEach((e) => lin(e, "aco-entra tracejada"));
      const ja = new Set(q.rota), r = cid.length > 25 ? 7 : 9;
      p.forEach(([x, y], i) => o.push(`<g class="aco-cid${i === q.rota[0] ? " inicio" : ja.has(i) ? " vista" : ""}"><circle cx="${x}" cy="${y}" r="${r}"/><text x="${x}" y="${y}">${i + 1}</text></g>`));
      s.innerHTML = o.join("");
    };
    roda(false);
    return rep;
  }
  window.SimRota = { quadros, mapa, ehSeis };
  montaTodos("sim-rota", cria);
})();
