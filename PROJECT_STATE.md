# Estado do projeto — AgroFinBR

Último levantamento: 2026-12-09. Main inspecionada: [4ea83711](https://github.com/ViniciusNCorazza/agrofinbr/commit/4ea83711e39e1225698ecc0da65555355a9ab978). Desenvolvimento 0.18 (metadado em [pyproject.toml](pyproject.toml): 0.17.0; sem confirmação de publicação). Cadeia aberta: [PR #11](https://github.com/ViniciusNCorazza/agrofinbr/pull/11) (auditoria, 830d917) → [PR #12](https://github.com/ViniciusNCorazza/agrofinbr/pull/12) (custos, 443a34a) → [PR #13](https://github.com/ViniciusNCorazza/agrofinbr/pull/13) (site/mercado, base documental 40d7814). [PR #5](https://github.com/ViniciusNCorazza/agrofinbr/pull/5) é rascunho em conflito; comparar correções já incorporadas antes de reaproveitar. Conferir HEAD e status atuais antes de retomar. Os sete documentos de continuidade existem nesta cadeia, ainda não na main observada.

## Estado operacional mais recente

HEAD `40d7814db2d7c0d417c8ff9a03bd18cc434470c0`, PR #13: [unitários PR](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48329319001), [distribuição](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48329318825) e [privacidade](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48329318869) concluíram success. [Navegador PR](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48329318843) e [push](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48329305627) concluíram failure. No log do job 148393061962, o passo `node tests/test_browser_csv_integration.cjs` confirmou a regressão de importação Conab, 417 séries, 63 categorias e 18 páginas em smoke; falhou depois com `AssertionError: scale minimum matches data` em `assertBarGeometry` (linha 1076, chamada 1088, orçamento `index.html`). A causa ainda não foi reproduzida: comparar a escala monetária realmente renderizada e o oráculo, inclusive o sinal/posição do símbolo de moeda e a formatação pt-BR; não alterar cálculos ou enfraquecer a asserção sem evidência. As verificações posteriores não foram alcançadas. Consulte [TESTS.md](TESTS.md) e [HANDOFF.md](HANDOFF.md). A validação anterior de custos Conab (1.086 aceitas, 622 em revisão, 12 índices) e a validação local combinada ANP permanecem evidências históricas específicas dos respectivos commits; nenhuma nova observação, licença ou publicação nesta rodada documental.

Decisão: preservar a arquitetura e o histórico existentes, reforçar os links de entrada e a checagem documental, atualizar a fila operacional e registrar a falha de regressão como próxima ação P0. Não integrar a cadeia sem revalidar o HEAD e obter autorização pertinente.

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
