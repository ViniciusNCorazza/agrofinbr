# Auditoria de produção, contratos e caixa · 2026-12-13

Comparação com `d937cfe` no candidato à integração. Cenários de fazenda
fictícios e referências públicas identificadas. O [roteiro](usability.md)
permite reproduzir o fluxo do contrato. [Testes e ressalvas](../TESTS.md).

## O que mudou para quem usa

| Decisão | Antes | Nesta revisão |
|---|---|---|
| Consultar produção no Painel | 38 categorias e 1.064 combinações com território | 95 e 2.660, em quatro grupos |
| Identificar o que foi medido | 50.967 células positivas e 151 zeros | 82.529 positivas e 151 zeros. Os 111.080 marcadores ficam separados |
| Comparar o próprio rendimento | Exemplo de MG em 2024 ou relatório local separado | Dois valores próprios e seleção de ano no histórico, sem gerar nem importar arquivo |
| Simular a média no plano | Último rendimento do recorte | Ano escolhido, explícito no botão, para soja, milho e os dois cafés |
| Salvar venda antes de entregar | Bloqueio que exigia fatura | Volume reservado sem faturamento. Na virada, a obrigação passa sem presumir estoque ou dinheiro |
| Registrar uma entrega vinculada | Abrir fatura e selecionar vínculo | Uma ação no contrato traz vínculo e preço. O total vendido pode reaproveitar os volumes após confirmação |

A soma do total vendido considera os volumes integrais dos contratos e as
entregas avulsas. No exemplo com 1.200 sc contratadas, 1.100 já entregues
com vínculo e 200 avulsas, o total é 1.400 sc. Parcelas ou saldos de
vendas antigas não acrescentam quantidade. O usuário pode recusar a troca
e informar outras vendas. O plano rejeita totais insuficientes.

Em um segundo caso, 10 ha × 50 sc/ha = 500 sc disponíveis. O contrato de
200 sc a R$ 120 deixa 300 livres e nenhuma cobrança. O caixa original prevê
500 × R$ 120. O cenário com faturas exclui a entrada estimada para soja.
O exercício seguinte recebe a obrigação de 200 sc. Entregar 60 em julho
com vencimento em agosto deixa 140 por entregar e R$ 7.200 a vencer.
Sem baixa, o recebido continua zero. O caixa projetado de R$ 12.200 inclui
abertura declarada de R$ 5.000. O CSV identifica contrato 17, entrega 1.
O arquivo de caixa gerado no navegador reproduziu o saldo no Python.

## Dados e cálculos

- [IBGE, PAM e PPM](regional.md) · 193.760 células em 22 consultas. As
  38 categorias anteriores coincidiram integralmente. As outras 57
  acrescentaram 31.562 valores numéricos. Há 14 séries iniciadas em
  2025 e oito encerradas. Para canola, Brasil, 289.593 t em 175.407 ha
  equivalem a 1.650,98 kg/ha em 2025. Em 2024 há reticências. Sem curva
  de tendência ou variação anual fabricada.
- Soja de MG em 2024 · 7.740.542 t × 1.000 ÷ 2.273.439 ha. No exemplo de
  54.000 kg em 15 ha, os 3.600 kg/ha superam a média em 195,23 kg/ha
  (5,73%). A divisão usa a razão integral antes da exibição. Não mede
  eficiência produtiva nem indica que o preço ou o lucro serão maiores.
- [Auditor de pares de anos](../scripts/check_regional_history.py) ·
  129.438 células, das quais 82.459 são marcadores. Área, toneladas e
  valor em mil reais desde 2000 nas temporárias e 2012 nas permanentes,
  até 2025. As 27 UFs geraram 41.013 relatórios, inclusive recortes sem
  dados. Frações exatas conferiram as duas colunas e a variação de seis
  indicadores contra o Decimal. O leitor JavaScript também recalculou os
  indicadores. Em 103 combinações UF/ano com café total e ambas as espécies,
  área e produção fecharam. No valor nominal, total menos espécies foi
  −R$ 1 mil em 12, zero em 77 e +R$ 1 mil em 14. A escala publicada
  permite diferenças de arredondamento. Nenhum dado foi ajustado.
