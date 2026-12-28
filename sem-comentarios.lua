-- Tira das saídas os comentários HTML dos capítulos (<!-- Revisar: ... -->).
-- Sem isto, eles iriam para o código-fonte das páginas publicadas.
local function limpa(el)
  if el.format:match("^html") and el.text:match("^%s*<!%-%-.*%-%->%s*$")
     and not el.text:match("^%s*<!%-%-%[if") then
    return {}
  end
end
return { { RawBlock = limpa, RawInline = limpa } }
