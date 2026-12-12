# Estado do projeto — AgroFinBR
Em 2026-12-11, main está em `1795b80` após a integração do PR #15. Na branch `review/conab-trigo-tonelada`, o normalizador e o validador independente reconciliam 15 referências locais de trigo em R$/t. Nas nove novas abas, a coluna D de sacas delimita a coluna C de toneladas. As 15 pendências estão discriminadas na [auditoria](docs/conab-costs-audit.md#colunas-de-hectare-tonelada-e-saca). A [reconstrução de Londrina 2004](docs/conab-costs-audit.md#londrina-2004) identifica o subtotal C40 na diferença entre unidades. A aba segue em revisão. O pacote está em 0.17.0.

### Levantamento anterior à integração do PR #15


## 2026-12-11 — crédito sazonal em revisão

Na branch `feature/seasonal-cash-comparison`, sobre #21 (`81c15ab`), Investimentos compara o projeto A com um crédito SAC, Price ou sazonal, usando o mesmo cronograma datado da exportação. Apresenta a primeira falta de caixa e a necessidade máxima após o aporte inicial. Limites de 120 meses na comparação, 600 meses no cronograma e 12 meses no componente de caixa. [Evidências](TESTS.md) · [Método](docs/investment.md#crédito-sazonal-e-capital-adicional)

## 2026-12-11 — investimento financiado em revisão

Na branch `feature/financed-investment-comparison`, sobre #19 (`442c14d`), o projeto A mensal pode ser avaliado antes da dívida e pelo capital próprio, com taxas distintas. A simulação compartilha as prestações em centavos com a exportação datada do financiamento. Exige um único empréstimo SAC ou Price, nova entrada e cobertura integral das prestações. A main `1795b80` ainda não inclui essas alterações. O IPCA de novembro pertence ao PR independente #20 (`d0cac23`). Versão 0.17.0.

### Histórico do PR #19

Em 2026-12-11, a main verificada é `1795b80`, com o PR #15 integrado. A branch `fix/investment-recovery` inclui o cálculo do maior déficit, da primeira recuperação e da recuperação mantida, com validação cruzada em Python e no navegador. O catálogo de arquitetura e as fronteiras dos módulos estão em [ARCHITECTURE.md](ARCHITECTURE.md). O código está em 0.17.0 e o PyPI informou 0.16.0. [Evidências e limites](TESTS.md)

### Histórico anterior ao merge do PR #15

## 2026-12-11 — Mercado

