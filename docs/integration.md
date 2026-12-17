# Integração local de safra, financiamento e fluxo de caixa

A 0.15.0 permite montar um orçamento de caixa sem copiar dezenas de células.
Nenhuma página recebe dados automaticamente. O usuário salva e importa
arquivos locais no formato [CSV de orçamento](budget-csv.md).

## 1. Safra: converter estimativas em pagamentos e recebimentos

Receita econômica não é automaticamente recebimento; COE não é
automaticamente pagamento. Informe somente o total efetivamente previsto
para receber e o total operacional previsto para pagar dentro dos 12 meses.
Exclua juros e principal já incluídos em dívida, investimentos, retiradas
e impostos lançados em outras colunas. Não inclua depreciação, trabalho
próprio não remunerado ou oportunidade. A primeira versão recebe em um
mês e distribui pagamentos igualmente entre dois meses inclusivos;
os centavos restantes são alocados aos primeiros meses. Ajuste a tabela
depois para datas e valores reais, múltiplas receitas e custos irregulares.

## 2. Crédito sazonal

Liberação no início do mês escolhido (1 a 12); o primeiro mês relativo
do cronograma corresponde ao fim desse mesmo mês. Escolha explicitamente
se o principal entra como financiamento/aporte; exclua quando já estiver
no caixa inicial ou em outro lançamento. Não é ferramenta de
reamortização de dívida antiga. Cada pagamento calculado é arredondado
a centavos, com empates para cima. Python usa Decimal e o navegador usa inteiros escalados para a prestação. A [comparação mensal](investment.md#crédito-sazonal-e-capital-adicional) usa os mesmos vencimentos do CSV datado. Confira
parcelas reais, encargos e datas; o cronograma não é CET ou contrato.
Pagamentos posteriores ao mês 12 são informados e não entram no CSV.
Não interprete o saldo de caixa como quitação do empréstimo.

## 3. Importar e substituir, nunca somar automaticamente

Os componentes são CSVs completos com zeros nas colunas fora de seu escopo.
No fluxo de caixa, escolha orçamento inteiro para começar um orçamento
novo (apaga os valores do exemplo). Ou substitua somente os dois campos
de safra (recebimentos e despesas operacionais) ou os dois de crédito
(serviço da dívida e financiamentos/aportes). Valores nas outras colunas
do componente precisam ser zero. Revise os totais e confirme a substituição.
Não há agregação de diversas atividades ou contratos: cada grupo
representa seu total de 12 meses. Se houver outros lançamentos no mesmo
grupo, consolide-os manualmente antes de substituir. Reimportar um
componente não duplica o valor. Caixa inicial, reserva e choques são
independentes do arquivo; confira-os. Use o mesmo mês de referência
nas duas ferramentas. Choques da liquidez são aplicados ao orçamento
resultante; não combine estresses sem intenção.

## Exemplo fictício

Receita de R$ 900.000 no mês 6, pagamentos operacionais de R$ 500.000
nos meses 1 a 5, financiamento de R$ 120.000 liberado no início do mês 1,
taxa efetiva anual de 10% e três amortizações anuais. Primeiro pagamento
de R$ 52.000 no mês 12; outros R$ 92.000 vencem após o horizonte.
Com caixa inicial de R$ 100.000, sem outros fluxos, o menor saldo é
-R$ 280.000 no mês 5 e o final é R$ 568.000. A margem econômica e
a necessidade temporária de caixa são conceitos distintos.

```bash
agrofinbr crop-cash 900000 500000 6 1 5 > safra.csv
agrofinbr credit-cash 120000 10 12 12 3 --release-month 1 --disbursement include > credito.csv
agrofinbr merge-budget safra.csv credito.csv credit > integrado.csv
```

Os CSVs de entrada preservam centavos, cabeçalhos fixos e apenas números.
Nenhuma transmissão de orçamentos pelo código. Os arquivos permanecem
privados sob responsabilidade do usuário; não os publique no GitHub.

## Interfaces

[Safra → caixa](https://viniciusncorazza.github.io/agrofinbr/safra.html#safra-caixa) permite copiar as estimativas do cenário base apenas por clique explícito, editar os valores, escolher meses e conferir a tabela antes de salvar. [Crédito sazonal](https://viniciusncorazza.github.io/agrofinbr/investimentos.html#credito-sazonal) exige escolha da entrada do principal antes de disponibilizar o componente de caixa. [Liquidez](https://viniciusncorazza.github.io/agrofinbr/liquidez.html) mostra prévia e comparação de totais para importações parciais e exige confirmação; cancelar ou editar o orçamento invalida a prévia. O arquivo de orçamento inteiro mantém o comportamento explícito de substituição integral. A CI testa a transferência local e reconciliação com Python. Não há persistência ou compartilhamento automático.

Para consolidar múltiplos componentes e salvar períodos completos de caixa, use o novo [formato de projeto](project.md). Os comandos de substituição simples permanecem disponíveis.

## 4. Integração direta de safra, crédito e liquidez em Python

Para fluxos multimês explícitos sem confundir resultado econômico (`CT`/`COT`) com caixa:

- `scheduled_crop_cash_budget(receipts, operating_payments, receipt_schedule=..., operating_schedule=...)` distribui recebimentos e pagamentos operacionais pelos meses informados (`1..12`) segundo percentuais que somem exatamente 100%, alocando centavos residuais pelo maior resto (empates nos primeiros meses).
- `integrated_crop_credit_plan(season, receipt_schedule=..., operating_payment_schedule=..., credit=..., ...)` projeta os cenários base e estressado de um `CropSeasonComparison` apenas sobre a parcela explicitamente alocada no horizonte de 12 meses, mantendo separados receita diferida/não monetária, parcela excluída do COE e acréscimos não caixa de COT/CT. Quando há `SeasonalCredit`, o cronograma contratual permanece fixo entre base e estresse e os pagamentos após o horizonte continuam declarados em separado. Outros desembolsos (`taxes_withdrawals` e `capital_spending`) podem ser informados em `other_months`, rejeitando valores pré-existentes nas colunas de safra ou crédito para evitar dupla contagem. Consulte [exemplo executável](../examples/integrated_crop_credit.py).
- **CLI e navegador (`docs/safra.html`):** os subcomandos `agrofinbr scheduled-crop-cash` e `agrofinbr integrated-crop-plan` expõem ambas as funções por linha de comando com entrada `--receipt-share MÊS:PCT` e `--operating-share MÊS:PCT` (exportando JSON completo, CSV exato UTF-8/CRLF com `--csv base` ou `--csv stress`, ou relatório HTML local independente com `--html` / `integrated_crop_plan_html`). Em [Safra → caixa](https://viniciusncorazza.github.io/agrofinbr/safra.html#safra-caixa), o seletor **Distribuição mensal do caixa** permite alternar entre o modo simples (1 mês de recebimento e parcelas iguais) e o modo **Parcelado por mês (% explícito, 1 a 12)** utilizando a mesma alocação exata por maior resto para gerar o mesmo CSV compatível com [Liquidez](https://viniciusncorazza.github.io/agrofinbr/liquidez.html).

```bash
agrofinbr scheduled-crop-cash 900000 500000 --receipt-share 6:40 --receipt-share 8:60 --operating-share 1:50 --operating-share 2:50 > safra-parcelada.csv
agrofinbr integrated-crop-plan 100 60 120 4000 --receipt-share 4:40 --receipt-share 6:30 --operating-share 1:50 --operating-share 2:30 --credit-principal 200000 --credit-annual-rate-pct 12 --credit-first-principal-month 12 --credit-interval-months 12 --credit-principal-installments 2 --credit-release-month 1 --credit-disbursement include --csv base > plano-base.csv
agrofinbr integrated-crop-plan 100 60 120 4000 --receipt-share 4:40 --receipt-share 6:30 --operating-share 1:50 --operating-share 2:30 --html > plano-integrado.html
```

### Precisão da distribuição mensal

As duas APIs de cronograma aceitam participações positivas exatas a seis casas decimais de percentual (zeros são omitidos no mapa Python, mas permitidos nos 12 campos do navegador). Valores fora dessa resolução são rejeitados, nunca arredondados; representações Decimal numericamente equivalentes com zeros finais são aceitas no Python. No modo integral, a soma deve ser exatamente 100%; no plano integrado parcial, deve ser maior que zero e até 100%. A conversão e alocação de centavos não dependem da precisão Decimal do chamador. No navegador, as somas mostram até seis casas decimais e o estado de cada coluna, diferentemente dos valores monetários de duas casas, para não apresentar 99,999999% como 100%.

## 5. Referências locais Conab × preços compatíveis ao produtor (Python e CLI)

Para analisar localmente os relatórios JSON gerados por [normalize_conab_costs.py](../scripts/normalize_conab_costs.py) e cruzá-los com séries de mercado validadas sem converter custos econômicos em fluxo de caixa nem misturar unidades ou localidades:

- `agrofinbr.cost_reference`: fornece `read_cost_report`, `parse_cost_report`, `portable_cost_reference_json`, `read_selected_cost`, `filter_cost_references`, `comparable_cost_cohort`, `match_cost_prices`, `compare_cost_to_price`, `compare_costs_to_market`, `reference_cost_scenario`, `cost_comparison_csv` e `cost_comparison_html` (em `agrofinbr.reporting`). Preserva a tolerância de reconciliação (`R$ 0,02/sc60kg + R$ 0,01/ha` sob `Decimal` `prec=40`), exige correspondência estrita de produto, município/UF, mês de referência, frequência mensal, `BRL/sc60kg` e nível `producer`, além de confirmação explícita (`commercial_compatibility_confirmed=True`) antes de calcular diferenças ou cobertura. O formato portável é compatível em ida e volta com `docs/custos.html`, `docs/safra.html` e `docs/liquidez.html`.
- **CLI:** os subcomandos `agrofinbr cost-references <relatorio.json>` (com filtros e `--export-sheet <aba>`) e `agrofinbr cost-compare <custos.json> <mercado.json>` (listando candidatos por metadados sem confirmação, ou exportando JSON, `--csv` UTF-8 e `--html` impresso mediante `--confirm-commercial-compatibility` e opcional `--area-ha` para uma única referência).

## 6. Relatório e linha de comando para hedge ilustrativo (`agrofinbr hedge` e `hedge_report_html`)

Para executar e imprimir localmente cenários de proteção de preços (`BGI` 330 `@` ou `CCM` 450 `sc 60 kg`) em equivalência com [Hedge](https://viniciusncorazza.github.io/agrofinbr/hedge.html):

- `agrofinbr hedge`: aceita `--contract {BGI,CCM}`, `--side {sell,buy}`, exposição e parâmetros de futuro/opção, margem e estresse de caixa, retornando JSON completo ou HTML local independente via `--html` (com título opcional via `--title`, validado contra caracteres de controle).
- `hedge_report_html(result, *, title=None)` (exportada em `agrofinbr`): gera relatório HTML UTF-8 com CSP `default-src 'none'`, cartões de dimensionamento, comparação tabular e gráfica em escala comum (`#chart-key`, `#chart-scale`, `#hedge-chart`), alerta explícito de *over-hedge* quando o volume protegido supera o realizado e bloco ilustrativo de estresse de caixa.

## 7. Perfil histórico e correlação de retornos de mercado (`market-profile`, `market-correlation` e `market_profile_html`)

Para auditar localmente séries validadas no formato `agrofinbr-market-v1` com as mesmas regras de [Mercado](https://viniciusncorazza.github.io/agrofinbr/mercado.html):

- `agrofinbr market-profile <mercado.json>` (com opcionais `--days N`, `--as-of AAAA-MM-DD`, `--html` e `--title`): calcula `historical_price_profiles` em JSON ou gera o relatório HTML local `market_profile_html` (exportado em `agrofinbr`, com CSP `default-src 'none'`, formatação pt-BR em 2 casas decimais e `—` para estatísticas indisponíveis sem preencher lacunas).
- `agrofinbr market-correlation <mercado.json> <indice_esq> <indice_dir>` (com opcionais `--days N` e `--as-of AAAA-MM-DD`): calcula `market_return_correlation` apenas sobre intervalos adjacentes em comum na mesma praça, fonte, nível comercial, moeda BRL e frequência.

## 8. Relatórios imprimíveis para consolidação da propriedade e diagnóstico financeiro

Os subcomandos `agrofinbr whole-farm <arquivo.json>` e `agrofinbr financial-diagnosis <arquivo.json>` (equivalentes a [Painel](https://viniciusncorazza.github.io/agrofinbr/painel.html)) aceitam `--html` (com título opcional via `--title`, validado contra caracteres de controle) para gerar os relatórios HTML locais `whole_farm_report_html` e `financial_diagnosis_report_html` (exportados em `agrofinbr`, com CSP `default-src 'none'`, formatação pt-BR em 2 casas decimais, escala comum `#chart-key`/`#chart-scale`/`#wholefarm-chart` na consolidação e `"Não aplicável"` para quocientes indefinidos no diagnóstico).

## 9. Relatórios imprimíveis para risco Monte Carlo e orçamento de safra

Os subcomandos `agrofinbr risk` e `agrofinbr crop-season` (equivalentes a [Risco](https://viniciusncorazza.github.io/agrofinbr/risco.html) e [Safra](https://viniciusncorazza.github.io/agrofinbr/safra.html)) aceitam `--html` e `--title` opcional para gerar `risk_report_html` e `crop_season_report_html` (exportados em `agrofinbr`, com CSP `default-src 'none'`, cartões `.metric`, gráficos `#risk-chart`/`#crop-chart` em escala comum e formatação pt-BR em 2 casas decimais).

## 10. Relatórios imprimíveis para liquidez mensal e mecanização

Os subcomandos `agrofinbr liquidity` e `agrofinbr machinery` (equivalentes a [Liquidez](https://viniciusncorazza.github.io/agrofinbr/liquidez.html) e [Máquinas](https://viniciusncorazza.github.io/agrofinbr/maquinas.html)) aceitam `--html` e `--title` opcional para gerar `liquidity_report_html` e `machinery_report_html` (exportados em `agrofinbr`, com CSP `default-src 'none'`, gráficos `#liquidity-chart`/`#machinery-chart` em escala comum, alerta de capacidade horária em mecanização e formatação pt-BR em 2 casas decimais).

## 11. Relatórios imprimíveis para investimentos e financiamento (PRICE / SAC)

Os subcomandos `agrofinbr investment` e `agrofinbr financing` (equivalentes a [Investimentos](https://viniciusncorazza.github.io/agrofinbr/investimentos.html)) aceitam `--html` (mutuamente exclusivo com `--csv`) e `--title` opcional para gerar `investment_report_html` e `financing_report_html` (exportados em `agrofinbr`, com CSP `default-src 'none'`, cartões `.metric`, gráficos `#investment-chart`/`#financing-chart` em escala comum e tabelas pt-BR em 2 casas decimais).

## 12. Relatórios imprimíveis para pecuária de corte e leite (`feedlot` e `dairy`)

Os subcomandos `agrofinbr feedlot` e `agrofinbr dairy` (equivalentes a [Pecuária](https://viniciusncorazza.github.io/agrofinbr/pecuaria.html)) aceitam `--html` e `--title` opcional para gerar `feedlot_report_html` (arroba de carcaça fixa em 15 kg) e `dairy_report_html` (exportados em `agrofinbr`, com CSP `default-src 'none'`, cartões `.metric`, gráficos `#feedlot-chart`/`#dairy-chart` em escala comum e formatação pt-BR em 2 casas decimais).

## 13. Relatórios imprimíveis para orçamento econômico, orçamento parcial, uso da terra e planejamento linear

Os subcomandos `agrofinbr economics`, `agrofinbr partial-budget`, `agrofinbr land-payments` e `agrofinbr optimize-plan` (equivalentes a [Economia](https://viniciusncorazza.github.io/agrofinbr/index.html#economia), [Comparações](https://viniciusncorazza.github.io/agrofinbr/comparar.html) e [Planejamento](https://viniciusncorazza.github.io/agrofinbr/planejamento.html)) aceitam `--html` e `--title` opcional para gerar `economics_report_html`, `partial_budget_report_html`, `leasing_report_html` e `planning_report_html` (exportados em `agrofinbr`, com CSP `default-src 'none'`, cartões `.metric`, gráficos `#economics-chart`, `#partial-budget-chart`, `#leasing-chart` e `#planning-chart` em escala comum quando aplicáveis, conversão racional exata para 2 casas decimais no planejamento e tratamento explícito de inviabilidade ou ausência de propostas sem gráficos vazios).

## 14. Relatório imprimível para crédito rural sazonal (`seasonal-credit`)

O subcomando `agrofinbr seasonal-credit` (equivalente ao bloco de crédito sazonal em [Investimentos](https://viniciusncorazza.github.io/agrofinbr/investimentos.html#credito-sazonal)) aceita `--html` e `--title` opcional para gerar `seasonal_credit_report_html` (exportado em `agrofinbr`, com CSP `default-src 'none'`, cartões `.metric`, gráfico `#seasonal-credit-chart` em escala comum e cronograma completo em formato pt-BR de 2 casas decimais).

## 15. Relatórios imprimíveis e CLI para decisão (`insurance`, `price-protection` e `feed-budget`)

Os subcomandos `agrofinbr insurance`, `agrofinbr price-protection` e `agrofinbr feed-budget` (equivalentes aos módulos de seguro, proteção e alimentação em [Decisões](https://viniciusncorazza.github.io/agrofinbr/decisoes.html)) aceitam `--html` e `--title` opcional para gerar `insurance_report_html`, `price_protection_report_html` e `feed_budget_report_html` (exportados em `agrofinbr` a partir de `agrofinbr.reporting`), com CSP `default-src 'none'`, formatação pt-BR de 2 casas decimais e gráficos em escala comum (`#insurance-chart` e `#price-protection-chart`).

No seguro, informe se o evento é coberto na hipótese simulada. A opção obrigatória aceita `yes` ou `no`. O resultado JSON guarda essa escolha em `covered_event` e a tabela HTML mostra “Evento coberto na simulação”. Um resultado antigo reconstruído sem esse campo aparece como “Não informado”. Duas situações diferentes podem ter indenização zero, por exemplo, um evento excluído ou produtividade realizada acima da garantia.

Nos exemplos hipotéticos abaixo, a mesma quebra de produtividade dá indenização de R$ 200.000 com evento coberto e zero com evento excluído. O prêmio de R$ 20.000 entra nos dois resultados.

```sh
agrofinbr insurance 100 60 30 150 650000 80 140 200000 10000 20000 --covered-event yes
agrofinbr insurance 100 60 30 150 650000 80 140 200000 10000 20000 --covered-event no --html > seguro.html
```

Os valores monetários em `agrofinbr.reporting` usam duas casas decimais na apresentação. No meio centavo, o arredondamento afasta o valor de zero, como na formatação BRL do navegador. Um custo calculado de 1,005 continua com essa precisão no JSON e aparece como R$ 1,01 no relatório. [Convenção de Intl.NumberFormat](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Intl/NumberFormat/NumberFormat#roundingmode)

## Integração de financiamentos mensais no projeto

`financing_dated_schedule_csv` e o comando `dated-financing` convertem uma simulação SAC ou Price em um cronograma datado compatível com `apply_debt_schedule`. Na página Investimentos, a exportação opcional exige sistema, mês e decisão sobre desembolso; a importação em Projeto calcula dívidas dentro e depois de cada exercício sem transformar principal liberado em receita operacional. Consulte [contrato e exemplo](project.md#financiamento-mensal-sac-ou-price-no-mesmo-projeto). O cronograma sazonal usa o mesmo serializador com formatação independente do contexto Decimal. Não há mudança de dados externos ou direitos.

## Referências locais de mamona

O catálogo de referências locais Conab passa a reconhecer mamona para relatórios estritamente reconciliados em R$/ha e R$/sc60kg. A unidade original de 50 kg fica em revisão; não existe cruzamento de preço automático nem alteração de fonte incorporada. Consulte [auditoria de custos](conab-costs-audit.md).
