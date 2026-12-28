#!/usr/bin/env python3
"""Gera a capa: capa.html (fontes embutidas), PDF de impressão e PNGs.

Uso:  python3 gerar.py                 # capa para gráfica (160 x 230 mm)
      python3 gerar.py kdp [páginas]   # capa para o Amazon KDP (6,69" x 9,61")
      python3 gerar.py kdp largura=14.213
                                       # capa com a largura total (pol) que o
                                       # KDP informa no pré-visualizador

Verso, lombada e frente lado a lado; a frente tem um painel escuro com uma
ilustração do assunto do livro. Textos, cores e lombada ficam em capa.json; o
desenho, em ilustracao.py. Este arquivo não precisa mudar de um livro para outro.

Na versão KDP o número de páginas é lido de ../_kdp/impresso/*.pdf
se não for informado. A lombada é calculada para papel branco com miolo
preto e branco; se o KDP pedir outra largura, informe largura=...
"""
import base64, html, json, pathlib, re, subprocess, sys, tempfile

AQUI = pathlib.Path(__file__).resolve().parent
OUT = AQUI / "exportacao"
OUT.mkdir(exist_ok=True)


# ---------------- Fontes embutidas ----------------
FONTES = [
    ("EB Garamond", "normal", "/usr/share/fonts/woff/ebgaramond/EBGaramond12-Regular.woff", "woff"),
    ("EB Garamond", "italic", "/usr/share/fonts/woff/ebgaramond/EBGaramond12-Italic.woff", "woff"),
    ("EB Garamond SC", "normal", "/usr/share/fonts/woff/ebgaramond/EBGaramondSC12-Regular.woff", "woff"),
    ("DejaVu Sans Mono", "normal", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", "truetype"),
]
css = []
for fam, estilo, arq, fmt in FONTES:
    b64 = base64.b64encode(pathlib.Path(arq).read_bytes()).decode()
    mime = "font/woff" if fmt == "woff" else "font/ttf"
    css.append(f'@font-face{{font-family:"{fam}";font-style:{estilo};font-weight:400;'
               f'src:url(data:{mime};base64,{b64}) format("{fmt}");}}')

# ---------------- Dados do livro (capa.json) e ilustração (ilustracao.py) ----------------
DADOS = json.loads((AQUI / "capa.json").read_text(encoding="utf-8"))
LOMBADA = float(DADOS["lombada_mm"])
sys.dont_write_bytecode = True
sys.path.insert(0, str(AQUI))
import ilustracao

pagina = (AQUI / "capa-modelo.html").read_text(encoding="utf-8")
trocas = {
    "LOMBADA": f"{LOMBADA:g}",
    "TITULO": html.escape(DADOS["titulo"]),
    "TITULO_CAPA": DADOS["titulo_capa"],            # HTML: <br> onde a linha quebra
    "SUBTITULO_CAPA": DADOS["subtitulo_capa"],      # idem
    "TAMANHO_TITULO": str(DADOS["tamanho_titulo_mm"]),
    "AUTOR": html.escape(DADOS["autor"]),
    "AUTOR_LOMBADA": html.escape(DADOS["autor_lombada"]),
    "SINOPSE": "\n".join(f"      <p>{p}</p>" for p in DADOS["sinopse"]),
    "CODIGO": DADOS["codigo"],                      # HTML: <span class="k"> destaca palavras
    "SOBRE_TITULO": html.escape(DADOS["sobre_titulo"]),
    "SOBRE_AUTOR": DADOS["sobre_autor"],
}
trocas.update({k.upper(): v for k, v in DADOS["cores"].items()})
for k, v in trocas.items():
    pagina = pagina.replace(f"@@{k}@@", v)
faltam = sorted(set(re.findall(r"@@\w+@@", pagina)))
if faltam:
    sys.exit(f"capa.json não define: {', '.join(faltam)}")
pagina = (pagina.replace("/*FONTES*/", "\n".join(css))
                .replace("<!--ILUSTRACAO-->", "\n        ".join(ilustracao.desenha(DADOS["cores"]))))

# ---------------- Capa para o Amazon KDP ----------------
if len(sys.argv) > 1 and sys.argv[1] == "kdp":
    largura_kdp = None
    args = sys.argv[2:]
    for a in list(args):
        if a.startswith("largura="):
            largura_kdp = float(a.split("=", 1)[1])
            args.remove(a)
    if args:
        paginas = int(args[0])
    else:
        miolo = sorted((AQUI.parent / "_kdp" / "impresso").glob("*.pdf"))
        if not miolo:
            sys.exit("Informe o número de páginas: python3 gerar.py kdp <páginas>")
        info = subprocess.run(["pdfinfo", str(miolo[0])], capture_output=True, text=True).stdout
        paginas = int(re.search(r"Pages:\s+(\d+)", info).group(1))
    POL = 25.4
    larg_mm, alt_mm = 6.69 * POL, 9.61 * POL     # tamanho do livro no KDP
    sangria_mm = 0.125 * POL
    lombada_mm = paginas * 0.002252 * POL        # papel branco, miolo preto e branco
    if largura_kdp:                              # largura total dada pelo KDP
        lombada_mm = (largura_kdp - 2 * 6.69 - 2 * 0.125) * POL
    # O desenho foi feito para 160 mm de largura: amplia tudo na mesma escala.
    k = larg_mm / 160
    total_w = 2 * larg_mm + lombada_mm + 2 * sangria_mm
    total_h = alt_mm + 2 * sangria_mm
    extra = f"""
:root {{ --altura: {alt_mm / k:.3f}mm; --lombada: {lombada_mm / k:.3f}mm; --sangria: {sangria_mm / k:.3f}mm; }}
@page {{ size: {total_w:.3f}mm {total_h:.3f}mm; margin: 0; }}
.capa {{ transform: scale({k:.6f}); transform-origin: 0 0; }}
/* o KDP imprime o código de barras do ISBN no canto inferior direito do verso */
.verso .isbn {{ display: none; }}
"""
    pagina_kdp = re.sub(r"@page \{ size: [^;]*;", "@page {", pagina).replace("</style>", extra + "</style>")
    with tempfile.TemporaryDirectory() as tmp:
        arq = pathlib.Path(tmp) / "capa-kdp.html"
        arq.write_text(pagina_kdp)
        pdf = OUT / "kdp-capa-completa.pdf"
        subprocess.run(["google-chrome", "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                        f"--print-to-pdf={pdf}", arq.as_uri()], check=True, capture_output=True)
    # O Chrome arredonda o tamanho da página a 1/96"; o KDP confere a medida
    # exata, então a página é reescalada para o tamanho calculado.
    from pypdf import PdfReader, PdfWriter
    leitor = PdfReader(pdf)
    escritor = PdfWriter()
    for pg in leitor.pages:
        pg.scale_to(total_w / POL * 72, total_h / POL * 72)
        escritor.add_page(pg)
    with open(pdf, "wb") as f:
        escritor.write(f)
    print(f"{paginas} páginas, lombada {lombada_mm:.2f} mm; "
          f"capa {total_w / POL:.3f} x {total_h / POL:.3f} pol -> {pdf.name}")
    sys.exit()

(AQUI / "capa.html").write_text(pagina)

# ---------------- PDF de impressão (capa completa, com sangria) ----------------
pdf = OUT / "capa-completa-impressao.pdf"
subprocess.run(["google-chrome", "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                f"--print-to-pdf={pdf}", (AQUI / "capa.html").as_uri()],
               check=True, capture_output=True)

# ---------------- PNGs ----------------
DPI = 300
mm = lambda v: round(v / 25.4 * DPI)
# capa completa 300 dpi
subprocess.run(["pdftoppm", "-png", "-r", str(DPI), "-singlefile", str(pdf),
                str(OUT / "capa-completa-300dpi")], check=True)
# frente sem sangria (para e-book e divulgação): começa depois do verso e da lombada
x0 = 3 + 160 + LOMBADA
subprocess.run(["pdftoppm", "-png", "-r", str(DPI), "-singlefile",
                "-x", str(mm(x0)), "-y", str(mm(3)), "-W", str(mm(160)), "-H", str(mm(230)),
                str(pdf), str(OUT / "frente-300dpi")], check=True)
subprocess.run(["magick", str(OUT / "frente-300dpi.png"), "-resize", "1600x2300!",
                "-quality", "92", str(OUT / "ebook-capa-1600x2300.jpg")], check=True)
print("ok")
