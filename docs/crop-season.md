# Orçamento de safra por hectare

## Da margem ao caixa em uma página

Em [Safra](safra.html), confira área, unidade, quantidade para venda, preço
e despesa operacional por hectare. O campo de custo pode ser substituído
por sete grupos. A primeira margem é receita menos COE. Abra os custos
adicionais para conferir trabalho, depreciação e oportunidade antes de usar
o lucro econômico. Revise também os choques do exemplo.

“Usar estes valores no fluxo de caixa” transfere receita e COE da base,
arredondados para centavos. Ajuste os totais para regime de caixa e revise
os meses. Editar a safra limpa as estimativas vinculadas. Valores que você
substituiu no calendário permanecem independentes. Exclua juros duplicados.

Informe caixa inicial e reserva, inclusive zero se for o caso. O crédito
opcional entra no mês 1 e vence de uma só vez no fim do mês escolhido,
com taxa anual efetiva e capitalização pelo prazo em meses dividido por 12.
O pagamento é arredondado ao centavo. Não inclui tarifas, seguro ou tributos.
O saldo soma entradas e liberações e deduz gastos e serviço da dívida.
O menor saldo inclui a abertura. Movimentos dentro do mês podem exigir mais caixa.

O relatório de 12 meses pode ser impresso. O CSV só guarda a atividade.
Ao informar o mês inicial, é possível baixar só a [atividade datada](project.md)
para somar a uma fazenda existente. Esse arquivo exclui dívida, abertura e reserva.
O JSON do **projeto completo** abre em [Projeto](projeto.html#arquivos)
com a dívida separada, sem os parâmetros agronômicos e sem aplicar os
choques econômicos da safra. O estresse geral do projeto inicia em 0%.
Para várias parcelas, use [Crédito sazonal](investimentos.html#credito-sazonal).

## Método

Desde a versão 0.13.0, o programa oferece uma entrada de orçamento familiar
para o produtor, em área, produtividade comercializável, preço e custos
por hectare. A implementação é própria e segue conceitos públicos de
[Campo Futuro](https://cnabrasil.org.br/projetos-e-programas/campo-futuro)
e [Ag Decision Maker](https://www.extension.iastate.edu/AGDm/decisiontools.html).
Não é ferramenta oficial ou certificada.

A unidade de venda é escolhida pelo usuário: por exemplo, saca de 60 kg
para grãos, kg ou tonelada. Use a mesma unidade no preço e na produtividade.
Informe a produção esperada **para venda** por hectare, já excluindo perdas,
consumo próprio e estoque não vendido. O modelo simplificado considera
uma cultura, receita de venda de um único produto e um ciclo produtivo.

- COE: despesas operacionais efetivas da safra. No modo detalhado web:
  sementes/mudas, fertilizantes/corretivos, defensivos, operações e mão
  de obra, logística/comercialização, terra arrendada paga e demais custos.
  Inclua tributos, juros e outras despesas pertinentes uma única vez.
- Acréscimo COT: depreciação e remuneração do gestor/trabalho familiar
  ainda não incluídas no COE, atribuídas à safra.
- Acréscimo CT: oportunidade dos recursos próprios, sem duplicar aluguel
  ou remuneração de capital já contabilizados.

Receita/ha = produtividade comercializável × preço. Os resultados para cada
camada são calculados por hectare, por unidade vendida (custo) e no total
da área. O custo por unidade é o preço de equilíbrio com a produção
informada; produtividade de equilíbrio = custo/ha ÷ preço. Ambos mantêm
o custo/ha constante. Valores indefinidos aparecem como travessão.
O modelo não calcula despesas que variam automaticamente com a quantidade
vendida: para elas, recalcule o custo/ha de cada cenário ou use o orçamento
genérico. Em uma quebra de safra, despesas já assumidas não desaparecem
automaticamente. Não confunda margem sobre COE com caixa disponível.

Exemplo fictício: 100 ha, 60 sacas comercializáveis/ha, R$150/saca, COE
R$5.000/ha, acréscimo COT R$500/ha, acréscimo CT R$1.000/ha.

| Indicador | Base | Estresse (-20% produção, -10% preço, +10% COE) |
|---|---:|---:|
| Receita/ha | 9.000 | 6.480 |
| CT/ha | 6.500 | 7.000 |
| Lucro econômico total | 250.000 | -52.000 |
| Produtividade de equilíbrio CT (sacas/ha) | 43,33 | 51,85 |
| Preço de equilíbrio CT (R$/saca) | 108,33 | 145,83 |

Os exemplos não são cotações de mercado ou estimativas regionais.
A leitura das camadas apenas informa quais custos a receita cobre;
não determina a continuidade da atividade ou aprovação de crédito.
Não estima impostos, seguros, estoques, dívida ou preços automaticamente.
Para planejamento de recebimentos e pagamentos, use liquidez sazonal.

```bash
agrofinbr crop-season 100 60 150 5000 --cot-additions-per-ha 500 --ct-additions-per-ha 1000
```

A API Python usa Decimal e aceita valores não negativos até 1e9, área
positiva, choques entre -100% e 1000%. A interface tem os mesmos limites,
usa frações racionais para cálculos com entradas de até seis casas decimais e ponto flutuante apenas para apresentação/CSV. Não envia entradas a serviços.

[Abrir a calculadora](https://viniciusncorazza.github.io/agrofinbr/safra.html). Os modos rápido e detalhado são independentes: só o COE do modo selecionado entra na soma. A unidade de venda altera o rótulo, não converte preço ou produtividade. O CSV exporta resultados por camada em ambos os cenários, com unidade, área, preço e produção; não é um arquivo de restauração de entradas. A CI verifica paridade Python/JavaScript, troca de modo, vírgula decimal, rejeição, restauração e download em Chromium.
