# Handoff — retomar o desenvolvimento

## 2026-12-29 · comparação de produtividade do leite

PR [#24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24) em rascunho.
`integration/farm-planning` sobre main `1795b80`. Base `35b3abe` com sete
verificações aprovadas, inclusive [navegador](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/52617903922).
Pilha #16–23 e #5 preservados conforme o quadro abaixo. Versão 0.17.0.
Sem autorização de merge ou publicação. Conferir `git log -1`, remoto e
[checks da ponta](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).

- R21 concluído para os [700 pares de leite](docs/regional.md#comparar-o-leite-por-vaca-em-dois-anos).
  Sem nova coleta. Reproduzir com `node tests/test_browser_dashboard.cjs`,
  `node tests/test_browser_csv_integration.cjs` e
  `PYTHONPATH=src python scripts/check_regional_parity.py`.
  [Evidências e ZIP](TESTS.md). Os atalhos das lavouras ficaram em `35b3abe`.
- R16/R24 · verificar com pessoas a distinção entre produção e venda,
  volume total e litros por vaca. Em R06, na próxima edição de preços,
  conferir as revisões por chave, com atenção ao leite no PR, milho
  em MG e mandioca no RJ. Usar o histórico de edições e preservar as
  escolhas das cópias salvas. Não assumir que uma semana é completa.

## 2026-12-29 · escolher o ano da simulação no quadro

[PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24) em rascunho,
`integration/farm-planning` sobre main `1795b80`. Pilha #16–23 conferida
com as mesmas pontas e destinos do quadro abaixo. #5 continua separado
(`f22305d`, base informada `34b2332`). Sem merge, publicação ou mudança
de versão. [Navegador na base 5d0340b](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/52617342329)
aprovado. Conferir `git log -1`, remoto e [checks da ponta](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).

- Depois de `998eec8`, ficaram salvos melancia, melão e Conab (`804e401`),
  limites da PAM (`8e03eef`), quadro local (`d11b394`), precisão e
  relatório (`5d0340b`). A entrega atual liga o [ano escolhido ao Plano](docs/project.md#levar-um-dos-dois-anos-ao-plano).
  [Testes e hash do ZIP](TESTS.md). Reproduzir com
  `node tests/test_browser_dashboard.cjs` e
  `PYTHONPATH=src python scripts/check_regional_parity.py`.
- R16/R24 · o [roteiro](docs/usability.md) permanece sem participantes.
  Próximo avanço técnico em R21 · verificar a cobertura de vacas ordenhadas
  antes de oferecer uma comparação dos dois anos em L/vaca junto ao volume
  de leite. Separar indicadores derivados de tabelas diferentes e preservar
  o contrato de importação da PPM 74. Não repetir a coleta agrícola atual.

## 2026-12-29 · relatório regional e precisão

`integration/farm-planning`, PR [#24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24)
em rascunho sobre main `1795b80`. Sete verificações verdes em `d11b394`,
inclusive [navegador](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/52616545882).
Pilha e #5 preservados. Conferir `git log -1`, remoto e
[checks da ponta](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).
Versão 0.17.0. Sem publicação nem autorização de merge.

- R21 · [Salvar relatório regional](docs/regional.md#salvar-o-relatório-regional)
  e paridade concluídos. Reproduzir com
  `PYTHONPATH=src python scripts/check_regional_parity.py`, sem rede.
  [Evidências](TESTS.md) e [hashes históricos](DATA_SOURCES.md).
- R16/R24 · testar com participantes a leitura conjunta de volume e
  rendimento no [melão do RN](docs/painel.html#pam-melao-24-2025).
  Próxima integração a avaliar é levar o ano escolhido no quadro
  diretamente ao Plano, sem alterar o filtro ou os dados manuais.
  Para nova coleta, conferir revisões contra as observações originais.

## 2026-12-29 · comparação de anos pelo histórico

PR [#24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24)
em rascunho na `integration/farm-planning` sobre main `1795b80`.
Sete verificações verdes na base `8e03eef`, inclusive [navegador](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/52615533115).
Pilha abaixo inalterada. Sem merge ou publicação. Conferir `git log -1`
e [checks da ponta](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).

- R21/R16 · [dois anos sem JSON](docs/regional.md#comparar-dois-anos-sem-internet).
  Validar com `node tests/test_browser_dashboard.cjs` e
  `node tests/test_browser_csv_integration.cjs`. Proteção da leitura
  assíncrona e arredondamento do Painel concluídos. [Evidências](TESTS.md).
- Próximo passo · comparar o arredondamento do relatório HTML Python
  com o quadro local, incluindo percentuais derivados de razões. Em
  seguida, permitir guardar o quadro regional com origem e marcadores
  sem incluir dados da propriedade. Conferir novamente o pacote offline.

## 2026-12-29 · retomada dos pares da PAM

`integration/farm-planning`, PR [#24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24)
em rascunho sobre main `1795b80`. Oito verificações verdes em `804e401`,
inclusive [navegador](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/52563249747).
Pilha abaixo preservada, sem merge, versão nova ou publicação. Conferir
`git log -1` e [checks atuais](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).

- R21 · limites harmonizados e [12 lotes auditados](DATA_SOURCES.md#2026-12-29--comparações-estaduais-da-pam).
  Não repetir a aquisição. [Primeiros pares](docs/regional.md#pares-históricos-de-lavouras-permanentes)
  e [testes](TESTS.md) recuperados após a interrupção.
- R16 · próximo passo é abrir o par do histórico no comparador local.
  Proteger dados manuais inclusive durante a leitura de um JSON, cuja
  substituição silenciosa foi reproduzida. Testar empates de variação
  no rendimento de algodão AL em 2013 (+228,125%) e amendoim MA em 2022
  (−2,625%). Não arredondar os níveis antes de comparar.

## 2026-12-29 · melancia, melão e preços até 21/12

PR [#24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24) em rascunho,
`integration/farm-planning`, main `1795b80`. Retomada limpa em `998eec8`,
sete verificações verdes, inclusive [navegador](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/52560857026).
Pilha e #5 separados como no quadro abaixo. Sem merge ou publicação.
Conferir `git log -1` e os [checks atuais](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).

- R06/R14/R17 · edição 29/12 salva. Preservar assinaturas, exemplos e preços
  antigos. [Auditoria dos arquivos e revisões](docs/market.md#semanas-até-21-de-dezembro-de-2026)
  e [testes](TESTS.md). Não repetir a coleta desta edição.
- R21 · [PAM 1612](docs/regional.md#melancia-e-melão-desde-2001) integrada.
  A 1613 ainda recusa em bloco pares com ano final anterior a 2013.
  Verificar `regional_benchmark` e `source` com notas 2 e 4, frutas e café.
  R16 · [roteiro de uso](docs/usability.md) ainda sem participantes.

## 2026-12-29 · relatório no Painel e pacote offline

[PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24)
em rascunho. `integration/farm-planning` sobre main `1795b80`.
Pilha preservada, #5 separado. Versão 0.17.0, sem publicação.
Sete verificações passaram em `07eeaeb` e na base desta entrega `2c64731`,
inclusive [navegador](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/52560145146).
Conferir `git log -1` e os [checks da ponta](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).

- R06 e R24 · [relatório direto](docs/credit.md#salvar-o-relatório-direto-no-painel)
  em 227 períodos. Testar com `node tests/test_browser_dashboard.cjs`
  e `PYTHONPATH=src python scripts/check_credit_parity.py`.
  [Impressão do ZIP e evidências](TESTS.md).
- R16 · validar com pessoas a distinção entre queda mensal e de 12 meses.
  Na próxima atualização do BCB, rever meses anteriores, a data de coleta
  do relatório e o fechamento do ano civil. Conferir o ZIP a partir de
  uma cópia limpa. Não retomar pelos números de outubro anteriores à revisão.

## 2026-12-29 · atualização do BCB

[PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24)
em rascunho, `integration/farm-planning`, main `1795b80`. As sete
verificações de `31008d0` passaram. A base desta etapa é `07eeaeb`,
com CI em andamento ao iniciar a atualização. Conferir
`git log -1` e os [checks da ponta](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).

- [Novembro e revisões](docs/credit.md#revisão-de-novembro-de-2026)
  conferidos com os arquivos do Painel e a consulta direta. Reproduzir
  com `PYTHONPATH=src python scripts/check_credit_parity.py` e ver [TESTS](TESTS.md).
- R06 · oferecer o relatório no próprio Painel. Comparar cada mês com
  o mesmo mês do ano anterior sem misturar saldo e fluxo. Revalidar os
  recortes parciais e o pacote de avaliação.

## 2026-12-29 · R06 no relatório de crédito

[PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24)
em rascunho, `integration/farm-planning` sobre main `1795b80`.
Base da entrega `31008d0`. Cinco verificações aprovadas e duas de
navegador ainda rodando ao preparar esta nota. Reconsultar pelo SHA
e pelos [checks da ponta](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).

- A [janela móvel](docs/credit.md#recalcular-um-período-sem-internet)
  funciona com o SGS e o CSV local. Rodar
  `PYTHONPATH=src python scripts/check_credit_parity.py`.
- Atualizar o Painel com novembro e quatro revisões. Em 29/12, a CLI
  consultou o BCB para novembro de 2026 e confirmou 193.830 e 546.591
  milhões. Preservar os números de outubro da coleta anterior como
  histórico de revisão. Em seguida reconstruir o ZIP de avaliação.

## 2026-12-29 · relatórios recuperados e conferidos

[PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24)
em rascunho sobre main `1795b80`, branch `integration/farm-planning`.
[Sete verificações aprovadas](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/51125174591)
na base `aaeed74`. Rechecadas as bases e pontas de #5 e #16–23,
sem alteração na pilha. Versão 0.17.0. Para a ponta atual, conferir
`git log -1` e os [checks](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).

- Validações do crédito e apresentação das duas tabelas recuperadas
  da interrupção. [Reprodução e limites](TESTS.md).
- Próximo passo em R06 · integrar a janela móvel da [série de crédito](docs/credit.md)
  à API e CLI com leitura offline do CSV do Painel. Reconciliar o novo
  mês e as revisões de agosto e outubro com as duas respostas do BCB.

## 2026-12-22 · R21 e edição de referências de 22/12

[PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24)
em rascunho, `integration/farm-planning` sobre main `1795b80`.
Sete verificações passaram na base desta etapa `84e9aea`, incluindo
[navegador](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/51124164146).
Conferir `git log -1` e os [checks](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks)
antes de retomar. Pilha e versão 0.17.0 preservadas.

- [31 permanentes](docs/regional.md#lavouras-permanentes-antes-de-2002)
  ampliadas. Rodar `PYTHONPATH=src python scripts/check_production_history.py`
  e `node tests/test_browser_dashboard.cjs`. Evidências em [TESTS](TESTS.md).
- Próximo passo em R06 · correção dos dois relatórios HTML e integração
  das janelas de 12 meses com o CSV do Painel, a biblioteca e a CLI.
  Conferir datas, totais e percentuais com precisão decimal baixa.

## 2026-12-22 · retomada e crédito mensal

[PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24) em rascunho,
`integration/farm-planning`, base desta entrega `d70a154`. Confirmadas
as sete execuções verdes, inclusive [navegador](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/50124825183).
`f6588f8` e `d70a154` já continham os dois relatórios HTML. Rechecados
#5 e #16–23, mesmas pontas e bases da pilha. Main `1795b80`, versão
0.17.0, sem mudança de regra ou publicação. Use `git log -1` e os
[checks da ponta](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).

- R06 · [crédito no Painel](docs/credit.md#comparar-os-últimos-doze-meses).
  Reproduzir com `PYTHONPATH=src python scripts/check_production_history.py`
  e `node tests/test_browser_dashboard.cjs`. [Evidências](TESTS.md).
- Corrigir quebras de valores e datas na impressão e em 320 px nos dois
  relatórios. Em crédito, conferir períodos e totais e isolar a precisão
  das participações. R21 · verificar as notas 2 e 4 do IBGE na tabela 1613
  antes de incorporar anos de frutas e café.

## 2026-12-17 · relatório HTML de crédito rural PF (`credit-year --html`)

[PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24) em rascunho na
`integration/farm-planning`, retomado sobre `f6588f8`. Main `1795b80`, versão
`0.17.0`, sem merge, alteração de fontes ou publicação. Recupere o SHA real
desta entrega com `git log -1` e confira os
[checks da ponta](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).

- **Entregue**: `rural_credit_report_html` em `src/agrofinbr/reporting.py`
  (exportado em `__init__.py`), flags `--html` e `--title` em
  `agrofinbr credit-year` (`src/agrofinbr/cli.py`), documentação em
  [credit.md](docs/credit.md) e testes em `tests/test_credit.py`.
- **Reprodução local (Windows, Python 3.13.7)**:
  `PYTHONPATH=src python -m unittest discover -s tests`,
  `PYTHONUTF8=0 python scripts/sync_interface.py` e
  `python scripts/check_privacy.py`. Detalhes e limites em [TESTS.md](TESTS.md).
- **Próximas prioridades**:
  1. Confirmar 4/4 workflows verdes no GitHub Actions para o novo `HEAD`.
  2. R16 — validação com usuários reais em celular físico, teclado e leitor de tela.
  3. Aguardar evidências documentais externas de R03/R04 (Londrina 2004 e planilhas
     de leite Conab) antes de qualquer decisão de integração.

## 2026-12-17 · relatório HTML de conciliação e scripts UTF-8

[PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24) em rascunho na
`integration/farm-planning`, retomado sobre `83da2f7`. Main `1795b80`, versão
`0.17.0`, sem merge, alteração de fontes ou publicação. Recupere o SHA real
desta entrega com `git log -1` e confira os
[checks da ponta](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).

- **Entregue**: `reconciliation_report_html` em `src/agrofinbr/reporting.py`
  (exportado em `__init__.py`), subcomando `agrofinbr reconcile --html [--title]`
  em `cli.py`, correção de `include_warn=True` em `price_protection_report_html`,
  documentação em [project.md](docs/project.md) e correção de leitura/escrita
  UTF-8/LF em `scripts/sync_interface.py` e `scripts/check_production_history.py`
  para execução sob Windows (`PYTHONUTF8=0`).
- **Reprodução local (Windows, Python 3.13.7)**:
  `PYTHONPATH=src python -m unittest discover -s tests`,
  `PYTHONUTF8=0 python scripts/sync_interface.py`,
  `PYTHONUTF8=0 PYTHONPATH=src python scripts/check_production_history.py` e
  `python scripts/check_privacy.py`. Detalhes e limites (sem `node` local;
  suítes `.cjs` e Chromium via Actions) em [TESTS.md](TESTS.md).
- **Próximas prioridades**:
  1. Confirmar 4/4 workflows verdes no GitHub Actions para o novo `HEAD`.
  2. R16 — validação com usuários reais em celular físico, teclado e leitor de tela.
  3. Avaliar relatório HTML para crédito rural (`rural_credit_report_html`) e
     aguardar evidências externas de R03/R04 (Londrina e leite Conab).

## 2026-12-17 · compatibilidade da conciliação

[PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24) em rascunho,
`integration/farm-planning` sobre `fe115bc`. Sete execuções aprovadas nessa base,
incluindo [navegador](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/50072482101).
Pilha preservada. Main `1795b80`, versão 0.17.0. Sem merge, publicação
ou mudança de fontes e regras. Confirme `git log -1`, o remoto e os
[checks da ponta](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).

- R15 · resumo com dez argumentos preservado. Para exportar, recalcule
  as entradas originais. Teste com `PYTHONPATH=src python -m unittest
  discover -s tests -p test_reconciliation.py`. [Evidências](TESTS.md).
- R24 · o [ZIP](docs/usability.md#conferir-o-pacote-de-avaliação) de
  `fe115bc` permanece idêntico. Abaixo, sequência de entregas após a
  interrupção. R16 segue com validação de uso por pessoas. R21 requer
  evidência de comparabilidade para séries antigas de frutas e café.

## 2026-12-17 · conferência do ZIP e retomada

[PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24) em rascunho,
`integration/farm-planning` sobre `2c25dd6` com sete execuções aprovadas,
incluindo [navegador](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/50071779949).
Consulte `git log -1` e [checks atuais](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).
Mesma pilha e main `1795b80`. Fontes e regras preservadas. Versão 0.17.0,
sem merge ou publicação.

- R24 · [ZIP reproduzível](docs/usability.md#conferir-o-pacote-de-avaliação)
  a partir desta árvore. Hash e ambiente em [TESTS](TESTS.md). Para
  conferir sem extrair, rode
  `PYTHONPATH=src python scripts/build_evaluation.py --verify avaliacao.zip`.
- Retomada após `1adc77a` · `0b15b64` ficha PAM recuperada, `0781a1b`
  calendário de exposição, `734107e` atalhos sem perda do rascunho,
  `56a48be` valores da PPM, `2c25dd6` litros por vaca. Não recoletar
  as oito respostas da variável 215 para conferir os dados locais.
- R16 · observar se os usuários distinguem um exemplo, um dado da região
  e um plano próprio. R21 · conferir a comparabilidade das unidades de
  frutas e café antes de estender os períodos. Regressão de referência
  em `tests/test_browser_dashboard.cjs`.

## 2026-12-17 · leite, da referência à fazenda

[PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24), rascunho,
`integration/farm-planning` sobre `56a48be`, sete verificações aprovadas
incluindo [navegador](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/50070865060).
Confirme `git log -1` e [checks do HEAD](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).
Pilha preservada, main `1795b80`. Mesmas regras e versão. Sem publicação.

- R21 · [produção por vaca](docs/livestock.md#comparar-a-produção-da-fazenda-com-a-região).
  Rode `node tests/test_browser_dashboard.cjs` e
  `PYTHONPATH=src python scripts/check_production_history.py`.
  [Evidências](TESTS.md). O CSV público não inclui a comparação privada.
- R16 · gerar o ZIP de avaliação em um destino novo com
  `python scripts/build_evaluation.py` e conferir sete exemplos, referências
  e comparação do leite. Pendentes testes com pessoas, teclado físico
  e leitor de tela. R21 continua com os limites de unidade de frutas e café.

## 2026-12-17 · valor anual da produção animal

[PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24) em rascunho,
`integration/farm-planning` sobre `734107e` com sete execuções aprovadas,
incluindo [navegador](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/50070012081).
Confira `git log -1` e [checks do HEAD](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).
Mesma pilha e main `1795b80`. Sem mudança de regras, versão ou publicação.

- R21 · [PPM 74 e 3940](docs/regional.md#valor-da-produção-animal-e-da-aquicultura).
  Rode `PYTHONPATH=src python scripts/check_production_history.py`
  e `node tests/test_browser_dashboard.cjs`. [Evidências](TESTS.md).
- A consulta de leite do plano depende de escolher uma UF do preço.
  Oferecer o Brasil, preservar o ano válido e conferir litros por vaca
  no Painel com os dados da tabela 94 já verificados. Nenhuma conversão
  automática em litros vendidos ou preço. Revalidar o ZIP final.

## 2026-12-17 · proteger a edição do lote

[PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24), branch
`integration/farm-planning` sobre `0781a1b` com sete execuções aprovadas,
incluindo [navegador](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/50069259030).
Pilha, main `1795b80`, fontes, regras e versão preservadas. Confirme
`git log -1` e [checks do HEAD](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).

- R17 · [reprodução por teclado](docs/usability.md) e [regressão](TESTS.md)
  da perda de edição ao consultar Proteção.
- R21 · variável 215 das tabelas 74 e 3940. Verificar o pareamento
  com os volumes, inclusive codorna em TO em 2025, antes de dividir.
  Preservar escala de mil dúzias e mil litros, kg e milheiros.

## 2026-12-17 · vendas e liquidação por mês

[PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24) em rascunho,
`integration/farm-planning` sobre `0b15b64`, main `1795b80`. Sete execuções
aprovadas na base, incluindo [navegador](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/50068382148).
Consulte `git log -1` e os [checks atuais](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).
Pilha preservada. Sem alteração de fontes nesta entrega, regras ou versão.

- R15 · [calendário](docs/project.md#calendário-de-vendas-e-ajustes).
  Rode `PYTHONPATH=src python scripts/check_project_parity.py`. Inclui
  exposição com e sem contratos e paridade de CSV. [Evidências](TESTS.md).
- R21 · avaliar as séries monetárias das tabelas 74 e 3940, variável 215.
  Distinguir kg, mil litros, mil dúzias e milheiros. Verificar os zeros
  na unidade publicada antes de dividir ou exibir valores por unidade.

## 2026-12-17 · volta do plano ao Painel recuperada

[PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24) em rascunho,
`integration/farm-planning` sobre `1adc77a`, main `1795b80`. Sete execuções
aprovadas na base, incluindo [navegador](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/49960170729).
Rechecados #5 e #16–23, sem alteração de pontas ou bases da pilha abaixo.
Use `git log -1` e os [checks atuais](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).
Sem mudança de fontes, regras permanentes ou versão. Sem merge ou publicação.

- R14/R21 · [ficha anual](docs/regional.md#conferir-a-referência-do-plano)
  recuperada após interrupção. Rode `node tests/test_browser_dashboard.cjs`.
  [Testes](TESTS.md). Verificar o ZIP final com os sete exemplos.
- R15 · cruzar o vencimento dos futuros com recebimentos e caixa mensal
  na conciliação. Não confundir volume protegido com venda adicional.

## 2026-12-17 · poder de compra na PAM

[PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24) em rascunho,
`integration/farm-planning` sobre `a524011`, main `1795b80`. Sete execuções
aprovadas na base, incluindo [navegador](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/49959602377).
Use `git log -1` e os [checks atuais](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).
Pilha preservada, sem merge, publicação, alteração de versão ou regras.

- R21 · [comparação da soja](docs/regional.md#comparar-anos-em-reais-de-2025).
  Confira `PYTHONPATH=src python scripts/check_production_history.py` e
  `node tests/test_browser_dashboard.cjs`. [Evidências](TESTS.md).
- R14/R21 · voltar do plano à cultura e ao território públicos no Painel,
  sem transportar valores da propriedade. Testar as 67 culturas, URLs
  antigas e marcador monetário ausente.

## 2026-12-17 · PAM em reais no Painel

[PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24) em rascunho,
`integration/farm-planning` sobre `40bbc8b`, main `1795b80`. Sete execuções
aprovadas na base, incluindo [navegador](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/49958950521).
Use `git log -1` e os [checks atuais](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).
Pilha inalterada. Sem merge, publicação ou mudança de versão e regras.

- R21 · [dados e limites](docs/regional.md#valor-da-produção-no-painel).
  Rode `PYTHONPATH=src python scripts/check_production_history.py` e
  `node tests/test_browser_dashboard.cjs`. [Testes](TESTS.md).
- Próximo passo · avaliar o IPCA nacional já verificado no Mercado para
  corrigir por anos completos. Preservar valores originais e marcadores,
  documentar período de referência e testar a troca de base no CSV.

## 2026-12-17 · conversão por embalagem

[PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24) em rascunho,
`integration/farm-planning` sobre `be06418`, main `1795b80`. Sete execuções
aprovadas na base, incluindo [navegador](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/49958348091).
Confira `git log -1` e os [checks atuais](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).
Pilha preservada. Sem alteração de fontes, regras permanentes ou versão.

- R14 · [exemplo das caixas](docs/project.md#converter-preço-por-caixa-ou-saca),
  [testes](TESTS.md) e `PYTHONPATH=src python scripts/check_project_parity.py`.
- R21 · ampliar o Painel com o valor da produção da PAM, variável 215 em
  mil reais. Conferir 18 consultas nas tabelas 1612 e 1613. Separar
  razões anuais de preços de venda e impedir atribuição automática.

## 2026-12-17 · conciliação em sequência

[PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24) em rascunho,
`integration/farm-planning` sobre `f7ab1b3`, main `1795b80`. Oito execuções
aprovadas na base, incluindo [navegador](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/49957616514).
Confira `git log -1` e os [checks atuais](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).
Pilha abaixo sem nova integração. Sem mudança de fontes, regras ou versão.

- R17 · reproduza a [fazenda com duas vendas](docs/usability.md) e execute
  `PYTHONPATH=src python scripts/check_project_parity.py`. [Evidências](TESTS.md).
- R14 · conferir preço recebido por caixa ou saca contra a unidade do
  plano. Mostrar o efeito do arredondamento na receita antes de aplicar.

## 2026-12-17 · 67 lavouras e milho de MG

[PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24) em rascunho,
`integration/farm-planning` sobre `e6e9fbd`, main `1795b80`. Conferidos
#5 e #16–23, mesmas pontas e bases da pilha abaixo. Sete execuções
aprovadas na base, inclusive [navegador](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/49615456206).
Confira `git log -1` e os [checks da revisão](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).
Sem merge, publicação ou mudança de versão e regras permanentes.

1. R14/R06 · [terceira edição](DATA_SOURCES.md) e [testes](TESTS.md).
   Use `PYTHONPATH=src python scripts/check_production_history.py`.
   Em MG, teste a confirmação do preço revisado. Preserve as três edições.
2. R17 · estender a transferência de vendas físicas às demais unidades,
   preservando a primeira conciliação ao inserir a segunda. Separar vendas
   com mês único das distribuídas pelos 12 meses. Manter futuros restritos
   a milho em grão e boi gordo.

## 2026-12-15 · sete exemplos em uma ação

[PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24) em rascunho,
`integration/farm-planning` sobre `5f3c058`, main `1795b80`. Sete execuções
aprovadas na base, inclusive [navegador](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/49614296508).
Identifique a ponta com `git log -1` e confira os [checks do PR](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).
Regras permanentes e versão 0.17.0 mantidas. Sem merge ou publicação.

1. R24 · `PYTHONPATH=src python scripts/build_evaluation.py avaliacao.zip`
   em nome disponível. Extraia e abra **ABRIR.html**. [Sete atalhos e
   importação validados](TESTS.md). Para mudar os exemplos, use os JSON
   revisados e `python scripts/sync_interface.py --write`.
2. R16 · [roteiro](docs/usability.md) com usuários em aparelho físico,
   inclusive exemplo editado e plano próprio. R22 · seguem pendentes os
   [dois pares de abas locais](docs/conab-costs-audit.md#identificação-das-abas-de-soja).
   R14 · preservar as duas edições e a distinção de unidade e destino.

## 2026-12-15 · custos por período

[PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24) em rascunho.
`integration/farm-planning` sobre `332761c`, main `1795b80`. Os oito
checks da base passaram, incluindo [DERAL/IPCA](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/49612870657)
e [navegador](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/49612887659).
Confira `git log -1` e os [checks da revisão](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).
Sem merge, publicação ou alteração de regras e versão.

1. R22 · [filtro e avisos implementados](TESTS.md). Para a [soja](docs/conab-costs-audit.md#identificação-das-abas-de-soja),
   confirmar a identificação de Cascavel em 2025 e a diferença de manejo
   em Campo Mourão em 2010 antes de tratar as abas como praças distintas.
2. R24/R16 · gere o [ZIP de avaliação](README.md#comece-pela-sua-fazenda)
   em nome novo. Confira os sete exemplos e o [roteiro em celular](docs/usability.md).
   Para reproduzir os filtros, abra o relatório normalizado local à parte.

## 2026-12-15 · sete planos para avaliar

[PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24) em rascunho,
`integration/farm-planning` sobre `fd7c485`, main `1795b80`. Sete execuções
aprovadas na base, inclusive [navegador](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/49611235668).
Use `git log -1` e [checks](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks)
para a nova revisão. Sem alteração de regras, versão, merge ou publicação.

1. R24/R16 · gere o [ZIP](README.md#comece-pela-sua-fazenda) em nome novo.
   Teste [laranja-pr](docs/usability.md) e a consulta de canola com um
   único ano. A observação em aparelho físico continua pendente.
2. R14/R22 · [quatro culturas](docs/project.md) incluídas. A próxima
   atualização precisa preservar as duas edições. Conferir o aviso
   quando a safra e o mês de referência do custo diferirem do ano da
   PAM. Não preencher preço ausente. Custos locais fora do pacote.
   [Evidências](TESTS.md).

## 2026-12-15 · metas regionais no [PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24)

`integration/farm-planning` sobre `d1db36d`, main `1795b80`. Dez PRs
conferidos, #16–23 nas pontas e bases da pilha abaixo. #5 separado
(`f22305d`, base informada `34b2332`). Na base, quatro checks do PR e três
do push passaram. [SIDRA recusou o IPCA](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/49538696543)
no push. [Reprodução local](TESTS.md). Confira `git log -1` e os
[checks atuais](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).
PR em rascunho e versão 0.17.0 mantidos, sem merge ou publicação.

1. R14 · [reproduzir a consulta](docs/usability.md). Para laranja, conferir
   PAM 2733, unidade de venda em t e `laranja_generica` no Mercado, sem
   atribuir variedade, embalagem ou destinação. Preservar a edição anterior
   com [guide_versions.py](ARCHITECTURE.md).
2. R16 · testar com pessoas em celular físico. Regras permanentes mantidas.

## 2026-12-15 · 26 categorias com consulta local no PR #24

`integration/farm-planning`, base `3b290b4`, sete execuções aprovadas,
inclusive [navegador](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/49537637227).
Main `1795b80`, versão 0.17.0 e rascunho preservados. Confira `git log -1`
e os [checks](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).

1. R14 · usar a meta calculada no plano com os rendimentos da PAM de
   2016 a 2025. Tratar anos ausentes e unidade por cultura separadamente.
2. R06 · [verificador e condições dos XLS](docs/deral-pr.md). Para
   atualização, comparar os originais e revisar o mapa de células antes
   de alterar qualquer hash. A divergência DERAL/Ipeadata permanece.
   Das 29 lacunas, ficam fora deste leitor diesel, açúcar refinado e
   a chave reservada a arquivos próprios. Ver R05 para diesel.

## 2026-12-15 · compra e reserva

[PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24) em
rascunho na `integration/farm-planning`. Base `ccd43c2` com oito execuções
verdes, inclusive [navegador](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/49533462155).
Main `1795b80`. Confira `git log -1` e os [checks da revisão](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).
Versão e regras preservadas.

1. R23/R16 · repetir o [teste dos três pagamentos](docs/usability.md)
   em celular físico. Validação técnica em [TESTS](TESTS.md).
2. R06 · [originais DERAL](docs/deral-pr.md) identificados. Conferir
   leitura local e unidades, sem juntar o intermediário ao histórico.
3. R14 · comparar o rendimento de equilíbrio do guia com 2016–2025 da
   PAM, por UF e espécie. No integrado, meta 59,83 sc/ha, soja PR
   alcança a meta em quatro dos dez anos. Não presumir preço simultâneo.

## 2026-12-15 · consulta às Ceasas

[PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24) em
rascunho, `integration/farm-planning`, main `1795b80`. Base `691356c`
com sete execuções aprovadas, inclusive [Chromium](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/49531793908).
Confira `git log -1` e os [checks da ponta](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).
Sem mudança de versão ou regras permanentes.

1. R16/R23 · priorizar o [roteiro em celular físico](docs/usability.md)
   com usuários, inclusive a diferença entre falta total e novo reforço.
2. R06 · [Prohort](docs/market.md#atacado-nas-ceasas) conferido até
   2026-12-14. Para outra edição, preservar o original, comparar o
   período comum e auditar cobertura e condições antes de aceitá-la.
   Ver [teste independente](TESTS.md). Continuam pendentes farelo de
   soja e a destinação da laranja. Não repetir a consulta ao mesmo arquivo.

## 2026-12-15 · reforços de caixa

[PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24) em
`integration/farm-planning`, main `1795b80`. Partida `bc2de46`, sete
execuções aprovadas, inclusive [navegador](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/49531102963).
Confira `git log -1` e os [checks da nova ponta](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).
Versão 0.17.0 e PR em rascunho. Sem alteração de regras ou fontes.

1. R23/R16 · gere o [ZIP](README.md#comece-pela-sua-fazenda) e aplique o
   [roteiro de reforços](docs/usability.md) em celular físico. No exemplo
   de soja e leite, confira o aumento de outubro para novembro. Os saldos
   do JSON devem continuar sem reforços. [Ensaios](TESTS.md).
2. R06 · conferir no [Prohort](docs/market-data-017.md) unidade, nível
   comercial, identidade de laranja de mesa e condições dos CSVs. Manter
   fontes locais separadas e sem presumir permissão de distribuição.

## 2026-12-15 · leitura do resultado em celular

[PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24), rascunho
em `integration/farm-planning`, main `1795b80`. Na retomada não havia
checkout local. Ponta `7accff2` com oito execuções verdes, sem commits
posteriores nas branches públicas. Pontas e bases de #16–23 conferidas
com a pilha abaixo. #5 continua separado, base informada `34b2332`.
Confira `git log -1` e os [checks](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks)
da entrega. Sem alteração de modelo, fontes, regras permanentes ou versão.

1. R16/R24 · [reproduzir](docs/usability.md) o resumo, a troca de cenário
   e as duas impressões. [Ensaios técnicos](TESTS.md) sem participantes.
2. R23 · detalhar quando começa e quanto cresce a necessidade de recursos
   até o pico. Contar a abertura e descontar garantias bloqueadas. Manter
   a previsão, a simulação e as faturas separadas. Preservar as cópias.
3. R03/R04/R06 · mantidos os limites documentais e de licenciamento. As
   referências locais permanecem fora da distribuição.

## 2026-12-14 · avaliação integrada da fazenda

[PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24) em
`integration/farm-planning`. Partida `936f475`, main `1795b80`.
Recupere o SHA desta entrega com `git log -1` e confira os
[checks](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks)
para o mesmo SHA. Evidência local em [TESTS.md](TESTS.md).
Sem merge, publicação ou mudança de 0.17.0 e das regras permanentes.

1. R24 e R16 · gere um ZIP novo com
   `PYTHONPATH=src python scripts/build_evaluation.py avaliacao.zip`.
   Extraia, abra **ABRIR.html** e aplique o [roteiro](docs/usability.md)
   com pessoas e em celular físico. Confira fontes, reserva e impressão.
2. R06 · na próxima revisão de dados, preserve o HTML anterior e siga
   [as etapas de versionamento](ARCHITECTURE.md). O novo verificador
   bloqueia mudanças sem histórico. As revisões de teste foram simuladas.
3. R03 e R04 · aguardar memória das linhas 42 e 47 de Londrina e
   identificação das abas de leite. Não promover custos retidos.

## 2026-12-14 · preços estaduais no plano

[PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24) em
`integration/farm-planning` sobre `bcb47bb`, sete execuções aprovadas
na retomada. Main `1795b80`. Ver `git log -1` e conferir os
[checks do novo commit](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).
Mantida 0.17.0. Sem publicação, merge ou mudança de regra permanente.

1. R06 · antes de atualizar de novo, comparar revisões por chave e
   preservar a reabertura de planos de edições anteriores. Conferir
   [as séries retidas](docs/market.md#preços-semanais-de-dezembro-de-2026).
2. R16 e R23 · aplicar com pessoas o [roteiro soja-pr](docs/usability.md).
   Priorizar percepção da unidade, da fonte e da semana.
3. R03 e R04 · continuam pendentes a memória de Londrina e a identidade
   das planilhas de leite. A atualização dos preços não valida custos.

## 2026-12-13 · margens e referências regionais

[PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24) em
`integration/farm-planning`, base verificada `482c26b` com sete execuções
verdes, main `1795b80`. Pontas de #16–23 inalteradas na retomada. #5
segue separado. Recuperar a revisão com `git log -1` e conferir os
[checks](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).
Mantida 0.17.0, sem merge, publicação ou nova regra permanente.

1. R23 e R16 · usar **fazenda** e o [roteiro](docs/usability.md) para
   testar com pessoas a interpretação do gráfico e do CSV, o teclado
   e o leitor de tela. A comparação não inclui lançamentos realizados.
2. R03, R04 e R06 · continuam os bloqueios documentais de Londrina,
   dos custos de leite e das permissões estaduais descritos abaixo.
   Antes de ampliar a cobertura, conferir praça, unidade e autorização.
   A soma da matriz registrada segue em 639 abas em revisão, sem nova
   normalização dos originais nesta etapa.

## 2026-12-13 · alimentação e caixa

[PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24) em
`integration/farm-planning` sobre `2e6a513`, main `1795b80`. Na
retomada, nove execuções verdes e pontas e bases de #16–23 e #5
inalteradas em relação à pilha registrada abaixo. #5 continua separado,
base informada pela API `34b2332`. Consulte `git log -1` e os
[checks da revisão](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).
Sem mudança de versão, publicação, merge ou regra permanente.

1. R16 · testar a [comparação de saldos](docs/usability.md) com pessoas,
   teclado e leitor de tela. Reproduzir com **fazenda** do ZIP.
2. R04 · exigir esclarecimento da origem de Itapetininga e Cunha em 2024
   e de Francisco Beltrão em 2023. [Evidências](docs/conab-costs-audit.md#leite-estadual).
   Não usar custos leiteiros retidos nem inferir o município pelo índice.
3. R03 e R06 · seguem pendentes a memória das linhas 42 e 47 de Londrina
   e as permissões estaduais. Manter as restrições da etapa anterior.

## 2026-12-13 · custos e séries estaduais

[PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24) em
`integration/farm-planning` sobre `18c2c49`, main `1795b80`.
Veja `git log -1` e [checks](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).
Na retomada, oito execuções verdes na base. Conferidas as pontas
de #16–23 na ordem de consolidação abaixo, sem alterações. #5 segue
separado (`f22305d`, base informada pela API `34b2332`). Sem merge,
publicação ou alteração da versão 0.17.0. Regras permanentes preservadas.

1. Regerar o [ZIP](README.md#comece-pela-sua-fazenda) e observar a
   tarefa do arroz e do milho com participantes. [Roteiro](docs/usability.md).
2. R22/R06 · conferir revisões no Incaper com o manifesto e documentar
   direitos de uso. Manter a exclusão dos períodos ambíguos e preservar
   as cópias antigas do guia. SGS e SIDRA reconferidos em [TESTS](TESTS.md).
3. R03/R04 · manter retenções de Londrina e do leite. Identificar a
   memória das linhas 42 e 47 antes de reclassificar. Conferir a
   equivalência do #5 antes de decisões de integração.

## 2026-12-13 · avaliação integrada

[PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24) em
`integration/farm-planning`, revisão sobre `cb2453b`, main `1795b80`.
#16–23 incorporados à branch, #5 separado. Use `git log -1` e
[checks](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks)
para verificar a ponta. Sem merge ou publicação. [Limites](PROJECT_STATE.md).

1. Gerar a [demonstração](README.md#comece-pela-sua-fazenda) em nome novo
   e executar o [roteiro](docs/usability.md) com pessoas, aparelhos e
   leitor de tela. Validar impressão e reabertura após edição.
2. R22/R06 · conferir licenças estaduais e compatibilidade de custo
   por sistema. Repetir `PYTHONPATH=src python scripts/check_production_history.py --online`
   quando o SGS estiver disponível. [Evidências](TESTS.md).
3. Manter R03/R04 retidas até obter a memória de cálculo. Revisar
   equivalência do #5 e a estratégia de integração antes de qualquer
   merge autorizado. Evitar nova extensão comercial sem evidência.

## 2026-12-13 · cancelamento de volume

[PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24) em
`integration/farm-planning` sobre `b2a750b`, main `1795b80`. Na retomada,
dez PRs nas mesmas pontas e bases, #16–23 na integração, #5 separado.
Consulte `git log -1`, [checks](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks)
e [evidências](TESTS.md). Versão 0.17.0 sem merge ou publicação.

1. [Reproduzir](docs/usability.md) a redução de 25 sc em agosto e voltar
   a julho. Conferir V9 e os CSVs em `tests/test_browser_project.cjs`.
2. R19 · estudar data da venda e da revenda antes de reconstruir saldos
   de compromissos em meses anteriores à contratação. R16 depende de
   pessoas e aparelhos. R14 e a memória de Londrina seguem pendentes.
   AGENTS revisado, sem alteração de regras.

## 2026-12-13 · comparações regionais e primeira entrega

[PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24), branch
`integration/farm-planning` sobre `d937cfe`, main `1795b80`. Dez PRs
com as mesmas pontas e bases na retomada. #16–23 na integração, #5 separado.
Use `git log -1` e os [checks](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).
Versão 0.17.0, sem merge nem publicação. Regras de AGENTS mantidas.

1. [Reproduzir](docs/usability.md) cadastro e virada. Conferir [evidências](TESTS.md).
2. R14 · revisar as unidades de melancia e melão por época. R19 · validar
   com usuários a entrega sem fatura e o cancelamento parcial antes de
   redefinir obrigações. R16 requer testes com pessoas e dispositivos.
   Em Londrina, aguardar memória documental para as linhas 42 e 47.

## 2026-12-13 · outras saídas do estoque reservado

[PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24) em
`integration/farm-planning` sobre `ab0409d`, main `1795b80`. Dez PRs nas
mesmas pontas e bases na retomada. #16–23 na integração, #5 separado.
Consulte `git log -1`, [checks](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks)
e [testes](TESTS.md). Versão 0.17.0, sem merge ou publicação.

1. [Reproduzir](docs/usability.md) a diferença de duas sacas e revisar
   [saídas no V8](docs/project.md#consumo-próprio-e-transferências).
2. R19 · avaliar contratos sem primeira entrega em `reconcileContracts`,
   `openDeliveries` e `previousDeliveries`. R16 requer pessoas e aparelhos.
   Londrina segue sem memória de cálculo. AGENTS revisado, regras mantidas.

## 2026-12-13 · contagem mensal

[PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24) em
`integration/farm-planning` sobre `337a351`, main `1795b80`. Dez PRs nas
mesmas pontas e bases na retomada. #16–23 na integração, #5 separado.
Consulte `git log -1`, [checks](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks)
e [testes](TESTS.md). Versão 0.17.0, sem merge ou publicação.

1. [Reproduzir](docs/usability.md) julho e agosto, restaurar o plano
   [V7](docs/project.md#contagem-física-mensal) e conferir a diferença de
   duas sacas. O histórico permite consultar meses com faturas posteriores.
2. R19 · avaliar saídas para outros fins sem dupla baixa. R16 depende de
   pessoas e aparelhos. Falta a memória de cálculo original de Londrina.
   AGENTS revisado, regras mantidas.

## 2026-12-13 · estoque de origem

[PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24) em
`integration/farm-planning` sobre `0136d09`, main `1795b80`. Dez PRs nas
mesmas pontas e bases na retomada. #16–23 na integração, #5 separado.
Consulte `git log -1`, [checks](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks)
e [testes](TESTS.md). Versão 0.17.0, sem merge ou publicação.

1. [Reproduzir](docs/usability.md) a falta de 20 sc com caixa positivo e
   comparar a cobertura exata. [V6](docs/project.md#estoque-e-perdas)
   permite uma abertura e perdas acumuladas por produto.
2. R19 · investigar contagens por mês e perdas datadas sem dupla baixa.
   R16 ainda requer pessoas e aparelhos. Falta a memória de cálculo de
   Londrina. AGENTS revisado, regras mantidas.

## 2026-12-13 · entregas na virada

[PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24) em
`integration/farm-planning` sobre `618cf8a`, main `1795b80`. Dez PRs nas
mesmas pontas e bases na retomada. #16–23 na integração, #5 separado.
Consulte `git log -1`, [checks](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks)
e [testes](TESTS.md). Versão 0.17.0, sem merge ou publicação.

1. [Reproduzir a virada](docs/usability.md) com faturas quitadas, entrega
   parcial e vencimento. [V5](docs/project.md#entregas-entre-exercícios)
   distingue compromisso de disponibilidade física.
2. R19 · conferir disponibilidade real do estoque de origem e perdas antes
   de prometer novas entregas. R16 requer pessoas e aparelhos. Londrina
   segue sem memória de cálculo original. AGENTS revisado, regras mantidas.

## 2026-12-13 · entregas de um contrato físico

[PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24) em
`integration/farm-planning` sobre `a0414e2`, main `1795b80`. Dez PRs com
as mesmas pontas e bases na retomada. #16–23 na integração, #5 separado.
Consulte `git log -1`, [checks](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks)
e [testes](TESTS.md). Versão 0.17.0, sem merge nem publicação.

1. [Reproduzir](docs/usability.md) duas entregas, pagamento parcial e venda
   avulsa. [Contrato V4](docs/project.md#entregas-por-contrato) preserva
   as cópias anteriores. Identificadores são declarados.
2. R19 · conferir obrigações físicas pendentes na troca de exercício sem
   copiar estoque nem gerar cobrança. R16 depende de participantes e
   aparelhos. Londrina continua sem memória de cálculo original.

## 2026-12-13 · virada do exercício

[PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24) em
`integration/farm-planning` sobre `040514d`, main `1795b80`. Na retomada,
dez PRs com as pontas e bases anteriores. #16–23 integrados na branch,
#5 separado. Para esta entrega use `git log -1`, [checks](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks)
e [evidências locais](TESTS.md). Versão 0.17.0, sem merge ou publicação.

1. [Reproduzir](docs/usability.md) o fechamento de junho, antecipação em
   julho e atraso em agosto. Guardar os dois exercícios. [Guia V3](docs/project.md#parcelas-entre-exercícios).
2. Próximo R19 · conferir entregas parciais de um contrato sem repetir
   faturamento. R16 requer participantes e aparelhos. Londrina segue
   pendente da memória de cálculo original.

## 2026-12-13 UTC · parcelas e caixa comparável

[PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24), branch
`integration/farm-planning` sobre `461d274`, main `1795b80`. Retomada com
dez PRs nas mesmas pontas e bases registradas. #16–23 integrados na branch.
#5 mantém histórico separado. Consulte `git log -1`, [checks do PR](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks)
e [testes](TESTS.md) para a entrega. AGENTS revisado sem mudança de regra.
Versão 0.17.0, sem merge ou publicação.

1. [Reproduzir](docs/usability.md) o saldo inicial, duas vendas no mesmo
   mês e uma parcela antecipada. Confira em [Projeto](docs/project.md#vendas-por-fatura)
   o tratamento de vencidos, garantias e a separação dos dois arquivos V2.
2. Prosseguir com R19 pelo transporte de saldos entre anos. Não restaurar
   vendas já liquidadas ou lançar a entrega física novamente. R16 requer
   pessoas e aparelhos. Londrina ainda depende da memória original.

## 2026-12-12 · auditoria do plano, produção regional e risco

[PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24) · `integration/farm-planning`
sobre `3176e02`, main `1795b80`. Dez PRs conferidos, mesmas pontas e bases da
retomada. Verifique `git log -1` e [Actions](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks)
para a revisão de entrega. Versão 0.17.0, sem merge ou publicação. AGENTS
revisado, sem mudança de regra.

1. [Reproduzir](docs/auditoria-2026-12-12.md) o empate decimal e o café
   do [Painel](docs/painel.html#historico) ao plano. [Evidências](TESTS.md).
2. Próximo passo em R19 é vincular um recebimento a uma fatura entre duas
   vendas da mesma atividade e testar a liquidação parcial sem duplicação.
   R16 exige pessoas e aparelhos. Londrina permanece em revisão documental.

## 2026-12-12 · plano guiado no [PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24)

Branch `integration/farm-planning` sobre `49a09b3`, main `1795b80`. Obtenha
a entrega por `git log -1` e [checks do PR](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).
Dez PRs conferidos na retomada. #5 continua a única ponta remota fora da
integração, com funcionalidade já coberta. #16–23 permanecem ancestrais.
Versão 0.17.0 preservada. Sem merge ou publicação. Princípios atualizados
em AGENTS.md a pedido do mantenedor.

- Abra [Projeto](docs/projeto.html#guiado) e escolha Testar exemplo.
  [Roteiro e medições](docs/usability.md) · [método](docs/project.md) ·
  [testes](TESTS.md). Verifique os R$ 56 mil de necessidade de caixa e
  os R$ 28 mil a receber. A previsão V2 não contém a garantia bloqueada.
- R19 deve separar lotes e faturas sem alongar a primeira estimativa.
  R16 depende de pessoas e aparelhos. A [ficha de Londrina](docs/conab-costs-audit.md#londrina-2004)
  continua pendente de documento externo.

## 2026-12-12 · conciliação de vendas no [PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24)

Branch `integration/farm-planning` sobre `1f13d6c`, main `1795b80`. Veja
`git log -1` e [checks do PR](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks).
Os dez PRs foram conferidos antes da alteração. Sem mudanças em #5 e #16–23
desde a última revisão. #5 é a única ponta remota não ancestral. Sem merge,
publicação ou mudança de 0.17.0. AGENTS.md revisado, sem alteração de regra.

- Reproduza o [exemplo de venda e liquidação](docs/project.md), confira
  R$ 58 mil para manter a reserva no cenário antecipado, a reversão de
  R$ 14.600 e a [paridade do CSV](TESTS.md).
- R18 deve tratar recebimentos fracionados do mesmo lote e garantias.
  R16 depende de testes com pessoas e aparelhos. A [ficha de Londrina](docs/conab-costs-audit.md#londrina-2004)
  segue pendente. Não atribuir à Conab regra de arredondamento sem a fonte.

## 2026-12-12 · atividades datadas e reserva no [PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24)

Retomada sobre `d7b499e` em `integration/farm-planning`. Consulte `git log -1`
e os [checks do PR](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks)
para o SHA entregue. Main conferida em `1795b80`. Nenhuma publicação,
alteração de 0.17.0 ou integração em main. AGENTS.md revisado, sem nova regra.

- As pontas #16–#23 da tabela histórica continuam ancestrais, sem mudanças.
  A única branch remota fora da integração é #5 (`f22305d`, base main).
  O GitHub indica conflito ali. O filtro e o CSV estão no #16, a atualização
  das referências em main/#17 e o vínculo fonte B3/ajuste em
  `market_history.validate_b3_row`. Não reaplicar as pilhas. #24 é o candidato único.
- Reproduza [safra, crédito, leite e reserva](docs/project.md). Verifique o
  limite no centavo, o calendário incompatível e a reabertura. Confira
  [o café no Painel](docs/regional.md) e [as evidências](TESTS.md).
- Próximo passo R17. Conciliar contratos e recebimentos sem duplicar volume
  e distinguir lançamentos internos. R16 exige pessoas e dispositivos.
  Londrina 2004 ainda requer a memória original das linhas 42 e 47.

## Histórico de execução

## 2026-12-12 · retomada dos testes no PR #24

A interface está em `b30f8df`. O ajuste seguinte corrige o percurso do
teste que media um gráfico ainda fechado. Recupere o SHA com `git log -1`
e confira [o navegador no PR](https://github.com/ViniciusNCorazza/agrofinbr/pull/24/checks)
e [a reprodução em HTTP](TESTS.md). A arquitetura, as fontes, o plano de
entrega e o código da plataforma permanecem os mesmos nesta correção.

## 2026-12-12 · experiência de uso no [PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24)

Retomada na mesma branch `integration/farm-planning` sobre `64a212d`.
Main verificada em `1795b80`. Use `git log -1` para identificar esta entrega
e confira os checks nesse SHA. O PR continua rascunho. Sem merge, mudança de
0.17.0 ou publicação. As instruções permanentes de simplicidade estão em
[AGENTS](AGENTS.md). A tabela abaixo continua válida para a consolidação.

1. Rode `python scripts/sync_interface.py` e siga a [comparação das 18 telas](docs/usability.md).
2. Reproduza Safra → caixa → crédito → impressão e abra o JSON em Projeto.
   Veja [TESTS](TESTS.md) para valores e condições. O JSON conserva fluxos,
   não o formulário físico. Para múltiplos componentes, mantenha importação explícita.
3. Priorize R16 em celular físico e leitor de tela e R13 para origem e datas
   dos componentes. Continuam pendentes a memória de Londrina e a revisão externa.

## 2026-12-11 · histórico da consolidação

`integration/farm-planning` sobre `main` `1795b80` (#15). Último merge de
consolidação `b5c5a26`. Recupere a revisão desta entrega com `git log -1`.
Não houve merge em main, publicação ou mudança da versão 0.17.0.

| PR | HEAD | Destino verificado | Incorporação |
| --- | --- | --- | --- |
| #19 | `442c14d` | main | recuperação de investimentos |
| #21 | `81c15ab` | fix/investment-recovery | patrimônio e dívida |
| #22 | `589dcb9` | feature/financed-investment-comparison | sazonal, ponta inicial |
| #16 | `03c4233` | main | filtro e CSV |
| #17 | `0b91ab4` | review/market-level-csv | referências, merge `ef99ef7` |
| #18 | `8b6782c` | main | trigo, merge `9820196` |
| #20 | `d0cac23` | main | IPCA, merge `c25d943` |
| #23 | `05b26df` | main | BCB, merge `b5c5a26` |
| #5 | `f22305d` | main | substituído funcionalmente, sem merge |

O #5 é a única ponta remota não ancestral entre as nove examinadas.
Os filtros e CSV estão no #16, a revalidação das referências em main e #17
e o contrato B3 em `validate_b3_row`. Não reaplicar as pilhas sobre esta
entrega. Os PRs anteriores foram preservados. Evidências históricas em
[TESTS](TESTS.md) e [CHANGELOG](CHANGELOG.md), critérios em [ROADMAP](ROADMAP.md).

1. Consulte `git status -sb`, `git fetch origin`, `git log -1` e
   [PRs abertos](https://github.com/ViniciusNCorazza/agrofinbr/pulls).
   Compare as pontas e os [checks](https://github.com/ViniciusNCorazza/agrofinbr/actions)
   do SHA final, em especial o navegador por arquivo local.
2. Reproduza a [jornada da fazenda](docs/project.md) e a
   [conferência PAM](docs/regional.md). Verifique o PDF e a abertura do JSON.
3. Priorize origem e datas dos lançamentos importados. Mantenha Londrina
   2004 em revisão até obter a memória das linhas 42 e 47. Faltam também
   revisão externa, leitor de tela e aparelho físico. AGENTS.md foi revisado
   sem mudança de regra permanente. Integração em main depende de autorização.

## Critério de encerramento de uma etapa

Registre data, base/branch/PR, objetivo, arquivos alterados, decisão e motivo, testes e evidência, limitações, bloqueios, prioridade e próxima ação concreta. Faça referência a detalhes em documentos especializados. Não registre informações pessoais ou credenciais. Se não puder executar uma ação, indique o motivo; não simule resultado. Use o HEAD real para recuperar o hash deste commit. Consulte [AGENTS.md](AGENTS.md) para as regras permanentes.
