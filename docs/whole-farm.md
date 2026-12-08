# Consolidação de atividades e diagnóstico financeiro

Versão 0.11.0 em desenvolvimento. Modelos independentes para análise
gerencial, não contabilidade fiscal, laudo, score ou decisão de crédito.
Use a mesma propriedade, moeda, período e critérios de avaliação.

## Orçamento consolidado

Cada atividade contém receita de vendas externas, COE direto e acréscimos
diretos de COT e CT. Consulte [custos econômicos](economics.md). Custos
compartilhados são informados uma vez, nos mesmos três níveis.
Transferências internas (por exemplo grãos destinados ao rebanho) são
registradas separadamente pelo mesmo valor em receita gerencial do fornecedor
e COE gerencial do receptor, e eliminadas integralmente na consolidação.
Não inclua o valor da transferência em vendas externas ou custos diretos.
O modelo exige consumo no mesmo período; estoques finais, imobilização
de insumos e ajustes de ativos biológicos não são calculados. Não confunda
receita interna com caixa recebido.

Os custos comuns são distribuídos por pesos inteiros escolhidos pelo
usuário (por exemplo proporções de horas de máquina, terra ou mão de obra).
O método do maior resto distribui centavos residuais em ordem estável,
garantindo que a soma do rateio seja exata. Os mesmos pesos são usados
nas três camadas; não presumem causalidade e não devem substituir um
rateio específico quando os direcionadores são diferentes.

Exemplo fictício de grãos e leite:

| Indicador consolidado | R$ |
|---|---:|
| Receita externa | 540.000 |
| Transferência interna eliminada | 40.000 |
| COE | 325.000 |
| COT | 390.000 |
| CT | 430.000 |
| Lucro econômico | 110.000 |

## Balanço e indicadores

Ativos e passivos circulantes e não circulantes são informados separadamente
no início e no fim do exercício. Os passivos incluem as obrigações da
propriedade, não apenas empréstimos. Patrimônio = ativos menos passivos,
capital de giro = ativos circulantes menos passivos circulantes.
A liquidez corrente divide ativos circulantes por passivos circulantes.
Os índices de endividamento e patrimônio usam ativos ou patrimônio conforme
o denominador indicado. Zero ou patrimônio não positivo podem tornar o
indicador indefinido. Não se calcula ROE quando algum patrimônio é não positivo.

Para rentabilidade anual, informe receita bruta do exercício e resultado
rural por competência antes do imposto de renda, após juros, sem ganhos
não realizados, renda não rural ou retiradas do proprietário. Informe a
remuneração do trabalho/gestão não paga somente se ainda não deduzida.
Não substitua por saldo de caixa, margem COE ou lucro econômico que
já deduz oportunidade. ROA por renda = (resultado + juros − trabalho/gestão
não remunerados) / ativo médio; ROE por renda = (resultado − trabalho/gestão
não remunerados) / patrimônio médio. Margem operacional usa o numerador
do ROA; giro do ativo = receita / ativo médio. São indicadores descritivos,
não limiares de aprovação de crédito. Não há cálculo de valorização de ativos,
tributação, conciliação da evolução patrimonial ou auditoria das entradas.

Referências conceituais: [University of Minnesota Extension — Farm finance ratios](https://extension.umn.edu/agriculture/farm-operations-and-systems/agricultural-business-management/farm-finance/ratios-and-measurements);
[USDA ERS — Farm income and wealth statistics, general documentation](https://ers.usda.gov/data-products/farm-income-and-wealth-statistics/general-documentation).
O modelo próprio utiliza definições explícitas e não importa limiares
americanos, nem afirma equivalência com FINPACK.

## Arquivos locais e terminal

O comando `agrofinbr whole-farm propriedade.json` aceita o seguinte JSON:

```json
{"activities":[
 {"code":"graos","external_revenue":240000,"direct_costs":{"coe":120000,"cot_additions":20000,"ct_additions":10000},"allocation_weight":2},
 {"code":"leite","external_revenue":300000,"direct_costs":{"coe":180000,"cot_additions":30000,"ct_additions":20000},"allocation_weight":3}],
 "transfers":[{"supplier":"graos","recipient":"leite","value":40000}],
 "shared_costs":{"coe":25000,"cot_additions":15000,"ct_additions":10000}}
```

O comando `agrofinbr financial-diagnosis balanco.json` aceita:

```json
{"opening":{"current_assets":200000,"noncurrent_assets":800000,"current_liabilities":100000,"noncurrent_liabilities":400000},
 "closing":{"current_assets":300000,"noncurrent_assets":900000,"current_liabilities":150000,"noncurrent_liabilities":350000},
 "gross_revenue":540000,"net_farm_income":100000,"interest_expense":30000,"unpaid_labor_management":20000}
```

Os exemplos são fictícios. JSON UTF-8 até 128 KiB, campos fixos, chaves
duplicadas rejeitadas, valores monetários exatos a centavos. Limites:
100 atividades, 1000 pares distintos de transferência, valores de entrada
até 1e15 em magnitude. Os códigos de atividades devem ser genéricos,
curtos e não identificadores pessoais. Os relatórios JSON preservam Decimal
como strings. Somente arquivos explicitamente selecionados são lidos.
Nenhum dado é enviado à rede. Mantenha arquivos reais e resultados privados.

## Interface web

[Abrir propriedade integrada](https://viniciusncorazza.github.io/agrofinbr/propriedade.html). A página oferece edição das atividades e transferências, rateio de custos e análise patrimonial separada. Os valores em centavos usam BigInt; razões usam ponto flutuante. O botão de exportação salva entradas JSON aceitas pelos comandos Python, sem enviar dados à rede. A interface não importa JSON nesta versão; os dois orçamentos permanecem independentes. O usuário escolhe o critério de rateio e confere as entradas. A CI compara os resultados com Python e verifica renderização inicial em Chromium.

A integração Chromium também testa alteração do preço interno sem mudar lucro consolidado, rejeição de destinatário inválido, restauração e leitura dos dois JSON exportados pelos comandos Python. Os 150 casos pseudoaleatórios de reconciliação em Python exercitam rateios e transferências com centavos exatos.
