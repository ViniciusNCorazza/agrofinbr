# Estado do projeto — AgroFinBR

Último levantamento: 2026-12-09. Main inspecionada: [4ea83711](https://github.com/ViniciusNCorazza/agrofinbr/commit/4ea83711e39e1225698ecc0da65555355a9ab978). Desenvolvimento 0.18 (metadado em [pyproject.toml](pyproject.toml): 0.17.0; sem confirmação de publicação). Cadeia aberta: [PR #11](https://github.com/ViniciusNCorazza/agrofinbr/pull/11) (auditoria, 830d917) → [PR #12](https://github.com/ViniciusNCorazza/agrofinbr/pull/12) (custos, 443a34a) → [PR #13](https://github.com/ViniciusNCorazza/agrofinbr/pull/13) (site/mercado, base verificada 5d0f408). [PR #5](https://github.com/ViniciusNCorazza/agrofinbr/pull/5) (`f22305d`) foi auditado: B3/importação/navegação já integrados em `4ea8371`; resta apenas avaliar filtro de nível comercial e exportação CSV nominal em `mercado.html`. Os sete documentos de continuidade existem nesta cadeia, ainda não na main observada.

## Estado operacional mais recente

Base verificada antes deste commit: `5d0f40842b95627c929801fe4838ea8556585f71` (`feature/site-and-market-quality-018`, PR #13), com 7/7 execuções aprovadas no GitHub Actions. No Ciclo 3 (R07) desta branch: adicionados `scheduled_crop_cash_budget`, `IntegratedCropCreditPlan` e `integrated_crop_credit_plan` em [integration.py](src/agrofinbr/integration.py) (exportados em [__init__.py](src/agrofinbr/__init__.py)), com cronogramas multimês, alocação exata de centavos, separação explícita de receita diferida/COE excluído/acréscimos não caixa de COT-CT e crédito contratual fixo entre base e estresse. Localmente passaram 313/313 testes Python, `test_continuity_docs.py` (3/3), `examples/integrated_crop_credit.py` e `check_privacy.py` (271 arquivos); aguarda CI completo para o novo HEAD. Consulte [TESTS.md](TESTS.md) e [HANDOFF.md](HANDOFF.md).

Decisão: preservar arquitetura, páginas HTML estáticas existentes, dados originais e versão `0.17.0`; validar o novo HEAD do PR #13 no CI e aguardar autorização para integrar `#11 → #12 → #13` antes de avançar para R03–R06.

## Finalidade e arquitetura

Biblioteca experimental de análise agrofinanceira brasileira, CLI e calculadoras estáticas locais; não é feed em tempo real, recomendação financeira ou análise de crédito certificada. [README.md](README.md) descreve uso e módulos.

| Componente | Localização e responsabilidade |
| --- | --- |
| Pacote Python | src/agrofinbr/ — API, CLI (cli.py, __main__.py), cálculos e adaptadores públicos; Python >=3.10, sem dependência obrigatória. |
| Orçamento e produção | finance, economics, crop, livestock, practical; custos, produtividade, cenários e indicadores. |
| Crédito e caixa | credit, investment, seasonal_credit, debt_schedule, integration, cashflow, budget_io; cronogramas, importação/exportação e insuficiência de caixa. |
| Planejamento e propriedade | planning, machinery, leasing, diagnosis, wholefarm, farm_io; recursos, custos de máquinas, arrendamento e consolidação. |
| Risco e decisão | risk, portfolio, succession, decision, scenarios, hedge; hipóteses explícitas, sem calibração externa garantida. |
| Projetos e estudos | project, study, reporting; arquivos versionados, cenários e relatórios locais. |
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
