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

## Segunda rodada: confiabilidade de navegação e precisão

- O teste de Chromium aguarda o documento correto (identificador de carregamento, URL e readyState) antes de consultar elementos. Erros reais de JavaScript continuam falhando, com diagnóstico mais detalhado; somente perda transitória do contexto durante navegação é aguardada.
- O teste cobre 18 páginas em 320, 360, 390, 768 e 1280 pixels, incluindo emulação móvel nas três menores larguras. 320 px é uma referência de reflow da [WCAG 2.2](https://www.w3.org/WAI/WCAG22/Understanding/reflow), não uma alegação de conformidade. Ainda são necessários testes de zoom, teclado, contraste, dispositivos físicos e tecnologias assistivas.
- Juros sazonais positivos extremamente pequenos não desaparecem por cancelamento numérico. Testes cobrem taxa zero, taxas minúsculas, horizonte de 600 meses, taxa alta e choque simultâneo em atividades com choques compartilhados.
- A interface informa expressamente que não simula inadimplência, multas, mora ou renegociação.
- As medições de navegação são locais ao runner e incluem o protocolo CDP. O benchmark sintético de Python registra tempo e pico de alocações rastreadas separadamente, sem limites arbitrários nem alegação de ganho.

A validação da taxa sazonal é independente do piso monetário do principal, em alinhamento com a interface (taxas finitas de 0 a 100%). A primeira CI desta rodada identificou a rejeição anterior de taxas muito pequenas; o teste foi preservado e a validação corrigida.

## Terceira rodada: integridade e cargas máximas

- Exportações monetárias do crédito em JavaScript convertem a representação decimal de Number em centavos BigInt com HALF_UP; os valores derivados ainda usam ponto flutuante. A soma de parcelas arredondadas pode diferir do total não arredondado; não ajustar contratos automaticamente.
- CSV de mercado rejeita caracteres de controle/separadores de linha não previstos e Unicode inválido. JSON de fontes públicas rejeita chaves duplicadas; SGS valida tipos e IPCA rejeita meses repetidos mesmo quando sem índice.
- Revisão histórica compara produto, mercado, unidade, nível, frequência e semana compatíveis; registra divergências por série e ocorrências acima de 5%, apenas como sinal de revisão. Fontes que compartilham CONAB não são independentes.
- Benchmark inclui 20 atividades × 50 mil amostras. Testes de teclado e contraste básico de texto do corpo são automatizados em cinco páginas; não substituem avaliação de todos os elementos, leitores de tela ou testes físicos.

## Quarta rodada: fluxo de caixa decimal

- O fluxo de caixa web usa inteiros BigInt escalados pela precisão decimal das entradas e choques. O saldo, o mês mínimo e a insuficiência de reserva são calculados antes de arredondar; evita déficits residuais por ponto flutuante. Valores de entrada numéricos são interpretados pela representação decimal de Number; cobertura e proporções gráficas continuam aproximadas.
- Exibição monetária e CSV usam o mesmo arredondamento HALF_UP a partir dos valores exatos. Linhas arredondadas podem não somar ao total arredondado, pois o cálculo não arredonda antecipadamente.
- Testes incluem cancelamento exato, meio centavo negativo e valores elevados. A CI compara 303 orçamentos em dois cenários, campos monetários a centavos, mês mínimo e meses abaixo da reserva com Python Decimal.
- Tabelas largas do orçamento e dos saldos têm região rotulada e foco por teclado visível. Não constitui auditoria WCAG completa.

A simulação conjunta passa a armazenar os resultados em vetores compactos de números binários de 64 bits, mantendo gerador, ordem dos sorteios, fórmula e estatísticas. Um teste compara todas as estatísticas com o algoritmo anterior (listas) em quatro sementes. O ganho de memória deve ser verificado pelo benchmark, sem prometer aceleração.
