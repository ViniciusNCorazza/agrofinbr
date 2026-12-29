# Risco produtivo e econômico — Monte Carlo

Exemplo didático de orçamento de uma atividade em
um período. Quantidade vendida, preço, custo variável por unidade e custo fixo
são representados por distribuições triangulares (mínimo, moda, máximo).
Os valores dos exemplos são fictícios, não cotações, estimativas agronômicas,
recomendações ou uma distribuição calibrada para uma propriedade.

[Simulador no navegador](https://viniciusncorazza.github.io/agrofinbr/risco.html): comparação dos dois sistemas e exportação CSV de premissas e indicadores, sem transmitir dados. Usa o mesmo algoritmo de sorteios e ordem de operações; pequenas diferenças numéricas são possíveis entre os ambientes.

## Simulação rápida de preço e empate decimal

[Simular](risco.html) com quantidade, custo total e três preços. A mantém
o preço central e B usa as três hipóteses. O custo total entra uma vez
como fixo porque o volume não muda. Confira a classificação se passar a
variar a quantidade no modo completo. O formulário detalhado e o CSV
mostram todas as premissas, inclusive 10.000 cenários e semente 42.

Faixas totalmente fixas usam a representação decimal curta das entradas
numéricas já validadas. Python usa frações e o navegador usa inteiros em
base dez. Calcula-se uma vez, sem tolerância artificial perto de zero.
O mesmo vale para a diferença entre dois sistemas fixos e o custo comum
na carteira totalmente fixa. Resumos continuam em ponto flutuante.
O número solicitado de cenários idênticos é preservado no relatório.
Para faixas mistas, os sorteios mantêm a ordem anterior. As distribuições
não degeneradas, a representação original em binary64 e os resultados
fora de sua faixa de representação continuam sujeitos à precisão numérica.

## API e CLI

```python
from agrofinbr import Triangular, RiskAssumptions, simulate_risk

a = RiskAssumptions(Triangular(800, 1000, 1200), Triangular(90, 120, 150),
                    Triangular(65, 75, 95), Triangular(18000, 20000, 24000), -.3)
r = simulate_risk(a, samples=10000, seed=42)
print(r.summary)
```

```bash
agrofinbr risk --quantity 800 1000 1200 --price 90 120 150 --variable-cost 65 75 95 --fixed-cost 18000 20000 24000 --coupling -0.3 --samples 10000 --seed 42
```

As distribuições aceitam valores finitos e não negativos, mínimo <= moda <= máximo.
Se todos os três valores são iguais, a entrada é determinística. A distribuição
triangular é limitada por construção: eventos fora das faixas não são simulados.

## Dependência entre preço e quantidade

A opção coupling, entre -1 e 1, é uma hipótese de associação de postos, não
uma estimativa de correlação de Pearson. Para cada iteração, são gerados cinco
uniformes: quantidade, preço independente, seleção de dependência, custo
variável e custo fixo. Com probabilidade abs(coupling), substitui-se o uniforme
de preço pelo de quantidade (sinal positivo) ou pelo complementar 1-u (negativo);
no restante, mantém-se independente. As marginais triangulares são preservadas
no modelo ideal contínuo, e a associação de postos é a da mistura proposta.
Os custos são independentes entre si e dos demais insumos. Esta estrutura
simples não captura dependências conjuntas complexas, caudas extremas,
autocorrelação, seguros, clima espacial ou choques macroeconômicos.

O resultado operacional por sorteio é quantidade × (preço − custo variável)
− custo fixo. Não há custos, impostos, financiamentos, valor residual ou receitas
adicionais implícitos. O custo fixo deve cobrir os itens que não variam com
a quantidade e não deve duplicar os custos unitários.

## Interpretação

- P5, mediana (P50), P95: quantis empíricos dos resultados, por interpolação
  linear no índice (n−1)p, não intervalo de confiança.
- Média dos piores 5%: média dos ceil(n/20) menores resultados observados.
  Trata-se de medida descritiva de cauda inferior, não perda máxima garantida.
- Fração negativa: proporção de resultados estritamente negativos; zero é
  contado separadamente.
- Desvio-padrão amostral e erro-padrão de Monte Carlo da média: medidas
  numéricas condicionadas ao modelo. O erro-padrão não mede erro das
  premissas, risco de modelo ou incerteza sobre o mundo real.
- A semente inteira de 1 a 4294967295 permite reproduzir a sequência
  pseudoaleatória xorshift32-v1 (cinco sorteios por cenário, 100 a 50.000
  iterações). O gerador é didático, não criptográfico, e tem estado limitado.
  Os cálculos de simulação usam ponto flutuante; valores muito próximos
  de zero ou de um limite podem depender da precisão numérica.

## Comparação de sistemas

`compare_risks(a, b, samples=10000, seed=42)` usa os mesmos sorteios de
postos nos dois sistemas e resume B menos A. Dessa forma, a comparação
isolará mudanças de premissas sob a hipótese explícita de choques comuns.
A fração positiva da diferença é a frequência simulada em que B supera A,
não uma probabilidade empírica de superioridade. Compare mesma moeda, período,
escala de decisão e escopo de custos. A biblioteca não decide qual sistema
deve ser adotado. Consulte [exemplo reproduzível](../examples/risk_comparison.py).

## Referências conceituais

- [AgRisk Library — Adapting Budgets to Incorporate Risk](https://agrisk.umn.edu/Conferences/Presentation/adapting_budgets_to_incorporate_risk).
- [Walters & Preston — Net income risk, crop insurance and hedging](https://ideas.repec.org/a/eme/afrpps/afr-05-2017-0036.html).
- [Texas A&M — FARMSIM](https://blackland.tamu.edu/models/farmsim/).

O AgroFinBR implementa um modelo próprio, deliberadamente menor que simuladores
agropecuários especializados. As referências motivam a análise de risco,
não certificam este código nem suas hipóteses. Não há dados privados,
rede, telemetria ou calibração automática nesta funcionalidade.

A rotina `scripts/check_risk_parity.py` confronta os 36 indicadores do exemplo pareado em Python e JavaScript, com tolerância numérica explícita e metadados da execução. Os testes analíticos separados verificam resultados determinísticos, média e variância triangulares e dependência extrema de postos.
