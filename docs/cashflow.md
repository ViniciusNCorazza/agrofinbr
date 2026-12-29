# Capacidade de pagamento e liquidez sazonal

Abra [Fluxo de caixa](liquidez.html) para revisar um mês por vez ou editar o
ano inteiro. Trocar de mês preserva os outros onze e todos entram no cálculo.
Ao importar o CSV, reveja caixa, reserva e cenário que ficaram no formulário.
Para uma única lavoura com um pagamento de custeio, [Safra](crop-season.md)
calcula os saldos sem passar pelo arquivo.

O AgroFinBR separa a cobertura anual das dívidas da
disponibilidade mensal de caixa, importante para atividades com receitas
concentradas na safra. Não é score, modelo de probabilidade de inadimplência,
parecer de crédito, nem regra de concessão de um banco.

[Simulador online de liquidez e capacidade de pagamento](https://viniciusncorazza.github.io/agrofinbr/liquidez.html). A interface web usa ponto flutuante, exporta CSV localmente e bloqueia conexões e envio de formulários. Não use registros confidenciais em exemplos compartilhados.

A versão 0.8.0 acrescenta [importação local de orçamento CSV](budget-csv.md), incluindo modelo e contrato de campos.

## Exemplo hipotético

```python
from agrofinbr import CashMonth, cash_liquidity, liquidity_stress

months = [CashMonth(24000 if i == 6 else 0, 1000, debt_service=500)
          for i in range(1, 13)]
reports = liquidity_stress(months, opening_cash=3000, minimum_reserve=1000)
for name, r in reports.items():
    print(name, r.coverage_ratio, r.closing_cash, r.minimum_cash,
          r.required_opening_cash)
```

| Indicador | Base | Estresse: receita −20%, custo +15% |
|---|---:|---:|
| Recebimentos | 24.000 | 19.200 |
| Custos operacionais | 12.000 | 13.800 |
| Serviço da dívida | 6.000 | 6.000 |
| Cobertura simplificada | 2,00x | 0,90x |
| Saldo final | 9.000 | 2.400 |
| Menor saldo | −4.500 | −5.250 |
| Caixa inicial necessário para reserva de 1.000 | 8.500 | 9.250 |

Mesmo com cobertura de 2x, o cenário base tem insuficiência de caixa antes da
venda da safra. A reserva pretendida não é uma despesa e não é deduzida do caixa.

## Metodologia e limites

São 12 períodos mensais consecutivos, em regime de caixa, na mesma moeda.
Todas as entradas individuais são valores não negativos: recebimentos
operacionais e outras receitas recorrentes elegíveis; despesas operacionais
sem juros da dívida; impostos e retiradas; investimentos de capital pagos;
serviço da dívida (principal e juros); novos financiamentos/aportes líquidos
recebidos. Não inclua o mesmo valor em duas categorias. Os financiamentos
só afetam a liquidez, não a cobertura. Venda de ativos e outras entradas
extraordinárias podem ser tratadas separadamente como aportes de caixa no
campo de entradas não operacionais, sem contaminar a cobertura.

- Caixa disponível antes da dívida = recebimentos − despesas operacionais −
  impostos/retiradas − investimentos pagos.
- Cobertura simplificada = caixa disponível anual / serviço anual da dívida;
  não definida quando não há dívida. Não confundir com a metodologia contábil
  formal de cobertura de dívida de longo prazo; a inclusão de todos os
  investimentos pagos torna este indicador específico do orçamento.
- Saldo mensal final = saldo inicial + caixa disponível − serviço da dívida
  + financiamentos/aportes recebidos.
- A necessidade de caixa inicial é o menor saldo de abertura que manteria
  todos os saldos de fim de mês (e o instante zero) acima ou iguais à
  reserva, mantidos os demais fluxos e financiamentos informados.
- O menor saldo inclui o instante zero. Se houver saldo negativo, isso
  representa necessidade de recursos não atendida, não cheque especial
  autorizado. A simulação não cria empréstimos ou juros adicionais.
- Os choques são determinísticos: afetam recebimentos e custos operacionais
  de todos os meses, não alteram o cronograma da dívida. Não são cenários
  probabilísticos nem previsões.

O caixa dentro de um mês pode ser mais baixo que o saldo de fim de mês.
A análise precisa ser complementada por informações de balanço, qualidade dos
dados, riscos da atividade e cronogramas efetivos; nenhuma aprovação é
automática. Os indicadores não contêm limites bancários ou classificação
de clientes. Dados sensíveis não devem ser enviados ao repositório.

## Referências conceituais

- [University of Wisconsin Extension — Repayment and Replacement Capacity](https://farms.extension.wisc.edu/articles/repayment-and-replacement-capacity/).
- [Purdue University — Managing Farm Debt Repayment Capacity](https://ag.purdue.edu/commercialag/home/paer-article/can-i-repay-managing-farm-debt-repayment-capacity/).
- [University of Maryland Extension — Financial Planning](https://www.extension.umd.edu/resource/financial-planning).

A metodologia acima é um modelo próprio, simplificado e explicitamente
separado dos indicadores contábeis apresentados pelas referências.

### Precisão no simulador web

O simulador de liquidez calcula somas, diferenças e choques decimais por inteiros escalados (BigInt), interpretando entradas numéricas pela representação decimal de Number. O saldo e os alertas são avaliados antes do arredondamento. Exibição e CSV de resultados usam o mesmo HALF_UP a centavos; parcelas exibidas arredondadas podem não somar ao total. A razão de cobertura e a escala visual do gráfico permanecem aproximações numéricas. A biblioteca Python usa Decimal. O teste `PYTHONPATH=src python scripts/check_cashflow_parity.py` compara cenários sintéticos entre as duas implementações.
