# Sensibilidade e cenários agrofinanceiros

Este módulo responde a uma pergunta: como o resultado operacional de uma atividade rural muda se quantidade, preço e custos mudarem? Não estima probabilidade nem prevê o mercado. Todos os valores a seguir são fictícios.

## Exemplo executável

```bash
python -m pip install .
agrofinbr stress 1000 120 75 20000
agrofinbr stress 1000 120 75 20000 --html > cenarios.html
```

Abra o HTML localmente no navegador. Ele inclui gráfico de resultados, premissas, custos, receitas, margens e ponto de equilíbrio. Não utiliza recursos externos, rastreamento ou JavaScript.

| Cenário padrão | Quantidade | Preço | Custo variável unitário | Custo fixo |
|---|---:|---:|---:|---:|
| Base | 0% | 0% | 0% | 0% |
| Preço menor | 0% | -15% | 0% | 0% |
| Custos maiores | 0% | 0% | +15% | 0% |
| Choque combinado | -20% | -15% | +15% | +5% |
| Cenário favorável | +10% | +10% | -5% | 0% |

Os percentuais são hipóteses didáticas, não estatísticas estimadas. Cada linha parte das mesmas premissas iniciais.

## Cenários personalizados

```python
from agrofinbr import Scenario, stress_test, scenario_html

rows = stress_test(1000, 120, 75, 20000, [
    Scenario("Seca", quantity_change_pct=-25, variable_cost_change_pct=10),
    Scenario("Preço reduzido", price_change_pct=-20),
])
for row in rows:
    print(row.scenario.name, row.budget.operating_result, row.change_from_base)

with open("meu_relatorio.html", "w", encoding="utf-8") as file:
    file.write(scenario_html(rows))
```

Use uma moeda e unidade de quantidade consistentes. Custos não informados não são estimados. Não inclua dados confidenciais em relatórios que pretenda publicar. Alterações abaixo de -100% são inválidas; zero de receita torna a margem indefinida.

O gráfico usa uma escala comum, centrada no zero. O resultado de cada cenário é receita menos custos variáveis totais e fixos; a diferença é calculada em relação ao cenário base. Valores apresentados são arredondados a duas casas, sem arredondamento intermediário deliberado.
