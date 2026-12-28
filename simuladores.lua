-- =========================================================
-- Filtro: simuladores.lua
-- Simuladores do livro (pasta simuladores/).
--
-- Uso no .qmd:
--
--   ::: {.simulador tipo="colonia" modo="mmas" tamanho="20" controles="completo"}
--   Texto curto que aparece acima do simulador (opcional).
--   :::
--
-- Tipos:
--   rota       vizinho mais próximo e 2-opt: tamanho (6 = exemplo do livro), semente, inicial
--   ponte      ponte dupla: valores = "ramo-de-cima ramo-de-baixo", rho, formigas, semente
--   colonia    caixeiro viajante: modo ("as", "mmas" ou "para"), detalhe ("passo" ou
--              "iteracao"), tamanho, alfa, beta, rho, delta, formigas, iteracoes, semente,
--              grafico ("comprimento" ou "distancia")
--   continuo   ACO_R com uma variável: funcao ("vales" ou "parabola"), k, formigas, q, csi,
--              iteracoes, semente
--   quadrado   lógica paraconsistente: valores = "mu lambda epsilon"
--   cubo       cubo da LPA3v em 3D: valores = "mu lambda epsilon", delta (animação de epsilon)
--   rede       rede de distribuição com 12 barras: valores = "barra barra" (a linha em falha)
--   despacho   três geradores: valores = "P1 P2 P3"
--   veiculos   entregas com capacidade: iteracoes = passos da colônia
--   controles  "roteiro" (padrão: só reprodução) ou "completo" (o leitor muda os parâmetros)
--
-- HTML: o div vira o simulador, com o identificador sim-N (N conta os simuladores
-- do capítulo, a partir de 1), para que o PDF possa apontar para ele.
-- PDF: no lugar do simulador fica uma caixa com o texto dele, um QR code e o
-- link para o simulador no livro online (<site-url>chapters/<capitulo>.html#sim-N);
-- o QR code é desenhado pelo pacote qrcode do LaTeX (\simulacaoonline, em
-- include-in-header.tex). EPUB e outros formatos: o texto e o link, sem QR code.
-- =========================================================

local carregados = {}
local SITE_PADRAO = "https://luizedsilva.github.io/livro-aco/"
local site = SITE_PADRAO
local arquivo = nil   -- capitulo atual, por exemplo "chapters/4-ant-system.qmd"
local contador = 0    -- simuladores ja vistos no capitulo atual

-- No PDF (e no EPUB), o Quarto junta todos os capitulos num so documento e marca
-- o inicio de cada um com <!-- quarto-file-metadata: base64(JSON) -->, que traz o
-- arquivo (bookItemFile). O contador de simuladores recomeca em cada marca.
local function marca_capitulo(el)
  local b64 = el.text:match("quarto%-file%-metadata:%s*([%w+/=]+)")
  if not b64 then return nil end
  local ok, info = pcall(function() return pandoc.json.decode(quarto.base64.decode(b64)) end)
  if ok and type(info) == "table" and info.bookItemFile then
    arquivo = info.bookItemFile
    contador = 0
  end
  return nil
end

local function meta(m)
  local w = m.website
  if w and w["site-url"] then
    site = pandoc.utils.stringify(w["site-url"])
    if not site:match("/$") then site = site .. "/" end
  end
end

-- endereco do simulador no livro online
local function url_simulador(id)
  local arq = arquivo
  if not arq and quarto.doc.input_file then
    arq = quarto.doc.input_file:match("(chapters/[^/]+%.qmd)$") or pandoc.path.filename(quarto.doc.input_file)
  end
  arq = (arq or "index.qmd"):gsub("%.qmd$", ".html")
  return site .. arq .. "#" .. id
end

-- no LaTeX, # e % precisam de escape dentro de argumentos
local function latex_url(u)
  return (u:gsub("([#%%])", "\\%1"))
end

local function escape_html(s)
  return (s:gsub("&", "&amp;"):gsub("<", "&lt;"):gsub(">", "&gt;"):gsub('"', "&quot;"))
end

local function raiz()
  local offset = quarto.project and quarto.project.offset
  if offset == nil or offset == "" then return "" end
  return offset:gsub("/$", "") .. "/"
end

local function carrega(tipo)
  local dir = raiz() .. "simuladores/"
  if not carregados["css"] then
    carregados["css"] = true
    quarto.doc.include_text("in-header",
      '<link rel="stylesheet" href="' .. dir .. 'simuladores.css">')
  end
  if not carregados["sim-base"] then
    carregados["sim-base"] = true
    for _, b in ipairs({ "sim-base", "aco-base" }) do
      quarto.doc.include_text("in-header", '<script src="' .. dir .. b .. '.js" defer></script>')
    end
  end
  if not carregados[tipo] then
    carregados[tipo] = true
    quarto.doc.include_text("in-header",
      '<script src="' .. dir .. tipo .. '.js" defer></script>')
  end
end

local function div(el)
  if not el.classes:includes("simulador") then return nil end
  contador = contador + 1
  local id = (el.identifier ~= nil and el.identifier ~= "") and el.identifier or ("sim-" .. contador)

  if not quarto.doc.is_format("html:js") then
    local url = url_simulador(id)
    local tipo = el.attributes["tipo"] or "colonia"
    if quarto.doc.is_format("latex") then
      local blocos = { pandoc.RawBlock("latex", "\\begin{simulacaoonline}{" .. latex_url(url) .. "}") }
      for _, b in ipairs(el.content) do table.insert(blocos, b) end
      table.insert(blocos, pandoc.RawBlock("latex", "\\end{simulacaoonline}"))
      return blocos
    end
    local blocos = {}
    for _, b in ipairs(el.content) do table.insert(blocos, b) end
    table.insert(blocos, pandoc.Para({ pandoc.Emph({ pandoc.Str("Simulação online:") }), pandoc.Space(),
      pandoc.Link({ pandoc.Str(url) }, url) }))
    return pandoc.Div(blocos, pandoc.Attr("", { "simulacao-online" }))
  end

  local tipo = el.attributes["tipo"] or "colonia"
  carrega(tipo)
  local attrs = ""
  for _, a in ipairs({ "valores", "controles", "tamanho", "modo", "inicial", "funcao", "k", "detalhe", "alfa", "beta",
    "rho", "delta", "formigas", "iteracoes", "semente", "grafico", "q", "csi" }) do
    if el.attributes[a] then
      attrs = attrs .. " data-" .. a .. '="' .. escape_html(el.attributes[a]) .. '"'
    end
  end
  local blocos = {}
  if #el.content > 0 then
    table.insert(blocos, pandoc.Div(el.content, pandoc.Attr("", { "simulador-legenda" })))
  end
  table.insert(blocos, pandoc.RawBlock("html",
    '<div class="sim-' .. escape_html(tipo) .. '"' .. attrs .. '></div>'))
  return pandoc.Div(blocos, pandoc.Attr(id, { "simulador-ed" }))
end

return {
  { Meta = meta },
  { traverse = "topdown", RawBlock = marca_capitulo, Div = div }
}
