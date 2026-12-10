# Auditoria técnica e funcional — 2026-12-10

## Escopo e evidências

Base observada: main `8505bcea3cc8958e2980cb8cac5631d3289564b7`, árvore 277 arquivos, 39 módulos Python, 18 páginas HTML, 46 arquivos de testes Python, 20 CJS e 34 scripts. O commit anterior de integração `ba43f1477f0dcf9b39b246cfd8702b804e6fb867` difere da base exclusivamente em quatro arquivos Markdown de continuidade. Consulta ao conteúdo e logs oficiais do GitHub, não checkout integral: o ambiente local não conseguiu resolver github.com. Não houve inspeção visual interativa, execução integral local, auditoria de segurança externa nem validação profissional dos modelos. Esta rodada é uma revisão independente parcial com regressão ampla comprovada por CI anterior; não é certificação.

| Grupo | Evidência verificada |
| --- | --- |
| Unitários da base | [48528733299](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48528733299), quatro versões Python 3.10–3.13 aprovadas; log 3.13: 354 testes, 12,066 s. |
| Privacidade / pacote da base | [48528733426](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48528733426) e [48528733292](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48528733292), success. |
| Pages da base | [48528731338](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48528731338), success. Não equivale a revisão visual. |
| Navegador, commit ba43f14 | [48528291166](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48528291166), todos os passos success: 18 páginas, 90 casos de viewport (320/360/390/768/1280 px), 18 páginas com teste inicial de teclado e contraste, 417 séries, 63 categorias, 34 com e 29 sem preços, nenhuma exibição vazia nos casos auditados; 39.615 campos de perfis e 13.005 campos de correlação. Integração CSV/JSON, Conab, referência portátil, B3 sintético e integridade do acervo. |
| Dados, commit ba43f14 | [BCB/IBGE](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48528291134), [Conab](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48528291100) 12/12 jobs, [DERAL/IPCA](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48528291208), 38 séries DERAL/12.345 observações, 388 meses IPCA e gerador offline, [ANP](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48528291256) 12 inspeções + job combinado, todos success. Não implica direitos de redistribuição ou validação individual de toda observação na origem. |

Revisão estática: cabeçalhos das 18 páginas têm lang pt-BR, viewport e CSP default-src none; Mercado permite conexão self, as demais connect-src none. Foram lidas integralmente as outras 17 páginas para triagem automatizada de padrões e os primeiras 45 linhas de Mercado; os testes anteriores de Chromium cobrem seu comportamento. Não se infere ausência de XSS ou armazenamento a partir de busca textual. Revisados os módulos finance, investment, credit, debt_schedule, http, sidra, bcb, price_profile, seasonal_credit, cashflow, budget_io, market, market_intelligence, funções selecionadas de reporting/cli e os workflows de testes/navegador/publicação. Demais funções requerem revisão independente em profundidade. 

## Achados reproduzíveis e correções propostas nesta branch

| ID | Severidade | Achado | Correção |
| --- | --- | --- | --- |
| N01 | Média | Prestação com taxa zero usa precisão Decimal do chamador; 1000/3 sob prec=7 devolve 333,3333, ao contrário da política de 40 dígitos. | Mover divisão para contexto local. |
| N02 | Média, cenário extremo | Retorno composto com perda total seguida de ganho sintético 1e45% pode retornar 0% por cancelamento, em vez de -100%. | Tratar perda total como fator zero absorvente; ainda validar toda taxa posterior. |
| N03 | Média, cenário extremo | Taxa válida imediatamente acima de -100% pode arredondar rate/100 a -1 e causar DivisionByZero. | Somar 100 + taxa antes da divisão, preservando denominador. |
| N04 | Média | abs(Decimal) usa contexto do chamador; um fluxo acima do limite 1e24 pode arredondar para o limite com precisão baixa. | copy_abs() na validação. |

Reprodução local das expressões N01–N03 com Python Decimal e Fraction (não importação da biblioteca completa): 333,3333 vs 333,3333333333333333333333333333333333333; 0E+4 vs -100; DivisionByZero vs fator exato 1e44 (taxa -99 seguida de 42 noves decimais). N04 decorre do comportamento contextual de abs; novo teste verifica o contrato. Seis testes sintéticos adicionados em [test_numeric_boundaries.py](../tests/test_numeric_boundaries.py), incluindo 250 cenários moderados com oráculo racional. CI da nova branch deve confirmar todos; não marcar os testes como aprovados antes de consultar a execução do novo SHA.

## Prioridades seguintes

1. Mercado: 29 categorias sem histórico; resolver direitos de ANP/DERAL/B3 antes de distribuir; validar fonte, unidade, praça e frequência. Não misturar preço físico, ajuste futuro ou custo.
2. Conab: 622 abas em revisão no baseline documentado (não confundir com custos aceitos), ampliar culturas e leitores de pecuária, reconciliar camadas e unidades nativas.
3. Modelos: revisar contratos e limites Decimal em todo o pacote, cenários quase singulares, extremos da TIR, precisão de centavos, limites de iteração e recursos; comparar Python/JS nos domínios comuns. N01–N04 são correções pontuais, não prova de correção integral.
4. Interface: padronizar componentes compartilhados, evitar duplicação entre 18 documentos e relatórios; medir tamanho e tempo do Mercado (HTML 1.076.580 bytes). Avaliar extração gradual de componentes mantendo CSP e gerador offline; não refatorar massivamente sem benchmark/regressão.
5. Segurança: revisão profunda de entradas locais, dependências opcionais, CSP e cadeia de distribuição; testes de fuzzing de arquivos, navegador e limites. Publicação permanece manual.
6. Usabilidade: teclado completo, leitores de tela, zoom, Firefox/WebKit e dispositivos físicos; revisão técnica agronômica/financeira por domínio e piloto voluntário com dados sintéticos.

Não foram modificados dados reais, catálogo, UI, direitos, versão do pacote, fluxo de publicação ou main. Trabalhar em PR isolado; nenhuma publicação, merge ou autorização de licença implícita.
