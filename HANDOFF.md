# Handoff — retomar o desenvolvimento

Última revisão: 2026-12-09. Repositório: https://github.com/ViniciusNCorazza/agrofinbr. Main observada: 4ea83711e39e1225698ecc0da65555355a9ab978. Cadeia de PRs abertos: [#11 auditoria](https://github.com/ViniciusNCorazza/agrofinbr/pull/11) → [#12 custos](https://github.com/ViniciusNCorazza/agrofinbr/pull/12) → [#13 site e mercado](https://github.com/ViniciusNCorazza/agrofinbr/pull/13). Branch de retomada: feature/site-and-market-quality-018; base verificada no CI antes deste commit: `27fbfa0dcc983618bd7226e266f2901b5de4af45` (`Inspect and verify official historical data` `48426114910`, `Unit tests` 3.10–3.13, `Privacy` e `Package` aprovados; duas regressões pontuais em `Normalize official Conab costs locally` `48426114847` e `Browser calculator checks` `48426114917`/`48426124778`). Confira HEAD real, PRs, bases e CI; não trate este hash como o novo HEAD. Se já integrado, parta da main atual. Preserve trabalho paralelo e não faça merge automático.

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

1. **Ciclo 13 — correção das duas regressões do CI `27fbfa0` (`P0 CI`):** em `27fbfa0dcc983618bd7226e266f2901b5de4af45`, [Inspect and verify official historical data (`48426114910`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48426114910) **passou** (junto de `Unit tests` 3.10–3.13, `Privacy` e `Package`), mas falharam: (a) [Normalize official Conab costs locally (`48426114847`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48426114847) em `test_validation_runner_reliability.py` sem `PYTHONPATH=src` (porque [inspect_deral_history.py](scripts/inspect_deral_history.py) importa `agrofinbr`), e (b) [Browser calculator checks (`48426114917` / `48426124778`)](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48426114917) em `test_browser_csv_integration.cjs` porque `tag(...)` dentro de `simpleChart` em [mercado.html](docs/mercado.html) omitia `return n;` ao anexar `<title>` nos círculos SVG. Neste Ciclo 13, [test_validation_runner_reliability.py](tests/test_validation_runner_reliability.py) passou a incluir `src/` em `sys.path` e `tag(...)` em [mercado.html](docs/mercado.html) recebeu `return n;` com CSP SHA-256 recalculado e contrato `build_market_offline.template_contract` validado. **Próximo passo imediato:** confirmar todos os 26/26 checks (incluindo Node 22/CDP `test_browser_csv_integration.cjs` e matriz `xlrd` Conab 12/12) no novo HEAD no GitHub Actions e integrar `#11 → #12 → #13` na `main` mediante autorização do mantenedor.
2. **Ciclos 10–12 já validados no CI (`55359cd` / `27fbfa0`):** [cost_reference.py](src/agrofinbr/cost_reference.py) (`cost-references`, `cost-compare`, `cost_comparison_html` e paridade em `check_economics_parity.py`), padronização visual de 2 casas decimais (`docs/*.html` e `reporting.py`) e endurecimento de retries/Chrome em [inspect_deral_history.py](scripts/inspect_deral_history.py).
2. **R01/R02 — integração e PR #5:** após CI verde no PR #13 e autorização do mantenedor, integrar na ordem `#11 → #12 → #13` em `main`. Auditoria do [PR #5](https://github.com/ViniciusNCorazza/agrofinbr/pull/5) (`37935d6` + `f22305d`): validações B3, serialização de importação, preservação de data real e invalidação de cotação ao navegar já estão em `main` (`4ea8371`); somente filtro de nível comercial e botão de exportação CSV nominal em `mercado.html` permaneceram fora e devem ser avaliados quanto a direitos de redistribuição e gerador offline antes de eventual reaproveitamento. Confira presença/links dos sete documentos com `python -m unittest discover -s tests -p 'test_continuity_docs.py' -v`.
3. **Após integrar:** avançar em R03/R04 (custos Conab — 622 abas em revisão, leitores pecuários), R05 (ANP diesel — direitos de reutilização e municípios), R06 (29 categorias sem histórico público) e R07 (integração entre custos, planejamento e crédito) no [ROADMAP.md](ROADMAP.md). Conab: baseline 1.086/622/12, sem R$/t aceito; ANP local: 77.467 observações/132 séries/66 partições/33 geografias. Ver metodologias e direitos em [DATA_SOURCES.md](DATA_SOURCES.md). Não assumir autorização de redistribuição, nova versão, publicação ou revisão profissional.

## Critério de encerramento de uma etapa

Registre data, base/branch/PR, objetivo, arquivos alterados, decisão e motivo, testes e evidência, limitações, bloqueios, prioridade e próxima ação concreta. Faça referência a detalhes em documentos especializados. Não registre informações pessoais ou credenciais. Se não puder executar uma ação, indique o motivo; não simule resultado. Use o HEAD real para recuperar o hash deste commit. Consulte [AGENTS.md](AGENTS.md) para as regras permanentes.
