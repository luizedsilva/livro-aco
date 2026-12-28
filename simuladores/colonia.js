// =========================================================================
// colonia.js — colônia de formigas no caixeiro viajante (capítulos 4, 5, 6 e 11)
//
// <div class="sim-colonia" data-modo="as|mmas|para" data-detalhe="passo|iteracao"
//      data-tamanho="6" data-alfa data-beta data-rho data-delta data-formigas
//      data-iteracoes data-semente data-grafico="comprimento|distancia">
//   passo     um quadro por escolha das duas primeiras formigas, na iteração 1 ou 2
//   iteracao  um quadro por iteração, com o feromônio e o gráfico
// =========================================================================
(function () {
  "use strict";
  const { Reprodutor, el, botao, montaTodos } = window.SimBase;
  const A = window.ACO, T = 300, M = 18;
  const NOMES = { as: "Ant System", mmas: "MAX-MIN Ant System", para: "Formiga paraconsistente" };
  const ESTADO = { V: "V (verdade)", T: "⊤ (inconsistente)" };

  function mapa(c) {
    const k = (T - 2 * M) / Math.max(1, ...c.flat());
    return c.map(([x, y]) => [M + x * k, T - M - y * k]);
  }

  // um quadro por escolha
  function passos(cid, o) {
    const c = new A.Colonia(cid, o), q = [], acomp = Math.min(2, c.m);
    const base = () => ({ tau: c.tau });
    const iters = Math.min(3, o.N);
    for (let t = 1; t <= iters; t++) {
      const tau = c.tau;
      q.push({ ...base(), titulo: "", msg: `Iteração ${t}. ` + (t === 1 ? "O feromônio é igual em todas as arestas: só a distância diferencia as cidades."
        : "As arestas mais grossas têm mais feromônio.") + ` Acompanhe as formigas 1 e 2 das ${c.m} da colônia.` + (o.modo === "para" ? ` Especialidade ε = ${A.num(1 - Math.pow(t / c.N, c.delta))}.` : "") });
      const blocos = Array.from({ length: acomp }, () => []);
      const r = c.itera((k, e, rota) => {
        if (k >= acomp) return;
        const pr = e.viz.map((v) => `${v.j + 1}: ${A.num(100 * v.p, 0)}%`).join("  ");
        let msg = `Formiga ${k + 1}, na cidade ${e.i + 1}. `;
        if (e.para) {
          const p = e.para;
          msg += `Melhor vizinha ${p.x + 1}, segunda ${p.z + 1}, pior ${p.y + 1}: μ = 1 e λ = ${A.num(p.lambda)}. Com ε = ${A.num(p.eps)}, o diagnóstico é ${ESTADO[p.estado] || p.estado}. `;
        }
        if (e.como === "para") msg += `A formiga vai direto para ${e.j + 1}, sem sorteio.`;
        else if (e.como === "unica") msg += `Só falta a cidade ${e.j + 1}.`;
        else msg += `Sorteio ${A.num(e.u, 3)}: escolhe a cidade ${e.j + 1}.`;
        blocos[k].push({ tau, rota, atual: e.i, viz: e.viz, escolhida: e.j, msg, extra: `probabilidades → ${pr}` });
      });
      blocos.forEach((b, k) => {
        q.push(...b);
        const a = r.formigas[k];
        q.push({ tau, rota: a.rota, fechada: true, msg: `A formiga ${k + 1} fecha o ciclo: ${a.rota.map((x) => x + 1).join(", ")}. Comprimento ${A.num(a.L)}.`, extra: "" });
      });
      q.push({ ...base(), rota: r.ib.rota, fechada: true, msg: `Fim da iteração ${t}. A melhor formiga fez ${A.num(r.ib.L)}. O feromônio evapora (ρ = ${A.num(c.rho)}) e ` +
        (o.modo === "as" ? "todas as formigas depositam 1/L nas suas arestas." : "só a melhor da iteração deposita 1/L, dentro dos limites τ_min e τ_max."), extra: `melhor até agora: <b>${A.num(c.melhor.L)}</b>` });
    }
    return q;
  }

  // um quadro por iteração
  function iteracoes(cid, o) {
    const c = new A.Colonia(cid, o), q = [], s = { melhor: [], media: [], dist: [], ref: null };
    if (o.modo === "para") {
      const r = new A.Colonia(cid, { ...o, modo: "mmas" });
      s.ref = { melhor: [], dist: [] };
      for (let t = 0; t < o.N; t++) { const x = r.itera(); s.ref.melhor.push(r.melhor.L); s.ref.dist.push(x.dist); }
    }
    for (let t = 1; t <= o.N; t++) {
      const eps = 1 - Math.pow(t / o.N, c.delta), r = c.itera();
      s.melhor.push(c.melhor.L); s.media.push(r.media); s.dist.push(r.dist);
      q.push({ tau: c.tau, rota: c.melhor.rota, fechada: true, t, s,
        msg: `Iteração ${t}: média da colônia ${A.num(r.media)}; melhor rota ${A.num(c.melhor.L)}` + (c.melhor.t === t ? ", encontrada agora." : `, encontrada na iteração ${c.melhor.t}.`) +
          (o.modo === "para" ? ` Com ε = ${A.num(eps)}, ${A.num(100 * r.diretas, 0)}% das escolhas foram diretas, sem sorteio.` : ""),
        extra: `melhor = <b>${A.num(c.melhor.L)}</b> · distância média entre rotas = <b>${A.num(r.dist, 1)}</b> de ${c.n} arestas` });
    }
    return q;
  }

  function cria(div) {
    const D = div.dataset, det = D.detalhe || "iteracao", n0 = Number(D.tamanho || (det === "passo" ? 6 : 20));
    const o = { modo: D.modo || "as", alfa: Number(D.alfa || 1), beta: Number(D.beta || 2), rho: Number(D.rho || 0.1), delta: Number(D.delta || 0.5),
      N: Number(D.iteracoes || (det === "passo" ? 5 : 60)), semente: Number(D.semente || 42) };
    if (D.formigas) o.m = Number(D.formigas);
    let sem = o.semente, cid = n0 === 6 ? A.SEIS.slice() : A.cidadesSorteadas(n0, sem), graf = D.grafico || "comprimento", le = () => {}, aviso;
    const roda = (tocar) => rep.define((det === "passo" ? passos : iteracoes)(cid, o), tocar);
    const rep = new Reprodutor(div, {
      intervalo: det === "passo" ? 1600 : 250,
      formulario(f) {
        const sm = A.seletor(f, "algoritmo", Object.entries(NOMES), o.modo);
        const cn = A.campo(f, "cidades", cid.length, { min: 5, max: 40, step: 1 });
        const ca = A.campo(f, "α", o.alfa, { min: 0, max: 5, step: 0.5 });
        const cb = A.campo(f, "β", o.beta, { min: 0, max: 8, step: 0.5 });
        const cr = A.campo(f, "ρ", o.rho, { min: 0.01, max: 0.9, step: 0.01 });
        const cd = A.campo(f, "δ", o.delta, { min: 0.1, max: 32, step: 0.1 });
        const cN = det === "passo" ? () => o.N : A.campo(f, "iterações", o.N, { min: 5, max: 100, step: 5 });
        const soPara = () => { [...f.querySelectorAll("label")].filter((l) => l.textContent.startsWith("δ")).forEach((l) => { l.style.display = sm.value === "para" ? "" : "none"; }); };
        sm.onchange = soPara; soPara();
        le = () => {
          Object.assign(o, { modo: sm.value, alfa: ca(), beta: cb(), rho: cr(), delta: cd(), N: Math.round(cN()) });
          const n = Math.round(cn());
          if (n !== cid.length) cid = n === 6 ? A.SEIS.slice() : A.cidadesSorteadas(n, sem);
        };
        botao(f, "Simular", () => { le(); roda(true); }, "sim-principal");
        botao(f, "Outro sorteio", () => { le(); o.semente = 1 + Math.floor(Math.random() * 99999); roda(true); });
        botao(f, "Outras cidades", () => { le(); sem = 1 + Math.floor(Math.random() * 99999); cid = A.cidadesSorteadas(cid.length, sem); roda(false); });
        if (det !== "passo") {
          const sg = A.seletor(f, "gráfico", [["comprimento", "comprimento"], ["distancia", "distância entre rotas"]], graf);
          sg.onchange = () => { graf = sg.value; rep.mostra(rep.i, false); };
        }
        aviso = el("span", "col-dica", "", f);
      },
    });
    const W = det === "passo" ? T : 590;
    const s = A.tela(rep.area, W, T, "Mapa das cidades com o feromônio e a rota da colônia");
    rep.op.desenha = (q) => {
      const est = q.s && A.moldura(s, [W, T], [T, 575]);
      const p = mapa(cid), n = cid.length, out = [];
      const mx = Math.max(...q.tau.flat());
      for (let i = 0; i < n; i++) for (let j = 0; j < i; j++) {
        const g = q.tau[i][j] / mx;
        if (g > 0.03) out.push(`<line class="aco-fero" x1="${p[i][0]}" y1="${p[i][1]}" x2="${p[j][0]}" y2="${p[j][1]}" style="stroke-width:${(0.5 + 7 * g * Math.min(1, 12 / n + 0.3)).toFixed(1)};opacity:${(0.08 + 0.4 * g).toFixed(2)}"/>`);
      }
      if (q.rota) {
        const l = q.rota.map((c) => p[c].join(","));
        if (q.fechada) l.push(l[0]);
        out.push(`<polyline class="aco-rota" points="${l.join(" ")}"/>`);
      }
      if (q.viz) q.viz.forEach((v) => {
        const [a, b] = [p[q.atual], p[v.j]];
        out.push(`<line class="aco-cand${v.j === q.escolhida ? " sim" : ""}" x1="${a[0]}" y1="${a[1]}" x2="${b[0]}" y2="${b[1]}"/>`);
      });
      const viz = new Map((q.viz || []).map((v) => [v.j, v.p])), r = n > 25 ? 7 : 9;
      p.forEach(([x, y], i) => {
        const cls = i === q.atual ? " inicio" : i === q.escolhida ? " escolhida" : "";
        out.push(`<g class="aco-cid${cls}"><circle cx="${x}" cy="${y}" r="${r}"/><text x="${x}" y="${y}">${i + 1}</text></g>`);
        if (viz.has(i)) out.push(`<text class="aco-prob" x="${x + (x > T - 45 ? -14 : 14)}" y="${y < 25 ? y + 17 : y - 14}">${A.num(100 * viz.get(i), 0)}%</text>`);
      });
      if (q.s) {
        const ate = (v) => v.slice(0, q.t), S = q.s, cfg = { x: est ? 42 : 360, y: est ? 335 : 45, w: est ? 245 : 215, h: 175, total: o.N, eixo: "iteração" };
        if (graf === "distancia") A.grafico(out, { ...cfg, lo: 0, hi: Math.max(...S.dist, ...(S.ref ? S.ref.dist : [])), titulo: "arestas diferentes entre rotas",
          series: [...(S.ref ? [{ v: ate(S.ref.dist), cls: "ref", nome: "MAX-MIN" }] : []), { v: ate(S.dist), cls: "s1", nome: S.ref ? "paraconsistente" : "distância média" }] });
        else A.grafico(out, { ...cfg, lo: Math.min(...S.melhor, ...(S.ref ? S.ref.melhor : [])), hi: Math.max(...S.media, ...(S.ref ? S.ref.melhor : [])), titulo: "comprimento da rota",
          series: [...(S.ref ? [{ v: ate(S.ref.melhor), cls: "ref", nome: "MAX-MIN" }] : []), { v: ate(S.media), cls: "s2", nome: "média" }, { v: ate(S.melhor), cls: "s1", nome: "melhor" }] });
      }
      s.innerHTML = out.join("");
    };
    A.aoRedimensionar(s, () => rep.mostra(rep.i, false));
    if (D.controles === "completo" && det !== "passo") {
      aviso.textContent = "Clique no mapa para acrescentar uma cidade.";
      s.classList.add("clicavel");
      s.addEventListener("click", (e) => {
        const c = s.createSVGPoint(); c.x = e.clientX; c.y = e.clientY;
        const p = c.matrixTransform(s.getScreenCTM().inverse());
        if (p.x > T - M || p.x < M || p.y < M || p.y > T - M || cid.length >= 40) return;
        const k = Math.max(1, ...cid.flat()) / (T - 2 * M);
        cid = [...cid, [(p.x - M) * k, (T - M - p.y) * k]];
        const campo = [...div.querySelectorAll(".sim-form label")].find((l) => l.textContent.startsWith("cidades"));
        campo.querySelector("input").value = cid.length;
        le(); roda(false);
      });
    }
    roda(false);
    return rep;
  }
  window.SimColonia = { passos, iteracoes };
  montaTodos("sim-colonia", cria);
})();
