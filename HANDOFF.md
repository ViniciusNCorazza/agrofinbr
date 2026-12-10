# Handoff — retomar o desenvolvimento

Última revisão: 2026-12-10. Repositório: https://github.com/ViniciusNCorazza/agrofinbr. Main observada: 8505bcea3cc8958e2980cb8cac5631d3289564b7 (CI e deploy do GitHub Pages confirmados verdes no Actions: `Unit tests`, `Package`, `Privacy`, `Pages build and deployment`, sobre `ba43f14` verde). Branch ativa de trabalho: `feature/conab-cost-reconciliation-r03` (criada a partir da `main` `8505bce`; último commit com CI confirmado: `9f9f1f5` **4/4 suites verdes** — Unit, Browser, Privacy e Normalize Conab). PRs paralelos abertos no remoto (preservar sem conflito): [#14](https://github.com/ViniciusNCorazza/agrofinbr/pull/14) (`audit/2026-12-10-numeric-boundaries`, `bc0a63b` — inclui leitor diagnóstico de leite e mamona 60kg) e [#5](https://github.com/ViniciusNCorazza/agrofinbr/pull/5) (`feature/farm-workspace-018`, `f22305d`). Confira HEAD real, PRs, bases e CI; preserve trabalho paralelo e não faça merge automático sem autorização.

## 2026-12-10 — energia em Unaí e cabeçalhos ambíguos

Branch do PR #14, base desta rodada `fd3d707`. Executar `python scripts/inspect_conab_dairy.py ARQUIVO.xls --output novo.json` com xlrd. O relatório local distingue a conciliação com unidades declaradas do teste sob hipótese de B anual. Ver a [auditoria de Unaí e das unidades](docs/conab-costs-audit.md#energia-em-unaí-e-unidades-ambíguas). Próximo passo: procurar demonstrativo com unidade e período expressos para as 15 abas, começando por Passo Fundo. Para Morada Nova faltam também litros anuais ou rateio independente. Permanecem separadas as seis abas com unidades declaradas sem rubrica positiva de referência e a investigação de Patos de Minas. Conferir o CI do SHA corrente.

## 2026-12-10 — Patos de Minas e abas estaduais

Branch do PR #14, base desta rodada `d9cb065`, destino main. Reproduzir com `python scripts/inspect_conab_dairy.py ARQUIVO.xls --output novo.json`. Patos 2025 conserva o status de revisão. O material de ordenha e as demais 24 rubricas positivas têm uma única razão observada. Para distinguir volume e rateio, procurar o demonstrativo primário de março de 2025 com litros anuais ou percentual de atribuição ao leite identificável independentemente. O arquivo consolidado do Portal de Informações não tem leite. Ver a [auditoria de Patos de Minas](docs/conab-costs-audit.md#patos-de-minas-em-2025). Próximo grupo: investigar o tratamento de energia nas seis abas sinalizadas em Unaí e a base das 15 abas de unidade ambígua. Confirmar o CI do HEAD e preservar o PR #5.

## 2026-12-10 — Orizona e reconciliação estadual

PR #14 em draft para main, branch `audit/2026-12-10-numeric-boundaries`, base desta rodada `e3d0e36`. As 12 edições estão no [inventário e método](docs/conab-costs-audit.md#reconciliacao-do-leite). Rodar `python scripts/inspect_conab_dairy.py ARQUIVO.xls --output novo.json` com xlrd. O relatório conserva as coordenadas e distingue empreendimento e conciliação numérica. Para prosseguir, localizar a memória primária do painel de Patos de Minas de março de 2025 e confrontar o volume anual com o diário. Examinar o tratamento do transporte nas abas sinalizadas e o manejo por município antes da integração financeira. O PR #5 continua separado.

## Rodada de 2026-12-10 — leitor diagnóstico de leite

Branch `audit/2026-12-10-numeric-boundaries` do PR #14 (draft), base de trabalho `0d65183`, destino main `8505bce`. Oito execuções verdes na base. PR #5 (draft, `f22305d`, destino main) divergiu. A simulação com `git merge-tree --write-tree 0d65183 f22305d` apontou nove arquivos em conflito. A validação simétrica B3 tem teste em tests/test_market_history.py. Revisar isoladamente filtro de nível comercial e exportação nominal, conforme R01. A integração do #14 depende da decisão do mantenedor.

