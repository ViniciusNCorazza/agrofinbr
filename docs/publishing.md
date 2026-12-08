# Distribuição do pacote

O workflow [Build and validate distribution](https://github.com/ViniciusNCorazza/agrofinbr/actions/workflows/package.yml) constrói wheel e pacote-fonte, valida metadados com Twine, instala o wheel isoladamente e executa testes. Os artefatos são disponibilizados na execução do GitHub Actions.

```bash
python -m pip install build twine
python -m build
python -m twine check --strict dist/*
```

A versão inicial publicada no PyPI foi a [0.3.0](https://pypi.org/project/agrofinbr/0.3.0/), em 2026-12-08. O [registro da publicação](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48138795282) confirma o envio de wheel e pacote-fonte. Para futuras versões, revise a distribuição, incremente a versão e mantenha o uso de [Trusted Publishing](https://docs.pypi.org/trusted-publishers/). Não armazene tokens no código-fonte. Uma nova publicação requer autorização explícita.

## Configuração manual pelo responsável pelo projeto (referência para novos projetos)

O arquivo `.github/workflows/publish-to-pypi.yml` prepara uma publicação manual via identidade temporária OIDC. Não roda por push e não requer token do PyPI no GitHub.

1. Verifique que o nome agrofinbr está disponível no PyPI. Crie ou acesse sua conta e ative 2FA.
2. Em GitHub Settings > Environments, crie o ambiente `pypi` e restrinja a implantação à branch `main`. Configure aprovação manual quando disponível.
3. Em [Pending publishers](https://pypi.org/manage/account/publishing/), registre o nome do projeto `agrofinbr`, owner `ViniciusNCorazza`, repository `agrofinbr`, workflow `publish-to-pypi.yml` e environment `pypi`.
4. Revise o código e a distribuição. Somente quando desejar publicar a versão atual, abra Actions > Publish to PyPI (manual) > Run workflow, escolha main e digite PUBLICAR. Aprove a execução do ambiente se solicitado.
5. Após sucesso, confira o projeto e a versão no PyPI. Não anuncie a publicação antes de verificá-la.

Referência: [documentação oficial de novos projetos por OIDC](https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/). A configuração pendente não reserva o nome.

A [publicação 0.15.0](https://pypi.org/project/agrofinbr/0.15.0/) foi concluída pelo workflow [48163939102](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48163939102), com wheel e pacote-fonte. As alterações posteriores integram as revisões 0.16.0 e 0.17.0. A versão 0.17.0 está preparada para publicação manual após a validação do pacote; a publicação efetiva deve ser confirmada no PyPI. Não se assume que as versões intermediárias foram publicadas.
