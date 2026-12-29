# Mercado agropecuário, preços históricos e ciclos

## Semanas até 21 de dezembro de 2026

Conab via [Painel Commodities](https://painelcommodities.com.br/dados/). Mesma atribuição dupla e uso informativo não comercial. Cada CSV foi lido por inteiro. As datas indicam a segunda-feira inicial da semana. Dos 15 arquivos de 17/12, 13 mudaram. Frango vivo e algodão em caroço mantiveram o mesmo SHA-256. Nenhuma imputação ou remoção de preço anterior.

Dos 10.335 registros de preços, 10.223 foram incorporados em 203 séries estaduais. Mantidos de fora 56 de milho em MT e 56 de arroz no RS devido às divergências com os boletins. Ovos continuam fora da seleção. O Mercado totaliza 309.733 observações em 417 séries, com 34 das 63 categorias cobertas.

Desde a base de 17/12 entraram 370 preços, sendo 39 em 07/12, 171 em 14/12 e 160 em 21/12. Nessas datas há, respectivamente, 170, 171 e 160 preços aceitos de 203 séries. Nem todas as UFs têm as mesmas semanas. Na laranja, o RS termina em 14/12, enquanto as outras nove séries chegam a 21/12.

No Plano há 348 acréscimos e 14 revisões de preço. São 9.268 preços do Painel em 183 séries com 980 células sem observação em 56 semanas de 01/12/2025 a 21/12/2026. Com os 400 preços do Siagro, o total é de 9.668 observações em 197 séries. As datas, fontes, unidades e preços anteriores dos planos guardados continuam identificados pela edição de referência.

### Revisões nas semanas já disponíveis

| Produto | Estado | Semana | Unidade | Em 17/12 | Em 29/12 |
| --- | --- | --- | --- | ---: | ---: |
| Arroz | RJ | 2026-11-30 | R$/saca 50 kg | 73,50 | 74,50 |
| Cana | MA | 2026-11-30 | R$/kg | 0,130 | 0,140 |
| Cana | RJ | 2026-11-30 | R$/kg | 0,110 | 0,130 |
| Feijão genérico | RJ | 2026-11-30 | R$/saca 60 kg | 283,20 | 294,60 |
| Leite | MG | 2026-11-30 | R$/litro | 2,79 | 2,66 |
| Leite | MS | 2026-11-30 | R$/litro | 2,26 | 2,31 |
| Leite | PR | 2026-11-30 | R$/litro | 2,67 | 2,63 |
| Leite | RJ | 2026-11-30 | R$/litro | 2,48 | 2,41 |
| Leite | RS | 2026-11-30 | R$/litro | 2,33 | 2,28 |
| Leite | SC | 2026-11-30 | R$/litro | 2,57 | 2,41 |
| Raiz de mandioca | RJ | 2026-11-30 | R$/kg | 0,460 | 1,365 |
| Milho | MG | 2026-11-30 | R$/saca 60 kg | 57,60 | 58,20 |
| Milho | MG | 2026-12-07 | R$/saca 60 kg | 58,20 | 58,80 |
| Milho | RJ | 2026-11-30 | R$/saca 60 kg | 85,20 | 86,40 |

O motivo das revisões não foi informado. A mandioca no RJ em 30/11 passou de R$ 0,460 para R$ 1,365/kg. Nas quatro semanas anteriores o arquivo traz R$ 1,635/kg e nas três seguintes R$ 1,360/kg. O guia converte R$ 1,365/kg em R$ 1.365,00/t sem arredondar antes da conversão. O milho em MG na semana de 07/12 já tinha passado de R$ 57,00 para R$ 58,20 e agora passou para R$ 58,80 por saca de 60 kg.

### Arquivos lidos em 29/12/2026

| CSV | UTC | Última semana | Linhas de preço | Aceitas | Novas | SHA-256 da resposta |
| --- | --- | --- | ---: | ---: | ---: | --- |
| [Algodão em caroço](https://painelcommodities.com.br/dados/conab-algodao-em-caroco.csv) | 16:16:49 | 2026-09-21 | 15 | 15 | 0 | `421e7bf4ed96f352c8b5ba507190984b39261fbf31555856c18d155c8608d87c` |
| [Algodão em pluma](https://painelcommodities.com.br/dados/conab-algodao-em-pluma.csv) | 16:16:49 | 2026-12-21 | 478 | 478 | 20 | `237b7049a258e3bb18e8c63eaf556a44001533b43bcf1477da708417db449ad3` |
| [Arroz](https://painelcommodities.com.br/dados/conab-arroz.csv) | 16:16:48 | 2026-12-21 | 863 | 807 | 34 | `7de440e50ed372b88c74baadf4aea1080e0f4b491e7c3cc1dfa4904ce1c647b1` |
| [Boi](https://painelcommodities.com.br/dados/conab-boi.csv) | 16:16:48 | 2026-12-21 | 500 | 500 | 18 | `35c1708cf4421fa3f5b47c75b1c18925120b71be3995d747ea82f220b5c3452e` |
| [Cana](https://painelcommodities.com.br/dados/conab-cana-de-acucar.csv) | 16:16:49 | 2026-12-21 | 569 | 569 | 19 | `0d6aca5356bc56b9bc12e3a7f655ff2b64f24b8260eb279b9ff8da0d40d9094d` |
| [Feijão genérico](https://painelcommodities.com.br/dados/conab-feijao.csv) | 16:16:49 | 2026-12-21 | 1125 | 1125 | 41 | `b12083a42d9f04d8969e8c732633fdad185163cde3b886ccb7dc44f1907242c6` |
| [Frango vivo](https://painelcommodities.com.br/dados/conab-frango.csv) | 16:16:49 | 2026-11-02 | 180 | 180 | 0 | `275ec65f86e8f1c8c85b1ca85ca8a38d2c6af50d42a4a949ef79b5dea99a8dc1` |
| [Laranja genérica](https://painelcommodities.com.br/dados/conab-laranja.csv) | 16:16:49 | 2026-12-21 | 531 | 531 | 19 | `ffe2dca558cc496e0712af6c265ac598fc4e7a8fb82943f089557b2b4fb2ac87` |
| [Leite](https://painelcommodities.com.br/dados/conab-leite-de-vaca.csv) | 16:16:48 | 2026-12-21 | 1479 | 1479 | 60 | `9cfdcfd6d49bec96b55da7de69f0de5a23bb63f6a67d549d4ba75026267f7895` |
| [Raiz de mandioca](https://painelcommodities.com.br/dados/conab-raiz-de-mandioca.csv) | 16:16:49 | 2026-12-21 | 1167 | 1167 | 41 | `34990572a2472cbc906e72ca3368042bddff92ad39ae1e749e8d053b06bcaeca` |
| [Milho](https://painelcommodities.com.br/dados/conab-milho.csv) | 16:16:48 | 2026-12-21 | 1283 | 1227 | 49 | `d9374a88cdb44bca73f9c66c8c7c94b1761ffab7a30c2e23aa8d9632dbba8157` |
| [Soja](https://painelcommodities.com.br/dados/conab-soja.csv) | 16:16:48 | 2026-12-21 | 871 | 871 | 31 | `ee3ee4e1736cbba49159e5a5b490e7b8cdd5e6afcd72b3c256797395a655ec63` |
| [Sorgo granífero](https://painelcommodities.com.br/dados/conab-sorgo-granifero.csv) | 16:16:49 | 2026-12-21 | 560 | 560 | 21 | `7920b83ed67214e50fa0fa7476daec0d7baf4fbdccbb29a01505544789966e6f` |
| [Suíno](https://painelcommodities.com.br/dados/conab-suino.csv) | 16:16:49 | 2026-12-21 | 282 | 282 | 2 | `190190d7b6b97f80b2b9b14c948a1270b5b6fac18e5f09cf0c41cdcabac150e8` |
| [Trigo](https://painelcommodities.com.br/dados/conab-trigo.csv) | 16:16:49 | 2026-12-21 | 432 | 432 | 15 | `dea7ac598d764315e942faff7640bf9025f3d498df0a8979f77015caa0d3b40b` |

SHA-256 do JSON compacto em UTF-8, na ordem dos vetores incorporados

- SUPPLEMENTAL · `ad6a3e371f98358a08b2d8514fbefe7a419ad83ec1773acd60ddd7f79343b7b6`
- SUPPLEMENTAL_META · `54fed6de99bd18c1667feb53d242774527714a259d871bc1b86edae2789b1bcf`
- PANEL · `b1cc30b1535ccf0b16ef29872c11da3965d290911337e04025289b0c5dc568f2`

## Planilhas do Paraná

Consulte [farelo de soja](mercado.html#farelo_soja) e clique em
**Consultar preços do Paraná**, ou abra **Preços mensais do Paraná · DERAL**.
Confira as [condições da fonte](https://www.agricultura.pr.gov.br/deral/precos).
Se tiver direito de uso, abra em conjunto ou separadamente os originais
sem editar. O navegador confere cada edição por SHA-256 e só aplica o
lote se todos passarem. Se o fornecedor substituir o arquivo, será
necessário analisar a nova edição antes de habilitá-la.

- [Recebidos](https://www.agricultura.pr.gov.br/system/files/publico/Precos/pmrp.xls)
  cobre 25 produtos, inclusive laranja para indústria por 40,8 kg
  e pera de mesa por 20 kg. Preço à vista livre de impostos.
- [Atacado](https://www.agricultura.pr.gov.br/system/files/publico/Precos/pmva.xls)
  cobre seis produtos, com ICMS do Paraná. São 13 competências de
  2025-11 a 2026-11 em ambas as planilhas. O fim do mês identifica
  a média. Veja os meses sem preço em **Histórico observado**.
- [Histórico](https://www.agricultura.pr.gov.br/system/files/publico/Precos/sh95atacado.xls)
  amplia o atacado de farelo 48% e ovos tipos 2 e 3 até 1995-01.
  Os seis pontos em comum são contados uma vez. O farelo por tonelada
  não representa o custo da dieta ou o preço entregue na fazenda.

Use o filtro **DERAL** e selecione o nível comercial. Para o produtor,
compare o custo na mesma unidade. O CSV nominal conserva a precisão dos
preços. Reimportar o CSV apenas declara a origem. **Remover apenas os
XLS do DERAL** preserva as demais importações. Sem inclusão desses preços
no site ou no ZIP e sem alteração dos planos salvos.

## Atacado nas Ceasas

Para conferir o preço mais frequente do dia em um entreposto, abra
[Chuchu](mercado.html#chuchu) e escolha **Consultar atacado nas Ceasas**.
Confira os termos da Conab. Se tiver direito de uso, baixe o [CSV diário
original](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/hortigranjeiros-prohort/arquivo-de-dados/precos_diarios_20261214_115639.csv)
e selecione-o na página, sem abrir e salvar em uma planilha. Também pode
usar **Importar dados e atualizar o histórico local**. O navegador precisa
de SHA-256 (Web Crypto). Com o arquivo em mãos, a leitura funciona sem rede.
Troque produto e praça na mesma aba. Restaurar a amostra remove a consulta.

O valor representa o atacado. Município, UF e código IBGE identificam o
entreposto informado pela fonte. Não há origem do lote, frete nem valor
líquido recebido pelo produtor. Por isso a série fica fora da comparação
com o custo da fazenda, das relações de troca e do preenchimento do plano.
O CSV nominal preserva produto original, Ceasa, UF e código no campo
`market`. Ao reabrir o extrato, a origem é declarada pelo usuário.
Só o arquivo diário integral pode receber a indicação de edição verificada.

### Conferência de 2026-12-15

O [catálogo](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/hortigranjeiros-prohort/arquivo-de-dados/arquivos-de-dados) mudou em 2026-12-14.
A [norma Conab 30.305](https://www.gov.br/conab/pt-br/acesso-a-informacao/institucional/atos-normativos/normas-da-organizacao/operacoes/30-305_norma_captacao_divulgacao_dados_comercializacao_20_9_23.pdf),
pp. 8–9, III, itens 2 e 3, define o preço modal diário e as unidades já
convertidas pelo entreposto. O CSV contém 14.168 preços em R$/kg,
1.012 em R$/unidade e 638 em R$/dúzia. As 15.818 observações são
positivas, sem duplicidade por produto, entreposto e dia. Há 46 datas
de 2026-10-08 a 2026-12-14, 48 produtos, 32 Ceasas, 15 UFs e
1.464 séries. Em 172 séries há apenas um dia. Não interpolar nem
interpretar o recorte como histórico completo.

Nove das 29 categorias sem preços incorporados admitem consulta local
em 284 séries com 3.084 pontos. Abacate, banana-nanica, beterraba,
cebola, cenoura, chuchu, repolho e tomate estão em R$/kg. Couve-flor
está em R$/unidade. Mandioca/aipim e laranja-pera entram nas categorias
gerais, com o nome original. A variedade não indica o destino da laranja.
Os outros 37 rótulos ficam separados na seleção e usam `outro` no CSV.
Não atribuir calibre ao ovo, tipo à batata nem tratar milho verde como grão.

O XLSX diário confirma todas as linhas, metadados e valores em centavos.
Diferenças de representação decimal de até 3 × 10⁻¹⁵ no XML não alteram
os valores em ponto flutuante. Usar o CSV original com vírgula decimal.
Os dois arquivos mensais foram inspecionados só quanto à estrutura.
Quantidades, origem e preço médio mensal seguem fora da série diária.
O rodapé do portal indica CC BY-ND 3.0. Não há confirmação específica
para redistribuir os dados transformados. Arquivos e cotações ficam
fora do repositório e do ZIP. Reavaliar o histórico anterior indicado
na p. 11 da norma e conferir os termos antes de ampliar a cobertura.

| Documento consultado | SHA-256 |
| --- | --- |
| Catálogo | `856fa901d1f6c9970ac3a9b5ac782567233aacc08d074ee66ec9c6dd8a39308d` |
| Norma 30.305 | `d85765574aa544f300a7ade34b2cb9ac4a4f5cb8d29a5c15e66ea7e20dce6865` |
| CSV diário | `ed4713f73ecd323f9fdf1137a6dadef0df4f23e136d82c17d712adc1b9f415a2` |
| [XLSX diário](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/hortigranjeiros-prohort/arquivo-de-dados/precos_diarios_8_10_26_a_14_12_26.xlsx) | `f6657cbf11fbe49f3cafb88e02c16762469c55b71fde4cfbe61eb89d458b7171` |
| [Setembro](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/hortigranjeiros-prohort/arquivo-de-dados/Prohort_mensal_set_2026.xlsx) | `9180f441e4342520e07a32450ac30703459c04ea687e4e2a74e1450f18b6e8c6` |
| [Outubro](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/hortigranjeiros-prohort/arquivo-de-dados/prohort_mensal_out_2026.xlsx) | `a7f5abc0b13bdf89e8a2b4ecce6daa1beaeaaebaf13cad8d29ae4cab2206c4f9` |

## Do Mercado ao plano · 2026-12-14

O atalho usa a última observação nominal da série semanal ao produtor
selecionada, inclusive quando a consulta está em termos reais. A data
fica explícita. O plano resolve localmente a chave pública de produto,
UF, fonte e data. Para outras semanas, use o seletor do plano. A ação
não transfere valores de importações, preços de atacado, futuros ou
indicadores de outro nível comercial. Consulte [como comparar o preço
com os gastos](project.md#preço-da-semana). A lista de datas e preços
que cobrem o gasto só é montada quando solicitada.

No caso da [laranja](mercado.html#laranja_generica), o atalho usa apenas
a série geral da Conab via Painel Commodities. São 531 preços em dez UFs
de 2025-12-01 a 2026-12-21. Há 56 semanas em AL, DF, MG, PR, SE e SP,
55 na BA, 54 no PA, 53 em GO e 33 no RS. As semanas ausentes permanecem
vazias. As séries por destino do DERAL e o atacado das Ceasas não entram
na conta. [Conversão em toneladas](project.md#laranja-canola-girassol-e-mamona).

O recorte de 29/12 contém 417 séries, 309.733 pontos e 34 de 63 categorias com
preços. As 29 restantes não ganham cotações por associação com outro
produto. A ampliação desta rodada está na [PPM](livestock.md), separada
das cotações. Permanecem os limites de uso e redistribuição das fontes.

## Preços semanais de dezembro de 2026

Na releitura de 2026-12-17 (UTC), 14 dos 15 arquivos da Conab via
[Painel Commodities](https://painelcommodities.com.br/dados/) tinham
o mesmo SHA-256 de 14/12. O [CSV de milho](https://painelcommodities.com.br/dados/conab-milho.csv)
mudou apenas em Minas Gerais, na semana iniciada em 07/12/2026.
O preço ao produtor passou de R$ 57,00 para R$ 58,20 por saca de 60 kg.
O intermediário não informou o motivo. A diferença de R$ 1,20 é uma
revisão do preço da mesma semana. A última semana disponível segue
sendo 07/12, com lacunas por produto e estado.

Para conferir a revisão, `scripts/review_market_sources.py` compara as
observações por produto, UF, unidade, nível, frequência, fonte e data.
O arquivo de milho tem 1.232 linhas de preços, 1.178 aceitas. SHA-256
`48c4d8287e6117d0c25eead11786980074d19662490149b6a52dfd0b5b7dd51f`.
A troca isolada de `MG;2026-12-07;58,2` pela linha anterior
`MG;2026-12-07;57` reproduziu o SHA-256 registrado em `e6e9fbd`,
`1e16ce97fdb6e24e72f44e2b7521f0c6e1ebc4119cbb59d1a04e5a54c6992f82`.
Sem inclusões, remoções ou mudanças nas 108 retenções dos 15 arquivos.

Em 2026-12-14 foram conferidos os 15 CSVs do
[Painel Commodities](https://painelcommodities.com.br/dados/) já usados
pelo Mercado. A origem primária é a Conab. Os 9.961 registros incluem
9.853 observações aceitas e 108 retidas. O total do Mercado chegou a
309.363 preços em 417 séries. São 151 observações adicionais, das quais
131 na semana iniciada em 07/12 e 20 em novembro. A cobertura continua
em 34 das 63 opções. Consulte os hashes por arquivo em
**Cobertura e arquivos das séries** no [Mercado](mercado.html).

O preço do arroz no Maranhão para 30/11/2026 passou de R$ 84,50 para
R$ 85,75 por saca de 50 kg no arquivo do intermediário. Mantivemos o
valor da nova edição após conferir a identidade do registro. A fonte
não informa a causa. O código e os dados anteriores estão em `bcb47bb`.
Os preços de milho MT e arroz RS via Painel continuam em revisão por
divergência com os boletins. Cada série retida tem 54 pontos. Ovos
continuam fora dessa fonte por unidade pendente.

No [plano](project.md#preço-da-semana) há apenas produtos compatíveis.
Não agregue boletim e intermediário em uma mesma frequência. Não use a
proporção histórica como probabilidade de cobrir o custo na próxima safra.

## Boletins do Espírito Santo

Se tiver autorização para uso local, obtenha um ou mais PDFs originais
do [Sispreço do Incaper](https://incaper.es.gov.br/sispreco) pelos links
no [manifesto](../scripts/incaper_sources.json). Guarde-os em uma pasta
privada. Para gerar o arquivo use Python 3.10+ e o utilitário opcional
`pdftotext` (Poppler) no terminal, a partir da raiz do repositório.
Substitua os caminhos pelos seus. O arquivo de saída precisa ser novo.

```sh
PYTHONPATH=src python scripts/import_incaper.py ~/boletins ~/precos-es.json --confirm-local-use
```

Escolha o produto em [Mercado](mercado.html#chuchu) e importe o JSON.
Confira a série e informe o custo na mesma unidade para ver em quantos
meses o preço o cobriu. Na importação a seleção segue a mesma série,
depois o mesmo produto e por último o primeiro produto recebido. Os
filtros de mercado e nível voltam a exibir todas as opções. A coluna
**Mensal** é a média publicada ao produtor no ES. O último dia do mês
identifica o período. Não indica uma transação nessa data. O Incaper
acompanha municípios de produção expressiva e pode revisar os dados.

O conversor trabalha sem rede. Confere SHA-256 antes da extração,
ano, mês, cabeçalho, produto, unidade, seis posições e número de linhas
mapeadas. Usa centavos nominais publicados sem refazer a média das
semanas. Um asterisco na média não cria ponto. Duplicatas e arquivos
desconhecidos são contados e ignorados. Arquivos revisados pela fonte
exigem nova conferência. Não reúna por média culturas, tipos de café,
ovos de tamanhos diferentes ou mandioca de mesa e industrial.
Veja [escopo e lacunas](../DATA_SOURCES.md). Mantenha os arquivos privados.

## O preço cobriu meu custo?

Para produtor, indicador físico ou série local à vista em reais, informe
o custo da unidade vendável na mesma base do gráfico. A diferença é a
última cotação válida da janela menos o custo. A frequência conta preços
maiores ou iguais ao custo entre as observações disponíveis. Não há
interpolação, ponderação por volume ou reconstrução do custo histórico.
No modo real, expresse o custo em poder de compra do mês indicado. Mudar
de série ou base limpa a hipótese. O CSV continua nominal e integral.

A demonstração empacota os 31 arquivos normalizados do CEPEA/ESALQ na
página local e verifica os bytes com SHA-256 por produto. O navegador
precisa oferecer Web Crypto. A página comum mantém a carga sob demanda
na própria origem. Os históricos locais do DERAL e diesel ficam de fora.

## Conferência de 2026-12-12

[Resultados por fonte e limites da atualização](auditoria-2026-12-12.md).
Os 389 meses do IPCA foram reconferidos no IBGE. O acesso ao SGS falhou
na nova tentativa. A comparação com o BCB abaixo é da coleta de 11/12.
O novo [histórico de produção física](regional.md) não amplia o acervo de
preços de Mercado. Os eixos se ajustam à largura sem alterar observações.

## IPCA de novembro de 2026

Coleta de 2026-12-11. [IBGE/SIDRA 1737](https://apisidra.ibge.gov.br/values/t/1737/n1/all/v/2266/p/all), Brasil (NC 1), variável 2266, número-índice (MC 30), dezembro de 1993 = 100. Dos 564 meses retornados, os 389 desde julho de 1994 conferem com a [API de agregados do mesmo produtor](https://servicodados.ibge.gov.br/api/v3/agregados/1737/periodos/all/variaveis/2266?localidades=N1%5Ball%5D). Os 388 anteriores permaneceram iguais. As variações calculadas por `100 × (índice atual / anterior − 1)`, arredondadas para duas casas, coincidem de janeiro a novembro com a [série SGS 433 do BCB](https://api.bcb.gov.br/dados/serie/bcdata.sgs.433/dados?formato=json&dataInicial=01/01/2026&dataFinal=11/12/2026). O BCB divulga o índice do IBGE. Esta comparação verifica a transformação, sem constituir outra pesquisa de preços.

No exemplo do boi, a cotação nominal de 02/10 permanece em R$ 329,33 por arroba. Na tabela de preços reais, `329,33 × 7.734,33 / 7.706,59` resulta em R$ 330,52 de novembro. Meses sem índice ficam de fora. A API oficial precisa informar os códigos de unidade e nível. Extratos locais reduzidos continuam aceitos se omitirem essas colunas integralmente.

SHA-256 dos arquivos brutos, sem redistribuir as respostas de conferência.

| Consulta | SHA-256 |
| --- | --- |
| SIDRA 1737 | `e16c5d12c55a51cf5a0335626d88bbc0557b5b98c39a03e9291edb2b6495aade` |
| Agregados | `ff8f5afe3b3a8dfb3b08c845a4aa42782156ca1ea092920446e1cfaeafc82b20` |
| BCB SGS 433 | `9e5ce6d0c3831eb4191d6a0d79828ee1b1936b18c7f23bf5b9cd67163a295623` |
| [SIDRA 1092](https://apisidra.ibge.gov.br/values/t/1092/n1/all/v/284/p/all/c12716/115236/c18/992,56,111735/c12529/118225), 118 trimestres de abate até 2026-Q2 idênticos à base | `faa852a27415a44873251880cb875cbbfbf15ab1f46824eeb10d96b6a8b8015e` |

## Escopo do painel

A página mercado.html separa produto, praça, unidade, nível comercial,
fonte e frequência. Não é feed em tempo real e não faz consultas automáticas.
O recorte público ampliado inclui 19 séries, com 550 observações semanais
históricas da Conab/Siagro (06/02 a 02/10/2026), de 30 boletins aceitos.
A amostra inicial tinha 15 séries e 57 observações; todos esses valores
foram conferidos e preservados na ampliação. São médias recebidas pelo
produtor, e não valores de futuros, preços mínimos ou cotações de hoje.
O recorte não é o histórico completo da Conab. Quando não há série,
exibimos ausência; não copiamos valores de outro produto ou região.
Dados de terceiros não estão sob MIT nem são incluídos no wheel.

Fontes da base (página 1 dos resumos; referência = último dia da semana,
não data de publicação). Teste de aquisição: [GitHub Actions 48180048203](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48180048203), em 08/12/2026. Todos os pontos coincidentes com a amostra anterior foram conferidos; não houve substituição de valor. Boletins excluídos: 1, 2, 3, 4, 5, 19, 20, 21, 22, 29. Não preencher as lacunas.

| Referência | Boletim Conab | Observações |
|---|---|---:|
| 2026-02-06 | [06](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/analises-do-mercado-agropecuario-e-extrativista/analises-de-mercado/historico-semanal/historico-semanal-resumo-executivo/desempenho-de-mercado-2026-1/desempenho_de_mercado06.pdf) | 17 |
| 2026-02-13 | [07](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/analises-do-mercado-agropecuario-e-extrativista/analises-de-mercado/historico-semanal/historico-semanal-resumo-executivo/desempenho-de-mercado-2026-1/desempenho_de_mercado07.pdf) | 17 |
| 2026-02-20 | [08](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/analises-do-mercado-agropecuario-e-extrativista/analises-de-mercado/historico-semanal/historico-semanal-resumo-executivo/desempenho-de-mercado-2026-1/desempenho_de_mercado08.pdf) | 17 |
| 2026-02-27 | [09](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/analises-do-mercado-agropecuario-e-extrativista/analises-de-mercado/historico-semanal/historico-semanal-resumo-executivo/desempenho-de-mercado-2026-1/desempenho_de_mercado09.pdf) | 17 |
| 2026-03-06 | [10](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/analises-do-mercado-agropecuario-e-extrativista/analises-de-mercado/historico-semanal/historico-semanal-resumo-executivo/desempenho-de-mercado-2026-1/desempenho_de_mercado10.pdf) | 17 |
| 2026-03-13 | [11](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/analises-do-mercado-agropecuario-e-extrativista/analises-de-mercado/historico-semanal/historico-semanal-resumo-executivo/desempenho-de-mercado-2026-1/desempenho_de_mercado11.pdf) | 17 |
| 2026-03-20 | [12](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/analises-do-mercado-agropecuario-e-extrativista/analises-de-mercado/historico-semanal/historico-semanal-resumo-executivo/desempenho-de-mercado-2026-1/desempenho_de_mercado12.pdf) | 19 |
| 2026-03-27 | [13](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/analises-do-mercado-agropecuario-e-extrativista/analises-de-mercado/historico-semanal/historico-semanal-resumo-executivo/desempenho-de-mercado-2026-1/desempenho_de_mercado13.pdf) | 19 |
| 2026-04-03 | [14](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/analises-do-mercado-agropecuario-e-extrativista/analises-de-mercado/historico-semanal/historico-semanal-resumo-executivo/desempenho-de-mercado-2026-1/desempenho_de_mercado14.pdf) | 19 |
| 2026-04-10 | [15](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/analises-do-mercado-agropecuario-e-extrativista/analises-de-mercado/historico-semanal/historico-semanal-resumo-executivo/desempenho-de-mercado-2026-1/desempenho_de_mercado15.pdf) | 18 |
| 2026-04-17 | [16](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/analises-do-mercado-agropecuario-e-extrativista/analises-de-mercado/historico-semanal/historico-semanal-resumo-executivo/desempenho-de-mercado-2026-1/desempenho_de_mercado16.pdf) | 19 |
| 2026-04-24 | [17](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/analises-do-mercado-agropecuario-e-extrativista/analises-de-mercado/historico-semanal/historico-semanal-resumo-executivo/desempenho-de-mercado-2026-1/desempenho_de_mercado17.pdf) | 19 |
| 2026-05-01 | [18](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/analises-do-mercado-agropecuario-e-extrativista/analises-de-mercado/historico-semanal/historico-semanal-resumo-executivo/desempenho-de-mercado-2026-1/desempenho_de_mercado18.pdf) | 19 |
| 2026-06-05 | [23](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/analises-do-mercado-agropecuario-e-extrativista/analises-de-mercado/historico-semanal/historico-semanal-resumo-executivo/desempenho-de-mercado-2026-1/desempenho_de_mercado23.pdf) | 19 |
| 2026-06-12 | [24](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/analises-do-mercado-agropecuario-e-extrativista/analises-de-mercado/historico-semanal/historico-semanal-resumo-executivo/desempenho-de-mercado-2026-1/desempenho_de_mercado24.pdf) | 19 |
| 2026-06-19 | [25](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/analises-do-mercado-agropecuario-e-extrativista/analises-de-mercado/historico-semanal/historico-semanal-resumo-executivo/desempenho-de-mercado-2026-1/desempenho_de_mercado25.pdf) | 19 |
| 2026-06-26 | [26](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/analises-do-mercado-agropecuario-e-extrativista/analises-de-mercado/historico-semanal/historico-semanal-resumo-executivo/desempenho-de-mercado-2026-1/desempenho_de_mercado26.pdf) | 19 |
| 2026-07-03 | [27](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/analises-do-mercado-agropecuario-e-extrativista/analises-de-mercado/historico-semanal/historico-semanal-resumo-executivo/desempenho-de-mercado-2026-1/desempenho_de_mercado27.pdf) | 19 |
| 2026-07-10 | [28](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/analises-do-mercado-agropecuario-e-extrativista/analises-de-mercado/historico-semanal/historico-semanal-resumo-executivo/desempenho-de-mercado-2026-1/desempenho_de_mercado28.pdf) | 19 |
| 2026-07-24 | [30](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/analises-do-mercado-agropecuario-e-extrativista/analises-de-mercado/historico-semanal/historico-semanal-resumo-executivo/desempenho-de-mercado-2026-1/desempenho_de_mercado30.pdf) | 19 |
| 2026-07-31 | [31](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/analises-do-mercado-agropecuario-e-extrativista/analises-de-mercado/historico-semanal/historico-semanal-resumo-executivo/desempenho-de-mercado-2026-1/desempenho_de_mercado31.pdf) | 19 |
| 2026-08-07 | [32](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/analises-do-mercado-agropecuario-e-extrativista/analises-de-mercado/historico-semanal/historico-semanal-resumo-executivo/desempenho-de-mercado-2026-1/desempenho_de_mercado32.pdf) | 18 |
| 2026-08-14 | [33](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/analises-do-mercado-agropecuario-e-extrativista/analises-de-mercado/historico-semanal/historico-semanal-resumo-executivo/desempenho-de-mercado-2026-1/desempenho_de_mercado33.pdf) | 18 |
| 2026-08-21 | [34](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/analises-do-mercado-agropecuario-e-extrativista/analises-de-mercado/historico-semanal/historico-semanal-resumo-executivo/desempenho-de-mercado-2026-1/Desempenho_de_Mercado34.pdf) | 18 |
| 2026-08-28 | [35](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/analises-do-mercado-agropecuario-e-extrativista/analises-de-mercado/historico-semanal/historico-semanal-resumo-executivo/desempenho-de-mercado-2026-1/desempenho_de_mercado35.pdf) | 18 |
| 2026-09-04 | [36](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/analises-do-mercado-agropecuario-e-extrativista/analises-de-mercado/historico-semanal/historico-semanal-resumo-executivo/desempenho-de-mercado-2026-1/desempenho_de_mercado36.pdf) | 19 |
| 2026-09-11 | [37](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/analises-do-mercado-agropecuario-e-extrativista/analises-de-mercado/historico-semanal/historico-semanal-resumo-executivo/desempenho-de-mercado-2026-1/desempenho_de_mercado37.pdf) | 18 |
| 2026-09-18 | [38](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/analises-do-mercado-agropecuario-e-extrativista/analises-de-mercado/historico-semanal/historico-semanal-resumo-executivo/desempenho-de-mercado-2026-1/desempenho_de_mercado38.pdf) | 18 |
| 2026-09-25 | [39](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/analises-do-mercado-agropecuario-e-extrativista/analises-de-mercado/historico-semanal/historico-semanal-resumo-executivo/desempenho-de-mercado-2026-1/desempenho_de_mercado39.pdf) | 18 |
| 2026-10-02 | [40](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/analises-do-mercado-agropecuario-e-extrativista/analises-de-mercado/historico-semanal/historico-semanal-resumo-executivo/desempenho-de-mercado-2026-1/desempenho_de_mercado40-2.pdf) | 19 |

[Consulta de preços Conab](https://consultaprecosdemercado.conab.gov.br/) permite reprodução com atribuição
e proíbe comercialização das informações. Amostra apenas informativa não
comercial, preserve a atribuição e os termos específicos. Não comercialize
a amostra. Não confundir licenciamento de código e dados.

## Atualização sob demanda (local)

Para produtos CEPEA listados abaixo, instale agrobr separadamente apenas se
desejar consultar o indicador e concordar com seus termos. Não existe
dependência obrigatória. CEPEA: CC BY-NC 4.0, uso comercial exige autorização.
Verifique [termos das fontes](https://agrobr.dev/docs/licenses/) e
[contrato do adaptador](https://agrobr.dev/docs/api/cepea/).

    python -m pip install agrobr
    agrofinbr market-fetch-cepea boi 2025-12-08 2026-12-08 --noncommercial > precos.json
    agrofinbr market-summary precos.json

Importe precos.json em Mercado. Use a data atual real e um período explícito.
Produtos aceitos: boi, bezerro, leite, milho, soja, soja_parana, cafe, cafe_robusta, algodao, arroz, trigo, acucar, acucar_refinado, etanol_hidratado, etanol_anidro, suino, frango_congelado, frango_resfriado, laranja_industria, laranja_in_natura.
O adaptador utiliza a API síncrona documentada, pede atualização e aceita
apenas registros identificados como CEPEA; recusa fallback, unidades
desconhecidas, duplicatas e observações futuras. Não garante cobertura de
todo o intervalo. A fonte pode publicar com atraso; leite tem frequência
mensal, etanol semanal. O comportamento de rede/cache do agrobr é próprio.
Nunca use consultas para enviar dados da propriedade.
Testes usam substituto sintético; consulta real ainda não foi executada
nesta revisão. Não redistribua automaticamente dados CEPEA pelo site.

## Formato de importação

O JSON utiliza somente arrays e strings, máximo 2 MiB, 400 séries e 30 mil
observações no total. Preço positivo, ponto decimal, até seis casas; data
AAAA-MM-DD a partir de 1990 e não futura. Exemplo **fictício**, não cotação:

    ["agrofinbr-market-v1",[["boi","SP","BRL/@","local","daily","local",[["2026-01-02","300.00"],["2026-01-05","305.00"]]]]]

Campos de cada série: produto, praça, unidade, nível comercial, frequência,
fonte, observações [data, preço]. Produtos: boi, bezerro, boi_magro, leite, milho, soja, soja_parana, cafe, cafe_robusta, algodao, arroz, trigo, feijao_preto, feijao_cores, mandioca, sorgo, cana, acucar, acucar_refinado, etanol_hidratado, etanol_anidro, suino, suino_integrado, frango_congelado, frango_resfriado, laranja_industria, laranja_in_natura, farelo_soja, diesel, outro.
Entre as unidades aceitas estão BRL/@, BRL/15kg, BRL/sc60kg, BRL/sc50kg, BRL/kg, BRL/un, BRL/dz, BRL/t, BRL/ton, BRL/L, BRL/cabeca, BRL/cx40.8kg, cBRL/lb, BRL/tATR, BRL/kgATR, USD/sc60kg, USD/t e USD/lb.
Níveis: producer, physical_indicator, wholesale, retail, local, future_settlement.
Frequências: daily, weekly, monthly, annual, irregular.
Fontes: conab_siagro, cepea, ibge, b3, anp, local. Metadados importados são
declarados, não autenticados. Para futuros, informe vencimento específico
na praça (por exemplo BGI jan 2027) e não misture vencimentos.
Cada série tem identidade composta; não combina séries incompatíveis.
As estatísticas usam os pontos observados, sem completar lacunas, deflacionar,
converter moedas ou atribuir probabilidades. Gráfico usa espaçamento temporal
e pontos, sem inventar observações. A variação é entre os dois últimos pontos,
mesmo se separados por semanas/meses. O recorte de 30/90/365/1826 dias termina
na última observação, não hoje. Sinal de defasagem usa limites heurísticos
de 4 dias para diária, 14 para semanal, 65 para mensal e 550 para anual;
confira datas e calendário da fonte. Não significa verificação de publicação.

## Ciclos e evidências, revisão editorial em 08/12/2026

- Boi gordo: [perspectiva Conab 2026/27](https://www.gov.br/conab/pt-br/assuntos/noticias/producao-brasileira-de-carnes-deve-ultrapassar-34-milhoes-de-toneladas-em-2026-e-2027/), reversão de ciclo;
  produção estimada em 11,84 milhões t em 2026, projeção de 11,41 milhões t
  em 2027. Não é uma previsão garantida de preço ou constatação final de abate.
  Monitorar abates de fêmeas, retenção, bezerro, confinamento, demanda e exportações.
- Grãos: [2º levantamento 13/11/2026](https://www.gov.br/conab/pt-br/assuntos/noticias/nova-estimativa-da-conab-para-safra-de-graos-2026-27-e-de-366-1-milhoes-de-toneladas). Soja 181,6 milhões t,
  milho 148 milhões t, arroz 10,6 milhões t, feijão 2,9 milhões t e trigo
  5,3 milhões t, estimativas sujeitas a revisão. A [publicação semanal de
  progresso](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/safras/progresso-de-safra/progresso-de-safra)
  listava atualização de 07/12, mas não foi possível recuperar seus
  percentuais completos nesta revisão. Não atribuir percentuais de novembro
  a dezembro.
- Café: [3º levantamento 24/09/2026](https://www.gov.br/conab/pt-br/assuntos/noticias/producao-de-cafe-e-estimada-em-67-6-milhoes-de-sacas-influenciada-por-bienalidade-positiva-em-2026/) estimou 67,6 milhões de
  sacas, bienalidade positiva e 99% colhido. Não inferir preço de 2027 por
  bienalidade isolada; acompanhar florada, clima e oferta internacional.
- Cana: [2º levantamento 20/08/2026](https://www.gov.br/conab/pt-br/assuntos/noticias/nova-estimativa-de-cana-de-acucar-traz-producao-de-705-2-milhoes-de-toneladas-na-safra-2026-27) estimou 705,2 milhões t,
  +4,7% frente à safra anterior. Açúcar/etanol dependem do mix e não
  são preço recebido pela cana.
- Leite, reposição, suínos, aves e demais produtos: conceitos sazonais e
  fatores condicionais, sem classificação atual quando falta evidência.
  [Sumários MAPA](https://www.gov.br/agricultura/pt-br/assuntos/politica-agricola/comercializacao-e-abastecimento/comercializacao)
  e IBGE devem complementar. Cotações de milho e farelo não equivalem ao
  custo total de alimentação.

Próxima etapa: avaliar fonte com licença adequada para atualização pública
automatizada, validar coleta real, expandir séries históricas e monitorar
publicações de abates por categoria, rebanho, captação de leite, progresso
regional, estoques e exportações. Sem classificação automática do ciclo até
haver metodologia documentada e evidência suficiente. Sem recomendação de
investimento ou uso de preços não confirmados em calculadoras.


## Histórico ampliado e mercado futuro (em desenvolvimento)

Conab é a referência física prioritária (consulta desde 2014, janela de quatro semanas por consulta, reprodução atribuída e não comercial). Não há API de coleta em massa verificada; não contornamos o limite da consulta. DERAL complementa a análise paranaense: treze abas verificadas de soja, milho, feijão preto/de cor, arroz irrigado/sequeiro, trigo, boi gordo, boi magro, leite, cana, mandioca e suíno raça do arquivo oficial de médias mensais 1995–2025. A cobertura efetiva varia por série; não confundir preço de suíno integrado com suíno raça. Baixe a planilha em https://www.agricultura.pr.gov.br/deral/precos e converta localmente:

    python -m pip install xlrd==2.0.2
    agrofinbr market-import-deral arquivo.xls > precos.json

A conversão recusa mudança de rótulo/unidade e preserva datas e lacunas. Não presume que todo produto tem 31 anos. Não redistribuímos o arquivo original. A data de uma média mensal DERAL é o fim do mês. Preço zero/ausente não é observado. Dados de terceiros não integram licença MIT.

Importação incremental local via CSV normalizado sem aspas, UTF-8, separador ponto e vírgula, cabeçalho exato product;market;unit;kind;frequency;source;date;price. Decimal com ponto ou vírgula. Rejeita conflitos na mesma data/série; os arquivos não saem do navegador. Pode converter com market-import-csv. Até 400 séries e 60 mil observações no conjunto do navegador; 30 mil por arquivo. Divida por atividade se necessário.

### Selecionar o nível comercial e baixar os preços

Em Mercado, combine o produto e a origem ou tipo de mercado com o **nível comercial**. Por exemplo, frango resfriado, CEPEA e atacado retorna as praças e unidades disponíveis para essa combinação. A lista de séries usa o nível declarado no campo `kind`. O catálogo de todos os produtos conserva sua busca própria. Quando a combinação está vazia, a página informa a ausência de cotação e desabilita o download.

**Baixar série nominal (CSV)** salva todas as observações carregadas da série selecionada em ordem de data, inclusive as anteriores ao intervalo do gráfico e as que ficam de fora da correção pelo IPCA. O arquivo usa UTF-8 com BOM, separador ponto e vírgula e o cabeçalho do importador acima. Cada linha identifica produto, praça ou contrato, unidade, nível comercial, frequência e fonte. A precisão do preço original é preservada até as seis casas aceitas pelo modelo. No site, confira a mensagem de cobertura do histórico CEPEA. Em um arquivo offline, a cobertura depende dos dados incorporados e importados. Os limites do importador e as condições de uso de cada fonte se aplicam.

### B3

Ajustes diários por ticker e vencimento: BGI (BRL/@), CCM (BRL/sc60kg), SJC (USD/sc60kg), SOY (USD/t), ICF (USD/sc60kg), CNL (BRL/sc60kg), ETH (BRL/m3). Use o código exato, por exemplo BGIF27, nunca um futuro contínuo sem metodologia. A curva mostra somente ajustes da mesma data; famílias, moedas e unidades distintas são identificadas separadamente. Não é previsão, preço à vista ou preço executável. B3 informa que o hub público veda coleta automatizada. Consulte https://www.b3.com.br/pt_br/market-data-e-indices/servicos-de-dados/market-data/historico/boletins-diarios/pesquisa-por-pregao/ e https://www.b3.com.br/pt_br/market-data-e-indices/servicos-de-dados/up2data/dados-disponiveis/ para acesso autorizado. Não há robô de coleta ou feed ao vivo; importação exige que o usuário possa usar os dados.

### Histórico, inflação e sazonalidade

Filtros de 10 e 20 anos apenas recortam observações reais; tabelas paginadas em 100 pontos. Linhas ligam observações próximas segundo frequência, sem completar lacunas. Para corrigir poder de compra, obtenha índices mensais da tabela SIDRA 1737, variável 2266:

    agrofinbr market-ipca > ipca.json

Importe JSON em Mercado. Preço real = preço nominal × índice do mês de referência / índice do mês da observação. Mês de referência: último índice importado. Somente BRL, após julho de 1994; meses sem índice omitidos. Valor em destaque continua nominal. Não extrapola IPCA. Sazonalidade: média de cada mês dividida pela média simples dos 12 meses daquele ano ×100, depois média entre anos igualmente ponderados. Exclui anos sem 12 meses observados; meses podem ter amostras incompletas. Não é previsão nem comprova ciclo. Fonte: https://sidra.ibge.gov.br/tabela/1737. A aquisição real do IPCA e a conversão DERAL devem ser verificadas na CI.

A página Atividades oferece atalhos para cada série por fragmento de URL validado. O diretório não duplica modelos nem aplica preços automaticamente. A inspeção do DERAL confirmou seis séries com 2.201 observações reais entre 1995 e 2025; o teste não redistribui os preços.

O comando explícito market-deral baixa o XLS oficial uma vez, converte em memória/arquivo temporário e emite JSON local; não publica o conteúdo nem mantém coleta em segundo plano. Gráficos da sazonalidade e das curvas futuras são complementados pelas tabelas. Eixo da curva futura é categórico, separado por família e moeda.

As seis primeiras séries passaram em teste com 2.201 observações e o IPCA oficial retornou 388 meses (1994-07 a 2026-10). A ampliação de sete abas depende da confirmação dos testes de aquisição; nenhuma série de café ou algodão foi mapeada quando espécie/forma de produto era ambígua. As tabelas históricas não são cotações atuais.


## Revisão adicional dos boletins e visualizador local

A Conab permite reprodução de preços com atribuição e proíbe comercializar
as informações. A rotina de revisão scripts/conab_bulletins.py consulta uma
lista limitada de resumos semanais oficiais de 2026, identifica a tabela
de preço recebido, confere datas, colunas e unidades e exige referências
conhecidas. Não automatiza o portal de consulta de quatro semanas, não
consulta B3 e não publica automaticamente os candidatos. A execução de revisão de 08/12/2026 aprovou 30 de 40 boletins; 550 observações em 19 séries. A publicação do recorte aprovado é uma alteração explícita revisada no repositório, nunca uma coleta que atualiza o site automaticamente. Fonte: https://consultaprecosdemercado.conab.gov.br/.

A atualização editorial de 01/12/2026 usa [boletim oficial Conab](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/safras/progresso-de-safra/acompanhamento-das-lavouras-23-11-a-29-11-26/desempenho-de-mercado)
como contexto separado dos ciclos estruturais e dos preços observados.
Relatos de mercado não são convertidos em cotações quando a unidade,
praça ou metodologia não está clara.

Para gerar uma única página local contendo todas as séries DERAL verificadas
e o IPCA oficial, obtenha o repositório, abra o terminal na raiz e execute:

    python -m pip install -e .
    python -m pip install xlrd==2.0.2
    python scripts/build_market_offline.py --confirm-local-use

Abra mercado-local.html no navegador. A página incorpora os dados
validados, habilita sazonalidade e correção pelo IPCA, não depende de servidor
nem precisa importar arquivos separados. A geração requer internet; a
visualização posterior não. O comando recusa sobrescrever arquivos e
não envia dados da propriedade. Não versione nem redistribua o HTML gerado
sem verificar termos; código aberto não altera direitos de dados de terceiros.
A base pública continua separada. B3 exige acesso autorizado.

A página pública de mercado apresenta o recorte aprovado sem importação manual, com link do último boletim de cada série incorporada. Importações locais não recebem a indicação de fonte conferida automaticamente. O histórico completo desde 2014, preços de hoje e alimentação autorizada B3 permanecem pendentes. Os dados Conab não fazem parte da licença MIT do código.

## Expansão 0.17 — dados complementares e ciclo bovino

Em 08/12/2026, a aquisição de todos os registros disponíveis dos 16 CSVs selecionados de [Painel Commodities](https://painelcommodities.com.br/dados/) validou esquema, datas, unidades declaradas e duplicatas. Fonte primária Conab; fonte intermediária Painel Commodities, que permite reutilização com atribuição. O recorte publicado contém 9702 observações em 203 séries estaduais, de 15 arquivos, mais 550 preços dos boletins oficiais. Ovos permanecem fora (803 registros; unidade precisa ser verificada), bem como 106 pontos de milho MT e arroz RS por divergências materiais com os boletins. Não se afirma que a base da Conab foi obtida integralmente. Os períodos da fonte intermediária começam na segunda-feira; as datas dos boletins são fim de semana. Não agregamos nem fazemos equivalência automática. As condições da Conab (atribuição, não comercialização) permanecem. A tabela de fontes da página lista os arquivos, contagens e SHA-256. [Teste de aquisição](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48183904273).

IBGE: tabela 1092, 118 trimestres de 1997-Q1 a 2026-Q2, quantidade de bovinos abatidos sob inspeção, vacas e novilhas, total do trimestre e de inspeções, Brasil. Participação móvel = soma de fêmeas/soma de abates de quatro trimestres consecutivos; comparação anual usa janelas de quatro trimestres separadas por um ano. Se faltar trimestre, o cálculo móvel fica ausente. Indicadores não são um classificador do ciclo. Em 2026-Q2 a participação trimestral recuou 1,58 p.p. ante 2025-Q2, mas a participação móvel subiu 1,46 p.p.: sinais mistos. Fonte [SIDRA](https://sidra.ibge.gov.br/tabela/1092), consulta https://apisidra.ibge.gov.br/values/t/1092/n1/all/v/284/p/all/c12716/115236/c18/992,56,111735/c12529/118225, SHA-256 faa852a27415a44873251880cb875cbbfbf15ab1f46824eeb10d96b6a8b8015e.

Relações de troca: preço por unidade física de A dividido pelo preço por unidade de B na mesma data, região, frequência, origem e nível comercial. Resultado em unidades B por unidade A, sem imputação, mistura de fontes, câmbio ou cálculo de margem. A API Python e o navegador aplicam os mesmos critérios. O filtro recorta o histórico da relação até a última data comum.

### Referências nas calculadoras

Transfira a observação nominal selecionada em fragmento local da URL. A origem é declarada, não autenticada. A confirmação explícita altera apenas o campo compatível de preço: safra (conversão da unidade de massa), pecuária (boi, aquisição por cabeça ou leite detalhado), hedge (somente ajuste BGI/CCM do contrato compatível, arredondado a centavos). Nenhum custo, produtividade, quantidade, prêmio, base ou preço futuro de saída é preenchido. Um ajuste histórico não é cotação executável. O orçamento permanece local.

## Revisão ampliada DERAL, IPCA e progresso de safra

O teste com a planilha histórica oficial de preços recebidos do DERAL, em 08/12/2026 ([execução 48187177142](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48187177142)), conferiu 38 abas totais, das quais 37 apresentavam o leiaute mensal. Todas as 37 foram mapeadas, em 38 séries independentes, contendo 12.345 observações positivas numéricas do arquivo, entre 1995 e 2025. A batata lisa tem duas unidades: 50 kg até junho/2023 e 25 kg desde julho/2023; não se convertem preços nem se unem séries. Café beneficiado sem espécie declarada permanece distinto de arábica e conilon; café em coco mantém a unidade kg/renda, sem conversão. Ovos do DERAL são separados por tamanho, em 30 dúzias, sem confundir com a unidade em revisão da fonte intermediária. Algumas séries são descontinuadas ou têm lacunas. O arquivo é de uso local, não faz parte da base pública ou da distribuição do pacote. A fonte continua [DERAL/SEAB-PR](https://www.agricultura.pr.gov.br/deral/precos).

O índice oficial do IPCA (IBGE/SIDRA 1737, variável 2266, Brasil, número-índice) foi obtido no mesmo teste: 388 meses consecutivos de 1994-07 a 2026-10. O painel incorporava esse recorte em 08/12, sem exigir importação, e permite atualização explícita por arquivo local. A cotação em destaque permanece nominal. A análise real omite observações sem índice mensal (por exemplo, novembro/2026 neste recorte). A opção Restaurar dados e IPCA iniciais repõe o índice original. Não representa um índice de inflação dos custos do agro.

O progresso nacional observado de soja, milho 1ª safra, arroz, feijão 1ª safra e trigo vem da primeira página do [Monitoramento Semanal das Condições das Lavouras de 07/12/2026](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/safras/progresso-de-safra/acompanhamento-das-lavouras-30-11-a-06-12-26/monitoramento-das-condicoes-das-lavouras). Soja 92,0%, milho 1ª safra 72,8%, arroz 84,1%, feijão 1ª safra 63,4% de semeadura; trigo 98,4% de colheita. Não inferir progresso estadual ou por variedade desses percentuais nacionais.

## Ampliação com os históricos oficiais do CEPEA (08/12/2026)

Os dois XLS oficiais do [CEPEA/ESALQ — café](https://cepea.org.br/br/indicador/cafe.aspx) foram baixados diretamente e conferidos no [GitHub Actions](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48202674180). A licença declarada é [CC BY-NC 4.0](https://cepea.esalq.usp.br/br/licenca-de-uso-de-dados.aspx). Apenas reprodução não comercial com atribuição; não se aplica MIT aos preços. O leitor xlrd encontrou inconsistência na estrutura OLE; a recuperação em modo somente leitura foi validada por cabeçalho, sequência de datas, tipo e precisão dos valores, contagem integral, ausência de duplicatas e comparação de valores de 04/09/2026 com a página original. Os valores não foram estimados. Arábica: 7537 datas (1996-09-02 a 2026-12-08). Robusta: 6203 datas (2001-11-08 a 2026-12-08), 106 registros zerados excluídos. Cada data fornece BRL e USD por saca de 60 kg, sem conversão. Total: 27.480 valores em quatro séries. Com as bases anteriores, 226 séries e 37.732 observações. O navegador agora permite 60 mil pontos agregados, mantendo 30 mil por arquivo. Todos os pontos do recorte são desenhados em caminhos SVG compactos, sem amostragem. O padrão para café escolhe o histórico CEPEA em BRL, mas a série MG Conab permanece selecionável. Sazonalidade continua exigindo 12 meses observados. FAOSTAT foi inspecionada, mas não integrada nesta rodada: unidades e comparabilidade devem ser revisadas (especialmente café); não usar flags de estimação/imputação. Pink Sheet é internacional, não preço do produtor brasileiro e não foi misturada à base. Ainda faltam as demais séries completas de CEPEA, a exportação integral Conab, permissões DERAL/B3 e verificação de outras fontes. Não há preços fictícios.

## Revisão de cobertura e interface (08/12/2026)

Os sete XLS completos de feijão e mandioca foram recuperados no [teste de fontes](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48206893267). Foram adicionadas 55.317 observações positivas, mantendo separadas as 116 séries novas por praça, tipo, classe e condição de pagamento. Células vazias/zero não foram convertidas em preço; prazos de pagamento (dias) não foram tratados como preços. Unidades confirmadas nos indicadores [feijão](https://cepea.org.br/br/indicador/feijao.aspx) (R$/saca de 60 kg) e [mandioca](https://cepea.org.br/br/indicador/mandioca.aspx) (raiz e fécula R$/t; farinha R$/saca de 50 kg). Fonte CEPEA/ESALQ, uso não comercial CC BY-NC 4.0. Total público estático: 309.212 observações em 417 séries, 31 arquivos adicionais e os históricos anteriores. Não confundir a contagem de observações com datas ou preços nacionais únicos.

O catálogo mantém produtos sem série para importação local, porém oculta gráficos de sazonalidade sem 12 meses observados em um ano, relações de troca sem datas compatíveis, curva B3 sem ajustes, indicadores indefinidos e blocos de avaliação sem evidência específica. Valores iguais a zero em indicadores calculados não são tratados como ausência. O painel regional não exibe linhas totalmente vazias; a seção de atividades continua acessível quando oferece simuladores reais. Para dados não encontrados, links oficiais de Conab, DERAL, CEPEA e ANP são indicados, sem presumir que a cotação existe ou que há autorização de redistribuição. Acesso comercial, exportação completa Conab e direitos de redistribuição DERAL/B3 continuam pendentes.


## Integridade das importações e referências — desenvolvimento 0.18

A validação de metadados exige que a origem `b3` e o nível comercial
`future_settlement` ocorram juntos, tanto no Python quanto no navegador.
Ticker, produto, moeda, unidade, frequência diária e limites de data
continuam obrigatórios. O limite pelo mês de vencimento é uma triagem
estrutural; não confirma a data exata do último pregão, a existência do
contrato, a licença dos dados ou a autenticidade de um ajuste.
Consulte o [calendário oficial da B3](https://www.b3.com.br/pt_br/solucoes/plataformas/puma-trading-system/para-participantes-e-traders/calendario-de-negociacao/vencimentos/calendario-de-vencimentos-de-contratos-agropecuarios/).
Nenhum ajuste fictício foi incorporado à base.

As importações locais de preços e IPCA são mutuamente exclusivas durante
a leitura assíncrona. Restaurar fica bloqueado até concluir a operação;
se o arquivo IPCA for rejeitado, o índice válido anterior e sua origem
continuam visíveis. O carregamento público sob demanda conserva o controle
de geração existente. A correção real conserva a data de avaliação da
série nominal. As calculadoras Safra, Pecuária e Hedge revalidam o
fragmento da URL ao mudar a navegação e antes de aplicar o preço. A
navegação invalida imediatamente a confirmação anterior e só reapresenta
a nova referência em uma tarefa posterior do navegador, inclusive se
popstate for síncrono. Uma referência diferente ou incompatível exige
nova confirmação; nenhum
outro campo é preenchido por esse mecanismo.

### Referências de arroz na Safra

As duas séries CEPEA/IRGA-RS de arroz em casca distinguem no nome da praça a proporção de grãos inteiros. Esse percentual identifica a série e acompanha a referência até a Safra. A conversão usa as massas da unidade de origem e da unidade escolhida na calculadora. Por exemplo, R$ 81,02 por 50 kg correspondem a R$ 97,224 por saca de 60 kg ou R$ 1,6204 por kg. A prévia apresenta o valor exato que será preenchido e sua unidade antes da confirmação. O link “Voltar ao mercado” reabre o produto da referência válida. [Indicador de 58%](https://cepea.org.br/br/indicador/series/arroz.aspx?id=91) e [média de 59% a 62%](https://cepea.org.br/br/indicador/series/arroz.aspx?id=126).

Na consulta de Mercado, as séries em dólar e as séries identificadas como a prazo continuam disponíveis para análise. O atalho de preço físico para a calculadora exige unidade em reais compatível e exclui as condições expressas “a prazo” e “prazo N dias”. A calculadora aplica a mesma verificação quando uma referência é aberta por link direto.

Referências técnicas: [OWASP — Input Validation](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html),
[MDN — Blob.text](https://developer.mozilla.org/en-US/docs/Web/API/Blob/text)
e [MDN — hashchange](https://developer.mozilla.org/en-US/docs/Web/API/Window/hashchange_event).
Os dados e os limites existentes permanecem inalterados. Casos sintéticos
são usados exclusivamente nos testes. Próximas etapas: exportação nominal
completa por série, calendário exato de vencimentos somente com fonte
verificada, novas fontes licenciadas e cobertura de produtos sem preços.


### Integridade do acervo normalizado

Cada entrada do índice de 31 arquivos JSON possui `data_sha256` (SHA-256 dos bytes normalizados distribuídos pelo site). O campo anterior `sha256` continua identificando o arquivo bruto da fonte. A página verifica o conteúdo integral com Web Crypto antes de interpretar os registros; a validação estrutural de identidade, contagem, datas e último preço permanece. A leitura em fluxo limita os bytes efetivamente recebidos a 2 MiB por arquivo, inclusive se o servidor omitir o tamanho. Cada requisição tem limite de 30 segundos; um erro em qualquer partição do produto impede incorporar o conjunto incompleto. A atualização do índice e do hash da política CSP deve acompanhar revisões de dados autorizadas. Os 31 arquivos originais distribuídos permanecem byte a byte inalterados.

O hash prova correspondência com o acervo versionado, não autenticidade da fonte original, atualização de preços ou proteção contra comprometimento simultâneo da página e dos arquivos. HTTPS ou contexto local seguro e Web Crypto são necessários para o carregamento automático; a importação manual continua declarada pelo usuário. Referência: [MDN — SubtleCrypto.digest](https://developer.mozilla.org/en-US/docs/Web/API/SubtleCrypto/digest).


## Diesel ANP: importação agregada local

A validação combinada [48314537768](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48314537768) confirmou 12 fontes oficiais de preços médios de revenda, 132 séries, 77.467 observações em 66 partições de Brasil/regiões/estados, separadas por frequência semanal/mensal. Município e redistribuição dos dados continuam pendentes. Para uso local após conferir condições da fonte, em checkout do projeto e ambiente Python:

```bash
python -m pip install -e .
python -m pip install openpyxl==3.1.5
python scripts/convert_anp_diesel.py --output-dir anp-local --confirm-local-use
node scripts/check_anp_market_partitions.cjs anp-local
```

Escolha apenas o JSON da geografia/frequência desejada no importador da página Mercado (Mercado físico ou Todos, produto Diesel). Não importe source-audit.json: é o manifesto de proveniência. Não carregue todos os 77.467 pontos juntos, pois o importador tem limites por arquivo e conjunto local; o conversor preserva cada série independente. Preços em R$/L, diesel histórico genérico e S10 separados. Nenhum preço é automaticamente usado em orçamento. Arquivos locais não devem ser enviados ao repositório ou redistribuídos sem revisão específica.


### Revisão de legendas dos gráficos

Os gráficos de histórico nominal/real, relação de troca, sazonalidade, participação móvel de fêmeas e ajuste por contrato usam amostras visuais coerentes com traço/ponto. Descrições referenciam as notas e legendas existentes, com tabelas de observações. Não houve alteração de código de cálculo, pontos, unidades, períodos, fontes ou dados do Mercado nesta revisão. Verificar novamente a geração offline e os testes de todas as séries e recortes antes de integrar.
