# Roadmap operacional — AgroFinBR

**R06 · 2026-12-11** — IPCA até novembro em revisão na branch `fix/ipca-november-2026`. Na próxima coleta, verificar revisões da série completa, unidade e nível territorial, recalcular preços reais e confrontar o resultado no painel online e local. O abate segue até 2026-Q2.
**R06 e R10 · 2026-12-11** — Crédito rural PF de julho a junho em revisão na branch `feature/rural-credit-crop-year`. O teste com as fontes oficiais confronta o semestre comum ao ano civil e ao recorte de safra. Próxima oportunidade, comparar janelas parciais com o mesmo número de meses publicados nas duas séries, sempre com saldo do último mês comum e sem alterar a exigência de 12 meses nos relatórios anuais.

Revisão: 2026-12-11. A estratégia, critérios de qualidade e evolução histórica existentes permanecem em [docs/roadmap.md](docs/roadmap.md); este arquivo é a fila operacional única de prioridades. Estados: pendente, em revisão, implementado (branch), concluído (integrado e verificado), bloqueado (dependência externa). Prioridade P0 = integridade/continuidade; P1 = núcleo e dados; P2 = evolução.

| ID | Prioridade | Estado | Próxima entrega e aceite |
| --- | --- | --- | --- |
| R01 | P0 | PRs #16 e #17 em revisão | [PR #5](https://github.com/ViniciusNCorazza/agrofinbr/pull/5), `f22305d`, destino main. Filtro e CSV no PR #16. O PR #17 depende do #16. Conferir a transferência de referências após a integração autorizada. |
| R01 | P0 | PR #15 integrado em main. Revisão do Mercado em branch | `review/market-level-csv` adapta filtro comercial e CSV nominal do [PR #5](https://github.com/ViniciusNCorazza/agrofinbr/pull/5) à main `1795b80`. Revisar checks e decidir a integração da nova branch antes de decidir o destino do draft original. |
| R01 | P0 | PRs #16 e #17 em revisão | [PR #5](https://github.com/ViniciusNCorazza/agrofinbr/pull/5), `f22305d`, destino main. Filtro e CSV nominal no [PR #16](https://github.com/ViniciusNCorazza/agrofinbr/pull/16). Revisar em seguida a transferência de referências no [PR #17](https://github.com/ViniciusNCorazza/agrofinbr/pull/17). |
| R02 | P0 | Concluído na main (`ba43f14`) | Sete documentos presentes e integrados na `main`, validados por `test_continuity_docs.py` e linkados no `README.md`. Manter sincronização contínua nos próximos ciclos. |
| R03 | P1 | Matriz de 13 fontes reprocessada | 1.095 abas aceitas localmente, 639 em revisão e 13 índices. 15 abas de trigo reconciliadas em R$/t no PR #18. Em Londrina, a [divergência foi reconstruída](docs/conab-costs-audit.md#londrina-2004). Falta a ficha original para confirmar a regra de C40 e a identificação territorial dos outros 14 painéis. [Método](docs/conab-costs-audit.md#colunas-de-hectare-tonelada-e-saca). Próximo aceite: obter a memória de cálculo com denominador por rubrica para as quatro abas de café identificadas na [auditoria](docs/conab-costs-audit.md#conferência-das-13-planilhas-em-2026-12-11). |
| R04 | P1 | Diagnóstico de leite integrado pelo PR #14. Mamona revalidada em 11/12 | Reconciliação numérica documentada em 187 abas leiteiras. Revisar as 24 pendentes, incluindo 15 cabeçalhos sem confirmação independente da unidade, obter a memória de cálculo de Patos de Minas 2025 e comprovar o manejo por período antes de aceitar referências e a unidade agrícola nativa de 50 kg. [Auditoria](docs/conab-costs-audit.md#leite-estadual). |
| R05 | P1 | Validação local combinada aprovada (dcd4c8e); licença ANP `CC BY-ND 3.0` documentada | 12 arquivos, 77.467 observações, 132 séries, 66 partições, 33 geografias; parser do navegador e hashes aprovados. Licença padrão Gov.br/ANP `CC BY-ND 3.0` restringe redistribuição de derivados sem autorização específica; manter processamento local até confirmação documental e cobertura municipal. |
| R06 | P1 | Em revisão / dependências externas | Investigar as 29 categorias sem preços, todas as séries de cada produto e históricos integrais; priorizar fontes oficiais/licenciadas. Candidatas CEPEA `CC BY-NC 4.0` identificadas (Laranja Indústria e Açúcar Cristal); solicitações Conab/DERAL/B3 em minuta sem presumir envio. |
| R07 | P1 | PR #15 integrado em `1795b80` | CLI de seguro, alimentação e proteção de preço preservada a partir de `da019b1`. Cobertura explícita e arredondamento monetário integrados. Conferir a recuperação e o déficit por perspectiva do fluxo. |
| R07 | P1 | Ciclos 33 e revisão integrados em main | CLI de seguro, alimentação e proteção de preço, cobertura explícita e arredondamento monetário integrados pelo PR #15 (`1795b80`). Em revisão sobre o PR #16: transferência das duas séries de arroz em BRL e confirmação da unidade de destino. Depois, ampliar cruzamentos pecuários conforme R04. |
| R08 | P1 | Integrado na main (`f14d750`); verificação manual de acessibilidade pendente | Padronização visual de 2 casas decimais em todas as 18 páginas `docs/*.html` e `reporting.py`, relatórios imprimíveis, **Fases 1–3 do redesign visual Agro Institucional Limpo nas 18/18 páginas** (`a54c5c8`), **Ciclos 27–30** (`.field-group` e CSS responsivo defensivo em todas as 12 calculadoras interativas, `65b5d61`) e **guardião automatizado de acessibilidade HTML** (`test_all_18_pages_accessibility_structure`, `f14d750`) integrados na `main`. Próximo: verificação manual com leitores de tela e dispositivos físicos. |
| R09 | P2 | Oráculos internos integrados na main (`f14d750`); revisão externa pendente | Suíte [test_review_protocol_oracles.py](tests/test_review_protocol_oracles.py) validando os 6 casos de referência de `docs/review-protocol.md` (crédito, seguro, proteção, alimentação, indicador e simplex) integrada na `main`. Revisão metodológica independente externa e piloto voluntário permanecem pendentes. |
| R10 | P2 | Confirmado no CI (`55359cd`) | `scripts/check_core_parity.py` (263 campos em `index.html`, `pecuaria.html` e `investimentos.html`) e `scripts/check_economics_parity.py` (orçamento econômico + 16 checagens de referências locais Conab) somados às demais 13 suites cobrem os campos e cenários exercitados em `browser-demo.yml`, sem comprovar cobertura integral da camada Python/JS. |
| R11 | P2 | Bloqueado por decisão do mantenedor | Publicar versão somente com autorização explícita, CI, build, metadados e revisão de distribuição. Não confundir 0.18 em desenvolvimento com release. |
| R12 | P1 | Integrado na main (`a54c5c8`) | Correções numéricas `N01`–`N09` (incluindo `copy_abs()` em `hedge`, `wholefarm`, `study`, `regional` e `reporting._money` sob baixa precisão `Decimal`), integração safra-caixa e financiamento datado SAC/PRICE integrados na `main` e validados em [test_numeric_boundaries.py](tests/test_numeric_boundaries.py). |

## Recuperação do investimento e liquidez

Em 2026-12-11, a branch `fix/investment-recovery` implementou a recuperação mantida e o maior déficit em R07/R10. Testes reconciliam caixa em 12 meses e um projeto financiado em SAC com 24 meses. Em R07, a branch `feature/financed-investment-comparison` acrescenta a comparação de perspectivas na interface com mês de liberação e bloqueio de horizonte incompleto. Em R07/R10, a branch `feature/seasonal-cash-comparison` reconcilia a carência e os meses sem prestação com o orçamento da safra e o cronograma datado. Próximo aceite, simular atraso de recebimentos preservando a dívida e evidenciar o que fica fora do horizonte. [Arquitetura](ARCHITECTURE.md)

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