Para retomar o leite, execute `python scripts/inspect_conab_dairy.py ARQUIVO.xls --output revisao.json` com xlrd e uma planilha estadual oficial. Começar pela aba Orizona-GO-2014 e pelo índice de Goiás. Verificar documentalmente o rateio dos custos da atividade para o leite, os dias de produção e o vínculo entre município, sistema e período antes de habilitar qualquer importação. Cobertura, hashes e limitações na [auditoria](docs/conab-costs-audit.md#leite-estadual). Evidências desta rodada em [TESTS.md](TESTS.md).


## Ponto mais recente — ampliação Conab (10/12)

O primeiro CI de `5f546e3` ([unitários](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48535073580), Python 3.12: 371 testes, uma falha; [normalização](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48535062655) interrompida no teste sintético anterior à leitura real) detectou expectativa antiga `other_cost_unit` para `CUSTO / 50 kg`. A classificação diagnóstica intencional agora é `sc50kg`; ajustada a expectativa e acrescentada variante `R$/50 KG`, mantendo assertions de status review, motivo unverified_cost_columns, coordenada e ausência de costs. Nenhum critério de aceitação mudou. CI do commit corretivo pendente.

HEAD anterior `247c5d89f8e2b7610499b71e035bd0c70ce6ccef` (PR #14): [unitários](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48533984389) (368 testes no log Python 3.13), [navegador](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48533984239), [pacote](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48533984183) e [privacidade](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48533984305) success; três workflows push também success. Evidência exclusiva desse SHA. Main em `8505bce`, PR #14 draft; mesma branch `audit/2026-12-10-numeric-boundaries`. Mamona: arquivo oficial auditado com 27 abas, 12 ocorrências de cabeçalho de 60 kg, 14 de 50 kg. Suporte 60 kg no normalizador, leitor Python, três páginas e matriz de 13 fontes; 50 kg e ambiguidades em review. CSP atualizado com hash prévio verificado. Não há novos dados publicados. Checkout integral local não realizado; CI novo pendente. Próxima ação: conferir workflows de normalização dos 13 arquivos, comparar hashes, disposições e contagens de mamona com a inspeção anterior, checar paridade e regressão do site completo. Não fazer merge/publicação automática. Depois tratar unidade nativa 50 kg e pecuária com contrato específico, e as 622 revisões anteriores. Veja [auditoria](docs/conab-costs-audit.md). AGENTS.md sem mudança de regras.

## Continuidade da integração financiamento-projeto (10/12)

HEAD anterior `2aa4c61b7895e766068840f245e6d62eda884ef1` (PR #14): [unitários](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48532819763) (363 testes no log Python 3.13, quatro versões aprovadas), [navegador](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48532819884) (107 campos de safra, 18 páginas, 90 cenários de viewport, 417 séries e gerador offline sintético), [pacote](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48532819814) e [privacidade](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48532819758) success; três workflows push também success. Evidência exclusiva desse SHA. Main em `8505bce`, PR #14 em draft, mesma branch `audit/2026-12-10-numeric-boundaries`. Novo exportador datado SAC/Price, CLI `dated-financing`, seleção explícita na página Investimentos e regressões de exportação/importação no projeto. Corrigida perda de precisão no antigo serializador sazonal; reprodução isolada com Decimal prec=6 (1000000000.12 acumulado como 1.00000E+9). Checkout via git ls-remote falhou por DNS. Testes da nova etapa ainda não executados localmente, CI pendente; consultar HEAD e Actions antes de integrar. Não fazer merge/publicação automática. Próximos R03/R04 (Conab), R05/R06 (mercado/licenças), R08/R09 (usabilidade). DATA_SOURCES.md e AGENTS.md revisados sem mudança de fonte/regra.

## Integração safra-caixa (10/12)

PR #14, HEAD anterior `cefef69e6ef760be89d0d8941f9a45826f2ce216`: [unitários](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48531655489) (360 testes no log Python 3.13; quatro versões aprovadas), [navegador](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48531655349) (18 páginas, 90 viewports, 417 séries, 83 campos de paridade de safra), [pacote](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48531655390) e [privacidade](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48531655424) success. Também passaram os três workflows push. Evidência exclusiva desse SHA, não do novo commit. Main permanece em `8505bce`, PR #14 aberto e draft; alterações desta rodada na mesma branch `audit/2026-12-10-numeric-boundaries`. Corrigidos perda de centavos sob precisão baixa, precisão de participações acima de seis casas e soma arredondada na interface. Testes adicionados de conservação, oráculo racional, paridade e fluxo real Chromium; CSP do script atualizado após conferência do hash anterior. Novo CI pendente. DNS de github.com indisponível para checkout local (git ls-remote falhou), cálculos isolados reproduzidos em Python/Node. Próxima ação: conferir HEAD e CI do PR #14, incluindo navegador, sem merge/publicação automática; depois avançar em R03–R09. DATA_SOURCES.md revisado sem mudanças de fontes/dados/licenças; AGENTS.md sem mudança de regra.

## Auditoria anterior de 10/12

Base real `8505bcea3cc8958e2980cb8cac5631d3289564b7`; branch `audit/2026-12-10-numeric-boundaries`. CI e Pages da base confirmados, navegador/fontes do commit `ba43f14` confirmados; os quatro arquivos Markdown são a única diferença entre os dois SHAs. Revisão independente parcial, sem checkout local por DNS indisponível. Correções N01–N04 e seis testes de regressão no mesmo commit; consulte [auditoria](docs/auditoria-tecnica-2026-12-10.md) e [TESTS.md](TESTS.md). Próxima ação: conferir HEAD/PR e CI (inclusive navegador) do novo commit; se falhar, reproduzir e corrigir antes de integrar. Não fazer merge ou publicação sem autorização. Depois, R03–R09 e R12.

## Retomada em qualquer conversa/agente

1. Leia [AGENTS.md](AGENTS.md) e os demais documentos de continuidade ([estado](PROJECT_STATE.md), [roadmap](ROADMAP.md), [histórico](CHANGELOG.md), [testes](TESTS.md), [fontes](DATA_SOURCES.md)).
2. Em checkout do repositório, execute os comandos abaixo. Se só houver acesso GitHub, consulte a branch, commits, PRs, conteúdo e Actions por esse acesso; declare que testes locais não foram realizados.
3. Compare o resultado com o registro acima, confira [PR #11](https://github.com/ViniciusNCorazza/agrofinbr/pull/11) e [PR #5](https://github.com/ViniciusNCorazza/agrofinbr/pull/5), preserve trabalho existente. Não faça merge automático; primeiro confira checks e autorização.
4. Selecione o próximo item do roadmap, leia os arquivos de domínio, reproduza o problema e execute os testes antes/depois das mudanças. Registre resultados reais e atualize este handoff ao concluir.

```bash
git status --short --branch
git branch --show-current
git rev-parse HEAD
git log -5 --oneline
git fetch origin
git branch -avv
python -m pip install -e .
python -m unittest discover -s tests -v
python -m unittest discover -s tests -p 'test_continuity_docs.py' -v
```

Para a branch da auditoria, com Node disponível, rode também `python scripts/check_site_structure.py` e os comandos aplicáveis de [TESTS.md](TESTS.md). Não altere a árvore local com checkout/reset se houver mudanças não preservadas.

## Ponto exato de retomada

1. **Ciclo 22 (`feature/conab-cost-reconciliation-r03`) — relatórios HTML e CLI `--html`/`--title` para `economics`, `partial-budget`, `land-payments` e `optimize-plan` (`R07`/`R08`):** adicionados [economics_report_html](src/agrofinbr/reporting.py), [partial_budget_report_html](src/agrofinbr/reporting.py), [leasing_report_html](src/agrofinbr/reporting.py) e [planning_report_html](src/agrofinbr/reporting.py) (exportados em [__init__.py](src/agrofinbr/__init__.py)), suporte exato a `Fraction` via `_as_decimal` em [reporting.py](src/agrofinbr/reporting.py), flags `--html`/`--title` em [cli.py](src/agrofinbr/cli.py), cobertura em [test_economics.py](tests/test_economics.py), [test_leasing.py](tests/test_leasing.py) e [test_planning.py](tests/test_planning.py) (**364/364** testes Python e **9/9** confiabilidade aprovados localmente) e documentação em [integration.md](docs/integration.md), mantendo todas as 18 páginas `docs/*.html` inalteradas.
2. **R03 — instrumentação diagnóstica confirmada no CI (`9f9f1f5`, 4/4 checks verdes):** os classificadores não sensíveis em [normalize_conab_costs.py](scripts/normalize_conab_costs.py) (`classify_reconciliation_mismatch`, `classify_productivity_pattern`, `classify_header_rejection`, `NATIVE_TONNE_DIAGNOSTICS`) passaram no workflow `normalize-conab-costs.yml` (`48530184373`) sem alterar tolerâncias, disposições ou o schema `agrofinbr-conab-native-tonne-v1`. **Próximo passo imediato:** confirmar o CI do novo HEAD desta branch no [GitHub Actions](https://github.com/ViniciusNCorazza/agrofinbr/actions), coordenar eventuais interseções com o [PR #14](https://github.com/ViniciusNCorazza/agrofinbr/pull/14) (`bc0a63b`) antes de integrar, e consultar os logs detalhados da execução `48530184373` (via interface/download de logs autenticados, já que o endpoint de logs brutos do Actions exige token) para atacar as causas raiz de R03.
3. **PR #5 auditado:** auditoria do [PR #5](https://github.com/ViniciusNCorazza/agrofinbr/pull/5) (`37935d6` + `f22305d`): validações B3, serialização de importação, preservação de data real e invalidação de cotação ao navegar já estão em `main` (`8505bce`); somente filtro de nível comercial e botão de exportação CSV nominal em `mercado.html` permanecem fora e devem ser avaliados quanto a direitos de redistribuição e gerador offline antes de eventual reaproveitamento. Confira presença/links dos sete documentos com `python -m unittest discover -s tests -p 'test_continuity_docs.py' -v`.


## Critério de encerramento de uma etapa

Registre data, base/branch/PR, objetivo, arquivos alterados, decisão e motivo, testes e evidência, limitações, bloqueios, prioridade e próxima ação concreta. Faça referência a detalhes em documentos especializados. Não registre informações pessoais ou credenciais. Se não puder executar uma ação, indique o motivo; não simule resultado. Use o HEAD real para recuperar o hash deste commit. Consulte [AGENTS.md](AGENTS.md) para as regras permanentes.
