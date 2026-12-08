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
