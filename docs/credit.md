# Crédito rural: concessões e saldo da carteira (PF)

O AgroFinBR disponibiliza as seguintes séries mensais do SGS/BCB, ambas em milhões de reais nominais:

| Alias | SGS | Medida |
|---|---:|---|
| rural_credit_pf_originations | 20701 | Novas concessões de crédito rural com recursos direcionados a pessoas físicas (fluxo) |
| rural_credit_pf_balance | 20609 | Saldo da carteira de crédito rural com recursos direcionados a pessoas físicas (estoque) |

Fontes: [Concessões, SGS 20701](https://dadosabertos.bcb.gov.br/dataset/20701-concessoes-de-credito-com-recursos-direcionados---pessoas-fisicas---credito-rural-total) e [Saldo, SGS 20609](https://dadosabertos.bcb.gov.br/dataset/20609-saldo-da-carteira-de-credito-com-recursos-direcionados---pessoas-fisicas---credito-rural-tota). Metadados consultados em 2026-12-08. Consulte as fichas oficiais para metodologia, revisões e licença (ODbL). Em 2026-12-13 reconferimos as duas licenças. O [Painel](painel.html#credito-br)
incorpora uma base independente do Banco Central do Brasil, reformatada
e alinhada por mês sob [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
Baixe o período escolhido ou abra **Conferir meses e baixar as séries**
para obter os 189 meses comuns ou os 237 meses completos.
Preserve atribuição e licença ao compartilhar a base ou derivados.

## Salvar o relatório direto no Painel

1. Abra [Crédito rural no Brasil](painel.html#credito-br). No pacote
   de avaliação, o atalho fica em **ABRIR.html → Ferramentas → Ver crédito no Brasil**.
2. Escolha o período ou mantenha os últimos 12 meses. Pressione
   **Baixar relatório em HTML**. Abra o arquivo salvo no navegador para
   consultar sem conexão ou imprimir em A4.
3. Confira a data de coleta e o ano de cada linha. A primeira tabela
   compara concessões, a segunda compara saldos. Em **Saldos desde 2007**
   aparece só a segunda. Use Tab e as setas se a tabela não couber na tela.

Por exemplo, em novembro de 2026 as concessões foram de R$ 13.550 milhões,
contra R$ 18.057 milhões em novembro de 2025. A diferença de R$ 4.507
milhões corresponde a uma queda de 24,96% **no mês** frente ao mesmo
mês do ano anterior. A queda de 16,72% **nos doze meses** compara dois
períodos completos. As variações mensais não devem ser somadas.

O arquivo usa apenas os dados públicos da edição do Painel. Ele conserva
os números ao ser reaberto, mesmo depois de uma revisão da fonte.
Não inclui as informações da fazenda nem precisa de conexão, scripts
ou acesso a outros arquivos. Para reutilizar os números em cálculos,
[baixe a série em CSV](#recalcular-um-período-sem-internet).

## Comparar os últimos doze meses

Abra [Crédito rural no Brasil](painel.html#credito-br). A seleção inicial
reúne os 12 meses mais recentes das duas séries. De dezembro de 2025 a
novembro de 2026, foram concedidos R$ 193.830 milhões. Nos doze meses
imediatamente anteriores foram R$ 232.756 milhões. A queda nominal foi
de 16,72%. O saldo em novembro de 2026 era de R$ 546.591 milhões, queda
de 1,70% sobre os R$ 556.061 milhões de novembro de 2025. O saldo inclui
operações de outros períodos. Nunca some saldos mensais.

- **12 meses móveis** oferece 178 períodos completos, desde março de 2011
  a fevereiro de 2012. Cada período avança um mês. A comparação usa blocos
  de doze meses sem sobreposição. Há 166 pares de fluxos e 178 comparações
  de saldo com o mesmo mês do ano anterior. A variação percentual usa a
  diferença dividida pelo valor anterior, com duas casas. Sem base positiva
  ou sem os doze meses anteriores, o percentual correspondente é omitido.
- **Saldos desde 2007** mostra os meses disponíveis de cada ano civil e a
  posição do último mês daquele recorte. O primeiro ano começa em março,
  o último termina em novembro. Nos 48 meses anteriores a março de 2011
  a concessão não está disponível. A tabela indica um traço e o CSV deixa
  a coluna vazia. Os meses anteriores são úteis para comparar saldos,
  inclusive fevereiro de 2012 com fevereiro de 2011.
- **Ano civil** e **Julho a junho** preservam os 14 e 15 períodos
  completos, respectivamente.

São 189 meses em comum de março de 2011 a novembro de 2026. De julho de 2025
a junho de 2026, a soma é R$ 222.518 milhões e a posição de junho é
R$ 562.807 milhões. O simulador usa as condições da proposta individual.

Respostas de 2026-12-13 reconferidas em 2026-12-22 às 17h27 UTC.
Os dois SHA-256 originais permaneceram idênticos antes da junção.

- [20701](https://api.bcb.gov.br/dados/serie/bcdata.sgs.20701/dados?formato=json) · `2712b9d8548d319429381b564c145d651ba6588e1ee8d987ffacee049ee9955a`
- [20609](https://api.bcb.gov.br/dados/serie/bcdata.sgs.20609/dados?formato=json) · `8cb96f0317ccf70b74f3f906b5717748130427d12b6211815fc8b69a707ba86a`

## Revisão de novembro de 2026

Banco Central do Brasil, SGS. Milhões de reais correntes. Mesmas fontes e licença ODbL 1.0 da coleta de 2026-12-22. Conferência integral das 426 observações das duas respostas. São 189 meses com concessões desde março de 2011 e 237 com saldo desde março de 2007. Todos os períodos são mensais e contínuos até novembro de 2026.

| Série e consulta | UTC em 29/12 | Bytes | SHA-256 da resposta |
| --- | --- | ---: | --- |
| [20701 · concessões](https://api.bcb.gov.br/dados/serie/bcdata.sgs.20701/dados?formato=json) | 16:02:02 | 7.084 | `41b438aa8a9b3b7805ee79e58593b1766d64bc646ce6fa91e9ba60f6bfdd5b76` |
| [20609 · saldo](https://api.bcb.gov.br/dados/serie/bcdata.sgs.20609/dados?formato=json) | 16:02:03 | 9.170 | `7252ca390d7ce8e26b34db69e37d6b6d704314158ef23e43aefbe0f1257e0e14` |

A edição de 22/12/2026 (`84e9aea`) mantinha os valores verificados em 13/12. O BCB revisou quatro observações. Os outros 420 números da edição anterior, inclusive os 48 saldos anteriores à primeira concessão, permaneceram iguais.

| Mês | Concessões em 22/12 | Concessões em 29/12 | Saldo em 22/12 | Saldo em 29/12 |
| --- | ---: | ---: | ---: | ---: |
| Ago/2026 | 20.659 | 20.661 | 561.298 | 561.301 |
| Out/2026 | 17.778 | 16.242 | 550.452 | 550.049 |
| Nov/2026 | — | 13.550 | — | 546.591 |

Em outubro, a soma de 12 meses passou de R$ 199.871 milhões para R$ 198.337 milhões. A comparação anual das concessões passou de −14,10% para −14,76% e a dos saldos, de +0,27% para +0,19%.

O SHA-256 do vetor mensal conjunto em JSON compacto é `8c9b212439c70db931392860fb9d27acab7337a5aa7d038db8d5e195abc9f0b8`. O hash dos saldos anteriores a março de 2011 permaneceu `d91235a6b14ab9afd97bda00b88860549db72a8b9d3fcde3ed67c2efa5f0316a`.

## Recalcular um período sem internet

No [Painel](painel.html#credito-br), escolha **12 meses móveis**.
Em **Conferir meses e baixar as séries**, baixe o histórico desde
2007. Abra um terminal na pasta do arquivo. Com o AgroFinBR instalado,
este exemplo gera um relatório que termina em novembro de 2026.

```bash
agrofinbr credit-year 2026 --end-month 11 --from-csv BCB-SGS-20701-20609-desde-2007-ODbL-1.0.csv --html > credito.html
```

O comando sem `--html` produz JSON. Use `--csv` para reexportar só os
12 meses escolhidos. O ano informado com `--end-month` é o de encerramento.
Para julho a junho, indique junho e o ano final ou consulte o BCB
com `--crop-year` e o ano inicial. Os dois modos são exclusivos.

```python
from pathlib import Path
from agrofinbr import read_credit_window, rural_credit_report_html

arquivo = Path("BCB-SGS-20701-20609-desde-2007-ODbL-1.0.csv")
periodo = read_credit_window(arquivo.read_text(encoding="utf-8-sig"), 2026, 11)
print(periodo.total_originations_brl_million, periodo.closing_balance_brl_million)
Path("credito.html").write_text(rural_credit_report_html(periodo), encoding="utf-8")
```

Para consultar o SGS, use `rural_credit_window(2026, 11)` ou omita
`--from-csv`. A consulta requer que o mês tenha terminado no horário
de Brasília e as observações tenham sido publicadas. O primeiro fim
possível é fevereiro de 2012. Uma revisão pode alterar o resultado.

- Com **Baixar período em CSV** só há 12 meses. O relatório preserva a
  soma e o saldo, mas fica sem as duas bases anteriores. Com 13 meses já
  é possível comparar saldos. A variação das concessões exige 24 meses
  completos. Se o valor anterior for zero, aparece a diferença em reais
  e o percentual fica indefinido.
- A leitura local confere o arquivo inteiro, inclusive os meses fora da
  seleção. Use o cabeçalho original, UTF-8, vírgula como separador, ponto
  decimal e meses consecutivos em ordem crescente. São aceitos
  `AAAA-MM` ou `AAAA-MM-01`, até 1.200 meses e 128 KiB. Antes de março
  de 2011, a concessão fica vazia. O saldo é obrigatório.
- Um erro de leitura encerra a operação sem buscar nada na rede.
  A origem `csv` identifica uma cópia local. A validação estrutural não
  autentica valores ou data da extração. Guarde o CSV original.

## Conferir o relatório

Na tela pequena, use Tab até a tabela e as setas para percorrer as
colunas sem perder o mês. Confira o saldo da última linha e a soma
das concessões. A geração do HTML recusa meses trocados, repetições
ou totais incompatíveis. Quando o total é zero, a participação
percentual fica sem valor.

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
