# Indicadores práticos de pecuária, máquinas e crédito sazonal

Versão 0.14.0 em desenvolvimento. Todos os exemplos são fictícios.

## Terminação

Custo por arroba vendida inclui compra dos animais, despesas do ciclo e
demais custos informados. O custo de ganho exclui a compra, mas inclui as
despesas pós-compra de todo o lote (inclusive de animais não vendidos).
O denominador é ganho de peso vivo dos animais vendidos; não é ganho de
todo o rebanho. Com rendimento inicial de carcaça explicitamente estimado,
calcula-se também o acréscimo estimado de carcaça desses animais dividido
por 15 kg por arroba. Não se presume equivalência entre peso vivo e carcaça.
Denominador não positivo torna o custo indefinido. A perda de capital de
animais não vendidos permanece no orçamento total, não no custo de ganho.

## Leite

A [Embrapa](https://www.atermaisdigital.cnptia.embrapa.br/web/bovino-de-leite/custos-de-producao)
destaca grupos de despesas como alimentação, mão de obra, sanidade,
reprodução, energia e depreciação. O modelo independente separa COE,
COT e CT no período. Informe todas as despesas uma vez e custos de
oportunidade somente de recursos próprios. Inclua outras receitas da
mesma atividade e período. Custo por litro produzido e por litro vendido
são razões do custo integral da atividade, sem rateio entre coprodutos.
O preço de equilíbrio desconta outras receitas e é limitado a zero.
Não confunda preço de equilíbrio com custo bruto unitário. Os indicadores
não constituem recomendações nutricionais ou dados de mercado.

## Máquinas

Preço de serviço em R$/ha × capacidade efetiva própria em ha/h =
R$/hora equivalente. Use a mesma operação e qualidade de serviço, e
não confunda horas equivalentes com horas de relógio do contratado.
Some custos fixos de mobilização separadamente.

## Crédito sazonal

O [Banco Central](https://www.bcb.gov.br/meubc/faqs/p/pagamento-do-credito-rural)
orienta que a periodicidade de pagamento considere a capacidade de
pagamento e as épocas de rendimentos da atividade. O nosso simulador
é apenas um modelo matemático, não uma simulação contratual ou produto
bancário. Taxa efetiva anual hipotética, um desembolso no instante zero,
amortização de principal igual em parcelas regulares mensais, trimestrais,
semestrais ou anuais. Primeiro mês de amortização configurável de 1 a 60.
Na carência inicial, juros compostos até o primeiro pagamento ou juros
pagos mensalmente antes dele. Após a primeira amortização, juros pagos
nas datas de amortização. Para um intervalo de m meses, juros =
saldo principal × [(1 + taxa anual)^ (m/12) − 1]. Não há juros diários,
CET, tarifas, IOF, seguro, indexação, subsídio, elegibilidade ou regras
específicas do Plano Safra. Cronograma relativo, sem datas de calendário.
Valores antes do arredondamento monetário contratual.

Exemplo: R$120.000, 10% efetivos ao ano, primeira amortização no mês 12,
três amortizações anuais. Parcelas de R$52.000, R$48.000 e R$44.000.
Total R$144.000. Não é taxa de mercado. Para analisar disponibilidade
de caixa, inclua as parcelas previstas e demais obrigações no fluxo
mensal, evitando duplicidade. Confira o contrato real.

```bash
agrofinbr seasonal-credit 120000 10 12 12 3
```

A biblioteca usa Decimal. Para indicadores de balanço, veja
[propriedade integrada](whole-farm.md); conceitos de liquidez e solvência
são úteis, mas não utilizamos faixas de crédito estrangeiras nem score.

## Interfaces no navegador

- [Pecuária](https://viniciusncorazza.github.io/agrofinbr/pecuaria.html): terminação com ganho de carcaça opcional e dois orçamentos de leite independentes, rápido e detalhado.
- [Crédito sazonal](https://viniciusncorazza.github.io/agrofinbr/investimentos.html#credito-sazonal): cronograma e CSV local.
- [Máquinas](https://viniciusncorazza.github.io/agrofinbr/maquinas.html): preço por hectare convertido usando capacidade de campo efetiva; atualização ao editar a capacidade.
- [Propriedade](https://viniciusncorazza.github.io/agrofinbr/propriedade.html): explicação de balanço sem score.

O painel separa o acesso prático do avançado. As páginas usam ponto flutuante para apresentação e cálculo; Python usa Decimal. Os modos de orçamento não compartilham valores. A CI verifica fórmulas, paridade e interações. Ainda é necessário validar as interfaces com usuários reais.
