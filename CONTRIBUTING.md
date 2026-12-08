# Contribuindo / Contributing

Abra uma issue com o problema, caso de uso ou proposta. Para correções, descreva a fonte dos dados, os passos de reprodução e a mudança esperada. Use dados públicos ou exemplos sintéticos; não inclua credenciais nem dados pessoais.

1. Faça um fork e crie uma branch descritiva.
2. Instale com `python -m pip install -e .`.
3. Adicione testes para mudanças de comportamento.
4. Rode `python -m unittest discover -s tests -v`.
5. Envie um pull request com motivação, testes e limitações.

Mantenha unidades explícitas; não converta valores ausentes em zero; não introduza chamadas de rede em testes unitários. Priorize mudanças substantivas, documentadas e revisáveis. Respeite os limites de acesso dos serviços oficiais. Não faça spam de contribuições ou solicitações de estrelas.

Suggested areas: live integration tests (opt-in), CSV export, additional documented data sources, rural-credit metadata, accessible examples and improved missing-value handling.
