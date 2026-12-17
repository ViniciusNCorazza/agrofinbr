# Auditoria de produção, caixa e risco · 2026-12-12

Base `3176e02` do [PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24).
Revisão de engenharia na branch integrada, sem homologação externa. As comparações
abaixo usam o mesmo Chromium e as mesmas entradas nas duas revisões.

## O problema que mudava a decisão

Com as quatro faixas constantes, 100 × (0,29 − 0,19) − 10 resulta em zero.
O resíduo binário de −1,7763568394002505 × 10⁻¹⁵ produzia **100% de perdas**,
inclusive na tela que arredondava o resultado médio para −R$ 0,00. O exemplo
10 × (1,10 − 1) − 1 gerava o erro oposto. Na correção, ambos empatam em
zero no Python e no navegador. Os testes preservam os sinais de ±0,0000001.
Em carteiras fixas, 0,10 + 0,20 menos custo comum de 0,30 também empata.
[Hipóteses e limites numéricos](risk.md).

## Antes e depois

| Verificação | Antes | Agora |
|---|---:|---:|
| Campos expostos em Risco ao abrir | 28 | 5 para preço, comparação detalhada opcional |
| Campos expostos no Painel | 7 | 4 |
| Consulta inicial sem arquivo | 4 exemplos de MG em 2024 | 38 categorias, Brasil e 27 UFs, filtros e CSV |
| Atividades no plano guiado | 4 | 6 com arábica e canephora |
| Venda enviada à conciliação | Primeira com receita única | Escolha entre as de recebimento único |
| Menor texto no gráfico de preço de café em 320 px | 4,5 px | 13 px |
| Menor texto no gráfico de proteção em 320 px | 4,1 px | 12 px |
| Painel em HTML, bytes sem compressão | 50.913 | 467.397 |
| Plano em HTML, bytes sem compressão | 161.006 | 220.234 |

Campo exposto é um input ou select no conteúdo principal com caixa de layout e
fora de seções recolhidas, antes de preencher. Em 320, 390, 768 e 1366 px,
medimos o texto por tamanho de fonte × escala da transformação para a tela.
Nas amostras de preço, sazonalidade do arábica, proteção e histórico regional,
os retângulos de texto não se sobrepuseram e ficaram dentro da largura do SVG.
O custo para operar sem internet é um HTML maior. A página inicial não recebeu
a base. A simulação Python com 10.000 resultados fixos, semente 42, caiu de
16,0801 ms para 0,0094 ms, mediana local de sete execuções após aquecimento.
Em preço triangular (0,20 / 0,29 / 0,40), a frequência negativa ficou em
45,1% nas duas versões. Não extrapolar esses tempos para outros equipamentos.

## Percursos reproduzidos

As entradas de usuário são fictícias. Os agregados do IBGE são observações públicas.
Cada linha passou a 320, 390, 768 e 1366 px no Chromium com arquivos locais servidos
por interceptação de loopback. Nenhum participante humano ou telefone físico.

| Perfil | Conferência |
|---|---|
| Soja e milho | Margem de R$ 102 mil e R$ 53.280 após as duas quedas. |
| Café | Arábica, MG, 2025, filtro de cinco anos, CSV e passagem pela chave pública. 23,73 sc/ha, 10 ha, R$ 1.800/sc e R$ 300 mil de custo dão R$ 127.140. Reabertura preserva a referência. Alterar para 22 sc/ha retira a atribuição e reduz a margem a R$ 96 mil. |
| Corte | R$ 263,89/@ para cobrir custos. Recusa de animais fracionários. |
| Leite | Duas entregas e três pagamentos, R$ 8 mil a receber. Excesso recusado. |
| Diversificada | Plano, saldo, relatório detalhado, cenário de atraso e conciliação, sem arquivo intermediário. |
| Crédito | Retirar o crédito sem garantia eleva de R$ 44 mil para R$ 194 mil a falta para a reserva. |
| Hedge | Venda de BGI, aviso de 650 unidades em excesso e recálculo de CCM. |
| Consultoria | Edição de preço, abertura de variante e recusa de cópia inválida preservando resultados. |
| Banco ou cooperativa | Reabertura, reserva, relatório e impressão em PDF na largura de 1366 px. |

Para testar Risco, informe 100 unidades, R$ 10 de custo e preços de
R$ 0,05 / 0,10 / 0,15. A fica no equilíbrio. Em B ocorreram 5.017 perdas
em 10 mil simulações, semente 42. A frequência coincide com o CSV. Inverter
os limites invalida o resultado e o download. A hipótese é didática.
[Comandos, cobertura de integração e limites](../TESTS.md).

## Inventário de fontes e decisões

