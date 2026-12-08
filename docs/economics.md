# Custos econômicos e orçamento parcial

Implementação independente, inspirada na [metodologia pública do Campo Futuro (CNA/Senar)](https://cnabrasil.org.br/projetos-e-programas/campo-futuro) e em [orçamento parcial (Iowa State University)](https://www.extension.iastate.edu/Agdm/livestock/html/b1-73.html). Não é uma planilha oficial, certificação, parceria ou reprodução de banco de dados.

## Camadas de custo

Todos os valores devem representar a mesma atividade, moeda e período. COE
inclui despesas operacionais e administrativas e juros do capital de giro,
sem duplicação. COT acrescenta depreciação e remuneração do gestor ainda não
incluída no COE. CT acrescenta oportunidade do capital fixo próprio, capital
de giro próprio e terra própria. Juros efetivamente pagos e aluguel pago
não devem ser computados novamente como oportunidade.

| Indicador | Fórmula |
|---|---|
| COE | Operacionais + administrativas + juros do capital de giro |
| COT | COE + depreciação + remuneração adicional do gestor |
| CT | COT + oportunidade dos recursos próprios |
| Margem bruta | Receita bruta − COE |
| Margem líquida | Receita bruta − COT |
| Lucro econômico | Receita bruta − CT |

Se a receita cobre COE, mas não COT, a atividade pode estar deixando de
remunerar o trabalho ou repor a capacidade produtiva. Se cobre COT mas não CT,
não cobre todos os custos de oportunidade escolhidos. Não são regras de
decisão automática. Margem bruta não equivale ao saldo de caixa: datas,
estoques, compras de ativos e amortização de principal exigem análise separada.

## Exemplo fictício

```python
from agrofinbr import economic_budget, straight_line_depreciation, capital_opportunity_cost

dep = straight_line_depreciation(200000, 20000, 10)
fixed = capital_opportunity_cost(300000, 6)
r = economic_budget(100000, 70000, depreciation=dep,
                    management_remuneration=12000,
                    own_fixed_capital_opportunity=fixed,
                    land_opportunity=10000)
print(r.coe, r.cot, r.ct, r.economic_profit)
```

Depreciação de R$ 18.000, COE de R$ 70.000, COT de R$ 100.000, CT de
R$ 128.000 e resultado econômico de −R$ 28.000. A margem bruta é positiva
(R$ 30.000), mas o resultado econômico é negativo.

Depreciação linear = (valor do bem − residual) × fração anual / vida útil
em anos. Para bens usados, informe base e vida remanescentes; não deprecie
terra e não conte a aquisição integral como custo do período junto da
depreciação. A ferramenta não calcula depreciação fiscal. O custo de
oportunidade é calculado sobre o capital próprio médio informado,
com taxa anual escolhida pelo usuário e proporcionalidade simples, não
composta. A oportunidade da terra pode ser estimada pelo arrendamento
alternativo comparável; o valor é informado pelo usuário. Não há taxas ou
preços atuais sugeridos automaticamente. Para um ativo compartilhado,
informe apenas a parcela atribuível à atividade. Se a unidade de produto
não for homogênea, omita quantidade; sem quantidade positiva, custo
unitário é indefinido. Receita zero implica margem percentual indefinida.

## Orçamento parcial

```python
from agrofinbr import partial_budget
r = partial_budget(added_revenue=20000, reduced_costs=10000,
                   added_costs=18000, lost_revenue=5000)
print(r.incremental_result)  # 7000
```

Resultado incremental = receitas adicionais + custos evitados − custos
adicionais − receitas perdidas. Compare a mudança com a situação atual,
incluindo apenas diferenças. Use base econômica consistente (inclua
custos não monetários pertinentes), sem duplicar itens. Para projetos
com vários períodos, use VPL e fluxos de caixa em vez de somar
resultados econômicos e investimentos sem desconto.

## Terminal

```bash
agrofinbr economics 100000 70000 --depreciation 18000 --management-remuneration 12000 --own-fixed-capital-opportunity 18000 --land-opportunity 10000
agrofinbr partial-budget 20000 10000 18000 5000
agrofinbr depreciation 200000 20000 10 --period-years .5
agrofinbr capital-cost 300000 6
```

A API usa Decimal. Os exemplos não contêm registros reais, não acessam
rede nem gravam arquivos. Os limites numéricos são de proteção operacional,
não limites de enquadramento econômico.

## Interface web

[Abrir calculadora de custos](https://viniciusncorazza.github.io/agrofinbr/custos.html). A página usa ponto flutuante, limita entradas a 1e12 e mantém os dados no navegador. Os auxiliares de depreciação e remuneração do capital não alteram automaticamente o orçamento; transfira manualmente apenas a parcela pertinente. A CI compara o caso de referência com Python, testa validações e verifica renderização inicial em Chromium.

O teste de interação no Chromium também altera receita, verifica a rejeição de entradas negativas, restaura o exemplo e confere a separação entre o auxiliar de depreciação e os valores do orçamento.
