# Testes e evidências — AgroFinBR

## 2026-12-29 · produtividade do leite sobre 35b3abe

- `node tests/test_browser_dashboard.cjs` · 28 territórios e 25 pares por
  território. Todos os 700 pares têm dados numéricos. Conferência por
  frações com as séries do Plano. Em 33 casos arredondar os dois níveis
  antes da variação mudaria o centésimo de ponto percentual. No Acre
  em 2005/06, +15,03% usando as quantidades originais.
- Chromium 156 · os 700 pares acessados pelos controles em 320 px.
  Cada contagem, média, variação e consulta da PPM 94 conferida.
  Minas Gerais, Brasil e Acre em 320, 768 e 1.280 px, dois períodos
  por local. 36 downloads em pares idênticos antes e após editar,
  18 impressões PDF de uma folha A4. Limpeza da seção e da URL após
  importar, restaurar e trocar de produto. Nenhum tráfego externo.
  Sem participantes ou dispositivos físicos.
- 509 testes Python 3.12, 19 suítes Node 24 e integração Chromium por
  loopback. 17 verificadores de paridade, privacidade, estabilidade,
  estrutura, histórico, sincronização e regressão nas 18 páginas em
  cinco larguras, navegação, contraste inicial e teclado.
- Pacote de avaliação com SHA-256
  `3009fa8d506f8ca4f0f24970fea243bca6a61a65452aa9ba3e5156b552af747f`.
  Uma execução concorrente excedeu o limite local de 5,5 s ao abrir
  Mercado. O mesmo teste do ZIP, sem alteração, passou nas 19 páginas
  em cinco larguras. Atalhos de teclado, seletor de anos e 26 simulações
  em nova aba conferidos. Reproduzir com `scripts/build_evaluation.py`
  e `--verify`. Nenhuma publicação.

## 2026-12-29 · atalhos de simulação sobre 5d0340b

- `node tests/test_browser_dashboard.cjs` · dos 22.819 pares, 20.354
  oferecem os dois anos, dois só o anterior e 2.463 nenhum. São 40.710
  atalhos, 21.448 referências distintas. Conferidos produto, território,
  ano, média e fragmento contra as séries e a validação do Plano. Fava
  PR e goiaba MA não permitem aplicar o ano de 2010. A importação e a
  demonstração não oferecem atalhos de origem histórica.
- Chromium 156 em 320 e 1.280 px · 26 aplicações por teclado, 56 linhas
  no comparador e 38 rótulos conferidos por frações. Melão RN em kg/ha,
  laranja SP em t/ha, soja PR em sc de 60 kg/ha e fava PR em kg/ha.
  Troca de período, cancelamento, outra aba sem acesso à original, foco
  ao voltar e campos preservados. Nenhum dado da propriedade na URL
  ou nos campos de preço, área e gasto da simulação. Sem tráfego externo.
- Python 3.12 · 509 testes. Node 24 · 19 suítes mais integração em
  Chromium local por loopback. 17 verificadores de paridade, estrutura,
  histórico, estabilidade, privacidade e sincronização. Regressão das
  18 páginas em cinco larguras, navegação, contraste inicial, teclado
  e Mercado offline. Sem validação por pessoas ou em aparelhos físicos.
- `PYTHONPATH=src python scripts/build_evaluation.py avaliacao.zip` e
  `--verify` com SHA-256
  `7bf456f7bd139475d39bdb0b8511dbb9b6cb1a471bfcf7763961ca33d76cbe74`.
  Verificação do ZIP no Chromium com 19 páginas incluindo ABRIR em
  cinco larguras, atalhos por teclado, períodos e simulação nas duas
  abas. Os sete exemplos da etapa anterior permaneceram inalterados.

## 2026-12-29 · relatório regional sobre d11b394

- Python 3.12 · 509 testes. Comparação independente com frações para
  22.819 relatórios, 131.314 indicadores e 393.862 números. Antes, 67
  divergências de nível e 77 de variação na apresentação. Alterar só o
  arredondamento deixava dez diferenças. Com produtos cruzados, nenhuma.
  Conferidos os três formatos da CLI em algodão AL, amendoim MA e melão PA.
- `PYTHONPATH=src python scripts/check_regional_parity.py` reproduz a
  consulta com as séries locais. Compara HTML Python, JSON reimportado
  e quadro offline em 393.942 células, inclusive 80 ausências. Sem rede.
  Em `node tests/test_browser_dashboard.cjs`, 22.819 HTMLs reconstruídos
  e verificados contra colunas originais, unidades e cálculos. O teste
  de valores não numéricos confundiu “Banana” com “NaN” na primeira
  execução. Delimitada a palavra, passaram todas as 19 suítes Node.
- 17 verificadores de paridade incluindo o regional, estrutura, privacidade,
  estabilidade, histórico, sincronização e integração em Chromium 156
  com loopback. 18 páginas em cinco larguras, navegação, teclado,
  contraste inicial, atalhos e Mercado offline. Downloads do relatório
  verificados também em `node tests/test_browser_csv_integration.cjs`.
- Laranja SP, leite MG, melão RN, bovinos Brasil e fava PR em 320, 390,
  768 e 1.280 px. 40 downloads em 20 pares idênticos, inclusive após
  preencher os campos disponíveis. 88 linhas de indicadores e 48 de
  originais. Cada impressão coube em uma folha A4 via Chromium. No
  melão, duas tabelas, sete cabeçalhos de coluna e nove de linha na
  árvore de acessibilidade em 320 e 768 px. Sem tráfego externo.
  São telas simuladas e impressão em PDF, sem participantes ou
  impressora física. [Roteiro](docs/usability.md).

## 2026-12-29 · integração regional sobre 8e03eef

- `node tests/test_browser_dashboard.cjs` percorreu 58.100 recortes
  (83 categorias, 28 territórios e 25 anos finais). 22.819 pares com
  indicador comum, seis parciais, 2.548 fora dos limites e 32.733 sem
  valor em comum. 131.314 indicadores e 131.260 variações. Conferência
  independente com frações, incluindo 159 empates de nível e 158 de
  variação. A conta com números de ponto flutuante antes da correção
  divergia em 13 percentuais a duas casas e mostrava 25 zeros negativos.
  O teste exige igualdade exata na apresentação. A tolerância numérica
  se limita à razão bruta, em que os fatores de escala se cancelam.
- `node tests/test_browser_csv_integration.cjs` em Chromium por loopback.
  O roteiro antigo ficava aguardando o novo diálogo. Foram exercitadas
  ambas as respostas, uma leitura atrasada seguida de outra seleção,
  digitação no intervalo, JSON inválido, restauração, unidade e foco.
  Fava PR em 2009/2010 tem apenas a coluna monetária em comum. Nenhuma
  área ou produtividade inventada. Algodão AL em 2013 mostra +228,13%.
- 507 testes Python, 19 suítes Node além da integração, 16 de paridade.
  Estrutura, privacidade, histórico, estabilidade e sincronização.
  Chromium nas 18 páginas em cinco larguras, navegação, contraste
  inicial, teclado e verificações dos arquivos de mercado sem conexão.
  Sem validação com pessoas ou em dispositivos físicos.

## 2026-12-29 · pares da PAM sobre 804e401

- 507 testes Python na execução final. Com `node tests/test_browser_dashboard.cjs`
  e as demais suítes, 19 verificações Node, 16 de paridade, histórico,
  privacidade, estabilidade, estrutura e sincronização. Chromium em loopback,
  18 páginas, cinco larguras, contraste inicial, teclado, importação JSON
  e Mercado offline sintético. Sem participantes ou aparelhos físicos.
- Conferência independente das séries locais de 2000 a 2012 em ordem inversa
  com respostas simuladas do SIDRA. Frações e Decimal com 72 dígitos.
  10.276 relatórios importados, 61.656 observações e 61.656 indicadores,
  28.865 variações definidas e 32.791 ausentes. Recusados os pares anteriores
  aos limites de 32 produtos em Python e JavaScript. JSONL derivado com
  SHA-256 `b83325680f69d8cdd26af833d7694b45bb544f60878fca110a7099ec85932239`.
