# Indicadores regionais do IBGE

A API `regional_benchmark` (0.9.0 em desenvolvimento) consulta dois anos
consecutivos para um produto e um território público. Não é cotação em
tempo real nem avaliação de uma propriedade individual.

| Produto | Pesquisa / tabela | Variáveis | Categoria |
|---|---|---|---|
| soybean | PAM / 1612 | 216, 214, 215 | c81/2713 |
| corn | PAM / 1612 | 216, 214, 215 | c81/2711 |
| cattle | PPM / 3939 | 105 | c79/2670 |
| milk | PPM / 74 | 106, 215 | c80/2682 |

Fontes oficiais: [PAM 1612](https://sidra.ibge.gov.br/tabela/1612),
[PPM 3939](https://sidra.ibge.gov.br/tabela/3939),
[PPM 74](https://sidra.ibge.gov.br/tabela/74).
Metadados de códigos também conferidos no catálogo público não oficial
[Quantilica](https://quantilica.com/ibge-sidra/tabelas/1612/area-plantada-area-colhida-quantidade-produzida-rendimento-medio-valor-producao-lavouras-temporarias).

```python
from agrofinbr import regional_benchmark

r = regional_benchmark("soybean", "31", 2024)
for i in r.indicators:
    print(i.metric, i.current_value, i.unit, i.change_pct)
print(r.source_url)
```

```bash
agrofinbr regional soybean 31 2024
agrofinbr regional milk 31 2024
agrofinbr regional cattle 1 2024
```

Use código IBGE 1 (Brasil), UF (dois dígitos) ou município (sete dígitos).
Ano explícito de 2001 em diante; a disponibilidade depende da publicação
do IBGE. O ano anterior é solicitado junto. O município pode não existir
em ambos os períodos. Não há inferência de localidade pelo endereço, GPS
ou dados pessoais.

## Unidades e cálculo

- Soja/milho: área colhida em hectares, quantidade em toneladas, valor
  nominal da produção em mil reais convertido para reais (×1000).
  Rendimento derivado = toneladas × 1000 / hectares; valor implícito por
  tonelada = reais / toneladas; valor da produção por hectare = reais / hectares.
- Leite: produção em mil litros e valor nominal em mil reais, ambos
  convertidos ×1000; valor implícito por litro = reais / litros.
- Bovinos: efetivo em cabeças ao fim do ano, não abate nem produção de carne.
- Variação percentual = (atual − anterior) / anterior ×100, apenas quando
  o valor anterior é positivo e ambos estão disponíveis.
- Marcadores não numéricos são preservados nas observações e retornam
  None. Inclusive o marcador hífen não é convertido automaticamente em
  zero; consulte as convenções da tabela. Zero numérico permanece zero.
  Denominadores nulos ou zero não geram razões.
- O valor implícito é uma razão entre agregados anuais da pesquisa. Não é
  preço atual, preço de contrato, receita líquida ou custo de produção.
  Valores monetários são nominais; comparações reais requerem deflação.
  Dados podem ser revisados; o relatório inclui consulta, códigos, período,
  valores e unidades originais.

O cliente valida dimensões, unidades, duplicatas e completude. Se o IBGE
alterar o formato ou faltar uma linha, gera erro em vez de preencher números
artificialmente. As únicas informações enviadas são parâmetros públicos
de consulta e dados técnicos normais de conexão. Nenhum orçamento é enviado.

## Relatórios locais

```bash
agrofinbr regional soybean 31 2024 --csv > indicadores.csv
agrofinbr regional milk 31 2024 --html > relatorio.html
```

As funções `regional_csv(report)` e `regional_html(report)` também podem
ser usadas diretamente em Python. O CSV contém território, fonte, período,
unidade e indicadores comparados; textos potencialmente interpretáveis como
fórmulas são neutralizados. O HTML inclui as observações originais e a consulta,
é autossuficiente, não executa scripts e pode ser impresso pelo navegador.
O arquivo é salvo apenas se o usuário redirecionar ou escrever o resultado.
Para Excel, a exportação usa vírgula como delimitador e ponto decimal; escolha
a configuração correspondente ao importar. Para preservar UTF-8 em terminais
com outras codificações, salve explicitamente em UTF-8.

A CI usa consultas públicas de 2024 e 2023, valida os quatro produtos em Minas
Gerais e testa uma consulta municipal de leite. Essa seleção não valida
todos os municípios, anos ou revisões futuras.

## Painel agrofinanceiro

[Abrir painel](https://viniciusncorazza.github.io/agrofinbr/painel.html). A demonstração fixa de Minas Gerais em 2024 foi extraída dos [logs públicos de integração](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48147342968) de 08/12/2026. Não contém os valores anteriores. O painel lê localmente JSON UTF-8 do comando regional (até 128 KiB), valida códigos, fonte, dimensões, unidades, consistência e razões, mas não autentica a origem do arquivo. Nenhuma consulta à API é feita pela interface. A comparação de rendimento usa kg/ha da mesma cultura e ano; não é avaliação de eficiência ou risco. A interface utiliza ponto flutuante, enquanto o Python usa Decimal.

A verificação Chromium usa um relatório sintético gerado pelo comando Python, testa importação local, rejeição de inconsistência, apresentação segura de texto, restauração e comparação de rendimento. Não usa arquivos privados nem prova a autenticidade de um JSON externo.
