# Handoff — retomar o desenvolvimento

Última revisão: 2026-12-10. Repositório: https://github.com/ViniciusNCorazza/agrofinbr. Main observada: 8505bcea3cc8958e2980cb8cac5631d3289564b7 (CI e deploy do GitHub Pages confirmados verdes no Actions: `Unit tests`, `Package`, `Privacy`, `Pages build and deployment`, sobre `ba43f14` verde). Branch ativa de trabalho: `feature/conab-cost-reconciliation-r03` (criada a partir da `main` `8505bce`; último commit com CI confirmado: `9f9f1f5` **4/4 suites verdes** — Unit, Browser, Privacy e Normalize Conab). PRs paralelos abertos no remoto (preservar sem conflito): [#14](https://github.com/ViniciusNCorazza/agrofinbr/pull/14) (`audit/2026-12-10-numeric-boundaries`, `bc0a63b` — inclui leitor diagnóstico de leite e mamona 60kg) e [#5](https://github.com/ViniciusNCorazza/agrofinbr/pull/5) (`feature/farm-workspace-018`, `f22305d`). Confira HEAD real, PRs, bases e CI; preserve trabalho paralelo e não faça merge automático sem autorização.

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
3. **Próximas prioridades na `main` (R03–R09):** confirmar os workflows de `main` e o deploy do Pages no Actions e avançar em **R03/R04** (custos Conab — 622 abas em revisão, 332 motivos primários de reconciliação, 31 produtividades não numéricas e leitores pecuários), **R05** (ANP diesel — direitos de reutilização e municípios), **R06** (29 categorias sem histórico público) e **R08/R09** (acessibilidade manual em navegadores/dispositivos reais e revisão metodológica independente) no [ROADMAP.md](ROADMAP.md). Conab: baseline 1.086/622/12, sem R$/t aceito; ANP local: 77.467 observações/132 séries/66 partições/33 geografias. Ver metodologias e direitos em [DATA_SOURCES.md](DATA_SOURCES.md). Não assumir autorização de redistribuição, nova versão, publicação no PyPI ou revisão profissional.

## Critério de encerramento de uma etapa

Registre data, base/branch/PR, objetivo, arquivos alterados, decisão e motivo, testes e evidência, limitações, bloqueios, prioridade e próxima ação concreta. Faça referência a detalhes em documentos especializados. Não registre informações pessoais ou credenciais. Se não puder executar uma ação, indique o motivo; não simule resultado. Use o HEAD real para recuperar o hash deste commit. Consulte [AGENTS.md](AGENTS.md) para as regras permanentes.
