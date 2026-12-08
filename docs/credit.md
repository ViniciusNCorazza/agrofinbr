# Crédito rural: concessões e saldo da carteira (PF)

O AgroFinBR disponibiliza as seguintes séries mensais do SGS/BCB, ambas em milhões de reais nominais:

| Alias | SGS | Medida |
|---|---:|---|
| rural_credit_pf_originations | 20701 | Novas concessões de crédito rural com recursos direcionados a pessoas físicas (fluxo) |
| rural_credit_pf_balance | 20609 | Saldo da carteira de crédito rural com recursos direcionados a pessoas físicas (estoque) |

Fontes: [Concessões, SGS 20701](https://dadosabertos.bcb.gov.br/dataset/20701-concessoes-de-credito-com-recursos-direcionados---pessoas-fisicas---credito-rural-total) e [Saldo, SGS 20609](https://dadosabertos.bcb.gov.br/dataset/20609-saldo-da-carteira-de-credito-com-recursos-direcionados---pessoas-fisicas---credito-rural-tota). Metadados consultados em 2026-12-08. Consulte as fichas oficiais para metodologia, revisões e licença (ODbL). Os dados não estão incluídos no repositório.

## Exemplo reproduzível

```bash
python -m pip install .
agrofinbr credit-year 2024
agrofinbr credit-year 2024 --csv > credito_2024.csv
```

Abra o CSV em seu editor de planilhas ou use Python para construir um gráfico. O arquivo inclui data, código da série e unidade no cabeçalho. Consulte a data de extração e cite o BCB ao reutilizar os valores.

```python
from agrofinbr import rural_credit_year

r = rural_credit_year(2024)
print(r.total_originations_brl_million)
print(r.year_end_balance_brl_million)
```

A primeira grandeza soma as doze concessões mensais. A segunda usa somente o saldo de dezembro. Somar os saldos dos doze meses seria um erro: são estoques, não fluxos. O relatório rejeita anos incompletos, duplicatas e valores inválidos. O primeiro ano completo comum suportado é 2012.

As séries cobrem um recorte específico de crédito rural, não todo o financiamento ao setor agropecuário. Não representam valores ajustados pela inflação, número de contratos, taxa de juros, nem crédito por município. A API externa pode estar indisponível.
