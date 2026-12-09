# Handoff — retomar o desenvolvimento

Última revisão: 2026-12-09. Repositório: https://github.com/ViniciusNCorazza/agrofinbr. Branch desta etapa: feature/conab-cost-review-018, derivada de audit/technical-functional-018 ([PR #11](https://github.com/ViniciusNCorazza/agrofinbr/pull/11)). Base antes desta alteração: 830d917b0c14e88527b517ef5cb7599a3462742d. Não misturar a nova etapa de custos com a auditoria já validada. Main observada: 4ea83711e39e1225698ecc0da65555355a9ab978. Não são hashes do futuro HEAD; confira o estado real antes de escrever. Se o PR já tiver sido integrado, retome da main atual e abra uma branch apropriada; não ressuscite a branch antiga.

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
- R03: [auditoria Conab](docs/conab-costs-audit.md) contém o diagnóstico histórico por motivo e evidências de cabeçalhos no arquivo milho2. O normalizador agora trata ordinais escritos e custo efetivo; relatórios locais ganham detalhes de células e residual. Nenhum dado de produção, tolerância monetária ou versão foi alterado. A nova contagem de aceitas/rejeitadas não está confirmada.
- Próxima ação: consultar Actions do HEAD desta branch, em especial Normalize official Conab costs locally (12 jobs), Unit tests e Browser calculator checks. Conferir logs de COST_NORMALIZATION_SUMMARY e SHEET_DISPOSITION, hashes com a execução 48295907233, contagens e motivo de cada alteração de disposição; verificar os novos testes. Se hashes mudarem, não atribuir diferenças automaticamente ao código.
- No checkout, executar `python -m unittest discover -s tests -p 'test_conab_cost_normalization.py' -v`. Para os dados reais, usar comandos e dependências do workflow `.github/workflows/normalize-conab-costs.yml`; relatórios somente em diretório local temporário, remover após teste. Não publicar seus valores. Prosseguir R03 com os 304 erros históricos de reconciliação e 160 custos não numéricos, investigando célula a célula; R04/R05/R06 depois.
- Para normalização, veja os comandos, dependências opcionais, limites de uso local e relatórios existentes na auditoria. Não publique planilhas nem valores não validados.

## Critério de encerramento de uma etapa

Registre data, base/branch/PR, objetivo, arquivos alterados, decisão e motivo, testes e evidência, limitações, bloqueios, prioridade e próxima ação concreta. Faça referência a detalhes em documentos especializados. Não registre informações pessoais ou credenciais. Se não puder executar uma ação, indique o motivo; não simule resultado. Use o HEAD real para recuperar o hash deste commit. Consulte [AGENTS.md](AGENTS.md) para as regras permanentes.
