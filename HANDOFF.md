# Handoff — retomar o desenvolvimento

Última revisão: 2026-12-09. Repositório: https://github.com/ViniciusNCorazza/agrofinbr. Main observada: 4ea83711e39e1225698ecc0da65555355a9ab978. Cadeia de PRs abertos: [#11 auditoria](https://github.com/ViniciusNCorazza/agrofinbr/pull/11) → [#12 custos](https://github.com/ViniciusNCorazza/agrofinbr/pull/12) → [#13 site e mercado](https://github.com/ViniciusNCorazza/agrofinbr/pull/13). Branch de retomada: feature/site-and-market-quality-018; base verificada no CI antes deste commit: `dbb42ccd3c8d66853abd5c957547f029649e286d` (**13/13 checks aprovados em todas as 7 suites acionadas**, sobre a base 26/26 verde de `ce41fdd`). Confira HEAD real, PRs, bases e CI; não trate este hash como o novo HEAD. Se já integrado, parta da main atual. Preserve trabalho paralelo e não faça merge automático.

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

1. **Ciclo 16 — relatórios imprimíveis `whole_farm_report_html` e `financial_diagnosis_report_html` (`R07`/`R08`):** na consulta ao `dbb42ccd3c8d66853abd5c957547f029649e286d`, **todos os 13/13 checks em 7 suites acionadas passaram** (`Unit tests` 3.10–3.13 `48431724093`/`48431735821`, `Browser calculator checks` `48431724150`/`48431736243`, `Privacy` `48431724251`/`48431736201` e `Build and validate distribution` `48431736177`, validando `market_profile_html`, `market-profile` e `market-correlation`). Neste Ciclo 16, foram adicionados [whole_farm_report_html](src/agrofinbr/reporting.py) e [financial_diagnosis_report_html](src/agrofinbr/reporting.py) (exportados em [__init__.py](src/agrofinbr/__init__.py)) além das opções `--html` e `--title` em `agrofinbr whole-farm` e `agrofinbr financial-diagnosis` ([cli.py](src/agrofinbr/cli.py)), com cobertura em [test_wholefarm.py](tests/test_wholefarm.py), [test_diagnosis.py](tests/test_diagnosis.py) e [test_farm_io.py](tests/test_farm_io.py) e documentação em [integration.md](docs/integration.md), preservando todas as 18 páginas `docs/*.html` inalteradas. **Próximo passo imediato:** confirmar os checks do novo HEAD no [PR #13](https://github.com/ViniciusNCorazza/agrofinbr/pull/13/checks) e integrar `#11 → #12 → #13` na `main` mediante autorização do mantenedor.
2. **Ciclos 10–15 já validados no CI (`ce41fdd` 26/26, `23ba4d1` 13/13 e `dbb42cc` 13/13):** [cost_reference.py](src/agrofinbr/cost_reference.py), padronização visual de 2 casas decimais (`docs/*.html` e `reporting.py`), endurecimento de [inspect_deral_history.py](scripts/inspect_deral_history.py) + `simpleChart` `<title>` em [mercado.html](docs/mercado.html), `hedge_report_html`/`agrofinbr hedge` e `market_profile_html`/`market-profile`/`market-correlation`.
2. **R01/R02 — integração e PR #5:** após CI verde no PR #13 e autorização do mantenedor, integrar na ordem `#11 → #12 → #13` em `main`. Auditoria do [PR #5](https://github.com/ViniciusNCorazza/agrofinbr/pull/5) (`37935d6` + `f22305d`): validações B3, serialização de importação, preservação de data real e invalidação de cotação ao navegar já estão em `main` (`4ea8371`); somente filtro de nível comercial e botão de exportação CSV nominal em `mercado.html` permaneceram fora e devem ser avaliados quanto a direitos de redistribuição e gerador offline antes de eventual reaproveitamento. Confira presença/links dos sete documentos com `python -m unittest discover -s tests -p 'test_continuity_docs.py' -v`.
3. **Após integrar:** avançar em R03/R04 (custos Conab — 622 abas em revisão, leitores pecuários), R05 (ANP diesel — direitos de reutilização e municípios), R06 (29 categorias sem histórico público) e R07 (integração entre custos, planejamento e crédito) no [ROADMAP.md](ROADMAP.md). Conab: baseline 1.086/622/12, sem R$/t aceito; ANP local: 77.467 observações/132 séries/66 partições/33 geografias. Ver metodologias e direitos em [DATA_SOURCES.md](DATA_SOURCES.md). Não assumir autorização de redistribuição, nova versão, publicação ou revisão profissional.

## Critério de encerramento de uma etapa

Registre data, base/branch/PR, objetivo, arquivos alterados, decisão e motivo, testes e evidência, limitações, bloqueios, prioridade e próxima ação concreta. Faça referência a detalhes em documentos especializados. Não registre informações pessoais ou credenciais. Se não puder executar uma ação, indique o motivo; não simule resultado. Use o HEAD real para recuperar o hash deste commit. Consulte [AGENTS.md](AGENTS.md) para as regras permanentes.
