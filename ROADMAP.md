# Roadmap operacional — AgroFinBR

Revisão: 2026-12-10. A estratégia, critérios de qualidade e evolução histórica existentes permanecem em [docs/roadmap.md](docs/roadmap.md); este arquivo é a fila operacional única de prioridades. Estados: pendente, em revisão, implementado (branch), concluído (integrado e verificado), bloqueado (dependência externa). Prioridade P0 = integridade/continuidade; P1 = núcleo e dados; P2 = evolução.

| ID | Prioridade | Estado | Próxima entrega e aceite |
| --- | --- | --- | --- |
| R01 | P0 | Concluído na main (`ba43f14`); CI/Pages confirmado; PR #5 auditado | Cadeia [PR #11](https://github.com/ViniciusNCorazza/agrofinbr/pull/11) → [#12](https://github.com/ViniciusNCorazza/agrofinbr/pull/12) → [#13](https://github.com/ViniciusNCorazza/agrofinbr/pull/13) integrada em `main` via fast-forward (`ba43f14`) mediante autorização do mantenedor; CI da integração e Pages de `8505bce` confirmados no Actions. Auditoria do [PR #5](https://github.com/ViniciusNCorazza/agrofinbr/pull/5) (`f22305d`): validações B3/importação/navegação já estão em `main`; apenas filtro por nível comercial e exportação CSV nominal em `mercado.html` aguardam revisão de licença/gerador offline. |
| R02 | P0 | Concluído na main (`ba43f14`) | Sete documentos presentes e integrados na `main`, validados por `test_continuity_docs.py` e linkados no `README.md`. Manter sincronização contínua nos próximos ciclos. |
| R03 | P1 | Validado parcialmente (PR #12) | Baseline 1.086 aceitas, 622 revisões e 12 índices (48312919166); 30 revisões de tonelada, zero aceitas. Investigar 332 motivos primários de reconciliação, 31 produtividades não numéricas e metadados, sem inferência. |
| R04 | P1 | Mamona implementada em branch; expectativa diagnóstica corrigida após CI de `5f546e3`, novo CI pendente | Ampliar custos às demais culturas e pecuária, inclusive arquivos de sociobiodiversidade pertinentes. Mamona: arquivo 2008–2025 (27 abas), apenas R$/ha e 60 kg inequívocos; 50 kg em revisão, conferir novo CI e manter contagens separadas. Inventariar edições e deduplicar semanticamente com evidência; leitores específicos para unidades pecuárias. |
| R05 | P1 | Validação local combinada aprovada (dcd4c8e); redistribuição pendente | 12 arquivos, 77.467 observações, 132 séries, 66 partições, 33 geografias; parser do navegador e hashes aprovados. Revisar condições de reutilização específicas, cobertura municipal e integração autorizada, sem publicar antes. |
| R06 | P1 | Pendente / dependências externas | Investigar as 29 categorias sem preços, todas as séries de cada produto e históricos integrais; priorizar fontes oficiais/licenciadas. Solicitações Conab/DERAL/B3 estão em minuta; não presumir envio ou permissão. |
| R07 | P1 | Integrado na main (`ba43f14`); CI confirmado | `scheduled_crop_cash_budget`, `integrated_crop_credit_plan`, `cost_reference` e relatórios imprimíveis/CLI até `feedlot_report_html` e `dairy_report_html` integrados na `main` (`ba43f14`; Ciclos 14–18 confirmados no CI `3fecfa7` e Ciclos 19–20 validados localmente). Nova etapa em PR #14: exportação datada de SAC/Price ao projeto; verificar testes/CI e ampliar cruzamentos pecuários quando houver leitores validados. |
| R08 | P1 | Integrado na main (`ba43f14`); CI confirmado | Padronização visual de 2 casas decimais em todas as 18 páginas `docs/*.html` e `reporting.py`, acessibilidade estática/dinâmica, endurecimento CI DERAL/IPCA e relatórios imprimíveis integrados na `main` (`ba43f14`). Próximo: acessibilidade manual e desempenho. |
| R09 | P2 | Pendente | Revisão metodológica independente por domínio, piloto voluntário com dados sintéticos e melhoria de navegação/usabilidade. |
| R10 | P2 | Confirmado no CI (`55359cd`) | `scripts/check_core_parity.py` (263 campos em `index.html`, `pecuaria.html` e `investimentos.html`) e `scripts/check_economics_parity.py` (orçamento econômico + 16 checagens de referências locais Conab) somados às demais 13 suites cobrem os campos e cenários exercitados em `browser-demo.yml`, sem comprovar cobertura integral da camada Python/JS. |
| R11 | P2 | Bloqueado por decisão do mantenedor | Publicar versão somente com autorização explícita, CI, build, metadados e revisão de distribuição. Não confundir 0.18 em desenvolvimento com release. |

| R12 | P1 | Limites e integração safra-caixa aprovados no CI de `2aa4c61` (PR #14); financiamento datado aprovado no CI de `247c5d8` | N01–N04: precisão de taxa zero, perda total, VPL junto ao limite -100% e validação exata de fluxo. Novo teste racional em [auditoria 10/12](docs/auditoria-tecnica-2026-12-10.md). Distribuição mensal exata confirmada no CI de `2aa4c61`; cronogramas datados SAC/Price e precisão de exportação sazonal aprovados no CI de `247c5d8`. Ampliar revisão de limites Decimal em próxima etapa. |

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
