# Handoff — retomar o desenvolvimento
## Retomada de 2026-12-11 — trigo em R$/t

A base de `review/conab-trigo-tonelada` é a main `1795b80`, com o [PR #15 integrado](https://github.com/ViniciusNCorazza/agrofinbr/pull/15). A branch do trigo pode ser revisada diretamente contra main. O [PR #18](https://github.com/ViniciusNCorazza/agrofinbr/pull/18) está em rascunho. A revisão sobre `ad4d666` eleva a cobertura de seis para 15 abas em R$/t. Reproduza a [auditoria do trigo](docs/conab-costs-audit.md#colunas-de-hectare-tonelada-e-saca) e confira os checks do HEAD. Em Londrina-PR-2004, a [reconstrução das linhas 42 e 47](docs/conab-costs-audit.md#londrina-2004) localizou um centavo adicional em C40. A memória original está pendente. Procurar a ficha Conab/Digem/Suinf/Gecup de 29/10/2004 com a regra de arredondamento do subtotal. As outras 14 abas pendentes precisam de documentação da localidade do painel. A versão é 0.17.0.

No Mercado, o [PR #16](https://github.com/ViniciusNCorazza/agrofinbr/pull/16) (`03c4233`, destino main) contém o filtro de nível comercial e o CSV nominal revisados do [PR #5](https://github.com/ViniciusNCorazza/agrofinbr/pull/5) (`f22305d`, destino main). O [PR #17](https://github.com/ViniciusNCorazza/agrofinbr/pull/17) (`0b91ab4`) depende da branch do #16. Revisar #16 e depois #17. Os três estão em rascunho.


## Histórico de 2026-12-11 anterior à integração do PR #15

[PR #15 em draft](https://github.com/ViniciusNCorazza/agrofinbr/pull/15), branch `review/decision-cli-integrity`, destino `main` verificado em `74c6a52`. O primeiro commit sobre essa base é o ciclo 33 original (`da019b1`). O commit `2a67258` acrescenta a hipótese de cobertura ao seguro e corrige a exibição monetária. O [PR #14](https://github.com/ViniciusNCorazza/agrofinbr/pull/14) foi integrado em 10/12. O [PR #5](https://github.com/ViniciusNCorazza/agrofinbr/pull/5) segue em draft, cabeça `f22305d`, destino main, com conflitos indicados pelo GitHub.

1. Execute `git fetch origin`, `git status -sb` e `git log --oneline origin/main..HEAD`. Confira o HEAD com `gh api repos/ViniciusNCorazza/agrofinbr/pulls/15 --jq .head.sha` e os checks na aba Checks do PR.
2. Reproduza as evidências em [TESTS.md](TESTS.md). A [integração](docs/integration.md) mostra o mesmo seguro com e sem evento coberto. O pacote continua em 0.17.0.
3. Para R03, os logs da matriz de 13 fontes já foram recuperados e confrontados com nova execução nas planilhas oficiais. As identidades dos subtotais já foram conferidas. Para identificar o denominador por rubrica, localizar a memória de cálculo dos painéis das quatro abas indicadas na [auditoria Conab](docs/conab-costs-audit.md#conferência-das-13-planilhas-em-2026-12-11). Para R01, compare os dois commits do PR #5 com main antes de transportar qualquer trecho.

Os registros abaixo documentam rodadas anteriores.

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

## Histórico de retomada em 2026-12-10

1. **Ciclo 33 — CLI de decisão e `price_protection_report_html` (`feature/decision-cli-and-protection-html`, sobre `main` `74c6a52`, `R07`):** adicionado `price_protection_report_html` em [reporting.py](src/agrofinbr/reporting.py) (exportado em [\_\_init\_\_.py](src/agrofinbr/__init__.py)) e adicionados os subcomandos CLI `insurance`, `price-protection` e `feed-budget` em [cli.py](src/agrofinbr/cli.py) com saída JSON e flags `--html`/`--title`, cobertos em [test_decision.py](tests/test_decision.py) (incluindo subprocesso `PYTHONUTF8=0`) e [docs/integration.md](docs/integration.md). **Próximo passo:** confirmar CI desta branch no [GitHub Actions](https://github.com/ViniciusNCorazza/agrofinbr/actions) e, mediante autorização do mantenedor, integrar na `main`; para `R11` (incremento `0.18.0` em `pyproject.toml` e publicação PyPI via OIDC), aguardar autorização explícita.
2. **Ciclo 32 integrado na `main` (`6dad4bd` + `74c6a52`):** `insurance_report_html`, `feed_budget_report_html`, documentação ao vivo de `discover_cepea_prices.py` (`citros` sem links anônimos, `acucar` já integrado) e **404/404** testes Python aprovados. [PR #5](https://github.com/ViniciusNCorazza/agrofinbr/pull/5) permanece preservado.
2. **Ciclo 29 + correção de `Animal-dias` integrados na `main` (`c9e9656`):** cenário didático preenchido e limpeza rápida em [projeto.html](docs/projeto.html), além da correção de `Animal-dias` acima de 99 animais vendidos em [pecuaria.html](docs/pecuaria.html).
3. **Próximas prioridades estratégicas:** (1) `R03/R04` — inspeção autenticada dos logs do Actions (`48544614852`) para quarentenas de reconciliação/produtividade/mamona 50 kg/leite; (2) `R05/R06` — licenciamento municipal diesel ANP e cobertura das 29 categorias sem série histórica; (3) `R09` — revisão metodológica independente por domínio e piloto voluntário; (4) `R11` — decisão de release quando autorizado pelo mantenedor. [PR #5](https://github.com/ViniciusNCorazza/agrofinbr/pull/5) permanece preservado.


## Critério de encerramento de uma etapa

Registre data, base/branch/PR, objetivo, arquivos alterados, decisão e motivo, testes e evidência, limitações, bloqueios, prioridade e próxima ação concreta. Faça referência a detalhes em documentos especializados. Não registre informações pessoais ou credenciais. Se não puder executar uma ação, indique o motivo; não simule resultado. Use o HEAD real para recuperar o hash deste commit. Consulte [AGENTS.md](AGENTS.md) para as regras permanentes.
