# Protocolo de estabilização

Objetivo: testar os módulos existentes sem alterar a versão, publicar no PyPI ou ampliar escopo.

## Primeira rodada

- Casos sintéticos com resultados calculáveis: quebra total de safra, custos elevados, mortalidade, ganho zero, reposição cara, leite sem vendas, carência com juros mensais ou acumulados, taxa próxima de zero, insuficiência de caixa mesmo com cobertura anual positiva.
- Mercado: lacunas não interpoladas, fonte/unidade separadas, relação de troca apenas em datas comuns, IPCA inválido e ausência do mês de referência.
- Risco: 50 mil simulações, dependência extrema e comparação pareada com a mesma atividade.
- Limites existentes: 30 mil observações, 6 períodos com 16 componentes cada. Testes funcionais sem limites de tempo instáveis.

Executar: `python -m unittest discover -s tests -v`. O arquivo `tests/test_stress_regressions.py` não depende de fontes ao vivo ou dados pessoais.

## Critérios para revisão antes da integração

- Testes Python em todas as versões suportadas e paridade com a interface; nenhuma regressão de privacidade ou distribuição.
- Navegação e legibilidade: verificar viewport 360/390/768/1280 px, zoom 200%, teclado, rótulos, erros e importação/exportação. Não substituir testes manuais por testes de DOM.
- Desempenho: medir tempo e memória separadamente para importação, cálculo e renderização em dispositivos representativos. Não alegar melhoria a partir de teste funcional de carga.
- Inadimplência: o simulador de crédito representa o cronograma contratual, não pagamentos efetivamente atrasados, multas, renegociação, CET ou aprovação. Caixa negativo é necessidade não coberta, não crédito concedido.
- Risco: o acoplamento atual é uma hipótese explícita, não correlação histórica estimada; a comparação pareada usa choques compartilhados. Não apresentar como probabilidade calibrada.
- Mercado: não inferir unidade, preencher lacunas com zero, mesclar fontes divergentes, republicar dados sem licença ou tratar séries nominais como reais.
- Projetos: períodos têm caixa inicial independente; não pressupor continuidade automática.

As verificações visuais, benchmarks medidos, contratos reais e validações externas permanecem etapas distintas. Não registrar aprovação antes de evidência de execução.
