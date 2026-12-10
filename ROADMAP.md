# Roadmap operacional — AgroFinBR

Revisão: 2026-12-10. A estratégia, critérios de qualidade e evolução histórica existentes permanecem em [docs/roadmap.md](docs/roadmap.md); este arquivo é a fila operacional única de prioridades. Estados: pendente, em revisão, implementado (branch), concluído (integrado e verificado), bloqueado (dependência externa). Prioridade P0 = integridade/continuidade; P1 = núcleo e dados; P2 = evolução.

| ID | Prioridade | Estado | Próxima entrega e aceite |
| --- | --- | --- | --- |
| R01 | P0 | Concluído na main (`8505bce`); PR #5 e PR #14 monitorados | Cadeia [PR #11](https://github.com/ViniciusNCorazza/agrofinbr/pull/11) → [#12](https://github.com/ViniciusNCorazza/agrofinbr/pull/12) → [#13](https://github.com/ViniciusNCorazza/agrofinbr/pull/13) integrada em `main` via fast-forward (`ba43f14` + `8505bce`) com workflows e deploy do GitHub Pages confirmados verdes. Branches antigas `#11–#13` removidas. [PR #14](https://github.com/ViniciusNCorazza/agrofinbr/pull/14) (`bc0a63b`) em paralelo; [PR #5](https://github.com/ViniciusNCorazza/agrofinbr/pull/5) (`f22305d`) auditado (apenas filtro comercial e CSV nominal em `mercado.html` aguardam revisão). |
| R02 | P0 | Concluído na main (`ba43f14`) | Sete documentos presentes e integrados na `main`, validados por `test_continuity_docs.py` e linkados no `README.md`. Manter sincronização contínua nos próximos ciclos. |
| R03 | P1 | Diagnósticos no CI (`9f9f1f5` 4/4 verdes); análise dos logs pendente | Baseline 1.086 aceitas, 622 revisões e 12 índices (`48312919166`); `9f9f1f5` adicionou classificadores não sensíveis (`reconciliation_magnitude_bands`, `reconciliation_factor_hints`, `productivity_review_patterns`, `header_rejection_causes`, `NATIVE_TONNE_DIAGNOSTICS`) e passou 12/12 jobs (`48530184373`). Próximo: extrair contagens dos logs autenticados do Actions e coordenar com PR #14 (`bc0a63b`, mamona/leite) sem alterar tolerâncias nem inferir valores. |
| R04 | P1 | Mamona validada no PR #14. Diagnóstico de leite implementado na branch | Reconciliação numérica documentada em 187 abas leiteiras. Revisar as 24 pendentes, incluindo 15 cabeçalhos sem confirmação independente da unidade, obter a memória de cálculo de Patos de Minas 2025 e comprovar o manejo por período antes de aceitar referências e a unidade agrícola nativa de 50 kg. [Auditoria](docs/conab-costs-audit.md#leite-estadual). |
| R05 | P1 | Validação local combinada aprovada (dcd4c8e); licença ANP `CC BY-ND 3.0` documentada | 12 arquivos, 77.467 observações, 132 séries, 66 partições, 33 geografias; parser do navegador e hashes aprovados. Licença padrão Gov.br/ANP `CC BY-ND 3.0` restringe redistribuição de derivados sem autorização específica; manter processamento local até confirmação documental e cobertura municipal. |
| R06 | P1 | Em revisão / dependências externas | Investigar as 29 categorias sem preços, todas as séries de cada produto e históricos integrais; priorizar fontes oficiais/licenciadas. Candidatas CEPEA `CC BY-NC 4.0` identificadas (Laranja Indústria e Açúcar Cristal); solicitações Conab/DERAL/B3 em minuta sem presumir envio. |
| R07 | P1 | Integrado na main (`6dad4bd`); Ciclo 33 na branch `feature/decision-cli-and-protection-html` | Relatórios HTML imprimíveis até `insurance_report_html` e `feed_budget_report_html` integrados na `main`. Ciclo 33 na branch adiciona `price_protection_report_html` e os subcomandos CLI `insurance`, `price-protection` e `feed-budget` (`--html`/`--title`), totalizando 23 relatórios HTML autônomos e 56 subcomandos CLI. Próximo: confirmar CI desta branch e ampliar cruzamentos pecuários quando houver leitores validados (R04). |
| R08 | P1 | Integrado na main (`f14d750`); verificação manual de acessibilidade pendente | Padronização visual de 2 casas decimais em todas as 18 páginas `docs/*.html` e `reporting.py`, relatórios imprimíveis, **Fases 1–3 do redesign visual Agro Institucional Limpo nas 18/18 páginas** (`a54c5c8`), **Ciclos 27–30** (`.field-group` e CSS responsivo defensivo em todas as 12 calculadoras interativas, `65b5d61`) e **guardião automatizado de acessibilidade HTML** (`test_all_18_pages_accessibility_structure`, `f14d750`) integrados na `main`. Próximo: verificação manual com leitores de tela e dispositivos físicos. |
| R09 | P2 | Oráculos internos integrados na main (`f14d750`); revisão externa pendente | Suíte [test_review_protocol_oracles.py](tests/test_review_protocol_oracles.py) validando os 6 casos de referência de `docs/review-protocol.md` (crédito, seguro, proteção, alimentação, indicador e simplex) integrada na `main`. Revisão metodológica independente externa e piloto voluntário permanecem pendentes. |
| R10 | P2 | Confirmado no CI (`55359cd`) | `scripts/check_core_parity.py` (263 campos em `index.html`, `pecuaria.html` e `investimentos.html`) e `scripts/check_economics_parity.py` (orçamento econômico + 16 checagens de referências locais Conab) somados às demais 13 suites cobrem os campos e cenários exercitados em `browser-demo.yml`, sem comprovar cobertura integral da camada Python/JS. |
| R11 | P2 | Bloqueado por decisão do mantenedor | Publicar versão somente com autorização explícita, CI, build, metadados e revisão de distribuição. Não confundir 0.18 em desenvolvimento com release. |
| R12 | P1 | Integrado na main (`a54c5c8`) | Correções numéricas `N01`–`N09` (incluindo `copy_abs()` em `hedge`, `wholefarm`, `study`, `regional` e `reporting._money` sob baixa precisão `Decimal`), integração safra-caixa e financiamento datado SAC/PRICE integrados na `main` e validados em [test_numeric_boundaries.py](tests/test_numeric_boundaries.py). |