- [Auditoria conectada](DATA_SOURCES.md#2026-12-29--comparações-estaduais-da-pam)
  em 12 lotes. As 163.215 células incluem 99.343 marcadores. O Painel
  aceitou 52.218 relatórios estaduais, inclusive com lacunas. Conferência
  adicional de seis valores por par em uva RS, laranja SP e café MG
  diretamente com os vetores. O auditor antigo começava melancia e melão
  em 2000. Corrigido o agrupamento por janela para todas as lavouras.

## 2026-12-29 · edição agrícola sobre 998eec8

- 506 testes Python, 19 suítes Node, 16 verificadores de paridade, histórico,
  sincronização, estabilidade, privacidade e estrutura. Chromium local em
  HTTP de loopback, 18 páginas em cinco larguras, teclado, contraste inicial
  e integração. Ajustados o total de unidades (72) e as 65 culturas adicionais.
  A revisão do leite já abre o aviso. O teste passou a exigir esse estado
  e os dois preços em vez de exigir o grupo fechado. Reexecução aprovada.
- [PAM](docs/regional.md#melancia-e-melão-desde-2001) · 4.200 células, 1.148
  novos rendimentos e 252 lacunas. Conferência independente de 12.600
  indicadores, 504 relatórios e 112 anos fora do intervalo. O verificador
  de histórico cobre 31.584 combinações de produto, território, indicador e janela.
  Em 320 e 1.280 px, oito percursos com as duas frutas em 2001 e 2025,
  arquivos reabertos, 200 linhas CSV, preço manual, ganho de R$ 250 em 1.000 kg
  e conciliação Python. Busca sem acento. Ano 2000 rejeitado.
- [Conab via Painel](docs/market.md#semanas-até-21-de-dezembro-de-2026) ·
  15 CSVs conferidos, 370 inclusões no Mercado. Plano com 1.510 chaves
  alteradas (1.148 rendimentos, 348 preços novos, 14 correções). Assinatura
  `ca73033687d66bbcffe23836b2feaf19e874859d80c8c2aaa0860e29c24a43b0`.
  Em 320, 390 e 1.280 px, recusar a revisão do leite no PR manteve a
  margem de R$ 81.707,04. Aceitar reduziu para R$ 76.907,04. Sem chamadas
  externas. Sete exemplos mantidos. Sem dispositivos físicos ou participantes.

## 2026-12-29 · relatório no Painel e pacote offline

Base `2c64731`. Passaram 502 testes Python, 19 suítes Node e 16 paridades,
auditoria de estrutura, privacidade, sincronização, histórico, benchmark,
geradores offline e regressão Chromium local em loopback nas 18 páginas,
cinco larguras, navegação, foco e contraste básico. Ensaios automatizados,
sem certificação de acessibilidade, dispositivo físico ou estudo com produtores.

- `node tests/test_browser_dashboard.cjs` examina 227 arquivos gerados em
  memória, 5.205 linhas mensais, períodos inválidos, origem e ausência de
  conteúdo ativo. `test_browser_csv_integration.cjs` baixa o relatório de
  novembro e o de saldos de 2007. Oráculo separado com as respostas oficiais
  do SGS e Decimal confirmou 434 resumos, 2.484 linhas de concessões e
  2.721 de saldos. Há 100 linhas sem base no ano anterior.
- Em Chromium 156, 12 recortes em 320, 390 e 1.280 px. Os 36 downloads
  por teclado produziram 36 PDFs de uma página A4, 747 linhas em 63
  tabelas e 42 regiões com rolagem e mês fixo. Sem tráfego externo.
  Repetido no Painel do ZIP. Conferência visual da página de novembro.
- `PYTHONPATH=src python scripts/build_evaluation.py avaliacao.zip` e
  `--verify avaliacao.zip`. SHA-256 do ZIP não comercial
  `5ee3b3358af06c28ae80f5ac44be6de4f3c0321d58f75ceb14a1b0ef135907cd`.
  Atalhos internos pelo teclado e 19 páginas em cinco larguras. Sete
  exemplos salvos e reabertos em seis larguras. Ida e volta Plano e
  Painel em nove recortes da PAM, incluindo uva e cacau em 1974 e
  laranja em 2001, a 320 e 1.280 px. HTML de novembro com SHA-256
  `1a09fa9321b39b9be84106cc81dd1bbf9227c14490b0a0ba7b711c0c8ee32323`.

## 2026-12-29 · revisão do BCB e integração com novembro

Base `07eeaeb`. Passaram 502 testes Python, 19 suítes Node, 16 paridades,
histórico, estrutura, privacidade, sincronização, benchmark e regressão
Chromium em loopback nas 18 páginas, cinco larguras, foco, contraste básico
e geradores offline. Conferência separada em cópia com a atualização.

- [426 observações oficiais](docs/credit.md#revisão-de-novembro-de-2026).
  Conferidos 178 períodos móveis e 356 intervalos SGS simulados a partir
  das respostas. O verificador rejeita os valores anteriores de outubro.
  `check_credit_parity.py` confere 229 CSVs com as bases integrais.
- No Painel, 681 seleções em três larguras, 8.163 linhas mensais,
  42 downloads idênticos byte a byte e 36 PDFs A4 com 423 linhas.
- Sobre a árvore integrada, os três CSVs de 12, 189 e 237 meses para
  outubro e novembro deram 18 relatórios Python em 320, 390 e 1.280 px.
  Os PDFs preservaram as 216 linhas. Sem requisição na leitura local.
  Os doze pares de novembro e os quatro indicadores coincidiram com o
  resultado do comando online de 29/12. Só a identificação da origem
  mudou. Sem teste em dispositivo físico.

## 2026-12-29 · janela de crédito, API, CLI e CSV

Sobre `31008d0`, 501 testes Python, 19 suítes Node e 16 paridades.
Regressão em Chromium local por loopback nas 18 páginas, cinco larguras,
teclado, contraste básico, atalhos e geradores offline. Verificadores de
estrutura, dados, privacidade, sincronização e benchmark. Sem ensaio com pessoas.

- `PYTHONPATH=src:tests python -m unittest test_credit_window test_credit_window_cli`
  em modo normal e otimizado. Doze casos, incluindo anos bissextos,
  datas futuras, 1.200 linhas, UTF-8 com BOM, arquivo inválido, saída
  vazia no erro, base zero e reexportação. Bloqueada a rede na leitura local.
- `PYTHONPATH=src python scripts/check_credit_parity.py` também com `-O`.
  Edição de 22/12 com 177 janelas, 14 anos civis, 15 períodos de julho a
  junho e 20 recortes anuais de saldo. Conferidos 228 CSVs gerados no Node.
- Chromium em 320, 390 e 1.280 px, oito cenários, 24 PDFs A4 e 288
  linhas. Teclado em 16 tabelas com rolagem. Os arquivos de 188 e 236
  meses reproduzem −14,10% e +0,27% em outubro naquela edição. Em
  fevereiro de 2012, só a série desde 2007 permite comparar o saldo.
  Verificados empates de ±0,005%, precisão 4 e ausência de tráfego externo.
- Consulta efetiva em 29/12 via `agrofinbr credit-year 2026 --end-month 11`.
  Total de concessões de 193.830 contra 232.756 e saldo de 546.591
  contra 556.061 milhões. A edição local testada acima termina em outubro.

## 2026-12-29 · retomada dos relatórios HTML

Base `aaeed74`. A árvore preservou o patch e os registros de 22/12,
com 489 testes Python aprovados, 19 suítes Node, 15 paridades, histórico,
privacidade, sincronização, benchmark e regressão Chromium por loopback em
18 páginas, cinco larguras, atalhos, contraste básico e geradores offline.
Confirmada a correspondência exata entre o patch testado e a árvore.
Reexecutados em 29/12 com Python 3.12 os 26 testes de
`PYTHONPATH=src:tests python -m unittest test_credit test_reconciliation`
e a verificação dos relatórios gerados.

- Reproduzidos os meses trocados ou repetidos, total e saldo inconsistentes
  e a participação indevida de 5,92% com precisão 4. Após a correção a
  participação é de 5,93% com precisões de 2, 3, 4 e 28 dígitos.
- Em Chromium, antes havia células em até 12 linhas a 320 px e título
  longo ultrapassando a página. Sete cenários em 320, 390 e 1.280 px.
  Revisados 21 PDFs, 342 linhas em 27 tabelas, 22 regiões com rolagem
  por teclado, foco e integridade dos valores, sem tráfego externo.
  Impressão simulada, sem dispositivo físico ou sessão com produtores.

## 2026-12-22 · anos adicionais na PAM 1613

Sobre `84e9aea`, passaram 487 testes Python, 19 suítes Node, 15 paridades,
verificadores de dados, estrutura, sincronização, privacidade, benchmark
e Chromium por loopback nas 18 páginas, cinco larguras, navegação, foco,
contraste básico e integração com os geradores locais.

- [12 respostas](docs/regional.md#lavouras-permanentes-antes-de-2002)
  reprocessadas célula a célula sem alteração dos sufixos. Conferência
  avulsa com Decimal de 72 dígitos e Node em 11.004 pares, 54.348
  indicadores e respectivas linhas CSV de 7.812 relatórios. Sem divergência.
- `test_browser_dashboard.cjs` cobre os 64.680 registros de valor agrícola
  e 73.261 indicadores nominais calculáveis. Quatro empates adicionais
  em R$/t. Entre as 67 culturas do guia, 32.562 referências aceitas e
  47.742 lacunas recusadas. `test_guide_versions.py` confirma 2.727
  acréscimos e detecta a perda de um deles ao reconstruir a edição anterior.
- `test_browser_csv_integration.cjs` confere a laranja no PR em 2001 e
  a remoção dos avisos específicos ao mudar para leite. Ida e volta entre
  Plano e Painel com uva e cacau em 1974 e laranja em 2001 a 320 e 1.280 px
  por teclado. Conferidos foco, unidades e preservação dos dados manuais
  nas seis passagens em Chromium. Sem teste humano.

## 2026-12-22 · séries de crédito no Painel

Sobre `d70a154`, passaram 485 testes Python, 19 suítes Node, 15 paridades,
privacidade, histórico, sincronização, benchmark, geradores offline e
regressão em Chromium por loopback nas 18 páginas, cinco larguras,
navegação, foco e contraste básico. Sem ensaio com pessoas.

- `test_credit_history.py` em modo normal e com `-O`. Reprocessamento
  das duas respostas oficiais após conferir os hashes. Coincidiram 424
  observações. O verificador recusa lacunas, mudanças de valores, datas,
  unidades, códigos e duplicação de meses. Não incorpora meses novos.
- `test_browser_dashboard.cjs` reconstrói todas as comparações e verifica
  os percentuais, os 236 meses e os CSVs. `test_browser_csv_integration.cjs`
  confere os quatro modos e três downloads. A primeira asserção contou
  modos em vez dos anos do seletor. Corrigida para verificar o controle
  de datas, mantendo a expectativa de 15 períodos julho–junho.
- Em Chromium a 320, 390 e 1.280 px, 678 seleções entre os quatro modos,
  8.124 linhas, 36 downloads e 30 PDFs A4. Oráculo Python com Decimal.
  O link direto deixava o painel fechado e, após abertura antecipada,
  o navegador removia o foco. O evento de carga corrigiu ambos. Rechecados
  acesso por fragmento, troca de fragmento, link sem acesso à aba de origem,
  retorno, seleção, foco e tabela aberta nas três larguras.

## 2026-12-17 · relatório HTML de crédito rural PF (`credit-year --html`)

Base `f6588f8`: todos os 4 workflows do GitHub Actions concluíram com
`success` ([Browser calculator checks](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/50122930179),
[Unit tests](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/50122929921),
[Build and validate distribution](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/50122929859) e
[Privacy and distribution safeguards](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/50122929942)).

Ambiente local (Windows, Python 3.13.7, `PYTHONUTF8=0`, sem `node` local):

- `PYTHONPATH=src python -m unittest discover -s tests`: **481 testes** executados
  em 40,45 s, **OK** (`test_credit.py` com 11/11 testes cobrindo
  `rural_credit_report_html` civil e `--crop-year`, `R$ mi`, concessões zero,
  baixa precisão `Decimal`, XSS/validação, CLI `--html [--title]` e subproccesso
  `PYTHONUTF8=0`).
- `PYTHONUTF8=0 python scripts/sync_interface.py`: `Shared interface checked on 18 pages` (exit 0).
- `python scripts/check_privacy.py`: `Privacy guard: 318 tracked text files checked.` (exit 0).
- `git diff --name-only -- docs/*.html`: vazio (18 páginas preservadas).
- Inspeção visual em Chromium headless: `credit_2025_26.html` (`1280×900` e
  `520×800`), `scripts/evaluation/ABRIR.html` (`1280×900`) e `docs/index.html`
  (`1280×900`) sem sobreposição ou recorte.
- **Não executado localmente**: `scripts/check_site_structure.py` e suítes `.cjs`
  (ausência de `node` neste ambiente; validar via GitHub Actions após o push).

## 2026-12-17 · relatório HTML de conciliação e compatibilidade Windows

Ambiente local: Windows, Python 3.13.7, `PYTHONUTF8=0`, `core.autocrlf=true`,
sem `node` instalado localmente. Sobre `integration/farm-planning` (base
`83da2f7`, após a entrega atual):

- `PYTHONPATH=src python -m unittest discover -s tests`: **480 testes** executados
  em 39,25 s, **OK** (`test_reconciliation.py` com 13/13 testes, incluindo
  `reconciliation_report_html`, legado de 10 argumentos, apenas repasses
  internos, baixa precisão `Decimal`, XSS/validação, `.warn` em
  `price_protection_report_html` e CLI `reconcile --html [--title]` sob
  `PYTHONUTF8=0`).
- `PYTHONUTF8=0 python scripts/sync_interface.py`: `Shared interface checked on 18 pages` (exit 0; antes da correção falhava em `atividades.html`).
- `PYTHONUTF8=0 PYTHONPATH=src python scripts/check_production_history.py`: exit 0 (antes da correção falhava com `UnicodeDecodeError` em `cp1252`).
- `python scripts/check_privacy.py`: `Privacy guard: 318 tracked text files checked.` (exit 0).
- `git diff --name-only -- docs/*.html`: vazio (18 páginas preservadas).
- `PYTHONPATH=src python scripts/build_evaluation.py avaliacao.zip` + `--verify`:
  `Created/Verified ZIP (SHA-256) e0ad0310ef34deabc4e02bfcacb4a7e888db31400140288f363a084738db077f`
  (gerado e verificado em diretório temporário fora do repositório; pode diferir
  de Linux por `core.autocrlf=true` nos arquivos `.md`/`.json` do checkout).
- Inspeção visual em Chromium headless (`1280×900` e `520×800`) de
  `reconciliation_report_html(reconcile(example()))`: cabeçalho, cards KPI,
  aviso `.warn` de `2026-11 (+R$ 58.000,00)`, legenda com amostra visual e
  gráfico de barras assinadas sem sobreposição.
- **Não executado localmente**: `scripts/check_site_structure.py` (invoca `node --check`)
  e as 19 suítes `tests/test_browser_*.cjs` / `scripts/sync_study_browser.cjs`
  (ausência de `node` neste ambiente; validar via GitHub Actions no push).

## 2026-12-17 · compatibilidade de Reconciliation e recuperação isolada

Em `fe115bc` a construção pública com os dez argumentos de `1adc77a`
lançava `TypeError`. Após a correção, os mesmos nomes e posições funcionam.
`tests/test_reconciliation.py` testa o resumo antigo, a ausência de eventos
em uma venda, séries mensais incompletas, a restauração do calendário e
um cenário só de repasses internos. Os 12 testes específicos passaram.
Os dois modelos coincidiram em 353 cenários, 70 unidades e doze meses.

Passaram 479 testes Python, 19 suítes Node, 15 paridades, sincronização,
privacidade, histórico, benchmark, geradores offline e a regressão do site
em Chromium por loopback em cinco larguras, teclado e contraste básico.
Nenhuma alteração nas páginas ou no conteúdo do ZIP.

Em uma cópia isolada de `git archive` de `fe115bc`, o verificador e
a regeneração sob Pacific/Kiritimati reproduziram o SHA-256 abaixo.
Passaram histórico, Painel e paridade do projeto. Os três testes de
continuidade exigem um checkout com Git e passaram no checkout original.

## 2026-12-17 · pacote de avaliação reproduzível

Sobre `2c25dd6`. Na árvore desta entrega com Python 3.12.14 e zlib 1.3.2,
o [pacote](docs/usability.md#conferir-o-pacote-de-avaliação) de 68 membros
teve SHA-256
`c7e12022a0b337688df2834276691de7ad3b3a6fc3b6ebbed7e16b9b02c114c7`.
Os próximos ajustes aos documentos incluídos também mudarão o hash.

- Antes, duas gerações de `2c25dd6` tinham os mesmos 68 conteúdos, porém
  horários internos diferentes em UTC e São Paulo. Em cópia isolada com
  o novo gerador e a nova página inicial, três gerações coincidiram
  integralmente em UTC, America/Sao_Paulo e Pacific/Kiritimati. Variaram
  data de modificação, permissões, umask e semente de hash. Só a página
  inicial mudou em conteúdo nesse ensaio que isolou o gerador.
- A verificação cruzada aceitou os três originais. Recusou um bit trocado,
  alteração da data interna, byte extra, truncamento e arquivo vazio.
  Os cinco casos retornaram código 2 sem alterar os arquivos. A criação
  também preservou o destino existente. Cobertura em `test_evaluation.py`.
- Chromium por loopback, 19 páginas do pacote em cinco larguras, 42
  ciclos de abertura, guarda e recarga dos sete exemplos em seis larguras,
  12 percursos entre o plano e as referências da PAM, atalhos para soja
  e leite com foco no ano e comparação em MG. Sem pedidos externos ou
  erros de JavaScript. Sem validação em dispositivos físicos.
- Passaram 478 testes Python, 19 suítes Node, 15 paridades, privacidade,
  sincronização, benchmark, histórico, geradores offline e regressão das
  18 páginas do site em cinco larguras, teclado e contraste básico.

## 2026-12-17 · produtividade do leite

Sobre `56a48be`, passaram 477 testes Python, 19 suítes Node, 15 paridades,
histórico, privacidade, sincronização, benchmark, geradores offline e
regressão Chromium por loopback em 18 páginas e cinco larguras, incluindo
navegação, foco e contraste básico. Sem ensaio com pessoas.

- `test_ppm_cows.py` verifica os 28 vetores e falhas deliberadas de valor,
  marcador, cobertura e território. Passou também com `python -O`.
  `test_browser_dashboard.cjs` cruzou os 1.435 pares válidos do guia com o
  Painel, inclusive CSV e endereços públicos. Verificou as 21 lacunas,
  o arredondamento de diferença negativa, vírgula decimal e entradas
  inválidas. Ensaio independente com `Decimal` em precisão 74, cinco
  casos por par, 7.175 comparações sem divergência, inclusive 10¹² L.
- `test_browser_csv_integration.cjs` verifica Brasil, MG, preservação de
  ano em SP, aviso em TO em 1987, comparação e troca de unidade. Mais nove
  percursos em Chromium a 320, 390 e 1.280 px, Brasil 2025, MG 1994 e TO
  1989. Abertura por teclado, foco, isolamento das abas, CSV e comparação.
- O primeiro PDF ocultava o resultado da fazenda junto dos controles.
  Após correção, 21 PDFs A4 preservaram a comparação válida com os campos
  informados. Editar litros, trocar o ano ou alterar as vacas invalidou
  o resultado. A tabela pública permaneceu íntegra.

## 2026-12-17 · PPM, poder de compra e impressão

Sobre `734107e`. Passaram 475 testes Python, 19 suítes Node, 15 paridades,
validador do histórico, benchmark, privacidade, geradores offline,
sincronização e Chromium por loopback nas 18 páginas em cinco larguras,
navegação, foco e contraste básico. Sem pesquisa com pessoas ou aparelhos.

- Oito respostas de [valor da produção](docs/regional.md#coleta-monetária-da-ppm-em-2026-12-17)
  reprocessadas localmente após conferir SHA-256, equivalência integral
  com 13.580 registros. Não houve nova coleta física. Testes permanentes
  em `test_pam_values.py` e `test_browser_dashboard.cjs` verificam escala,
  cobertura, marcadores, 12 empates nominais e um real, 21 razões zero e
  três denominadores zero. O navegador cobre os 3.304 recortes físicos,
  mudanças de indicador, inflação, tabela e download do leite.
- Oráculos adicionais em Python, `Fraction` sobre as respostas originais
  e IPCA mensal do Mercado confrontados com JS e CSV, 12.992 recortes e
  149.968 linhas. `Decimal` com precisão 80, 3.248 séries e 54.320 pontos.
  Antecipa-se erro ao arredondar o total de casulos em RN em 1995 antes
  de dividir por 1.200 kg. O correto são R$ 10,66/kg em reais de 2025.
- Em 320, 390 e 1.280 px passaram 48 CSVs e 1.272 linhas. Corrigidos o
  corte do rótulo de milheiro a 320 px e o eixo truncado na impressão A4
  a partir de tela larga. Após correção, 18 PDFs com leite, alevinos,
  ovos de codorna sem dados, lambari com um ano e duas métricas da soja.
  As 513 linhas coincidiram com as tabelas visíveis. Seleção presente
  mesmo sem gráfico e ano final visível em todos os gráficos.

## 2026-12-17 · preservação de rascunhos

Em `0781a1b` sem restauração do navegador, voltar de Proteção zerava as
linhas e limpava o lote nas três larguras. Após a correção, seis percursos
em Chromium por loopback, 320, 390 e 1.280 px, CCM e BGI. Enter abriu o
contrato certo. URL somente com o código, sem Referer e sem acesso à aba
de origem. Na volta, foco visível no atalho, próximo Tab no arquivo, taxa,
lote e demais campos intactos, CSV preservado ao limpar a edição.

`test_browser_project.cjs` cobre os oito atalhos e
`test_browser_csv_integration.cjs` cobre as trocas de unidade. Passaram
471 testes Python, 19 suítes Node, 15 paridades, sincronização, histórico,
privacidade, benchmark, geradores offline e regressão em Chromium nas 18
páginas em cinco larguras, com foco, navegação e contraste básico.
Sem ensaio com pessoas ou dispositivos físicos.

## 2026-12-17 · saldos com e sem futuros

Sobre `0b15b64`, mesmo ambiente da ficha anual. Passaram 471 testes Python,
19 suítes Node, 15 paridades, histórico, privacidade, sincronização,
benchmark, geradores offline e regressão em Chromium por loopback nas 18
páginas, cinco larguras, foco, navegação e contraste básico.

- `PYTHONPATH=src python scripts/check_project_parity.py` comparou 353
  cenários, 70 unidades, 12 saldos nos dois cenários, entradas, saídas,
  efeito acumulado e extratos CSV. `tests/test_reconciliation.py` cobre
  CLI, ordem, centavos, precisão reduzida e liquidação com resíduo zero.
- Ajustes opostos de R$ 5.000 em janeiro dão zero líquido. Mover a entrada
  para fevereiro causa falta de R$ 3.000 sem mudar os R$ 171.650 finais.
  Teste adicional com 192 linhas, 540 eventos e 12 fechamentos gerou os
  mesmos 40.496 bytes nos dois modelos.
- Chromium a 320, 390 e 1.280 px, 12 downloads iguais à CLI, navegação
  por teclado, troca de base, cópia anterior e restauração após impressão.
  A4 com doze meses e duas liquidações. Acrescentada ressalva de que o
  vínculo do lote não comprova posição aberta. Sem validação em aparelhos.
- ZIP da base `0b15b64` criado isoladamente, 68 entradas, 19 páginas a
  cinco larguras, 42 ciclos de abertura e recarga de sete exemplos e
  doze percursos PAM, sem requisição externa ou erro de JavaScript.

## 2026-12-17 · ficha anual e retomada

Árvore sobre `1adc77a`, Linux, Python 3.12.14, Node 24.22.3 e Chromium 156.
Recuperados os registros finais da execução iniciada antes da interrupção.
Passaram 468 testes Python, 19 suítes Node, 15 paridades, histórico,
sincronização, privacidade, benchmark, geradores offline e regressão
das 18 páginas por loopback em cinco larguras, teclado e contraste básico.
Uma execução anterior leu a página enquanto o texto de área e produção
mudava. A integração completa passou com o teste e o texto sincronizados.

- `node tests/test_browser_dashboard.cjs` repetido na retomada. As 67
  lavouras têm 29.835 referências comuns e 41.845 lacunas. Conferência
  dos hashes dos dois HTML com os registros de navegador. Doze percursos
  em 320 e 1.280 px com soja PR, algodão AM e canola RS. Aba independente,
  sem parâmetros privados. A referência aplicada sobrevive à consulta.
- `tests/test_browser_csv_integration.cjs` verifica ano escolhido,
  atribuição, retorno, zero, traço, anos anteriores a 1995 e foco no aviso.
  Repetição adicional no Chromium de seis referências inválidas em cada
  largura e mudança de fragmento durante edição. O aviso ficou a 12 px do
  topo, antes dos filtros. Sem teste em aparelho físico ou com produtores.

## 2026-12-17 · poder de compra anual

Árvore sobre `a524011`, no ambiente da etapa nominal. 468 testes Python,
19 suítes Node, 15 paridades, privacidade, sincronização, geradores offline,
benchmark e histórico local aprovados. Integração em Chromium por loopback
e regressão das 18 páginas em cinco larguras, teclado e contraste básico.

- `PYTHONPATH=src python scripts/check_production_history.py` recompõe
  31 somas de doze meses. Na primeira execução o validador rejeitou
  índices com uma casa decimal. Corrigida a leitura de zeros finais
  omitidos, preservando rejeição de precisão excessiva e meses faltantes.
  Conferência adicional das 23 médias e dos 23 fatores de 1995–2017 com
  a tabela A.2 do [Ipea](docs/regional.md#cálculo-e-limites).
- `node tests/test_browser_dashboard.cjs` reconstrói 69.514 resultados
  pelo IPCA mensal. Oráculo adicional com Decimal de 70 dígitos conferiu
  183.372 posições, inclusive lacunas e CSV. Girassol, RN, 2013 dá
  R$ 981,86/ha. Arredondar o total em reais antes daria R$ 981,87.
- 13.272 seleções corrigidas em 320 px, janelas completa e de cinco anos.
  Mais 28 downloads em 320 e 1.280 px comparando originais e índices,
  troca para produção física, foco, primeiros anos com zero, lacunas e
  períodos de ano único. Sem teste em dispositivo físico.

## 2026-12-17 · 79 categorias agrícolas em valores nominais

Árvore sobre `40bbc8b`, Linux, Python 3.12.14, Node 24.22.3 e Chromium
156. 466 testes Python, 19 suítes Node, 15 paridades, integração local
via loopback, duas gerações offline, sincronização, privacidade, histórico
e benchmark. Regressão das 18 páginas em cinco larguras, navegação, foco
e contraste básico. Sem teste com pessoas ou dispositivos físicos.

- `PYTHONPATH=src python scripts/check_production_history.py --online`
  aprovado. Nenhuma divergência com os dados incorporados. Conferência
  independente das [18 respostas](docs/regional.md#coleta-monetária-de-2026-12-17)
  e do cruzamento com as séries físicas. `tests/test_pam_values.py`
  verifica dimensões, unidades, períodos, marcadores, revisão e duplicação.
- `node tests/test_browser_dashboard.cjs` confere as 61.124 células,
  as duas razões por divisão com resto, 31 empates ao centavo por ha e
  17 por t, recortes, CSV e bloqueio de categorias não agrícolas.
  Integração cobre a troca entre ano sem valor e zero numérico.
- No primeiro teste a 320 px, o ano ocupou quatro linhas. Agora fica
  fixo à esquerda com o indicador escolhido ao lado. Leitura e teclado
  a 320, 390, 768 e 1.280 px, com rolagem horizontal contida. Varredura
  adicional de 26.544 seleções em Chromium. No período completo, 2.995
  gráficos, 723 com um só ponto e 2.918 séries vazias sem gráfico.
  Em 443 gráficos, os segmentos respeitaram as lacunas internas.

## 2026-12-17 · preço líquido por embalagem

Árvore sobre `be06418`, mesmo ambiente e regressão da etapa de vendas.
462 testes Python, 19 suítes Node, 15 paridades, geradores, privacidade,
sincronização, histórico, benchmark e as 18 páginas em cinco larguras,
teclado e contraste básico aprovados. Na primeira execução da integração
em Chromium por loopback, o teste leu o download anterior de mesmo nome.
Após separar os arquivos, a suíte integral passou, inclusive a cópia de
laranja com rendimento PAM e preço próprio sem referência da Conab.

- `PYTHONPATH=src python scripts/check_project_parity.py` confere 402
  conversões por Decimal em 67 lavouras. Em `tests/test_browser_project.cjs`
  há empates, limites, entradas inválidas e bloqueio de leite e corte.
- Checagem adicional independente com Decimal e frações, 1.443 casos
  incluindo 149 rejeições. No Chromium, as 67 lavouras a 320 px, tomate
  e laranja também a 390 e 1.280 px. Enter, rascunhos isolados, recusa
  e aplicação do preço. Conferido o recebimento de R$ 233.100 em Python.
  Sem testes com produtores ou aparelhos físicos.

## 2026-12-17 · várias vendas do mesmo plano

Árvore sobre `f7ab1b3`, mesmo ambiente e comandos da integração abaixo.
462 testes Python, 19 suítes Node, 15 paridades, dois geradores offline,
histórico, privacidade, sincronização e benchmark aprovados. Integração
em Chromium via loopback e regressão das 18 páginas em cinco larguras,
teclado e contraste básico. `scripts/check_project_parity.py` conferiu
350 cenários nas 70 unidades, todas as colunas dos 12 meses.

- `tests/test_browser_csv_integration.cjs` cobre soja e milho juntos,
  reenvio e edição, laranja em toneladas e um centavo distribuído em 12
  meses. Um único mês positivo não comprova escolha de mês único.
- Conferência adicional no Chromium a 320 px em sete planos, 69 atividades
  com o caixa original intacto ao repetir seus preços. Arquivos lidos em
  Python. Fazenda e laranja a 320, 390 e 1.280 px, saldos de R$ 169.500 e
  R$ 175.375. Trocar 2.000 × 60 por 4.000 × 30 exigiu confirmação e
  preservou cópia idêntica. Teste técnico, sem dispositivos físicos.

## 2026-12-17 · busca e integração de 67 lavouras

Sobre `e6e9fbd`, Linux, Python 3.12.14, Node 24.22.3 e Chromium 156.
Passaram 460 testes Python, 19 suítes Node, 15 paridades, integridade
do site, sincronização, privacidade, histórico e benchmark. Integração
e renderização das 18 páginas por loopback em cinco larguras, teclado,
navegação e contraste básico. Ambos os geradores offline verificados.
DERAL e IPCA reais, 38 séries e 389 índices, sem divergência.

- `PYTHONPATH=src python scripts/check_project_parity.py` reconstruiu
  71.680 pares de ano e local do Painel, 29.835 rendimentos e 41.845
  lacunas. Na década, 8.359 rendimentos e 10.401 lacunas em 1.876
  séries. Mais sete planos com as 67 culturas, 1.092 janelas, CSV de
  margens e rendimentos, cenário e caixa mensal.
- Antes de gravar a edição, oráculo Decimal separado a partir do Painel
  da base confirmou 18.062 inclusões, 23 empates, uma revisão de preço
  e zero exclusões. Conferidos os [15 CSVs](docs/market.md#preços-semanais-de-dezembro-de-2026)
  e as três edições. Chromium abriu uma cópia com milho de MG, preservou
  a cotação anterior no cancelamento e recalculou após confirmação.
- Playwright percorreu os 51 atalhos novos do Brasil em 2025, alternando
  320, 390 e 1280 px. Conferidos preço vazio, resultado, gravação e
  reabertura. Nas três larguras, busca, teclado, seis PDFs de algodão
  em caroço e tentativa de 11ª atividade sem alterar o plano. [Roteiro](docs/usability.md).
  Sem dispositivo físico ou pesquisa com participantes.

## 2026-12-15 · sete atalhos de avaliação

Árvore sobre `5f3c058`. No ambiente abaixo passaram 459 testes Python,
19 suítes Node, 15 paridades, estrutura, privacidade, sincronização,
histórico de produção, benchmark e ambos os geradores. Chromium local
com loopback, 18 páginas em cinco larguras, navegação, teclado, contraste
básico e integração. Verificados os sete resultados diretos, quatro
chaves inválidas e troca de fragmento sem perder a edição.

- `tests/test_evaluation.py` monta e confere o ZIP, os caminhos locais
  de HTML e Markdown, a correspondência de exemplos e os limites de
  inclusão. 68 arquivos, com 18 páginas e a entrada, sete planos, 31
  séries do CEPEA e seu índice, licença e documentos.
- Playwright leu do ZIP a entrada, o guia e os sete JSON em 320, 360, 390,
  768, 1280 e 1366 px. Os 42 atalhos por teclado levaram o foco ao
  resultado fictício. O resumo e as receitas coincidiram com a abertura
  por arquivo. As cópias baixadas conservaram os planos. Arroz e revenda
  gravam como zeros explícitos as duas quedas sem valor na origem.
- [Entrada](docs/usability.md#escolher-um-exemplo--2026-12-15) comparada
  visualmente à base em 320, 390 e 1280 px, sem rolagem horizontal.
  Tab nos 16 links e abertura do roteiro com Enter e Espaço. Sem avaliação
  com participantes ou leitor de tela e sem teste local por `file://`
  neste ambiente. O fluxo de CI usa arquivos locais diretamente.

## 2026-12-15 · custos por UF e ano

Árvore sobre `332761c`, ambiente e comandos das etapas abaixo. Aprovados
457 testes Python, 19 suítes Node, 15 paridades, estrutura, privacidade,
sincronização, histórico de produção, benchmark e dois geradores locais.
Chromium por loopback com 18 páginas, cinco larguras, navegação, foco,
contraste básico e integração. Em `tests/test_browser_csv_integration.cjs`
há casos sintéticos de troca cancelada, edição manual, arquivo inválido,
duas abas de mesma identidade com custos diferentes e CSV com duas
atividades em dois cenários.

- [Relatório de soja](docs/conab-costs-audit.md#identificação-das-abas-de-soja)
  em Playwright a 390 px. Conferidos nomes e contagens das 245 combinações
  de UF e ano, incluindo seleções gerais. Foram 1.192 aparições de 298
  abas. Alertas de identidade só nas quatro previstas e de período para
  cada ano diferente de 2025 com a PAM do PR aplicada.
- Em 320, 390 e 1366 px, filtros, seleção, teclado e reabertura de uma
  única aba salva, 12 saldos, margem e reserva inalterados. Seis resumos
  A4 de uma página com aviso de ano para 2022. Em 360 px, custo MT de
  2022 e preço PR de 07/12/2026 distintos na tela, no resumo e no CSV
  baixado. Editar o preço retirou a atribuição e o aviso de período.
- Em seis larguras de 320 a 1366 px, quatro novas culturas, 39 abas
  e 14 PDFs dos sete exemplos reconferidos. Altura do resultado integrado
  igual à base, 1.415 px em 390 e 953 px em 1280. Sem pesquisa com pessoas.
  [Roteiro](docs/usability.md). Relatórios originais apenas locais.

## 2026-12-15 · segunda edição do plano

Árvore sobre `fd7c485`, mesmo ambiente e comandos da etapa abaixo.
A primeira rodada detectou o mapeamento antigo em Comparar. Após
`python scripts/sync_interface.py --write` e
`node scripts/sync_study_browser.cjs --write`, passaram 457 testes Python,
19 suítes Node, 15 paridades, estrutura, sincronização, privacidade,
histórico de produção, benchmark e os dois geradores offline.

- [Edição das referências](ARCHITECTURE.md). Comparação integral com a
  anterior e cálculo independente em Decimal das 2.003 inclusões. Zero
  remoções e revisões. Repetir a geração das duas séries de vetores
  conservou o HTML. Paridade com 52 planos, 8.112 combinações de pagamentos
  e 2.746 rendimentos em dez anos, com 1.734 lacunas. Node conferiu
  todos os 9.320 preços e os respectivos limiares.
- `normalize_conab_costs.py`, `check_conab_tonne_report.py` e leitor de
  Custos com os três [originais](docs/conab-costs-audit.md#oleaginosas-no-plano-guiado),
  xlrd 2.0.1 e openpyxl 3.1.5. Reabertura das 39 abas aceitas no modelo,
  156 cruzamentos de cultura incompatível recusados e 14 de mamona
  em sacas de 50 kg fora das opções. Arquivos locais fora da CI comum.
- Integração Chromium com loopback, 18 páginas em cinco larguras, foco,
  contraste do corpo, navegação, 417 séries, 3.304 pares regionais, quatro
  atalhos PAM e dez de laranja geral. O gerador DERAL/IPCA passou também
  com as fontes reais, 12.345 pontos e 389 índices idênticos aos do Mercado.
- Playwright em 320, 360, 390, 768, 1280 e 1366 px. Confirmados entrada por
  teclado, seleção, gravação e reabertura das quatro culturas. Em 390 px
  conferidas as 39 abas na tela sem alterar a margem. Verificados 14 PDFs
  dos sete exemplos, resumos de uma página. Sem aparelhos físicos ou
  avaliação com participantes. [Valores para conferir](docs/usability.md).

## 2026-12-15 · metas de rendimento

Árvore sobre `d1db36d`, Linux, Python 3.12.14, Node 24.22.3 e Chromium 156.
Passaram 456 testes em `PYTHONPATH=src python -m unittest discover -s tests`,
19 suítes Node, os 15 `scripts/check_*_parity.py`, estrutura, privacidade,
sincronização, histórico de produção e benchmark do fluxo do navegador.

- `PYTHONPATH=src python scripts/check_project_parity.py` reconstituiu
  a janela do Painel com Decimal, verificou 336 séries, 2.310 rendimentos,
  1.050 lacunas, igualdade e um centésimo acima. A suíte Node conferiu
  espécies de café, preço simulado zero, CSV e entradas inválidas.
- O navegador local direto excedeu o tempo para inicializar o depurador.
  Este Chromium bloqueia `file://`. Com adaptador temporário de loopback
  passaram `check_browser_smoke.py` e `test_browser_csv_integration.cjs`,
  18 páginas, cinco larguras, foco, navegação, contraste do corpo, 417
  séries, 3.304 combinações do IBGE, troca de UF, CSV e ambos os geradores.
  Playwright adicional em seis larguras de 320 a 1366 px, teclado e
  invalidação. Doze PDFs A4 dos seis exemplos, resumos de uma página e
  dados anuais na impressão completa. [Roteiro](docs/usability.md).
- Na base, [execução 49538696543](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/49538696543)
  parou em HTTP 403 no SIDRA após ler o DERAL. Localmente,
  `PYTHONPATH=src python scripts/inspect_deral_history.py` leu 12.345
  observações em 38 séries e os 389 meses do IPCA de jul/1994 a nov/2026.
  Os índices coincidem com `PUBLIC_IPCA`. Após timeout do renderizador
  direto, a repetição com o gerador real e Playwright em loopback passou
  também na abertura do HTML. O resultado local não altera a falha remota.
  Sem teste em celular físico ou com participantes.

## 2026-12-15 · três XLS do Paraná

Base `3b290b4`. Mesmo ambiente e loopback abaixo. Passaram 456 testes
Python, 19 suítes Node, 15 verificadores de paridade, os dois geradores
offline, estrutura, sincronização, privacidade e histórico de produção.
Integração nas 18 páginas em cinco larguras, teclado e contraste do corpo.

- [Comparação dos originais](docs/deral-pr.md) com xlrd 2.0.1 e o modelo
  JS. Os 1.493 pontos coincidiram nas datas, valores, níveis, unidades e
  CSV nominal relido no Python. Verificados seis pontos em comum e
  vinte ausências. Casos sintéticos incluem RK, MULRK, NUMBER, marcador,
  corte, fragmentação, conflito, massa e caixa e hash incorreto com
  tamanho igual. Repetida a conferência Prohort de 15.818 pontos.
- Playwright em 390 px percorreu todas as 31 séries com os arquivos reais.
  A restauração geral ficava em outra seção. Após incluir remoção
  independente, repetidas abertura, rejeição atômica, ordem inversa,
  leitura duplicada, fonte, filtros, comparação por nível, CSV nominal
  em modo real, remoção e restauração em seis larguras de 320 a 1366 px.
  A CI comum usa dados sintéticos para este leitor. Não há teste em
  aparelho físico.

## 2026-12-15 · parcelas no orçamento

Base `ccd43c2`, mesmo ambiente e loopback abaixo. Passaram 455 testes
Python, 19 suítes Node, 15 paridades, estrutura, sincronização, privacidade,
histórico de produção e a integração nas 18 páginas em cinco larguras.

- `PYTHONPATH=src python scripts/check_project_parity.py` conferiu 7.800
  combinações de início, prazo e cenário em 50 planos. Decimal reaplica
  o teto em cada mês e testa um centavo a mais. Para trechos já abaixo
  da reserva confere teto zero e primeiro maior déficit. Teste Node
  adicional para faturas e rejeição de prazos que passam do último mês.
- Chromium conferiu entrada, correção de erro, CSV e impressão. Em seis
  larguras, Playwright validou teclado e invalidação. Em 390 px a seção
  recolhida levou o resultado integrado de 1.362 a 1.415 px, sem retirar
  os dois cenários da primeira tela. Doze PDFs dos seis exemplos, resumos
  de uma página. Repetido o teste de seis larguras após ampliar o campo
  de valor no celular. Falta observação com usuários.

## 2026-12-15 · atacado das Ceasas

Árvore local sobre `691356c`, mesmo ambiente e adaptador de loopback
descritos abaixo. Passaram 455 testes Python, 19 suítes Node de modelos
e referências, 15 verificações de paridade, sincronização de interface
e Comparar, estrutura, privacidade e histórico de produção sem rede.
Integração Chromium nas 18 páginas em cinco larguras, teclado, contraste
do corpo, 417 séries, 3.304 combinações do IBGE e dois geradores locais.

- Com o [original autorizado](docs/market.md#atacado-nas-ceasas),
  `PYTHONPATH=src python scripts/check_prohort.py precos_diarios_20261214_115639.csv`
  compara os dados lidos de forma independente em Python com o modelo JS
  e a reimportação nominal em Python. Passaram 48 produtos, 1.464 séries
  e 15.818 observações. A execução padrão usa apenas casos sintéticos.
- Playwright em 390 px percorreu todas as séries, incluindo 172 com um
  ponto, e conferiu contagens, ausência de tendência indevida e bloqueios
  de custo, transferência e relações de troca. Em 320, 360, 390, 768,
  1280 e 1366 px, passaram foco por teclado, importação repetida, arquivo
  alterado com seleção preservada, filtros, download nominal por unidade
  e restauração. Sem envio do arquivo. Sem teste em aparelho físico.

## 2026-12-15 · quando reforçar o caixa

Árvore local sobre `bc2de46`, mesmo ambiente e adaptador de loopback
descritos abaixo. Passaram 454 testes Python, 19 suítes Node, os 15
verificadores de paridade, sincronização de interface e Comparar,
estrutura, privacidade e `check_production_history.py` sem rede.

- `PYTHONPATH=src python scripts/check_project_parity.py` comparou as 13
  datas de 50 planos na previsão e na simulação, além das conferências
  com faturas, viradas, contratos e entregas anteriores. Mínimos sobre
  saldos reconstruídos em Decimal, incluindo uma abertura um centavo
  abaixo da reserva. `node tests/test_browser_project.cjs` verificou
  saldo repetido, recuperação, igualdade com a reserva, calendário
  ausente, garantia, colunas, datas e alternativas do CSV.
- Integração Chromium com as 18 páginas em cinco larguras, foco,
  contraste do corpo, atalhos, dois geradores offline, 417 séries e
  3.304 combinações regionais. No [exemplo](docs/usability.md), quatro
  reforços em duas alternativas e CSV de 26 linhas de dados. O relatório
  distingue R$ 11.200 adicionais do total simulado de R$ 37.000.
- Em seis larguras, repetidos teclado, edição, impressão nativa e
  restauração. Gerados os 12 PDFs dos seis planos, resumos de uma página
  em A4. O resultado integrado cresceu 105 px a 390 px em relação a
  `bc2de46` e permaneceu 2.883 px menor que em `7accff2`. Sem validação
  com pessoas, datas diárias ou custos de um crédito adicional.

## 2026-12-15 · resumo e impressão do guia

Árvore local sobre `7accff2`, Linux, Python 3.12.14, Node 24.22.3,
Chromium 156. [Medições e roteiro](docs/usability.md).

- Na primeira revisão da interface passaram 454 testes com
  `PYTHONPATH=src python -m unittest discover -s tests`, 19 suítes Node
  de modelos e referências e 15 verificadores `scripts/check_*_parity.py`,
  incluindo 49 planos com conferência independente. Sem mudança de motor.
- Após ajustar a impressão nativa e os atalhos, repetida a integração
  de `tests/test_browser_csv_integration.cjs`. A inicialização local direta
  excedeu o tempo e a segunda tentativa encontrou bloqueio administrativo
  de `file://`. Adaptador temporário para servir apenas o HTML de teste
  em loopback. Abertura de arquivos, cálculos, downloads, V1–V10, 417
  séries, 3.304 pares regionais, 18 páginas em cinco larguras, teclado,
  contraste do corpo e os dois geradores offline passaram. Conferir
  `file://` nos [checks da revisão](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).
- Playwright com respostas locais em 320, 360, 390, 768, 1280 e 1366 px.
  Conferidos os dois cenários na primeira tela do exemplo integrado,
  Enter e Espaço nas seções, invalidação ao editar e PDF pelo navegador
  com restauração das seções. Para os seis exemplos, verificados também
  os dois botões de impressão, texto e identificação fictícia em 12 PDFs
  A4, cada resumo com uma página. Sem teste com usuários ou impressora física.

## 2026-12-14 · da série regional à reserva de caixa

Árvore local sobre `936f475` do [PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).
Python 3.12, Node 24, Chromium em Linux. O SHA da entrega está em
`git log -1`. Não atribuir a ele checks de outra revisão.

- 454 testes por `PYTHONPATH=src python -m unittest discover -s tests`,
  19 suítes Node fora da integração, 15 verificadores de paridade,
  estrutura, sincronização, conferência de produção e privacidade.
  Em `check_project_parity.py`, 49 planos, incluindo o [integrado](docs/usability.md),
  passaram pela comparação com Decimal, orçamento econômico e busca
  binária da produtividade mínima. Conferidos CSV, cenários, saldos e
  garantias. A comparação do projeto verificou 14.606 campos em 66 casos.
- Conferidas PPM 74 e 94, 28 séries de cada e 1.435 quocientes em
  Decimal. A chamada online direcionada a `check_dairy` confirmou a 94
  pelo SIDRA. Sem nova coleta integral do BCB ou dos preços. Recontagem
  dos 13 relatórios locais de custos manteve 1.095 abas aceitas,
  639 em revisão e 13 índices. Nenhuma aba restrita incluída.
- Chromium com rede externa bloqueada, roteamento local por loopback
  para reproduzir `test_browser_csv_integration.cjs` neste ambiente.
  Verificadas 18 páginas em 320, 360, 390, 768 e 1280 px, controles
  rotulados, foco inicial, atalhos, contraste do corpo e largura.
  Conferidos 417 gráficos de preço e 3.304 combinações do IBGE.
  Nove percursos em quatro larguras. Não houve ensaio com pessoas,
  leitor de tela, dispositivo físico ou outros navegadores.
- Teste adicional a 320, 390, 768 e 1366 px. Mercado → soja PR →
  rendimento PAM → 10 ha a R$ 8.400/ha. No relatório local de soja
  foram oferecidas 74 opções do PR. A margem continuou R$ 1.307,04
  após comparar custos. Sete datas em 54 semanas. Testado também o
  atalho integrado e uma UF inválida.
- Em cópias temporárias, preço revisado de 140,40 para 145,00, retirada
  do rendimento e depois da série estadual. V1 e V10 preservaram os
  valores ao abrir e salvar. Recusar conservou o preço e aceitar
  recalculou. No exemplo V10 o cenário vazio é salvo como duas quedas
  de 0%. Testes permanentes rejeitam histórico truncado, preço adulterado
  e alteração sem edição. O teste de links passou a verificar a chave
  do Mercado contra o guia, pois ela não é um ID da página.
- ZIP descompactado e conferido com `python -m zipfile -t`. Abertura
  pelo atalho, seis JSON, arquivos históricos CEPEA e download do CSV.
  Seis resumos A4 de uma página via Chromium com impressão capturada
  em PDF. Conferência visual do resumo integrado e comparação com CSV.
  Impressora física e seletor nativo de PDF não testados.

### Medição local antes e depois

Em 390 × 855 px, 15 pares alternados após três de aquecimento, usando
a mesma página original de `936f475` e a revisada, sem rede externa.
Medianas de `domContentLoadedEventEnd − responseEnd` de 30,5 para
25,8 ms. Clique programático em **Testar exemplo** até ler a altura do
resultado de 15,5 para 15,8 ms. Altura de 5.060 para 5.383 px. HTML
do projeto de 503.561 para 542.084 bytes e Mercado de 1.102.828 para
1.103.657. O guia decodifica PAM por atividade e região e abre a lista
de semanas sob demanda. Os tempos variam com a máquina. O novo resumo
e os indicadores aumentaram a rolagem. O formulário inicial do guia
manteve zero campos expostos a 390 px antes de escolher a atividade.

## 2026-12-14 · preços semanais sobre bcb47bb

Árvore local do [PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks)
em Linux, Python 3.12, Node 24 e Chromium. Ver `git log -1` para o SHA.

- Recoleta com `scripts/review_market_sources.py` para os 15 produtos
  aceitos do Painel. Leitura separada com csv e Decimal dos arquivos
  originais conferiu hashes, datas e preços dos 9.853 pontos aceitos,
  108 retidos, 151 novos e [uma revisão](docs/market.md#preços-semanais-de-dezembro-de-2026).
  Conferidos também os 8.408 valores derivados, incluindo 1.676 conversões
  de kg para t. Não houve nova coleta de boletins, ovos ou custos.
- `PYTHONPATH=src python -m unittest discover -s tests` passou 453 testes.
  Passaram 19 suítes Node, 15 scripts de paridade, sincronização,
  estrutura e privacidade. `scripts/check_production_history.py` passou.
  O teste do guia confrontou 8.808 preços com o Mercado, inclusive no
  limite e um centavo acima. Leitura de referências antigas e recusa
  de data, fonte ou preço incompatíveis. CSV nominal das 417 séries.
- Na primeira integração, trocar a base após preencher o custo abriu
  uma confirmação e interrompeu o teste. O ensaio agora escolhe a
  unidade antes do valor e testa cancelar a troca sem perder o resultado.
  A regressão Chromium via loopback passou nas 18 páginas em cinco
  larguras, com navegação, teclado e contraste básicos e Mercado offline.
- Playwright em 320, 390, 768 e 1.366 px conferiu soja PR, sorgo GO,
  leite MG, mandioca AC, feijão PR e cana SP, cancelamento, restauração
  e CSV. Nove jornadas anteriores passaram. O ZIP produzido por
  `scripts/build_evaluation.py` passou em `python -m zipfile -t`.
  A 360 px sem rede externa abriram os cinco exemplos extraídos e os
  produtos do arquivo CEPEA. A exportação de **soja-pr** preservou
  o preço, a semana e a fonte. Sem validação com pessoas ou aparelho físico.

## 2026-12-13 · margens e referências sobre 482c26b

Árvore local da [revisão #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks)
em Linux, Python 3.12.14, Node 24.22.3 e Chromium 156. Recuperar o
commit com `git log -1`. Ver [cenário reproduzível](docs/usability.md).

- `PYTHONPATH=src python -m unittest discover -s tests` passou 453 testes.
  Passaram 19 suítes Node, 15 scripts de paridade, estrutura, privacidade
  e sincronização. A primeira verificação detectou código do guia
  dentro do trecho compartilhado com Estudos. Após isolar as funções,
  o modelo de Estudos permaneceu inalterado e a verificação passou.
- `scripts/check_project_parity.py` recalculou em Decimal os 48 planos,
  incluindo margem percentual, escala, caixa por atividade até o primeiro
  mínimo e leitura do CSV. `tests/test_browser_project.cjs` confere
  empate, volume nulo, margem negativa e as 400 cotações no limite e
  um centavo acima. `scripts/check_production_history.py` passou offline.
- Integração Chromium via loopback em razão da política local de arquivos.
  Verificadas 18 páginas em cinco larguras, teclado e contraste básicos,
  417 séries, 3.304 pares do IBGE, Mercado offline e download da comparação.
  Playwright em 320, 390, 768 e 1.366 px confirmou a falha anterior de
  consulta, preservação após correção, aviso de UFs distintas, reabertura,
  diferença de produtividade e visibilidade da comparação em modo impressão.
  As nove jornadas anteriores passaram nas quatro larguras.
- `scripts/build_evaluation.py` e `python -m zipfile -t` passaram.
  Chromium a 360 px sem rede externa abriu os quatro exemplos extraídos,
  baixou o CSV de **fazenda** e carregou os produtos do arquivo CEPEA.
  Sem teste em dispositivo físico ou com participantes.

## 2026-12-13 · alimentação e caixa sobre 2e6a513

Árvore local do [PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks)
em Linux, Python 3.12.14, Node 24.22.3 e Chromium 156.
O novo SHA pode ser obtido com `git log -1`.

- `PYTHONPATH=src python -m unittest discover -s tests` passou 453 testes.
  Passaram as 19 suítes Node, 15 scripts de paridade, estrutura, privacidade
  e sincronização. Em `scripts/check_project_parity.py`, 48 planos com
  oráculo Decimal incluem 24 altas de alimentação. Conferidos saldos,
  reserva e preço mínimo com volume parcial ou nulo. Em
  `scripts/check_core_parity.py`, 300 cenários de corte e leite com
  frações exatas verificam o preço suficiente e o centavo imediatamente
  inferior, deduções, limites de alimentação e casos sem denominador.
- `python scripts/inspect_conab_dairy.py arquivo.xls --output revisao.json`
  em 12 originais (xlrd 2.0.2). As 222 disposições e reconciliações
  aritméticas foram comparadas com a base. Nenhuma mudou. Novas
  verificações de identidade em [leite](docs/conab-costs-audit.md#leite-estadual).
- Suíte Chromium de integração via loopback pelo bloqueio local de
  `file://`. 18 páginas, cinco larguras, teclado básico, 417 séries,
  3.304 pares IBGE, Mercado offline e cópia guiada. Playwright em
  320, 390, 768 e 1.366 px com conexão externa bloqueada confirmou
  [os saldos do exemplo](docs/usability.md), a reabertura do cenário,
  a diferença entre campo vazio e zero e o foco após erro. Leite
  detalhado com preço mínimo de R$ 2,04 e de R$ 2,14 com alta de 10%.
  As nove jornadas anteriores passaram. Sem validação com pessoas.

## 2026-12-13 · custos e séries estaduais sobre 18c2c49

Árvore local de `integration/farm-planning`, Linux, Python 3.12.14,
Node 24.22.3 e Chromium 156. Para o novo SHA ver `git log -1` e
[execuções do PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).

- Passaram `PYTHONPATH=src python -m unittest discover -s tests` (450),
  19 suítes Node, 15 scripts de paridade, sincronização de interface e
  estudo, estrutura e privacidade. Itens e custo único coincidem nos
  dois modos das 14 atividades. Testados valores vazios, divergências de
  centavos, troca de cultura, status retido e arredondamento decimal.
- `PYTHONPATH=src python scripts/check_production_history.py --online`
  passou após o 503 da etapa anterior. BCB e SIDRA iguais aos históricos
  incorporados (188 meses e 202.132 células). Os 400 preços do guia
  foram confrontados com a base local de Mercado.
- [Conversão do Incaper](docs/market.md#boletins-do-espírito-santo)
  com Poppler 25.03.0. Segunda extração com PyMuPDF 1.26.6, por posição
  vertical e última coluna, usando o mesmo mapa de produtos. As 1.551
  observações e 14 ausências conferem nas 67 edições. Verificação local
  fora da CI. O gerador offline DERAL aceitou 12.345 observações.
- Em 13 relatórios locais da Conab a leitura, seleção e reabertura
  individual no modelo do guia aceitaram 1.056 de 1.095 abas liberadas.
  Excluídas 9 de canola, 21 de girassol e 9 de mamona por falta de
  atividade equivalente. Sem alteração das 639 retidas. Em Chromium,
  comparadas opções de milho de segunda safra (203 abas) com reabertura.
- `tests/test_browser_csv_integration.cjs` reproduzida via loopback por
  bloqueio local de `file://`. Passaram 18 páginas em 320, 360, 390,
  768 e 1.280 px, teclado básico, 417 séries e 3.304 pares IBGE.
  Playwright em 320, 390, 768 e 1.366 px confirmou a edição de arroz
  descrita no [roteiro](docs/usability.md) e a seleção de chuchu ao
  importar várias séries. Antes aparecia banana. As nove jornadas
  anteriores passaram com arquivos de teste separados após colisão de
  nomes temporários entre duas execuções. ZIP extraído com conexão
  bloqueada, quatro exemplos e 24 produtos CEPEA em 360 px. Não houve
  teste com pessoas ou certificação de acessibilidade.

## 2026-12-13 · avaliação integrada sobre cb2453b

Linux, Python 3.12.14, Node 24.22.3 e Chromium 156. Vincule o commit
desta seção aos [checks do PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).
A matriz abaixo corresponde à árvore local da revisão, sem pressupor CI.

- `PYTHONPATH=src python -m unittest discover -s tests` passou 446
  testes após corrigir o escopo dos cabeçalhos de crédito detectado
  na primeira rodada. Sincronização de interface e estudo, estrutura
  das 18 páginas, privacidade, 19 suítes Node de modelos e referências
  e os 15 scripts `scripts/check_*_parity.py` passaram.
- `PYTHONPATH=src python scripts/check_production_history.py` passou.
  O modo `--online` parou em HTTP 503 ao repetir o SGS. A reprodução
  com as respostas já coletadas (28 SIDRA e duas SGS) passou, inclusive
  a comparação com as 193.760 células anteriores. Conferimos os 29
  períodos completos com as rotinas Python de crédito sobre as respostas
  originais e os resultados recentes no Node. O gerador DERAL também
  aceitou a amostra real local de 12.345 registros, sem redistribuição.
- A suíte `tests/test_browser_csv_integration.cjs` foi reproduzida com
  os arquivos em loopback porque a política deste Chromium bloqueia
  navegação direta `file://`. Passaram 18 páginas em 320, 360, 390,
  768 e 1.280 px, teclado básico, 417 séries, 63 produtos e 3.304 pares
  IBGE. A suíte no repositório usa os arquivos locais diretamente e
  inclui o Mercado incorporado à demonstração com conexão bloqueada.
- Playwright, jornadas sintéticas em 320, 390, 768 e 1.366 px. Nove
  fluxos anteriores de produção, caixa, consultoria, crédito e proteção.
  Também conferidos o arroz do Painel ao guia, a reabertura com as duas
  origens, o CSV de 188 meses, a sensibilidade alimentar nos três modos
  e a limpeza do custo ao mudar de série. No ZIP extraído, Chromium
  em modo offline com rotas locais para HTML abriu os quatro planos e
  os arquivos de todos os 24 produtos do índice CEPEA.
- HTML das 18 páginas, bytes sem compressão de transporte, antes e
  depois com `wc -c docs/*.html` em cada revisão. 3.289.256 → 3.102.133.
  Painel 1.104.415 → 793.075. Projeto 299.604 → 419.672. A variante
  de demonstração incorpora uma cópia adicional dos arquivos de preço.
  Não inferir tempo de abertura ou consumo de memória a partir dos bytes.

[Reprodução manual e critérios](docs/usability.md). Sem homologação
humana, ensaio em aparelho físico ou certificação de acessibilidade.

## 2026-12-13 · cancelamento de volume sobre b2a750b

Linux, Python 3.12.14, Node 24.22.3, Chromium 156. [Procedimento](docs/usability.md).
Validação local do candidato [#24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).

- O leitor anterior recusou a extensão. No caso com 65 sc em estoque,
  90 pendentes e 25 canceladas em agosto, conferimos saldo de 15 sc
  no contrato 17 e 50 no 18. Julho conservou déficit de 20 sc. O arquivo
  de caixa e o CSV de parcelas ficaram idênticos em bytes. O Python
  confirmou saldo de R$ 7.000. Em outro plano, o cancelamento de 25,50
  em 200 sc deixou 174,50 para o exercício seguinte.
- `node tests/test_browser_project.cjs` e
  `PYTHONPATH=src python scripts/check_project_parity.py` passaram. O
  cálculo independente em Decimal conferiu 78 fechamentos adicionais.
  Casos de produto, limite de estoque, centésimo, revenda, datas inválidas,
  duplicatas, excesso, saldo zero, fatura existente, abertura, reimportação,
  corte anterior, virada e versões incompatíveis.
- Passaram `PYTHONPATH=src python -m unittest discover -s tests` (446),
  18 suítes de modelos Node e referência de Mercado, 15 scripts de paridade,
  sincronização, privacidade, estrutura e CSP em 18 páginas. O HTML de
  projeto passou de 292.751 a 299.604 bytes.
- Chromium em HTTP de loopback para a suíte de integração pelo bloqueio
  local de `file://`. O primeiro ensaio parou em um diálogo de substituição
  e no limite de downloads seguidos. Isolamos a reabertura e espaçamos
  downloads no roteiro local. A repetição passou com V9, 417 séries,
  2.660 recortes regionais, Mercado offline sintético, navegação, contraste
  básico, teclado e cinco larguras de 320 a 1280 px. Playwright em 320,
  390, 768 e 1366 px com nove perfis simulados e dois fluxos de cancelamento
  por largura. Reabrir julho e avançar reproduziu a cópia de agosto.
  Importação inválida manteve o resultado. Remover o acordo restaurou o V8.
  Sem teste com usuários reais, aparelho físico ou leitor de tela.

## 2026-12-13 · ampliação do histórico e primeira entrega sobre d937cfe

[Resultados e fontes](docs/auditoria-2026-12-13.md) · Linux, Chromium,
Node e Python, em `integration/farm-planning`. Ver também [CI por revisão](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).

- Com `PYTHONPATH=src`, `python scripts/check_production_history.py --online`
  conferiu 193.760 células, e `python scripts/check_regional_history.py`
  conferiu 41.013 relatórios por frações, Decimal e leitor JavaScript.
  IPCA, abate e crédito conferidos em rotina local separada.
- `python -m unittest discover -s tests` passou em 446 testes, além das 18
  suítes de modelos Node, `tests/test_market_reference.cjs` e 15 scripts
  de paridade. Incluem 89.082 valores de caixa, 14.606 campos monetários
  de projetos e 6.672 campos de Mercado. Verificações de privacidade,
  sincronização, sintaxe, 35 scripts, CSP, 614 links e 301 rótulos passaram.
  `scripts/benchmark_stability.py` executado. Sem ensaio de intrusão.
- Chromium local com `tests/test_browser_csv_integration.cjs` adaptado ao
  loopback HTTP pelo bloqueio local de `file://`. As 18 páginas passaram
  em 320, 360, 390, 768 e 1280 px, foco inicial, contraste básico e salto
  para conteúdo. Gráficos das 417 séries de Mercado e 2.660 pares de
  atividade e território, com lacunas, validação de arquivos, referências,
  impressão e Mercado offline sintético. No CI, caminho por arquivo.
- Playwright · nove perfis simulados em 320, 390, 768 e 1366 px. Mais
  dois percursos antes/depois em cada largura. A versão anterior bloqueou
  contrato sem entrega. A atual aceitou a reserva, reabriu o plano,
  transportou o compromisso e exportou caixa e parcelas após entrega parcial.
  A comparação de MG aplicou o ano escolhido no vínculo do plano. Uma
  colisão de nome de script temporário com `fractions` foi corrigida fora
  do repositório. Repetimos o auditor de pares e a execução combinada do
  navegador com sucesso. Sem validação com pessoas ou aparelhos físicos.

## 2026-12-13 · outras saídas sobre ab0409d

`integration/farm-planning` no [PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).
Linux, Python 3.12.14, Node 24.22.3 e Chromium 156. Evidências locais.

- Antes, o V7 recusava cinco campos por mês. Para igualar o saldo de 67 sc
  à contagem de 65 apenas por perdas, agosto passaria de 3 a 5 sc perdidas.
  [Agora](docs/usability.md), 1,25 sc de consumo e 0,75 destinadas a outro
  fim explicam a diferença sem alterar as 3 sc perdidas ou as 90 pendentes.
- `node tests/test_browser_project.cjs` e `PYTHONPATH=src python scripts/check_project_parity.py`
  passaram. Decimal conferiu 78 novos fechamentos com saídas e 78 de
  referência. Testados versão incompatível, campos incompletos, negativos,
  excesso de precisão e de volume, ausência, zero, meses posteriores e virada.
- Passaram `PYTHONPATH=src python -m unittest discover -s tests` (445 testes),
  18 suítes de modelos Node, `tests/test_market_reference.cjs`, 15 scripts
  de paridade, `python scripts/check_privacy.py`, sincronização de interface
  e estudo e `python scripts/check_site_structure.py` (614 links, 298 rótulos).
  Projeto passou de 287.489 para 290.436 bytes.
- `tests/test_browser_csv_integration.cjs` em loopback HTTP pelo bloqueio de
  `file://` local. Fluxo por arquivo no CI. Passaram V8, Mercado offline
  sintético, 417 séries, 1.064 combinações regionais, navegação, foco inicial,
  contraste básico e 18 páginas em cinco larguras de 320 a 1280 px.
- Playwright em 320, 390, 768 e 1366 px. Nove perfis sintéticos por largura
  e revisão da diferença, foco de erro em campos recolhidos, ida e volta
  de mês e remoção das saídas. Caixa JSON, parcelas e contratos em CSV
  idênticos antes e depois. A retirada das saídas restaurou a cópia V7.
  Revisão visual do exemplo A4, de três para duas páginas após ajuste.
  Sem pesquisa com pessoas ou aparelhos físicos.

## 2026-12-13 · estoque mensal sobre 337a351

`integration/farm-planning` no [PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).
Linux, Python 3.12.14, Node 24.22.3 e Chromium 156. Evidências locais.

- No V6, ao confirmar em julho o acumulado de agosto (13 sc), o exemplo
  indicava falta de 23 sc em julho. O V7 recupera as 10 sc de julho e
  mostra falta de 20. Em agosto, 67 sc calculadas e 65 contadas para 90
  pendentes dão faltas de 23 e 25. [Reprodução](docs/usability.md).
- `node tests/test_browser_project.cjs` e `PYTHONPATH=src python scripts/check_project_parity.py`
  passaram. Em 12 cenários, Decimal reconstruiu 78 fechamentos a partir das
  quantidades das faturas, inclusive parceladas. O CSV agregado e o projeto
  financeiro coincidiram com o V6 de mesmo acumulado. Lacunas, quantidade
  inválida, repetição de mês, excesso de meses e saídas sem saldo recusados.
- Passaram `PYTHONPATH=src python -m unittest discover -s tests` (445 testes),
  18 suítes Node de modelos, `tests/test_market_reference.cjs`, 15 scripts
  de paridade, `python scripts/check_privacy.py`, sincronização de interface
  e estudo e `python scripts/check_site_structure.py` (614 links, 298 rótulos).
  Projeto passou de 278.170 para 287.489 bytes.
- `tests/test_browser_csv_integration.cjs` em loopback HTTP pelo bloqueio de
  `file://` local. Fluxo por arquivo no CI. Conferidos a volta de agosto a
  julho, os zeros em lote com confirmação e o V7 reaberto. Passaram Mercado
  offline sintético, 417 séries, 1.064 combinações regionais, navegação,
  foco inicial, contraste básico e 18 páginas em cinco larguras de 320 a
  1280 px sem estouro horizontal.
- Playwright em 320, 390, 768 e 1366 px, nove perfis sintéticos por largura
  e fluxo de contagem. Restaurar agosto após salvar julho reproduziu o JSON
  byte a byte. Python confirmou R$ 7 mil no relatório financeiro de agosto.
  Impressão revisada em dois e doze meses. Corrigida a quebra que separava
  maio dos valores em A4. Sem pesquisa com pessoas ou aparelhos físicos.

## 2026-12-13 · estoque compartilhado sobre 0136d09

`integration/farm-planning` no [PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).
Linux, Python 3.12.14, Node 24.22.3 e Chromium 156. Evidências locais.

- Antes, 40 e 50 sc pendentes apareciam por contrato e era preciso somar
  e comparar fora do plano. [Agora](docs/usability.md), uma abertura e
  uma perda atendem aos dois contratos. A falta de 20 sc e a cobertura
  exata geraram arquivos de caixa idênticos. A leitura Python confirmou
  R$ 12.200 finais. Na virada seguinte, 90 sc pendentes sem estoque presumido.
- `node tests/test_browser_project.cjs` e `PYTHONPATH=src python scripts/check_project_parity.py`
  passaram. Em 12 cenários, Decimal comparou abertura líquida com compromisso
  inicial em 36 verificações de produto. Os 144 saldos mensais coincidiram
  com os casos de referência sem estoque. Testados duplicidade, unidade,
  saídas excessivas, frações, contagem ausente e zero declarado.
- Passaram `PYTHONPATH=src python -m unittest discover -s tests` (445 testes),
  18 suítes Node de modelos, `tests/test_market_reference.cjs`, 15 scripts
  de paridade, `python scripts/check_privacy.py`, sincronização da interface
  e estudo e `python scripts/check_site_structure.py` (614 links, 298 rótulos).
  Projeto passou de 270.313 a 278.170 bytes.
- `tests/test_browser_csv_integration.cjs` em loopback HTTP pelo bloqueio
  local de `file://`. Fluxo por arquivo no CI. Passaram revisão de perdas
  ao mudar o mês, Mercado offline sintético, 417 séries, 1.064 combinações
  regionais, navegação, foco inicial, contraste básico e 18 páginas em
  320, 360, 390, 768 e 1280 px sem estouro horizontal.
- Playwright em 320, 390, 768 e 1366 px. Nove perfis sintéticos por largura
  e fluxo de estoque com reabertura V6 idêntica, arquivo inválido recusado,
  produção nova independente e conferência dos CSVs. Revisão visual das
  duas páginas A4 do exemplo. Sem pesquisa com pessoas ou aparelhos físicos.

## 2026-12-13 · transporte físico sobre 618cf8a

`integration/farm-planning` no [PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).
Linux, Python 3.12.14, Node 24.22.3 e Chromium 156. Evidências locais.

- Antes, `closingBalances` recusava o fechamento sem dívida mesmo com
  100 sc pendentes. Agora o compromisso abre o plano sem criar produção
  ou caixa. [Roteiro com entrega de 60 sc](docs/usability.md).
- `node tests/test_browser_project.cjs` e `PYTHONPATH=src python scripts/check_project_parity.py`
  passaram. Em 12 novos cenários, Decimal reconstruiu a abertura, as
  entregas e 144 fechamentos com pagamentos, vencimentos e nova safra.
  Casos negativos de unidade, preço, data, excesso, entrega repetida
  entre anos, contrato ou fatura duplicada e alteração de origem.
- Passaram `PYTHONPATH=src python -m unittest discover -s tests` (445 testes),
  18 suítes Node de modelos, `tests/test_market_reference.cjs`, os 15
  scripts de paridade, `python scripts/check_privacy.py`, sincronização da
  interface e estudo e `python scripts/check_site_structure.py`. Projeto
  passou de 260.935 a 270.313 bytes.
- `tests/test_browser_csv_integration.cjs` em loopback HTTP local pelo
  bloqueio de `file://` neste ambiente. Fluxo por arquivo no CI. Passaram
  a abertura V5, o Mercado offline sintético, 417 séries, 1.064 combinações
  regionais, navegação, foco inicial, contraste básico e 18 páginas em
  320, 360, 390, 768 e 1280 px sem estouro horizontal.
- Playwright em 320, 390, 768 e 1366 px. Nove perfis sintéticos e
  conferência da virada com e sem saldo financeiro. Uma cópia V3 manteve
  R$ 3 mil já pagos após a inclusão dos compromissos. Reimportar o mesmo
  fechamento manteve a cópia V5 idêntica. O terceiro exercício preservou
  40 sc e R$ 5.200 com origens distintas. Revisão visual da impressão
  de julho, de três para duas páginas A4 após retirar a quebra sem safra.
  Sem pesquisa com pessoas ou aparelhos físicos.

## 2026-12-13 · entregas por contrato sobre a0414e2

`integration/farm-planning` no [PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).
Linux, Python 3.12.14, Node 24.22.3 e Chromium 156. Resultados locais.

- Antes, 1.200 sc em duas entregas mais 200 sc avulsas cabiam no total
  vendido de 1.400 sc, sem conferir o limite individual de 1.100 sc.
  Agora o excesso é recusado quando vinculado. [Roteiro](docs/usability.md).
- `node tests/test_browser_project.cjs` e `PYTHONPATH=src python scripts/check_project_parity.py`
  passaram. Em 12 cenários com duas atividades, o projeto e o caixa mensal
  são idênticos antes e depois de vincular as mesmas faturas. Decimal
  confirmou volumes, valores por contrato e 144 fechamentos. Inclui
  meio centavo, parcelas, entregas no mesmo mês, venda avulsa e atrasos.
  Node cobre também colisões, unidade, preço, excesso e saldos anteriores.
- Passaram `PYTHONPATH=src python -m unittest discover -s tests` (445 testes),
  18 suítes Node de modelos, `tests/test_market_reference.cjs`, os 15
  scripts de paridade, `python scripts/check_privacy.py`, sincronização de
  interface e estudo e `python scripts/check_site_structure.py`. Projeto
  passou de 252.461 a 260.935 bytes.
- `tests/test_browser_csv_integration.cjs` em loopback HTTP local devido
  ao bloqueio de `file://` no ambiente. Fluxo por arquivo no CI. Passaram
  V4, reabertura V3, Mercado offline sintético, 417 séries e 1.064
  combinações regionais. Navegação, foco inicial, contraste básico e
  18 páginas em 320, 360, 390, 768 e 1280 px sem estouro horizontal.
- Playwright em 320, 390, 768 e 1366 px. Nove perfis sintéticos e cadastro
  manual do contrato em cada largura. O arquivo salvo coincidiu byte a byte
  com a demonstração e a reabertura. Unidade incorreta preservou o plano.
  Python confirmou R$ 88 mil de caixa final. Revisão visual das três
  páginas A4 após destacar o caixa com faturas e evitar repetir o volume
  da entrega por parcela. Sem pessoas ou celulares físicos.

## 2026-12-13 · transporte de parcelas sobre 040514d

Branch `integration/farm-planning`, [PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).
Linux, Python 3.12.14, Node 24.22.3 e Chromium 156. Resultados locais.

- `PYTHONPATH=src python -m unittest discover -s tests` passou com 445
  testes. `python scripts/check_privacy.py` passou em 296 arquivos de texto.
- `node tests/test_browser_project.cjs` e `PYTHONPATH=src python scripts/check_project_parity.py`
  passaram. Mais 12 cenários comparados com Decimal, 144 fechamentos
  mensais, inclusive antecipação e nova venda da mesma atividade. Node
  cobre também três exercícios, quitação, limite de 240 parcelas, 2199,
  chaves repetidas e conflitos de origem e calendário.
- Passaram as 18 suítes Node de modelos, `tests/test_market_reference.cjs`,
  os 15 scripts de paridade, sincronização da interface e estudo e
  `python scripts/check_site_structure.py` (18 páginas, 35 scripts,
  614 links locais e 298 rótulos). Projeto passou de 239.355 a 252.461 bytes.
- `tests/test_browser_csv_integration.cjs` em HTTP de loopback local
  porque o ambiente bloqueia `file://`. Verificação por arquivo no CI.
  Passaram as 18 páginas em 320, 360, 390, 768 e 1280 px, navegação,
  foco inicial, contraste básico, 417 séries, 1.064 combinações regionais,
  Mercado offline sintético e virada com reabertura V3.
- Playwright em 320, 390, 768 e 1366 px, nove perfis sintéticos em cada
  largura, faturas e [roteiro da virada](docs/usability.md). Cancelamento,
  conflito e reimportação idêntica preservaram as baixas. Exportações
  lidas em Python confirmaram R$ 15 mil e R$ 55 mil. Revisão visual das
  três páginas A4 geradas pelo Chromium. Sem teste com pessoas ou
  dispositivos físicos.

## 2026-12-13 UTC · faturas sobre 461d274

Revisão local na branch `integration/farm-planning` do [PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24).
Linux, Python 3.12.14, Node 24.22.3 e Chromium 156. Consulte os
[checks do PR](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks)
para o commit de entrega.

- `PYTHONPATH=src python -m unittest discover -s tests` passou com 445 testes.
  `python scripts/check_privacy.py`, `python scripts/check_site_structure.py`,
  `python scripts/sync_interface.py`, `node scripts/sync_study_browser.cjs`,
  18 suítes Node de modelo, `test_market_reference.cjs` e os 15 scripts
  `scripts/check_*_parity.py` passaram.
- `node tests/test_browser_project.cjs` e
  `PYTHONPATH=src python scripts/check_project_parity.py` confrontaram 12
  novos cenários com Decimal, incluindo 144 fechamentos, saldos iniciais,
  juros já embutidos no financiamento, antecipação parcial, dois produtos,
  arredondamento de meio centavo, vencimentos após o ano e garantias.
  Mantidas as verificações anteriores de 24 planos e 35 conciliações.
- `tests/test_browser_csv_integration.cjs` executado em Chromium local,
  adaptando a navegação para HTTP de loopback devido ao bloqueio de
  `file://` neste ambiente. Passaram as 18 páginas em cinco larguras,
  1.064 combinações regionais, 417 séries de preços, navegação, contraste
  básico, impressão, arquivos, rejeição de excesso por parcela, reabertura
  V2 e transferência do cenário. O fluxo original por arquivo roda no CI.
- Playwright em 320, 390, 768 e 1366 px. Passaram os nove perfis anteriores
  e a inclusão das três faturas do [exemplo](docs/project.md#vendas-por-fatura)
  pelo formulário. A reabertura reproduziu a cópia, o relatório transferido
  duas vezes manteve R$ 64 mil, uma baixa de R$ 25.000,01 na fatura 2 foi
  recusada e a importação inválida preservou o plano. Revisão visual do PDF
  A4 gerado pelo Chromium, três páginas após ajuste de paginação. A suíte
  detectou um salto de título de H2 para H4 na conferência. Corrigido
  para H3 e retestado.
  Ensaios sintéticos, sem teste em celular físico ou pesquisa com pessoas.
  Projeto passou de 220.234 a 239.355 bytes sem compressão.

## 2026-12-12 · auditoria sobre 3176e02

Linux, Python 3.12.14, Node 24.22.3, Chromium 156. [Escopo e resultados](docs/auditoria-2026-12-12.md).
Árvore de entrega na branch do [PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24).
Os resultados deste bloco são locais. Confira a revisão de integração no
[CI](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).

- `PYTHONPATH=src python -m unittest discover -s tests` passou com 445 testes.
  `tests/test_audit_reference.py` verifica valor presente de 24 tabelas SAC/Price
  com frações, TIR conhecida, VPL, retorno do investimento, ponto de equilíbrio,
  COE/COT/CT, leite, carcaça, futuros, put e insuficiência de garantia.
- Passaram as 18 suítes Node de modelo e `node tests/test_market_reference.cjs`,
  os 15 scripts `scripts/check_*_parity.py`, a estrutura das 18 páginas e a
  sincronização de interface e modelos. Entre os confrontos, 303 orçamentos
  (89.082 valores), 1.100 casos de recuperação, 200 cronogramas financiados,
  244 de crédito sazonal, 35 conciliações e 24 planos com oráculo Decimal.
- `PYTHONPATH=src python scripts/check_production_history.py --online`
  confirmou as oito consultas e as cópias. O modelo do painel verificou
  9.184 combinações de série, indicador e período com CSV. As 13 aquisições
  `normalize_conab_costs.py` passaram com `test_browser_economics.cjs`
  e `check_conab_tonne_report.py`. ANP via `convert_anp_diesel.py` e
  `check_anp_market_partitions.cjs` passou. Visualizador local DERAL e IPCA
  refeito e aberto no Chromium.
- O roteiro de `tests/test_browser_csv_integration.cjs` foi executado
  localmente com navegação adaptada para HTTP de loopback. Passaram
  1.064 combinações regionais, 417 séries de mercado, 18 páginas em 320,
  360, 390, 768 e 1280 px, navegação, teclado, contraste básico, políticas
  de script, importações, impressão, exportações e gerador offline.
  Em Playwright, nove perfis em quatro larguras e conferência separada
  de Risco. Modo por arquivo diretamente no CI. Sem aparelho físico.
- `PYTHONPATH=src python scripts/benchmark_stability.py` passou. Carteira
  de 20 atividades × 50.000 simulações, mediana local de 1.869,21 ms e
  pico rastreado pelo Python de 10,271 MiB. Sem garantia de latência.
- Falhas corrigidas e retestadas incluem uso de campo antes de anexar ao
  formulário, colisão de nome no total da dívida, comparação de modelos
  desatualizada e limite de casas decimais. Preço positivo que arredondaria
  para zero agora indica valor menor que 0,01. Exportação preserva a precisão.

## 2026-12-12 · primeira resposta e acompanhamento de vendas

Árvore local sobre `49a09b3`, Python 3.12.14, Node 24.22.3 e Chromium
156 em Linux. Obtenha o commit entregue com `git log -1`. Abertura por
arquivo local no [CI da revisão](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).
No ambiente local, as páginas foram servidas em HTTP de loopback.

- Passaram `PYTHONPATH=src python -m unittest discover -s tests` com 438
  testes, 19 suítes Node fora da integração, os 15 scripts de paridade,
  a sincronização da interface e dos modelos e a estrutura do site.
- `PYTHONPATH=src python scripts/check_project_parity.py` confere 24 planos
  com um cálculo Decimal independente dos saldos, tanto na base como no
  choque, incluindo centavos das parcelas, garantias, estoque, recebíveis e
  projeto V2. O teste de navegador rejeita datas, quantidades, adiantamentos
  e arquivos inválidos. [Casos sintéticos](tests/test_browser_project.cjs).
- Regressão da jornada local em Chromium, 417 séries, Mercado gerado,
  18 páginas em 320, 360, 390, 768 e 1280 px, contraste básico, Tab,
  Shift+Tab e atalhos. [Integração](tests/test_browser_csv_integration.cjs).
  A versão local do ensaio usa HTTP para os mesmos arquivos de teste.
- [Sete roteiros](docs/usability.md) em 320, 390, 768 e 1366 px com dados
  fictícios. Conferidos os campos, resultados, transferência, cópia válida,
  rejeição sem substituir o cenário, reabertura e impressão A4. A primeira
  impressão quebrava valores monetários. A versão revista tem duas páginas
  no exemplo. O teste de arquivo inválido passou a aguardar o erro específico
  e o término da leitura em vez de aceitar a mensagem da operação anterior.
  Sem aparelhos físicos, leitores de tela ou pesquisa com pessoas.

## 2026-12-12 · conciliação de vendas e futuros

Linux, Python 3.12.14, Chromium 156, Node 24.22.3. Árvore de integração
sobre 1f13d6c. Consulte o commit por git log -1 e a execução por arquivo
local nos [checks do PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).

- PYTHONPATH=src python -m unittest discover -s tests passou com 438 testes.
  O [oráculo](tests/test_reconciliation.py) confronta os 12 fechamentos,
  a liquidação após adiantamentos, o BGI com o motor de Proteção e a
  eliminação contábil dos repasses do exemplo fictício. Uma expectativa
  inicial do CSV omitia R$ 100 mil da lavoura no quinto mês. A soma
  independente da lavoura, leite e ajuste confirmou R$ 210 mil.
- Passaram 19 suítes Node, os 15 scripts de paridade e as verificações de
  sincronização e estrutura. O [comparador](scripts/check_project_parity.py)
  confronta 25 cenários de cinco unidades, seis colunas mensais, saldos,
  ajustes, vendas, repasses e cenário sem os futuros. Conferidos rejeição
  de excesso de proteção, duplicidade de lote, origem e liquidação, limite
  de despesas e valor de meio centavo por parcela.
- No Chromium com arquivos do projeto servidos em HTTP local, reproduzido
  [o exemplo](docs/project.md) em 320, 390, 768 e 1366 px. O arquivo de
  Proteção transfere cinco campos após confirmação. Antes não existia
  essa transferência. Conferidos reabertura, edição, remoção, todos os
  fechamentos e igualdade byte a byte do CSV da CLI com o navegador.
  O relatório A4 passou de duas páginas para uma no exemplo. Até 760 px
  os meses são expansíveis para consultar o saldo sem rolagem lateral.
- A regressão por HTTP local do roteiro de integração passou em 18 páginas,
  cinco larguras, Tab, Shift+Tab, contraste básico, 417 séries e Mercado
  gerado. O comando python scripts/check_browser_smoke.py com arquivo
  local não completou aqui. A primeira execução terminou com código −6
  e a repetição com permissão de navegador atingiu o tempo limite já
  na página Atividades. Não houve teste com usuários, leitor de tela,
  celular físico ou extrato de corretora.

## 2026-12-12 · integração de atividades e PAM 1613

Árvore local sobre `d7b499e` em `integration/farm-planning`. Recupere o SHA
entregue por `git log -1` e os resultados por arquivo local nos
[checks de #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).
Linux, Python 3.12.14, Node 24.22.3, Chromium 156.

- `PYTHONPATH=src python -m unittest discover -s tests` passou em 432 testes.
  Inicialmente o teste de produto desconhecido usava café, agora aceito.
  Trocamos o controle negativo por café torrado e testamos separadamente
  as 12 novas categorias. Passaram 19 suítes Node fora da integração,
  os 15 scripts de paridade, a sincronização e a estrutura das 18 páginas.
- `PYTHONPATH=src python scripts/check_project_parity.py` conferiu 78
  atividades nos 66 projetos, além de 14.606 valores monetários e 13 atrasos.
  [Oráculo independente](tests/test_activity.py) com lançamentos em centavos
  percorreu todos os 10.001 passos de preço de cada uma das duas atividades
  do [caso fictício](docs/project.md), inclusive o limite de 0,50% no leite.
- Chromium por HTTP local em 320, 390, 768 e 1366 px. Conferidos o JSON de
  café arábica de MG, Safra com custeio, exportação de leite e lavoura,
  rejeição de mês deslocado, descarte da prévia alterada, confirmação,
  substituição, reabertura, limite no simulador e insuficiência de R$ 40
  no passo seguinte. O projeto composto pela CLI coincidiu byte a byte
  com o salvo no navegador. A impressão de exemplo em A4 ficou em duas
  páginas após ocultar tabelas sem segundo período e sem referências.
- Ensaio integrado com servidor de HTML em loopback, arquivos de teste
  sintéticos e históricos versionados. Gráficos das 417 séries, navegação,
  18 telas em 320, 360, 390, 768 e 1280 px, contraste básico, Tab, Shift+Tab,
  saltos de navegação e Mercado gerado passaram. Sem ensaio com leitores
  de tela ou celulares físicos.
- `PYTHONPATH=src python scripts/check_regional_history.py` conferiu em
  Python e JavaScript 6.750 pares anteriores e 4.212 adicionais em 27 UFs.
  [Método e ressalvas](docs/regional.md). Verificação das branches com
  `git branch -r --no-merged HEAD`, PRs e histórico descrita no [handoff](HANDOFF.md).

## 2026-12-12 · verificação dos painéis ativos

O [CI em b30f8df](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48968318333)
abriu as 18 páginas por arquivo, mas a integração tentou medir os eixos
de um gráfico enquanto o painel Custos da Conab estava fora da tela.
O roteiro agora aciona os botões de tarefa em Custos, Investimentos,
Continuidade e Máquinas e exige painel ativo e visível. A importação só
começa após confirmar a presença do seletor em tela. As asserções de eixos,
unidades e valores permanecem.

Reexecutado em Chromium com uma cópia temporária do teste que encaminha
as navegações de HTML a um servidor HTTP local. Passaram a integração, os
gráficos de 417 séries, a busca, a projeção, a invalidação e os controles
de foco em cinco larguras de layout e duas do salto de navegação. As
checagens de Tab, Shift+Tab e contraste do corpo cobriram as 18 páginas.
O CI permanece responsável pela execução original com arquivos locais.
Na medição por HTTP com JSON disponível, o Mercado aguarda a confirmação
do histórico CEPEA carregado. A abertura direta em arquivo tem cobertura
inicial distinta. Veja a [metodologia](docs/usability.md).

## 2026-12-12 · usabilidade no PR #24

Árvore de trabalho sobre `64a212d` em `integration/farm-planning`. Use
`git log -1` para identificar a revisão que inclui este registro. Evidência
local de 11 e 12/12, Linux, Python 3.12.14, Node 24.22.3 e Chromium 156.

- `PYTHONPATH=src python -m unittest discover -s tests` passou em 426 testes.
  Passaram as 19 suítes Node fora do ensaio integrado de navegador, os 15
  scripts `check_*parity.py`, a sincronização de Comparar e de interface e
  a verificação estrutural das 18 páginas, 35 scripts e 605 links locais.
- [Roteiro e medições](docs/usability.md) em Chromium com rotas locais para
  o HTML e JSON do checkout. Antes e depois em cinco larguras, sem erro JS
  observado nem excesso de largura da página. Na nova versão, testados o
  salto por teclado nas 18 páginas, 46 seleções de tarefa por largura e
  dez consultas de busca. Corrigidas a exibição de indicadores recolhidos
  e uma página extra na impressão. A4 verificado em uma página no exemplo.
- Em 320, 390, 768 e 1366 px, verificados margem de R$ 400 mil em ambos os
  modos e lucro econômico de R$ 250 mil. Na projeção de julho de 2026, caixa
  inicial de R$ 3 mil e reserva de R$ 1 mil. Cinco pagamentos de R$ 100 mil
  antes de receber R$ 900 mil. Com liberação de R$ 350 mil no mês 1 e
  pagamento de R$ 392 mil no mês 12 a 12% a.a., o mínimo passa de
  −R$ 497 mil para −R$ 147 mil e o saldo final de R$ 403 mil para R$ 361 mil.
  Conferidos mínimo e encerramento em Python, reabertura em Projeto,
  atraso da venda, taxa inválida e invalidação de estimativas. O
  [teste Node](tests/test_browser_crop.cjs) compara os 12 saldos reabertos.
- A geração local do Mercado resultou em 38 séries, 12.345 observações
  e 389 meses de IPCA. Arquivo privado fora do repositório.
- A política local do Chromium impede o ensaio direto via `file://` neste
  ambiente. Consulte os [checks do PR](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks)
  no SHA correspondente para a suíte completa por arquivo. Sem entrevistas,
  aparelho físico ou leitor de tela. Não extrapolar os resultados para esses usos.

## 2026-12-11 · candidato consolidado

Linux, Python 3.12.14 e Node 24.22.3 em `integration/farm-planning`.
Evidência local na árvore de trabalho sobre `b5c5a26`. A revisão que inclui
este registro deve ser identificada por `git log -1`. Consulte o PR consolidado
para resultados do CI por SHA, sem extrapolar checks das branches originais.

- `PYTHONPATH=src python -m unittest discover -s tests` passou em 425 testes
  após corrigir a cópia do modelo em Comparar e o escopo das colunas.
  `node scripts/sync_study_browser.cjs` e `python scripts/check_site_structure.py`
  passaram com 18 páginas, 35 scripts e 520 links locais.
- Executados todos os `scripts/check_*parity.py` com `PYTHONPATH=src`.
  Projeto reconciliou 14.606 campos de 66 projetos e 13 atrasos contra
  lançamentos independentes em Decimal. [Casos de fronteira](tests/test_browser_project.cjs).
- Chromium local com as páginas do checkout por rotas locais, 320, 360 e
  1.100 px. JSON da CLI para trigo PR 2025 no Painel. Mercado nominal do boi
  MT em 02/10/2026 aplicado explicitamente mesmo na visualização real.
  Corte, leite detalhado e Safra em CSV, cronograma sazonal datado, Projeto,
  comparação, reabertura e impressão em A4. No exemplo misto, queda de 10%
  no preço e 20% no volume do lote, despesa +5% e atraso de três meses levam
  R$ 434.586,05 a janeiro de 2027. Saldo de dezembro de R$ 751.791,74 para
  R$ 125.735,00. Pico de falta de R$ 267.708,31 em maio nos dois casos.
  Saldos conferidos por mês com Decimal. O teste local também confrontou
  as 5.730 linhas nominais do frango resfriado no atacado com o arquivo
  integral, mesmo em janela real de 90 dias, e confirmou filtro sem dados.
- `PYTHONPATH=src python scripts/check_regional_history.py` validou 6.750
  pares no Painel. SHA-256 do JSONL derivado
  `35b0122877f7bd293a0a47d345dc3d875516d1af1b7732cd652683a0ce93ad40`.
  [Consulta e limites](docs/regional.md). `PYTHONPATH=src python tests/live_sources.py`
  confirmou BCB e IBGE. Gerador Mercado local com `--confirm-local-use`
  produziu 38 séries, 12.345 observações e 389 meses de IPCA, sem redistribuição.
- O Chromium gerenciado bloqueou a navegação direta por `file://` em
  `tests/test_browser_csv_integration.cjs` com `ERR_BLOCKED_BY_ADMINISTRATOR`.
  O teste local de abertura das 18 páginas também excedeu o tempo em atividades.html. A regressão por arquivo, cinco larguras e teclado deve ser conferida
  em Actions. As simulações locais não são testes de aparelho físico ou de leitor de tela.

## 2026-12-11 — carência, crédito e investimento

Branch `feature/seasonal-cash-comparison`, base #21 `81c15ab`, Linux, Python 3.12.14 e Node 24.22.3. Evidência local antes do commit. Confirmar CI pelo SHA no PR.

- `PYTHONPATH=src python -m unittest discover -s tests` passou em 416 testes, ante 415. A oitava de 12 prestações anuais sobre R$ 100,04 a 10% saía por R$ 12,50 nos dois motores. O teste verifica R$ 12,505 no modelo e R$ 12,51 no relatório e na exportação.
- `PYTHONPATH=src python scripts/check_practical_parity.py` verificou 155 campos e 244 cronogramas. Para 5.610 lançamentos, elevou os limites de meio centavo à potência 12 e comparou com frações exatas. Verificou o CSV datado, o caixa anual, as prestações futuras e quatro orçamentos de safra combinando cenários base e estresse com duas modalidades de carência. `PYTHONPATH=src python scripts/check_core_parity.py` preservou os 375 campos, 1.100 casos de recuperação e 200 cronogramas SAC e Price.
- Playwright com Chromium em 320, 390 e 1100 px. Testados os dois regimes, expansão por teclado, download e descarte após edição e restauração. Inspeção visual das telas estreitas. `python scripts/check_site_structure.py` verificou 18 páginas, 509 links e 244 rótulos. Dispositivos físicos e leitores de tela não avaliados.
- No Node local, gerar e datar os dois regimes para R$ 24.000 a 10,25%, primeira amortização em 60 meses e 46 parcelas anuais, passou de 0,646 para 2,088 ms na medição central de 100 repetições após 20 de aquecimento. O cálculo usa precisão maior e reutiliza fatores por intervalo. A medição exclui renderização.

## 2026-12-11 — comparação financiada sobre #19, base `442c14d`

Linux, Python 3.12.14, Node 24.22.3. Evidência local pré-commit da branch `feature/financed-investment-comparison`. Para o SHA e as execuções remotas, consultar o PR correspondente.

- `PYTHONPATH=src python -m unittest discover -s tests` passou em 415 testes, ante 414 no #19. A oitava prestação SAC de R$ 100 a 2,5% em 12 meses passava de um valor ligeiramente inferior a 9,375 para R$ 9,37 no CSV. Agora o valor é 9,375 e vai a R$ 9,38. Em JS, R$ 102,60 a 2,5% em um mês passava a R$ 105,16. Agora a prestação e o total exibem R$ 105,17.
- `PYTHONPATH=src python scripts/check_core_parity.py` passou nos 375 campos e 1.100 casos de recuperação e em 200 cronogramas sintéticos adicionais. O oráculo usa frações e a soma dos fatores de desconto para Price. Compara totais, CSV datado do Python e do navegador, datas, lançamentos, déficit e VPLs. Inclui o exemplo do BCB, taxa zero, virada de ano e prazos de até 120 meses.
- `PYTHONPATH=src python scripts/check_crop_parity.py` passou em 107 campos. `PYTHONPATH=src python scripts/check_economics_parity.py` passou em 20 verificações econômicas e 16 de custos. Paridade entre implementações não valida uma fonte externa.
- Chromium local via Playwright em 320, 390 e 1100 px. Conferidos os dois sistemas, bloqueio de periodicidade anual, entrada com perda de precisão, expansão por teclado, CSV de 24 meses e descarte após edição e restauração. A captura de 320 px revelou valores quebrados entre linhas, corrigidos e reinspecionados. `python scripts/check_site_structure.py` passou nas 18 páginas, com 506 links e 243 rótulos. `python scripts/check_privacy.py` passou. Dispositivos físicos, leitores de tela e contratos reais não foram testados.

## 2026-12-11 — investimento, recuperação e déficit

Linux, Python 3.12.14, Node 24.22.3. A main `1795b80` passou em 409 testes. Em Python, o exemplo sintético `[-100,135]` a 35% dava VPL de −1E−38 e payback descontado ausente. No navegador, `[-1000000000000,999999999999.50]` a 0% apontava recuperação no primeiro período. Na árvore de `fix/investment-recovery`, o primeiro caso termina em zero no período 1 e o segundo fecha com déficit de R$ 0,50. A exportação do navegador reproduz 1,005 como 1,01. O teste do relatório diferencia ausência de desembolso de ausência de recuperação.

- `PYTHONPATH=src python -m unittest discover -s tests` passou em 414 testes na árvore revisada. O teste SAC combina 24 parcelas com dois orçamentos de 12 meses e confere o saldo, os juros, o VPL e a dívida fora do primeiro ano.
- `PYTHONPATH=src python scripts/check_core_parity.py` validou 375 campos e oito indicadores nos dois motores contra somas racionais diretas em 1.100 casos sintéticos. Foram 100 taxas inteiras com VPL zero e 1.000 cenários com semente 20261211. A verificação usa tolerância relativa de 10⁻¹³, tolerância absoluta zero e exige correspondência dos valores ausentes.
- `PYTHONPATH=src python scripts/check_market_parity.py` conferiu 6.672 campos em 417 séries, 39.615 campos de perfil e 13.005 de correlação. A suíte de integridade verifica os hashes e a contagem de 309.212 observações do acervo local.
- Chromium local com Playwright em 375 e 1100 px. A comparação de duas reversões mostrou a recuperação em 2,8 anos e um saldo negativo no outro projeto. As duas larguras permitiram baixar o CSV. A inspeção da primeira versão mostrou valores fora da área visível da tabela em 375 px. A segunda inspeção confirmou os dois projetos lado a lado para o exemplo. A verificação cobre o exemplo e dois tamanhos emulados.
- Mediana local de 101 chamadas de `investment` em Node, com fluxo inicial −100000, 120 entradas de 1200,25 e taxa 1,99%. Na main, 0,13 ms. Na implementação com numeradores inteiros, 1,34 ms. A medição inclui o modelo, sem renderização. O ganho de precisão tem custo de processamento. [Método](docs/investment.md)
## 2026-12-11 — reconstrução de Londrina de 2004

Revisão documental sobre `f3601e6`. Em Python 3.12 com xlrd 2.0.2, a leitura direta do XLS conferiu os registros BIFF8, as 21 rubricas individuais e os dez subtotais, nas colunas B e C. A reconciliação independente com frações reproduziu os dois desvios com erro inferior a 10⁻¹² R$/t. A suíte local passou com 411 testes (`PYTHONPATH=src python -m unittest discover -s tests`). O relatório nativo continua com 15 abas aceitas e 15 em revisão. [Coordenadas, aritmética e fontes](docs/conab-costs-audit.md#londrina-2004).


## 2026-12-11 — trigo com coluna adicional de sacas

Linux, Python 3.12.14, xlrd 2.0.2 e Node 24.22.3. Base `ad4d666` com 410 testes. A nova regressão usa uma planilha sintética com três unidades e verifica o cabeçalho simples e repetido, a posição da saca, a unidade de produto, a participação e a rejeição de coordenadas trocadas ou reaproveitadas. A suíte local revisada passou com 411 testes (`PYTHONPATH=src python -m unittest discover -s tests`).

Na planilha oficial, o validador por frações conciliou 15 abas e a leitura direta das 54 células de custo das nove novas referências coincidiu com o relatório. Foram conferidos o marcador em D, a produtividade e a tolerância de cada camada. O teste JavaScript importou as 163 abas em sacas e identificou 86 em revisão. O relatório principal foi comparado integralmente com a execução anterior. [Reprodução e limitações](docs/conab-costs-audit.md#colunas-de-hectare-tonelada-e-saca).

## 2026-12-11 — trigo em R$/t

Linux, Python 3.12.14 e Node 24.22.3. Na main `1795b80`, passaram os 409 testes Python. Na árvore revisada da branch `review/conab-trigo-tonelada`, passaram 410 com `PYTHONPATH=src python -m unittest discover -s tests`. A regressão exercita cabeçalho dividido, cabeçalho concorrente na segunda linha, localidade composta e divergências de nome, UF e ano. O validador de frações reconciliou seis abas reais. A leitura direta do XLS com xlrd conferiu as 36 células monetárias pelo endereço exportado. O modelo econômico JavaScript importou 163 abas em sacas e reconheceu 86 em revisão. [Fonte e comandos](docs/conab-costs-audit.md#trigo-em-toneladas).

## 2026-12-11 — IPCA, base main `1795b80`

Branch `fix/ipca-november-2026`, Linux, Python 3.12.14, Node 24.22.3. Evidência local pré-commit. Conferir SHA e navegador no PR.

- `PYTHONPATH=src python -m unittest discover -s tests` passou em 411 testes. Os novos casos cobrem metadados incompatíveis ou ausentes, precisão externa baixa e integridade da sequência inteira.
- `PYTHONPATH=src python scripts/check_market_parity.py` passou em 6.672 campos de 417 séries, 39.615 campos de perfis e 13.005 de correlações. A tabela real usa R$ 330,52 e a cotação nominal continua R$ 329,33 no teste de outubro. [Cálculo e hashes](docs/market.md#ipca-de-novembro-de-2026).
- `PYTHONPATH=src python scripts/build_market_offline.py --confirm-local-use --output mercado-local.html` gerou localmente 38 séries DERAL, 12.345 observações e 389 meses de IPCA com as fontes oficiais. Não distribuir esse arquivo. Passaram também `python scripts/check_site_structure.py` nas 18 páginas e `python scripts/check_privacy.py`.
## 2026-12-11 — janela julho a junho do crédito rural

Branch `feature/rural-credit-crop-year`, base main `1795b80`, Linux e Python 3.12.14. Evidência local pré-commit. Ver SHA e CI no PR.

- `PYTHONPATH=src python -m unittest discover -s tests` passou em 413 testes, ante 409 na base. Foram reproduzidos com respostas sintéticas um dia 17 convertido no dia 1, uma data duplicada suprimida e um expoente extremo que causava Overflow. Os três casos passam a produzir DataSourceError. Também verificados a virada de junho, o primeiro período completo, lacunas, ordenação, unidade, JSON e CSV.
- `PYTHONPATH=src python tests/live_sources.py` passou com o BCB e o IBGE. Conferiu o semestre comum aos recortes 2024 e 2024/25, a PAM, os relatórios de soja, milho, bovinos e leite de MG e leite municipal. `PYTHONPATH=src python -m agrofinbr credit-year 2011 --crop-year --csv` e a consulta JSON de 2025 retornaram os períodos completos.
- Em conferência adicional, as respostas integrais das duas séries foram confrontadas com o leitor SGS em janelas menores. Os mesmos registros, reapresentados localmente em ordem inversa ao leitor, reproduziram as 15 janelas de julho a junho, todos os CSVs mensais e 14 anos civis completos. [Proveniência](docs/credit.md#período-de-julho-a-junho). Uma revisão do BCB pode mudar os resultados.
- `python scripts/check_site_structure.py` passou nas 18 páginas. Nenhum HTML foi alterado nesta branch. A versão com crédito sazonal pertence à sequência #19, #21 e #22.

Atualização documental: 2026-12-11. Resultados são por commit, ambiente e execução. Não transferir aprovação entre commits. O protocolo técnico detalhado continua em [docs/stabilization.md](docs/stabilization.md), [docs/review-protocol.md](docs/review-protocol.md) e [auditoria de 09/12](docs/auditoria-tecnica-2026-12-09.md).

## 2026-12-11 — referências de preço entre Mercado e calculadoras

Base `03c4233` (PR #16), branch `fix/market-reference-transfer`. No modelo anterior, `refDecode` rejeitou “RS 58% inteiros” e aceitou um link direto “RS a prazo” com os demais campos idênticos. Os dados de arroz consultados são os arquivos CEPEA 91 e 126 já distribuídos pelo site.

Em Linux, a suíte Python da base e a da revisão passaram 409 testes cada (`PYTHONPATH=src python -m unittest discover -s tests`). `node tests/test_market_reference.cjs` verificou as duas classificações, preços por 60 kg e por kg, a rejeição de condições a prazo e a identidade do código compartilhado das três páginas. `python scripts/check_site_structure.py` validou 18 páginas, 35 scripts e seus hashes CSP, 504 links e 243 rótulos. `python scripts/check_privacy.py` verificou os arquivos rastreados.

Playwright com Chromium por HTTP local, em 375 e 1100 px: conferidos os quatro pares de classificação/moeda do arroz, o link real da série de 58%, a troca da unidade, a confirmação, a invalidação de uma referência a prazo e o retorno pelo histórico do navegador e o atalho de volta ao arroz. A primeira implementação de formatação do novo preço falhou no teste de integridade visual por introduzir um formatador de seis casas. A prévia passou a reproduzir a string exata do campo, com vírgula decimal. Para reproduzir no CI, `node tests/test_browser_csv_integration.cjs` também percorre o link real e confronta a prévia com os preços por 60 kg e kg. Consultar o workflow de navegador do HEAD da branch para a regressão completa e o gerador offline.

## 2026-12-11 — integração do #15 e revisão de Mercado

Main `1795b80`, [PR #15 integrado](https://github.com/ViniciusNCorazza/agrofinbr/pull/15). Os workflows [unitário](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48770519656), [navegador](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48770519536), [distribuição](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48770519556), [privacidade](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48770519640) e [Pages](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48770516726) passaram nesse SHA.

Na base e na revisão em `review/market-level-csv`, `PYTHONPATH=src python -m unittest discover -s tests` passou 409 testes em Linux/Python 3.12.14. `node tests/test_browser_market.cjs` conferiu o CSV das 417 séries e 309.212 observações públicas, extremos de seis casas decimais e combinações de fonte e nível. `PYTHONPATH=src python scripts/check_market_parity.py` conferiu 6.672 campos de mercado, 39.615 de perfil e 13.005 de correlação. `python scripts/check_site_structure.py` validou 18 páginas, 35 scripts, 504 links locais e 243 rótulos. `python scripts/check_privacy.py` passou.

Chromium com Playwright, página servida por HTTP local a 375 e 1100 px: duas séries de frango resfriado no atacado CEPEA e nenhuma no varejo. A cotação em BRL/kg foi baixada com recorte de 90 dias e IPCA ativo. As 5.730 linhas conferiram individualmente com o arquivo de origem. No ensaio inicial de 30 dias, o IPCA incorporado não cobria os meses do recorte e o visor retornou ao modo nominal; 90 dias exercita a exportação enquanto a correção está efetivamente ativa. O teste de integração do projeto também verifica o download em arquivo offline gerado com duas observações sintéticas DERAL. Consultar os checks do HEAD da revisão para a regressão completa em Chromium.

## 2026-12-11 — seguro, apresentação monetária e auditoria Conab

Linux, Python 3.12.14 e Node 24.22.3. Checkout limpo de main `74c6a52`: 404 testes. Checkout do ciclo 33 `da019b1`: 406. Em ambos, `PYTHONPATH=src python -m unittest discover -s tests` concluiu com OK. Antes da correção, `insurance 100 50 20 100 0 80 100 999999 0 1000` devolvia indenização de 200000 sem hipótese de cobertura. Um ingrediente com custo exato de 1.005 aparecia como R$ 1,00 no HTML e R$ 1,01 em Intl.NumberFormat.

Na revisão sobre `da019b1`, os testes específicos cobrem cobertura obrigatória, prêmio nos dois cenários, resultado legado sem a hipótese, meia unidade de centavo positiva e negativa e frações em lados opostos de um empate. A suíte local passou **409/409** na árvore revisada e novamente com o wheel instalado em ambiente virtual novo. Foram executados `python -m build`, `twine check --strict` nos dois arquivos e `python scripts/check_privacy.py --dist DIRETORIO` (234 membros verificados). O executável instalado retornou indenização zero, resultado protegido de −220000 e cobertura falsa no cenário excluído. Comandos do código-fonte:

```sh
PYTHONPATH=src python -m unittest discover -s tests
python scripts/check_site_structure.py
PYTHONPATH=src python scripts/check_decision_parity.py
python scripts/check_privacy.py
```

A auditoria estrutural local contou 18 páginas, 35 scripts, 504 links locais e 242 rótulos explícitos. A paridade de decisão conferiu 41 campos. Executadas as etapas Node, os 15 scripts de paridade e o benchmark de `.github/workflows/browser-demo.yml`. No Cloud, o smoke test Chromium encontrou falha de inicialização e depois timeout; a integração real retornou `ERR_BLOCKED_BY_ADMINISTRATOR` na navegação `file:`. O [workflow Browser do commit 2a67258](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48768428314) passou no Chromium real: 18 páginas renderizadas, 90 combinações de página e largura, teclado, contraste básico e link de salto em 320 e 1280 px. Também passaram os [unitários](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48768524911), o [pacote](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48768525113) e a [privacidade](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48768525188) do PR #15 nesse SHA. Testes em dispositivos físicos e com leitores de tela permanecem pendentes.

Com xlrd 2.0.2 e openpyxl 3.1.5, executados normalização, leitor JavaScript dos relatórios reais e validação de tonelada para **13/13** arquivos oficiais Conab. Os quatro resumos JSON de cada fonte coincidiram com a execução histórica e os 12 hashes em comum com a matriz anterior continuaram iguais. [Disposições por arquivo e comandos](docs/conab-costs-audit.md#conferência-das-13-planilhas-em-2026-12-11).

Para as quatro abas de café, conferidos os hashes dos XLS, os registros BIFF8 nas 12 células-alvo e as 32 somas indicadas na auditoria. A tolerância de apresentação usada para somar as parcelas não altera os critérios do normalizador.

## 2026-12-10 — Ciclo 33 (`feature/decision-cli-and-protection-html`)

Base `74c6a52` (`main`), Windows, Python 3. `python scripts/check_privacy.py`: 282 arquivos rastreados verificados sem achados. `python -m unittest tests/test_validation_runner_reliability.py -v` (sem `PYTHONPATH`): 9/9 aprovados. `PYTHONPATH=src python -m unittest discover -s tests -v`: **406/406** testes aprovados (incluindo `test_price_protection_report_html_and_validation` e `test_decision_cli_json_html_and_errors` com subprocesso `PYTHONUTF8=0` em `tests/test_decision.py`).

## 2026-12-10 — Ciclo 32 (`feature/decision-html-reports-and-cepea-audit`)

Base `816534c` (`main`), Windows, Python 3. `python scripts/check_privacy.py`: 282 arquivos rastreados verificados sem achados. `python -m unittest tests/test_validation_runner_reliability.py -v` (sem `PYTHONPATH`): 9/9 aprovados. `PYTHONPATH=src python -m unittest discover -s tests -v`: **404/404** testes aprovados (incluindo `test_insurance_report_html_and_validation` e `test_feed_budget_report_html_and_validation` em `tests/test_decision.py`). Inspeção ao vivo de `scripts/discover_cepea_prices.py`: `citros` sem links anônimos `/indicador/series/`, `acucar` retornando `id=53` e `id=308`.

## 2026-12-10 — Ciclo 31 (`feature/hardening-r05-r08-r09-r11`)

Base `36ab15a` (`main`), Windows, Python 3. `pyproject.toml` verificado (`version = "0.17.0"`, `dependencies = []`), `python -m agrofinbr --help` verificado. `python scripts/check_privacy.py`: 281 arquivos rastreados verificados sem achados. `python -m unittest tests/test_validation_runner_reliability.py -v` (sem `PYTHONPATH`): 9/9 aprovados em 0,032s. `PYTHONPATH=src python -m unittest discover -s tests -v`: **402/402** testes aprovados em 25,857s (incluindo `test_all_18_pages_accessibility_structure` nas 18 páginas e os 6 oráculos de `tests/test_review_protocol_oracles.py`).

## 2026-12-10 — Ciclo 30 (`feature/polish-remaining-forms-r08`)

Base `2b6458c` (`main`), Windows, Python 3. Edições apenas de HTML/CSS em `docs/propriedade.html`, `docs/continuidade.html`, `docs/safra.html` e `docs/liquidez.html` (scripts, hashes CSP e paridade com `docs/comparar.html` inalterados). `python scripts/check_privacy.py`: 281 arquivos verificados sem achados. `python -m unittest tests/test_validation_runner_reliability.py -v` (sem `PYTHONPATH`): 9/9 aprovados. `PYTHONPATH=src python -m unittest tests/test_continuity_docs.py tests/test_data_and_site_integrity.py tests/test_market_offline.py -v`: 9/9 aprovados. Capturas desktop (`1280x900`) e móvel (`520x800`, abaixo do breakpoint `960px`) em Chromium headless inspecionadas visualmente sem recortes nem transbordamento horizontal (Windows headless impõe piso mínimo Win32 de ~500 px em `--window-size`, enquanto o CI Linux testa 320 px / 375 px via CDP `Emulation.setDeviceMetricsOverride`).

## 2026-12-10 — correção de `Animal-dias` em `docs/pecuaria.html` (`feature/projeto-example-case`)

Base `b034d34` (`feature/projeto-example-case`), Windows, Python 3. `python scripts/check_privacy.py`: 281 arquivos verificados sem achados. `python -m unittest tests/test_validation_runner_reliability.py -v` (sem `PYTHONPATH`): 9/9 aprovados em 0,036s. `PYTHONPATH=src python -m unittest tests/test_continuity_docs.py tests/test_data_and_site_integrity.py tests/test_livestock.py -v`: 20/20 aprovados em 2,615s (incluindo hash CSP recalculado de `docs/pecuaria.html`).

## 2026-12-10 — Ciclo 29 (`feature/projeto-example-case`)

Base `fd8b57e` (`main`), Windows, Python 3. `python scripts/check_privacy.py`: 281 arquivos rastreados verificados sem achados. `python -m unittest tests/test_validation_runner_reliability.py -v` (sem `PYTHONPATH`): 9/9 aprovados em 0,033s. `PYTHONPATH=src python -m unittest discover -s tests -v`: **395/395** testes aprovados em 25,951s (incluindo `test_data_and_site_integrity.py` com hash CSP recalculado de `docs/projeto.html` e paridade byte a byte com `docs/comparar.html`). `node` indisponível no sandbox Windows local (suíte `Browser calculator checks` executada no GitHub Actions). Captura desktop (`1280x900`) em Chromium headless inspecionada visualmente para `projeto.html#farm-builder`.

## 2026-12-10 — Ciclo 28 (`feature/form-clarity-r08`)

Base `fdb4758` (`feature/form-clarity-r08`), Windows, Python 3. Edições apenas de HTML/CSS em `docs/decisoes.html`, `docs/maquinas.html`, `docs/planejamento.html` e `docs/projeto.html` (scripts e hashes CSP inalterados). `python scripts/check_privacy.py`: 281 arquivos rastreados verificados sem achados. `python -m unittest tests/test_validation_runner_reliability.py -v` (sem `PYTHONPATH`): 9/9 aprovados em 0,032s. `PYTHONPATH=src python -m unittest tests/test_continuity_docs.py tests/test_data_and_site_integrity.py tests/test_market_offline.py -v`: 9/9 aprovados em 1,360s. Capturas desktop (`1280x900`) em Chromium headless inspecionadas visualmente para `decisoes.html`, `maquinas.html`, `planejamento.html` e `projeto.html` sem recortes nem sobreposições. Acompanhar `Browser calculator checks` da branch no Actions.

## 2026-12-10 — Ciclo 27 (`feature/form-clarity-r08`)

Base `7371c14` (`main`), Windows, Python 3. `python scripts/check_privacy.py`: 281 arquivos rastreados verificados sem achados. `python -m unittest tests/test_validation_runner_reliability.py -v` (sem `PYTHONPATH`): 9/9 aprovados em 0,037s. `PYTHONPATH=src python -m unittest discover -s tests -v`: **395/395** testes aprovados em 29,639s (incluindo `test_data_and_site_integrity.py` com hash CSP recalculado de `docs/pecuaria.html` e hashes preservados em `docs/custos.html` e `docs/investimentos.html`). Capturas desktop (`1280x900`) em Chromium headless inspecionadas visualmente para `custos.html`, `investimentos.html` e `pecuaria.html` sem recortes nem erros de renderização. Acompanhar `Browser calculator checks` da branch no Actions.

## 2026-12-10 — energia e unidades ambíguas

Base `fd3d707`, árvore com as alterações desta rodada, Linux e Python 3.12.14. `PYTHONPATH=src python -m unittest discover -s tests`: 382 testes aprovados. Novas regressões cobrem energia direta com material rateado, reprovação quando o volume diário deixa de corroborar a razão energética, dois cabeçalhos ambíguos e cenário sem rubrica positiva. Executado o leitor nas 12 edições com hashes do inventário. Preservadas as 174 conciliações anteriores. Uma recomputação separada usando Decimal e as células B7/B25/B36/B49/B54 em cada ano conferiu os 18 custos unitários de Unaí e os seis valores unitários de energia. Para o novo SHA, consultar o workflow de navegador do PR #14.

## 2026-12-10 — referência de Patos de Minas e ampliação estadual

Linux, Python 3.12.14, xlrd 2.0.1; árvore sobre `d9cb065`. `PYTHONPATH=src python -m unittest discover -s tests`: 379 testes aprovados. Cobertos o diagnóstico com razão única e duração plausível ou excessiva, a identificação de material de ordenha rateado pelo transporte e as coordenadas reais em cabeçalho abreviado. Rodado `python scripts/inspect_conab_dairy.py ARQUIVO.xls --output novo.json` sobre as 12 edições com hashes do inventário. Comparação das 222 disposições por arquivo e aba com a rodada anterior preservou as 157 conciliações e acrescentou 17. Conferir regressão de navegador do SHA no PR #14.

## 2026-12-10 — reconciliação por rubrica

Árvore de trabalho sobre `e3d0e36`, Linux, Python 3.12.14, xlrd 2.0.1. `PYTHONPATH=src python -m unittest discover -s tests` passou 376 testes. O teste sintético cobre fração de 75%, 365 dias, divergência no custo total por litro, duração impossível e índice com ressalva. Execução real do leitor sobre 12 XLS: 222 abas, 157 conciliações, 54 em revisão adicional e 11 índices. Conferidos o denominador e o multiplicador em cache das fórmulas em cinco abas. As demais conciliações são numéricas. A regressão completa de navegador do novo SHA é executada no Actions do PR #14.

## 2026-12-10 — base do PR #14 e diagnóstico de leite

Base `0d65183`, Python 3.12.14, Linux. `PYTHONPATH=src python -m unittest discover -s tests` passou 371 testes. No Actions, oito workflows de push/PR aprovados, incluindo [navegador](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48535283442), [unitários](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48535283425) e [matriz Conab](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48535273330) (13 jobs). A soma dos 13 registros COST_NORMALIZATION_SUMMARY do mesmo run resulta em 1.747 abas. O SHA-256 de mamona foi conferido no log e corrigido na documentação.

Árvore com o novo leitor sobre essa base: 373 testes Python aprovados com o mesmo comando. Leitura real das 12 edições com `python scripts/inspect_conab_dairy.py ARQUIVO.xls`. Comandos Node de modelos, estrutura e paridades do browser-demo executados na rodada. Mercado: 417 séries e 309.212 observações. Chromium local falhou no smoke de atividades.html e bloqueou navegação file:// na integração CSV (ERR_BLOCKED_BY_ADMINISTRATOR). Consultar Actions para a regressão do novo SHA. Nenhuma alteração em HTML, CSP ou nas calculadoras.

Atualização documental: 2026-12-10. Resultados são por commit, ambiente e execução. Não transferir aprovação entre commits. O protocolo técnico detalhado continua em [docs/stabilization.md](docs/stabilization.md), [docs/review-protocol.md](docs/review-protocol.md) e [auditoria de 09/12](docs/auditoria-tecnica-2026-12-09.md).

## Continuidade 10/12 — mamona

O primeiro CI de `5f546e3` ([unitários](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48535073580), Python 3.12: 371 testes, uma falha; [normalização](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48535062655) interrompida no teste sintético anterior à leitura real) detectou expectativa antiga `other_cost_unit` para `CUSTO / 50 kg`. A classificação diagnóstica intencional agora é `sc50kg`; ajustada a expectativa e acrescentada variante `R$/50 KG`, mantendo assertions de status review, motivo unverified_cost_columns, coordenada e ausência de costs. Nenhum critério de aceitação mudou. CI do commit corretivo pendente.

HEAD anterior `247c5d89f8e2b7610499b71e035bd0c70ce6ccef` (PR #14): [unitários](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48533984389) (368 testes no log Python 3.13), [navegador](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48533984239), [pacote](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48533984183) e [privacidade](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48533984305) success; três workflows push também success. Evidência exclusiva desse SHA.

Evidência real anterior: [catálogo Conab 48295318823, job 148273065757](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48295318823/job/148273065757), mamona 27 abas, SHA-256 `9d2958e0761c3ae0cb6f37d4ffcb4cce3fc3ddedb6762f81fb5921cfa4738ba5`; 12 ocorrências de cabeçalhos de 60 kg e 14 de 50 kg, sem aceitação inferida. Adicionados três testes Python sintéticos de mamona para unidade explícita e concorrente, massa ausente, produto e reconciliação, importação portátil e ausência de mapeamento de preço. Ampliado teste JS de referência portátil em três páginas. Atualizados hashes CSP das três páginas após confirmar anteriores. Nova matriz de 13 jobs; execução integral local não realizada. Validar resultados novos, hashes e contagens em Actions, incluindo regressão das 18 páginas; nenhuma alteração nos dados históricos incorporados.

## Continuidade 10/12 — financiamento mensal e projeto

HEAD anterior `2aa4c61b7895e766068840f245e6d62eda884ef1` (PR #14): [unitários](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48532819763) (363 testes no log Python 3.13, quatro versões aprovadas), [navegador](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48532819884) (107 campos de safra, 18 páginas, 90 cenários de viewport, 417 séries e gerador offline sintético), [pacote](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48532819814) e [privacidade](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48532819758) success; três workflows push também success. Evidência exclusiva desse SHA.

Reprodução isolada com Python Decimal: `D(0)+D("1000000000.12")` sob prec=6 retorna 1.00000E+9; contexto 40 preserva centavos. Novo serializador formata cada prestação diretamente com HALF_UP. `git ls-remote` falhou por DNS; não houve execução integral local. Cinco testes novos em [test_debt_schedule.py](tests/test_debt_schedule.py): invariância sazonal, SAC atravessando exercícios e cauda futura, PRICE com oráculo de valor presente, limites e CLI. Paridade compara CSV exato em dois cenários (36 linhas de três campos), Chromium exporta SAC e importa em projeto, verifica cauda e invalidação. CSP recalculado após verificar hash anterior. CI do novo SHA pendente, inclusive regressão de todas as 18 páginas e gerador offline. Sem novos dados externos.

## Continuidade 10/12 — distribuição mensal de safra

PR #14, HEAD anterior `cefef69e6ef760be89d0d8941f9a45826f2ce216`: [unitários](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48531655489) (360 testes no log Python 3.13; quatro versões aprovadas), [navegador](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48531655349) (18 páginas, 90 viewports, 417 séries, 83 campos de paridade de safra), [pacote](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48531655390) e [privacidade](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48531655424) success. Também passaram os três workflows push. Evidência exclusiva desse SHA, não do novo commit.

Reprodução local isolada (Python Decimal/Fraction e Node Intl.NumberFormat): com precisão 6, o valor 999999999999,99 convertido pelo código anterior produz 100000000000000 centavos em vez de 99999999999999; contexto 40 preserva o inteiro correto. Soma 100 + 1e-70 arredonda para 100 sob precisão 40; nova validação rejeita participação sem resolução de seis casas. Interface anterior arredondava 99,999999% para 100%; novo texto explícito. 500 distribuições inteiras sintéticas conferidas por conservação e desvio inferior a um centavo via Fraction em cálculo isolado, não suíte do repositório.

Três novos testes em [test_integrated_crop_credit.py](tests/test_integrated_crop_credit.py) (inclui 250 distribuições com oráculo racional); ampliados [teste JS](tests/test_browser_crop.cjs), [paridade](scripts/check_crop_parity.py) e [integração Chromium](tests/test_browser_csv_integration.cjs). Hash CSP SHA-256 antigo conferido antes de calcular o novo. Execução integral local não realizada: git ls-remote falhou por DNS. CI do novo SHA pendente; deve executar unittest, paridade, site inteiro e gerador offline conforme AGENTS.md.

## Auditoria de 10/12 — main após integração

Base `8505bcea3cc8958e2980cb8cac5631d3289564b7`: [unitários](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48528733299) quatro versões Python, 354 testes no log 3.13; [pacote](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48528733292), [privacidade](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48528733426) e [Pages](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48528731338) success. Commit `ba43f1477f0dcf9b39b246cfd8702b804e6fb867`: [navegador](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48528291166), [BCB/IBGE](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48528291134), [Conab](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48528291100), [DERAL/IPCA](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48528291208), [ANP](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48528291256) success. A comparação ba43f14..8505bce altera somente CHANGELOG, HANDOFF, PROJECT_STATE e ROADMAP.

Reprodução local de expressões isoladas N01–N03 com Decimal/Fraction, não execução integral do repositório (DNS indisponível). Adicionados seis testes de [limites numéricos](tests/test_numeric_boundaries.py); CI novo pendente no momento da escrita. Com checkout: `python -m unittest discover -s tests -p 'test_numeric_boundaries.py' -v`, suíte integral e workflow browser-demo. Evidência, escopo e limitações: [auditoria de 10/12](docs/auditoria-tecnica-2026-12-10.md).

## Como reproduzir

Na raiz do checkout, com Python 3.10–3.13 para a matriz CI:

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
python -m unittest discover -s tests -p 'test_continuity_docs.py' -v
python scripts/check_privacy.py
```

Com Node 22 e Chromium, conforme o [workflow de navegador](.github/workflows/browser-demo.yml), executar os testes CJS afetados, todos os scripts check_*_parity.py aplicáveis, `python scripts/check_site_structure.py`, `python scripts/check_browser_smoke.py` e o teste Chromium de CSV. No ambiente CI, os scripts de paridade usam PYTHONPATH=src. Use o workflow como referência canônica de comandos. Para distribuição, use [docs/publishing.md](docs/publishing.md) e o [workflow de pacote](.github/workflows/package.yml); build não é publicação.

## Resultados confirmados no GitHub

Base da auditoria: commit cd57e1a2e05474a3ccc3e02307923fa603064581, PR #11. A consulta às execuções em 2026-12-09 retornou status completed e conclusão success para:

| Grupo | Evidência |
| --- | --- |
| Unitários | [48304070148](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48304070148), Python 3.10–3.13; descrição do PR registra 283 testes no log 3.13. |
| Navegador | [48304070340](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48304070340), workflow integral concluído; abrange CJS, paridade, estrutura, smoke e benchmark conforme configuração. |
| Privacidade | [48304070180](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48304070180). |
| Distribuição | [48304070058](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48304070058). |
| Fontes históricas (push) | [48304037056](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48304037056). |

A descrição do PR ainda mencionava a confirmação incompleta do navegador; a consulta posterior à API do GitHub confirmou success nesse mesmo SHA. Não implica certificação externa. Os testes dos custos locais e seus resultados estão registrados em [docs/conab-costs-audit.md](docs/conab-costs-audit.md); cobertura de preços e diesel em [docs/market-data-017.md](docs/market-data-017.md).

## Etapa de continuidade

- Adicionado [teste de documentação](tests/test_continuity_docs.py) à descoberta unittest existente: presença dos sete arquivos, links locais simples para arquivos e entrada no README. Ele é específico do checkout (não exige esses arquivos do pacote publicado); não garante atualidade semântica, validade de âncoras ou disponibilidade de URLs externas.
- Pré-validação documental: conferir nomes e destinos locais contra o inventário da árvore do repositório. Não é execução Python/Chromium. Os testes Python e CI do novo commit precisam de confirmação; nenhuma execução local foi realizada nesta etapa.
- Não foram alterados cálculos, dados históricos ou versão. Registre evidência do novo HEAD após a execução, sem reescrever o resultado anterior.

## Retomada de 09/12 — validação do HEAD documental e R03

O commit `830d917b0c14e88527b517ef5cb7599a3462742d` teve conclusão success nos quatro workflows de pull_request: [unitários 48309252626](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48309252626), [navegador 48309252243](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48309252243), [privacidade 48309252346](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48309252346) e [distribuição 48309252250](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48309252250). Aprovação não equivale a merge.

R03: os 12 logs de normalização da execução [48295907233](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48295907233) foram lidos e seus motivos primários agregados (724). A revisão do leiaute [48289422840](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48289422840) confirma o mesmo hash do arquivo milho2. Novos casos sintéticos em [test_conab_cost_normalization.py](tests/test_conab_cost_normalization.py) verificam rótulos escritos, tipo efetivo, rejeição de rótulo inválido e sistema técnico ausente, coordenadas, residual e limites da tolerância. A alteração deve ser executada pelo workflow existente [normalização local](.github/workflows/normalize-conab-costs.yml), que também valida cada relatório real com o modelo JS. Nenhuma execução Python local nesta rodada; resultados do novo HEAD ainda não confirmados neste registro. Não inferir recuperação de aba por teste sintético.

## R03 — resultado da primeira revisão e próxima rodada

Commit `75a7c8ccf8d3153b28dbaf79f1128ceda906f805`: [normalização 48310134630](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48310134630) concluída com 12/12 jobs success e validação do modelo JS; todos os hashes correspondem à execução 48295907233. Contagens: 985 aceitas, 723 revisões, 12 índices. [Unitários 48310336729](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48310336729), [distribuição 48310336727](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48310336727), [privacidade 48310336489](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48310336489) e [navegador push 48310134539](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48310134539) também concluíram success. O resultado do navegador no evento PR deve ser conferido separadamente.

Novos testes sintéticos verificam cabeçalhos permitidos, rejeição de 160/260 kg e R$/t, diagnóstico de múltiplos erros independentes, manutenção do primeiro motivo e agregação sem valores monetários. O próximo workflow de 12 fontes deve confirmar disposições, hashes, agregados e compatibilidade JS. Não houve execução local; o resultado do novo HEAD ainda não foi verificado neste registro.

## R03 — verificação de múltiplas falhas e unidade nativa

Commit `5b2c02711c7d94b046f1662c5bcea25c9ff725e3`: [12 fontes 48311126633](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48311126633) concluídas success; hashes iguais, contagens 985/723/12, 316 abas com erros de camada e 253 com múltiplos erros. [Unitários 48311140398](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48311140398), [distribuição 48311140248](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48311140248) e [privacidade 48311140275](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48311140275) aprovados; navegador ainda não confirmado nesta consulta.

Novos testes sintéticos: produtividade textual explícita e ambígua, não aceitar texto monetário, R$/t nativo com kg/ha ou t/ha, rejeição de mistura/erro de reconciliação, verificador Fraction com valores adulterados e unidades misturadas. O workflow de normalização agora produz dois JSON temporários e chama [verificador independente](scripts/check_conab_tonne_report.py), além do JS existente. Resultados reais do novo HEAD pendentes; nenhuma execução local.

## R03/R08 — validação parcial, falhas reais e ampliação do site

HEAD `76e24d14efe2118d7c851ddde85faebae2da7948`: [unitários PR](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48311875537), [privacidade](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48311875303) e [distribuição](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48311875359) success. [Normalização](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48311864051) failure: dez jobs success, milho2 e girassol URLError/ENETUNREACH; não houve download nesses dois. [Navegador push](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48311863923) success; log: 18 páginas estáticas, 17 scripts, 266 links locais, 238 rótulos; 18 smoke, 90 casos de viewport, 30 links mercado e cinco páginas de teclado/contraste. [Navegador PR](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48311875422) failure: processo Chromium atividades.html após cerca de 35 s; script anterior não distinguia exceções. A mesma revisão passou no push, mas isso não anula a falha.

Novos testes [test_validation_runner_reliability.py](tests/test_validation_runner_reliability.py) simulam ENETUNREACH, DNS transitório, HTTP 502, recusas 403/404/429, Retry-After, payload inválido, timeout do Chrome com perfil novo, timeout persistente e código de saída. Sem repetição de assertions de conteúdo. Suite CDP amplia teclado/contraste de cinco para 18 páginas e Shift+Tab, compara inventário real. Referências: [Python urllib.error](https://docs.python.org/3/library/urllib.error.html), [Chrome Headless](https://developer.chrome.com/docs/automation-and-testing/headless), [W3C Reflow](https://www.w3.org/WAI/WCAG22/Understanding/reflow), como orientação, não certificação. Próximo CI deve comprovar a expansão; nenhuma execução local nesta rodada.

## Validação de 443a34a e nova etapa transversal

HEAD `443a34af19d6ddb01ce75df2550a9aa6f692f03c`: [unitários PR](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48312930837), [navegador PR](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48312930881), [distribuição](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48312930973), [privacidade](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48312930920), [normalização](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48312919166) e [inspeção](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48312919373) success. Logs: 18 páginas, 17 scripts, 266 links locais, 238 rótulos, 90 casos responsivos, 30 links mercado, 18 páginas de teclado/contraste. Conab: 1.086 aceitas, 622 revisões, 12 índices, 12 hashes iguais.

Novo HEAD: verificação estática de atalho/landmark, CSP e scripts; Chromium em 320 e 1280 px ativa atalho via Tab/Enter e verifica foco/Tab seguinte em cada página, preserva produto e três referências com hash. Orientação [W3C G1](https://www.w3.org/WAI/WCAG21/Techniques/general/G1) e [WCAG 2.4.1](https://www.w3.org/WAI/WCAG22/Understanding/bypass-blocks); não equivale a conformidade completa. [Validador ANP](scripts/check_anp_market_partitions.cjs) confere inventário, hashes, contagens e cada observação através do parser existente; workflow combinado usa pasta temporária e não publica arquivos. Sem execução local nesta rodada; confirmar CI do novo commit, não herdar aprovação.

## PR #13 — evidências e correção da regressão offline

HEAD `dcd4c8e85c4a9873d28ee6069de4963483c09dec`: [navegador PR](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48314579526) success, 18 páginas, 21 scripts, 284 links locais, 238 rótulos, 36 atalhos em 320/1280px, quatro contextos preservados; [privacidade](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48314579389) success; [ANP](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48314537768) success (12 jobs individuais e combinado, 66 partições, 132 séries, 77.467 observações, 33 geografias); [Conab](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48314537766) success (12 hashes, 1.086/622/12).

Falhas verificadas: [unitários](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48314579345) 298 testes em Python 3.12, um erro no test_valid_local_viewer, demais versões canceladas; [distribuição](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48314579366) mesma falha no wheel instalado; [históricos](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48314537732) DERAL/IPCA validados até geração do HTML, depois ValueError Unexpected script structure. Não é falha demonstrada de dados.

Novo HEAD: contrato de scripts/hasheamento original verificado, auxiliar de navegação estritamente conhecido e inalterado; modelo atualizado e hash recalculado, conexão bloqueada. Testes cobrem duas versões de template, digest inválido, auxiliar adulterado, script extra mesmo com digest válido, política duplicada, política insegura e marcadores repetidos. Suite Chromium gera HTML sintético com Python, carrega dados DERAL/IPCA de teste e aciona atalho preservando hash. Nenhuma execução local; CI do novo HEAD deve confirmar todos os resultados. Não herdar aprovação dos checks anteriores.

## Gráficos — evidência offline e próxima regressão

HEAD `a6dc2ea7cda801451fd85b43ab52080437811dab`: [unitários PR](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48317233343) success, 300 testes em Python 3.10–3.13; [distribuição](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48317233317) e [privacidade](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48317233575) success; [históricos](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48317225006) success, 38 séries/12.345 observações DERAL, 388 meses IPCA e HTML real offline; [navegador push](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48317224779) success, 18 páginas, 36 atalhos e fixture offline com CSP. Navegador PR 48317233427 ainda não concluído na consulta inicial.

Novo HEAD: revisão dos 18 HTML por inventário de elementos SVG e barras CSS, implementações em Custos/Mercado/Risco. Chromium deve confirmar três formas e cores correspondentes à legenda, 153 símbolos para 51 referências sintéticas, tabela paginada 50+1, mudança de unidade/célula, limpeza ao filtrar, cartões indefinidos ausentes, escala comum e ocultação de resultado obsoleto no risco, e traços/descrições de Mercado. Scripts de Mercado preservados; CSP de Custos/Risco recalculado após verificar digest anterior. Referência [W3C 1.4.1](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color) e [G111](https://www.w3.org/WAI/WCAG21/Techniques/general/G111); não equivale a certificação. Sem teste local nesta rodada; CI deve comprovar alterações e toda regressão antes de integrar.

## Gráficos CSS — correção da regressão de fixture

HEAD `2434544da9d3c2ed8deba2a2cc4e1b336e4e5a96`: [unitários PR](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48318333963), [distribuição](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48318333975), [privacidade](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48318333900), [históricos](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48318322812) e [Conab](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48318322762) success, Conab 12/12 e 1.086/622/12. [Navegador PR](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48318334038) e [push](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48318322903) failure: testes estáticos, paridade, 18 smoke e novo teste de 153 marcadores/51 referências passaram; depois timeout em reference import with previous filter. O novo cenário havia limpado o filtro inexistente. O teste restaura explicitamente o filtro e aguarda status do arquivo de duas referências, preservando o teste original. A suite seguinte não foi alcançada nos runs falhos.

Novo HEAD: as quatro páginas com barras CSS têm legendas e escalas comuns e ocultação de resultados obsoletos/inválidos; Orçamento omite cartões de denominador indefinido. Teste de navegador lê valores monetários visíveis, calcula escala e largura/direção independentemente e compara com as barras; verifica estados zero/inválido/alterado e restauração. CSP original e código de modelos pré-DOM conferidos antes de recalcular hashes. CI deve revalidar todas as 18 páginas e a geração offline. Nenhuma execução local; não afirmar aprovação antecipada.

## Continuidade — consulta do HEAD 40d7814 em 09/12/2026

HEAD `40d7814db2d7c0d417c8ff9a03bd18cc434470c0`, PR #13: [unitários PR](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48329319001), [distribuição](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48329318825) e [privacidade](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48329318869) concluíram success. [Navegador PR](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48329318843) e [push](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48329305627) concluíram failure. [Unitários push](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48329305535) e [privacidade push](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48329305575) também concluíram success. No log do job 148393061962, o passo `node tests/test_browser_csv_integration.cjs` confirmou a regressão de importação Conab, 417 séries, 63 categorias e 18 páginas em smoke; falhou depois com `AssertionError: scale minimum matches data` em `assertBarGeometry` (linha 1076, chamada 1088, orçamento `index.html`). A causa ainda não foi reproduzida: comparar a escala monetária realmente renderizada e o oráculo, inclusive o sinal/posição do símbolo de moeda e a formatação pt-BR; não alterar cálculos ou enfraquecer a asserção sem evidência. As verificações posteriores não foram alcançadas.

A revisão documental conferiu os sete arquivos na branch, README, teste de continuidade e workflow unittest. Ampliada a cobertura do teste de links de entrada para os sete documentos e adicionado checklist de PR. Não houve execução local de Python/Chromium nesta rodada; confirmar o CI do novo HEAD. Nenhum dado ou cálculo alterado, nem correção alegada do erro de barras. Não herdar aprovação de 40d7814.

## Recuperação e correção R08 / CSV Windows em 09/12/2026 (base 41bdf3c)

Base verificada: `41bdf3c61ff91dd0550bea57ea7d7b9f229a5875` (`feature/site-and-market-quality-018`, PR #13). Ambiente local: Windows com Python 3.13.7 e Google Chrome headless; Node.js indisponível neste ambiente.

- **Reprodução R08 (Chrome headless real):** o `--dump-dom` das quatro páginas de barras CSS (`index.html`, `investimentos.html`, `liquidez.html`, `maquinas.html`) confirmou que `Intl.NumberFormat("pt-BR", {style: "currency", currency: "BRL"})` formata limites negativos como `-R$\u00a0...` (por exemplo `-R$\u00a046.825,00` em `index.html`), enquanto `assertBarGeometry` em [test_browser_csv_integration.cjs](tests/test_browser_csv_integration.cjs) buscava `"-46.825,00"` via `toLocaleString`. Corrigida a extração e verificação numérica independente dos dois limites em R$ sem alterar cálculos das páginas nem relaxar tolerâncias; conferida por script auxiliar contra o DOM real das quatro páginas no Chrome.
- **Correção Windows CRLF/UTF-8:** na baseline `41bdf3c`, `python -m unittest discover -s tests -v` registrou 299 aprovações e 1 erro em `test_bounded_input_and_utf8` (`test_budget_io.py`) devido à tradução `\n` -> `\r\n` no Windows sobre `budget_template_csv()`. Corrigidos [cli.py](src/agrofinbr/cli.py) (`_write_utf8` nos comandos CSV com CRLF) e [test_budget_io.py](tests/test_budget_io.py) (`newline=""` e novo teste em subprocesso `budget-template`).
- **Executado localmente após as alterações:**
  - `python -m unittest discover -s tests -v` (`PYTHONPATH=src`): **301/301 testes aprovados**.
  - `python -m unittest discover -s tests -p "test_continuity_docs.py" -v`: **3/3 testes aprovados**.
  - `python scripts/check_privacy.py`: **268 arquivos rastreados verificados (aprovado)**.
  - `python examples/farm_scenario.py`: **executado com saída esperada (aprovado)**.
  - Verificação estática equivalente a [check_site_structure.py](scripts/check_site_structure.py) (HTML, 18 páginas, 21 scripts, 284 links locais, 238 rótulos, CSP e hashes SHA-256; sem `node --check`): **aprovada**.
  - Smoke equivalente a [check_browser_smoke.py](scripts/check_browser_smoke.py) no Chrome headless local: **18/18 páginas aprovadas**.
- **Não executado localmente (limitação do ambiente — Node.js ausente):** `node --check`, todos os testes `.cjs` completos (incluindo `tests/test_browser_csv_integration.cjs` via CDP/Node), scripts `check_*_parity.py`, `scripts/sync_study_browser.cjs` e `scripts/benchmark_stability.py`. Aprovação completa depende da execução do workflow [browser-demo.yml](.github/workflows/browser-demo.yml) e demais workflows no GitHub Actions para o novo HEAD.

## CI do HEAD 8dd049d e ciclo de endurecimento numérico (09/12/2026)

- **CI confirmado no GitHub Actions para `8dd049dd02acdf941804db7d963ddb65251ffd1c` (PR #13):** 7/7 execuções `completed/success` — [Unit tests PR](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48338030324), [Unit tests push](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48338006101), [Browser calculator checks PR](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48338030427), [Browser calculator checks push](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48338006138), [Privacy PR](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48338030604), [Privacy push](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48338006290) e [Build and validate distribution](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48338030068). Desbloqueio R08 confirmado em Chromium + Node 22.
- **Ciclo 2 sobre a base `8dd049d`:** [finance.py](src/agrofinbr/finance.py), [livestock.py](src/agrofinbr/livestock.py), [debt_schedule.py](src/agrofinbr/debt_schedule.py), [scenarios.py](src/agrofinbr/scenarios.py), [test_livestock.py](tests/test_livestock.py) e [test_math_oracles.py](tests/test_math_oracles.py).
- **Executado localmente após as alterações (Windows, Python 3.13.7, Chrome headless, sem Node.js):**
  - `python -m unittest discover -s tests -v` (`PYTHONPATH=src`): **308/308 testes aprovados** (inclui 7 novos conjuntos de oráculos racionais, invariância sob `ctx.prec = 6`, casos do [roteiro de revisão](docs/review-protocol.md), validação de `debt_schedule` e legenda/escala de `scenario_html`).
  - `python -m unittest discover -s tests -p "test_continuity_docs.py" -v`: **3/3 testes aprovados**.
  - `python scripts/check_privacy.py`: **268 arquivos rastreados verificados (aprovado)**.
  - `python examples/farm_scenario.py` e `python examples/stress_report.py`: **executados sem erro**.
  - Renderização de `scenario_html` em Chrome headless local: **aprovada** (`chart-key`, `chart-scale`, zero violações de CSP).
- **Não executado localmente:** `browser-demo.yml` (`.cjs`/Node/paridade/benchmark) para o novo commit; confirmar todas as execuções do GitHub Actions após o push.

## CI do HEAD 5d0f408 e integração safra-crédito-liquidez em 09/12/2026 (R07)

- **CI confirmado no GitHub Actions para `5d0f40842b95627c929801fe4838ea8556585f71` (PR #13):** 7/7 execuções `completed/success` — [Unit tests PR](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48340137536), [Unit tests push](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48340118011), [Browser calculator checks PR](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48340136607), [Browser calculator checks push](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48340117660), [Privacy PR](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48340136752), [Privacy push](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48340117744) e [Build and validate distribution](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48340136511).
- **Ciclo 3 (R07) sobre a base `5d0f408`:** [integration.py](src/agrofinbr/integration.py), [__init__.py](src/agrofinbr/__init__.py), [test_integrated_crop_credit.py](tests/test_integrated_crop_credit.py), [integrated_crop_credit.py](examples/integrated_crop_credit.py) e [integration.md](docs/integration.md).
- **Executado localmente após as alterações (Windows, Python 3.13.7, sem Node.js):**
  - `python -m unittest discover -s tests -v` (`PYTHONPATH=src`): **313/313 testes aprovados** (inclui alocação racional de centavos em cronogramas multimês, horizonte parcial, separação de receita diferida/COE excluído/COT-CT não caixa, quebra total de safra, crédito fixo entre base e estresse e invariância em `prec=6`).
  - `python -m unittest discover -s tests -p "test_continuity_docs.py" -v`: **3/3 testes aprovados**.
  - `python examples/integrated_crop_credit.py`: **executado sem erro**.
  - `python scripts/check_privacy.py`: **271 arquivos rastreados verificados (aprovado)**.
- **Não executado localmente:** workflow [browser-demo.yml](.github/workflows/browser-demo.yml) no GitHub Actions para o novo commit; confirmar todas as execuções após o push.

## Auditoria completa de dados, hashes e interface em 09/12/2026 (Ciclo 4)

- **CI confirmado no GitHub Actions para `7233821ac7dfac7835e9f8edf4541f8171a98b07` (PR #13):** **14/14 execuções `completed/success`** nos eventos `pull_request` e `push` (Unit tests 3.10–3.13, Browser calculator checks, Privacy and distribution safeguards, Build and validate distribution, Inspect and verify official historical data).
- **Escopo alterado na base `5dd624d`:** [.gitattributes](.gitattributes) (`eol=lf` para `docs/market-data/*.json`), [comparar.html](docs/comparar.html), [continuidade.html](docs/continuidade.html), [safra.html](docs/safra.html), [pecuaria.html](docs/pecuaria.html), [decisoes.html](docs/decisoes.html), [mercado.html](docs/mercado.html), [test_data_and_site_integrity.py](tests/test_data_and_site_integrity.py) e [auditoria de 09/12](docs/auditoria-dados-e-qualidade-2026-12-09.md).

## CLI R07 e cronograma multimês de safra no navegador (Ciclo 5, 09/12/2026)

- **Escopo alterado (base `7233821`):** [cli.py](src/agrofinbr/cli.py) (`scheduled-crop-cash`, `integrated-crop-plan`), [safra.html](docs/safra.html) (`scheduledCropCash`, seletor simples/parcelado por mês e CSP SHA-256 recalculado), [test_integrated_crop_credit.py](tests/test_integrated_crop_credit.py), [test_browser_crop.cjs](tests/test_browser_crop.cjs), [check_crop_parity.py](scripts/check_crop_parity.py), [test_browser_csv_integration.cjs](tests/test_browser_csv_integration.cjs) e [integration.md](docs/integration.md).
- **Resultado no GitHub Actions para `b3d42439ab47601be9bf7f8c46d27da11e350449` (PR #13):** Unit tests (`48354132194`, `48354118140`), Privacy (`48354131910`, `48354118945`) e Build and validate distribution (`48354132453`) concluíram `success`; `Browser calculator checks` (`48354132140` PR, `48354118343` push) concluiu `failure` no passo `Run node tests/test_browser_crop.cjs` por erro de expectativa no caso sintético de maior resto da linha 41 (`20001n` no mês 4 em vez de `35001n` no mês 1).

## Correção P0 do CI e paridade núcleo R10 (Ciclo 6, 09/12/2026)

- **Escopo alterado (base `b3d4243` -> `aab3254`):** corrigida a asserção da linha 41 em [test_browser_crop.cjs](tests/test_browser_crop.cjs) (`[35001n, 25000n, 20000n, 20000n]`), adicionadas saídas de referência JSON em [test_browser_demo.cjs](tests/test_browser_demo.cjs), [test_browser_livestock.cjs](tests/test_browser_livestock.cjs) e [test_browser_investment.cjs](tests/test_browser_investment.cjs), criado [check_core_parity.py](scripts/check_core_parity.py) (263 campos em `index.html`, `pecuaria.html` e `investimentos.html`), conectado ao [browser-demo.yml](.github/workflows/browser-demo.yml), e adicionado o teste unitário em [test_math_oracles.py](tests/test_math_oracles.py).
- **Resultado no GitHub Actions para `aab32541e541e3c6d2f356b9e5418f65f4d1ed35` (PR #13):** Unit tests (`48355459022`, `48355444177`), Privacy (`48355459080`, `48355443976`) e Build/package (`48355458934`) concluíram `success`; `Browser calculator checks` (`48355460861`, `48355444194`) aprovou `test_browser_crop.cjs` e os 14 scripts de paridade existentes, falhando no passo 35 (`check_core_parity.py`).
- **Reprodução local e correção após `aab3254` (Windows, Python 3.13.7, Chrome V8 headless, sem Node.js):** a execução local das funções puras de `index.html`, `pecuaria.html` e `investimentos.html` no Chrome V8 identificou divergência apenas em `irrStatus` (`"Calculada"` em `docs/investimentos.html` vs. `"ok"` em Python). Adicionado `IRR_STATUS_MAP = {"ok": "Calculada"}` em [check_core_parity.py](scripts/check_core_parity.py) e atualizado [test_math_oracles.py](tests/test_math_oracles.py); nova execução no Chrome V8 aprovou **263/263 campos** (`budget` 66, `livestock` 26, `investment` 171). Nenhuma página HTML foi alterada.
  - `python -m unittest discover -s tests -v` (`PYTHONPATH=src`): **319/319 testes aprovados**.
  - `python -m unittest tests/test_continuity_docs.py tests/test_data_and_site_integrity.py -v`: **6/6 testes aprovados**.
  - `python scripts/check_privacy.py`: **275 arquivos rastreados verificados (aprovado)**.
- **Não executado localmente:** `node --check`, suíte `.cjs` sob Node 22, execução CLI via subprocesso Node de `check_*_parity.py`, `test_browser_csv_integration.cjs` e `benchmark_stability.py` (dependem de Node.js/Chromium no GitHub Actions após o push).

## Relatório HTML integrado e padronização `-R$` em `reporting.py` (Ciclo 7, 09/12/2026)

- **CI confirmado no GitHub Actions para `36f0db8427cd0e6996ff73efd1004467951502a7` (PR #13):** **13/13 execuções `completed/success`** nos eventos `pull_request` e `push`, incluindo [Browser calculator checks PR (`48359766905`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48359766905) e [Browser calculator checks push (`48359751401`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48359751401) validando `test_browser_crop.cjs`, `check_crop_parity.py` e `check_core_parity.py` após o push.
- **Resultado parcial consultado em `8eacf794d5b2e36d55a060484cc7e52f2dbbec3e` (PR #13):** Unit tests (`48371204678`, `48371191321`), Privacy (`48371204679`, `48371191082`) e Build/package (`48371204950`) concluíram `success`; `Browser calculator checks` seguia `in_progress` antes do limite horário da API pública.

## Blindagem de precisão `prec=6`, CLI UTF-8 no Windows e zero assinado (Ciclo 8, 09/12/2026)

- **CI confirmado no GitHub Actions para `9d277b13948311bc2dbcc5157a07de01693e8239` (PR #13):** **13/13 execuções `completed/success`** nos eventos `pull_request` e `push`, incluindo [Browser calculator checks PR (`48372709773`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48372709773), [Browser calculator checks push (`48372691271`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48372691271), [Unit tests PR (`48372710838`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48372710838), [Unit tests push (`48372691264`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48372691264), [Privacy PR (`48372709628`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48372709628), [Privacy push (`48372691256`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48372691256) e [Build and validate distribution (`48372709755`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48372709755).

## Integridade, layout e acessibilidade nas 18 páginas do site (Ciclo 9, 09/12/2026)

- **CI confirmado no GitHub Actions para `346e60ac122483d29bc337187e4c599ecc1e859a` (PR #13):** **26/26 execuções `completed/success`** em 9 suites de workflow: [Browser calculator checks push (`48376668178`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48376668178) e [PR (`48376687639`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48376687639), [Inspect and verify official historical data (`48376668187`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48376668187), [Normalize official Conab costs locally (`48376668216`, 12/12 arquivos)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48376668216), [Unit tests push (`48376668302`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48376668302) e [PR (`48376687073`, Python 3.10–3.13)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48376687073), [Privacy push (`48376668517`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48376668517) e [PR (`48376687221`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48376687221), e [Build and validate distribution (`48376687074`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48376687074).

## Referências de custos Conab e preços compatíveis em Python, CLI e paridade JS (Ciclo 10, 09/12/2026)

- **Escopo alterado (base `346e60a`):** [cost_reference.py](src/agrofinbr/cost_reference.py), [reporting.py](src/agrofinbr/reporting.py) (`cost_comparison_html`), [__init__.py](src/agrofinbr/__init__.py), [cli.py](src/agrofinbr/cli.py) (`cost-references`, `cost-compare`), [test_cost_reference.py](tests/test_cost_reference.py), [test_math_oracles.py](tests/test_math_oracles.py), [test_browser_economics.cjs](tests/test_browser_economics.cjs), [check_economics_parity.py](scripts/check_economics_parity.py) e [integration.md](docs/integration.md). Nenhuma página em `docs/*.html` foi alterada.
- **Executado localmente após as alterações finais (Windows, Python 3.13.7, Chrome V8 headless, sem Node.js):**
  - `python -m unittest discover -s tests -v` (`PYTHONPATH=src`): **328/328 testes aprovados** (inclui 5 conjuntos novos em `test_cost_reference.py` cobrindo leitura/corrupção, roundtrip portável `<= 32 KiB`, confirmação explícita, 4 faixas de cobertura, proteção contra divisão por zero, neutralização CSV, escape HTML/CSP, relatório vazio sem gráfico e subprocessos CLI sob `PYTHONUTF8=0`, além do novo oráculo exato `Fraction` e invariância em `prec=6` em `test_math_oracles.py`).
  - `python -m unittest tests/test_continuity_docs.py tests/test_data_and_site_integrity.py -v` (`PYTHONPATH=src`): **6/6 testes aprovados**.
  - `python scripts/check_privacy.py`: verificado sem violações nos arquivos rastreados e novos.
  - Verificação local equivalente em Chrome V8 headless sobre as funções puras de `docs/custos.html`, sintaxe de [test_browser_economics.cjs](tests/test_browser_economics.cjs), asserções equivalentes de [check_economics_parity.py](scripts/check_economics_parity.py) e renderização DOM de `cost_comparison_html`: aprovada.
- **Não executado localmente:** `node --check`, execução direta em Node 22 de `tests/test_browser_economics.cjs` e `scripts/check_economics_parity.py`, suíte CDP completa em Chromium (`tests/test_browser_csv_integration.cjs`) e `benchmark_stability.py` no GitHub Actions após o push.

## Padronização visual de 2 casas decimais e apresentação de dados (Ciclo 11, 09/12/2026)

- **Escopo alterado (base `2a848c5`):** [mercado.html](docs/mercado.html), [comparar.html](docs/comparar.html), [decisoes.html](docs/decisoes.html), [planejamento.html](docs/planejamento.html), [safra.html](docs/safra.html), [liquidez.html](docs/liquidez.html), CSS visual nas 18 páginas `docs/*.html` (hashes CSP atualizados nas 6 páginas com edição de exibição JS; 12 scripts inalterados), [reporting.py](src/agrofinbr/reporting.py) (`_number` com 2 casas decimais pt-BR e listrado `tbody`), [test_browser_csv_integration.cjs](tests/test_browser_csv_integration.cjs), [test_integrated_crop_credit.py](tests/test_integrated_crop_credit.py) e [test_data_and_site_integrity.py](tests/test_data_and_site_integrity.py).
- **Executado localmente após as alterações finais (Windows, Python 3.13.7, Chrome V8 headless, sem Node.js):**
  - `python -m unittest discover -s tests -v` (`PYTHONPATH=src`): **328/328 testes aprovados**.
  - `python -m unittest tests/test_continuity_docs.py tests/test_data_and_site_integrity.py -v` (`PYTHONPATH=src`): **6/6 testes aprovados** (incluindo guarda permanente de `<= 2` casas decimais nos formatadores de exibição e preservação de `build_market_offline.template_contract` / `comparar.html` / bloco compartilhado Conab).
  - `python scripts/check_privacy.py`: verificado sem violações.
  - Auditoria estática HTML/CSP/hashes/links e smoke Chrome headless nas **18/18 páginas**, verificação de sintaxe V8 de [test_browser_csv_integration.cjs](tests/test_browser_csv_integration.cjs), e inspeção de DOM + capturas visuais Chrome de [mercado.html](docs/mercado.html) servida localmente com o arquivo histórico real (`7.309` observações CEPEA `boi`): zero valores >2 decimais no perfil histórico, sazonalidade e ciclo bovino, sem colisão no eixo X de `cattle-chart`.
- **Não executado localmente:** `node --check`, suíte `.cjs` completa no Node 22 / Chromium CDP (`test_browser_csv_integration.cjs`), scripts `check_*_parity.py` e `benchmark_stability.py` no GitHub Actions após o push.

## CI de `55359cd`, endurecimento DERAL/IPCA e acabamento visual (Ciclo 12, 09/12/2026)

- **CI confirmado no GitHub Actions para `55359cd60da94c45f023154c490d0052e9e86afa` (PR #13):** **25/26 checks aprovados**, validando no ambiente real os Ciclos 10 e 11 — [Browser calculator checks push (`48420170690`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48420170690) e [PR (`48420181596`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48420181596) (inclui `check_economics_parity.py` e a suíte CDP completa após o arredondamento de 2 casas), [Unit tests push (`48420170655`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48420170655) e [PR (`48420181559`, Python 3.10–3.13)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48420181559), [Privacy push (`48420170855`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48420170855) e [PR (`48420181498`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48420181498), [Build and validate distribution (`48420181488`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48420181488) e [Normalize official Conab costs locally (`48420170832`, 12/12)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48420170832). Falha única: [Inspect and verify official historical data (`48420170737`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48420170737).
- **Escopo alterado (base `55359cd`):** [inspect_deral_history.py](scripts/inspect_deral_history.py), [test_validation_runner_reliability.py](tests/test_validation_runner_reliability.py), [mercado.html](docs/mercado.html), [hedge.html](docs/hedge.html), [investimentos.html](docs/investimentos.html) e [comparar.html](docs/comparar.html) (CSP recalculado nas 4 páginas; demais 14 inalteradas).
- **Executado localmente após as alterações finais (Windows, Python 3.13.7, Chrome headless, sem Node.js):**
  - `python -m unittest discover -s tests -v` (`PYTHONPATH=src`): **331/331 testes aprovados** (inclui 3 novos conjuntos em `DeralHistoricalRunnerTests`).
  - `python -m unittest tests/test_continuity_docs.py tests/test_data_and_site_integrity.py tests/test_validation_runner_reliability.py -v` (`PYTHONPATH=src`): **15/15 testes aprovados**.
  - `python scripts/check_privacy.py`: **277 arquivos rastreados verificados (aprovado)**.
  - Auditoria estática HTML/CSP/hashes/links e smoke Chrome headless nas **18/18 páginas**, além de teste local de `build_market_offline.render_local_market` combinado a `inspect_deral_history.render_local_viewer`: aprovados.
- **Não executado localmente:** `node --check`, suíte `.cjs` completa sob Node 22 / Chromium CDP e `inspect_deral_history.py` com instalação opcional `xlrd` sobre a planilha real no GitHub Actions após o push.

## CI de `27fbfa0` e correção das regressões `simpleChart`/`sys.path` (Ciclo 13, 09/12/2026)

- **CI consultado no GitHub Actions para `27fbfa0dcc983618bd7226e266f2901b5de4af45` (PR #13):** **12/26 checks aprovados**, com destaque para a recuperação de [Inspect and verify official historical data (`48426114910`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48426114910) (`completed/success`), além de [Unit tests push (`48426115476`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48426115476) e [PR (`48426125076`, Python 3.10–3.13)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48426125076), [Privacy push (`48426114830`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48426114830) e [PR (`48426125297`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48426125297), e [Build and validate distribution (`48426125351`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48426125351). Falhas identificadas em: (1) [Normalize official Conab costs locally (`48426114847`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48426114847) (12/12 jobs no comando `python -m unittest discover -s tests -p test_validation_runner_reliability.py -v` executado sem `PYTHONPATH=src`) e (2) [Browser calculator checks push (`48426114917`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48426114917) e [PR (`48426124778`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48426124778) em `node tests/test_browser_csv_integration.cjs` (ausência de `return n;` em `tag` dentro de `simpleChart` em `docs/mercado.html`).
- **Escopo alterado (base `27fbfa0`):** [test_validation_runner_reliability.py](tests/test_validation_runner_reliability.py) (`src/` inserido em `sys.path`), [mercado.html](docs/mercado.html) (`return n;` em `tag` de `simpleChart` e CSP SHA-256 recalculado) e documentos de continuidade.
- **Executado localmente após as alterações finais (Windows, Python 3.13.7, Chrome headless, sem Node.js):**
  - `python -m unittest discover -s tests -p test_validation_runner_reliability.py -v` **sem `PYTHONPATH`** (comando idêntico ao de `normalize-conab-costs.yml`): **9/9 testes aprovados**.
  - `python -m unittest discover -s tests -v` (`PYTHONPATH=src`): **331/331 testes aprovados**.
  - `python scripts/check_privacy.py`: aprovado sem violações.
  - Auditoria estática HTML/CSP/hashes/links e smoke Chrome headless nas **18/18 páginas**, verificação de `build_market_offline.template_contract`, e renderização ao vivo de [mercado.html](docs/mercado.html)#boi servida localmente em Chrome headless (`#quote` em 2 casas decimais, `115` tooltips `<circle><title>` em `#cattle-chart`, `2026-Q2` em `#cattle-metrics` e todos os gráficos SVG populados): aprovados.
- **Não executado localmente:** execução completa em Node 22 / Chromium CDP (`tests/test_browser_csv_integration.cjs`) e matriz de 12 planilhas reais Conab com `xlrd` (`normalize-conab-costs.yml`), que aguardam confirmação no GitHub Actions após o push.

## CI 26/26 verde em `ce41fdd` + `hedge_report_html` e CLI `hedge` (Ciclo 14, 09/12/2026)

- **CI confirmado no GitHub Actions para `ce41fdd5d24ccf5ccc85343af751372a6968c161` (PR #13):** **26/26 checks `completed/success` em todas as 9 suites**:
  - [Normalize official Conab costs locally (`48429178744`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48429178744): 12/12 fontes Conab aprovadas (`soja`, `milho1`, `milho2`, `arabica`, `conilon`, `frango`, `trigo`, `sorgo`, `aveia`, `cevada`, `canola`, `girassol`).
  - [Unit tests push (`48429178758`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48429178758) e [Unit tests PR (`48429189228`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48429189228): Python 3.10–3.13 aprovados (8/8 jobs).
  - [Inspect and verify official historical data (`48429178779`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48429178779): aprovado.
  - [Privacy push (`48429178882`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48429178882) e [Privacy PR (`48429189259`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48429189259): aprovados.
  - [Browser calculator checks push (`48429178905`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48429178905) e [PR (`48429189171`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48429189171): aprovados.
  - [Build and validate distribution (`48429189130`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48429189130): aprovado.
- **Escopo alterado no Ciclo 14 (base `ce41fdd`):** [reporting.py](src/agrofinbr/reporting.py) (`hedge_report_html`), [__init__.py](src/agrofinbr/__init__.py), [cli.py](src/agrofinbr/cli.py) (`hedge`), [test_hedge.py](tests/test_hedge.py), [integration.md](docs/integration.md) e documentos de continuidade. Todas as 18 páginas `docs/*.html` permaneceram inalteradas.
- **Executado localmente após as alterações finais (Windows, Python 3.13.7, Chrome headless, sem Node.js):**
  - `python -m unittest discover -s tests -v` (`PYTHONPATH=src`): **334/334 testes aprovados** (inclui 3 novos testes de relatório HTML, estado zero/XSS/validação e CLI `PYTHONUTF8=0` em `test_hedge.py`).
  - `python -m unittest discover -s tests -p test_validation_runner_reliability.py -v` (sem `PYTHONPATH`): **9/9 testes aprovados**.
  - `python scripts/check_privacy.py`: aprovado sem violações.
  - Renderização DOM de `hedge_report_html` em Chrome headless (`#chart-key`, `#chart-scale`, `#hedge-chart`, escala comum e cartões): aprovada.
- **Não executado localmente:** matriz Node 22/Chromium CDP (`browser-demo.yml`), instalação de wheel (`package.yml`) e matriz Conab (`normalize-conab-costs.yml`) no GitHub Actions para o novo HEAD (arquivos JS/HTML não alterados nesta etapa).

## CI 13/13 verde em `23ba4d1` + `market_profile_html`, `market-profile` e `market-correlation` (Ciclo 15, 09/12/2026)

- **CI confirmado no GitHub Actions para `23ba4d125582729f56688a07a527830d6f0e3029` (PR #13):** **13/13 checks `completed/success` em todas as 7 suites acionadas**:
  - [Browser calculator checks push (`48430549999`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48430549999) e [PR (`48430558119`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48430558119): aprovados.
  - [Unit tests push (`48430550203`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48430550203) e [Unit tests PR (`48430558166`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48430558166): Python 3.10–3.13 aprovados (8/8 jobs).
  - [Privacy push (`48430550219`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48430550219) e [Privacy PR (`48430558011`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48430558011): aprovados.
  - [Build and validate distribution (`48430558157`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48430558157): aprovado.
- **Escopo alterado no Ciclo 15 (base `23ba4d1`):** [reporting.py](src/agrofinbr/reporting.py) (`_validate_report_title`, `market_profile_html`), [__init__.py](src/agrofinbr/__init__.py), [cli.py](src/agrofinbr/cli.py) (`market-profile`, `market-correlation`), [test_price_profile.py](tests/test_price_profile.py), [test_market_correlation.py](tests/test_market_correlation.py), [integration.md](docs/integration.md) e documentos de continuidade. Todas as 18 páginas `docs/*.html` permaneceram inalteradas.
- **Executado localmente após as alterações finais (Windows, Python 3.13.7, Chrome headless, sem Node.js):**
  - `python -m unittest discover -s tests -v` (`PYTHONPATH=src`): **337/337 testes aprovados** (inclui 3 novos testes em `test_price_profile.py` e `test_market_correlation.py` cobrindo `market_profile_html`, estado vazio/XSS/validação e CLI `PYTHONUTF8=0`).
  - `python -m unittest discover -s tests -p test_validation_runner_reliability.py -v` (sem `PYTHONPATH`): **9/9 testes aprovados**.
  - `python scripts/check_privacy.py`: aprovado sem violações.
  - Renderização DOM de `market_profile_html` em Chrome headless (tabela pt-BR em 2 casas decimais, `—` para série única e CSP `default-src 'none'`): aprovada.
- **Não executado localmente:** matriz Node 22/Chromium CDP (`browser-demo.yml`), instalação de wheel (`package.yml`) e workflows Python 3.10–3.13 no GitHub Actions após o push.

## CI 13/13 verde em `dbb42cc` + relatórios HTML de consolidação e diagnóstico (Ciclo 16, 09/12/2026)

- **CI confirmado no GitHub Actions para `dbb42ccd3c8d66853abd5c957547f029649e286d` (PR #13):** **13/13 checks `completed/success` em todas as 7 suites acionadas**:
  - [Unit tests push (`48431724093`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48431724093) e [Unit tests PR (`48431735821`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48431735821): Python 3.10–3.13 aprovados (8/8 jobs).
  - [Browser calculator checks push (`48431724150`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48431724150) e [PR (`48431736243`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48431736243): aprovados.
  - [Privacy push (`48431724251`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48431724251) e [PR (`48431736201`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48431736201): aprovados.
  - [Build and validate distribution (`48431736177`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48431736177): aprovado.
- **Escopo alterado no Ciclo 16 (base `dbb42cc`):** [reporting.py](src/agrofinbr/reporting.py) (`_signed_bar_rows_and_scale`, `whole_farm_report_html`, `financial_diagnosis_report_html`), [__init__.py](src/agrofinbr/__init__.py), [cli.py](src/agrofinbr/cli.py) (`--html`/`--title` em `whole-farm` e `financial-diagnosis`), [test_wholefarm.py](tests/test_wholefarm.py), [test_diagnosis.py](tests/test_diagnosis.py), [test_farm_io.py](tests/test_farm_io.py), [integration.md](docs/integration.md) e documentos de continuidade. Todas as 18 páginas `docs/*.html` permaneceram inalteradas.
- **Executado localmente após as alterações finais (Windows, Python 3.13.7, Chrome headless, sem Node.js):**
  - `python -m unittest discover -s tests -v` (`PYTHONPATH=src`): **340/340 testes aprovados** (inclui 3 novos testes em `test_wholefarm.py`, `test_diagnosis.py` e `test_farm_io.py`).
  - `python -m unittest discover -s tests -p test_validation_runner_reliability.py -v` (sem `PYTHONPATH`): **9/9 testes aprovados**.
  - `python scripts/check_privacy.py`: aprovado sem violações.
  - Renderização DOM de `whole_farm_report_html` e `financial_diagnosis_report_html` em Chrome headless (CSP `default-src 'none'`, cartões `.metric`, gráfico `#wholefarm-chart` e tabelas pt-BR em 2 casas decimais): aprovada.
- **Não executado localmente:** matriz Node 22/Chromium CDP (`browser-demo.yml`), instalação de wheel (`package.yml`) e workflows Python 3.10–3.13 no GitHub Actions após o push.

## CI 13/13 verde em `87cba22` + relatórios HTML de risco e safra (Ciclo 17, 09/12/2026)

- **CI confirmado no GitHub Actions para `87cba22500a12177c95e513ffa8f3687ac8b4d4d` (PR #13):** **13/13 checks `completed/success` em todas as 7 suites acionadas**:
  - [Privacy push (`48433063717`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48433063717) e [Privacy PR (`48433075346`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48433075346): aprovados.
  - [Browser calculator checks push (`48433063759`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48433063759) e [PR (`48433075362`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48433075362): aprovados.
  - [Unit tests push (`48433063867`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48433063867) e [Unit tests PR (`48433075361`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48433075361): Python 3.10–3.13 aprovados (8/8 jobs).
  - [Build and validate distribution (`48433075284`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48433075284): aprovado.
- **Escopo alterado no Ciclo 17 (base `87cba22`):** [reporting.py](src/agrofinbr/reporting.py) (`risk_report_html`, `crop_season_report_html`), [__init__.py](src/agrofinbr/__init__.py), [cli.py](src/agrofinbr/cli.py) (`--html`/`--title` em `risk` e `crop-season`), [test_risk.py](tests/test_risk.py), [test_crop.py](tests/test_crop.py), [integration.md](docs/integration.md) e documentos de continuidade. Todas as 18 páginas `docs/*.html` permaneceram inalteradas.
- **Executado localmente após as alterações finais (Windows, Python 3.13.7, Chrome headless, sem Node.js):**
  - `python -m unittest discover -s tests -v` (`PYTHONPATH=src`): **344/344 testes aprovados** (inclui 4 novos testes em `test_risk.py` e `test_crop.py`).
  - `python -m unittest discover -s tests -p test_validation_runner_reliability.py -v` (sem `PYTHONPATH`): **9/9 testes aprovados**.
  - `python scripts/check_privacy.py`: aprovado sem violações.
  - Renderização DOM de `risk_report_html` e `crop_season_report_html` em Chrome headless (CSP `default-src 'none'`, gráficos `#risk-chart` e `#crop-chart`, cartões `.metric` e tabelas pt-BR em 2 casas decimais): aprovada.
- **Não executado localmente:** matriz Node 22/Chromium CDP (`browser-demo.yml`), instalação de wheel (`package.yml`) e workflows Python 3.10–3.13 no GitHub Actions após o push.

## CI 13/13 verde em `e8570d8` + relatórios HTML de liquidez e máquinas (Ciclo 18, 09/12/2026)

- **CI confirmado no GitHub Actions para `e8570d8681652f9d5afde9391639e440bbadeb95` (PR #13):** **13/13 checks `completed/success` em todas as 7 suites acionadas**:
  - [Privacy push (`48434207282`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48434207282) e [Privacy PR (`48434214992`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48434214992): aprovados.
  - [Browser calculator checks push (`48434207375`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48434207375) e [PR (`48434214924`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48434214924): aprovados.
  - [Unit tests push (`48434207715`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48434207715) e [Unit tests PR (`48434214862`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48434214862): Python 3.10–3.13 aprovados (8/8 jobs).
  - [Build and validate distribution (`48434214915`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48434214915): aprovado.
- **Escopo alterado no Ciclo 18 (base `e8570d8`):** [reporting.py](src/agrofinbr/reporting.py) (`liquidity_report_html`, `machinery_report_html`), [__init__.py](src/agrofinbr/__init__.py), [cli.py](src/agrofinbr/cli.py) (`--html`/`--title` em `liquidity` e `machinery`), [test_cashflow.py](tests/test_cashflow.py), [test_machinery.py](tests/test_machinery.py), [integration.md](docs/integration.md) e documentos de continuidade. Todas as 18 páginas `docs/*.html` permaneceram inalteradas.
- **Executado localmente após as alterações finais (Windows, Python 3.13.7, Chrome headless, sem Node.js):**
  - `python -m unittest discover -s tests -v` (`PYTHONPATH=src`): **348/348 testes aprovados** (inclui 4 novos testes em `test_cashflow.py` e `test_machinery.py`).
  - `python -m unittest discover -s tests -p test_validation_runner_reliability.py -v` (sem `PYTHONPATH`): **9/9 testes aprovados**.
  - `python scripts/check_privacy.py`: aprovado sem violações.
  - Renderização DOM de `liquidity_report_html` e `machinery_report_html` em Chrome headless (CSP `default-src 'none'`, gráficos `#liquidity-chart` e `#machinery-chart`, alerta de capacidade e tabelas pt-BR em 2 casas decimais): aprovada.
- **Não executado localmente:** matriz Node 22/Chromium CDP (`browser-demo.yml`), instalação de wheel (`package.yml`) e workflows Python 3.10–3.13 no GitHub Actions após o push.

## CI 13/13 verde em `3fecfa7` + relatórios HTML de investimentos e financiamento (Ciclo 19, 09/12/2026)

- **CI confirmado no GitHub Actions para `3fecfa7778d08c5ae10fa3f884cc17888895b250` (PR #13):** **13/13 checks `completed/success` em todas as 7 suites acionadas**:
  - [Unit tests push (`48436985521`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48436985521) e [Unit tests PR (`48436993462`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48436993462): Python 3.10–3.13 aprovados (8/8 jobs).
  - [Browser calculator checks push (`48436985567`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48436985567) e [PR (`48436993055`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48436993055): aprovados.
  - [Privacy push (`48436985620`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48436985620) e [PR (`48436993089`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48436993089): aprovados.
  - [Build and validate distribution (`48436993134`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48436993134): aprovado.
- **Escopo alterado no Ciclo 19 (base `3fecfa7`):** [reporting.py](src/agrofinbr/reporting.py) (`investment_report_html`, `financing_report_html`), [__init__.py](src/agrofinbr/__init__.py), [cli.py](src/agrofinbr/cli.py) (`--html`/`--title` em `investment` e `financing`), [test_investment.py](tests/test_investment.py), [integration.md](docs/integration.md) e documentos de continuidade. Todas as 18 páginas `docs/*.html` permaneceram inalteradas.
- **Executado localmente após as alterações finais (Windows, Python 3.13.7, Chrome headless, sem Node.js):**
  - `python -m unittest discover -s tests -v` (`PYTHONPATH=src`): **351/351 testes aprovados** (inclui 3 novos testes em `test_investment.py`).
  - `python -m unittest discover -s tests -p test_validation_runner_reliability.py -v` (sem `PYTHONPATH`): **9/9 testes aprovados**.
  - `python scripts/check_privacy.py`: aprovado sem violações.
  - Renderização DOM de `investment_report_html` e `financing_report_html` em Chrome headless (CSP `default-src 'none'`, gráficos `#investment-chart` e `#financing-chart`, cartões `.metric` e tabelas pt-BR em 2 casas decimais): aprovada.
- **Não executado localmente:** matriz Node 22/Chromium CDP (`browser-demo.yml`), instalação de wheel (`package.yml`) e workflows Python 3.10–3.13 no GitHub Actions após o push.

## Relatórios HTML pecuários `feedlot` e `dairy` (Ciclo 20, 09/12/2026)

- **Status do CI anterior (`855315a`):** consulta aos checks do GitHub Actions não concluída nesta rodada por limite de cota do subagente de navegador (HTTP 429) e limite da API pública do GitHub sem autenticação (HTTP 403); mantém-se `3fecfa7` (**13/13**) sobre `ce41fdd` (**26/26**) como última base com CI confirmado.
- **Escopo alterado no Ciclo 20 (base `855315a`):** [reporting.py](src/agrofinbr/reporting.py) (`feedlot_report_html`, `dairy_report_html`), [__init__.py](src/agrofinbr/__init__.py), [cli.py](src/agrofinbr/cli.py) (`--html`/`--title` em `feedlot` e `dairy`), [test_livestock.py](tests/test_livestock.py), [integration.md](docs/integration.md) e documentos de continuidade. Todas as 18 páginas `docs/*.html` permaneceram inalteradas.
- **Executado localmente após as alterações finais (Windows, Python 3.13.7, Chrome headless, sem Node.js):**
  - `python -m unittest discover -s tests -v` (`PYTHONPATH=src`): **354/354 testes aprovados** (inclui 3 novos testes em `test_livestock.py`).
  - `python -m unittest discover -s tests -p test_validation_runner_reliability.py -v` (sem `PYTHONPATH`): **9/9 testes aprovados**.
  - `python scripts/check_privacy.py`: aprovado sem violações.
  - Renderização DOM de `feedlot_report_html` e `dairy_report_html` em Chrome headless (CSP `default-src 'none'`, gráficos `#feedlot-chart` e `#dairy-chart`, cartões `.metric` e tabelas pt-BR em 2 casas decimais): aprovada.
- **Não executado localmente:** matriz Node 22/Chromium CDP (`browser-demo.yml`), instalação de wheel (`package.yml`) e workflows Python 3.10–3.13 no GitHub Actions para `855315a` e para o novo HEAD após o push.

## Integração na `main` (`ba43f14`/`8505bce`), instrumentação R03 (`9f9f1f5`) e relatórios HTML Ciclo 22 (10/12/2026)

- **CI confirmado na `main`:**
  - `ba43f1477f0dcf9b39b246cfd8702b804e6fb867` (fast-forward `#11 → #12 → #13`): [Normalize Conab (`48528291100`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48528291100), [Inspect Conab (`48528291050`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48528291050), [Browser (`48528291166`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48528291166) e [Audit ANP (`48528291256`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48528291256) aprovados.
  - `8505bcea3cc8958e2980cb8cac5631d3289564b7` (sincronização documental na `main`): [Unit tests (`48528733299`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48528733299), [Package (`48528733292`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48528733292), [Privacy (`48528733426`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48528733426) e [GitHub Pages deploy (`48528731338`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48528731338) aprovados.
- **CI confirmado na branch `feature/conab-cost-reconciliation-r03` (`9f9f1f5`):** **4/4 suites `completed/success`**: [Normalize official Conab costs locally (`48530184373`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48530184373), [Unit tests (`48530185004`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48530185004), [Browser (`48530184658`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48530184658) e [Privacy (`48530184450`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48530184450). (O download dos logs brutos via API exige autenticação; inspecionar pela interface do Actions.)
- **Escopo alterado no Ciclo 22 (sobre `9f9f1f5`):** [reporting.py](src/agrofinbr/reporting.py) (`_as_decimal`, `economics_report_html`, `partial_budget_report_html`, `leasing_report_html`, `planning_report_html`), [__init__.py](src/agrofinbr/__init__.py), [cli.py](src/agrofinbr/cli.py) (`--html`/`--title` em `economics`, `partial-budget`, `land-payments` e `optimize-plan`), [test_economics.py](tests/test_economics.py), [test_leasing.py](tests/test_leasing.py), [test_planning.py](tests/test_planning.py), [integration.md](docs/integration.md) e documentos de continuidade. Todas as 18 páginas `docs/*.html` permaneceram inalteradas byte a byte.
- **Executado localmente após alterações funcionais (Windows, Python 3.13.7, sem Node.js):**
  - `python -m unittest discover -s tests -v` (`PYTHONPATH=src`): **364/364 testes aprovados** (29,679s; inclui 7 novos testes de relatórios HTML/XSS/CLI em `test_economics.py`, `test_leasing.py` e `test_planning.py`, além dos 3 classificadores R03 de `9f9f1f5`).
  - `python -m unittest tests/test_validation_runner_reliability.py -v` (sem `PYTHONPATH`): **9/9 testes aprovados** (0,036s).
  - `python scripts/check_privacy.py`: aprovado sem violações (**277 arquivos rastreados**).
- **Não executado localmente:** matriz Node 22/Chromium CDP (`browser-demo.yml`), instalação de wheel (`package.yml`) e execução remota dos workflows do Actions para o novo HEAD após o push.

## CI 5/5 verde em `84da4f4` (merge PR #14) + correções N05–N09 e `seasonal_credit_report_html` (Ciclo 23, 10/12/2026)

- **CI confirmado no GitHub Actions para `84da4f4ddc1350573634fb4be70f240c064318a8` (`feature/conab-cost-reconciliation-r03`, merge de PR #14 + Ciclo 22):** **5/5 suites `completed/success`**:
  - [Normalize official Conab costs locally (`48544614852`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48544614852) (13 fontes Conab incluindo mamona): aprovado.
  - [Inspect official Conab production costs (`48544614953`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48544614953): aprovado.
  - [Browser calculator checks (`48544614876`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48544614876): aprovado.
  - [Unit tests (`48544614872`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48544614872): Python 3.10–3.13 aprovados.
  - [Privacy and distribution safeguards (`48544614915`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48544614915): aprovado.
- **Escopo alterado no Ciclo 23 (sobre `84da4f4`):** [hedge.py](src/agrofinbr/hedge.py), [wholefarm.py](src/agrofinbr/wholefarm.py), [study.py](src/agrofinbr/study.py), [regional.py](src/agrofinbr/regional.py), [reporting.py](src/agrofinbr/reporting.py) (`N05`–`N09` `copy_abs()` e `seasonal_credit_report_html`), [__init__.py](src/agrofinbr/__init__.py), [cli.py](src/agrofinbr/cli.py) (`--html`/`--title` em `seasonal-credit`), [test_numeric_boundaries.py](tests/test_numeric_boundaries.py), [test_seasonal_credit.py](tests/test_seasonal_credit.py), [integration.md](docs/integration.md) e documentos de continuidade. Todas as 18 páginas `docs/*.html` permaneceram inalteradas byte a byte.
- **Executado localmente após alterações funcionais (Windows, Python 3.13.7, sem Node.js):**
  - `python -m unittest discover -s tests -v` (`PYTHONPATH=src`): **395/395 testes aprovados** (27,054s; inclui regressões `N05`–`N09` sob `prec=3`/`prec=7` em `test_numeric_boundaries.py` e `seasonal_credit_report_html` + CLI `PYTHONUTF8=0` em `test_seasonal_credit.py`).
  - `python -m unittest tests/test_validation_runner_reliability.py -v` (sem `PYTHONPATH`): **9/9 testes aprovados** (0,033s).
  - `python scripts/check_privacy.py`: aprovado sem violações (**281 arquivos rastreados**).
- **Não executado localmente:** matriz Node 22/Chromium CDP (`browser-demo.yml`), instalação de wheel (`package.yml`) e execução remota dos workflows do Actions para o novo HEAD após o push.

## Fase 1 do redesign visual Agro Institucional Limpo (`hedge.html`, `painel.html`, `index.html` — 10/12/2026)

- **Escopo alterado (sobre `08f6003`):** [docs/hedge.html](docs/hedge.html), [docs/painel.html](docs/painel.html), [docs/index.html](docs/index.html) e documentos de continuidade. Sidebar fixa em 5 pilares (`>= 960px`) + `#nav-drawer` recolhível (`< 960px`), CSS inline `#F4F6F8`/`#FFFFFF`/`#1B5E20`, formulários agrupados (`2A`–`2D` em `hedge.html`) e hashes CSP `sha256` recalculados.
- **Executado localmente após alterações funcionais (Windows, Python 3.13.7, Chrome headless, sem Node.js):**
  - `python -m unittest discover -s tests -v` (`PYTHONPATH=src`): **395/395 testes aprovados** (29,979s; inclui `test_all_18_pages_csp_hashes_links_and_presentation_guards` em `test_data_and_site_integrity.py`).
  - `python -m unittest tests/test_validation_runner_reliability.py -v` (sem `PYTHONPATH`): **9/9 testes aprovados** (0,035s).
  - `python scripts/check_privacy.py`: aprovado sem violações (**281 arquivos rastreados**).
  - Inspeção visual por captura em Chrome headless (`1280x900` e `390x844`): layout desktop da sidebar, hero, cards e blocos agrupados sem cortes; em `390px` no Windows nativo o `--screenshot` recorta janela mínima do SO (~500px), ficando a matriz CDP exata (`320`/`360`/`390`/`768`/`1280`) e paridades CJS a cargo do workflow remoto `Browser calculator checks`.

## CI 3/3 verde em `9579b91` + Fase 2 do redesign visual (`safra`, `pecuaria`, `liquidez`, `investimentos`, `custos`, `mercado` — 10/12/2026)

- **CI confirmado no GitHub Actions para `9579b91c43a4dd363278377b5af027c35b5112b5` (Fase 1):** **3/3 suites `completed/success`**:
  - [Browser calculator checks (`48548696481`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48548696481) (90 viewports `320`–`1280` px, 18 páginas de teclado/contraste e paridades CJS): aprovado.
  - [Unit tests (`48548696589`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48548696589) e [Privacy (`48548696502`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48548696502): aprovados.
- **Escopo alterado na Fase 2 (sobre `9579b91`):** [docs/safra.html](docs/safra.html), [docs/pecuaria.html](docs/pecuaria.html), [docs/liquidez.html](docs/liquidez.html), [docs/investimentos.html](docs/investimentos.html), [docs/custos.html](docs/custos.html), [docs/mercado.html](docs/mercado.html) (preservando `SKIP_HASH` intacto para `build_market_offline.py`) e documentos de continuidade.
- **Executado localmente após alterações funcionais (Windows, Python 3.13.7, Chrome headless, sem Node.js):**
  - `python -m unittest discover -s tests -v` (`PYTHONPATH=src`): **395/395 testes aprovados** (30,128s; inclui `test_data_and_site_integrity.py` e `test_market_offline.py`).
  - `python -m unittest tests/test_validation_runner_reliability.py -v` (sem `PYTHONPATH`): **9/9 testes aprovados** (0,036s).
  - `python scripts/check_privacy.py`: aprovado sem violações (**281 arquivos rastreados**).
  - Capturas desktop (`1280x900`) de `safra.html`, `mercado.html` e `investimentos.html` em Chrome headless inspecionadas visualmente sem quebras de layout ou contraste.
- **Não executado localmente:** matriz Node 22/Chromium CDP (`browser-demo.yml`), workflow `inspect-deral-history.yml` e `normalize-conab-costs.yml` após o push desta Fase 2.

## CI 5/5 verde em `ed6e31f` + Fase 3 do redesign visual — 18/18 páginas concluídas (10/12/2026)

- **CI confirmado no GitHub Actions para `ed6e31f2fd9cc0777d52bd64cc73d08c54e07726` (Fase 2):** **5/5 suites `completed/success`**:
  - [Browser calculator checks (`48550004324`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48550004324), [Normalize official Conab costs locally (`48550004289`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48550004289), [Inspect and verify official historical data (`48550004391`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48550004391), [Unit tests (`48550004401`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48550004401) e [Privacy (`48550004358`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48550004358): aprovados.
- **Escopo alterado na Fase 3 (sobre `ed6e31f`):** [docs/propriedade.html](docs/propriedade.html), [docs/projeto.html](docs/projeto.html), [docs/atividades.html](docs/atividades.html), [docs/planejamento.html](docs/planejamento.html), [docs/maquinas.html](docs/maquinas.html), [docs/comparar.html](docs/comparar.html), [docs/decisoes.html](docs/decisoes.html), [docs/risco.html](docs/risco.html), [docs/continuidade.html](docs/continuidade.html) e documentos de continuidade.
- **Executado localmente após alterações funcionais (Windows, Python 3.13.7, Chrome headless, sem Node.js):**
  - `python -m unittest discover -s tests -v` (`PYTHONPATH=src`): **395/395 testes aprovados** (27,307s; inclui validação CSP/links/paridade nas 18/18 páginas e `test_market_offline.py`).
  - `python -m unittest tests/test_validation_runner_reliability.py -v` (sem `PYTHONPATH`): **9/9 testes aprovados** (0,043s).
  - `python scripts/check_privacy.py`: aprovado sem violações (**281 arquivos rastreados**).
  - Capturas desktop (`1280x900`) de `projeto.html`, `comparar.html` e `atividades.html` em Chrome headless inspecionadas visualmente sem quebras de layout ou contraste.
- **Não executado localmente:** matriz Node 22/Chromium CDP (`browser-demo.yml`) após o push desta Fase 3.

## Pendências e critérios

Integração real com BCB/SIDRA conforme [workflow de fontes ao vivo](.github/workflows/live-sources.yml); fixtures não são validação de serviço. Cobertura manual de teclado, zoom, tecnologias assistivas, Firefox/WebKit, dispositivos físicos, todos os caminhos de interação, desempenho real e revisão independente de fórmulas continuam pendentes. Não afirmar conformidade WCAG, ausência de vulnerabilidades ou aprovação agronômica/bancária. Em cada rodada registre: data, SHA, comando e ambiente, resultados (passou/falhou/não executado), evidência, limitações, correção e próximos passos.
