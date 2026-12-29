# Fontes de dados — registro permanente

## 2026-12-29 · comparação anual de leite e vacas ordenhadas

Reuso das [séries do IBGE](docs/regional.md#ppm-de-leite--coleta-de-2026-12-14).
Mesmas observações da PPM 74 (106, mil litros, categoria 2682) e da PPM
94 (107, cabeças), sem nova aquisição. A seção adicional abrange 2000–2025
em Brasil e UFs e mantém os denominadores de cada ano. A série mais longa
e as lacunas territoriais permanecem no histórico. Conferência local com
`PYTHONPATH=src python scripts/check_production_history.py` e
`node tests/test_browser_dashboard.cjs`. O cálculo não altera a origem
dos relatórios importados nem mescla dados municipais com estaduais.

## 2026-12-29 · relatório regional local e precisão

O arquivo estático usa os mesmos vetores incorporados de PAM 1612/1613
e PPM 74/3939. Os dois anos mantêm as unidades e os marcadores da fonte
na tabela de dados originais. [Método e exemplo](docs/regional.md#salvar-o-relatório-regional).
Nenhuma nova coleta ou licença. A URL da consulta identifica dimensões
e variáveis. O conteúdo local reflete as datas indicadas no relatório.

As assinaturas de JSONL derivado da auditoria estadual abaixo identificam
a execução com os cálculos de `8e03eef`. A nova ordem das operações nas
variações de razões pode mudar os últimos algarismos decimais e o hash do
relatório derivado. Isso não indica por si só uma revisão do IBGE.
Comparar os valores originais antes de classificar qualquer mudança de fonte.

## 2026-12-29 · comparações estaduais da PAM

IBGE, API SIDRA, 27 UFs. Auditoria conectada de 81 lavouras com
`PYTHONPATH=src python scripts/check_regional_history.py`. Lotes por
[unidade e ano compatíveis](docs/regional.md#pares-históricos-de-lavouras-permanentes).
Variáveis 216, 214 e 215 em hectares, toneladas e mil reais nominais.
Inclui os marcadores dos dois anos. O hash identifica os relatórios
derivados de cada lote em JSON Lines, sem quebra final. Sem redistribuição
das respostas brutas ou mudança de licença da base incorporada.

| Tabela e período | Células | Marcadores | Pares | SHA-256 derivado |
| --- | ---: | ---: | ---: | --- |
| [1612 · 2000-2025](https://apisidra.ibge.gov.br/values/t/1612/n3/all/v/216,214,215/p/2000-2025/c81/2713,2711,2716,2692,2702,2714,2708,2696,2689,2707) | 21060 | 5130 | 6750 | `35b0122877f7bd293a0a47d345dc3d875516d1af1b7732cd652683a0ce93ad40` |
| [1612 · 2000-2025](https://apisidra.ibge.gov.br/values/t/1612/n3/all/v/216,214,215/p/2000-2025/c81/83374,40471,83375,2690,2691,2693,2694,2695,40470,83384) | 21060 | 15392 | 6750 | `b970e495046be781e34f57af8733b1bc1730f09f9bda8e0495a455ef03d7efef` |
| [1612 · 2000-2025](https://apisidra.ibge.gov.br/values/t/1612/n3/all/v/216,214,215/p/2000-2025/c81/2697,83381,2698,2699,83379,2700,2701,2703,83383,109179) | 21060 | 16553 | 6750 | `4a66b2813595fb9f0a9ceb5042320ea794e04d769ac302c95ef0d02a607bd475` |
| [1612 · 2000-2025](https://apisidra.ibge.gov.br/values/t/1612/n3/all/v/216,214,215/p/2000-2025/c81/83382,2704,2705,2706,83377,83378,83376,2712,83380,2715) | 21060 | 18495 | 6750 | `a03682891268ffa0437b6b71d94e8c6b6359e9d26e6d61474ae4285f4e260441` |
| [1612 · 2000-2025](https://apisidra.ibge.gov.br/values/t/1612/n3/all/v/216,214,215/p/2000-2025/c81/109180) | 2106 | 1833 | 675 | `da6c0f02b0e6f093efc2092b98af75cf26ea61b49d19d3d19b905154f3d69dfc` |
| [1612 · 2001-2025](https://apisidra.ibge.gov.br/values/t/1612/n3/all/v/216,214,215/p/2001-2025/c81/2709,2710) | 4050 | 756 | 1296 | `cf28252add1da959dc1a24c4342a63e2bae5beba2ab6d697dff47777ff0e88c7` |
| [1613 · 2000-2025](https://apisidra.ibge.gov.br/values/t/1613/n3/all/v/216,214,215/p/2000-2025/c82/2722,2748,2718,2719,2721,2725,2726,2728,2729,2732) | 21060 | 15461 | 6750 | `f642423d836b72c08f6f1004cedd72fe8989cd8847a708986b95f6655bc50117` |
| [1613 · 2000-2025](https://apisidra.ibge.gov.br/values/t/1613/n3/all/v/216,214,215/p/2000-2025/c82/2740,90001,2743,2744,2746,2747) | 12636 | 8627 | 4050 | `a88e7ce5429e6399f6e951e85c997ef866a8aa074bb489752182e98e3ea59262` |
| [1613 · 2001-2025](https://apisidra.ibge.gov.br/values/t/1613/n3/all/v/216,214,215/p/2001-2025/c82/2733,2720,2735,2737,2734,2736,2717,2724,2730,2731) | 20250 | 5831 | 6480 | `62fa9ab5aea3a42557f8322e4b71faed9331a131e10efd9b28258b4a11c1eb25` |
| [1613 · 2001-2025](https://apisidra.ibge.gov.br/values/t/1613/n3/all/v/216,214,215/p/2001-2025/c82/2738,2739,2741,2742,2745) | 10125 | 5262 | 3240 | `9ca092c0af969ecf64e2138fbcc347eb117b280d584d8b3a6e02959a8d58ec81` |
| [1613 · 2002-2025](https://apisidra.ibge.gov.br/values/t/1613/n3/all/v/216,214,215/p/2002-2025/c82/2723) | 1944 | 696 | 621 | `1dc538c710772343f58b81ec0182e41006b6b8e1f1b719a61473396aa958b98a` |
| [1613 · 2012-2025](https://apisidra.ibge.gov.br/values/t/1613/n3/all/v/216,214,215/p/2012-2025/c82/31619,31620,45981,83385,83386,83387) | 6804 | 5307 | 2106 | `7d7a4d33c26f7ff4639e181944fcfa2daa543e9ef52e201f2898f9cd830a18cc` |

## 2026-12-29 · frutas da PAM e edição semanal da Conab

- IBGE · [PAM 1612, códigos 2709 e 2710](docs/regional.md#melancia-e-melão-desde-2001).
  De 2001 a 2025 em Brasil e 27 UFs. Três variáveis, 4.200 células.
  Mesma política de atribuição dos agregados, sem microdados.
- Conab via [Painel Commodities](docs/market.md#semanas-até-21-de-dezembro-de-2026).
  Releitura integral de 15 CSVs, 370 acréscimos e 14 revisões nas
  observações aceitas. Preservadas as restrições de uso informativo
  não comercial e a dupla atribuição. Os links incluem UTC e SHA-256
  por resposta. Os arquivos brutos permanecem fora da distribuição.

## 2026-12-29 · crédito rural PF até novembro

Banco Central do Brasil, SGS 20701 e 20609, milhões de reais nominais,
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
[Consultas, horários, SHA-256 e revisões por mês](docs/credit.md#revisão-de-novembro-de-2026).
Reconciliadas 426 observações. Dois números novos, quatro revistos e
420 preservados. Base independente disponível em CSV no Painel. As
respostas brutas e arquivos pessoais não integram o pacote.

## 2026-12-22 · lavouras permanentes antes de 2002

IBGE · SIDRA · PAM 1613, categorias 82, Brasil e 27 UFs. [Consultas,
respostas, horários UTC, impressões e cortes por unidade](docs/regional.md#lavouras-permanentes-antes-de-2002).
Mesmas condições de atribuição dos agregados do IBGE de 12/12. Doze
lotes de 1974 a 2001 com 22.008 células de área e produção e 3.556 de
valor em mil reais desde 1995. Preservados os vetores de 2002 em diante.
Sem incorporação dos documentos ou respostas brutas. SHA-256 de JSON
compacto com chaves ordenadas após a incorporação

- PRODUCTION · `d462ab9793f674126c5e45e4735785b452cd778cc2ac6328425855817edb9cae`
- PAM_VALUES · `319908b1b8cdf6c2fd9349b73cf21fc7b2dc955a372e3099bf287069d89692a2`

## 2026-12-22 · histórico mensal do crédito rural PF

Banco Central do Brasil, SGS, recursos direcionados a pessoas físicas.
[Respostas, SHA-256, metadados e método](docs/credit.md#comparar-os-últimos-doze-meses).
Nova leitura às 17h27 UTC. SGS 20701 em 17:27:01 e 20609 em 17:27:02,
sem revisão dos 188 pares publicados em dezembro. Sem dado de novembro
de 2026 nas respostas. Incorporados os 48 saldos de março de 2007 a
fevereiro de 2011 em milhões de reais nominais. SHA-256 do vetor de pares
mês e saldo em JSON compacto
`d91235a6b14ab9afd97bda00b88860549db72a8b9d3fcde3ed67c2efa5f0316a`.
Base independente sob [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/),
com atribuição e CSV integral no Painel.

## 2026-12-17 · litros por vaca no Painel

Reuso dos [agregados da PPM 74 e 94](docs/regional.md#ppm-de-leite--coleta-de-2026-12-14)
já verificados em 2026-12-14. Mesmas condições de atribuição. O Painel
reaproveita os volumes de leite e passa a incluir as contagens de vacas
ordenhadas em 28 territórios. Nenhuma requisição adicional.

## 2026-12-17 · valor da produção animal e da aquicultura

IBGE, SIDRA, PPM 74 e 3940, variável 215 em mil reais nominais. Brasil
e UFs, 5.208 registros em 1995–2025 e 8.372 em 2013–2025. Mesmas
condições de atribuição dos agregados do IBGE. [Metadados, oito lotes,
UTC e SHA-256](docs/regional.md#coleta-monetária-da-ppm-em-2026-12-17).
Somente vetores de agregados e marcadores no Painel. Quantidades e IPCA
reutilizados. [Unidades e limites](docs/regional.md#valor-da-produção-animal-e-da-aquicultura).
Os totais e médias não alimentam cotações semanais.

## 2026-12-17 · IPCA médio anual no Painel

Reuso de 372 índices mensais da [série nacional do IBGE](docs/market.md#ipca-de-novembro-de-2026)
já verificada no Mercado. Tabela 1737, variável 2266, de 1995 a 2025.
O Painel contém 31 somas anuais e as compara aos índices do Mercado
a cada verificação. Mesmas condições dos agregados do IBGE. Correção
calculada localmente. [Método, fontes e limitações](docs/regional.md#cálculo-e-limites).

Consultas metodológicas em 2026-12-17, sem redistribuir os documentos.
SHA-256 do [Ipea TD 2439](https://repositorio.ipea.gov.br/handle/11058/8934)
`60635775f4ce84cf7005998cac33728e94a5d2d3e8843d36ebf874034c874e25`
e do [manual do IBGE](https://biblioteca.ibge.gov.br/visualizacao/instrumentos_de_coleta/doc3557.pdf)
`e29f4a0add07f77f221c1a6522c496ffc709022057c824b942a99c015684dc2b`.

## 2026-12-17 · valor da produção agrícola

IBGE, SIDRA, [PAM 1612 e 1613, variável 215](docs/regional.md#coleta-monetária-de-2026-12-17).
As 18 respostas identificadas por URL e SHA-256 cobrem 35.588 células
em 1995–2025 e 25.536 em 2002–2025, em mil reais nominais. Mesmas
condições de atribuição dos agregados de 12/12. Apenas vetores de valores
e marcadores no Painel, sem microdados nem arquivos brutos. [Método e
limites](docs/regional.md#valor-da-produção-no-painel). A série não
integra os preços do Mercado nem os preços de venda do plano.

## 2026-12-17 · terceira edição do plano

Reuso da [PAM 1612 e 1613](docs/regional.md#culturas-do-painel-no-plano),
coleta de 2026-12-13. São 18.062 rendimentos adicionais em kg/ha, 9.000
de temporárias e 9.062 de permanentes. Entre as novas culturas, 13 só têm
2025, com 195 pares válidos. Nenhuma interpolação. Permanecem disponíveis
as chaves e conversões das 16 lavouras anteriores.

Na [releitura de 15 arquivos da Conab via Painel Commodities](docs/market.md#preços-semanais-de-dezembro-de-2026)
houve uma revisão e nenhuma inclusão de preço. Mesmos limites de uso
informativo não comercial e atribuição. Edição do guia com 39.155
observações e SHA-256 do mapa canônico
`ff896d2f8d4c3780484fd3687e8af9e973fb1b3e94fad224453274952a53a247`.
A conferência paralela do DERAL e dos 389 índices do IPCA coincidiu
com a base local.

## 2026-12-15 · custos locais de soja

[Origem, hash e divergências](docs/conab-costs-audit.md#identificação-das-abas-de-soja)
da releitura de 516 abas da Conab. Mesmo critério de normalização e uso
local. O filtro usa o ano de referência declarado. A base pública e a
edição de preços e rendimentos do guia permanecem iguais.

## 2026-12-15 · quatro culturas na segunda edição do guia

Reuso dos [agregados do IBGE](docs/regional.md) coletados em 2026-12-13,
Brasil e UFs. PAM 1613, laranja 2733, 672 rendimentos de 2002 a 2025.
PAM 1612, girassol 109179, 205 de 2005 a 2025, mamona 2707, 609 de
1974 a 2025 e canola 83384, cinco em 2025. Períodos com lacunas.
[Unidades e aplicação](docs/project.md#laranja-canola-girassol-e-mamona).

Os 512 preços da [Conab via Painel Commodities](https://painelcommodities.com.br/dados/conab-laranja.csv)
já integram o Mercado. CSV de 2026-12-14, SHA-256
`13cf0cf719be72fba588b0255048fa19bb1fb7958b3285f4318f9447e8d7fd23`.
[UFs e semanas](docs/market.md#do-mercado-ao-plano--2026-12-14). Uso
informativo não comercial com atribuição a ambos. Edição do guia
`fd5e95f87d6229748d56000115b1fdc793d7c404b6d24a5d7dec6fd7c530d0c8`.
Nenhum ponto adicional no Mercado, nenhuma nova licença.

Releitura local de três [planilhas de custos da Conab](docs/conab-costs-audit.md#oleaginosas-no-plano-guiado).
As 39 abas aceitas já constam da matriz de 1.095. Planilhas, relatórios
e valores dessas referências permanecem fora do repositório e do ZIP.

## 2026-12-15 · metas do plano e conferência do IPCA

Reuso de [PAM 1612 e 1613](docs/regional.md) em 2016–2025, sem nova
coleta agrícola. Na primeira comparação, 12 culturas em 28 territórios,
2.310 médias calculáveis e 1.050 pares ausentes. A meta é do orçamento.
Na verificação [DERAL e SIDRA](TESTS.md), os 389 índices mensais do
IPCA coincidiram com o Mercado. Sem revisão de valores ou licenças.

## 2026-12-15 · DERAL mensal no navegador

[Fontes, diferenças, edições e hashes](docs/deral-pr.md). Leitura local de
três arquivos para 26 opções sem preço incorporado. 25 séries recebidas
e seis no atacado, sem envio ou inclusão na base distribuída. O histórico
de atacado verificado inclui farelo de soja e ovos tipos 2 e 3. Preservar
os 20 marcadores de ausência. Não estender o uso a novas edições sem
conferência. Não há permissão específica confirmada de redistribuição.

## 2026-12-15 · pesquisa de farelo e laranjas

O [levantamento DERAL](docs/deral-pr.md) identifica duas séries ao
produtor por destino e uma de atacado por teor de proteína. Manter os
originais privados, com conferência da edição e do direito de uso.
Divergência no intermediário em maio de 2024. Sem inclusão de cotações.
A simulação de compras usa apenas valores do próprio plano.

## 2026-12-15 · Conab Prohort

[Catálogo, norma 30.305, arquivos e hashes](docs/market.md#atacado-nas-ceasas).
Leitura local do CSV diário de 2026-10-08 a 2026-12-14, com 15.818
preços modais de atacado em 32 entrepostos. Nove categorias sem série
incorporada têm essa alternativa. O aviso CC BY-ND 3.0 do portal não
esclarece a redistribuição das transformações. Sem inclusão de valores
ou arquivos da fonte na distribuição. Continuam 309.363 preços em 417
séries incorporadas, após a revisão do Painel Commodities de 2026-12-14.

## 2026-12-14 · vacas ordenhadas e leite

IBGE, PPM 94 e 74, Brasil e UFs de 1974 a 2025.
[Consultas, unidades, ausências e hashes](docs/regional.md).
Os 1.435 resultados de [litros por vaca](docs/livestock.md) reutilizam
o leite da PPM 74 já presente no Painel. Estatísticas públicas agregadas
sob a [política do IBGE](https://www.ibge.gov.br/acesso-informacao/dados-abertos.html).
Manter atribuição e acesso aos dados. Sem nova autorização comercial.
Os 13 relatórios de custos continuam locais e fora da demonstração.

## 2026-12-14 · nova edição do Painel Commodities

Conab via [Painel Commodities](https://painelcommodities.com.br/dados/),
uso informativo não comercial com atribuição dupla. [Método, períodos e
restrições](docs/market.md#preços-semanais-de-dezembro-de-2026). Os 15 CSVs
foram lidos integralmente e comparados com `bcb47bb`. Nenhum registro
aceito anterior desapareceu. Uma revisão de arroz MA substituiu R$ 84,50
por R$ 85,75 por saca em 30/11/2026. SHA-256 do CSV anterior
`9d49c0654dfb0ad82314bbfa1c30428919324db1c03583d33e5e798e4378216d`,
atual `a2d23cfb98ef04392f40cac54cb3713d48e41c663806f9870e5fa3ba1d272be5`.
Os URLs e hashes dos 15 arquivos estão em `SUPPLEMENTAL_META` no Mercado.
O guia usa 8.408 pontos do Painel e 400 de boletins. O recorte do guia
não aumenta o inventário do Mercado. Sem alteração de licenças.

## 2026-12-13 · comparação do plano com referências regionais

Reuso dos agregados PAM e de 400 cotações Conab Siagro ao produtor,
em 14 séries de nove produtos do Mercado. Conferência por unidade,
UF, data e preço com `scripts/check_production_history.py`. Nenhuma
coleta, permissão ou observação adicional. A [contagem por UF](docs/project.md#preço-da-semana)
é um cálculo sobre o recorte existente. O catálogo continua com 34 de
63 categorias com histórico incorporado, incluindo todas as fontes.

## 2026-12-13 · conferência das planilhas de leite da Conab

Reconsulta das duas páginas do [catálogo oficial](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/custos-de-producao/arquivos-custo-de-producao/pecuarios/bovinocultura-de-leite/bovinocultura-de-leite).
Os 12 arquivos conferem com os [hashes e períodos registrados](docs/conab-costs-audit.md#leite-estadual).
A conferência cruzada de índice, nome de aba e cabeçalho revelou uma
repetição em SP e conflitos no PR. Todos os custos permanecem para
revisão local. Nenhum histórico foi redistribuído. Os gastos separados
do exemplo **fazenda** são hipóteses fictícias que preservam o total
anterior. Não foram obtidos das planilhas.

## 2026-12-13 · preços ao produtor no Espírito Santo

- [Incaper, Sispreço](https://incaper.es.gov.br/sispreco) · coleta de
  120 PDFs vinculados no catálogo. [Manifesto](scripts/incaper_sources.json)
  com mês, URL, SHA-256 e linhas mapeadas para as 67 edições admitidas
  de 2019-12 a 2026-07, com lacunas. Reprodução e distribuição de série
  transformada sem autorização confirmada. [Conversão local](docs/market.md#boletins-do-espírito-santo)
  condicionada ao direito de uso. PDFs e valores fora do repositório e ZIP.
- Das 53 demais edições, há anuários, imagens, formatos incompatíveis,
  divergência de ano no cabeçalho de fevereiro de 2022 e março de 2024
  e edição parcial de agosto de 2025. Nesta última, a média do chuchu
  difere da anual para o mesmo mês. Não substituir por outro boletim.
  A unidade “Saca de 60” sem massa explícita ficou de fora.
- No recorte mapeado há 1.551 preços nominais, 14 ausências marcadas,
  26 séries e 21 produtos. Oito sem preço incorporado ganham opção local
  no ES (banana nanica, beterraba, boi magro, cebola, cenoura, chuchu,
  repolho e tomate). Quinze das 21 chaves coincidem com o DERAL/PR.
  Coincidência de chave não comprova equivalência de qualidade ou praça.
  A distribuição permanece em 309.212 observações e 417 séries.
- [Direitos autorais do IEA](https://www.iea.agricultura.sp.gov.br/out/direitos.php)
  permitem redistribuir o material original sem alterações, com atribuição
  e para fins não comerciais. Não inferir licença para normalizações.
  Consulta de preços com verificação humana. Sem automação dessa barreira.
- [Custos](docs/conab-costs-audit.md) · reutilizados relatórios locais
  já auditados. Nenhuma promoção das abas em revisão. Sem nova licença.

## 2026-12-13 · escopo da avaliação integrada

- [IBGE](docs/regional.md) acrescenta seis respostas PPM 3940, com
  consulta, hash e unidade por recorte. A atribuição dos agregados
  estatísticos segue a revisão anterior. [BCB](docs/credit.md) acrescenta
  188 pares mensais sob ODbL, com exportação integral da base combinada.
- [Mercado](docs/market.md) mantém 309.212 preços e 417 séries.
  Os 400 preços no plano são subconjunto dos boletins da Conab, sem
  inflar a contagem. O ZIP é para avaliação não comercial e preserva
  atribuições e índice CEPEA. Não inclui matrizes Conab, DERAL ou ANP.
- A diferença entre catálogo e séries dá 29 categorias, inclusive
  “Outro”. Das demais, 23 aparecem no arquivo local DERAL. Diesel
  tem cobertura local ANP. Faltam séries incorporáveis para laranja
  de mesa e indústria, farelo de soja e açúcar refinado. Não há prova
  de inexistência. Os 13 relatórios de custos totalizam 1.095 aceitas,
  639 em revisão e 13 índices. Não liberar uma aba por semelhança.
- [IEA/APTA/SP](https://www.iea.agricultura.sp.gov.br/out/Bancodedados.php)
  permite consultas e exportação com indicação de fonte. Verificar a
  redistribuição em lote e distinguir recebido, atacado e varejo.
  [Incaper/ES](https://incaper.es.gov.br/mercado-agricola) separa preços
  diários de frigoríficos de semanais junto ao produtor. Não juntar
  amostras. [Emater/RS](https://www.emater.tche.br/site/info-agro/precos.php)
  acessível, sem série licenciada validada. Catálogos de RS, SC, MG e
  ES consultados sem nova série rural compatível confirmada. A página
  de Goiás comunicou bloqueio mesmo com HTTP 200.
- [Embrapa](https://www.embrapa.br/gado-de-corte), [MAPA](https://www.gov.br/agricultura/pt-br/assuntos/politica-agricola),
  Conab, ANP e B3 acessíveis para consulta de método ou catálogo.
  Nenhum novo ajuste de bolsa ou custo autorizado foi deduzido desses
  portais. CEPEA laranja, Epagri, Painel Commodities e Banco Mundial
  devolveram 403, DERAL e ESALQ 503. Não houve contorno de acesso.

## 2026-12-13 · cancelamento de volume

Mês e volume em centésimos da unidade contratada são declarações
locais. O registro não é deduzido de faltas de estoque ou de pagamentos.
Exemplos fictícios. Sem alteração de fontes externas ou de licenças.
[Hipóteses e limites](docs/project.md#cancelamento-de-volume-por-acordo).

## 2026-12-13 · históricos agrícolas

[IBGE, SIDRA, PAM e PPM](docs/regional.md) · 22 respostas conferidas,
95 categorias, 28 territórios. A política de atribuição de 2026-12-12
continua aplicável. Incluímos agregados normalizados com unidades e
marcadores originais. [Conferência, demais fontes e limites](docs/auditoria-2026-12-13.md).
Produção própria, contratos e entregas são entradas locais do usuário.

## 2026-12-13 · consumo e transferência para outros fins

[Outras saídas](docs/project.md#consumo-próprio-e-transferências) são
quantidades declaradas localmente por mês e produto na unidade do contrato.
Uma diferença de contagem não permite deduzir seu destino. Sem preço,
custo imputado ou fonte externa adicional. A divisão de duas sacas entre
consumo e transferência só ilustra o cenário fictício.

## 2026-12-13 · contagem mensal do estoque anterior

[Perdas e contagens](docs/project.md#contagem-física-mensal) são declarações
locais em unidades físicas por produto e mês, sem certificação de armazém.
Uma perda zero exige confirmação. Contagem ausente mantém a diferença e a
falta pela contagem indefinidas. A divergência não comprova perda. Cenário
de julho e agosto fictício, sem nova fonte externa.

## 2026-12-13 · disponibilidade para contratos anteriores

[Abertura e perdas](docs/project.md#estoque-e-perdas) são declarações
locais do usuário em unidades físicas do produto. As entregas vêm das
faturas vinculadas no exercício. Falta e excedente são cálculos condicionais
à compatibilidade dos volumes. Nenhum dado de armazém, preço ou nova
fonte pública foi incorporado. O exemplo de soja é fictício.

## 2026-12-13 · saldo físico na virada

[Compromissos anteriores](docs/project.md#entregas-entre-exercícios) derivam
dos volumes contratados e das faturas declaradas localmente. Preço em R$
por unidade do produto no contrato original. Um compromisso em aberto não
é uma medição de estoque nem uma cotação atual. Não há nova fonte externa.

## 2026-12-13 · entregas contratadas

[Contrato, entrega, quantidade e preço fixo](docs/project.md#entregas-por-contrato)
são declarações locais ou exemplos fictícios identificados. As chaves são
números internos. Não informar nomes, CPF, CNPJ ou chaves de notas.
A conferência não autentica vendas ou documentos. Sem nova fonte externa.

## 2026-12-13 · saldos de exercícios anteriores

Fonte local declarada no [plano guiado](docs/project.md#parcelas-entre-exercícios).
O início original, a atividade e os números de fatura e parcela identificam
a obrigação dentro do plano. Saldo em R$ no corte mensal, líquido de baixas
anteriores. A validação interna não comprova titularidade, pagamento ou
autenticidade. Sem consulta bancária, novos preços ou fontes externas.

## 2026-12-13 UTC · faturas declaradas

Entradas locais do usuário ou [exemplo fictício](docs/project.md#vendas-por-fatura).
O número interno identifica a fatura dentro da atividade. Não usar nomes,
documentos ou dados bancários. Os saldos e situações são calculados a
partir dos registros declarados. Sem consulta a banco, nota fiscal ou
cadastro de crédito. O plano e os arquivos de saída devem permanecer
privados. Nenhuma mudança no acervo público ou nas licenças nesta etapa.

## 2026-12-12 · produção física do IBGE e revisão de fontes

[Consultas, atribuição, unidades e hashes](docs/regional.md) ·
[matriz de fontes, comparabilidade e acessos indisponíveis](docs/auditoria-2026-12-12.md).
IBGE/SIDRA PAM 1612/1613 e PPM 3939/74. Agregados estatísticos públicos
identificados, sem microdados, textos de terceiros ou respostas brutas no
repositório. Preservar atribuição, proveniência e abertura dos dados. Ver
[política do IBGE](https://www.ibge.gov.br/acesso-informacao/dados-abertos.html)
e [orientação da CGU](https://www.gov.br/cgu/pt-br/acesso-a-informacao/dados-abertos).
A licença do software não licencia as fontes. A referência do plano é
calculada, nunca um preço observado ou previsão individual.

A coleta local da ANP resultou em 77.532 observações nas 132 séries.
As demais contagens da matriz anterior permanecem históricas. DERAL e
Conab conferidos localmente, sem licença nova ou redistribuição.

## Plano guiado · 2026-12-12

Sem coleta de dados da propriedade. Produção disponível, volume vendido,
preços, custos, pagamentos, garantia e devolução são declarações locais.
O link de preços abre a atividade em Mercado e não transporta valores.
A opção Testar exemplo usa números fictícios, sem cotação ou média implícita.

Na revisão das páginas públicas em 2026-12-12, [Aegro](https://aegro.com.br/suporte/financeiro/controle-e-acompanhamento-de-contratos-de-venda/)
descreve entregas e estoque em contratos e [JetBov](https://jetbov.com/lp-custos/)
apresenta custos e vendas por arroba. [Agworld](https://www.agworld.com/)
expõe a comparação planejado e realizado e uso offline. [Farmbrite](https://www.farmbrite.com/)
relaciona atividades, estoque e finanças. [FINPACK](https://finpack.umn.edu/)
descreve fluxo projetado e estresse na análise de crédito. Daí a decisão
de exibir separadamente posição física, valores recebidos e caixa previsto.
São referências de produto, sem copiar bases, validar sistemas privados
ou inferir satisfação. A nova consulta a Oklahoma State recebeu HTTP 403.
Não se atribuiu nova evidência a essa página.

## Conciliação local · 2026-12-12

Sem novas bases ou coleta. Os lotes de referência de CCM e BGI seguem
[as especificações já registradas](docs/hedge.md). Preços, quantidades,
taxas, transferências, ajustes e meses são premissas locais declaradas.
O arquivo de Proteção não comprova uma posição. Os exemplos de teste são
fictícios. [Cálculo, unidades e limites](docs/project.md).

## 2026-12-12 · PAM 1613 e integração por atividade

IBGE/SIDRA, [tabela 1613](https://sidra.ibge.gov.br/tabela/1613), classe 82.
Consulta pública explícita sob demanda. Conferidas 12 categorias em 27 UFs,
2012–2025, área colhida em ha, quantidade em t e produção em mil reais
nominais. [Consulta, hashes, lacunas e divergências de café](docs/regional.md).
As respostas não são redistribuídas no repositório. Atribuir ao IBGE,
identificar tabela e período e respeitar os termos de utilização da fonte.

Os valores de atividade vêm de arquivo selecionado ou simulação declarada
pelo usuário. Origem e moeda não certificam a autenticidade. As
[referências de produto e extensão rural](docs/project.md) informam a
metodologia de uso, sem incorporar preços, cotações ou licenças de terceiros.

## 2026-12-12 · revisão da experiência de uso

As [referências de navegação e formulários](docs/usability.md) foram
consultadas para desenho da interface. Nenhuma série, licença ou metodologia
de coleta mudou. A simulação integrada usa premissas informadas e exemplos
fictícios identificados. O arquivo gerado sob demanda com DERAL e IPCA
continua restrito a uso local.

## 2026-12-11 · lavouras e planejamento

[IBGE PAM 1612](docs/regional.md) sob demanda. Oito culturas adicionais,
mesmas variáveis e unidades verificadas para as dez. Consulta, hash, anos e
marcadores no documento de domínio. Conferência local sem anexar a série
ou ampliar permissões de redistribuição. As [referências de produto](docs/project.md)
informaram o desenho das telas. As estruturas preenchidas de fazenda são
fictícias. Retiramos atribuições institucionais sem evidência de origem dos
valores. As referências reais já documentadas permanecem separadas.

Em 2026-12-11, consultamos o material da Aegro, da Oklahoma State University e do FINPACK sobre orçamento mensal, vencimentos e projeções. [Aplicação e referências](docs/investment.md#crédito-sazonal-e-capital-adicional). Os exemplos de empréstimo são sintéticos e não usam dados de clientes ou taxas de programas públicos.

Para a comparação financiada de 2026-12-11, consultamos a [Calculadora do Cidadão e o material de avaliação da NYU Stern](docs/investment.md#referências-consultadas-em-2026-12-11). São referências de método. Não importamos taxas, contratos ou séries de clientes. O IPCA até novembro foi verificado separadamente no PR #20.

Em 2026-12-11, a revisão de investimentos consultou referências de gestão rural, orçamento sazonal, payback e crédito. Os casos do oráculo são sintéticos. A conferência de Mercado usa o acervo versionado. A consulta direta à página de milho do CEPEA devolveu HTTP 403. [Referências e escopo](docs/investment.md#referências-consultadas-em-2026-12-11)
Em 2026-12-11, o catálogo de arquivos agrícolas e o consolidado de custos da Conab foram confrontados com a aba de Londrina de 2004. A série histórica permite reconstruir os totais. A ficha original do painel segue pendente. [Fontes e cobertura](docs/conab-costs-audit.md#londrina-2004)

Em 2026-12-11, a edição oficial de trigo de 1998 a 2025 permitiu conciliar 15 abas com custo em R$/t e produtividade expressa em kg/ha. A auditoria registra o hash do XLS, as coordenadas, a cobertura e as condições de uso local. [Trigo em toneladas e limite da coluna por saca](docs/conab-costs-audit.md#colunas-de-hectare-tonelada-e-saca)

Em 2026-12-11, as fichas do BCB confirmaram frequência mensal, milhões de reais e licença ODbL nas duas séries de crédito rural direcionado a pessoas físicas. O [registro de validação](docs/credit.md#período-de-julho-a-junho) identifica duas consultas de 180 meses e seus hashes. O cálculo usa os dados sob demanda, sem incorporar a base ao pacote. O saldo representa estoque no encerramento da janela escolhida.

Em 2026-12-11 foram conferidos os hashes e as disposições das 13 planilhas oficiais da matriz Conab. A auditoria traz a contagem por arquivo e as coordenadas de quatro abas de café para revisão. O processamento e os relatórios de custos permanecem locais. [Resultados e reprodução](docs/conab-costs-audit.md#conferência-das-13-planilhas-em-2026-12-11)

Em 2026-12-10, os arquivos oficiais de MG, CE, PR e RS foram baixados novamente e coincidiram byte a byte com as edições do inventário. Fórmulas, notas, rótulos e células das 21 abas-alvo foram conferidos. Ver a [auditoria de Unaí e das unidades](docs/conab-costs-audit.md#energia-em-unaí-e-unidades-ambíguas).

Patos de Minas (2025): conferidos a edição estadual oficial de MG e o arquivo geral CustoProducao.txt do Portal de Informações. O segundo traz 1.542 registros e nenhum registro de leite. Hash, origem e limites de inferência na [auditoria de Patos de Minas](docs/conab-costs-audit.md#patos-de-minas-em-2025).

Levantamento leiteiro de 2026-12-10. Os resultados de reconciliação usam as 12 edições identificadas pelos hashes registrados no [inventário](docs/conab-costs-audit.md#leite-estadual). As evidências distinguem fórmulas com operandos em cache, reconstrução numérica e perfil do empreendimento.

Leite estadual, consulta de 2026-12-10. O diagnóstico lê as planilhas oficiais para revisão local. Cobertura por arquivo, integridade e limites metodológicos na [auditoria](docs/conab-costs-audit.md#leite-estadual).

Revisão: 2026-12-09, conforme documentação e inventário versionados. Este índice distingue dados públicos incorporados, acesso sob demanda, importação local e candidatos não autorizados/validados. Metodologias, referências de arquivo, hashes e quarentenas permanecem nos documentos específicos. Não constitui parecer jurídico nem comprovação de atualização das fontes nesta data.

| Fonte | Situação e recorte documentado | Metodologia, direitos e limitações |
| --- | --- | --- |
| [Conab — preços](https://consultaprecosdemercado.conab.gov.br/) | 550 observações de 30 boletins e 9.853 via Painel Commodities (10.403 no total). | Atribuição e uso não comercial conforme condições documentadas; Painel exige atribuição dupla. Recorte, não exportação integral; respeitar limites do portal. [Método](docs/market.md). |
| [Painel Commodities](https://painelcommodities.com.br/dados/) | Intermediário de dados Conab, 15 CSV revisados, séries separadas. | Identificar provedor original e intermediário, divergências e frequências; não tratar como fonte independente. [Decisões](docs/market-data-017.md). |
| [CEPEA/ESALQ](https://cepea.org.br/) | 298.960 observações na base histórica estática, incluindo 31 arquivos normalizados e séries anteriores. | CC BY-NC 4.0 conforme documentação da fonte, atribuição e uso não comercial; sem MIT sobre dados. Índice com SHA-256 normalizado no PR #11; acesso opcional agrobr local. [Método](docs/market.md). |
| [Conab — custos](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/custos-de-producao/) | Importação local: 13 arquivos processados na matriz de normalização, 1.095 abas aceitas localmente, 639 em revisão, 13 índices. Inventário ampliado: 48 arquivos agrícolas/3.786 abas, 18 pecuários/503 abas, 37 de sociobiodiversidade/1.851 abas (incluem edições e índices). | Não são séries independentes nem custos incorridos. Preservar safra, município, sistema, produtividade, unidade, mês, etapa, célula e hash; metodologia Conab não equivale automaticamente a COE/COT. Redistribuição não autorizada pelo projeto. [Auditoria](docs/conab-costs-audit.md). |
| [IBGE SIDRA](https://sidra.ibge.gov.br/) | API sob demanda; acervo incorporado: [389 meses IPCA](docs/market.md#ipca-de-novembro-de-2026) (1737, variável 2266, 1994-07 a 2026-11), 118 trimestres de abate bovino (1092, 1997-Q1 a 2026-Q2); dados regionais conforme documentação. | Preservar unidade/dimensão e ausência. Preço real só com índice compatível; IPCA não mede inflação específica agro. [Mercado](docs/market.md), [regional](docs/regional.md). |
| [BCB SGS](https://www3.bcb.gov.br/sgspub/) | Consulta pública sob demanda: Selic, IPCA mensal, câmbio e indicadores de crédito, conforme README. | Conferir ficha/licença de cada série (inclusive ODbL quando aplicável), datas e unidade; não somar estoques. [Crédito](docs/credit.md), [README](README.md). |
| [DERAL/SEAB-PR](https://www.agricultura.pr.gov.br/deral/precos) | 37 abas mensais do arquivo revisado, 38 séries, 12.345 observações positivas (1995–2025); conversão local. | Não redistribuir sem confirmação específica; manter ruptura de unidade da batata e separar variedades. [Decisões](docs/market-data-017.md). |
| [ANP — série histórica](https://www.gov.br/anp/pt-br/assuntos/precos-e-defesa-da-concorrencia/precos/precos-revenda-e-de-distribuicao-combustiveis/serie-historica-do-levantamento-de-precos) | 12 arquivos validados individualmente e em conjunto (48314537768): 77.467 observações, 132 séries, 66 partições, 33 geografias. Conversor local; não integra contagem pública. | Validar conjunto, periodicidade, município, praça e R$/L, diesel genérico/S10, revenda/distribuição; verificar fundamento específico de reutilização antes de redistribuir dados transformados. [Decisões](docs/market-data-017.md), [conversor](scripts/convert_anp_diesel.py). |
| [B3 UP2DATA](https://www.b3.com.br/pt_br/market-data-e-indices/servicos-de-dados/up2data/dados-disponiveis/) | Contratos/importação local, sem feed público autorizado de ajustes históricos. | Obter acesso e termos específicos; preservar ticker, vencimento, moeda e unidade, distinguir preço físico de ajuste futuro; sem scraping ou credenciais no projeto. [Mercado](docs/market.md), [hedge](docs/hedge.md). |

Após a revisão de 2026-12-14, há 309.363 observações em 417 séries de 34 das 63 opções. Restam 29 categorias sem histórico incorporado. O inventário específico e os planos de aquisição estão em [docs/market-data-017.md](docs/market-data-017.md) e [docs/market-source-requests.md](docs/market-source-requests.md). Minutas não enviadas não representam pedidos protocolados nem autorização. FAOSTAT/Pink Sheet foram avaliadas, não misturadas como preços do produtor brasileiro.

## Mamona — extensão local de 10/12

[Arquivo oficial 2008–2025](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/custos-de-producao/arquivos-custo-de-producao/agricolas/serie-historica-custos-mamona-2008-a-2025.xlsx/view), aberto na [auditoria de catálogo](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48295318823/job/148273065757): SHA-256 `9d2958e0761c3ae0cb6f37d4ffcb4cce3fc3ddedb6762f81fb5921cfa4738ba5`, 27 abas, ocorrências de cabeçalhos 60 kg (12) e 50 kg (14). Incluído na nova matriz de normalização local, não se presume aceitação; unidade 50 kg não convertida. Contagens anteriores não se alteram até validação real. Nenhuma autorização adicional de redistribuição, nenhum dado incorporado. [Método](docs/conab-costs-audit.md).

## Verificação de execução em 10/12

No commit `ba43f14`, os jobs [Conab](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48528291100) (12/12), [DERAL/IPCA](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48528291208) (38 séries/12.345 observações DERAL, 388 meses IPCA, gerador offline), [ANP](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48528291256) (12 inspeções e combinado) e [BCB/IBGE](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48528291134) concluíram success. Sem nova aquisição independente nesta rodada, sem alteração de dados incorporados, cobertura publicada ou permissões. Referência: [auditoria 10/12](docs/auditoria-tecnica-2026-12-10.md).

## Revisão da fonte Conab em andamento (09/12)

Foram consultados os logs dos 12 arquivos da execução 48295907233 e o leiaute oficial registrado anteriormente para milho2. As duas variantes de cabeçalho são explícitas, não uma inferência de safra ou tipo de relatório. A execução 48310134630 confirmou 985/723 com os mesmos hashes dos 12 arquivos. A inspeção do trigo (mesmo hash, execução 48295318823) identificou 34 ocorrências do cabeçalho R$/t; a unidade não integra o contrato de 60 kg. O leitor agora restringe formatos de 60 kg e registra diagnósticos agregados, sem transformar unidades ou redistribuir dados. A execução 48311126633 manteve 985/723/12 e encontrou 30 abas rejeitadas com cabeçalho R$/t no trigo. Novo leitor opcional preserva R$/t em schema local distinto, com produtividade explícita e verificação independente; não redistribui nem alimenta o painel. Nova execução deve confirmar aceitação e hashes. Diagnósticos detalhados permanecem somente no relatório JSON local, sem distribuição de dados adicionais. [Auditoria e evidências](docs/conab-costs-audit.md).

## Procedimento para qualquer fonte nova/alterada

A revisão de continuidade do HEAD 40d7814 em 09/12/2026 não acrescentou dados nem revalidou fontes externas; as contagens abaixo/acima continuam vinculadas aos respectivos runs. Não inferir alteração de cobertura, licença ou autorização a partir da aprovação de testes documentais.

1. Registrar provedor, URL primária, data de coleta/publicação/referência, licença e uso permitido, versão/hash bruto, arquivo/aba/célula ou identificador, produto, praça, unidade, moeda, nível comercial, frequência, período, método e limitações.
2. Inventariar integralmente o recorte autorizado, validar tipos, datas, valores, chaves e duplicatas, distinguir ausências e zeros legítimos; preservar originais e justificar cada exclusão/quarentena. Registrar hash normalizado separado do bruto, teste e contagem aceitos/rejeitados.
3. Comparar somente observações com dimensões compatíveis; não interpolar preços ou converter unidade sem dado necessário e metodologia explícita. Diferenciar hipóteses, dados reais e resultados derivados. Omitir cards/gráficos sem evidência; explicitar lacuna.
4. Rever licença de cada dataset e transformação antes de distribuir. Arquivos locais de trabalho, dados pessoais e segredos nunca entram no repositório. A licença do código não se estende automaticamente a dados.
5. Documentar a alteração aqui e na metodologia de domínio, registrar testes em [TESTS.md](TESTS.md) e atualização no [CHANGELOG.md](CHANGELOG.md).

### Disponibilidade da Conab e validação parcial

A execução 48311864051 validou dez arquivos com hashes iguais à baseline: 862 aceitas (+84), 558 revisões, 10 índices. Milho2 e girassol não foram obtidos por ENETUNREACH. A contagem completa 985/723/12 permanece a última confirmada. R$/t: 30 revisões, nenhuma referência aceita. Aquisição agora prevê no máximo três tentativas somente para falhas transitórias explícitas, com pausas de 1 e 2 segundos; sem retry de acesso negado, rate limit, Retry-After ou conteúdo inválido, sem fonte substituta. A execução real nova é necessária para atualizar a contagem completa.


### Atualização de 09/12 — baseline completa e ANP

Execução 48312919166 confirmou 1.086/622/12, os 12 hashes iguais e nenhum custo R$/t aceito. Substitui baseline 985/723/12; registros anteriores permanecem históricos.

A [página oficial agregada ANP](https://www.gov.br/anp/pt-br/assuntos/precos-e-defesa-da-concorrencia/precos/precos-revenda-e-de-distribuicao-combustiveis/serie-historica-do-levantamento-de-precos), consultada em 09/12, indica atualização 27/11/2026 semanal e 10/11/2026 mensal, cobertura nacional, regional, estadual e municipal e mudança de médias simples para ponderadas em 2004 (municípios continuam simples). A [página de dados abertos por posto](https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/serie-historica-de-precos-de-combustiveis) é outro recorte; [metodologia oficial](https://www.gov.br/anp/pt-br/assuntos/precos-e-defesa-da-concorrencia/precos/precos-revenda-e-de-distribuicao-combustiveis/informacoes-levantamento-de-precos-de-combustiveis) distingue agregados de dados abertos. Não assumir que condições de um conjunto se estendem automaticamente ao outro. Manter partições agregadas locais, sem redistribuição até revisão específica. Workflow combinado deve confirmar hashes, contagens, datas, unidades, todas as observações no modelo do navegador. Municípios pendentes.

ANP: [validação combinada 48314537768](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48314537768) confirmou 77.467 observações, 132 séries, 66 arquivos e 33 geografias com parser do Mercado. Não equivale a autorização de redistribuição ou cobertura municipal. A execução DERAL/IPCA 48314537732 confirmou a leitura das fontes, mas falhou no gerador offline, corrigido na etapa seguinte e ainda sujeito a novo CI. Conab 48314537766 manteve 1.086/622/12 e hashes originais.

### Auditoria completa de 09/12/2026 (Ciclo 4)

A auditoria integral registrada em [auditoria de dados e qualidade](docs/auditoria-dados-e-qualidade-2026-12-09.md) conferiu todos os 31 arquivos em `docs/market-data/` (191 séries, 271.480 obs.), os recortes embutidos em `docs/mercado.html` (totalizando 417 séries e 309.212 obs. em 34/63 categorias, 0 duplicatas, 388 meses IPCA, 118 trimestres de abate e 5 culturas de progresso), e impôs finais de linha `LF` via `.gitattributes` para garantir correspondência exata de `data_sha256` em qualquer sistema operacional. A verificação automatizada permanente foi incorporada em [test_data_and_site_integrity.py](tests/test_data_and_site_integrity.py). As 29 categorias sem histórico público permanecem sem preenchimento sintético até autorização/aquisição específica.

### Revisão de licenciamento ANP e candidatas CEPEA (10/12/2026 · R05/R06)

- **Diesel ANP (`CC BY-ND 3.0`):** a licença padrão do portal Gov.br/ANP (`Creative Commons Atribuição-SemDerivações 3.0`) restringe a redistribuição de versões *derivadas/convertidas* sem autorização específica de dados abertos. Isso confirma a decisão de manter as 12 planilhas agregadas de diesel ANP apenas para processamento local via `scripts/normalize_anp_diesel.py`, sem redistribuição no repositório até confirmação explícita ou autorização documental para os arquivos derivados.
- **Candidatas CEPEA/ESALQ (`CC BY-NC 4.0`):** sob a mesma licença não comercial com atribuição já verificada para Café Arábica/Robusta, o CEPEA publica indicadores oficiais de **Laranja Indústria** e **Açúcar Cristal** (distinto de açúcar refinado). Em inspeção ao vivo com `scripts/discover_cepea_prices.py` (10/12/2026), `acucar` retornou os dois arquivos XLS oficiais já integrados em `docs/market-data/` (`id=53` e `id=308`), enquanto `citros` retornou `OFFICIAL_LINKS=["citros", []]` (sem links anônimos `/indicador/series/` publicados na página, exigindo exportação manual/cadastrada pelo usuário no portal CEPEA sem contorno automatizado).
