# Handoff — retomar o desenvolvimento

Última revisão: 2026-12-09. Repositório: https://github.com/ViniciusNCorazza/agrofinbr. Main observada: 4ea83711e39e1225698ecc0da65555355a9ab978. Cadeia de PRs abertos: [#11 auditoria](https://github.com/ViniciusNCorazza/agrofinbr/pull/11) → [#12 custos](https://github.com/ViniciusNCorazza/agrofinbr/pull/12) → [#13 site e mercado](https://github.com/ViniciusNCorazza/agrofinbr/pull/13). Branch de retomada: feature/site-and-market-quality-018; base verificada antes desta rodada documental: `40d7814db2d7c0d417c8ff9a03bd18cc434470c0`. Confira HEAD real, PRs, bases e CI; não trate este hash como o novo HEAD. Se já integrado, parta da main atual. Preserve trabalho paralelo e não faça merge automático.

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

1. **R08 — bloqueio P0:** HEAD `40d7814db2d7c0d417c8ff9a03bd18cc434470c0`, PR #13: [unitários PR](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48329319001), [distribuição](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48329318825) e [privacidade](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48329318869) concluíram success. [Navegador PR](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48329318843) e [push](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48329305627) concluíram failure. No log do job 148393061962, o passo `node tests/test_browser_csv_integration.cjs` confirmou a regressão de importação Conab, 417 séries, 63 categorias e 18 páginas em smoke; falhou depois com `AssertionError: scale minimum matches data` em `assertBarGeometry` (linha 1076, chamada 1088, orçamento `index.html`). A causa ainda não foi reproduzida: comparar a escala monetária realmente renderizada e o oráculo, inclusive o sinal/posição do símbolo de moeda e a formatação pt-BR; não alterar cálculos ou enfraquecer a asserção sem evidência. As verificações posteriores não foram alcançadas. Leia o [teste](tests/test_browser_csv_integration.cjs), a [página Orçamento](docs/index.html) e o [workflow](.github/workflows/browser-demo.yml). Reproduza o teste com Node/Chromium conforme o workflow; compare os valores reais e esperados, preserve o oráculo independente, corrija a causa comprovada e execute toda a regressão. Não considere o novo HEAD aprovado até consultar seus próprios checks.
2. **R01/R02 — integração:** #11 e #12 têm evidências anteriores de aprovação e continuam abertos. #13 ainda bloqueado pelo navegador. Compare o [PR #5](https://github.com/ViniciusNCorazza/agrofinbr/pull/5) em conflito e evite duplicar mudanças. Confira presença/links dos sete documentos com `python -m unittest discover -s tests -p 'test_continuity_docs.py' -v`. O histórico detalhado de testes, regressões e correções permanece em [TESTS.md](TESTS.md); não é preciso reconsultar o chat.
3. **Após desbloquear:** confirmar todos os checks exigidos, inclusive 18 páginas, 90 combinações de viewport, teclado, paridade, importações e gerador offline; depois seguir R03/R04/R05/R06/R07 no [ROADMAP.md](ROADMAP.md). Conab: última baseline completa 1.086/622/12, sem R$/t aceito; ANP local: 77.467 observações/132 séries/66 partições/33 geografias. Ver metodologias e direitos em [DATA_SOURCES.md](DATA_SOURCES.md). Não assumir autorização de redistribuição, nova versão, publicação ou revisão profissional.
4. **Nesta rodada:** somente manutenção de continuidade, navegação da documentação, teste documental e checklist de PR. Nenhuma execução local, mudança de modelo, novos dados ou versão. O CI da mudança documental precisa de confirmação própria.

## Critério de encerramento de uma etapa

Registre data, base/branch/PR, objetivo, arquivos alterados, decisão e motivo, testes e evidência, limitações, bloqueios, prioridade e próxima ação concreta. Faça referência a detalhes em documentos especializados. Não registre informações pessoais ou credenciais. Se não puder executar uma ação, indique o motivo; não simule resultado. Use o HEAD real para recuperar o hash deste commit. Consulte [AGENTS.md](AGENTS.md) para as regras permanentes.
