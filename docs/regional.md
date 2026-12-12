# Indicadores regionais do IBGE

## Histórico local no Painel · coleta de 2026-12-12

Fonte dos agregados de produção física · IBGE, SIDRA, PAM e PPM. Brasil e
27 UFs em 38 categorias. Os intervalos indicam o período consultado. A
disponibilidade varia por produto, local e ano.

- PAM 1612, dez lavouras temporárias de 1974 a 2025. PAM 1613, doze
  permanentes de 2002 a 2025, com café por espécie a partir de 2012 e
  açaí a partir de 2015. Os códigos constam da tabela da API abaixo.
  Consultamos área colhida (216, ha) e quantidade produzida (214, t).
  O corte comum das permanentes evita encadear mudanças de unidade de
  frutas e de apresentação do café. Ainda há períodos anteriores a revisar.
- PPM 3939, variável 105, de 1974 a 2025, em cabeças. Bovinos, búfalos,
  equinos, suínos totais e matrizes, caprinos, ovinos, galináceos totais,
  galinhas e codornas. Não somar totais aos subgrupos.
- PPM 74, variável 106, de 1974 a 2025. Leite em mil litros, ovos de
  galinha e de codorna em mil dúzias, mel de abelha, casulos do bicho-da-seda
  e lã em kg.

Das 68.544 células, 50.967 são positivas e 151 contêm zero numérico.
Preservamos os 14.812 sinais `-` e os 2.614 sinais `...` nos dados de
origem do CSV. O traço pode indicar zero absoluto na convenção da fonte.
Por cautela, o painel só calcula sobre números explícitos. Não interpola
nem transforma símbolos em números. O CSV distingue os campos de origem
do valor do indicador, que fica vazio quando não calculável.

Com toneladas numéricas e área colhida positiva, kg/ha = t × 1.000 ÷ ha.
O plano para soja, milho, arábica e canephora divide também por 60 para
obter sc/ha, sem arredondamento intermediário. Arredonda para o centésimo
mais próximo, elevando empates, e pede confirmação. A média regional não
prevê a produtividade da fazenda. O histórico local não contém preços,
valores de produção nem municípios.

[Política de dados e atribuição](../DATA_SOURCES.md). As consultas abaixo
identificam o recorte de cada tabela. Apenas os agregados normalizados
integram o Painel. Para repetir a comparação de todas as células e da cópia
parcial do plano, rode `PYTHONPATH=src python scripts/check_production_history.py --online`.
O SHA-256 do conjunto normalizado na serialização do verificador é
`bb7b4ad3f1354982b98b3251b6ca632f07ceb8105a048de7bb86d0227f5c80bc`.
Uma revisão pelo IBGE exige examinar as diferenças antes de atualizar a base.

