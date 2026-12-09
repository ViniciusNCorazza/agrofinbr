# Estado do projeto — AgroFinBR

Último levantamento: 2026-12-09. Base inspecionada: [main 4ea83711](https://github.com/ViniciusNCorazza/agrofinbr/commit/4ea83711e39e1225698ecc0da65555355a9ab978); desenvolvimento: [PR #11](https://github.com/ViniciusNCorazza/agrofinbr/pull/11), base documental [cd57e1a2](https://github.com/ViniciusNCorazza/agrofinbr/commit/cd57e1a2e05474a3ccc3e02307923fa603064581). Revalide HEAD e status antes de usar este registro. A versão de desenvolvimento é 0.18; o metadado em [pyproject.toml](pyproject.toml) ainda é 0.17.0. Não equivale a uma versão publicada. O [PR #5](https://github.com/ViniciusNCorazza/agrofinbr/pull/5) também estava aberto, com conflitos reportados pela API; comparar diffs antes de integrar ou reaproveitar. Não pressupor merge de branches.

## Revisão de continuidade e custos (09/12/2026)

O HEAD documental 830d917 do [PR #11](https://github.com/ViniciusNCorazza/agrofinbr/pull/11) passou nos quatro workflows de PR; ainda não foi integrado. PR #5 permanece com conflitos. R03 está no [PR #12](https://github.com/ViniciusNCorazza/agrofinbr/pull/12), branch empilhada feature/conab-cost-review-018. A normalização de [75a7c8c](https://github.com/ViniciusNCorazza/agrofinbr/commit/75a7c8ccf8d3153b28dbaf79f1128ceda906f805) confirmou 985 aceitas, 723 em revisão, 12 índices; os hashes dos 12 arquivos são iguais à rodada 48295907233. Recuperada uma aba milho2; 305 erros primários de reconciliação e 160 custos não numéricos ainda exigem investigação. Nesta rodada o reconhecimento de cabeçalhos de 60 kg fica restrito aos formatos verificados; diagnósticos locais passam a avaliar todas as camadas e colunas independentes e distinguir cabeçalhos de tonelada/saca sem massa. Novo HEAD e contagens ainda dependem de CI. [Auditoria de custos](docs/conab-costs-audit.md).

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
