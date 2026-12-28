// =========================================================================
// veiculos.js — entregas com veículos de capacidade limitada (capítulo 14)
//
// <div class="sim-veiculos" data-iteracoes="300">
//   Os mesmos 15 clientes do programa em C. O leitor monta as viagens clicando
//   nos clientes ou assiste à colônia, com o feromônio nas ligações.
// =========================================================================
(function () {
  "use strict";
  const { el, botao, montaTodos } = window.SimBase;
  const A = window.ACO;
  const X = [50, 12, 25, 40, 71, 88, 93, 80, 62, 45, 30, 8, 18, 55, 70, 36];
  const Y = [50, 82, 60, 90, 85, 70, 45, 20, 10, 28, 12, 25, 40, 72, 55, 45];
  const PEDE = [0, 4, 3, 5, 6, 2, 5, 4, 3, 6, 5, 4, 2, 3, 5, 2], N = 16, CARGA = 15, OTIMO = 531.5;
  const D = X.map((x, i) => X.map((z, j) => Math.sqrt((x - z) * (x - z) + (Y[i] - Y[j]) * (Y[i] - Y[j]))));
  const custo = (r) => r.slice(1).reduce((s, j, i) => s + D[r[i]][j], 0);

  // a mesma colônia do programa em C, com o mesmo gerador de números
  class Colonia {
    constructor(semente = 42, formigas = 15, rho = 0.05) {
      Object.assign(this, { u: semente, formigas, rho, tau: Array(N * N).fill(1), melhor: Infinity, rota: [0], t: 0 });
    }
    sorteio() { this.u = (Math.imul(this.u, 1103515245) + 12345) & 0x7fffffff; return this.u / 2147483648; }
    constroi() {
      const visto = Array(N).fill(false), r = [0];
      let onde = 0, cabe = CARGA, total = 0;
      for (;;) {
        const c = [], w = [];
        for (let j = 1; j < N; j++) if (!visto[j] && PEDE[j] <= cabe) { c.push(j); w.push(this.tau[onde * N + j] * (1 / (D[onde][j] * D[onde][j]))); }
        if (onde) { c.push(0); w.push(this.tau[onde * N] * (1 / (D[onde][0] * D[onde][0]))); }
        if (!c.length) return { r, total };
        let x = this.sorteio() * w.reduce((a, b) => a + b, 0), i = 0;
        for (; i < c.length - 1; i++) { x -= w[i]; if (x < 0) break; }
        const j = c[i];
        total += D[onde][j]; cabe = j ? cabe - PEDE[j] : CARGA; visto[j] = true; onde = j; r.push(j);
      }
    }
    itera() {
      this.t++;
      for (let a = 0; a < this.formigas; a++) { const s = this.constroi(); if (s.total < this.melhor) { this.melhor = s.total; this.rota = s.r; } }
      const b = this.rota;
      this.tau = this.tau.map((v) => v * (1 - this.rho));
      for (let i = 1; i < b.length; i++) this.tau[b[i - 1] * N + b[i]] += this.rho;
      this.tau = this.tau.map((v) => Math.max(0.01, v));
    }
  }

  const COR = ["#2b5c9e", "#d0679d", "#2e7d3a", "#8a4fa3", "#b03030", "#3a8f95", "#1f2933", "#7a6a55"];
  function cria(div) {
    const N_IT = Number(div.dataset.iteracoes || 300);
    let rota = [0], col = null, relogio = null, semente = 42;
    div.classList.add("sim-quadro");
    const f = el("div", "sim-form", null, div);
    const para = () => { clearTimeout(relogio); relogio = null; };
    botao(f, "Recomeçar", () => { para(); col = null; rota = [0]; pinta(); });
    botao(f, "Desfazer", () => { para(); col = null; if (rota.length > 1) rota = rota.slice(0, -1); pinta(); });
    botao(f, "Soltar a colônia", () => {
      para(); col = new Colonia(semente); semente += 1;
      const passo = () => {
        for (let i = 0; i < 3 && col.t < N_IT; i++) col.itera();
        rota = col.rota; pinta();
        relogio = col.t < N_IT ? setTimeout(passo, 50) : null;
      };
      passo();
    }, "sim-principal");
    const s = A.tela(el("div", "sim-area", null, div), 460, 400, "Mapa com o depósito e quinze clientes; clique nos clientes para montar as viagens");
    const extra = el("div", "sim-extra", null, div), msg = el("div", "sim-msg", null, div);
    msg.setAttribute("aria-live", "polite");
    const livre = () => { let c = CARGA; for (let i = 1; i < rota.length; i++) c = rota[i] ? c - PEDE[rota[i]] : CARGA; return c; };
    const faltam = () => N - 1 - new Set(rota.filter((v) => v)).size;
    let aviso = "";
    function clica(j) {
      para(); aviso = "";
      if (col) { col = null; rota = [0]; }
      const u = rota[rota.length - 1];
      if (j === 0 ? u === 0 : rota.includes(j)) return;
      if (j && PEDE[j] > livre()) { aviso = `O cliente ${j} pede ${PEDE[j]}, e só cabem ${livre()}. Volte ao depósito.`; pinta(); return; }
      rota = rota.concat(j); pinta();
    }
    function pinta() {
      const px = (i) => 25 + X[i] * 4.2, py = (i) => 395 - Y[i] * 4.1, o = [];
      if (col) for (let i = 0; i < N; i++) for (let j = 0; j < i; j++) {
        const t = Math.max(col.tau[i * N + j], col.tau[j * N + i]);
        if (t > 0.03) o.push(`<path class="aco-fero" d="M${px(i)} ${py(i)}L${px(j)} ${py(j)}" stroke-width="${(1 + 9 * t).toFixed(1)}" opacity="${(0.12 + 0.35 * t).toFixed(2)}"/>`);
      }
      let v = 0;
      for (let i = 1; i < rota.length; i++) {
        o.push(`<path class="vei-via" stroke="${COR[v % COR.length]}" d="M${px(rota[i - 1])} ${py(rota[i - 1])}L${px(rota[i])} ${py(rota[i])}"/>`);
        if (!rota[i]) v++;
      }
      for (let i = 0; i < N; i++) {
        const no = i ? `<circle cx="${px(i)}" cy="${py(i)}" r="12"/>` : `<rect x="${px(0) - 14}" y="${py(0) - 14}" width="28" height="28" rx="4"/>`;
        o.push(`<g class="vei-no${i ? "" : " deposito"}${rota.includes(i) && i ? " visto" : ""}" data-i="${i}" tabindex="0" role="button" aria-label="${i ? `cliente ${i}, pede ${PEDE[i]}` : "depósito"}">${no}` +
          `<text x="${px(i)}" y="${py(i)}">${i || "D"}</text>${i ? `<text class="aco-peq" x="${px(i) + 18}" y="${py(i) - 10}">${PEDE[i]}</text>` : ""}</g>`);
      }
      s.innerHTML = o.join("");
      s.querySelectorAll(".vei-no").forEach((g) => {
        const vai = () => { const i = g.dataset.i; clica(Number(i)); const n = s.querySelector(`[data-i="${i}"]`); if (n) n.focus({ preventScroll: true }); };
        g.onclick = vai;
        g.onkeydown = (ev) => { if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); vai(); } };
      });
      const c = custo(rota), pronto = faltam() === 0 && rota[rota.length - 1] === 0;
      extra.innerHTML = `percurso: <b>${A.num(c, 1)}</b> · viagens: <b>${rota.filter((x) => !x).length - 1 + (rota[rota.length - 1] ? 1 : 0)}</b>` + (col ? ` · iteração <b>${col.t}</b> de ${N_IT}` : ` · ainda cabem <b>${livre()}</b> de ${CARGA}`);
      msg.textContent = aviso || (col ? (col.t < N_IT ? "A colônia procura. Em ocre, o feromônio; nas outras cores, a melhor solução até agora." : `Terminou ${A.num(100 * (c / OTIMO - 1), 1)}% acima do ótimo, 531,5. Solte de novo para ver outra execução.`)
        : pronto ? `Todos atendidos, ${A.num(100 * (c / OTIMO - 1), 1)}% acima do ótimo, 531,5.`
        : faltam() === 0 ? "Todos atendidos. Clique no depósito (D) para voltar."
        : rota.length === 1 ? "Clique no primeiro cliente. O número ao lado de cada um é o que ele pede."
        : `Faltam ${faltam()} ${faltam() === 1 ? "cliente" : "clientes"}. Clique no próximo ou no depósito (D), para carregar de novo.`);
      aviso = "";
    }
    pinta();
    return { pinta };
  }
  window.SimVeiculos = { Colonia, custo };
  montaTodos("sim-veiculos", cria);
})();
