// =========================================================================
// aco-base.js — algoritmos usados pelos simuladores do livro, sem desenho, e
// ajudas de SVG e formulário comuns a eles.
//
// O gerador de números é o mesmo dos programas em C do livro (função sorteio):
//   semente = (semente * 1103515245u + 12345u) & 0x7fffffffu
// Com a mesma semente e a mesma ordem de sorteios, C e simulador coincidem.
// =========================================================================
(function () {
  "use strict";

  function Sorteio(semente) {
    let s = semente & 0x7fffffff;
    return () => {
      s = (Math.imul(s, 1103515245) + 12345) & 0x7fffffff;
      return s / 2147483648;
    };
  }

  // -------------------------------------------------------- caixeiro viajante
  const SEIS = [[2, 2], [0, 5], [4, 3], [5, 0], [5, 7], [7, 3]];

  function cidadesSorteadas(n, semente) {
    const u = Sorteio(semente), c = [];
    while (c.length < n) c.push([Math.round(u() * 100) / 10, Math.round(u() * 100) / 10]);
    return c;
  }
  const distancias = (c) => c.map((a) => c.map((b) => Math.hypot(a[0] - b[0], a[1] - b[1])));
  function comprimento(d, t) {
    let s = 0;
    for (let i = 0; i < t.length; i++) s += d[t[i]][t[(i + 1) % t.length]];
    return s;
  }
  function vizinhoMaisProximo(d, inicio, aCada) {
    const n = d.length, visto = new Array(n).fill(false), t = [inicio];
    visto[inicio] = true;
    while (t.length < n) {
      const i = t[t.length - 1];
      let prox = -1;
      for (let j = 0; j < n; j++) if (!visto[j] && (prox < 0 || d[i][j] < d[i][prox])) prox = j;
      visto[prox] = true;
      t.push(prox);
      if (aCada) aCada(t.slice(), i, prox);
    }
    return t;
  }
  // 2-opt: aplica a primeira troca que encurta a rota e recomeça
  function doisOpt(d, rota, aCada) {
    const t = rota.slice(), n = t.length;
    let mudou = true;
    while (mudou) {
      mudou = false;
      for (let i = 0; i < n - 1; i++) {
        for (let j = i + 2; j < n; j++) {
          if (i === 0 && j === n - 1) continue;
          const a = t[i], b = t[i + 1], c = t[j], e = t[(j + 1) % n];
          const ganho = d[a][b] + d[c][e] - d[a][c] - d[b][e];
          if (ganho > 1e-9) {
            const antes = t.slice();
            t.splice(i + 1, j - i, ...t.slice(i + 1, j + 1).reverse());
            mudou = true;
            if (aCada) aCada(antes, t.slice(), [a, b, c, e], ganho);
          }
        }
      }
    }
    return t;
  }

  // ----------------------------------------------------- lógica paraconsistente
  // Diagnóstico da LPA3v; com epsilon = 0,5 é o da LPA2v.
  function diagnostico(mu, lambda, eps) {
    const r = (x) => Math.round(x * 1e9) / 1e9;   // evita erro de arredondamento na fronteira
    const gc = r(mu - lambda), gi = r(mu + lambda - 1), c = r(1 - eps);
    if (gc >= eps) return "V";
    if (gc <= -eps) return "F";
    if (gi >= c) return "T";
    if (gi <= -c) return "B";
    if (gc === 0 && gi === 0) return "?";
    // regiões centrais: domina quem está mais perto do seu limite (empate: incerteza)
    const domina = r(Math.abs(gc) * c - Math.abs(gi) * eps) > 0;
    if (gc >= 0 && gi >= 0) return domina ? "V-qV" : "T-qV";
    if (gi >= 0) return domina ? "F-qF" : "T-qF";
    if (gc < 0) return domina ? "F-qnV" : "B-qnV";
    return domina ? "V-qnF" : "B-qnF";
  }

  // --------------------------------------------------------- colônia de formigas
  // modo: "as" (Ant System), "mmas" (MAX-MIN) ou "para" (MAX-MIN com a decisão
  // paraconsistente antes do sorteio)
  class Colonia {
    constructor(cidades, o) {
      Object.assign(this, { modo: "as", m: cidades.length, alfa: 1, beta: 2, rho: 0.02, delta: 0.5, N: 50, semente: 42, tau0: null }, o);
      this.n = cidades.length;
      this.d = distancias(cidades);
      this.u = Sorteio(this.semente);
      this.t = 0;
      this.melhor = null;
      const nn = comprimento(this.d, vizinhoMaisProximo(this.d, 0));
      const ini = this.tau0 ?? (this.modo === "as" ? this.m / nn : 1 / (this.rho * nn));
      this.tau = this.d.map((l, i) => l.map((_, j) => (i === j ? 0 : ini)));
      this.calculaTotal();
    }
    calculaTotal() {
      this.total = this.d.map((l, i) => l.map((dij, j) =>
        i === j ? 0 : Math.pow(this.tau[i][j], this.alfa) * Math.pow(1 / Math.max(dij, 1e-6), this.beta)));
    }
    get eps() { return 1 - Math.pow(this.t / this.N, this.delta); }

    // escolhe a próxima cidade; devolve também o que foi calculado
    escolhe(i, visto) {
      const viz = [];
      for (let j = 0; j < this.n; j++) if (!visto[j]) viz.push({ j, v: this.total[i][j] });
      const soma = viz.reduce((s, a) => s + a.v, 0);
      viz.forEach((a) => { a.p = a.v / soma; });
      const r = { i, viz, para: null };
      if (viz.length === 1) return Object.assign(r, { j: viz[0].j, como: "unica" });
      if (this.modo === "para") {
        const ord = viz.slice().sort((a, b) => b.v - a.v);
        const x = ord[0], z = ord[1], y = ord[ord.length - 1];
        if (x.v > y.v) {
          const lambda = (z.v - y.v) / (x.v - y.v);
          const estado = diagnostico(1, lambda, this.eps);
          r.para = { x: x.j, y: y.j, z: z.j, lambda, eps: this.eps, estado };
          if (estado === "V") return Object.assign(r, { j: x.j, como: "para" });
        }
      }
      r.u = this.u();
      let ac = 0, k = 0;
      while (k < viz.length - 1 && (ac += viz[k].p) <= r.u) k++;
      return Object.assign(r, { j: viz[k].j, como: "sorteio" });
    }

    itera(aCada) {
      this.t++;
      const f = [];
      for (let k = 0; k < this.m; k++) {
        const c = Math.floor(this.u() * this.n);
        const visto = new Array(this.n).fill(false);
        visto[c] = true;
        f.push({ rota: [c], visto });
      }
      let diretas = 0, escolhas = 0;
      for (let passo = 1; passo < this.n; passo++) {
        f.forEach((a, k) => {
          const e = this.escolhe(a.rota[a.rota.length - 1], a.visto);
          if (e.como !== "unica") { escolhas++; if (e.como === "para") diretas++; }
          a.visto[e.j] = true;
          a.rota.push(e.j);
          if (aCada) aCada(k, e, a.rota.slice());
        });
      }
      f.forEach((a) => { a.L = comprimento(this.d, a.rota); });
      const ib = f.reduce((a, b) => (b.L < a.L ? b : a));
      if (!this.melhor || ib.L < this.melhor.L) this.melhor = { rota: ib.rota.slice(), L: ib.L, t: this.t };
      this.atualiza(f, ib);
      return { formigas: f, ib, media: f.reduce((s, a) => s + a.L, 0) / f.length,
        dist: this.distanciaMedia(f), diretas: escolhas ? diretas / escolhas : 0 };
    }

    deposita(a) {
      for (let i = 0; i < this.n; i++) {
        const p = a.rota[i], q = a.rota[(i + 1) % this.n];
        this.tau[p][q] += 1 / a.L;
        this.tau[q][p] = this.tau[p][q];
      }
    }
    atualiza(f, ib) {
      this.tau = this.tau.map((l) => l.map((v) => v * (1 - this.rho)));
      if (this.modo === "as") f.forEach((a) => this.deposita(a));
      else {
        this.deposita(ib);
        this.max = 1 / (this.rho * this.melhor.L);
        this.min = this.max / (2 * this.n);
        this.tau = this.tau.map((l, i) => l.map((v, j) => (i === j ? 0 : Math.min(this.max, Math.max(this.min, v)))));
      }
      this.calculaTotal();
    }
    // média, sobre os pares de formigas, do número de arestas diferentes
    distanciaMedia(f) {
      const n = this.n, conj = f.map((a) => {
        const s = new Set();
        a.rota.forEach((p, i) => { const q = a.rota[(i + 1) % n]; s.add(Math.min(p, q) * n + Math.max(p, q)); });
        return s;
      });
      let soma = 0, pares = 0;
      for (let a = 0; a < f.length; a++) for (let b = a + 1; b < f.length; b++) {
        let comuns = 0;
        conj[a].forEach((x) => { if (conj[b].has(x)) comuns++; });
        soma += conj[a].size - comuns;
        pares++;
      }
      return pares ? soma / pares : 0;
    }
  }

  // ----------------------------------------------------------------- ponte dupla
  // Cada ponta da ponte guarda o feromônio dos dois ramos. A formiga marca o ramo
  // ao entrar e ao sair. Probabilidade do ramo r: (k + A_r)^h / soma, k = 20, h = 2.
  class Ponte {
    constructor(o) {
      Object.assign(this, { formigas: 60, curto: 8, longo: 16, rho: 0, semente: 42, k: 20, h: 2 }, o);
      this.u = Sorteio(this.semente);
      this.A = [[0, 0], [0, 0]];       // A[ponta][ramo]; ponta 0 = ninho, 1 = alimento
      this.tempo = 0;
      this.saidas = 0;
      this.ativas = [];
      this.escolhas = [];
    }
    prob(ponta) {
      const [a, b] = this.A[ponta].map((x) => Math.pow(this.k + x, this.h));
      return a / (a + b);
    }
    entra(f) {
      f.ramo = this.u() < this.prob(f.ponta) ? 0 : 1;
      f.pos = 0;
      this.A[f.ponta][f.ramo]++;
      this.escolhas.push(f.ramo);
    }
    passo() {
      this.tempo++;
      if (this.rho) this.A = this.A.map((l) => l.map((x) => x * (1 - this.rho)));
      this.ativas.forEach((f) => {
        f.pos++;
        if (f.pos >= (f.ramo ? this.longo : this.curto)) {
          f.ponta = 1 - f.ponta;
          this.A[f.ponta][f.ramo]++;
          this.entra(f);
        }
      });
      if (this.saidas < this.formigas) {
        const f = { ponta: 0 };
        this.saidas++;
        this.entra(f);
        this.ativas.push(f);
      }
    }
  }

  // -------------------------------------------------------- domínio contínuo (ACO_R)
  class ColoniaContinua {
    constructor(f, lim, o) {
      Object.assign(this, { k: 10, m: 2, q: 0.2, csi: 0.85, semente: 42 }, o);
      this.f = f; this.lim = lim; this.t = 0;
      this.u = Sorteio(this.semente);
      const s = this.q * this.k;
      this.w = Array.from({ length: this.k }, (_, i) => Math.exp(-(i * i) / (2 * s * s)) / (s * Math.sqrt(2 * Math.PI)));
      const soma = this.w.reduce((a, b) => a + b, 0);
      this.p = this.w.map((x) => x / soma);
      this.arq = this.ordena(Array.from({ length: this.k }, () => this.avalia(lim.map(([a, b]) => a + this.u() * (b - a)))));
    }
    avalia(x) { return { x, f: this.f(x) }; }
    ordena(a) { return a.sort((p, q) => p.f - q.f); }
    normal(mu, sigma) {
      const a = 1 - this.u(), b = this.u();
      return mu + sigma * Math.sqrt(-2 * Math.log(a)) * Math.cos(2 * Math.PI * b);
    }
    sigma(i, j) {
      return this.csi * this.arq.reduce((s, a) => s + Math.abs(a.x[j] - this.arq[i].x[j]), 0) / (this.k - 1);
    }
    gera() {
      this.t++;
      const novas = [];
      for (let a = 0; a < this.m; a++) {
        const r = this.u();
        let i = 0, ac = this.p[0];
        while (i < this.k - 1 && ac <= r) ac += this.p[++i];
        const x = this.lim.map(([lo, hi], j) => Math.min(hi, Math.max(lo, this.normal(this.arq[i].x[j], this.sigma(i, j)))));
        novas.push(Object.assign(this.avalia(x), { guia: i }));
      }
      return novas;
    }
    atualiza(novas) {
      const todos = this.ordena(this.arq.concat(novas));
      this.arq = todos.slice(0, this.k);
      return todos.slice(this.k);
    }
  }

  // --------------------------------------------------------------- despacho econômico
  const TRES = [
    { min: 100, max: 600, a: 0.001562, b: 7.92, c: 561, e: 300, f: 0.0315 },
    { min: 100, max: 400, a: 0.00194, b: 7.85, c: 310, e: 200, f: 0.042 },
    { min: 50, max: 200, a: 0.00482, b: 7.97, c: 78, e: 150, f: 0.063 },
  ];
  const custoUnidade = (g, p, valvula = true) =>
    g.a * p * p + g.b * p + g.c + (valvula ? Math.abs(g.e * Math.sin(g.f * (g.min - p))) : 0);

  // ------------------------------------------------------------------ ajudas de tela
  const num = (x, c = 2) => x.toLocaleString("pt-BR", { minimumFractionDigits: c, maximumFractionDigits: c });

  function campo(pai, rotulo, valor, o) {
    const { el } = window.SimBase;
    const l = el("label", "sim-rot", rotulo + " ", pai);
    const e = el("input", "aco-num", null, l);
    e.type = "number"; e.value = valor;
    Object.assign(e, o || {});
    return () => {
      const v = Number(e.value);
      const x = Math.min(Number(e.max || Infinity), Math.max(Number(e.min || -Infinity), e.value === "" || isNaN(v) ? valor : v));
      e.value = x;
      return x;
    };
  }
  function seletor(pai, rotulo, opcoes, valor) {
    const { el } = window.SimBase;
    const l = el("label", "sim-rot", rotulo + " ", pai);
    const s = el("select", "sim-sel", null, l);
    opcoes.forEach(([v, t]) => { el("option", null, t, s).value = v; });
    s.value = valor;
    return s;
  }
  function controle(pai, rotulo, valor, min, max, passo, aoMudar, casas = 2) {
    const { el } = window.SimBase;
    const l = el("label", "aco-desl", null, pai);
    el("span", "aco-desl-rot", rotulo, l);
    const r = el("input", null, null, l);
    r.type = "range"; r.min = min; r.max = max; r.step = passo; r.value = valor;
    const v = el("output", null, num(Number(r.value), casas), l);
    r.oninput = () => { v.textContent = num(Number(r.value), casas); aoMudar(); };
    return { get valor() { return Number(r.value); }, set valor(x) { r.value = x; v.textContent = num(Number(r.value), casas); } };
  }
  function tela(area, larg, alt, titulo) {
    const s = window.SimBase.svg("svg", { class: "aco-svg", viewBox: `0 0 ${larg} ${alt}`, role: "img", "aria-label": titulo }, area);
    s.style.maxWidth = Math.round(larg * 1.25) + "px";
    return s;
  }
  // Em tela estreita o gráfico vai para baixo do desenho. moldura(larga, estreita)
  // recebe [largura, altura] e diz se a versão estreita está em uso.
  function moldura(s, larga, estreita) {
    const w = s.parentNode.clientWidth, sim = w > 0 && w < 470, [a, b] = sim ? estreita : larga;
    s.setAttribute("viewBox", `0 0 ${a} ${b}`);
    s.style.maxWidth = Math.round(a * 1.25) + "px";
    return sim;
  }
  // redesenha quando a largura da janela muda
  function aoRedimensionar(s, fn) {
    let w = s.parentNode.clientWidth;
    window.addEventListener("resize", () => { const n = s.parentNode.clientWidth; if (n !== w) { w = n; fn(); } });
  }
  // gráfico de linhas; series: [{ v: [y...], cls, nome }]; total = pontos do eixo x
  function grafico(o, { x, y, w, h, series, total, titulo, eixo, casas = 1, lo, hi }) {
    const todos = series.flatMap((s) => s.v);
    let a = lo ?? Math.min(...todos), b = hi ?? Math.max(...todos);
    if (b - a < 1e-9) { a -= 0.5; b += 0.5; }
    const px = (i) => x + (total > 1 ? (i / (total - 1)) * w : 0), py = (v) => y + h - ((v - a) / (b - a)) * h;
    o.push(`<text class="aco-tit" x="${x}" y="${y - 12}">${titulo}</text>`);
    o.push(`<path class="aco-eixo" d="M${x} ${y}V${y + h}H${x + w}"/>`);
    o.push(`<text class="aco-esc" x="${x - 5}" y="${y + 4}">${num(b, casas)}</text><text class="aco-esc" x="${x - 5}" y="${y + h}">${num(a, casas)}</text>`);
    o.push(`<text class="aco-peq" x="${x + w / 2}" y="${y + h + 13}">${eixo}</text>`);
    series.forEach((s) => {
      if (!s.v.length) return;
      o.push(`<polyline class="aco-linha ${s.cls}" points="${s.v.map((v, i) => px(i).toFixed(1) + "," + py(v).toFixed(1)).join(" ")}"/>`);
      const u = s.v.length - 1;
      if (!s.semPonto) o.push(`<circle class="aco-pt ${s.cls}" cx="${px(u)}" cy="${py(s.v[u])}" r="3"/>`);
    });
    let lx = x;
    series.filter((s) => s.nome).forEach((s) => {
      o.push(`<path class="aco-linha ${s.cls}" d="M${lx} ${y + h + 29}h14"/><text class="aco-leg" x="${lx + 18}" y="${y + h + 29}">${s.nome}</text>`);
      lx += 26 + s.nome.length * 5.8;
    });
  }

  window.ACO = { Sorteio, SEIS, cidadesSorteadas, distancias, comprimento, vizinhoMaisProximo, doisOpt, diagnostico,
    Colonia, Ponte, ColoniaContinua, TRES, custoUnidade, num, campo, seletor, controle, tela, moldura, aoRedimensionar, grafico };
})();
