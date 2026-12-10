# Estado do projeto — AgroFinBR

Último levantamento: 2026-12-10. Main inspecionada: [8505bcea](https://github.com/ViniciusNCorazza/agrofinbr/commit/8505bcea3cc8958e2980cb8cac5631d3289564b7) (`Unit tests`, `Package`, `Privacy`, `Pages build and deployment` confirmados verdes no Actions). Desenvolvimento 0.18 (metadado em [pyproject.toml](pyproject.toml): 0.17.0; sem publicação no PyPI). Branch ativa: `feature/conab-cost-reconciliation-r03` (`9f9f1f5` com **4/4 suites verdes**, avançando no Ciclo 22). PRs abertos em paralelo no remoto: [PR #14](https://github.com/ViniciusNCorazza/agrofinbr/pull/14) (`audit/2026-12-10-numeric-boundaries`, `bc0a63b`) e [PR #5](https://github.com/ViniciusNCorazza/agrofinbr/pull/5) (`f22305d`). Os sete documentos de continuidade estão integrados na `main`.

## Estado operacional mais recente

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
- PR #11 contém correções de integridade SHA-256 do acervo normalizado, limites de leitura, tipos SIDRA/JSON, precisão Fisher, inventário/âncoras/CSP e cobertura de regressão. Dados originais não alterados conforme auditoria. Essas correções estão na branch, não necessariamente em main. [Relatório](docs/auditoria-tecnica-2026-12-09.md).
- Decisões vigentes: processamento local; fontes/licenças separadas; nenhuma substituição inventada de ausências; confirmação explícita para aplicar referência; centavos/precisão e paridade por módulo; publicação manual autorizada. [Privacidade](PRIVACY.md), [segurança](SECURITY.md), [publicação](docs/publishing.md).
- Limites: modelos experimentais; revisão externa, acessibilidade completa, outros navegadores e dispositivos físicos pendentes; sem base integral Conab, custos pecuários normalizados, redistribuição DERAL/B3 autorizada ou publicação diesel ANP. Consulte [ROADMAP.md](ROADMAP.md), [TESTS.md](TESTS.md) e [HANDOFF.md](HANDOFF.md).

## Como manter

Atualize este arquivo quando mudar arquitetura, estado, decisões ou limitações; detalhes de fórmula e evidências permanecem nos documentos de domínio. O histórico de alterações é o [CHANGELOG.md](CHANGELOG.md).