- [IBGE PAM e PPM](regional.md) · históricos de produção física sem preenchimento.
  No [IPCA](market.md), os 389 meses de julho de 1994 a novembro de 2026 coincidiram
  em data e número-índice com a variável 2266 da tabela 1737. Na tabela 1092,
  as 354 células de abate bovino, vacas e novilhas coincidiram nos 118 trimestres
  de 1997-T1 a 2026-T2. Efetivo e abate têm universos distintos.
- [Conab](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/custos-de-producao)
  · repetida a aquisição dos 13 arquivos mapeados e a normalização local,
  incluindo o leitor do navegador. Das 1.747 abas, 1.095 foram aceitas no
  formato principal, 639 ficaram em revisão e 13 são índices. O validador
  independente reconciliou 15 referências de trigo em R$/t, fora da soma
  principal. [Londrina](conab-costs-audit.md#londrina-2004) continua sem
  memória externa para homologar a divergência. Não confundir as camadas
  da Conab com COE, COT e CT do orçamento.
- [ANP](https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/serie-historica-de-precos-de-combustiveis)
  · 12 planilhas locais, 77.532 observações retidas, 132 séries,
  66 partições e 33 geografias. São 65 observações líquidas a mais que
  as 77.467 registradas anteriormente. Não inferir 65 datas novas.
  O [DERAL](https://www.agricultura.pr.gov.br/deral/precos) retornou 37 abas
  mapeadas, 38 séries e 12.345 observações. Verificado o visualizador local
  com IPCA. Nenhum desses dois conjuntos foi redistribuído.
- Mercado · 309.212 preços em 417 séries, 34 de 63 categorias. Sem aumento
  do acervo de preços. Verificados os 31 arquivos normalizados CEPEA, chaves,
  contagens, datas e preços exportados. [CEPEA](https://cepea.org.br/br/indicador/series/cafe.aspx?id=23)
  e [Painel Commodities](https://painelcommodities.com.br/dados/) devolveram
  403. Não foi possível atualizar os originais por esses acessos. A consulta
  [BCB](https://api.bcb.gov.br/dados/serie/bcdata.sgs.433/dados/ultimos/12?formato=json)
  retornou 503 e uma consulta datada retornou 502. O catálogo respondeu.
  A validação do IPCA usa o IBGE. Sem atestar atualização de SGS ou crédito.
- [B3 arábica](https://www.b3.com.br/pt_br/produtos-e-servicos/negociacao/commodities/ficha-do-produto-8AA8D0CC9DBDCB54019DC0DEE49B513B.htm)
  e [conilon](https://www.b3.com.br/pt_br/produtos-e-servicos/negociacao/commodities/ficha-do-produto-8AA8D0CC9DBDCB54019DC0DEE4C25165.htm)
  · ICF e CNL têm 100 sacas de 60 kg, com cotação em USD e BRL respectivamente.
  O plano trabalha apenas com vendas físicas em reais para café. Não há
  câmbio presumido ou liquidação automática desses futuros.
  [Embrapa Café](https://www.embrapa.br/cafe) e [MAPA](https://www.gov.br/agricultura/pt-br/assuntos/politica-agricola/cafe)
  foram consultados como contexto setorial, sem importar recomendações ou preços.

### Referências de experiência

A [Aegro](https://aegro.com.br/suporte/financeiro/controle-e-acompanhamento-de-contratos-de-venda/)
distingue movimentação de estoque e resultado dos contratos.
O [Agworld](https://www.agworld.com/us/) mostra plano e realizado e uso
sem conexão. O [FINPACK](https://finpack.umn.edu/) articula fluxo projetado
e testes de estresse. Isso orientou a escolha explícita da venda, a
preservação da referência ao salvar e o atalho de risco com premissas visíveis.
A [W3C](https://www.w3.org/WAI/tutorials/images/complex/) recomenda alternativas
textuais para gráficos complexos. O painel oferece resumo, tabela e exportação.
Consultamos também a documentação de [linhas do Vega-Lite](https://vega.github.io/vega-lite/docs/line.html).
As páginas públicas não permitem inferir satisfação ou superioridade comercial.

## O que a auditoria não demonstrou

A cobertura automática das 18 páginas e dos modelos não equivale a revisão humana
de cada estado de cada card. Faltam ensaios com leitores de tela, rede móvel real,
produtores e outros navegadores. Não se reconferiram todas as células de todas
as publicações originais, inclusive o catálogo Conab fora da matriz de 13 arquivos.
O risco aleatório continua sujeito à precisão binária e às hipóteses declaradas.
A próxima prioridade é medir recebíveis por lote, vencimento e pagamento parcial
sem duplicar a venda mensal já reconhecida. O relatório detalhado ainda usa
somente a previsão, sem garantia, realizado ou quedas do plano guiado.
