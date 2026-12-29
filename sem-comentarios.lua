-- Tira das saídas os comentários HTML dos capítulos (<!-- Revisar: ... -->).
-- Sem isto, eles iriam para o código-fonte das páginas publicadas.
-- As marcas do próprio Quarto (<!-- quarto-file-metadata: ... -->) ficam: sem
-- elas, no PDF e no EPUB as partes viram capítulos e a numeração sai errada.
local function limpa(el)
  if el.format:match("^html") and el.text:match("^%s*<!%-%-.*%-%->%s*$")
     and not el.text:match("^%s*<!%-%-%[if")
     and not el.text:match("^%s*<!%-%-%s*quarto%-") then
    return {}
  end
end
return { { RawBlock = limpa, RawInline = limpa } }