- [IBGE 1737](https://apisidra.ibge.gov.br/values/t/1737/n1/all/v/2266/p/199407-202611)
  e [1092](https://apisidra.ibge.gov.br/values/t/1092/n1/all/v/284/p/all/c12716/115236/c18/992,56,111735/c12529/118225)
  · nova comparação de mês e número-índice nos 389 meses do IPCA desde
  julho de 1994, e trimestre e categoria em 354 valores de abate bovino
  de 1997-T1 a 2026-T2. Nenhuma diferença com Mercado nesses recortes.
- Crédito direcionado rural PF · [SGS 20701](https://api.bcb.gov.br/dados/serie/bcdata.sgs.20701/dados?formato=json)
  e [20609](https://api.bcb.gov.br/dados/serie/bcdata.sgs.20609/dados?formato=json).
  Para cada intervalo completo, conferimos a soma dos 12 fluxos e apenas
  o saldo final contra o módulo de crédito. São 14 anos civis desde 2012
  e 15 períodos julho–junho desde 2011. Em R$ milhões, concessões e saldo
  foram 232.740 e 558.348 em 2025, e 222.518 e 562.807 em 2025/26.
  A janela agrícola não identifica contratos de um Plano Safra específico.

## Fontes e práticas comparadas

- As [fichas da B3](hedge.md) confirmam 330 arrobas no BGI e 450 sacas de
  60 kg no CCM. Não foram inseridas cotações, margens ou liquidez presumidas.
  Os testes de empréstimos por parcelas descontadas, VPL, TIR, recuperação,
  camadas de custo, futuros e opções exercitam [casos independentes](../tests/test_review_protocol_oracles.py)
  e [identidades algébricas](../tests/test_math_oracles.py). Esses controles
  internos não equivalem a homologação econômica ou regulatória.
- Novas consultas aos catálogos da [Conab](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/custos-de-producao),
  [ANP](https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/serie-historica-de-precos-de-combustiveis),
  [MAPA](https://www.gov.br/agricultura/pt-br/assuntos/politica-agricola)
  e [Infoteca da Embrapa](https://www.infoteca.cnptia.embrapa.br/).
  As páginas Agropensa e Soja retornaram 503. Os acessos ao indicador
  de soja e à consulta ao banco do [CEPEA/ESALQ](https://www.cepea.org.br/br/indicador/soja.aspx)
  retornaram 403. Mantidas as condições de uso e a [auditoria anterior
  dos arquivos](auditoria-2026-12-12.md). Sem nova extração de preços ou
  custos dessas instituições. As restrições estão no [inventário](../DATA_SOURCES.md).
- As páginas públicas de [Aegro](https://aegro.com.br/suporte/financeiro/controle-e-acompanhamento-de-contratos-de-venda/)
  e [Farmbrite](https://www.farmbrite.com/) mostram fluxos que distinguem
  contrato, saída física e venda. Aplicação local · registrar o compromisso
  antes da primeira entrega. A entrega ainda exige fatura interna.
  [Agworld](https://www.agworld.com/us/) e [FINPACK](https://finpack.umn.edu/)
  orientaram o confronto entre previsto, registrado e risco de caixa.
  [W3C](https://www.w3.org/WAI/tutorials/images/complex/) orientou a
  revisão dos resumos e alternativas tabulares. Não houve acesso a áreas
  contratadas nem comparação com clientes reais dessas plataformas.

## Desempenho e limites

O Painel passou de 467.397 para 1.104.415 bytes (gzip local de 178.630
para 263.259). O custo adicional de carregamento favorece uma próxima
revisão da representação das lacunas. Com um formatador numérico reutilizado,
dez trocas sucessivas das mesmas culturas com recálculo do layout passaram
de 35,2 para 19,8 ms a 390 px e de 34,8 para 20,0 ms a 1366 px. Medianas
de dez lotes após aquecimento no Chromium local. A medição exclui rede,
inicialização e pintura final. Não estima velocidade em celular físico.

As 18 páginas tiveram testes de navegação e estrutura. Os nove perfis foram
simulados em quatro larguras. Não houve inspeção humana individual de cada
estado de cada gráfico, leitor de tela, aparelho físico ou auditoria externa
de segurança. Há 29 produtos de Mercado sem preços. Permanecem pendentes
as unidades históricas de algumas frutas, a validação municipal ampla e a
[memória de Londrina em 2004](conab-costs-audit.md#londrina-2004) para
as linhas 42 e 47. Antes de automatizar ajustes, validar o cancelamento
parcial de contratos e a entrega sem fatura com pessoas que usam o fluxo.
