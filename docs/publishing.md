# Distribuição do pacote

O workflow [Build and validate distribution](https://github.com/ViniciusNCorazza/agrofinbr/actions/workflows/package.yml) constrói wheel e pacote-fonte, valida metadados com Twine, instala o wheel isoladamente e executa testes. Os artefatos são disponibilizados na execução do GitHub Actions.

```bash
python -m pip install build twine
python -m build
python -m twine check --strict dist/*
```

A distribuição ainda não foi publicada no PyPI. Antes de publicar, confira a disponibilidade do nome, revise o conteúdo do wheel e do pacote-fonte, configure uma conta com 2FA e [Trusted Publishing](https://docs.pypi.org/trusted-publishers/). Não armazene tokens no código-fonte. Uma publicação futura requer autorização explícita e um workflow dedicado.
