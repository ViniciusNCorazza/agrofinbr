# Handoff — retomar o desenvolvimento

Última revisão: 2026-12-09. Repositório: https://github.com/ViniciusNCorazza/agrofinbr. Branch desta etapa: feature/conab-cost-review-018, derivada de audit/technical-functional-018 ([PR #11](https://github.com/ViniciusNCorazza/agrofinbr/pull/11)). Base antes desta alteração: 76e24d14efe2118d7c851ddde85faebae2da7948. [PR #12](https://github.com/ViniciusNCorazza/agrofinbr/pull/12). Não misturar a nova etapa de custos com a auditoria já validada. Main observada: 4ea83711e39e1225698ecc0da65555355a9ab978. Não são hashes do futuro HEAD; confira o estado real antes de escrever. Se o PR já tiver sido integrado, retome da main atual e abra uma branch apropriada; não ressuscite a branch antiga.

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
- R03: HEAD 76e24d1 teve dez fontes aprovadas (862 aceitas, 558 revisões, 10 índices; +84 aceitas sobre as mesmas dez). Girassol e milho2 falharam por ENETUNREACH, não por divergência numérica demonstrada. Trigo R$/t: 30 revisões, nenhuma aceita. Última baseline completa continua 985/723/12. Navegador push aprovado, PR falhou no processo de atividades.html; não atribuir causa exata sem diagnóstico.
- Nesta rodada: retentativas limitadas a erros de transporte transitórios, sem contornar limites de acesso; teste Chrome distingue timeout, código de saída, falha de inicialização e conteúdo. Um retry apenas de timeout em perfil novo; resultado de conteúdo continua obrigatório. Suite CDP passa a cobrir navegação inicial e reversa de teclado/contraste de 18 páginas e inventário completo, com nova regra permanente AGENTS.
- Próxima ação: verificar o HEAD novo, testes unitários, normalização dos 12 arquivos, navegador push/PR, privacidade e distribuição. Comparar hashes e disposições com 48311126633 e as dez fontes de 48311864051. Ler CONAB_SOURCE_RETRY/FAILURE, COST_NORMALIZATION_SUMMARY, NATIVE_TONNE_SUMMARY e NATIVE_TONNE_VALIDATION. Se ainda houver falha, não considerar aprovado. Conferir 18 páginas de teclado e contraste; tratar achados concretos, sem remover assertions. Depois investigar o layout R$/t (29 cabeçalhos rejeitados, uma localidade ausente), e R04/R05/R06. Não integrar sidecar vazio nem publicar dados.
- Para normalização, veja os comandos, dependências opcionais, limites de uso local e relatórios existentes na auditoria. Não publique planilhas nem valores não validados.

## Critério de encerramento de uma etapa

Registre data, base/branch/PR, objetivo, arquivos alterados, decisão e motivo, testes e evidência, limitações, bloqueios, prioridade e próxima ação concreta. Faça referência a detalhes em documentos especializados. Não registre informações pessoais ou credenciais. Se não puder executar uma ação, indique o motivo; não simule resultado. Use o HEAD real para recuperar o hash deste commit. Consulte [AGENTS.md](AGENTS.md) para as regras permanentes.
