# Roadmap operacional — AgroFinBR

Revisão: 2026-12-09. A estratégia, critérios de qualidade e evolução histórica existentes permanecem em [docs/roadmap.md](docs/roadmap.md); este arquivo é a fila operacional única de prioridades. Estados: pendente, em revisão, implementado (branch), concluído (integrado e verificado), bloqueado (dependência externa). Prioridade P0 = integridade/continuidade; P1 = núcleo e dados; P2 = evolução.

| ID | Prioridade | Estado | Próxima entrega e aceite |
| --- | --- | --- | --- |
| R01 | P0 | Checks do PR #11 aprovados; PR #5 auditado | Integrar [PR #11](https://github.com/ViniciusNCorazza/agrofinbr/pull/11) → [#12](https://github.com/ViniciusNCorazza/agrofinbr/pull/12) → [#13](https://github.com/ViniciusNCorazza/agrofinbr/pull/13) após CI verde do HEAD e autorização do mantenedor. Auditoria do [PR #5](https://github.com/ViniciusNCorazza/agrofinbr/pull/5) (`f22305d`): validações B3/importação/navegação já estão em `main` (`4ea8371`); apenas filtro por nível comercial e exportação CSV nominal em `mercado.html` aguardam revisão de licença/gerador offline. |
| R02 | P0 | Implementado na cadeia #11–#13; revalidação pendente | Sete documentos presentes, teste de presença/links já validado em 830d917; ampliar entrada no README para todos os arquivos e checklist de PR. Confirmar CI do HEAD documental e integração na main. |
| R03 | P1 | Validado parcialmente (PR #12) | Baseline 1.086 aceitas, 622 revisões e 12 índices (48312919166); 30 revisões de tonelada, zero aceitas. Investigar 332 motivos primários de reconciliação, 31 produtividades não numéricas e metadados, sem inferência. |
| R04 | P1 | Pendente | Ampliar custos às demais culturas e pecuária, inclusive arquivos de sociobiodiversidade pertinentes. Inventariar edições e deduplicar semanticamente com evidência; leitores específicos para unidades pecuárias. |
| R05 | P1 | Validação local combinada aprovada (dcd4c8e); redistribuição pendente | 12 arquivos, 77.467 observações, 132 séries, 66 partições, 33 geografias; parser do navegador e hashes aprovados. Revisar condições de reutilização específicas, cobertura municipal e integração autorizada, sem publicar antes. |
| R06 | P1 | Pendente / dependências externas | Investigar as 29 categorias sem preços, todas as séries de cada produto e históricos integrais; priorizar fontes oficiais/licenciadas. Solicitações Conab/DERAL/B3 estão em minuta; não presumir envio ou permissão. |
| R07 | P1 | Ciclos 3 e 5 na branch (Python, CLI e `safra.html`) | Custos: filtros, gráfico e transferência local já existem. Em Python, `scheduled_crop_cash_budget` e `integrated_crop_credit_plan` conectam safra, crédito sazonal e liquidez de 12 meses com separação econômico vs. caixa. Ciclo 5 expôs `scheduled-crop-cash` e `integrated-crop-plan` no CLI e adicionou o modo parcelado por mês (`%` explícito) em `safra.html` com paridade JS/Python e testes CDP. Próximo: ampliar cobertura de custos/comparação de preços compatíveis e confirmar CI do novo HEAD. |
| R08 | P1 | Ciclo 4 confirmado 14/14 no CI (`7233821`); Ciclo 5 pendente de CI | Ciclo 4 padronizou `-R$` em `comparar.html`/`continuidade.html`, omitiu cards `"—"` em `safra.html`/`pecuaria.html`/`decisoes.html`, ajustou ressalva de 1 observação em `mercado.html`, impôs `LF` em `docs/market-data/*.json` via `.gitattributes` e adicionou `test_data_and_site_integrity.py` (14/14 checks verdes). Próximo: confirmar CI do Ciclo 5 e avançar em curvas futuras, escalas, desempenho e acessibilidade. |
| R09 | P2 | Pendente | Revisão metodológica independente por domínio, piloto voluntário com dados sintéticos e melhoria de navegação/usabilidade. |
| R10 | P2 | Pendente | Reduzir duplicação dos modelos Python/JS com testes de paridade e preservação offline; só ampliar módulos especializados após validação do núcleo. |
| R11 | P2 | Bloqueado por decisão do mantenedor | Publicar versão somente com autorização explícita, CI, build, metadados e revisão de distribuição. Não confundir 0.18 em desenvolvimento com release. |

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
