# Viabilidade econômica de investimentos rurais

Módulo publicado na versão 0.5.0; exportação CSV disponível no código-fonte 0.5.1. Todos os exemplos são fictícios, em reais. A biblioteca calcula indicadores a partir das premissas informadas; não prevê preços, desempenho, taxas de financiamento ou rentabilidade futura.

[Calculadora de investimentos e financiamento no navegador](https://viniciusncorazza.github.io/agrofinbr/investimentos.html). O exemplo web utiliza ponto flutuante, permite até 120 períodos na comparação e não envia dados. O Python usa Decimal e admite até 600 períodos.

## Fluxo de caixa e comparação

```python
from agrofinbr import evaluate_investment, compare_investments

# Investimento no instante zero e cinco fluxos anuais ao fim de cada ano.
result = evaluate_investment([-100000, 28000, 30000, 32000, 34000, 36000], 12)
print(result.net_present_value)
print(result.internal_rate_of_return_pct)
print(result.simple_payback_periods)
print(result.discounted_payback_periods)

projects = compare_investments({
    "Pastagem": [-100000, 28000, 30000, 32000, 34000, 36000],
    "Irrigação": [-100000, 22000, 28000, 35000, 40000, 45000],
}, 12)
for name, r in projects.items():
    print(name, r.net_present_value)
```

- VPL = soma dos fluxos de t=0 até t=n divididos por (1+i)^t; i é a taxa efetiva por período em forma decimal.
- TIR é a taxa que zera o VPL. Para evitar apresentar uma raiz arbitrária quando existem múltiplas TIRs, o módulo retorna TIR somente quando o fluxo inicial é negativo e todos os seguintes são não negativos, com pelo menos um positivo. Fluxos não convencionais continuam tendo VPL e tabela de fluxos, mas TIR é None com status explicativo.
- Payback simples: primeira recuperação do saldo acumulado não descontado. Payback descontado: primeira recuperação com fluxos trazidos a valor presente. A fração do período de recuperação usa interpolação linear, uma hipótese simplificadora; perdas posteriores podem reverter a recuperação. Sem recuperação, o valor é None.
- A comparação exige igual número de períodos. O usuário deve garantir mesma data-base, moeda, periodicidade, perspectiva (projeto ou capital próprio) e consistência entre taxa real/nominal e fluxos. Nenhuma classificação automática é feita.
- Os fluxos são valores líquidos informados; receitas, custos, impostos, investimento em capital de giro e valor residual devem ser incluídos quando pertinentes, sem dupla contagem. Períodos são igualmente espaçados. O limite é 600 períodos; a taxa de desconto deve ser maior que -100% por período.

## Recuperação e necessidade de caixa

Em um exemplo sintético, os fluxos anuais de R$ −100, +120, −180 e +200 a 0% produzem saldos de −100, +20, −160 e +40. O primeiro payback é 100/120 de ano. Uma nova saída leva o saldo a −160 no segundo ano. A recuperação mantida até o fim ocorre em 2 + 160/200 = 2,8 anos. Se a última entrada for apenas R$ 10, a primeira recuperação é igual e o saldo termina negativo.

| Campo de `InvestmentResult` e do JSON | Significado |
| --- | --- |
| `sustained_simple_payback_periods` | Última passagem de saldo negativo a não negativo que se mantém até o fim da simulação. |
| `sustained_discounted_payback_periods` | Mesmo critério nos saldos a valor presente. |
| `peak_cash_deficit` | Maior valor entre zero e o oposto do menor saldo nominal, incluindo o instante zero, com caixa inicial zero. |
| `peak_cash_deficit_period` | Primeiro período do maior déficit, ou `None` quando não há déficit. |

Os campos de payback exigem desembolso inicial. Quando o saldo final é negativo, a recuperação mantida é `None`. A interpolação considera distribuição uniforme do fluxo dentro do período. Os saldos de fim de período podem ocultar faltas de caixa anteriores à colheita. Para dimensionar a necessidade mensal, abra [Liquidez](liquidez.html) e detalhe os vencimentos.

O cálculo atualiza o saldo de cada período por `saldo anterior × (1 + i) + fluxo` e divide o resultado por `(1 + i)^t`. A classificação usa o sinal do saldo antes da exibição em centavos. Python usa Decimal com 40 dígitos. O navegador representa as entradas numéricas pelo decimal mais curto de Number, acumula numeradores e denominadores com BigInt e volta a Number para interpolar e apresentar. Para entradas que exigem mais dígitos significativos que Number, use strings decimais na biblioteca Python. A TIR fora da faixa representável recebe status próprio.

O relatório e o JSON detalham a recuperação mantida. A comparação web avisa quando o saldo volta a ficar negativo e informa a nova recuperação ou o déficit final. O CSV local mantém os saldos por período para conferência. O arredondamento em centavos no CSV do navegador acompanha a tabela, inclusive em empates como 1,005.

### Projeto com financiamento

Exemplo sintético com 24 meses de produção. Uma máquina de R$ 30.000 é paga no instante zero. Entram R$ 1.500 líquidos por mês antes da dívida. O empréstimo SAC libera R$ 24.000 no início do primeiro mês e cobra juros de 1% ao mês. A primeira parcela vence no fim desse mês.

```python
from agrofinbr import evaluate_investment, financing_schedule

loan = financing_schedule(24000, 1, 24, "SAC")
project = evaluate_investment([-30000] + [1500] * 24, 1)
equity = evaluate_investment(
    [-30000 + loan.principal] + [1500 - row.payment for row in loan.installments], 1
)
assert project.peak_cash_deficit == 30000
assert equity.peak_cash_deficit == 6000
assert abs(project.net_present_value - equity.net_present_value) < 1e-20
```

Os VPLs coincidem neste exemplo porque a taxa de desconto é a do empréstimo, com liberação integral e sem tarifas. Os saldos nominais finais diferem pelos R$ 3.000 de juros. A comparação supõe a mesma taxa por construção. A escolha da taxa para cada perspectiva em uma análise real é uma premissa do usuário.

No CSV datado, liberação e primeira prestação aparecem no mesmo mês. Ao atribuir o principal ao instante zero, retire a liberação dos fluxos mensais. O total de parcelas futuras informado no fim do primeiro ano já está detalhado no segundo. O [teste de integração](../tests/test_debt_schedule.py) verifica essa identidade.

### Comparação mensal no navegador

Na versão em revisão, abra [investimentos.html](investimentos.html) localmente. Para reproduzir o exemplo sintético com taxas distintas, siga estes passos.

1. Selecione **Mensal** e use taxa de desconto de 1% para o projeto. Na coluna A, informe `-30000` e mais 24 linhas de 1500. A seção 4 usa apenas A e dispensa recalcular A/B.
2. Em 2A, informe 24000, taxa mensal de 1% e prazo de 24 meses. Em 2B, escolha SAC, julho de 2026 e nova entrada. Retire de A qualquer lançamento desse empréstimo.
3. Na seção 4, selecione SAC ou Price e informe 2% ao mês para o capital próprio e compare. A liberação soma R$ 24.000 ao instante zero. A primeira parcela de R$ 1.240 sai no fim de julho. A última, de R$ 1.010, sai no fim de junho de 2028.

| Medida em reais | Projeto antes da dívida | Capital próprio |
| --- | ---: | ---: |
| Fluxo inicial | −30.000,00 | −6.000,00 |
| Déficit máximo acumulado | 30.000,00 | 6.000,00 |
| Saldo final acumulado | 6.000,00 | 3.000,00 |
| VPL às respectivas taxas | 1.865,08 | 913,93 |

O menor aporte inicial vem com R$ 3.000 de juros. Os dois VPLs respondem a perguntas diferentes. A diferença entre eles não mede o ganho com o empréstimo. Os fluxos devem incorporar os impostos e demais efeitos aplicáveis. Não se infere benefício fiscal.

O principal deve caber no desembolso inicial. A comparação exige valores monetários em centavos e um fluxo por mês até o vencimento, com máximo de 120 meses. Meses posteriores continuam no cálculo. O CSV de conferência distingue o instante zero do fim do primeiro mês pelo período. Para lançar o financiamento no projeto integrado, use somente o cronograma datado de 2B.

Cada parcela do cronograma é arredondada ao centavo mais próximo, com empate para cima. Por exemplo, R$ 100 em três meses sem juros produz três pagamentos de R$ 33,33. O total teórico é R$ 100 e a soma no caixa é R$ 99,99. A simulação não altera a última prestação. Confira o ajuste contratual antes de usar a projeção.

### Crédito sazonal e capital adicional

Em [Investimentos](investimentos.html#capital-proprio), selecione crédito sazonal na seção 4. A taxa do crédito na seção 3 é efetiva anual. As duas taxas de desconto continuam mensais. O mês relativo do orçamento em 3B não altera a data civil da comparação. Informe uma única liberação no início do projeto.

**Exemplo sintético.** Selecione Mensal e desconto de 1% em 1. Em A, cole o investimento e os 12 fluxos líquidos antes da dívida, um por linha.

```text
-30000
-3000
-2000
0
0
0
10000
0
0
0
0
0
30000
```

Em 3, simule R$ 24.000 a 10,25% ao ano liberados em julho de 2026 como nova entrada, primeira amortização no mês 6, duas amortizações semestrais, juros acumulados até a primeira. Em 4, use retorno exigido de 2% ao mês. O fator semestral é 1,05. Os pagamentos de dezembro e junho são R$ 13.200 e R$ 12.600.

- O aporte inicial de R$ 6.000 completa a compra. Já em julho faltam R$ 3.000. Em dezembro, os R$ 10.000 recebidos não cobrem a prestação. A maior falta chega a R$ 8.200, além do aporte inicial. O déficit máximo incluindo o investimento é R$ 14.200.
- O saldo de junho após o aporte inicial chega a R$ 9.200. O fluxo acumulado do investidor é R$ 3.200 após descontar os R$ 6.000 que ele aportou. Nenhum empréstimo extra é introduzido para cobrir os meses negativos.
- Mudar para juros mensais na carência antecipa cinco pagamentos de juros e altera a maior falta para R$ 8.175,76. O exemplo não considera os efeitos de vencimentos dentro do mês ou o custo de cobrir o déficit.

A amortização é constante. Para principal P, n amortizações, k ainda pendentes, taxa anual decimal i e m meses desde o pagamento anterior, a prestação é `P × [1 + k × ((1 + i)^(m/12) − 1)] / n`. Na carência com juros mensais paga-se apenas o juro sobre P. A comparação soma os pagamentos individualmente arredondados e conserva os meses intermediários sem dívida. A coluna final do CSV mostra o saldo depois de cobrir apenas o investimento inicial. Para incluir outros aportes ou reserva mínima use [Liquidez](liquidez.html).

A [Aegro](https://aegro.com.br/blog/fluxo-de-caixa-rural/) propõe registrar pagamentos e recebimentos programados mês a mês. A [Oklahoma State University](https://extension.okstate.edu/fact-sheets/developing-a-cash-flow-plan) separa posição de caixa, captações e pagamentos por período. O [FINPACK](https://finpack.umn.edu/) descreve projeções mensais e cenários plurianuais. Referências de planejamento consultadas em 2026-12-11. A convenção de carência deste simulador é ilustrativa.

### Referências consultadas em 2026-12-11

- [Aswath Damodaran, NYU Stern](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/lectures/val.html) diferencia o fluxo antes do serviço da dívida e o fluxo residual do capital próprio e exige coerência entre cada fluxo e a taxa de desconto. As taxas aqui são hipóteses do usuário.

- O payback tradicional deixa de considerar os fluxos posteriores à primeira recuperação. O indicador de recuperação mantida é uma extensão do AgroFinBR limitada ao horizonte informado. [OpenStax, Principles of Finance, 16.1](https://openstax.org/books/principles-finance/pages/16-1-payback-period-method)
- A sazonalidade do orçamento rural motiva a comparação entre o resultado final e o pior saldo acumulado. [Penn State Extension](https://extension.psu.edu/budgeting-for-agricultural-decision-making)
- O Aegro descreve o confronto de planejado e realizado. O FINPACK reúne projeções de caixa e testes de estresse. A comparação A/B do AgroFinBR trata ambos os projetos como simulações. Esses materiais descrevem funcionalidades dos fornecedores. [Aegro](https://aegro.com.br/solucoes/gestao-rural/) · [FINPACK](https://finpack.umn.edu/)
- A Calculadora do Cidadão explicita o vencimento da primeira prestação após a contratação, convenção usada no cronograma fixo. [Banco Central](https://www3.bcb.gov.br/CALCIDADAO/publico/exibirFormFinanciamentoPrestacoesFixas.do?method=exibirFormFinanciamentoPrestacoesFixas)

## Financiamento: PRICE e SAC

```python
from agrofinbr import financing_schedule

for method in ("PRICE", "SAC"):
    f = financing_schedule(12000, 1, 12, method)
    print(method, f.total_interest, f.total_paid)
    for row in f.installments[:2]:
        print(row)
```

Taxa mensal efetiva percentual, desembolso integral inicial e parcelas mensais vencidas. PRICE usa prestações constantes antes de arredondamento monetário; SAC usa amortização constante e prestações decrescentes quando a taxa é positiva. Cada linha apresenta saldo inicial, juros, amortização, prestação e saldo final. A implementação não arredonda parcelas a centavos durante o cálculo; diferenças residuais de precisão e regras de arredondamento de contratos reais podem alterar centavos. A taxa é fixa; não inclui CET, tarifas, IOF, seguros, indexação, subsídios, carência, parcelas sazonais ou vencimentos irregulares. Não representa proposta de crédito rural nem enquadramento em programa oficial.

## Terminal

```bash
agrofinbr investment 12 -100000 28000 30000 32000 34000 36000
agrofinbr financing 12000 1 12 --method SAC
```

JSON contém fluxos/parcelas completos e valores decimais em strings. Consulte [o exemplo de comparação](../examples/investment_comparison.py) e [os testes](../tests/test_investment.py) para reproduzir as fórmulas.


## Exportação para planilhas (0.5.1)

A API Python exporta os resultados por `investment_csv(result)` e `financing_csv(result)`, com separador vírgula e ponto decimal. Os comandos `investment` e `financing` aceitam `--csv`. Os arquivos preservam a precisão Decimal e não incluem nomes fornecidos pelo usuário. Se contiverem dados de uma propriedade real, mantenha-os em local privado. Consulte [privacidade](../PRIVACY.md).
