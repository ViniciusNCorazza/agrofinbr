# Handoff — retomar o desenvolvimento

Última revisão: 2026-12-09. Repositório: https://github.com/ViniciusNCorazza/agrofinbr. Branch desta etapa: feature/conab-cost-review-018, derivada de audit/technical-functional-018 ([PR #11](https://github.com/ViniciusNCorazza/agrofinbr/pull/11)). Base antes desta alteração: 5b2c02711c7d94b046f1662c5bcea25c9ff725e3. [PR #12](https://github.com/ViniciusNCorazza/agrofinbr/pull/12). Não misturar a nova etapa de custos com a auditoria já validada. Main observada: 4ea83711e39e1225698ecc0da65555355a9ab978. Não são hashes do futuro HEAD; confira o estado real antes de escrever. Se o PR já tiver sido integrado, retome da main atual e abra uma branch apropriada; não ressuscite a branch antiga.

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

- O HEAD 830d917 do PR #11 passou nos quatro workflows do PR; consultar [TESTS.md](TESTS.md). Não foi integrado à main; PR #5 segue aberto com conflitos. Não transferir resultados ao novo HEAD ou fazer merge automático.
- R03: execução 48311126633 (5b2c027) manteve 985/723/12 e os 12 hashes; 316 abas com diagnóstico de camada, 253 com múltiplos erros, 736 ocorrências de reconciliação. Os 160 non_numeric_cost agregados não apareceram nos contadores de bandas monetárias: investigar metadados; exemplos oficiais têm produtividade textual explicitamente kg/ha em célula separada.
- Nesta rodada: reconhecimento estrito desse formato e motivo non_numeric_productivity separado; relatório nativo opcional R$/t, schema agrofinbr-conab-native-tonne-v1, sem importação pelo navegador. Validação independente com Fraction em scripts/check_conab_tonne_report.py; workflow existente testa os 12 arquivos, relatório de sacas no modelo JS e sidecar nativo sem publicar valores.
- Próxima ação: conferir checks do HEAD e 12 logs COST_NORMALIZATION_SUMMARY, COST_REVIEW_DIAGNOSTICS, NATIVE_TONNE_SUMMARY e NATIVE_TONNE_VALIDATION; comparar hashes/contagens/disposições com 48311126633. Não somar sidecar como cobertura do navegador. Verificar possíveis rejeições novas e corrigir regressões comprovadas. Depois investigar metadados e 736 divergências de camada, estudar integração de unidades nativas no painel com proveniência e testes separados. R04/R05/R06 continuam pendentes.
- Para normalização, veja os comandos, dependências opcionais, limites de uso local e relatórios existentes na auditoria. Não publique planilhas nem valores não validados.

## Critério de encerramento de uma etapa

Registre data, base/branch/PR, objetivo, arquivos alterados, decisão e motivo, testes e evidência, limitações, bloqueios, prioridade e próxima ação concreta. Faça referência a detalhes em documentos especializados. Não registre informações pessoais ou credenciais. Se não puder executar uma ação, indique o motivo; não simule resultado. Use o HEAD real para recuperar o hash deste commit. Consulte [AGENTS.md](AGENTS.md) para as regras permanentes.