## Dependências e acompanhamento

- R03/R04: [auditoria de custos](docs/conab-costs-audit.md). R05/R06: [fontes](DATA_SOURCES.md), [cobertura](docs/market-data-017.md) e [minutas](docs/market-source-requests.md).
- R08/R09: [TESTS.md](TESTS.md), [estabilização](docs/stabilization.md), [revisão independente](docs/review-protocol.md), [piloto](docs/pilot.md).
- A cada etapa, atualize o estado, a evidência de aceite e as dependências do item; reordene com justificativa. Itens concluídos ficam registrados no [CHANGELOG.md](CHANGELOG.md). Não use números antigos como contagem atual.


## Trilhas transversais de evolução solicitadas pelo mantenedor

As dez áreas formam critérios operacionais complementares aos IDs anteriores; não duplicar tarefas nem declarar uma área concluída por um teste isolado.

| Área | Vínculo | Próximo aceite verificável |
| --- | --- | --- |
| Mercado | R05/R06 | Inventário por produto, praça, frequência e fonte; todas as séries; importações com contagens/hash e comparação de observações; não preencher lacunas. |
| Custos | R03/R04 | Disposições, reconciliação, unidade nativa e metadados por arquivo; expandir culturas e leitores pecuários sem equivalências indevidas. |
| Calculadoras | R07/R08/R10 | Oráculos exatos, casos de limite, paridade e consistência de resultados/exportações. |
| Gráficos | R08 | Amostra de traço real em legendas, unidade, data, escala, séries comparáveis, nenhum gráfico vazio; validar todos os recortes relevantes. |
| Integração | R07 | Transferências locais explícitas com unidade e proveniência; confirmação, idempotência e teste ponta a ponta. |
| Interface | R08/R09 | Navegação coerente e responsividade em todas as páginas, estados vazios/erro e tarefas de usuários. |
| Acessibilidade | R08 | Atalho ao conteúdo, foco, teclado, contraste, ampliação, leitor de tela, testes em motores e dispositivos distintos; sem alegar certificação. |
| Desempenho | R08/R10 | Medir mesmas cargas e ambiente, preservar pontos/precisão, documentar tempo e memória sem metas arbitrárias. |
| Qualidade | R01/R02/R08/R09 | Testes unitários, independentes, integração e regressão do site todo; revisão metodológica e evidência por HEAD. |
| Segurança | R01/R08 | Limites de arquivos, validação de importações, CSP, privacidade, dependências e integridade das fontes; sem publicação automática. |
