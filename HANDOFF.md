# Handoff — retomar o desenvolvimento

Última revisão: 2026-12-09. Repositório: https://github.com/ViniciusNCorazza/agrofinbr. Branch desta etapa: feature/site-and-market-quality-018, derivada de feature/conab-cost-review-018 ([PR #12](https://github.com/ViniciusNCorazza/agrofinbr/pull/12)), por sua vez derivada do [PR #11](https://github.com/ViniciusNCorazza/agrofinbr/pull/11). Base antes desta alteração: dcd4c8e85c4a9873d28ee6069de4963483c09dec. [PR #13](https://github.com/ViniciusNCorazza/agrofinbr/pull/13). Não misturar a nova etapa de custos com a auditoria já validada. Main observada: 4ea83711e39e1225698ecc0da65555355a9ab978. Não são hashes do futuro HEAD; confira o estado real antes de escrever. Se o PR já tiver sido integrado, retome da main atual e abra uma branch apropriada; não ressuscite a branch antiga.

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
- PR #12 no 443a34a: todos os workflows consultados aprovados, normalização 48312919166 com 1.086 aceitas/622 revisões/12 índices, hashes iguais; sidecar R$/t zero aceitas. Navegador PR 48312930881 aprovou 18 páginas, 90 larguras/páginas, teclado/contraste em 18. Preservar essa branch validada, sem merge automático.
- PR #13 dcd4c8e: navegador PR 48314579526 e push aprovados, incluindo 36 ativações de skip link e preservação de quatro contextos. ANP 48314537768 aprovado (77.467/132/66/33); Conab 48314537766 aprovado (1.086/622/12, mesmos hashes). Unitários PR 48314579345, distribuição 48314579366 e históricos 48314537732 falharam no gerador offline por exigir um script. Não declarar CI integral aprovado.
- Nesta rodada: corrigido scripts/build_market_offline.py para verificar CSP original e aceitar somente o auxiliar conhecido com digest exato; recalcular hash do modelo após dados locais, preservar auxiliar e connect-src none. Testes negativos/single-script e Chromium sintético do HTML gerado incluídos. Nenhuma série, valor, versão ou página pública modificada.
- Próxima ação: consultar todos os checks do HEAD do PR #13, confirmar unitários Python 3.10–3.13, pacote, históricos DERAL/IPCA e navegador (mensagem Synthetic generated offline market viewer). Se falhar, investigar o log e corrigir sem remover testes. Depois avançar gráficos, desempenho, integração e demais prioridades do ROADMAP. ANP combinado aprovado em commit anterior, mas condições de redistribuição e municípios pendentes; orientar importação local por partição, não publicar nem somar à base pública. R03/R04 continuam pendentes.
- Para normalização, veja os comandos, dependências opcionais, limites de uso local e relatórios existentes na auditoria. Não publique planilhas nem valores não validados.

## Critério de encerramento de uma etapa

Registre data, base/branch/PR, objetivo, arquivos alterados, decisão e motivo, testes e evidência, limitações, bloqueios, prioridade e próxima ação concreta. Faça referência a detalhes em documentos especializados. Não registre informações pessoais ou credenciais. Se não puder executar uma ação, indique o motivo; não simule resultado. Use o HEAD real para recuperar o hash deste commit. Consulte [AGENTS.md](AGENTS.md) para as regras permanentes.
