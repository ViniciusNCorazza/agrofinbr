# Crédito rural: concessões e saldo da carteira (PF)

O AgroFinBR disponibiliza as seguintes séries mensais do SGS/BCB, ambas em milhões de reais nominais:

| Alias | SGS | Medida |
|---|---:|---|
| rural_credit_pf_originations | 20701 | Novas concessões de crédito rural com recursos direcionados a pessoas físicas (fluxo) |
| rural_credit_pf_balance | 20609 | Saldo da carteira de crédito rural com recursos direcionados a pessoas físicas (estoque) |

Fontes: [Concessões, SGS 20701](https://dadosabertos.bcb.gov.br/dataset/20701-concessoes-de-credito-com-recursos-direcionados---pessoas-fisicas---credito-rural-total) e [Saldo, SGS 20609](https://dadosabertos.bcb.gov.br/dataset/20609-saldo-da-carteira-de-credito-com-recursos-direcionados---pessoas-fisicas---credito-rural-tota). Metadados consultados em 2026-12-08. Consulte as fichas oficiais para metodologia, revisões e licença (ODbL). Em 2026-12-13 reconferimos as duas licenças. O [Painel](painel.html#credito-br)
incorpora uma base independente do Banco Central do Brasil, reformatada
e alinhada por mês sob [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
O botão de download oferece toda a base combinada em formato legível por máquina.
Preserve atribuição e licença ao compartilhar a base ou derivados.

São 188 meses em comum de março de 2011 a outubro de 2026. Há 14 anos
civis completos e 15 janelas julho–junho. O período parcial fica no
download. O percentual compara o fluxo com o dos 12 meses imediatamente
anteriores quando completos, sem corrigir inflação. De julho de 2025
a junho de 2026, a soma é R$ 222.518 milhões e a posição de junho é
R$ 562.807 milhões. O simulador usa as condições da proposta individual.

Respostas oficiais de 2026-12-13, antes de unir as competências, em SHA-256

- [20701](https://api.bcb.gov.br/dados/serie/bcdata.sgs.20701/dados?formato=json) · `2712b9d8548d319429381b564c145d651ba6588e1ee8d987ffacee049ee9955a`
- [20609](https://api.bcb.gov.br/dados/serie/bcdata.sgs.20609/dados?formato=json) · `8cb96f0317ccf70b74f3f906b5717748130427d12b6211815fc8b69a707ba86a`

## Exemplo reproduzível

```bash
python -m pip install .
agrofinbr credit-year 2024
agrofinbr credit-year 2024 --csv > credito_2024.csv
agrofinbr credit-year 2024 --html > credito_2024.html
```

Também é possível gerar o relatório HTML autônomo em Python via
`rural_credit_report_html(r)` (com `--title` opcional na CLI quando `--html`
estiver ativo). Abra o CSV em seu editor de planilhas ou use Python para construir um gráfico. O arquivo inclui data, código da série e unidade no cabeçalho. Consulte a data de extração e cite o BCB ao reutilizar os valores.

```python
from agrofinbr import rural_credit_year

r = rural_credit_year(2024)
print(r.total_originations_brl_million)
print(r.year_end_balance_brl_million)
```

A primeira grandeza soma as doze concessões mensais. A segunda usa somente o saldo de dezembro. Somar os saldos dos doze meses seria um erro: são estoques, não fluxos. O relatório rejeita anos incompletos, duplicatas e valores inválidos. O primeiro ano completo comum suportado é 2012.

As séries cobrem um recorte específico de crédito rural, não todo o financiamento ao setor agropecuário. Não representam valores ajustados pela inflação, número de contratos, taxa de juros, nem crédito por município. A API externa pode estar indisponível.

## Período de julho a junho

Use o ano do mês de julho como argumento. A janela 2025/26 vai de julho de 2025 a junho de 2026. É uma forma de agrupar os dados do SGS para comparação. As séries não identificam contratos do Plano Safra, destinação por cultura, taxas de juros ou capacidade de crédito individual.

```bash
agrofinbr credit-year 2025 --crop-year
agrofinbr credit-year 2025 --crop-year --csv > credito_2025_26.csv
agrofinbr credit-year 2025 --crop-year --html > credito_2025_26.html
```

```python
from agrofinbr import rural_credit_crop_year

safra = rural_credit_crop_year(2025)
print(safra.start_year, safra.end_year)
print(safra.total_originations_brl_million)
print(safra.june_balance_brl_million)
```

A soma das concessões mensais mede o volume de novas operações. O estoque em junho inclui operações anteriores e reflete pagamentos e outras variações da carteira. Não se calcula esse estoque somando concessões. O CSV apresenta datas, códigos e valores mensais sem acrescentar uma linha de total que possa entrar duas vezes em uma soma.

O período precisa ter terminado no horário de Brasília e conter 12 observações em cada série. O SGS marca estes meses pelo dia 1. Datas inesperadas ou duplicadas, valores negativos, expoentes e números fora do formato aceito são rejeitados. Para as duas séries, o leitor reserva até 26 algarismos inteiros e 12 casas decimais para manter a soma de 12 parcelas dentro de 40 dígitos de precisão. Uma lacuna gera erro com identificação do mês. A disponibilidade depende do calendário de divulgação.

### Conferência de 2026-12-11

As fichas do Banco Central do Brasil indicam início em março de 2011 para concessões e março de 2007 para saldo. A primeira janela completa comum de julho a junho é 2011/12. Foram verificados os 180 meses de cada série até junho de 2026. Os valores são nominais em milhões de reais, com licença ODbL conforme as fichas acima. O repositório não inclui as respostas brutas.

| Resposta do BCB | SHA-256 do conteúdo coletado |
| --- | --- |
| [Concessões PF](https://api.bcb.gov.br/dados/serie/bcdata.sgs.20701/dados?formato=json&dataInicial=01/07/2011&dataFinal=30/06/2026) | `44b76e75d622c932978081d214c2f05ad915efcdc8eb9d2cb9d7fac99993a142` |
| [Saldo PF](https://api.bcb.gov.br/dados/serie/bcdata.sgs.20609/dados?formato=json&dataInicial=01/07/2011&dataFinal=30/06/2026) | `c9ca289fb999323e232af779d275702b8a88aa964c57a07fa11c3cd087557020` |

Na consulta de 2025/26, o BCB registrou R$ 222.518 milhões em concessões no período e R$ 562.807 milhões de saldo em junho. Uma nova consulta pode refletir revisões do produtor.
