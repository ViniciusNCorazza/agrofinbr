# Indicadores regionais do IBGE

## Comparar o leite por vaca em dois anos

No [Painel de Minas Gerais](painel.html#ppm-leite-31-2025), use
**Comparar 2024 e 2025**. A produção de leite aumentou 2,94%.
No mesmo período, o número de vacas ordenhadas recuou 1,42%.
Com isso, a média anual passou de 3.254,23 para 3.398,31 L/vaca,
aumento de 4,43%. Use **Salvar relatório regional** para levar os
totais e as duas fontes junto com a comparação.

O [histórico local](#histórico-do-leite-por-vaca-ordenhada) combina a
produção da PPM 74, em mil litros, com as cabeças da PPM 94, variável 107.
O quadro principal continua identificando a tabela 74. A seção adicional
detalha as vacas ordenhadas e a média em cada ano. As consultas das duas
tabelas aparecem separadamente na proveniência e no arquivo salvo.
Relatórios JSON da CLI e a demonstração não incluem esse complemento.

Há 25 pares anuais por território, de 2000/2001 até 2024/2025, no
Brasil e nas 27 UFs. Todos os 700 pares têm volumes e contagens
positivos em ambos os anos. O cálculo usa os valores publicados para
cada território. Não se faz média entre UFs. Em 33 pares, arredondar
as médias antes de calcular a variação alteraria o último centésimo de
ponto percentual. No Acre em 2005/2006, o resultado com as quantidades
originais é +15,03%. Com as médias impressas, seria +15,02%.

A PPM inclui o leite que não foi vendido. Para comparar a propriedade,
[use a produção anual completa](livestock.md#comparar-a-produção-da-fazenda-com-a-região).

## Escolher qual ano simular

Depois de [comparar dois anos](#comparar-dois-anos-sem-internet), abra
**Qual rendimento quer simular?** no próprio quadro. A referência de
cada atalho corresponde à coluna daquele ano, mesmo se o histórico ou
o gráfico apontar para outro período. O [Plano](project.md#levar-um-dos-dois-anos-ao-plano)
abre em outra aba para conferência. Nenhuma entrada manual vai na URL.

Entre os 22.819 pares, 20.354 permitem simular os dois anos. Em fava
no PR e goiaba no MA em 2009/2010, somente 2009 tem rendimento
utilizável. Ao todo, 55 lavouras têm 21.448 referências distintas
nesses quadros. Os atalhos exigem área e quantidade positivas, cultura
do Plano e dados do histórico incorporado. Demonstrações, relatórios
importados, bovinos e leite ficam fora desse caminho da PAM. Para anos
isolados, use o botão de simulação no histórico quando disponível.

## Salvar o relatório regional

1. Abra [melão no Rio Grande do Norte](painel.html#pam-melao-24-2025).
   Use **Comparar 2024 e 2025**. Confira o produto, o local e os anos.
2. Selecione **Salvar relatório regional**. Abra o HTML baixado sem internet.
   Para guardar em PDF, use a opção de imprimir do navegador.
3. Confira a primeira tabela e depois veja os números na escala da fonte.
   A área colhida caiu de 18.930 para 13.254 ha. A quantidade produzida
   caiu 28,27%, de 505.212 para 362.378 t. O rendimento subiu 2,45%,
   de 26.688,43 para 27.341,03 kg/ha. A área diminuiu proporcionalmente
   mais que a produção. Os dados da PAM de 2025 são preliminares.

O HTML identifica a tabela e as variáveis do IBGE, as datas de coleta,
os marcadores originais e a consulta correspondente no SIDRA. A consulta
aparece como texto. A primeira tabela usa reais nominais para os totais
monetários e litros para o leite. A segunda preserva as escalas de mil
reais e mil litros. A correção pelo IPCA do gráfico não altera esse arquivo.

Só o quadro do histórico incorporado oferece essa opção. O relatório
exclui os campos da propriedade. Para um relatório de município ou de
outra consulta à API, use `agrofinbr regional` com `--html`. Um arquivo
gerado com dados atuais pode diferir do histórico local após revisões.

### Arredondamento das variações

O percentual usa a razão entre os dois indicadores antes do arredondamento.
No caso do rendimento, para quantidades Q e áreas A, calculamos
`100 × (Q2 × A1 − Q1 × A2) ÷ (Q1 × A2)` quando as duas áreas e a
produção inicial são positivas e a produção final está disponível.
Os empates no centésimo são arredondados para longe de zero. Por exemplo,
+228,125% resulta em +228,13% e −2,625% em −2,63%. A regra de exibição
vale para o Painel e o HTML Python. O JSON e o CSV da CLI preservam a
precisão de cálculo. Não use os números impressos com duas casas para
recalcular a variação.

## Comparar dois anos sem internet

Abra [laranja em São Paulo em 2002](painel.html#pam-laranja-35-2002)
e use **Comparar 2001 e 2002** no histórico. Confira o produto, o local
e os dois anos no quadro. A produção passou de 13.529.892 para
14.759.067 toneladas. Compare também a área colhida, o rendimento e o
valor por tonelada. Cada variação usa a referência do ano anterior.

- No [histórico](painel.html#historico), a comparação termina no ano de
  referência selecionado. Quando o indicador não tem seletor de ano, vale
  o último ano com dado no recorte. O botão indica ambos os anos. Não
  se pula um ano ausente para formar um par.
- **Anos disponíveis para comparação** aparece quando há outras opções
  para aquele produto e território. A lista usa a série completa. Trocar o
  período ali preserva o gráfico, os campos e a referência do Plano no
  histórico. **Voltar ao histórico** devolve o foco ao botão ou à atividade.
- O quadro usa valores nominais, mesmo quando o gráfico está em reais
  de 2025. O total monetário está em reais e o leite em litros. O efetivo
  bovino é contado em cabeças. Os valores por unidade são razões entre
  totais anuais. Confira a diferença entre esse indicador e o preço de venda.
- Ao substituir um relatório importado ou os dados digitados no comparador,
  confirme a troca ou cancele para manter as contas. Reabrir o mesmo par
  preserva os campos. O navegador não consulta a rede para abrir a comparação.
  Municípios continuam disponíveis por importação de JSON da CLI.

### Cobertura do quadro local em 29/12/2026

Das 81 lavouras, 65 têm pelo menos um par comparável. Quatorze têm
apenas 2025. Alfafa fenada e cana para forragem terminam em 1987,
antes da janela de comparação. Leite e bovinos também têm pares. Dos 22.819 pares, 1.571 são do
Brasil e 21.248 das UFs. A PAM 1612 fornece 10.710, a 1613 fornece 10.709
e as tabelas 74 e 3939 da PPM fornecem 700 cada. Mantêm-se os
[limites por produto](#pares-históricos-de-lavouras-permanentes).

Há seis pares parciais. Por exemplo, escolha fava no Paraná e o valor
da produção no histórico completo. Em 2009 havia R$ 4.627.000. Em 2010
a fonte publicou zero em mil reais e traços na área e na quantidade.
O quadro conserva o zero e deixa o rendimento e as razões monetárias de
2010 indisponíveis. Um zero nessa escala não informa o preço de venda.
A variação relativa fica em branco (—) se a base é zero ou ausente.

## Pares históricos de lavouras permanentes

A análise de dois anos da PAM 1613 parte dos conceitos da nota 2
(frutas em toneladas desde 2001) e da nota 4 (café em grão desde
2002). Para os 16 produtos já em toneladas até 2000, a comparação
2000/2001 é a primeira dentro do recorte da API. Para as 15 frutas,
o primeiro par começa em 2001 e termina em 2002. Para café total,
em 2002 e 2003. Não mesclar café em coco com café em grão. Os limites
das espécies de café e de produtos de introdução posterior permanecem
inalterados.

Cobertura adicional até o ano final de 2012 na base local, Brasil e
27 UFs. Cada linha de contagem corresponde a um produto, território e
ano final. Ano completo significa que há números para área colhida,
quantidade em toneladas e valor publicado naquele ano.

| Grupo | Pares possíveis | Ambos completos | Só anterior | Só atual | Nenhum completo |
| --- | ---: | ---: | ---: | ---: | ---: |
| 16 culturas já em toneladas | 5.376 | 1.630 | 45 | 42 | 3.659 |
| 15 frutas | 4.620 | 3.003 | 27 | 23 | 1.567 |
| Café em grão total | 280 | 181 | 6 | 1 | 92 |
| Total | 10.276 | 4.814 | 78 | 66 | 5.318 |

Dos 4.814 pares completos, 358 são nacionais e 4.456 estaduais.
Os 5.462 restantes têm lacunas em pelo menos um ano. As observações
disponíveis permanecem válidas isoladamente. Em 2010 há traços de
área e quantidade com valor de produção zero para algodão arbóreo no
RN, goiaba no MA e noz em SC. Em sete pares completos o valor monetário
anterior foi zero. A variação percentual sobre essa base fica indefinida.
A cobertura municipal requer consulta à fonte e não entra nas contagens.

Os grupos com limite mantido em 2012/2013 são arábica, canephora, açaí,
acerola, cupuaçu e graviola. Um ano admitido pode não ter dados.
Para conferir os limites, use a CLI conectada e abra o arquivo resultante
em **Comparar minha produtividade ou importar um relatório regional**.

```sh
agrofinbr regional grape 43 2001 > uva.json
agrofinbr regional orange 35 2002 > laranja.json
agrofinbr regional coffee 31 2003 > cafe.json
```

Os três primeiros pares foram conferidos no SIDRA em 29/12/2026 e
coincidiram com os valores incorporados. [Auditoria por lote](../DATA_SOURCES.md#2026-12-29--comparações-estaduais-da-pam).

## Melancia e melão desde 2001

No [Painel](painel.html#historico), a PAM 1612, classificação 81, cobre
melancia (2709) e melão (2710) de 2001 a 2025 em todos os agregados
de Brasil e UFs. Segundo a nota 2, antes de 2001 as quantidades eram
expressas em mil frutos e os rendimentos em frutos/ha. Desde 2001, são
toneladas e kg/ha. Usamos os anos compatíveis, sem converter o período
anterior. Para comparar dois anos consecutivos na API, o primeiro ano
final é 2002. Abacaxi permanece em mil frutos (nota 5). O valor da
produção não inclui no preço frete, taxas ou impostos (nota 11).
Resultados de 2025 preliminares, sujeitos a revisão (nota 12).

Variáveis 216 (ha), 214 (t) e 215 (mil reais nominais). Das 1.400
combinações de produto, ano e território, 685 de melancia e 463 de melão
têm os três valores positivos. Nas outras 252 faltam as três observações
(15 e 237 trios de traços). Não imputar zeros. As 11 combinações com
todas as UFs numéricas são de melancia. As somas de área e quantidade
coincidem com o Brasil. Em seis combinações, o total nacional de valor
difere da soma das UFs, entre −2 e +1 mil reais. Preservamos os agregados
nacionais, sem substituir pelos totais calculados.

Melancia no Brasil em 2001 teve 77.409 ha, 1.450.324 t e R$ 268.717 mil.
A média de R$ 3.471,39/ha equivale a R$ 14.498,79/ha a preços de 2025.
Melão no Rio Grande do Norte em 2025 teve 13.254 ha, 362.378 t e
R$ 727.466 mil. O rendimento foi de 27.341,03 kg/ha. As médias de
R$ 54.886,52/ha e R$ 2.007,48/t não substituem um preço contratado.

| IBGE · PAM 1612 em 29/12/2026 | UTC | Células | SHA-256 da resposta |
| --- | --- | ---: | --- |
| [Metadados 1612](https://servicodados.ibge.gov.br/api/v3/agregados/1612/metadados) | 16:16:58 | — | `19755ad7514b697fce888bc0331ba222181c5d421c0918635a86545abcc8b73c` |
| [Notas 1612](https://apisidra.ibge.gov.br/desctabapi.aspx?c=1612) | 16:17:01 | — | `540d85b4265abfae0e9b5cf13d705f0678fd5ffa529616771bc7fd0a57e4f650` |
| [Brasil](https://apisidra.ibge.gov.br/values/t/1612/n1/all/v/216,214,215/p/2001-2025/c81/2709,2710) | 16:17:11 | 150 | `252b622d149d90e9586f73e6a552786d5e83a83c9c3a70a2dc265963e5e74c69` |
| [27 UFs](https://apisidra.ibge.gov.br/values/t/1612/n3/all/v/216,214,215/p/2001-2025/c81/2709,2710) | 16:17:14 | 4050 | `43688c9a5ccecd977661ab62113c94bfc6cf705a07d50fcd1532351cbd486697` |

Condições dos agregados públicos do IBGE já registradas em 12/12/2026.
Sem distribuição de respostas brutas ou microdados. SHA-256 do JSON
compacto ordenado após inclusão

- PRODUCTION com vetores decodificados · `9c7ab9181033cab2517cb2fdaeb898a0a3f3ce85ef6b478109ceb25bb84c86f8`
- PAM_VALUES · `53a08569db2c3dd8034ad56963b9ed84d12f3fb813485abe5b3a9c8d0e88db4d`

## Histórico do leite por vaca ordenhada

Em **Leite**, escolha **Litros por vaca no ano** ou use o atalho do
[plano](projeto.html#guiado). A [comparação da fazenda](livestock.md#comparar-a-produção-da-fazenda-com-a-região)
usa os dados das [tabelas 74 e 94](#ppm-de-leite--coleta-de-2026-12-14).
O gráfico e o CSV cobrem Brasil e UFs em 1974–2025. Faltam TO em
1974–1988, MS em 1974–1977 e RR em 1990 e 1993. Não preencher essas
lacunas. A mudança percentual frente ao ano anterior só aparece com anos
consecutivos. O CSV inclui a tabela de origem das contagens e as cabeças
além do volume original em mil litros. O total financeiro na ficha do
ano é nominal, disponível desde 1995.

## Valor da produção animal e da aquicultura

No [histórico do Painel](painel.html#historico), selecione **Leite**,
**Brasil**, **Valor por litro (R$)**, últimos cinco anos e **Em reais de
2025 (IPCA)**. O valor anual médio passa de R$ 2,42/L em 2021 a R$ 2,44/L
em 2025. A alta real de 0,77% usa as razões antes do arredondamento.
Escolha **Valor da produção** para ver o total em mil reais. Abra a tabela
para conferir a quantidade e o total nominal ou baixe o recorte em CSV.

A Pesquisa da Pecuária Municipal (PPM) do IBGE cobre seis produtos na
[tabela 74](https://sidra.ibge.gov.br/tabela/74) e 23 categorias de
aquicultura na [3940](https://sidra.ibge.gov.br/tabela/3940). As séries
monetárias começam em 1995 e 2013, respectivamente, e terminam em 2025.
A série física da 74 continua desde 1974. A tabela 3939 mede rebanhos.
O efetivo em cabeças não entra no cálculo de valor da produção.

| Brasil em 2025 | Total em mil R$ | Quantidade do IBGE | Média implícita |
| --- | ---: | ---: | ---: |
| Leite | 89.486.889 | 36.684.276 mil litros | R$ 2,44/L |
| Ovos de galinha | 36.390.062 | 5.735.701 mil dúzias | R$ 6,34/dúzia |
| Mel de abelha | 1.216.769 | 71.329.020 kg | R$ 17,06/kg |
| Alevinos | 588.612 | 1.984.806 milheiros | R$ 296,56/milheiro |

- Divida o total em mil reais por mil litros ou mil dúzias. Os fatores
  de mil se cancelam. Para quilogramas e milheiros multiplique o
  numerador por 1.000. Alevinos, larvas e pós-larvas de camarão e
  sementes de moluscos mantêm o milheiro como unidade final.
- Use a mesma categoria, local e ano nas duas variáveis. A correção de
  poder de compra segue o [método anual](#comparar-anos-em-reais-de-2025).
  Um único arredondamento, com meio centavo para cima. Na série da carpa
  no Piauí em 2018, R$ 17 mil e 1.600 kg dão R$ 10,63/kg no ano ou
  R$ 15,43/kg em reais de 2025.
- Há 8.753 valores positivos, 23 zeros e 4.804 traços em 13.580 células.
  O traço não entra na conta. Há 8.773 razões válidas, 21 delas zero na
  escala publicada. Isso não comprova venda a preço zero. Ovos de codorna
  no Tocantins em 2025 têm total de mil reais e zero mil dúzias. Lã em
  PA e TO em 1996 tem dois zeros. Nesses três casos não há razão.
- Preserve o Brasil publicado. Em 63 dos 84 pares de produto e ano com
  todas as UFs numéricas, o Brasil difere da soma delas. As diferenças
  vão de −3 a +4 mil reais. A média depende da composição da produção,
  do tamanho e do tipo de produto. Não é cotação, receita recebida,
  custo nem valor a lançar automaticamente na venda.

### Coleta monetária da PPM em 2026-12-17

Variável 215 em mil reais, classificação 80 na 74 e 654 na 3940.
Reuso das quantidades do histórico físico, sem nova coleta de volumes.
O verificador `scripts/check_production_history.py` confere localmente
as chaves, dimensões, marcadores e SHA-256 dos vetores ordenados
`e45288646dd918781ace67c236f0e00b2eaea0c5f53ae5bd3b2458ed452d1af0`.
A opção `--online` também confronta os lotes com o SIDRA.

| Consulta IBGE | UTC (2026-12-17) | Células | SHA-256 da resposta |
| --- | --- | ---: | --- |
| [Metadados 74](https://servicodados.ibge.gov.br/api/v3/agregados/74/metadados) | 13:54:32 | — | `495aaf13d9eeb7b1fcfe1d7887bd149409cf18fd02fd90bee327589c134021d3` |
| [Metadados 3940](https://servicodados.ibge.gov.br/api/v3/agregados/3940/metadados) | 13:54:32 | — | `66cd11b90bbaa369fc6a7bc02c93bf9b2a3c829173537715eb46d83b80b5879b` |
| [74 · Brasil · 6 categorias, lote 1](https://apisidra.ibge.gov.br/values/t/74/n1/all/v/215/p/1995-2025/c80/2682,2685,2686,2687,2683,2684) | 13:54:53 | 186 | `d421c8a3210c9eba48ea022e0578e2101e3db754f4e5974afed64915e39e6f13` |
| [74 · UF · 6 categorias, lote 1](https://apisidra.ibge.gov.br/values/t/74/n3/all/v/215/p/1995-2025/c80/2682,2685,2686,2687,2683,2684) | 13:54:54 | 5022 | `b45f5434f6a18af9a4f50ef0090b8649c465b970fabdffea75792828a3ecacd5` |
| [3940 · Brasil · 10 categorias, lote 1](https://apisidra.ibge.gov.br/values/t/3940/n1/all/v/215/p/2013-2025/c654/32861,32865,32866,32867,32868,32869,32870,32871,32872,32873) | 13:54:55 | 130 | `f1375564521b8efad1128346029c8d9062cb524ed26a7c22c894dae567740a7b` |
| [3940 · Brasil · 10 categorias, lote 2](https://apisidra.ibge.gov.br/values/t/3940/n1/all/v/215/p/2013-2025/c654/32874,32875,32876,32877,32878,32879,32880,32881,32886,32887) | 13:54:55 | 130 | `369c7ba8352f855bd6dc3d8cb6a64c203d51c2e36b18ef1b3d4306b59d97431d` |
| [3940 · Brasil · 3 categorias, lote 3](https://apisidra.ibge.gov.br/values/t/3940/n1/all/v/215/p/2013-2025/c654/32888,32889,32890) | 13:54:55 | 39 | `d316bbd070551bcf2f8f35066f6e18378ee6619a9f838433ebb12cc6677ea01c` |
| [3940 · UF · 10 categorias, lote 1](https://apisidra.ibge.gov.br/values/t/3940/n3/all/v/215/p/2013-2025/c654/32861,32865,32866,32867,32868,32869,32870,32871,32872,32873) | 13:54:55 | 3510 | `232b622cd9676021fe0bf7db53fa153a9ef0a24452da757fd1b1daa7930bdacc` |
| [3940 · UF · 10 categorias, lote 2](https://apisidra.ibge.gov.br/values/t/3940/n3/all/v/215/p/2013-2025/c654/32874,32875,32876,32877,32878,32879,32880,32881,32886,32887) | 13:54:55 | 3510 | `4a51b1f9659f7310d3d9832d69660dc2aff2265d217dc97ed319fea98a67dcf5` |
| [3940 · UF · 3 categorias, lote 3](https://apisidra.ibge.gov.br/values/t/3940/n3/all/v/215/p/2013-2025/c654/32888,32889,32890) | 13:54:56 | 1053 | `cba585aad8972d4ffe9eddc6bd9b7481fccf204fcbaddf90b608800f80124cec` |

## Conferir a referência do plano

No [plano](projeto.html#guiado), abra uma lavoura e a consulta de
rendimento do IBGE. Escolha o local e o ano. **Conferir no Painel** abre
outra aba nesse recorte, com foco no ano. A mesma consulta aparece nas
premissas do resultado quando a média regional foi aplicada. Para chegar
pelo Painel, abra **Consultar um ano e comparar minha produtividade** em
um indicador físico da lavoura. Escolha um ano com rendimento positivo.

A [ficha da soja no Paraná em 2025](painel.html#pam-soja-41-2025)
mostra o rendimento em kg/ha e os agregados anuais. O valor da produção,
quando disponível, está em mil reais nominais, com razões em R$/ha e
R$/t. Antes de 1995 nas temporárias, a ficha indica o início da série
monetária. Nos demais anos, distingue marcadores e zero na escala publicada.

O atalho **Simular média regional** abre o plano com a referência pública.
Confira a produtividade e a unidade antes de aplicar. O trabalho anterior
fica na aba original. Apenas o identificador da lavoura, o território e o
ano vão no endereço. Preços, áreas e resultados da fazenda ficam de fora.

## Comparar anos em reais de 2025

No [Painel](painel.html#historico), escolha uma lavoura, um produto animal ou da
aquicultura e um indicador monetário. Em **Poder de compra**, selecione **Em reais de 2025 (IPCA)**.
O gráfico, a tabela e o CSV passam a usar o poder de compra médio de
2025. A tabela e o CSV conservam o total original em mil reais do ano.
A opção inicial é nominal. Voltar para área, produção ou rendimento
restaura a opção inicial.

Para a soja do Paraná, escolha valor por hectare e os últimos cinco anos.
O indicador passa de R$ 10.985,21 em 2021 para R$ 7.282,14 em 2025,
queda de 33,71% após a correção. Nos últimos dez anos, o ponto inicial
é 2016, com R$ 5.444,24, e a variação é de +33,76%. A comparação é entre
os dois anos indicados, sem interpolação. Observe os anos sem informação
e a influência da escolha do período. A variação não é anualizada.

### Cálculo e limites

O AgroFinBR aplica a razão entre duas médias anuais do [número-índice
nacional do IPCA](market.md#ipca-de-novembro-de-2026), de acordo com o
apêndice do [Ipea, TD 2439, pp. 37–38](https://repositorio.ipea.gov.br/handle/11058/8934).
Como cada média usa doze meses completos, os divisores se cancelam. Use
o valor nominal multiplicado pela soma dos índices de 2025 e dividido
pela soma do ano da observação. Para 1995, o fator é 87.610,10 dividido
por 13.693,97. O resultado corrigido é uma estimativa do AgroFinBR.

- Use os níveis mensais do índice. As taxas de inflação mensais não
  entram na soma. Os 372 meses completos de janeiro de 1995 a dezembro
  de 2025 excluem os anos parciais de 1994 e 2026.
- Para as lavouras, multiplique o total em mil reais também por mil e
  divida pela área ou tonelagem antes de arredondar ao centavo.
  A variação percentual usa os extremos válidos do recorte sem
  arredondamentos intermediários. Se o primeiro for zero ou houver
  menos de dois, omite-se a porcentagem.
- O IPCA nacional acompanha o consumo das famílias. Ele não mede a
  inflação de insumos agrícolas. A [metodologia da PAM, pp. 23–24](https://biblioteca.ibge.gov.br/visualizacao/instrumentos_de_coleta/doc3557.pdf)
  considera a concentração da colheita. A média anual não recompõe o
  mês de cada venda ou recebimento da fazenda. O indicador continua
  sem medir receita realizada, margem ou preço contratado.
- O CSV com sufixo `-ipca-2025` acrescenta as somas dos doze índices
  do ano observado e do ano de referência e o ano-base. Estão na mesma
  linha do valor nominal original. Os campos calculados permanecem vazios
  quando falta um dado necessário. O CSV nominal permanece disponível.

## Valor da produção no Painel

Em [Histórico](painel.html#historico), selecione uma lavoura, o Brasil
ou uma UF e um dos três indicadores monetários. Confira os anos e os dados
de origem na tabela. O CSV leva o valor publicado, a área, a quantidade
produzida e o resultado do indicador. As opções de rendimento, produção
e área mantêm o CSV físico anterior.

Exemplo de soja no Paraná em 2025. O IBGE informa 42.532.361 mil reais,
5.840.639 ha colhidos e 21.292.721 t. São R$ 7.282,14 por ha e R$ 1.997,51
por tonelada. O valor implícito anual não é uma cotação. O plano aceita
o rendimento pelo atalho em kg/ha e exige uma escolha separada de preço.

- A variável 215 da PAM usa mil reais nominais. As razões multiplicam
  por 1.000 e dividem pela área colhida em ha ou pela produção em t do
  mesmo ano, categoria e território. Há um arredondamento ao centavo,
  com empates para cima. A linha é interrompida quando falta um valor.
  Confira a inflação antes de comparar anos. A série não mede margem.
- Temporárias desde 1995, primeiro ano civil completo do real,
  exceto [melancia e melão](#melancia-e-melão-desde-2001) desde 2001. Permanentes desde 1995, 2001 ou 2002 conforme a cultura.
  Não encadear meses em moedas diferentes ou unidades incompatíveis.
  Café total e espécies ficam separados. Preserve cada agregado publicado.
- Nas 66.080 células de 81 categorias por 28 locais, há 25.548 positivos,
  25 zeros, 25.891 traços e 14.616 reticências. Por indicador, 25.566
  razões têm denominador positivo, incluindo 18 zeros. Um zero na escala
  de mil reais não comprova venda por preço zero. Para algodão herbáceo
  no Amazonas, 1 ha e 1 t em ambos os anos, o valor de 2005 é um traço
  e o de 2006 é zero. Para sorgo no RN em 1998, os três zeros não geram
  razão. Nenhuma imputação.
- Na conferência independente, das 226 combinações de produto e ano com
  Brasil e todas as UFs numéricos, 163 tiveram diferença na soma das UFs,
  de −3 a +15 mil reais ao subtrair a soma estadual do valor nacional. Em 30 de 117 trios de
  café, a soma das espécies diferiu em mil reais do total. Pequenos
  denominadores e valores extremos pedem consulta à fonte. Em MG, o
  registro de fumo em 2003 combina 1.037 t com apenas mil reais. O
  painel preserva o registro. Não usar essa razão como preço contratado.

### Lavouras permanentes antes de 2002

Brasil e UFs, IBGE, SIDRA, PAM 1613. No [Painel](painel.html#historico)
escolha toda a série. Em 1974, a uva no RS teve 342 mil t em 35 mil ha.
A produtividade foi de 9.771,43 kg/ha. O histórico monetário começa em
1995, com R$ 6.288,65/ha naquele ano, ou R$ 40.232,98/ha a preços de
2025. A laranja do PR em 2001 teve 302.306 t, 13.712 ha e R$ 69.416 mil.
Os R$ 229,62/t são uma média regional do ano, sem frete, taxas e impostos
no preço da PAM. Consulte as notas 2 a 5, 10 e 11 abaixo. Os resultados
de 2025 são preliminares.

- Em 16 categorias, as variáveis 216 (ha) e 214 (t) começam em 1974
  para nove, 1981 para quatro e 1988 para três. Variável 215 desde 1995.
- Em outras 15, a unidade passou de mil frutos ou mil cachos de banana
  para toneladas em 2001. Mantemos apenas 2001 em diante, mesmo se o
  serviço devolver um rótulo uniforme. Não usamos os fatores do documento
  de transição para reconstruir as safras anteriores.
- Café em coco até 2001 e em grão a partir de 2002. As espécies aparecem
  desde 2012. Mantemos o corte anterior. O coco-da-baía segue em mil
  frutos, fora do cálculo em toneladas. O recorte municipal não mudou.

Coleta de 22/12/2026. As doze consultas de produção acrescentam 11.004
pares de área e quantidade. Há 3.091 rendimentos calculáveis, 7.682
pares com traços e 231 com reticências. As 3.556 células de valor
incluem 1.247 positivos, dois zeros e 2.307 traços. Os dois zeros
são de figo em 2001 no ES e MT. Não transformar ausências em zeros.
O [Plano](project.md#conferir-anos-anteriores-no-plano) ganha 2.727
referências de 27 culturas. As demais observações ficam no Painel.

| IBGE · fonte de 22/12/2026 | UTC | Células | SHA-256 dos bytes |
| --- | --- | ---: | --- |
| [Metadados 1613](https://servicodados.ibge.gov.br/api/v3/agregados/1613/metadados) | 17:27:36 | — | `e4249e3831ab75f415da6ccdf3f09b1289b15d5800ad0187767dd7e02a4583ce` |
| [Notas da tabela 1613](https://apisidra.ibge.gov.br/desctabapi.aspx?c=1613) | 17:27:39 | — | `833e3d9d257835307d50af5093a9775c91a09d0a6eb8bb0616fc9b8ab833aa92` |
| [Mudança de unidade das frutas](https://sidra.ibge.gov.br/content/documentos/pam/AlteracoesUnidadesMedidaFrutas.pdf) | 17:27:59 | — | `d827c5505aa65bda685f8be34643597b867aa6941a0ca6c422f708dfc389b60c` |
| [Teste de unidade, Brasil](https://apisidra.ibge.gov.br/values/t/1613/n1/all/v/214/p/2000,2001,2002/c82/2717,2720,2723,2748,2722) | 17:28:04 | 15 | `a58f16b6a09fe73470f9185cacb54ea461a5bc5e265388e51d199726504aaaf6` |
| [Brasil · 1974–2001 · ha e t · lote 1](https://apisidra.ibge.gov.br/values/t/1613/n1/all/v/216,214/p/1974-2001/c82/2718,2719,2722,2726,2740) | 17:28:31 | 280 | `027b0bcab493e756dca30d33cb34e51b4f9d3418bdc3ca366e425eff79265ae8` |
| [Brasil · 1974–2001 · ha e t · lote 2](https://apisidra.ibge.gov.br/values/t/1613/n1/all/v/216,214/p/1974-2001/c82/2743,2744,2746,2748) | 17:28:31 | 224 | `e536b3bc78f8499c1a90355ab6181f630210d01900aa107b9a002cb3d9622431` |
| [Brasil · 1981–2001 · ha e t](https://apisidra.ibge.gov.br/values/t/1613/n1/all/v/216,214/p/1981-2001/c82/2721,2729,2732,90001) | 17:28:32 | 168 | `82513aebe64f98d965a7af2e58365f8fbcfc9041e536aec6d95d1597d4a98366` |
| [Brasil · 1988–2001 · ha e t](https://apisidra.ibge.gov.br/values/t/1613/n1/all/v/216,214/p/1988-2001/c82/2725,2728,2747) | 17:28:32 | 84 | `069e3fd2bf43887d10f2739daf5005db671001952788ce292cb89860eace8172` |
| [Brasil · 1995–2001 · mil R$](https://apisidra.ibge.gov.br/values/t/1613/n1/all/v/215/p/1995-2001/c82/2718,2719,2722,2726,2740,2743,2744,2746,2748,2721,2729,2732,90001,2725,2728,2747) | 17:28:33 | 112 | `16f3427a3f09e8948adadf44eb004733b1fe51bd40782904b3b6ef113db2a1bb` |
| [Brasil · 2001 · ha, t e mil R$](https://apisidra.ibge.gov.br/values/t/1613/n1/all/v/216,214,215/p/2001/c82/2717,2720,2724,2730,2731,2733,2734,2735,2736,2737,2738,2739,2741,2742,2745) | 17:28:38 | 45 | `f877b61b7904d236fe7365f39509474188c2c967e6dd25c01465850b8c77a0e1` |
| [UF · 1974–2001 · ha e t · lote 1](https://apisidra.ibge.gov.br/values/t/1613/n3/all/v/216,214/p/1974-2001/c82/2718,2719,2722,2726,2740) | 17:28:39 | 7560 | `bdc1b1d51537b1e8d91909d49779d366fa0507028bfa56c65480fe36c5abe936` |
| [UF · 1974–2001 · ha e t · lote 2](https://apisidra.ibge.gov.br/values/t/1613/n3/all/v/216,214/p/1974-2001/c82/2743,2744,2746,2748) | 17:28:41 | 6048 | `cd047d2cdde37f5d7b3399a3380f913abc8766cac1cd8231f04617ac3612d813` |
| [UF · 1981–2001 · ha e t](https://apisidra.ibge.gov.br/values/t/1613/n3/all/v/216,214/p/1981-2001/c82/2721,2729,2732,90001) | 17:28:41 | 4536 | `4fa8eaf4c1fe94ed362085b6132c6702f2aa37d5d7933f3ac14fac0c7981ad98` |
| [UF · 1988–2001 · ha e t](https://apisidra.ibge.gov.br/values/t/1613/n3/all/v/216,214/p/1988-2001/c82/2725,2728,2747) | 17:28:42 | 2268 | `78dbd1c793ba2b28706a6c94afff28c511971b0b14f6c1edc409f5ce81b19b9a` |
| [UF · 1995–2001 · mil R$](https://apisidra.ibge.gov.br/values/t/1613/n3/all/v/215/p/1995-2001/c82/2718,2719,2722,2726,2740,2743,2744,2746,2748,2721,2729,2732,90001,2725,2728,2747) | 17:28:43 | 3024 | `61e62d8493424fc972615bd81988a60e9dbaf204dbcde005e8e71498c9fc98ad` |
| [UF · 2001 · ha, t e mil R$](https://apisidra.ibge.gov.br/values/t/1613/n3/all/v/216,214,215/p/2001/c82/2717,2720,2724,2730,2731,2733,2734,2735,2736,2737,2738,2739,2741,2742,2745) | 17:28:46 | 1215 | `0b30302d23acbc73dd66d0e133724d16dcc124ab5577e015e4377719411c7084` |

### Coleta monetária de 2026-12-17

IBGE, SIDRA, PAM 1612 e 1613. Área e quantidade da coleta de 13/12,
valor nominal de 17/12. As revisões podem ocorrer em momentos diferentes.
Vetor compacto com início por tabela, ordem anual crescente e campo
vazio para o marcador `...`. SHA-256 canônico
`0761ea4d978d56ed7ae28c145b1bb2c7bddc006dce7d3af1e2d0361b973bb9a4`.
Verifique com `PYTHONPATH=src python scripts/check_production_history.py`.
A opção `--online` compara os dados incorporados com os agregados públicos.

| Consulta SIDRA da variável 215 | Células | SHA-256 dos bytes recebidos |
| --- | ---: | --- |
| [1 · 1612 · Brasil](https://apisidra.ibge.gov.br/values/t/1612/n1/all/v/215/p/1995-2025/c81/2713,2711,2716,2692,2702,2714,2708,2696,2689,2707) | 310 | `c41db108c916d080778469725295bc485ae8500e766d614180f729fb7fd6b527` |
| [2 · 1612 · Brasil](https://apisidra.ibge.gov.br/values/t/1612/n1/all/v/215/p/1995-2025/c81/83374,40471,83375,2690,2691,2693,2694,2695,40470,83384) | 310 | `1a44cb676d6648f386c2512aafc1a4d050ce6250337b4301b6e7ed6b64197986` |
| [3 · 1612 · Brasil](https://apisidra.ibge.gov.br/values/t/1612/n1/all/v/215/p/1995-2025/c81/2697,83381,2698,2699,83379,2700,2701,2703,83383,109179) | 310 | `77313b43983bd5b27be20a251ab2cea4056d978a4e6878558518318a2d5716d5` |
| [4 · 1612 · Brasil](https://apisidra.ibge.gov.br/values/t/1612/n1/all/v/215/p/1995-2025/c81/83382,2704,2705,2706,83377,83378,83376,2712,83380,2715) | 310 | `646bda3e865aab7750615a597e0b8555e01968d7e23156741506edb2daad227f` |
| [5 · 1612 · Brasil](https://apisidra.ibge.gov.br/values/t/1612/n1/all/v/215/p/1995-2025/c81/109180) | 31 | `f492ef48eac64bc92fd81165d0bc99b3ae2fecd6d4ce9135ac073530ec74888d` |
| [6 · 1612 · UF](https://apisidra.ibge.gov.br/values/t/1612/n3/all/v/215/p/1995-2025/c81/2713,2711,2716,2692,2702,2714,2708,2696,2689,2707) | 8370 | `b3fe6a75fe7e9023c07c3b78940aeeac145dd532e90129ebb8e76788ad588f36` |
| [7 · 1612 · UF](https://apisidra.ibge.gov.br/values/t/1612/n3/all/v/215/p/1995-2025/c81/83374,40471,83375,2690,2691,2693,2694,2695,40470,83384) | 8370 | `eeed3ff4608327b0885f6005c140dbb812b5840bfe4e40ffc72bddeb75a7a559` |
| [8 · 1612 · UF](https://apisidra.ibge.gov.br/values/t/1612/n3/all/v/215/p/1995-2025/c81/2697,83381,2698,2699,83379,2700,2701,2703,83383,109179) | 8370 | `900359907646426c55db47c6f9da18c3e32e2aeba288a96837d1faacc2fe560c` |
| [9 · 1612 · UF](https://apisidra.ibge.gov.br/values/t/1612/n3/all/v/215/p/1995-2025/c81/83382,2704,2705,2706,83377,83378,83376,2712,83380,2715) | 8370 | `ab58107a45940de31ddf1ceea02c0665cb697b3f011d3c7a1329aea4dfc55017` |
| [10 · 1612 · UF](https://apisidra.ibge.gov.br/values/t/1612/n3/all/v/215/p/1995-2025/c81/109180) | 837 | `d58b70da5e94960cba979d2e3654dd59f5090f813ed062249b4479a359acb758` |
| [11 · 1613 · Brasil](https://apisidra.ibge.gov.br/values/t/1613/n1/all/v/215/p/2002-2025/c82/2723,31619,31620,2722,2733,2720,2748,2735,45981,2737) | 240 | `cd5543dc0589051925b3c53494f60f18ae86addde53cb4e1554cc4d9bec6ac99` |
| [12 · 1613 · Brasil](https://apisidra.ibge.gov.br/values/t/1613/n1/all/v/215/p/2002-2025/c82/2734,2736,2717,2718,83385,2719,2721,2724,2725,2726) | 240 | `36e672ede37783606d5efc02bacfc820922d92ea47430aa398517b7a3bd447ae` |
| [13 · 1613 · Brasil](https://apisidra.ibge.gov.br/values/t/1613/n1/all/v/215/p/2002-2025/c82/83386,2728,2729,2730,2731,83387,2732,2738,2739,2740) | 240 | `5ed3c73784fe57f8b634e2b96f5ce5a3db24dad283bb3f1778d19913438a58f6` |
| [14 · 1613 · Brasil](https://apisidra.ibge.gov.br/values/t/1613/n1/all/v/215/p/2002-2025/c82/90001,2741,2742,2743,2744,2745,2746,2747) | 192 | `6bca5e521143e6f7cd48546c991d8380e734e3a9dcfd05c878c5c1709a36c734` |
| [15 · 1613 · UF](https://apisidra.ibge.gov.br/values/t/1613/n3/all/v/215/p/2002-2025/c82/2723,31619,31620,2722,2733,2720,2748,2735,45981,2737) | 6480 | `c210f96878373bcb76b9983e8944b8320a563a22fa21b72d1f1a4b26a61c50ec` |
| [16 · 1613 · UF](https://apisidra.ibge.gov.br/values/t/1613/n3/all/v/215/p/2002-2025/c82/2734,2736,2717,2718,83385,2719,2721,2724,2725,2726) | 6480 | `4727a99066ee7a361a66237477635e8281c5756714cca8e6e0274d820ba6de41` |
| [17 · 1613 · UF](https://apisidra.ibge.gov.br/values/t/1613/n3/all/v/215/p/2002-2025/c82/83386,2728,2729,2730,2731,83387,2732,2738,2739,2740) | 6480 | `8b30baf1822c7eb2d8fc3da6214b33423fba5af5dce4bc3b34a2bcfc28da37db` |
| [18 · 1613 · UF](https://apisidra.ibge.gov.br/values/t/1613/n3/all/v/215/p/2002-2025/c82/90001,2741,2742,2743,2744,2745,2746,2747) | 5184 | `277794979d442c68c53217bb1f44df32a466223bc09c19a6db0a6ff1107908ac` |

## Culturas do Painel no plano

Na edição de 29/12/2026 há 120 categorias no histórico, sendo 81 agrícolas.
O Plano usa 69 delas, incluindo 53 com venda em kg. São 33.710 pares
de área e quantidade com rendimento positivo. Os 47.994 pares restantes
não geram uma referência. [Melancia e melão](#melancia-e-melão-desde-2001)
mantêm os mesmos códigos e unidades nas duas páginas.

Em 2026-12-17, 67 das 79 categorias da PAM ganharam ou mantiveram o
atalho de rendimento. Critério de inclusão nesta edição do guia · área
colhida e produção nacional positivas em 2025, preservando os cafés por
espécie. O café total e as 11 séries sem o par positivo em 2025 continuam
disponíveis para consulta no Painel. Os 118 produtos do histórico regional
permanecem disponíveis com o mesmo histórico físico.

As [51 inclusões](../scripts/guide_crops.py) usam kg/ha e preço próprio
em R$/kg. Incluem 21 temporárias e 30 permanentes. O cálculo usa toneladas
produzidas × 1.000 ÷ hectares colhidos com arredondamento único ao centésimo.
O CSV identifica a lavoura no código da unidade, por exemplo
`algodao_caroco_kg` e `milho_verde_kg`. A identificação do produto segue
o [catálogo do IBGE](https://sidra.ibge.gov.br/tabela/1612) e os nomes
do Painel. Confira o tipo de produto antes de usar a média.

## PPM de leite · coleta de 2026-12-14

A consulta no planejamento combina a produção da [tabela 74](https://sidra.ibge.gov.br/tabela/74)
com as vacas ordenhadas da [tabela 94](https://sidra.ibge.gov.br/tabela/94).
IBGE, Brasil e 27 UFs, 1974–2025. A variável 107 está em cabeças e a
106, categoria 2682, em mil litros. Em 1.456 pares possíveis há 1.435
indicadores calculáveis e 21 ausências, armazenadas como campos vazios.
Não interpolar. Veja o [método](livestock.md).

| Resposta da API de agregados | SHA-256 dos bytes recebidos |
| --- | --- |
| [94 · vacas ordenhadas](https://servicodados.ibge.gov.br/api/v3/agregados/94/periodos/all/variaveis/107?localidades=N1%5Ball%5D%7CN3%5Ball%5D) | `4966ecec68fa174aaab2568eaf88c858e81231833fed3dd5c0a4643029a0b0f2` |
| [74 · leite](https://servicodados.ibge.gov.br/api/v3/agregados/74/periodos/all/variaveis/106?localidades=N1%5Ball%5D%7CN3%5Ball%5D&classificacao=80%5B2682%5D) | `14eb4fa96a62471e8e3b3808d5ddace312216efde360bccd913aa5f52c2e466d` |

O verificador de produção compara o leite com o Painel, confere o hash
normalizado e, em modo online, confronta as vacas com o SIDRA em
[nível nacional](https://apisidra.ibge.gov.br/values/t/94/n1/all/v/107/p/1974-2025)
e [estadual](https://apisidra.ibge.gov.br/values/t/94/n3/all/v/107/p/1974-2025).
São canais do mesmo produtor estatístico.

## Histórico local no Painel · coleta de 2026-12-13

Fonte dos agregados de produção física · IBGE, SIDRA, PAM e PPM. Brasil e
27 UFs em 118 categorias. Os intervalos indicam o período consultado. A
disponibilidade varia por produto, local e ano.

- PAM 1612, 41 lavouras temporárias de 1974 a 2025. PAM 1613, 38
  permanentes de 2002 a 2025, com café por espécie a partir de 2012 e
  açaí a partir de 2015. Os códigos constam da tabela da API abaixo.
  Consultamos área colhida (216, ha) e quantidade produzida (214, t).
  O corte comum das permanentes evita encadear mudanças de unidade de
  frutas e de apresentação do café. A [ampliação de 22/12](#lavouras-permanentes-antes-de-2002)
  detalha o que foi incorporado depois dessa coleta.
- PPM 3939, variável 105, de 1974 a 2025, em cabeças. Bovinos, búfalos,
  equinos, suínos totais e matrizes, caprinos, ovinos, galináceos totais,
  galinhas e codornas. Não somar totais aos subgrupos.
- PPM 74, variável 106, de 1974 a 2025. Leite em mil litros, ovos de
  galinha e de codorna em mil dúzias, mel de abelha, casulos do bicho-da-seda
  e lã em kg.
- [PPM 3940](https://sidra.ibge.gov.br/tabela/3940), variável 4146,
  classificação 654, 2013–2025. Foram incorporadas 23 categorias de
  aquicultura, 20 em kg e três em milheiros (alevinos, larvas e pós-larvas
  de camarão, sementes de moluscos). Excluídos 79366, agregado de peixes
  com unidade ausente em parte do intervalo, e 32891 sem medida física.
  São 4.994 números positivos e 3.378 traços em 8.372 células.

Segundo a [PAM](https://www.ibge.gov.br/estatisticas/economicas/agricultura-e-pecuaria/9117-producao-agricola-municipal-culturas-temporarias-e-permanentes.html),
14 categorias começaram em 2025 (83374 a 83387). Centeio, ervilha, juta,
linho, rami, chá-da-índia, marmelo e tungue tiveram a série encerrada.
Um ponto isolado não sustenta uma tendência. Em 13/12 ficaram fora melancia e melão,
incorporados em 29/12. Continuam de fora abacaxi e coco-da-baía em mil frutos,
agregados sem rendimento comparável ou as antigas séries de látex líquido
e caju. Não confunda milho verde com milho em grão.

Em **Consultar um ano e comparar minha produtividade**, escolha um ano do recorte
com razão positiva, informe kg e ha e compare. A diferença é kg ÷ ha menos
o rendimento de referência. A relativa divide a diferença pela referência
e multiplica por 100. Trocar o ano limpa o resultado. Mudar de cultura
também limpa as entradas. Em **Rendimento**, o atalho de simulação para
as 69 culturas compatíveis leva apenas cultura, local e ano públicos.
[No plano](project.md#laranja-canola-girassol-e-mamona), a laranja usa
t/ha e as três oleaginosas adicionais usam sacas de 60 kg por hectare.

Das 202.132 células físicas, 87.523 são positivas e 151 contêm zero numérico.
Preservamos os 66.894 sinais `-` e os 47.564 sinais `...` nos dados de
origem do CSV. O traço pode indicar zero absoluto na convenção da fonte.
Por cautela, o painel só calcula sobre números explícitos. Não interpola
nem transforma símbolos em números. O CSV distingue os campos de origem
do valor do indicador, que fica vazio quando não calculável.

Com toneladas numéricas e área colhida positiva, kg/ha = t × 1.000 ÷ ha.
O plano divide também pelo peso da saca (50 kg no arroz, 60 nas demais
lavouras em sacas) ou por 1.000 para obter t/ha na cana, na mandioca e na laranja, sem arredondamento intermediário. Arredonda para o centésimo
mais próximo, elevando empates, e pede confirmação. A média regional não
prevê a produtividade da fazenda. O histórico local não contém preços de venda
nem municípios. O valor anual da produção tem recorte próprio.

[Política de dados e atribuição](../DATA_SOURCES.md). As consultas abaixo
identificam o recorte de cada tabela. Apenas os agregados normalizados
integram o Painel. Para repetir a comparação de todas as células e da cópia
parcial do plano, rode `PYTHONPATH=src python scripts/check_production_history.py --online`.
O SHA-256 do conjunto normalizado na serialização do verificador é
`c45a44ed07c38d3721a600d7dde9b844c6f62f10fe086e709e09c6876092ddfb`.
Uma revisão pelo IBGE exige examinar as diferenças antes de atualizar a base.

| Consulta SIDRA | Células | SHA-256 da resposta na coleta |
|---|---:|---|
| [1 · 1612 · Brasil](https://apisidra.ibge.gov.br/values/t/1612/n1/all/v/216,214/p/1974-2025/c81/109180) | 104 | `c3f7f892ab25b80b7984ff57e21751a9d053646821fb511e28710a5ff9ba72e8` |
| [2 · 1612 · Brasil](https://apisidra.ibge.gov.br/values/t/1612/n1/all/v/216,214/p/1974-2025/c81/2697,83381,2698,2699,83379,2700,2701,2703,83383,109179) | 1040 | `b09e85b073db15351e58142fd9466b97b53fa1990c3def6a7f242ab96a089432` |
| [3 · 1612 · Brasil](https://apisidra.ibge.gov.br/values/t/1612/n1/all/v/216,214/p/1974-2025/c81/2713,2711,2716,2692,2702,2714,2708,2696,2689,2707) | 1040 | `883afbe4779e36190b57065393d4e4d8ab26cda449fb88c4196080669383399e` |
| [4 · 1612 · Brasil](https://apisidra.ibge.gov.br/values/t/1612/n1/all/v/216,214/p/1974-2025/c81/83374,40471,83375,2690,2691,2693,2694,2695,40470,83384) | 1040 | `109f672a2830103101b636eac8a69697c5086f69dbafe06e7c56d4a529064260` |
| [5 · 1612 · Brasil](https://apisidra.ibge.gov.br/values/t/1612/n1/all/v/216,214/p/1974-2025/c81/83382,2704,2705,2706,83377,83378,83376,2712,83380,2715) | 1040 | `156b67fd5184ef22ccd2ce42a5c08b733bb9968773ef6e22c79ba7083b781b09` |
| [6 · 1612 · UF](https://apisidra.ibge.gov.br/values/t/1612/n3/all/v/216,214/p/1974-2025/c81/109180) | 2808 | `7ba7406825dcea3eddb25195a779b9cdd750f653ea2b3093d34ee05d601e07a8` |
| [7 · 1612 · UF](https://apisidra.ibge.gov.br/values/t/1612/n3/all/v/216,214/p/1974-2025/c81/2697,83381,2698,2699,83379,2700,2701,2703,83383,109179) | 28080 | `0a3bafb02ae3ba1bb7d5fd6ac5fe5573dee05687684ec45cf5ffbe32ad15b14f` |
| [8 · 1612 · UF](https://apisidra.ibge.gov.br/values/t/1612/n3/all/v/216,214/p/1974-2025/c81/2713,2711,2716,2692,2702,2714,2708,2696,2689,2707) | 28080 | `3a08253bdeaa0c2084d7e457c22726c9b98235b92b417defba15889d86bf20aa` |
| [9 · 1612 · UF](https://apisidra.ibge.gov.br/values/t/1612/n3/all/v/216,214/p/1974-2025/c81/83374,40471,83375,2690,2691,2693,2694,2695,40470,83384) | 28080 | `f6beefac5e20163fed35e91db381fcbc4221903986355c3dcb4605d1ae49e73e` |
| [10 · 1612 · UF](https://apisidra.ibge.gov.br/values/t/1612/n3/all/v/216,214/p/1974-2025/c81/83382,2704,2705,2706,83377,83378,83376,2712,83380,2715) | 28080 | `1c8a59388713a46be0ca68b4581eb30cb1ac72390dbe76e63009f59243adfbd4` |
| [11 · 1613 · Brasil](https://apisidra.ibge.gov.br/values/t/1613/n1/all/v/216,214/p/2002-2025/c82/2723,31619,31620,2722,2733,2720,2748,2735,45981,2737) | 480 | `7b30a49646a122764d2739fd763bd0e2b5229c673e386a480833ae8ffa32cc92` |
| [12 · 1613 · Brasil](https://apisidra.ibge.gov.br/values/t/1613/n1/all/v/216,214/p/2002-2025/c82/2734,2736,2717,2718,83385,2719,2721,2724,2725,2726) | 480 | `78e8c16a3179814e6b59b8da41f9762cc68efd98d9385d54364535eec366a32b` |
| [13 · 1613 · Brasil](https://apisidra.ibge.gov.br/values/t/1613/n1/all/v/216,214/p/2002-2025/c82/83386,2728,2729,2730,2731,83387,2732,2738,2739,2740) | 480 | `9407edf0844d332957fcdb8c307c68e539e52d7fb2c5e049771aeeb198b2f11a` |
| [14 · 1613 · Brasil](https://apisidra.ibge.gov.br/values/t/1613/n1/all/v/216,214/p/2002-2025/c82/90001,2741,2742,2743,2744,2745,2746,2747) | 384 | `de26cbe3174277067719a785664ff9d9b21ce79c4063a694ec0f01ed966acda4` |
| [15 · 1613 · UF](https://apisidra.ibge.gov.br/values/t/1613/n3/all/v/216,214/p/2002-2025/c82/2723,31619,31620,2722,2733,2720,2748,2735,45981,2737) | 12960 | `df22beadae8fabca0fcb7d99cac6c1cca37b74c8a2591060d38d285e5a5f3285` |
| [16 · 1613 · UF](https://apisidra.ibge.gov.br/values/t/1613/n3/all/v/216,214/p/2002-2025/c82/2734,2736,2717,2718,83385,2719,2721,2724,2725,2726) | 12960 | `0a5d7b073e8041626efaa9c19d0f0a946a3158231191547f941764173fd74093` |
| [17 · 1613 · UF](https://apisidra.ibge.gov.br/values/t/1613/n3/all/v/216,214/p/2002-2025/c82/83386,2728,2729,2730,2731,83387,2732,2738,2739,2740) | 12960 | `71b307c751685892f1a6b3b9ad88965725ac3ed3c12c00c49c272889daf643ca` |
| [18 · 1613 · UF](https://apisidra.ibge.gov.br/values/t/1613/n3/all/v/216,214/p/2002-2025/c82/90001,2741,2742,2743,2744,2745,2746,2747) | 10368 | `c43b1a1ff96f2e2a29a93d9923ff51e83cb5b5dccb808d28758cb497cb13ffcd` |
| [19 · 3939 · Brasil](https://apisidra.ibge.gov.br/values/t/3939/n1/all/v/105/p/1974-2025/c79/2670,2675,2672,32794,32795,2681,2677,32796,32793,2680) | 520 | `93ed8288e31fcdda8be7649087332d0518c3b63703ec80043b4e891e1c32527c` |
| [20 · 3939 · UF](https://apisidra.ibge.gov.br/values/t/3939/n3/all/v/105/p/1974-2025/c79/2670,2675,2672,32794,32795,2681,2677,32796,32793,2680) | 14040 | `be950647ffbb29df33091b13652c5b598eb42b2ade9eb87de477cc656b46630b` |
| [21 · 74 · Brasil](https://apisidra.ibge.gov.br/values/t/74/n1/all/v/106/p/1974-2025/c80/2682,2685,2686,2687,2683,2684) | 312 | `59b1e5ca58782c83cf9b26738130a718ad4c27cab34ebaa872054b515dc9e991` |
| [22 · 74 · UF](https://apisidra.ibge.gov.br/values/t/74/n3/all/v/106/p/1974-2025/c80/2682,2685,2686,2687,2683,2684) | 8424 | `bed5f8aa9440e4888dfed2a12f82f3dd59580546b1c0f677b1409af72781fa37` |
| [23 · 3940 · Brasil](https://apisidra.ibge.gov.br/values/t/3940/n1/all/v/4146/p/2013-2025/c654/32861,32865,32866,32867,32868,32869,32870,32871,32872,32873) | 130 | `ceded8e7b03882007fee1f0f32d6c744d3cee5311ee4267a11a8cb4abdb476df` |
| [24 · 3940 · Brasil](https://apisidra.ibge.gov.br/values/t/3940/n1/all/v/4146/p/2013-2025/c654/32874,32875,32876,32877,32878,32879,32880,32881,32886,32887) | 130 | `40afbaff63d4f2157e5ac8445aff9cac157e4e8ad2b57c5e7ff2b905193ad468` |
| [25 · 3940 · Brasil](https://apisidra.ibge.gov.br/values/t/3940/n1/all/v/4146/p/2013-2025/c654/32888,32889,32890) | 39 | `dd3e37c63dc6299e811f793d36f13c8ab2cfb7700b3f721b5f737546092a678a` |
| [26 · 3940 · UF](https://apisidra.ibge.gov.br/values/t/3940/n3/all/v/4146/p/2013-2025/c654/32861,32865,32866,32867,32868,32869,32870,32871,32872,32873) | 3510 | `6e560acdfd7e7a37832ca6a75f9f4b86d5662de89cc6a27e12eb8ff7b9ce9022` |
| [27 · 3940 · UF](https://apisidra.ibge.gov.br/values/t/3940/n3/all/v/4146/p/2013-2025/c654/32874,32875,32876,32877,32878,32879,32880,32881,32886,32887) | 3510 | `66e696fc8d832791b9c086869ccaabd6a1901711cad4e281bb5f68b6d9c1b5aa` |
| [28 · 3940 · UF](https://apisidra.ibge.gov.br/values/t/3940/n3/all/v/4146/p/2013-2025/c654/32888,32889,32890) | 1053 | `525b283b94d384a42ae2ac74903109169345801447c274338d92e5927c0da149` |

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
| pumpkin · Abóbora | PAM / 1612 | 216, 214, 215 | c81/83374 |
| hay_alfalfa · Alfafa fenada | PAM / 1612 | 216, 214, 215 | c81/40471 |
| lettuce · Alface | PAM / 1612 | 216, 214, 215 | c81/83375 |
| garlic · Alho | PAM / 1612 | 216, 214, 215 | c81/2690 |
| peanut · Amendoim (em casca) | PAM / 1612 | 216, 214, 215 | c81/2691 |
| oats · Aveia (em grão) | PAM / 1612 | 216, 214, 215 | c81/2693 |
| sweet_potato · Batata-doce | PAM / 1612 | 216, 214, 215 | c81/2694 |
| potato · Batata-inglesa | PAM / 1612 | 216, 214, 215 | c81/2695 |
| forage_cane · Cana para forragem | PAM / 1612 | 216, 214, 215 | c81/40470 |
| canola · Canola | PAM / 1612 | 216, 214, 215 | c81/83384 |
| onion · Cebola | PAM / 1612 | 216, 214, 215 | c81/2697 |
| carrot · Cenoura | PAM / 1612 | 216, 214, 215 | c81/83381 |
| rye · Centeio (em grão) | PAM / 1612 | 216, 214, 215 | c81/2698 |
| barley · Cevada (em grão) | PAM / 1612 | 216, 214, 215 | c81/2699 |
| chayote · Chuchu | PAM / 1612 | 216, 214, 215 | c81/83379 |
| pea · Ervilha (em grão) | PAM / 1612 | 216, 214, 215 | c81/2700 |
| fava_bean · Fava (em grão) | PAM / 1612 | 216, 214, 215 | c81/2701 |
| tobacco · Fumo (em folha) | PAM / 1612 | 216, 214, 215 | c81/2703 |
| sesame · Gergelim | PAM / 1612 | 216, 214, 215 | c81/83383 |
| sunflower · Girassol (em grão) | PAM / 1612 | 216, 214, 215 | c81/109179 |
| yam · Inhame | PAM / 1612 | 216, 214, 215 | c81/83382 |
| jute · Juta (fibra) | PAM / 1612 | 216, 214, 215 | c81/2704 |
| linseed · Linho (semente) | PAM / 1612 | 216, 214, 215 | c81/2705 |
| malva · Malva (fibra) | PAM / 1612 | 216, 214, 215 | c81/2706 |
| watermelon · Melancia | PAM / 1612 | 216, 214, 215 | c81/2709 |
| melon · Melão | PAM / 1612 | 216, 214, 215 | c81/2710 |
| green_corn · Milho verde | PAM / 1612 | 216, 214, 215 | c81/83377 |
| strawberry · Morango | PAM / 1612 | 216, 214, 215 | c81/83378 |
| bell_pepper · Pimentão | PAM / 1612 | 216, 214, 215 | c81/83376 |
| ramie · Rami (fibra) | PAM / 1612 | 216, 214, 215 | c81/2712 |
| cabbage · Repolho | PAM / 1612 | 216, 214, 215 | c81/83380 |
| tomato · Tomate | PAM / 1612 | 216, 214, 215 | c81/2715 |
| triticale · Triticale (em grão) | PAM / 1612 | 216, 214, 215 | c81/109180 |
| avocado · Abacate | PAM / 1613 | 216, 214, 215 | c82/2717 |
| tree_cotton · Algodão arbóreo (em caroço) | PAM / 1613 | 216, 214, 215 | c82/2718 |
| acerola · Acerola | PAM / 1613 | 216, 214, 215 | c82/83385 |
| olive · Azeitona | PAM / 1613 | 216, 214, 215 | c82/2719 |
| rubber · Borracha (látex coagulado) | PAM / 1613 | 216, 214, 215 | c82/2721 |
| persimmon · Caqui | PAM / 1613 | 216, 214, 215 | c82/2724 |
| cashew_nut · Castanha de caju | PAM / 1613 | 216, 214, 215 | c82/2725 |
| tea · Chá-da-índia (folha verde) | PAM / 1613 | 216, 214, 215 | c82/2726 |
| cupuacu · Cupuaçu | PAM / 1613 | 216, 214, 215 | c82/83386 |
| oil_palm · Dendê (cacho de coco) | PAM / 1613 | 216, 214, 215 | c82/2728 |
| yerba_mate · Erva-mate (folha verde) | PAM / 1613 | 216, 214, 215 | c82/2729 |
| fig · Figo | PAM / 1613 | 216, 214, 215 | c82/2730 |
| guava · Goiaba | PAM / 1613 | 216, 214, 215 | c82/2731 |
| soursop · Graviola | PAM / 1613 | 216, 214, 215 | c82/83387 |
| guarana · Guaraná (semente) | PAM / 1613 | 216, 214, 215 | c82/2732 |
| passion_fruit · Maracujá | PAM / 1613 | 216, 214, 215 | c82/2738 |
| quince · Marmelo | PAM / 1613 | 216, 214, 215 | c82/2739 |
| walnut · Noz (fruto seco) | PAM / 1613 | 216, 214, 215 | c82/2740 |
| palm_heart · Palmito | PAM / 1613 | 216, 214, 215 | c82/90001 |
| pear · Pera | PAM / 1613 | 216, 214, 215 | c82/2741 |
| peach · Pêssego | PAM / 1613 | 216, 214, 215 | c82/2742 |
| black_pepper · Pimenta-do-reino | PAM / 1613 | 216, 214, 215 | c82/2743 |
| sisal · Sisal ou agave (fibra) | PAM / 1613 | 216, 214, 215 | c82/2744 |
| tangerine · Tangerina | PAM / 1613 | 216, 214, 215 | c82/2745 |
| tung · Tungue (fruto seco) | PAM / 1613 | 216, 214, 215 | c82/2746 |
| annatto · Urucum (semente) | PAM / 1613 | 216, 214, 215 | c82/2747 |
| cattle | PPM / 3939 | 105 | c79/2670 |
| milk | PPM / 74 | 106, 215 | c80/2682 |

Fontes oficiais · [PAM 1612](https://sidra.ibge.gov.br/tabela/1612),
[PAM 1613](https://sidra.ibge.gov.br/tabela/1613),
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
agrofinbr regional melon 24 2025
agrofinbr regional watermelon 1 2002
```

Use código IBGE 1 (Brasil), UF (dois dígitos) ou município (sete dígitos).
Para melancia e melão, informe o ano final a partir de 2002.
Para permanentes, confira os [limites por grupo](#pares-históricos-de-lavouras-permanentes).
Para as demais séries, informe o ano final de 2001 em diante. A disponibilidade depende da publicação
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
Na conferência de 12/12, o primeiro par aceito era 2012/2013. A janela
foi ampliada em 29/12 conforme o produto.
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
Naquela coleta, o [auditor](../scripts/check_regional_history.py) consultou uma vez por tabela e reproduziu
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

[Abrir painel](https://viniciusncorazza.github.io/agrofinbr/painel.html). A demonstração fixa de Minas Gerais em 2024 foi extraída dos [logs públicos de integração](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48147342968) de 08/12/2026. Não contém os valores anteriores. O painel lê localmente JSON UTF-8 do comando regional (até 128 KiB), valida códigos, fonte, dimensões, unidades, consistência e razões, mas não autentica a origem do arquivo. Nenhuma consulta à API é feita pela interface. A comparação de rendimento usa kg/ha da mesma cultura e ano; não é avaliação de eficiência ou risco. No quadro local, a variação exibida usa frações de inteiros e arredondamento a duas casas. As comparações com dados digitados usam ponto flutuante. O Python usa Decimal.

A verificação Chromium usa um relatório sintético gerado pelo comando Python, testa importação local, rejeição de inconsistência, apresentação segura de texto, restauração e comparação de rendimento. Não usa arquivos privados nem prova a autenticidade de um JSON externo.