Na branch `fix/ipca-november-2026`, base main `1795b80`, o índice de referência passou a novembro de 2026. O histórico das cotações e a base trimestral de abates permanecem iguais. A [conferência das séries](docs/market.md#ipca-de-novembro-de-2026) é independente dos PRs de filtro e CSV. Ver [testes](TESTS.md).

### Histórico anterior

## 2026-12-11 — BCB, crédito rural a pessoas físicas

Na branch `feature/rural-credit-crop-year`, base main `1795b80`, a biblioteca e o terminal consultam as séries mensais SGS 20701 e 20609 por ano civil ou por período completo de julho a junho. Foram confrontados os 180 meses comuns de julho de 2011 a junho de 2026. Os dados continuam sob demanda e podem ser revisados. O PR #22 de simulação de crédito é independente. [Método e limites](docs/credit.md#período-de-julho-a-junho)

### Histórico anterior à integração do PR #15

Levantamento de 2026-12-11. A main verificada está em `74c6a52` (ciclo 32). O [PR #15](https://github.com/ViniciusNCorazza/agrofinbr/pull/15), branch `review/decision-cli-integrity`, preserva o ciclo 33 de `da019b1`, exige cobertura explícita no comando de seguro e alinha a exibição de centavos dos relatórios ao navegador. Versão do pacote 0.17.0. [Testes](TESTS.md) e [ponto de retomada](HANDOFF.md).
Levantamento de 2026-12-11. O [PR #15](https://github.com/ViniciusNCorazza/agrofinbr/pull/15) foi integrado à main em `1795b80` com o ciclo 33, cobertura de seguro explícita e correções na apresentação monetária. Versão do pacote 0.17.0. A branch `review/market-level-csv` adiciona seleção de nível comercial e download nominal no Mercado. [Testes](TESTS.md) e [ponto de retomada](HANDOFF.md). Na branch `fix/market-reference-transfer`, a confirmação de referências também mostra a unidade de destino e admite os indicadores de arroz em reais com percentual de grãos inteiros no nome.

No leitor de leite integrado pelo PR #14 em 2026-12-10, há 187 de 211 abas de custos reconciliadas numericamente, 167 com empreendimento identificado. Há 24 em revisão e 11 índices. Doze das 15 abas com unidade ambígua fecham sob hipótese de coluna anual. Ver a [auditoria de Unaí e das unidades](docs/conab-costs-audit.md#energia-em-unaí-e-unidades-ambíguas).

A branch do PR #14 reconcilia os dois conjuntos de custos por rubrica em 157 abas leiteiras e conserva as demais disposições. O resultado é diagnóstico local. [Evidências por UF](docs/conab-costs-audit.md#reconciliacao-do-leite).

Em 2026-12-10 a main está em `8505bce`. O PR #14 inclui o diagnóstico local das planilhas estaduais de leite. A extração preserva as unidades declaradas e mantém as abas em revisão para uso financeiro. [Metodologia e cobertura](docs/conab-costs-audit.md#leite-estadual).


## Ampliação Conab — mamona (10/12)

O primeiro CI de `5f546e3` ([unitários](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48535073580), Python 3.12: 371 testes, uma falha; [normalização](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48535062655) interrompida no teste sintético anterior à leitura real) detectou expectativa antiga `other_cost_unit` para `CUSTO / 50 kg`. A classificação diagnóstica intencional agora é `sc50kg`; ajustada a expectativa e acrescentada variante `R$/50 KG`, mantendo assertions de status review, motivo unverified_cost_columns, coordenada e ausência de costs. Nenhum critério de aceitação mudou. CI do commit corretivo pendente.

HEAD anterior `247c5d89f8e2b7610499b71e035bd0c70ce6ccef` (PR #14): [unitários](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48533984389) (368 testes no log Python 3.13), [navegador](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48533984239), [pacote](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48533984183) e [privacidade](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48533984305) success; três workflows push também success. Evidência exclusiva desse SHA. Main permanece em `8505bce`, PR #14 em branch isolada. A matriz de normalização passa de 12 para 13 arquivos, mamona 2008–2025, com contrato estrito de 60 kg e relatório local portátil em Custos/Safra/Liquidez/Python. As 27 abas foram inspecionadas no catálogo histórico, não normalizadas ainda nesta etapa; a nova execução deve confirmar disposições, hash e importação. 50 kg e outras ambiguidades permanecem review. Sem publicação de dados. Veja [auditoria](docs/conab-costs-audit.md), [fontes](DATA_SOURCES.md) e [testes](TESTS.md).

## Continuidade da integração financiamento-projeto (10/12)

HEAD anterior `2aa4c61b7895e766068840f245e6d62eda884ef1` (PR #14): [unitários](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48532819763) (363 testes no log Python 3.13, quatro versões aprovadas), [navegador](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48532819884) (107 campos de safra, 18 páginas, 90 cenários de viewport, 417 séries e gerador offline sintético), [pacote](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48532819814) e [privacidade](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48532819758) success; três workflows push também success. Evidência exclusiva desse SHA. Main em `8505bce`; PR #14 aberto em branch isolada. Nova etapa: cronograma datado SAC/Price (Python, CLI e navegador) compatível com a importação de projeto, escolha explícita de desembolso e um sistema, correção de precisão da exportação sazonal. Novo CI pendente. Sem mudança de bases, versão ou publicação. Consulte [projeto](docs/project.md) e [testes](TESTS.md).

## Continuidade da integração safra-caixa (10/12)

PR #14, HEAD anterior `cefef69e6ef760be89d0d8941f9a45826f2ce216`: [unitários](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48531655489) (360 testes no log Python 3.13; quatro versões aprovadas), [navegador](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48531655349) (18 páginas, 90 viewports, 417 séries, 83 campos de paridade de safra), [pacote](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48531655390) e [privacidade](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48531655424) success. Também passaram os três workflows push. Evidência exclusiva desse SHA, não do novo commit. Main continua em `8505bce`; o PR #14 ainda é draft, sem merge. Na mesma branch de auditoria, endurecimento da distribuição mensal: conversão/alocação exata de centavos sob contexto Decimal fixo, resolução de seis casas percentuais no Python coerente com navegador, soma visível sem arredondar para 100%, testes de limites/paridade/Chromium. Novo CI pendente. Sem alteração de dados, fontes, versão ou publicação. Ver [integração](docs/integration.md) e [testes](TESTS.md).

## Revisão independente de 10/12

Main efetivamente observada: `8505bcea3cc8958e2980cb8cac5631d3289564b7`; o commit `ba43f14` difere dela somente em quatro arquivos Markdown. CI/Pages da main confirmado: [unitários 354 no log Python 3.13](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48528733299), [Pages](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48528731338), [privacidade](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48528733426), [pacote](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48528733292); navegador e fontes confirmados no commit de integração. Auditoria e correções N01–N04 em branch isolada, CI do novo HEAD pendente; veja [relatório](docs/auditoria-tecnica-2026-12-10.md). Não significa certificação nem revisão funcional integral independente.

## Estado operacional da integração

A `main` (`8505bce`, após integração de `#11 → #12 → #13` em `ba43f14`) concluiu os workflows do GitHub Actions e o deploy do GitHub Pages com sucesso (`48528733299`, `48528733292`, `48528733426`, `48528731338`). Na branch `feature/conab-cost-reconciliation-r03`, o commit `9f9f1f5` confirmou 4/4 suites verdes (incluindo `Normalize official Conab costs locally` nos 12 arquivos oficiais) e o Ciclo 22 adicionou os relatórios HTML independentes e flags `--html`/`--title` para `economics`, `partial-budget`, `land-payments` e `optimize-plan` com conversão exata de `Fraction` via `_as_decimal` (**364/364** testes Python e **9/9** confiabilidade aprovados localmente). Consulte [TESTS.md](TESTS.md) e [HANDOFF.md](HANDOFF.md).

Decisão: preservar arquitetura, modelos, dados originais, versão `0.17.0` e o trabalho paralelo do PR #14 (`bc0a63b`); confirmar o CI deste novo HEAD no Actions e prosseguir com as correções reais de R03–R09.

## Finalidade e arquitetura

Biblioteca experimental de análise agrofinanceira brasileira, CLI e calculadoras estáticas locais; não é feed em tempo real, recomendação financeira ou análise de crédito certificada. [README.md](README.md) descreve uso e módulos.

| Componente | Localização e responsabilidade |
| --- | --- |
| Pacote Python | src/agrofinbr/ — API, CLI (cli.py, __main__.py), cálculos e adaptadores públicos; Python >=3.10, sem dependência obrigatória. |
| Orçamento e produção | finance, economics, crop, livestock, practical; custos, produtividade, cenários e indicadores. |
| Crédito e caixa | credit, investment, seasonal_credit, debt_schedule, integration, cashflow, budget_io; cronogramas, importação/exportação e insuficiência de caixa. |
| Planejamento e propriedade | planning, machinery, leasing, diagnosis, wholefarm, farm_io; recursos, custos de máquinas, arrendamento e consolidação. |
| Risco e decisão | risk, portfolio, succession, decision, scenarios, hedge; hipóteses explícitas, sem calibração externa garantida. |
| Projetos e estudos | project, study, reporting, cost_reference; arquivos versionados, cenários, custos locais Conab × preços compatíveis e relatórios HTML locais. |
| Mercado e fontes | http, bcb, sidra, regional, market, market_history, market_intelligence, price_profile; contratos de dados, referências e análises históricas. |
| Interface | docs/ — 18 páginas HTML estáticas, JavaScript local, GitHub Pages; docs/market-data/ contém arquivos de histórico e índice. Sem backend de contas ou telemetria. |
| Validação e aquisição | tests/, scripts/, .github/workflows/; testes Python, JavaScript, Chromium, paridade, privacidade, pacote e workflows específicos de dados. |

## Capacidades e decisões verificadas no levantamento

- Base histórica publicada no site conforme documentação: 309.212 observações, 417 séries, 34/63 categorias; 29 sem histórico. Não confundir com um feed atualizado ou cobertura total de fontes. [Mercado](docs/market.md) e [fontes](DATA_SOURCES.md).
- Perfil de preços, correlação em períodos comparáveis, custos regionais importados localmente, filtros, gráficos condicionados à comparabilidade e transferência confirmada de produtividade para Safra; Liquidez recebe contexto sem preencher caixa. O custo econômico Conab não se converte automaticamente em COE/COT/CT ou caixa. [Auditoria Conab](docs/conab-costs-audit.md).
- PR #11 contém correções de integridade SHA-256 do acervo normalizado, limites de leitura, tipos SIDRA/JSON, precisão Fisher, inventário/âncoras/CSP e cobertura de regressão. Dados originais não alterados conforme auditoria. Essas correções foram integradas na main pela cadeia de PRs #11–#13. [Relatório](docs/auditoria-tecnica-2026-12-09.md).
- Decisões vigentes: processamento local; fontes/licenças separadas; nenhuma substituição inventada de ausências; confirmação explícita para aplicar referência; centavos/precisão e paridade por módulo; publicação manual autorizada. [Privacidade](PRIVACY.md), [segurança](SECURITY.md), [publicação](docs/publishing.md).

## Limitações conhecidas

A revisão metodológica independente, os testes em dispositivos físicos e a avaliação com leitores de tela estão pendentes. Há 639 abas Conab em revisão na matriz de 13 arquivos. As referências de leite e os históricos locais de DERAL, B3 e diesel ANP têm condições próprias de uso e cobertura. Consulte a [fila operacional](ROADMAP.md), o [registro das fontes](DATA_SOURCES.md) e a [auditoria dos custos](docs/conab-costs-audit.md).

## Como manter

Atualize este arquivo quando mudar arquitetura, estado, decisões ou limitações; detalhes de fórmula e evidências permanecem nos documentos de domínio. O histórico de alterações é o [CHANGELOG.md](CHANGELOG.md).
