# Máquinas agrícolas: propriedade ou terceirização

A análise anual compara custos econômicos de executar o mesmo serviço
com máquina própria e serviço contratado. Inspiração conceitual:
[Iowa State University — Estimating Farm Machinery Costs](https://www.extension.iastate.edu/agdm/crops/html/a3-29.html)
e [Machinery Ownership Versus Custom Hire](https://www.extension.iastate.edu/agdm/crops/html/a3-33.html).
Modelo próprio simplificado, sem importar preços, coeficientes de desgaste
ou recomendações americanas.

## Capacidade de campo

Capacidade teórica (ha/h) = largura efetiva de trabalho (m) × velocidade
(km/h) / 10. Capacidade efetiva = capacidade teórica × eficiência de campo
(percentual / 100). Horas = área a trabalhar / capacidade efetiva.
A eficiência é hipótese do usuário e deve considerar manobras, paradas e
sobreposição. A análise cobre uma operação; some horas de operações
distintas quando adequado. Uma máquina de 4 m a 6 km/h com eficiência
75% tem capacidade efetiva de 1,8 ha/h; 180 ha exigem 100 horas.
Não é uma previsão de janelas climáticas ou de qualidade.

## Custo anual equivalente simplificado

- Depreciação linear: (valor atual ou de aquisição − residual) / vida
  econômica remanescente, em anos.
- Custo anual do capital: média simples do valor inicial e residual × taxa
  anual de capital. Use uma taxa coerente com a base de preços e a estrutura
  de capital; não acrescente juros de empréstimos novamente. Não é cálculo
  de recuperação de capital descontada nem prestação.
- Outros custos anuais fixos: seguro, abrigo, tributos pertinentes etc.
- Custo variável por hora: combustível (consumo × preço), reparos,
  lubrificação, trabalho e outros itens informados, sem duplicidade.
- Terceirização: preço por unidade de trabalho equivalente, expresso em
  reais por hora equivalente da máquina própria, mais custos fixos de
  mobilização/contratação. Se o prestador cobra por hectare, converta
  o preço para a mesma base usando a capacidade da máquina própria.
- Diferença: custo próprio − custo contratado. Negativa indica menor
  custo próprio sob as hipóteses, sem recomendar aquisição.
- Horas de igualdade = (fixo próprio − fixo contratado) /
  (variável contratado − variável próprio), quando existe solução
  não negativa e única. O caso de curvas idênticas é separado.
  Um cruzamento pode estar fora da capacidade disponível.

Exemplo fictício: máquina de R$ 300 mil, residual R$ 60 mil, 10 anos,
taxa de capital 8%, outros fixos R$ 10 mil, variável R$ 150/h,
terceirização R$ 250/h e mobilização R$ 2 mil. Para 500 horas anuais:

| Indicador | Valor |
|---|---:|
| Depreciação | R$ 24.000 |
| Capital | R$ 14.400 |
| Custo fixo próprio | R$ 48.400 |
| Custo próprio anual | R$ 123.400 |
| Custo contratado anual | R$ 127.000 |
| Horas de igualdade | 464 |
| Diferença próprio − contratado | −R$ 3.600 |

Para uma máquina existente, use valor atual, não custo histórico
irrecuperável. A análise de vender/manter um ativo exige avaliar custos
evitáveis, valor de venda, compromissos e fluxos incrementais. Uma escolha
de compra real também exige liquidez, prazo, financiamento, valor
residual, custos fiscais, risco de atraso e disponibilidade do prestador.
Use o módulo de investimentos para comparar fluxos descontados.
Não há valores padrão de mercado nem decisões automáticas.

## Python e terminal

```python
from agrofinbr import field_capacity, compare_machinery
print(field_capacity(4,6,75,180))
r = compare_machinery(300000,60000,10,8,500,
    annual_other_fixed_costs=10000, fuel_litres_per_hour=15,
    fuel_price_per_litre=6, repairs_per_hour=25, lubricants_per_hour=5,
    labor_per_hour=30, custom_cost_per_hour=250, custom_fixed_cost=2000,
    maximum_own_hours=700)
print(r.equal_cost_hours, r.difference_owned_minus_custom)
```

```bash
agrofinbr field-capacity 4 6 75 180
agrofinbr machinery 300000 60000 10 8 500 --annual-other-fixed-costs 10000 --fuel-litres-per-hour 15 --fuel-price-per-litre 6 --repairs-per-hour 25 --lubricants-per-hour 5 --labor-per-hour 30 --custom-cost-per-hour 250 --custom-fixed-cost 2000 --maximum-own-hours 700
```

Os cálculos usam Decimal e não enviam dados. Limites de entrada são
operacionais, não recomendações técnicas. [Abrir a calculadora no navegador](https://viniciusncorazza.github.io/agrofinbr/maquinas.html). A API usa Decimal; a página usa ponto flutuante e entradas até 1e12, sem transmissão. A CI verifica paridade de referência e interações no Chromium. A capacidade de campo e a comparação de custos são independentes; transfira manualmente as horas equivalentes.
