# Handoff — retomar o desenvolvimento

Última revisão: 2026-12-09. Repositório: https://github.com/ViniciusNCorazza/agrofinbr. Branch de continuidade desta etapa: audit/technical-functional-018, [PR #11](https://github.com/ViniciusNCorazza/agrofinbr/pull/11). Base antes deste commit documental: cd57e1a2e05474a3ccc3e02307923fa603064581. Main observada: 4ea83711e39e1225698ecc0da65555355a9ab978. Não são hashes do futuro HEAD; confira o estado real antes de escrever. Se o PR já tiver sido integrado, retome da main atual e abra uma branch apropriada; não ressuscite a branch antiga.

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

- A auditoria técnica anterior está no [relatório](docs/auditoria-tecnica-2026-12-09.md). O HEAD anterior da auditoria tinha os quatro workflows principais concluídos com sucesso segundo GitHub Actions; não transfira esse status para o novo commit.
- Nesta etapa: sistema documental permanente, links para referências existentes, entrada no changelog e teste de presença/links executado pela suite existente. Nenhum cálculo, série, versão ou dado de produção alterado. A verificação de CI do novo HEAD deve ser consultada, e não inferida.
- Próximo passo P0: conferir checks do HEAD documental; se falhar, corrigir somente o problema comprovado; revisar a integração do PR #11 e evitar duplicar o PR #5.
- Próximo trabalho P1: começar R03/R04 pela lista de disposições e casos rejeitados da [auditoria Conab](docs/conab-costs-audit.md), comparar cada novo leiaute com células originais e preservar a reconciliação. R05/R06: diesel e fontes das categorias sem preços, com as restrições de [DATA_SOURCES.md](DATA_SOURCES.md).
- Para normalização, veja os comandos, dependências opcionais, limites de uso local e relatórios existentes na auditoria. Não publique planilhas nem valores não validados.

## Critério de encerramento de uma etapa

Registre data, base/branch/PR, objetivo, arquivos alterados, decisão e motivo, testes e evidência, limitações, bloqueios, prioridade e próxima ação concreta. Faça referência a detalhes em documentos especializados. Não registre informações pessoais ou credenciais. Se não puder executar uma ação, indique o motivo; não simule resultado. Use o HEAD real para recuperar o hash deste commit. Consulte [AGENTS.md](AGENTS.md) para as regras permanentes.
