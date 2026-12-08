# Planejamento de recursos e uso da terra

## Otimização linear exata

A versão 0.12.0 em desenvolvimento otimiza uma margem de contribuição em
um período, com até oito atividades e oito recursos. O modelo é uma
implementação independente de programação linear contínua; não é um
substituto geral de [SciPy/HiGHS](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.linprog.html)
ou [Pyomo](https://github.com/Pyomo/pyomo).

Maximiza a soma de contribuição marginal em BRL por unidade multiplicada
pela quantidade da atividade, sujeita a recursos compartilhados não
negativos, mínimos e máximos individuais finitos. Exemplo de unidade:
hectares, com coeficientes de hectares, reais de capital e horas por hectare.
Não use receitas brutas como margens nem misture períodos; inclua os
custos variáveis pertinentes. A margem otimizada não é lucro contábil
ou econômico total: custos fixos comuns, investimentos, risco e outras
restrições devem ser analisados separadamente.

O simplex usa frações racionais exatas e regra de Bland. Mínimos são
subtraídos das capacidades, e o limite superior de cada atividade
garante uma região limitada. Se os mínimos excedem algum recurso, o
resultado é infeasible_minimum, com déficits e sem alocação. Se o limite
de iterações for alcançado, gera erro, sem apresentar um ótimo não
certificado. A solução é checada por viabilidade primal, dual e igualdade
exata de objetivos. Um preço-sombra é um multiplicador dual de uma
capacidade; é uma informação marginal do modelo local, não cotação ou
garantia de ganhos ao ampliar recursos. Soluções ótimas podem não ser
únicas e multiplicadores também podem variar.

### Exemplo fictício

```python
from agrofinbr import PlanActivity, ResourceLimit, optimize_farm_plan
r = optimize_farm_plan([
    PlanActivity("a",1200,100,[1,2000,3]),
    PlanActivity("b",800,100,[1,1000,5])
], [ResourceLimit("terra",100),ResourceLimit("capital",120000),
    ResourceLimit("trabalho",450)])
print(r.objective_value)  # 612000/7
for a in r.allocations:
    print(a.code, a.units)
```

A = 150/7 ha, B = 540/7 ha, margem de contribuição máxima condicional
de 612000/7 reais (aproximadamente 87.428,57). Capital e trabalho
totalmente utilizados; terra restante = 10/7 ha. O resultado exato é
Fraction em Python e string de fração no JSON. Não arredonde áreas
para executar o plano sem revalidar restrições. Atividades indivisíveis,
rotação de culturas, custos fixos de ativação, rendimento variável,
regras de financiamento e risco conjunto exigem modelos diferentes.

Para o terminal, salve em UTF-8 o JSON:

```json
{"activities":[
 {"code":"a","contribution_per_unit":1200,"maximum_units":100,"requirements":[1,2000,3]},
 {"code":"b","contribution_per_unit":800,"maximum_units":100,"requirements":[1,1000,5]}],
 "resources":[{"code":"terra","capacity":100},{"code":"capital","capacity":120000},{"code":"trabalho","capacity":450}]}
```

`agrofinbr optimize-plan plano.json`. Campo opcional minimum_units.
A ordem dos coeficientes precisa corresponder à ordem dos recursos.
Valores de entrada até 1e9 em magnitude e seis casas decimais; somente
contribuições podem ser negativas. JSON até 128 KiB, campos fixos.
Nenhum dado privado é transmitido. Testes incluem comparação com uma
enumeração geométrica independente de vértices em 100 problemas pequenos.
Isso não mede desempenho ou equivalência geral com HiGHS.

## Uso econômico da terra

Inspirado nas ferramentas públicas da [University of Minnesota](https://extension.umn.edu/agriculture/farm-operations-and-systems/agricultural-business-management/farmland-rent-and-economics)
e [Iowa State University](https://www.extension.iastate.edu/Agdm/wholefarm/html/c2-01.html).
Compara pagamentos econômicos pelo uso de terra no mesmo período,
do ponto de vista do operador que suporta todos os demais custos.
Não classifica contratos como arrendamento ou parceria no direito brasileiro,
não sugere cláusulas, não estima preço de mercado e não modela repartição de
custos, exigibilidades, tributos ou risco de contraparte.

- cash: valor fixo em reais por hectare.
- product_units: unidades fixas de produto por hectare, avaliadas ao
  preço hipotético usado no cenário, apenas como equivalência econômica.
- revenue_share: percentual da receita bruta.
- Limite econômico para pagamento = produtividade × preço − demais custos
  por hectare − resultado-alvo. Se negativo, nenhuma remuneração não
  negativa pela terra atende ao alvo; o déficit é informado separadamente.
- Produtividade de equilíbrio cobre custos e pagamento, não o resultado-alvo.
  Se o denominador é zero, o valor é indefinido. Para pagamentos fixos
  em unidades, o modelo avalia o valor monetário mesmo que as unidades
  excedam a produção; não presume entrega física.

```bash
agrofinbr land-payments 100 60 150 6000 --target-per-ha 500 --offer fixo cash 1800 --offer unidades product_units 12 --offer receita revenue_share 20
```

Exemplo fictício: 100 ha, 60 unidades/ha, R$ 150/unidade, demais custos
R$ 6.000/ha, alvo R$ 500/ha. Limite de pagamento R$ 2.500/ha.
Os três pagamentos acima equivalem a R$ 1.800/ha no cenário base;
o resultado do operador é R$ 120.000 no total. No cenário de 45 unidades/ha
e preço R$ 120, os resultados por hectare tornam-se −R$ 2.400, −R$ 2.040 e
−R$ 1.680, respectivamente. Não são estimativas de rentabilidade futura.

## Interface local e verificação independente

[Abrir painel de planejamento](https://viniciusncorazza.github.io/agrofinbr/planejamento.html). No navegador, o modelo tem duas atividades e três recursos, solucionado por enumeração exata das interseções das restrições, em BigInt racional. Python usa simplex e suporta até oito atividades e oito recursos. A CI confronta o objetivo ou déficits exatos em 100 problemas gerados com semente fixa e testa a exportação local JSON para a CLI. A interface também permite comparar os três pagamentos pelo uso da terra em dois cenários. A apresentação arredonda, mas a viabilidade da otimização é verificada sem arredondamento; a exportação contém as premissas, não áreas arredondadas. Use até seis casas decimais e valores de entrada de até 1e9 na interface. Não são incluídos preços regionais automáticos, cláusulas contratuais ou regras de crédito.
