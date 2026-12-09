# Handoff — retomar o desenvolvimento

Última revisão: 2026-12-09. Repositório: https://github.com/ViniciusNCorazza/agrofinbr. Main observada: 4ea83711e39e1225698ecc0da65555355a9ab978. Cadeia de PRs abertos: [#11 auditoria](https://github.com/ViniciusNCorazza/agrofinbr/pull/11) → [#12 custos](https://github.com/ViniciusNCorazza/agrofinbr/pull/12) → [#13 site e mercado](https://github.com/ViniciusNCorazza/agrofinbr/pull/13). Branch de retomada: feature/site-and-market-quality-018; base verificada antes deste commit: `41bdf3c61ff91dd0550bea57ea7d7b9f229a5875`. Confira HEAD real, PRs, bases e CI; não trate este hash como o novo HEAD. Se já integrado, parta da main atual. Preserve trabalho paralelo e não faça merge automático.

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

1. **R08 — confirmação de CI no PR #13:** na base `41bdf3c`, a regressão de `assertBarGeometry` foi reproduzida no Chrome headless (`pt-BR` BRL formata negativo como `-R$\u00a0...`, enquanto o teste anterior buscava `"-..."` sem `R$`). Corrigido o parser de escala em [tests/test_browser_csv_integration.cjs](tests/test_browser_csv_integration.cjs) e também corrigido o fluxo UTF-8/CRLF de CSVs de orçamento no Windows ([src/agrofinbr/cli.py](src/agrofinbr/cli.py) e [tests/test_budget_io.py](tests/test_budget_io.py)). Como Node.js não estava disponível localmente, **próximo passo imediato:** confirmar todos os workflows do GitHub Actions para o novo HEAD de `feature/site-and-market-quality-018`, especialmente `Browser calculator checks` (`.github/workflows/browser-demo.yml`), `Unit tests`, `Privacy` e `Package`.
2. **R01/R02 — integração:** após CI verde no PR #13 e autorização do mantenedor, integrar na ordem `#11 → #12 → #13` em `main` e revisar o [PR #5](https://github.com/ViniciusNCorazza/agrofinbr/pull/5) em conflito para evitar duplicações (a parte de invalidação de cotação ao navegar já entrou via `4ea8371`; verificar apenas se algo restante em `docs/market.md` ou `src/agrofinbr/market.py` ainda se aplica). Confira presença/links dos sete documentos com `python -m unittest discover -s tests -p 'test_continuity_docs.py' -v`.
3. **Após desbloquear e integrar:** seguir R03/R04/R05/R06/R07 no [ROADMAP.md](ROADMAP.md). Conab: última baseline completa 1.086/622/12, sem R$/t aceito; ANP local: 77.467 observações/132 séries/66 partições/33 geografias. Ver metodologias e direitos em [DATA_SOURCES.md](DATA_SOURCES.md). Não assumir autorização de redistribuição, nova versão, publicação ou revisão profissional.

## Critério de encerramento de uma etapa

Registre data, base/branch/PR, objetivo, arquivos alterados, decisão e motivo, testes e evidência, limitações, bloqueios, prioridade e próxima ação concreta. Faça referência a detalhes em documentos especializados. Não registre informações pessoais ou credenciais. Se não puder executar uma ação, indique o motivo; não simule resultado. Use o HEAD real para recuperar o hash deste commit. Consulte [AGENTS.md](AGENTS.md) para as regras permanentes.
