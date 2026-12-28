-- =========================================================
-- Filtro: epub-valido.lua
--
-- Roda depois do Quarto (at: post-render) e só no EPUB. O Quarto repete
-- na moldura da figura (div) o texto alternativo e, nas subfiguras, o
-- identificador da imagem. O XHTML do EPUB não aceita alt em div nem id
-- repetido, e o epubcheck e as lojas acusam erro. O alt fica só na imagem,
-- e o id, só na moldura, que é o alvo das referências cruzadas.
-- O \dfrac vira <mfrac displaystyle="true">, que também não é aceito: é
-- trocado por \frac, um pouco menor dentro do texto. O mesmo vale para \tfrac.
-- Fórmula em título vai para o índice (nav.xhtml), que não declara MathML:
-- as de um só símbolo ($n$, $\xi$) viram texto em itálico.
-- =========================================================

if not quarto.doc.is_format("epub") then return {} end

local gregas = {["\\xi"] = "ξ"}

return {
  Math = function(m)
    if m.text:find("\\[dt]frac") then
      m.text = m.text:gsub("\\[dt]frac", "\\frac")
      return m
    end
  end,
  Header = function(h)
    return h:walk({
      Math = function(m)
        local t = gregas[m.text] or m.text:match("^%a$")
        if t then return pandoc.Emph(pandoc.Str(t)) end
      end,
    })
  end,
  Div = function(d)
    local alt, id = d.attributes["alt"], d.identifier
    d.attributes["alt"] = nil
    return d:walk({
      Image = function(img)
        if id ~= "" and img.identifier == id then img.identifier = "" end
        if alt and #img.caption == 0 and not img.attributes["alt"] then
          img.attributes["alt"] = alt
        end
        return img
      end,
    })
  end,
}
