# Depois de gerar os slides, copia para _site os recursos do livro. Os links simbólicos
# bastam para o Quarto achar os scripts incluídos nas páginas, mas ele não segue links de
# pastas nos resources, e os arquivos carregados depois não seriam copiados.
import glob
import os
import shutil

saida = os.environ.get("QUARTO_PROJECT_OUTPUT_DIR", "_site")
for pasta, padroes in {'xcc': ['cc.wasm', 'xcc-*.js', 'xcc-fs.json', 'xcc-editor.css', 'LICENSE-xcc'], 'simuladores': ['*.js', '*.css']}.items():
    destino = os.path.join(saida, pasta)
    os.makedirs(destino, exist_ok=True)
    for padrao in padroes:
        for arq in glob.glob(os.path.join("..", pasta, padrao)):
            shutil.copy2(arq, destino)
