# Estado do projeto — AgroFinBR

Último levantamento: 2026-12-09. Main inspecionada: [4ea83711](https://github.com/ViniciusNCorazza/agrofinbr/commit/4ea83711e39e1225698ecc0da65555355a9ab978). Desenvolvimento 0.18 (metadado em [pyproject.toml](pyproject.toml): 0.17.0; sem confirmação de publicação). Cadeia aberta: [PR #11](https://github.com/ViniciusNCorazza/agrofinbr/pull/11) (auditoria, 830d917) → [PR #12](https://github.com/ViniciusNCorazza/agrofinbr/pull/12) (custos, 443a34a) → [PR #13](https://github.com/ViniciusNCorazza/agrofinbr/pull/13) (site/mercado, base verificada `346e60a` com **26/26 checks verdes** em 9 workflows no CI). [PR #5](https://github.com/ViniciusNCorazza/agrofinbr/pull/5) (`f22305d`) foi auditado: B3/importação/navegação já integrados em `4ea8371`; resta apenas avaliar filtro de nível comercial e exportação CSV nominal em `mercado.html`. Os sete documentos de continuidade existem nesta cadeia, ainda não na main observada.

## Estado operacional mais recente

Base verificada antes deste commit: `346e60ac122483d29bc337187e4c599ecc1e859a` (`feature/site-and-market-quality-018`, PR #13, 26/26 checks verdes em 9 workflows no GitHub Actions). No Ciclo 10 (`R07`/`R10`): integração Python/CLI/HTML de referências locais de custos Conab e comparação estrita com preços municipais mensais ao produtor em [cost_reference.py](src/agrofinbr/cost_reference.py), `cost_comparison_html` em [reporting.py](src/agrofinbr/reporting.py), subcomandos `cost-references` e `cost-compare` em [cli.py](src/agrofinbr/cli.py), paridade Python/JS ampliada em [check_economics_parity.py](scripts/check_economics_parity.py) e [test_browser_economics.cjs](tests/test_browser_economics.cjs), documentação em [integration.md](docs/integration.md) e cobertura de testes em [test_cost_reference.py](tests/test_cost_reference.py) e [test_math_oracles.py](tests/test_math_oracles.py), mantendo inalteradas todas as 18 páginas `docs/*.html` e seus hashes CSP. Localmente passaram 328/328 testes Python, continuidade/integridade (6/6), `check_privacy.py` e verificação Chrome V8 de paridade/renderização HTML; a suíte Node.js/CDP aguarda o CI. Consulte [TESTS.md](TESTS.md) e [HANDOFF.md](HANDOFF.md).

Decisão: preservar arquitetura, modelos, dados originais e versão `0.17.0`; validar o novo HEAD do PR #13 no CI e aguardar autorização para integrar `#11 → #12 → #13` antes de avançar para R03–R06.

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
