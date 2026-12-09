# Roadmap operacional — AgroFinBR

Revisão: 2026-12-09. A estratégia, critérios de qualidade e evolução histórica existentes permanecem em [docs/roadmap.md](docs/roadmap.md); este arquivo é a fila operacional única de prioridades. Estados: pendente, em revisão, implementado (branch), concluído (integrado e verificado), bloqueado (dependência externa). Prioridade P0 = integridade/continuidade; P1 = núcleo e dados; P2 = evolução.

| ID | Prioridade | Estado | Próxima entrega e aceite |
| --- | --- | --- | --- |
| R01 | P0 | Checks do PR aprovados; integração pendente | Integrar auditoria [PR #11](https://github.com/ViniciusNCorazza/agrofinbr/pull/11) após checks do HEAD e revisão; verificar main, não apenas a branch. Resolver relação com PR #5 sem duplicar correções. |
| R02 | P0 | Implementado e validado no HEAD 830d917 (branch) | Manter os sete documentos de continuidade e validação de presença/links no CI existente; revisar o novo HEAD antes de considerar integrado. |
| R03 | P1 | Em andamento (PR #12) | Baseline verificada 985 aceitas, 723 em revisão, 12 índices. Diagnóstico: 736 ocorrências de reconciliação, 253 abas com múltiplas falhas de camada. Revalidar leitor de produtividade explícita separada, 12 fontes, sidecar nativo R$/t e verificador independente; comparar disposições/hashes. Investigar erros restantes; não misturar contratos nem publicar dados locais. |
| R04 | P1 | Pendente | Ampliar custos às demais culturas e pecuária, inclusive arquivos de sociobiodiversidade pertinentes. Inventariar edições e deduplicar semanticamente com evidência; leitores específicos para unidades pecuárias. |
| R05 | P1 | Pendente | Validar diesel ANP: 12 arquivos, 77.467 observações individualmente verificadas conforme README. Validar conjunto, sobreposições, frequências e unidades, termos de reutilização e municípios; publicar só se autorizado. |
| R06 | P1 | Pendente / dependências externas | Investigar as 29 categorias sem preços, todas as séries de cada produto e históricos integrais; priorizar fontes oficiais/licenciadas. Solicitações Conab/DERAL/B3 estão em minuta; não presumir envio ou permissão. |
| R07 | P1 | Parcialmente implementado | Custos: filtros, gráfico e transferência local já existem. Ampliar cobertura, comparar apenas preços compatíveis e integrar planejamento e crédito com hipóteses explícitas, sem confundir custo econômico com fluxo de caixa. |
| R08 | P1 | Pendente | Auditar paridade de resultados, exportações e gráficos; testes de regressão, extremos e integração real; teclado, zoom 200%, leitores de tela, Firefox/WebKit, dispositivos físicos e desempenho medido. |
| R09 | P2 | Pendente | Revisão metodológica independente por domínio, piloto voluntário com dados sintéticos e melhoria de navegação/usabilidade. |
| R10 | P2 | Pendente | Reduzir duplicação dos modelos Python/JS com testes de paridade e preservação offline; só ampliar módulos especializados após validação do núcleo. |
| R11 | P2 | Bloqueado por decisão do mantenedor | Publicar versão somente com autorização explícita, CI, build, metadados e revisão de distribuição. Não confundir 0.18 em desenvolvimento com release. |

## Dependências e acompanhamento

- R03/R04: [auditoria de custos](docs/conab-costs-audit.md). R05/R06: [fontes](DATA_SOURCES.md), [cobertura](docs/market-data-017.md) e [minutas](docs/market-source-requests.md).
- R08/R09: [TESTS.md](TESTS.md), [estabilização](docs/stabilization.md), [revisão independente](docs/review-protocol.md), [piloto](docs/pilot.md).
- A cada etapa, atualize o estado, a evidência de aceite e as dependências do item; reordene com justificativa. Itens concluídos ficam registrados no [CHANGELOG.md](CHANGELOG.md). Não use números antigos como contagem atual.