| Consulta SIDRA | SHA-256 da resposta na coleta |
|---|---|
| [1612 · Brasil](https://apisidra.ibge.gov.br/values/t/1612/n1/all/v/216,214/p/1974-2025/c81/2713,2711,2716,2692,2702,2714,2708,2696,2689,2707) | `883afbe4779e36190b57065393d4e4d8ab26cda449fb88c4196080669383399e` |
| [1612 · UF](https://apisidra.ibge.gov.br/values/t/1612/n3/all/v/216,214/p/1974-2025/c81/2713,2711,2716,2692,2702,2714,2708,2696,2689,2707) | `3a08253bdeaa0c2084d7e457c22726c9b98235b92b417defba15889d86bf20aa` |
| [1613 · Brasil](https://apisidra.ibge.gov.br/values/t/1613/n1/all/v/216,214/p/2002-2025/c82/2723,31619,31620,2722,2733,2720,2748,2735,45981,2737,2734,2736) | `1a6befe900e57902583517a7bda891e9fac2ade77f5c71acbce7e9e51cdd3bb0` |
| [1613 · UF](https://apisidra.ibge.gov.br/values/t/1613/n3/all/v/216,214/p/2002-2025/c82/2723,31619,31620,2722,2733,2720,2748,2735,45981,2737,2734,2736) | `ec706d5d782d73cb0d4e9e0720034a0950937e3c8aabfbe87d24e7056fe1e68d` |
| [3939 · Brasil](https://apisidra.ibge.gov.br/values/t/3939/n1/all/v/105/p/1974-2025/c79/2670,2675,2672,32794,32795,2681,2677,32796,32793,2680) | `93ed8288e31fcdda8be7649087332d0518c3b63703ec80043b4e891e1c32527c` |
| [3939 · UF](https://apisidra.ibge.gov.br/values/t/3939/n3/all/v/105/p/1974-2025/c79/2670,2675,2672,32794,32795,2681,2677,32796,32793,2680) | `be950647ffbb29df33091b13652c5b598eb42b2ade9eb87de477cc656b46630b` |
| [74 · Brasil](https://apisidra.ibge.gov.br/values/t/74/n1/all/v/106/p/1974-2025/c80/2682,2685,2686,2687,2683,2684) | `59b1e5ca58782c83cf9b26738130a718ad4c27cab34ebaa872054b515dc9e991` |
| [74 · UF](https://apisidra.ibge.gov.br/values/t/74/n3/all/v/106/p/1974-2025/c80/2682,2685,2686,2687,2683,2684) | `bed5f8aa9440e4888dfed2a12f82f3dd59580546b1c0f677b1409af72781fa37` |

## API de dois anos e consulta municipal

A API `regional_benchmark` consulta dois anos
consecutivos para um produto e um território público. Não é cotação em
tempo real nem avaliação de uma propriedade individual.

| Produto | Pesquisa / tabela | Variáveis | Categoria |
|---|---|---|---|
| soybean | PAM / 1612 | 216, 214, 215 | c81/2713 |
| corn | PAM / 1612 | 216, 214, 215 | c81/2711 |
| wheat · trigo em grão | PAM / 1612 | 216, 214, 215 | c81/2716 |
| rice · arroz em casca | PAM / 1612 | 216, 214, 215 | c81/2692 |
| beans · feijão em grão | PAM / 1612 | 216, 214, 215 | c81/2702 |
| sorghum · sorgo em grão | PAM / 1612 | 216, 214, 215 | c81/2714 |
| cassava · mandioca | PAM / 1612 | 216, 214, 215 | c81/2708 |
| sugarcane · cana-de-açúcar | PAM / 1612 | 216, 214, 215 | c81/2696 |
| cotton · algodão herbáceo em caroço | PAM / 1612 | 216, 214, 215 | c81/2689 |
| castor · mamona em baga | PAM / 1612 | 216, 214, 215 | c81/2707 |
| coffee · café em grão total | PAM / 1613 | 216, 214, 215 | c82/2723 |
| arabica · café arábica | PAM / 1613 | 216, 214, 215 | c82/31619 |
| canephora · café canephora | PAM / 1613 | 216, 214, 215 | c82/31620 |
| cocoa · cacau em amêndoa | PAM / 1613 | 216, 214, 215 | c82/2722 |
| orange · laranja | PAM / 1613 | 216, 214, 215 | c82/2733 |
| banana · banana em cacho | PAM / 1613 | 216, 214, 215 | c82/2720 |
| grape · uva | PAM / 1613 | 216, 214, 215 | c82/2748 |
| apple · maçã | PAM / 1613 | 216, 214, 215 | c82/2735 |
| acai · açaí | PAM / 1613 | 216, 214, 215 | c82/45981 |
| mango · manga | PAM / 1613 | 216, 214, 215 | c82/2737 |
| lemon · limão | PAM / 1613 | 216, 214, 215 | c82/2734 |
| papaya · mamão | PAM / 1613 | 216, 214, 215 | c82/2736 |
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
Para permanentes, informe ano final de 2013 em diante. Para as demais séries,
de 2001 em diante. A disponibilidade depende da publicação
do IBGE. O ano anterior é solicitado junto. O município pode não existir
em ambos os períodos. Não há inferência de localidade pelo endereço, GPS
ou dados pessoais.

## Unidades e cálculo

- Lavouras da PAM — área colhida em hectares, quantidade em toneladas, valor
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

## Lavouras permanentes · conferência de 2026-12-12

A [PAM 1613](https://sidra.ibge.gov.br/tabela/1613) distingue cultura e
forma do produto. Conferimos os [metadados do IBGE](https://servicodados.ibge.gov.br/api/v3/agregados/1613/metadados)
e as unidades da [consulta por UF](https://apisidra.ibge.gov.br/values/t/1613/n3/all/v/216,214,215/p/2012-2025/c82/2723,31619,31620,2722,2733,2720,2748,2735,45981,2737,2734,2736).
O primeiro par aceito é 2012/2013, início da janela verificada em conjunto.
A disponibilidade varia por produto. Em 13.608 células havia 4.506 hífens
e 243 marcadores de três pontos. Nenhum deles foi somado como zero.

Dois anos de dados regionais formam uma comparação. O [auditor](../scripts/check_regional_history.py)
reproduziu 4.212 relatórios em 27 UFs, inclusive os incompletos por valores
ausentes. SHA-256 bruto da consulta `b58537af7759fdd8732c24bc5a16d91692fce3adcb9b692e55cd32548a95b416`.
SHA-256 do JSONL derivado `c7c5e4454257c7ea954b1ea0aa4e30a586a50bb08da8b6596ed7fca5ef627e63`.
A verificação não abrange cada município. As respostas não ficam embutidas no site.

**Não some café total e espécies.** Em 103 pares UF/ano com as três
categorias numéricas, total menos arábica e canephora foi zero em hectares
e toneladas. Em mil reais, a diferença foi zero em 77 casos, +1 em 14 e
−1 em 12. Mantemos o total publicado e as espécies em consultas separadas.
A diferença é da ordem de uma unidade publicada. A causa não foi inferida.

```bash
agrofinbr regional arabica 31 2025 > cafe.json
```

Abra o arquivo no [Painel](painel.html#regional-heading). Na consulta,
1.534.674 t em 1.077.775 ha de MG em 2025 resultaram em 1.423,93 kg/ha.
Uma colheita fictícia de 160.000 kg em 100 ha está 12,37% acima dessa
razão. Isso não demonstra rentabilidade maior nem fixa preço de venda.

## Conferência de 2026-12-11

Execute `agrofinbr regional wheat 41 2025 > trigo.json` e importe no
[Painel](painel.html#regional-heading). A referência estadual de trigo
no Paraná foi de 3.249,04 kg/ha em 2025 na consulta. Um exemplo fictício
de 330.000 kg em 100 ha resulta em 3.300 kg/ha, 1,57% acima dessa razão.
Compare somente o mesmo produto, forma física e período. Algodão em caroço
difere de pluma. O valor implícito anual não é insumo automático de venda.

A [consulta completa por UF](https://apisidra.ibge.gov.br/values/t/1612/n3/all/v/216,214,215/p/2000-2025/c81/2713,2711,2716,2692,2702,2714,2708,2696,2689,2707)
cobriu 2000–2025, dez culturas, 27 UFs e três variáveis. Resposta bruta
SHA-256 `a6ff52727149d50a2c1094588fbdb92afd3296826c1d990d99d060ddc851e57a`.
Foram 21.060 células, incluindo 5.130 hífens tratados como marcadores.
O [auditor](../scripts/check_regional_history.py) consulta uma vez por tabela e reproduz
localmente as 6.750 combinações de anos consecutivos no Python e no leitor
JavaScript. Não é uma auditoria de todos os municípios. O Painel preserva a
amostra inicial de quatro produtos de MG em 2024. O acervo consultado não
é incorporado ao site.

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
