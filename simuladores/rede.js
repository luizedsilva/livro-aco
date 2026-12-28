// =========================================================================
// rede.js — restabelecimento de uma rede de distribuição (capítulo 12)
//
// <div class="sim-rede" data-valores="1 2">   a linha em falha (barras das pontas)
//   A mesma rede de 12 barras dos programas em C. O leitor abre e fecha chaves
//   ou pede a solução à colônia.
// =========================================================================
(function () {
  "use strict";
  const { el, botao, numeros, montaTodos } = window.SimBase;
  const A = window.ACO;
  // linha: [barra, barra, tipo]; tipo 0 = sem chave, 1 = NF, 2 = NA
  const L = [[1, 2, 0], [2, 3, 1], [3, 4, 1], [4, 5, 1], [1, 6, 0], [6, 7, 1], [7, 8, 1], [8, 9, 1], [1, 10, 0], [10, 11, 1], [11, 12, 1],
    [5, 9, 2], [3, 7, 2], [9, 12, 2], [8, 11, 2]];
  const CARGA = [0, 0, 3, 1, 1, 1, 1, 2, 2, 2, 1, 4, 1], CAP = 10, NB = 12, TOTAL = CARGA.reduce((a, b) => a + b, 0);
  const acha = (a, b) => L.findIndex((l) => (l[0] === a && l[1] === b) || (l[0] === b && l[1] === a));
  const nome = (i) => `${L[i][0]}–${L[i][1]}`;
  const normal = (falha) => L.map((l, i) => l[2] !== 2 && i !== falha);

  // busca em largura a partir da fonte; depois, soma as cargas das folhas para a fonte
  function estado(ligada) {
    const pai = Array(NB + 1).fill(0), por = Array(NB + 1).fill(-1), ordem = [1], fluxo = CARGA.slice();
    let ciclo = false, excesso = 0, pior = 0;
    pai[1] = 1;
    for (let i = 0; i < ordem.length; i++) {
      const v = ordem[i];
      L.forEach((l, k) => {
        if (!ligada[k] || k === por[v] || (l[0] !== v && l[1] !== v)) return;
        const w = l[0] + l[1] - v;
        if (pai[w]) { ciclo = true; return; }
        pai[w] = v; por[w] = k; ordem.push(w);
      });
    }
    for (let i = ordem.length - 1; i > 0; i--) {
      const v = ordem[i];
      fluxo[pai[v]] += fluxo[v];
      if (fluxo[v] > CAP) { excesso += fluxo[v] - CAP; if (!pior || fluxo[v] >= fluxo[pior]) pior = v; }
    }
    const atendida = ordem.reduce((s, v) => s + CARGA[v], 0);
    return { pai, por, fluxo, ciclo, excesso, pior, atendida, barras: ordem.length };
  }

  function candidatas(ligada, usada, e, fechar) {
    return L.map((_, k) => k).filter((k) => {
      const [a, b, tipo] = L[k];
      if (usada[k]) return false;
      if (fechar) return tipo === 2 && !e.pai[a] !== !e.pai[b];
      if (tipo !== 1 || !ligada[k] || (!e.pai[a] && !e.pai[b])) return false;
      let v = e.pai[b] === a ? b : a;
      while (v !== e.pior && v !== 1) v = e.pai[v];
      return v === e.pior;
    });
  }

  function escolhe(c, tau, limite, sorteia) {
    const w = c.map((k) => tau[k] * tau[k]), o = w.slice().sort((a, b) => b - a), x = o[0], z = o[1], y = o[o.length - 1];
    if (c.length > 1 && x > y && (z - y) / (x - y) <= limite) return c[w.indexOf(x)];
    let r = sorteia() * w.reduce((a, b) => a + b, 0), i = 0;
    for (; i < c.length - 1; i++) { r -= w[i]; if (r < 0) break; }
    return c[i];
  }

  function colonia(falha, semente, iteracoes = 20, formigas = 10, delta = 4, rho = 0.1, maxop = 7) {
    let u = semente >>> 0;
    const sorteia = () => { u = (Math.imul(u, 1103515245) + 12345) % 2147483648; if (u < 0) u += 2147483648; return u / 2147483648; };
    const tau = L.map(() => 1);
    let m = { custo: Infinity, seq: [] };
    for (let t = 1; t <= iteracoes; t++) {
      for (let f = 0; f < formigas; f++) {
        const ligada = normal(falha), usada = L.map(() => false), seq = [];
        const opera = (k) => { ligada[k] = !ligada[k]; usada[k] = true; seq.push(k); };
        let custo = 1000, e = estado(ligada);
        for (;;) {
          let c = candidatas(ligada, usada, e, true);
          if (!c.length) break;
          opera(escolhe(c, tau, -1, sorteia)); e = estado(ligada);
          if (!e.excesso) { custo = seq.length; break; }
          custo = 100 + e.excesso;
          if (seq.length + 2 > maxop) break;
          c = candidatas(ligada, usada, e, false);
          if (!c.length) break;
          opera(escolhe(c, tau, Math.pow(t / iteracoes, delta), sorteia)); e = estado(ligada); custo = 1000;
        }
        if (custo < m.custo) m = { custo, seq };
      }
      tau.forEach((v, k) => { tau[k] = Math.max(0.01, (1 - rho) * v + (m.seq.includes(k) ? rho : 0)); });
    }
    return m;
  }

  function cria(div) {
    let falha = acha(...numeros(div.dataset.valores || "1 2")), ligada = normal(falha), ops = [], semente = 1, relogio = null;
    div.classList.add("sim-quadro");
    const f = el("div", "sim-form", null, div), lb = el("label", "sim-rot", "falha na linha ", f), sel = el("select", null, null, lb);
    L.forEach((l, k) => { if (l[2] !== 2) { const o = el("option", null, nome(k), sel); o.value = k; } });
    sel.value = falha;
    const para = () => { clearTimeout(relogio); relogio = null; };
    const recomeca = () => { para(); ligada = normal(falha); ops = []; pinta(); };
    sel.onchange = () => { falha = Number(sel.value); recomeca(); };
    botao(f, "Recomeçar", recomeca);
    botao(f, "Desfazer", () => { para(); if (ops.length) { const k = ops.pop(); ligada[k] = !ligada[k]; pinta(); } });
    botao(f, "Resolver com a colônia", () => {
      recomeca();
      const r = colonia(falha, 7919 * semente++), fila = r.seq.slice();
      const passo = () => { if (!fila.length) { relogio = null; return; } opera(fila.shift()); relogio = setTimeout(passo, 1100); };
      passo();
    }, "sim-principal");
    const s = A.tela(el("div", "sim-area", null, div), 580, 290, "Rede de distribuição com doze barras; clique numa chave para abri-la ou fechá-la");
    const extra = el("div", "sim-extra", null, div), msg = el("div", "sim-msg", null, div);
    msg.setAttribute("aria-live", "polite");
    function opera(k) { ligada[k] = !ligada[k]; if (ops[ops.length - 1] === k) ops.pop(); else ops.push(k); pinta(); }

    function pinta() {
      const est = A.moldura(s, [580, 290], [320, 400]), e = estado(ligada), o = [];
      const X = est ? [38, 108, 168, 228, 288] : [45, 165, 285, 405, 525], Y = est ? [60, 200, 340] : [50, 145, 240];
      const P = [null, [X[0], Y[1]], ...[0, 1, 2].flatMap((i) => X.slice(1, i === 2 ? 4 : 5).map((x) => [x, Y[i]]))];
      L.forEach(([a, b, tipo], k) => {
        const [xa, ya] = P[a], [xb, yb] = P[b], viva = e.pai[a] && e.pai[b] && ligada[k];
        const baixo = e.por[b] === k ? b : a, fl = e.por[baixo] === k ? e.fluxo[baixo] : 0, sob = viva && fl > CAP;
        const cl = k === falha ? "falha" : !ligada[k] ? "aberta" : !viva ? "morta" : sob ? "sobre" : "viva";
        const mx = (xa + xb) / 2, my = (ya + yb) / 2;
        o.push(`<path class="rede-linha ${cl}" d="M${xa} ${ya}L${xb} ${yb}"/>`);
        if (k === falha) o.push(`<path class="rede-corte" d="M${mx - 8} ${my - 8}l16 16m0-16l-16 16"/>`);
        else if (tipo) o.push(`<g class="rede-chave ${ligada[k] ? "fechada" : "aberta"}${ops.includes(k) ? " mudou" : ""}" data-k="${k}" tabindex="0" role="button" aria-label="chave ${nome(k)}, ${ligada[k] ? "fechada" : "aberta"}">` +
          `<circle class="rede-alvo" cx="${mx}" cy="${my}" r="16"/><rect x="${mx - 7}" y="${my - 7}" width="14" height="14"/></g>`);
        if (viva && e.por[baixo] === k) {
          const vert = xa === xb, desl = xa !== xb && ya !== yb;
          o.push(`<text class="rede-fluxo${sob ? " sobre" : ""}" x="${mx + (vert ? 18 : k === 0 ? -14 : desl ? 14 : 0)}" y="${my - (vert ? 0 : desl ? 12 : 15)}">${fl}</text>`);
        }
      });
      for (let v = 1; v <= NB; v++) {
        const [x, y] = P[v];
        o.push(v === 1 ? `<rect class="rede-fonte" x="${x - 15}" y="${y - 15}" width="30" height="30" rx="4"/><text class="rede-num" x="${x}" y="${y}">1</text><text class="aco-peq" x="${x - (est ? 16 : 0)}" y="${y + 26}">fonte</text>`
          : `<circle class="rede-barra ${e.pai[v] ? "" : "apagada"}" cx="${x}" cy="${y}" r="13"/><text class="rede-num" x="${x}" y="${y}">${v}</text><text class="aco-peq" x="${x}" y="${v < 6 ? y - 20 : y + 24}">${CARGA[v]}</text>`);
      }
      s.innerHTML = o.join("");
      s.querySelectorAll(".rede-chave").forEach((g) => {
        const vai = () => { para(); const k = Number(g.dataset.k); opera(k); const n = s.querySelector(`[data-k="${k}"]`); if (n) n.focus({ preventScroll: true }); };
        g.onclick = vai;
        g.onkeydown = (ev) => { if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); vai(); } };
      });
      const pc = Math.round((100 * e.atendida) / TOTAL);
      extra.innerHTML = `carga atendida: <b>${pc}%</b> · operações: <b>${ops.length}</b>` + (ops.length ? ` (${ops.map((k) => nome(k)).join(", ")})` : "");
      msg.textContent = e.ciclo ? "Há um ciclo: a rede deixou de ser radial. Abra uma chave."
        : e.excesso ? `A linha ${nome(e.por[e.pior])} leva ${e.fluxo[e.pior]}, e o limite é ${CAP}. Abra uma chave NF desse trecho.`
        : pc === 100 ? `Rede restabelecida com ${ops.length} ${ops.length === 1 ? "operação" : "operações"}, sem sobrecarga.`
        : "Parte da rede está sem energia. Feche uma chave NA entre a parte acesa e a apagada.";
    }
    A.aoRedimensionar(s, pinta);
    pinta();
    return { pinta };
  }
  window.SimRede = { L, NB, estado, candidatas, colonia, normal, acha };
  montaTodos("sim-rede", cria);
})();
