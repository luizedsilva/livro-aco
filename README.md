# Inteligência de Bando — livro (Quarto)

Colônia de formigas e lógica paraconsistente, com códigos em C e Python.

Livro de Luiz Eduardo da Silva, Germano Lambert Torres e Luiz Eduardo Borges da Silva, feito em Quarto a partir da tese de doutorado do primeiro autor (Universidade Federal de Itajubá, 2012).
Os programas em C rodam na própria página; o apêndice C traz as versões em Python.

**Versão online:** <https://luizedsilva.github.io/livro-aco/>

## Comandos

```bash
quarto preview          # pré-visualização com recarga automática
quarto render --to html # gera o site em _book/
quarto render --to pdf  # gera o PDF (17 × 24 cm)
quarto render --to epub # gera o e-book
cd capa-livro-aco && python3 gerar.py   # gera a capa (precisa do google-chrome e do ImageMagick)
```

## Estrutura

| Parte | Capítulo | Base |
|---|---|---|
| Otimização e heurísticas | 1. Problemas de otimização | tese, seções 2.1, 5.1 e 6.1 |
|  | 2. Heurísticas e busca local | tese, seções 2.1.1 e 2.1.2 |
|  | 3. Das formigas ao algoritmo | tese, seção 2.2 |
| Otimização por colônia de formigas | 4. Ant System | tese, seções 2.3, 2.3.1, 2.3.2 e 4.2 |
|  | 5. Variantes da colônia de formigas | tese, seção 2.3.3 |
|  | 6. Convergência, parâmetros e experimentos | tese, seções 4.3, 4.3.1 e 4.3.2 |
|  | 7. Formigas no domínio contínuo | tese, seções 6.1, 6.3 e 6.3.1 |
| Lógica paraconsistente | 8. Contradição e lógicas não clássicas | tese, seções 3.1 a 3.3 e início da 3.4 |
|  | 9. Lógica paraconsistente anotada | tese, seções 3.4.1 a 3.4.4 |
|  | 10. Decidir com a lógica paraconsistente | tese, seções 3.4.5 e 3.4.6 |
| A formiga paraconsistente | 11. A formiga paraconsistente | tese, seções 4.1 a 4.3 |
|  | 12. Restabelecimento de redes elétricas | tese, capítulo 5 |
|  | 13. Despacho econômico de carga | tese, seções 6.2, 6.3.2 e 6.4 |
|  | 14. Modelar um problema novo | tese, capítulo 7, e material novo |

Apêndices: A, notação e parâmetros; B, respostas dos exercícios; C, programas em Python.

As figuras e as tabelas de experimentos são geradas pelos arquivos `chapters/images/cap*`, e as contas do apêndice B, pelos `respostas-cap*.c`.
O arquivo `cap12-rede201.txt`, com os dados da rede de 201 barras, não está no repositório: a rede foi adaptada de Ramírez-Rosado e Bernal-Agustín (1998), e falta confirmar se o arquivo pode ser distribuído. Sem ele, só o experimento e a figura dessa rede não podem ser refeitos; o livro é gerado normalmente.

## Programas em Python

Ficam em `python/`, um arquivo por capítulo, e o apêndice C os inclui direto de lá: edite só os arquivos `.py`.
As saídas são iguais às dos programas em C. Ao mudar um programa no capítulo, mude também o de Python.

## Simuladores

Feitos em JavaScript, em `simuladores/`; os atributos estão no cabeçalho de `simuladores.lua`.
Os algoritmos ficam em `aco-base.js`, separados do desenho.

| Tipo | Capítulos | O que mostra |
|---|---|---|
| `rota` | 2 | vizinho mais próximo e 2-opt |
| `ponte` | 3 | experimento da ponte dupla |
| `colonia` | 4, 5, 6 e 11 | caixeiro viajante com Ant System, MAX-MIN e formiga paraconsistente |
| `continuo` | 7 | arquivo de soluções e densidade do ACO contínuo |
| `quadrado` | 10 | diagnóstico no quadrado unitário |
| `cubo` | 10 | cubo unitário com a especialidade, em 3D |
| `rede` | 12 | restabelecimento de uma rede de distribuição, à mão ou com a colônia |
| `despacho` | 13 | despacho econômico com três geradores |
| `veiculos` | 14 | entregas com veículos de capacidade limitada, à mão ou com a colônia |

Trechos a escrever e a conferir estão marcados nos capítulos:

```bash
grep -nE "A escrever|Revisar" index.qmd chapters/*.qmd
```

## Publicação

O workflow `.github/workflows/publish.yml` gera o HTML e publica no GitHub Pages a cada push na `main`. O Pages precisa estar com Source: GitHub Actions.

## Licença

[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.pt-br). O uso comercial por terceiros não é permitido sem autorização. Veja [LICENSE](LICENSE).
