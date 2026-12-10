# Handoff — retomar o desenvolvimento

Última revisão: 2026-12-09. Repositório: https://github.com/ViniciusNCorazza/agrofinbr. Main observada: 4ea83711e39e1225698ecc0da65555355a9ab978. Cadeia de PRs abertos: [#11 auditoria](https://github.com/ViniciusNCorazza/agrofinbr/pull/11) → [#12 custos](https://github.com/ViniciusNCorazza/agrofinbr/pull/12) → [#13 site e mercado](https://github.com/ViniciusNCorazza/agrofinbr/pull/13). Branch de retomada: feature/site-and-market-quality-018; base verificada no CI antes deste commit: `3fecfa7778d08c5ae10fa3f884cc17888895b250` (**13/13 checks aprovados em todas as 7 suites acionadas**, sobre a base 26/26 verde de `ce41fdd`). Confira HEAD real, PRs, bases e CI; não trate este hash como o novo HEAD. Se já integrado, parta da main atual. Preserve trabalho paralelo e não faça merge automático.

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

1. **Ciclo 19 — relatórios imprimíveis `investment_report_html` e `financing_report_html` (`R07`/`R08`):** na consulta ao `3fecfa7778d08c5ae10fa3f884cc17888895b250`, **todos os 13/13 checks em 7 suites acionadas passaram** (`Unit tests` 3.10–3.13 `48436985521`/`48436993462`, `Browser calculator checks` `48436985567`/`48436993055`, `Privacy` `48436985620`/`48436993089` e `Build and validate distribution` `48436993134`, validando `liquidity_report_html` e `machinery_report_html`). Neste Ciclo 19, foram adicionados [investment_report_html](src/agrofinbr/reporting.py) e [financing_report_html](src/agrofinbr/reporting.py) (exportados em [__init__.py](src/agrofinbr/__init__.py)) além das opções `--html` (mutuamente exclusivo com `--csv`) e `--title` em `agrofinbr investment` e `agrofinbr financing` ([cli.py](src/agrofinbr/cli.py)), com cobertura em [test_investment.py](tests/test_investment.py) e documentação em [integration.md](docs/integration.md), preservando todas as 18 páginas `docs/*.html` inalteradas. **Próximo passo imediato:** confirmar os checks do novo HEAD no [PR #13](https://github.com/ViniciusNCorazza/agrofinbr/pull/13/checks) e integrar `#11 → #12 → #13` na `main` mediante autorização do mantenedor.
2. **Ciclos 10–18 já validados no CI (`ce41fdd` 26/26 e `23ba4d1`..`3fecfa7` 13/13):** [cost_reference.py](src/agrofinbr/cost_reference.py), padronização visual de 2 casas decimais (`docs/*.html` e `reporting.py`), endurecimento de [inspect_deral_history.py](scripts/inspect_deral_history.py) + `simpleChart` `<title>` em [mercado.html](docs/mercado.html) e relatórios imprimíveis/CLI de hedge, perfil de mercado, consolidação, diagnóstico financeiro, risco Monte Carlo, orçamento de safra, liquidez mensal e máquinas.
2. **R01/R02 — integração e PR #5:** após CI verde no PR #13 e autorização do mantenedor, integrar na ordem `#11 → #12 → #13` em `main`. Auditoria do [PR #5](https://github.com/ViniciusNCorazza/agrofinbr/pull/5) (`37935d6` + `f22305d`): validações B3, serialização de importação, preservação de data real e invalidação de cotação ao navegar já estão em `main` (`4ea8371`); somente filtro de nível comercial e botão de exportação CSV nominal em `mercado.html` permaneceram fora e devem ser avaliados quanto a direitos de redistribuição e gerador offline antes de eventual reaproveitamento. Confira presença/links dos sete documentos com `python -m unittest discover -s tests -p 'test_continuity_docs.py' -v`.
3. **Após integrar:** avançar em R03/R04 (custos Conab — 622 abas em revisão, leitores pecuários), R05 (ANP diesel — direitos de reutilização e municípios), R06 (29 categorias sem histórico público) e R07 (integração entre custos, planejamento e crédito) no [ROADMAP.md](ROADMAP.md). Conab: baseline 1.086/622/12, sem R$/t aceito; ANP local: 77.467 observações/132 séries/66 partições/33 geografias. Ver metodologias e direitos em [DATA_SOURCES.md](DATA_SOURCES.md). Não assumir autorização de redistribuição, nova versão, publicação ou revisão profissional.

## Critério de encerramento de uma etapa

Registre data, base/branch/PR, objetivo, arquivos alterados, decisão e motivo, testes e evidência, limitações, bloqueios, prioridade e próxima ação concreta. Faça referência a detalhes em documentos especializados. Não registre informações pessoais ou credenciais. Se não puder executar uma ação, indique o motivo; não simule resultado. Use o HEAD real para recuperar o hash deste commit. Consulte [AGENTS.md](AGENTS.md) para as regras permanentes.
