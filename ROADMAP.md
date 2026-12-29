# Roadmap operacional — AgroFinBR

Revisão de 2026-12-29 UTC. A estratégia, critérios de qualidade e evolução histórica existentes permanecem em [docs/roadmap.md](docs/roadmap.md). Este arquivo é a fila operacional única de prioridades. Estados possíveis incluem pendente, em revisão, implementado (branch), concluído (integrado e verificado) e bloqueado (dependência externa). P0 indica integridade e continuidade, P1 núcleo e dados e P2 evolução.

| ID | Prioridade | Estado | Próxima entrega e aceite |
| --- | --- | --- | --- |
| R01 | P0 | Consolidado na branch de integração | Conferir CI conjunto e ausência de divergência da main antes de qualquer merge autorizado. Ordem e equivalência do #5 em [HANDOFF](HANDOFF.md). |
| R02 | P0 | Concluído na main (`ba43f14`) | Sete documentos presentes e integrados na `main`, validados por `test_continuity_docs.py` e linkados no `README.md`. Manter sincronização contínua nos próximos ciclos. |
| R03 | P1 | Matriz de 13 fontes reprocessada | 1.095 abas aceitas localmente, 639 em revisão e 13 índices. 15 abas de trigo reconciliadas em R$/t no PR #18. Em Londrina, a [divergência foi reconstruída](docs/conab-costs-audit.md#londrina-2004). Falta a ficha original para confirmar a regra de C40 e a identificação territorial dos outros 14 painéis. [Método](docs/conab-costs-audit.md#colunas-de-hectare-tonelada-e-saca). Próximo aceite: obter a memória de cálculo com denominador por rubrica para as quatro abas de café identificadas na [auditoria](docs/conab-costs-audit.md#conferência-das-13-planilhas-em-2026-12-11). |
| R04 | P1 | Diagnóstico de leite integrado pelo PR #14. Mamona revalidada em 11/12 | Conferir duplicação de Cunha e Itapetininga em 2024 e divergências no PR. Há 187 conciliações numéricas, com alertas separados de identidade. Revisar as 24 pendentes, incluindo 15 cabeçalhos sem confirmação independente da unidade, obter a memória de cálculo de Patos de Minas 2025 e comprovar o manejo por período antes de aceitar referências e a unidade agrícola nativa de 50 kg. [Auditoria](docs/conab-costs-audit.md#leite-estadual). |
| R05 | P1 | Validação local combinada aprovada (dcd4c8e); licença ANP `CC BY-ND 3.0` documentada | 12 arquivos, 77.532 observações na [recoleta](docs/auditoria-2026-12-12.md), 132 séries, 66 partições, 33 geografias; parser do navegador e hashes aprovados. Licença padrão Gov.br/ANP `CC BY-ND 3.0` restringe redistribuição de derivados sem autorização específica; manter processamento local até confirmação documental e cobertura municipal. |
| R06 | P1 | [13 atividades com preços no guia](docs/market.md#semanas-até-21-de-dezembro-de-2026) e [Prohort local](docs/market.md#atacado-nas-ceasas) no #24 | Continuam 29 lacunas incorporadas. [Leitura local do DERAL](docs/deral-pr.md) atende 26 delas. Para as demais, diesel tem via local R05, açúcar refinado requer fonte própria e Outro é reservado. Para nova edição Prohort, comparar revisões por dia e praça antes de aceitar outro hash. Minutas Conab/DERAL/B3 sem envio presumido. |
| R07 | P1 | #15 na main e #19, #21, #22 integrados na branch | Preservar a distinção entre caixa de projeto, caixa próprio e recuperação sustentada. |
| R08 | P1 | Integrado na main (`f14d750`); verificação manual de acessibilidade pendente | Padronização visual de 2 casas decimais em todas as 18 páginas `docs/*.html` e `reporting.py`, relatórios imprimíveis, **Fases 1–3 do redesign visual Agro Institucional Limpo nas 18/18 páginas** (`a54c5c8`), **Ciclos 27–30** (`.field-group` e CSS responsivo defensivo em todas as 12 calculadoras interativas, `65b5d61`) e **guardião automatizado de acessibilidade HTML** (`test_all_18_pages_accessibility_structure`, `f14d750`) integrados na `main`. Próximo: verificação manual com leitores de tela e dispositivos físicos. |
| R09 | P2 | Oráculos internos integrados na main (`f14d750`); revisão externa pendente | Suíte [test_review_protocol_oracles.py](tests/test_review_protocol_oracles.py) validando os 6 casos de referência de `docs/review-protocol.md` (crédito, seguro, proteção, alimentação, indicador e simplex) integrada na `main`. Revisão metodológica independente externa e piloto voluntário permanecem pendentes. |
| R10 | P2 | Confirmado no CI (`55359cd`) | `scripts/check_core_parity.py` (263 campos em `index.html`, `pecuaria.html` e `investimentos.html`) e `scripts/check_economics_parity.py` (orçamento econômico + 16 checagens de referências locais Conab) somados às demais 13 suites cobrem os campos e cenários exercitados em `browser-demo.yml`, sem comprovar cobertura integral da camada Python/JS. |
| R11 | P2 | Bloqueado por decisão do mantenedor | Publicar versão somente com autorização explícita, CI, build, metadados e revisão de distribuição. Não confundir 0.18 em desenvolvimento com release. |
| R12 | P1 | Integrado na main (`a54c5c8`) | Correções numéricas `N01`–`N09` (incluindo `copy_abs()` em `hedge`, `wholefarm`, `study`, `regional` e `reporting._money` sob baixa precisão `Decimal`), integração safra-caixa e financiamento datado SAC/PRICE integrados na `main` e validados em [test_numeric_boundaries.py](tests/test_numeric_boundaries.py). |
| R13 | P1 | Entregue no candidato #24 | [Atividade datada](docs/project.md) com origem declarada, BRL e bloqueio por mês. CSV preservado. Confirmar em campo com R16. |
| R14 | P1 | [69 lavouras e metas da PAM](docs/project.md) no #24 | [Conversão por peso líquido](docs/project.md#converter-preço-por-caixa-ou-saca) implementada. Validar a leitura da diferença de receita com R16. Testar a interpretação de um único ano em 14 lavouras. |
| R15 | P2 | [Calendário por lote](docs/project.md#calendário-de-vendas-e-ajustes) implementado no #24 | API anterior preservada. Conferir com R16 a distinção entre recebimento, liquidação simulada e vencimento oficial. Margens e risco intramensal seguem fora do modelo. |
| R16 | P1 | Resumo do plano e detalhes por assunto no #24 | [Repetir tarefas](docs/usability.md) em celular físico, teclado e leitor de tela. Verificar se os nove perfis encontram as margens, a reserva e o CSV. Registrar dificuldades e revalidação com consentimento e sem dados privados. |
| R17 | P1 | [71 atividades e vendas em sequência](docs/project.md#conciliar-vendas-físicas-futuros-e-transferências) no #24 | [Consulta CCM/BGI](docs/project.md#consultar-a-calculadora-sem-perder-o-lote) preserva o rascunho. Impressão e leitura do extrato em telas estreitas revistas no #24. Preservar preços e origem ao levar novos lotes. Verificar com usuários a leitura dos repasses, o mês de recebimento e o saldo sem futuros. |
| R18 | P1 | [Plano guiado em revisão no #24](docs/project.md) | Estoque livre e comprometido, entregas e recebimentos parciais por atividade, realizado acumulado, garantia e devolução. Validar o roteiro da demonstração. |
| R20 | P0 | [Correção na branch](docs/auditoria-2026-12-12.md) | Preservar empate decimal em faixas fixas e comparar limites de precisão em faixas aleatórias. |
| R21 | P1 | [PAM](docs/regional.md#valor-da-produção-no-painel) e [PPM](docs/regional.md#valor-da-produção-animal-e-da-aquicultura) com valores anuais no #24 | [IPCA anual](docs/regional.md#comparar-anos-em-reais-de-2025) implementado. [Ficha anual das 69 lavouras](docs/regional.md#conferir-a-referência-do-plano) e [leite por vaca](docs/regional.md#histórico-do-leite-por-vaca-ordenhada) integrados ao plano. Testar com R16. [31 permanentes ampliadas](docs/regional.md#lavouras-permanentes-antes-de-2002) no #24. [Melancia e melão](docs/regional.md#melancia-e-melão-desde-2001) integrados. [Pares da PAM 1613](docs/regional.md#pares-históricos-de-lavouras-permanentes) harmonizados na API e na importação. [22.819 pares disponíveis pelo histórico](docs/regional.md#comparar-dois-anos-sem-internet). [Relatório público](docs/regional.md#salvar-o-relatório-regional) e paridade Python concluídos. [Escolha do ano no quadro](docs/project.md#levar-um-dos-dois-anos-ao-plano) integrada. [Leite e vacas ordenhadas](docs/regional.md#comparar-o-leite-por-vaca-em-dois-anos) disponíveis nos 700 pares. Testar a distinção entre volume e produtividade com R16. Respeitar os limites territoriais. |
| R19 | P1 | [Cancelamentos por mês](docs/project.md#cancelamento-de-volume-por-acordo) em revisão no #24 | Contratação e revenda datadas implementadas no V10. Validar com R16. Reabrir multas, devoluções e renegociações apenas com casos de uso e documentos de referência. |
| R22 | P1 | [Custos de 11 lavouras por UF e ano](docs/project.md#como-conferir-os-gastos) e [Incaper local](docs/market.md#boletins-do-espírito-santo) no #24 | R16 com usuários, incluindo [alimentação e reserva](docs/usability.md). Confirmar os [dois pares de abas de soja](docs/conab-costs-audit.md#identificação-das-abas-de-soja) e a equivalência de sistema e período da Conab, documentar revisões dos boletins e obter termos de redistribuição antes de qualquer inclusão pública. Preservar referências e planos anteriores. |
| R23 | P1 | [Margens](docs/project.md#margem-por-atividade) e [limites de compra](docs/project.md#quanto-cabe-pagar-por-mês) no #24 | Validar com R16 se participantes distinguem redução de margem, primeira falta, reforço adicional e acumulado, inclusive nos CSVs. |
| R24 | P0 | [ZIP verificável](docs/usability.md#conferir-o-pacote-de-avaliação), sete planos, dois atalhos regionais e crédito nacional no #24 | Testar com R16 se a pessoa distingue o exemplo editado do plano próprio. Revisar os checks da ponta e a integração antes de eventual autorização. |

A atividade datada preserva os meses que se perdem no CSV relativo.
O atraso já pode ser testado com dívida datada e orçamento da propriedade.
Para R06, repetir a conferência integral de IPCA na próxima coleta.
[Crédito rural](docs/credit.md#comparar-os-últimos-doze-meses) com 177
janelas móveis no Painel. [API e CLI com leitura local](docs/credit.md#recalcular-um-período-sem-internet) no #24. Novembro e quatro revisões incorporados. [Relatório portátil](docs/credit.md#salvar-o-relatório-direto-no-painel) no #24. Com R16, distinguir queda mensal e acumulada. A ampliação PAM não preenche lacunas de cotações.

## Candidata à avaliação · 2026-12-14

- **Bloqueiam disponibilização segura** · checks falhos, perda de cópias,
  divergências monetárias ou distribuição indevida. Verificar a árvore
  final do PR, resolver falhas reproduzíveis e obter autorização para
  integração e publicação. A avaliação local não exige lançamento.
- **Importantes na evolução** · R16 com pessoas, teclado e leitor de tela
  em dispositivos reais. Validar a redução da rolagem e ampliar os
  testes de revisão histórica conforme chegarem edições reais.
- **Opcionais** · cruzar diesel, fertilizantes e juros separadamente por
  sistema após conciliar quantidades, unidade, região, período e moeda.
  Investigar rotação e safras sucessivas com datas de ocupação da área.
- **Externas** · direitos comerciais e de redistribuição, 29 lacunas de
  preço, memória de Londrina e identidade de abas de leite. Aguardar
  evidência por fonte. Manter custos locais fora do ZIP. Nenhuma dessas
  ampliações é pré-requisito para avaliar os exemplos.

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
