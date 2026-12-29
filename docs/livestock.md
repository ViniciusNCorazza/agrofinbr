# Pecuária de corte e leite — indicadores e orçamento

## O que mudou na produção de leite?

Abra o [Brasil no Painel](painel.html#ppm-leite-1-2025) e use
**Comparar 2024 e 2025**. O volume de leite cresceu 2,69% e a
quantidade de vacas ordenhadas diminuiu 2,75%. A média passou de
2.366,26 para 2.498,69 litros por vaca no ano, alta de 5,60%.

O [quadro e o relatório](regional.md#comparar-o-leite-por-vaca-em-dois-anos)
mostram as médias dos dois anos e as contagens usadas em cada cálculo.
Não use o indicador como produção diária por vaca em lactação nem como
volume vendido. Mudanças na composição do rebanho podem afetar a média.

## Leite por vaca ordenhada · 2026-12-17

No [plano](projeto.html#guiado), escolha **Leite**, abra **Preço da Conab
e produção de leite** e depois **Litros por vaca ordenhada no ano**.
Sem estado escolhido, aparece o Brasil. Escolha o estado do preço para
comparar a UF ao Brasil no mesmo ano. Se o novo local não tem o ano
anterior, um aviso identifica a mudança para o último ano disponível.

Abra **Conferir no Painel** em outra aba para ver o mesmo ano, o
histórico e os dados usados no cálculo. A partir de 1995 a ficha inclui
o valor da produção em mil reais nominais e a média em R$/L. Para
comparar poder de compra, escolha **Valor por litro (R$)** no Painel.

Divida a produção anual em mil litros × 1.000 pelo número de vacas
ordenhadas.
O total do Brasil usa os agregados do país. O cálculo conserva a precisão
até o arredondamento final de 0,01 L, com empate para cima.

A PPM não identifica os litros vendidos, dias de lactação, quantidade
média de vacas em lactação, sistema alimentar ou perdas da fazenda.
O indicador serve para contextualizar a escala. Não preenche volume
de venda nem receita. Anos sem denominador positivo ou sem observação
numérica ficam fora da comparação. Veja as [fontes](regional.md).

### Comparar a produção da fazenda com a região

No [Painel](painel.html#ppm-leite-31-2025), escolha **Leite** e **Litros
por vaca no ano**. Em **Consultar um ano e comparar minha produtividade**,
informe a produção completa, inclusive consumo e outros destinos na fazenda,
e o número de vacas ordenhadas no ano, contando cada uma uma vez. Use o
mesmo ano de referência. Escolha **Comparar**.

Exemplo fictício para Minas Gerais em 2025. Com 100.000 L produzidos e
40 vacas ordenhadas, a média é 2.500 L/vaca. O IBGE informa 10.070.127 mil
litros e 2.963.271 vacas, equivalentes a 3.398,31 L/vaca. A diferença
da fazenda é −898,31 L/vaca ou −26,43% da referência. O cálculo usa
as duas razões sem arredondamento intermediário. A diferença pode depender
da composição do rebanho, do sistema de produção e dos dias de lactação.

A tabela e o CSV incluem os dois agregados públicos e o indicador. Os
valores da fazenda aparecem na comparação local e na impressão se a seção
estiver aberta. Não vão no CSV. Edite qualquer campo para limpar o resultado.

## Quanto posso gastar com alimentação?

No orçamento de corte, some a alimentação do ciclo ao resultado líquido
das deduções e demais custos para encontrar o teto de gasto. Divida o
teto pelos animais-dia efetivos, incluindo a exposição dos não vendidos.
No leite, use litros vendidos e mantenha as demais receitas. No modo
detalhado o limite usa lucro econômico após CT. O caixa usa COE.

Com produção, preços e outros gastos fixos, o resultado simulado é
o original menos o gasto alimentar vezes a variação percentual dividida
por 100. Com gasto positivo, a variação de equilíbrio é 100 × resultado
original ÷ alimentação. Um teto negativo significa déficit mesmo com
alimentação gratuita. Sem denominador positivo o indicador unitário
fica ausente. A simulação não muda o desempenho zootécnico nem o caixa.

### Quanto cobrar por litro ou arroba?

Em [Pecuária](pecuaria.html), os indicadores de preço mínimo mostram
o menor valor em centavos suficiente para cobrir a camada de custo
escolhida. No corte, as deduções reduzem a receita disponível por arroba.
No leite, as outras receitas reduzem o montante a cobrir com a venda.
Os tetos de alimentação são arredondados para baixo, inclusive por
animal-dia ou litro vendido. O limite por unidade pode deixar uma sobra
no orçamento total. Nenhum teto constitui recomendação de dieta.

No exemplo detalhado, R$ 61.000 de custo total menos R$ 2.000 de outras
receitas deixam R$ 59.000 para 29.000 litros. A R$ 2,03 faltariam R$ 130.
O mínimo é R$ 2,04. Com alimentação 10% mais cara, o custo sobe R$ 3.000
e o mínimo passa a R$ 2,14. Para verificar o efeito no caixa com as
demais atividades use a [simulação do guia](project.md#simular-alta-da-alimentação).
O guia usa desembolsos próprios. O leite detalhado também inclui depreciação,
gestão imputada e oportunidade no custo total. Não copie esses valores
para o caixa como se fossem pagamentos.

## Transferência para o Projeto

Com o mês inicial explícito, “Baixar atividade datada” gera um JSON do
calendário confirmado em reais. [Confira os meses e o efeito na reserva](project.md)
antes de aplicar. As origens de corte, leite rápido e leite detalhado são
distintas. Não inclua o mesmo leite nos dois modos.

Em [Levar ao caixa](pecuaria.html#pec-caixa), escolha um único orçamento.
O corte separa venda líquida de deduções, aquisição de animais e outros
custos do lote. O leite rápido usa receitas e custo do período. O detalhado
usa receitas totais e COE, excluindo depreciação, gestão imputada e custo
de oportunidade. Não some os dois modos do leite para o mesmo período.

Confira cada valor em reais antes de definir os meses. As estimativas usam
os valores arredondados para exibição de cada grupo separadamente. Retire
custos sem pagamento e valores já incluídos em outras contas. O calendário
não infere datas pelos dias de produção nem repete o período automaticamente.
Distribuímos os centavos de cada total entre os meses selecionados, dando um
centavo adicional aos primeiros meses até esgotar o resto. O CSV usa o mesmo
contrato da Safra, com mês 1 relativo ao início do exercício. Alterar a origem
invalida o calendário. [Passos no Projeto](project.md).

Disponível no pacote publicado 0.5.0. Os valores dos exemplos são **hipotéticos**, não cotações, metas de desempenho ou recomendações nutricionais. A API trabalha com Decimal e não exige internet.

[Experimente a calculadora de corte e leite no navegador](https://viniciusncorazza.github.io/agrofinbr/pecuaria.html). A demonstração usa números de ponto flutuante e foi comparada com exemplos e validações da API Python; não transmite dados digitados.

## Corte: terminação de um lote

```python
from agrofinbr import feedlot_budget

b = feedlot_budget(
    heads_placed=100, heads_sold=99, days=100,
    initial_weight_kg=360, daily_gain_kg="1.5", carcass_yield_pct=55,
    purchase_price_per_head=3000, feed_cost_per_head_day=12,
    other_cost_per_head_day=2, other_lot_cost=10000,
    sale_price_per_arroba=280, sale_deduction_pct=1,
    animal_days=9950,
)
print(b.operating_result)  # 63880.36
print(b.arrobas_sold)      # 1851.3
```

- Peso vivo final estimado = peso inicial + GMD × dias.
- Peso de carcaça por animal vendido = peso vivo final × rendimento de carcaça (% / 100).
- Arrobas vendidas = peso de carcaça × cabeças vendidas / 15 kg. Não confundir com arrobas de ganho em peso vivo.
- Custos = aquisição de todas as cabeças + custos diários × animal-dias + demais custos do lote.
- Receita líquida = arrobas vendidas × preço bruto × (1 − deduções percentuais / 100).
- Resultado = receita líquida − custos informados.
- Preço bruto de equilíbrio = custos / [arrobas vendidas × (1 − deduções percentuais / 100)], quando definido.

A diferença entre animais alojados e vendidos é tratada como perda sem receita residual; não é necessariamente uma taxa de mortalidade observada. O modelo assume vendas ao final do mesmo ciclo e desempenho médio dos animais vendidos. Os animal-dias representam a soma dos dias de permanência de todos os animais; se omitidos, a estimativa conservadora cobra o ciclo inteiro de todos os animais alojados. Informe custos adicionais como transporte, juros ou depreciação quando pertinentes, sem dupla contagem. A dedução de venda é um percentual informado pelo usuário, não uma alíquota legal calculada automaticamente. O custo por arroba vendida inclui aquisição e demais custos informados; não representa custo da arroba incremental produzida.

## Leite: orçamento de um período

```python
from agrofinbr import dairy_budget

m = dairy_budget(
    days=30, average_lactating_cows=50,
    liters_produced=30000, liters_sold=29000, milk_price_per_liter="2.50",
    feed_cost=30000, other_cost=12000, fixed_cost=15000, other_revenue=2000,
)
print(m.liters_produced_per_cow_day)  # 20
print(m.operating_result)            # 17500.00
```

A produtividade divide litros produzidos pela média de vacas em lactação × dias. Receitas e custos são totais do período. O custo por litro vendido usa litros comercializados, não produzidos. A receita de outras atividades deve ser atribuível à atividade leiteira no mesmo período. O preço de equilíbrio do leite é o custo não coberto por outras receitas, dividido pelos litros vendidos, limitado inferiormente a zero. O modelo supõe ausência de variação de estoque de leite ou compras de leite de terceiros. Denominadores nulos retornam None (null em JSON).

## Terminal

```bash
agrofinbr feedlot 100 99 100 360 1.5 55 3000 12 2 10000 280 --sale-deduction-pct 1 --animal-days 9950
agrofinbr dairy 30 50 30000 29000 2.50 30000 12000 15000 --other-revenue 2000
```

## Referências conceituais

- [Embrapa — Impacto da alimentação de bovinos de corte terminados em confinamento: variáveis médias e marginais](https://www.embrapa.br/busca-de-publicacoes/-/publicacao/1137333/impacto-da-alimentacao-de-bovinos-de-corte-terminados-em-confinamento-variaveis-medias-e-marginais) (2021).
- [Embrapa — Indicadores de desempenho da propriedade leiteira](https://www.atermaisdigital.cnptia.embrapa.br/web/bovino-de-leite/indicadores-de-desempenho).

Essas referências orientam a seleção de indicadores; a biblioteca implementa um modelo simplificado próprio, não uma metodologia oficial da Embrapa. O resultado considera apenas custos e receitas informados. Não equivale necessariamente a lucro líquido, não é previsão de desempenho biológico nem recomendação financeira. Valide premissas com profissionais e registros da atividade.
