# Handoff — retomar o desenvolvimento

Última revisão: 2026-12-09. Repositório: https://github.com/ViniciusNCorazza/agrofinbr. Branch desta etapa: feature/conab-cost-review-018, derivada de audit/technical-functional-018 ([PR #11](https://github.com/ViniciusNCorazza/agrofinbr/pull/11)). Base antes desta alteração: 75a7c8ccf8d3153b28dbaf79f1128ceda906f805. [PR #12](https://github.com/ViniciusNCorazza/agrofinbr/pull/12). Não misturar a nova etapa de custos com a auditoria já validada. Main observada: 4ea83711e39e1225698ecc0da65555355a9ab978. Não são hashes do futuro HEAD; confira o estado real antes de escrever. Se o PR já tiver sido integrado, retome da main atual e abra uma branch apropriada; não ressuscite a branch antiga.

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
- R03: execução 48310134630 (commit 75a7c8c) confirmou os 12 hashes anteriores, 985 aceitas, 723 em revisão, 12 índices. Uma aba milho2 recuperada; duas permanecem em revisão com novo motivo. A nova implementação restringe cabeçalhos de 60 kg e diagnostica independentemente cada camada/coluna. Detalhes ficam no JSON local, logs agregados em COST_REVIEW_DIAGNOSTICS. Nenhum custo, tolerância ou versão alterado.
- Próxima ação: consultar Actions do novo HEAD, conferir unitários, navegador, privacidade, distribuição e Normalize official Conab costs locally. Comparar hashes e contagens com 48310134630; verificar cada alteração de disposição (não esperar artificialmente aumento de aceitas). Somar os 12 COST_REVIEW_DIAGNOSTICS por motivo, camada e unidade, distinguir ocorrências de abas; analisar detalhes localmente. Se os hashes mudarem, investigar fonte antes de comparar.
- Rodar `python -m unittest discover -s tests -p 'test_conab_cost_normalization.py' -v` no checkout. Priorizar as divergências e custos não numéricos com coordenadas; planejar separadamente R$/t (34 ocorrências de cabeçalho no trigo, não 34 referências válidas). Não inferir massa de saca nem corrigir unidade escrita apenas por magnitude. Manter relatórios em diretório local temporário e excluí-los após teste. R04/R05/R06 depois.
- Para normalização, veja os comandos, dependências opcionais, limites de uso local e relatórios existentes na auditoria. Não publique planilhas nem valores não validados.

## Critério de encerramento de uma etapa

Registre data, base/branch/PR, objetivo, arquivos alterados, decisão e motivo, testes e evidência, limitações, bloqueios, prioridade e próxima ação concreta. Faça referência a detalhes em documentos especializados. Não registre informações pessoais ou credenciais. Se não puder executar uma ação, indique o motivo; não simule resultado. Use o HEAD real para recuperar o hash deste commit. Consulte [AGENTS.md](AGENTS.md) para as regras permanentes.
