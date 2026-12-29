# AgroFinBR

**Dados públicos brasileiros e cálculos agrofinanceiros em Python.**

Biblioteca experimental (v0.17.0 preparada para publicação; consulte o PyPI para a última versão publicada) para estudantes, pesquisadores, analistas e desenvolvedores que precisam combinar indicadores econômicos e cenários de produção rural. Não exige chaves de API nem dependências externas. Não é um serviço de dados em tempo real nem uma ferramenta de recomendação financeira.

[English version](README.en.md) · [Contribuir](CONTRIBUTING.md) · [Segurança](SECURITY.md) · [Privacidade](PRIVACY.md) · [Licença](LICENSE)

Continuidade do desenvolvimento: [regras dos agentes](AGENTS.md) · [retomar o projeto](HANDOFF.md) · [estado](PROJECT_STATE.md) · [arquitetura](ARCHITECTURE.md) · [roadmap operacional](ROADMAP.md) · [histórico](CHANGELOG.md) · [testes e evidências](TESTS.md) · [fontes e limitações](DATA_SOURCES.md).

## Comece pela sua fazenda

Na [página inicial do candidato](docs/index.html), escolha **Planejar minha
fazenda** e **Testar exemplo**. O [plano guiado](docs/projeto.html#guiado)
oferece 69 lavouras, boi e leite. Selecione até dez atividades. Em **Outras
culturas**, procure o nome ou abra a lista completa. Confira a [unidade de
venda](docs/project.md#buscar-uma-cultura) antes de lançar o preço.
Comece por vendas e gastos, depois confira
os meses de caixa, entregas parciais e pagamentos. A primeira estimativa
dispensa instalação de Python. [Roteiro para testar](docs/usability.md) ·
[Premissas e limites](docs/project.md).

Na demonstração, extraia a pasta inteira e abra **ABRIR.html** em um navegador moderno.
Escolha um dos sete exemplos para ver o resultado calculado. Para usar
um arquivo da pasta **exemplos**, selecione **Começar meu plano** e depois
**Abrir plano**. Os [roteiros](docs/usability.md) ajudam a conferir as contas.
Abra [soja e leite no Paraná](docs/projeto.html#exemplo-integrado) para comparar
margens, simular uma quebra de produção e identificar a falta para a reserva.
Em **Quando reforçar o caixa?**, veja o valor adicional de cada mês.
No exemplo, R$ 2.200 em outubro e mais R$ 5.300 em novembro mantêm
a reserva de R$ 10 mil. O [cálculo](docs/project.md#quando-reforçar-o-caixa)
considera os recursos já previstos e não lança um novo empréstimo.
Em **Cabe uma compra à vista ou parcelada?**, teste três parcelas de
R$ 1.345,84 e compare quando poderiam começar. O [limite de cada
pagamento](docs/project.md#quanto-cabe-pagar-por-mês) considera inclusive
os meses posteriores à última parcela.
O resumo para imprimir ou salvar em PDF inclui os saldos dos 12 meses.
Em [Soja no Paraná](docs/projeto.html#exemplo-soja-pr), confira se a cotação semanal cobriu os gastos informados.
O guia permite consultar 9.668 preços em 13 atividades e guardar a origem
na cópia do plano e no CSV de margens. Em [Laranja no Paraná](docs/projeto.html#exemplo-laranja-pr), compare a
[meta de rendimento](docs/project.md#em-quantos-anos-a-região-atingiu-a-meta-de-rendimento)
com a PAM e confira os gastos de outubro antes do recebimento em janeiro.
Em [Soja, milho e leite](docs/projeto.html#exemplo-fazenda), teste uma alta de 20% na alimentação e veja em que mês
a reserva fica mais comprometida. Em **Margem por atividade**, compare
as perdas de soja, milho e leite e baixe os valores em CSV.
[Veja como funciona](docs/project.md#simular-alta-da-alimentação).
Abra [Arroz em casca](docs/projeto.html#exemplo-arroz), edite **Meus gastos** e recalcule. O plano soma os itens
e indica quanto vender para cobri-los. É possível comparar [custos da
Conab](docs/project.md#como-conferir-os-gastos) sem alterar o orçamento.
Para conferir compromissos, compare [Revenda de soja](docs/projeto.html#exemplo-revenda)
e [Estoque da safra anterior](docs/projeto.html#exemplo-estoque).
O [conversor do Incaper](docs/market.md#boletins-do-espírito-santo)
é opcional e fica no repositório. Os preços do Incaper ficam fora do ZIP.

Para gerar o pacote a partir do repositório, escolha um caminho novo.
O segundo comando confere o ZIP com os arquivos atuais, sem extraí-lo.

```bash
PYTHONPATH=src python scripts/build_evaluation.py avaliacao.zip
PYTHONPATH=src python scripts/build_evaluation.py --verify avaliacao.zip
```

Os dois comandos mostram o SHA-256. Use o mesmo conteúdo de entrada e
as mesmas versões de Python e zlib para reproduzir o arquivo. [Como
interpretar a conferência](docs/usability.md#conferir-o-pacote-de-avaliação).
Uso não comercial. Veja [atribuições e condições por base](DATA_SOURCES.md).

Na [versão em revisão](PROJECT_STATE.md), compare seus kg/ha
no [Painel](docs/painel.html#historico) com o Brasil ou sua UF em um ano
escolhido. Para as 81 categorias agrícolas, consulte também o [valor anual
da produção por hectare ou tonelada](docs/regional.md#valor-da-produção-no-painel)
sem conexão. Para 29 produtos da [produção animal e da aquicultura](docs/regional.md#valor-da-produção-animal-e-da-aquicultura),
consulte as médias por litro, dúzia, kg ou milheiro e compare o poder de
compra. Em [leite por vaca](docs/painel.html#ppm-leite-31-2025), confira
a produção anual da fazenda com a média da região.
No plano é possível [reservar o volume contratado](docs/project.md#entregas-por-contrato)
antes da primeira entrega e levar a obrigação ao exercício seguinte.
Se houver [cancelamento de parte do volume](docs/project.md#cancelamento-de-volume-por-acordo),
registre mês e quantidade. O saldo a entregar muda sem alterar o estoque
físico ou as parcelas já faturadas.

Para conferir duas vendas de soja no mesmo mês, escolha **Testar exemplo**
e depois **Testar exemplo com faturas**. Confira pagamentos parciais,
[parcelas vencidas e efeito no caixa](docs/project.md#vendas-por-fatura).
Depois de conferir o último mês, você pode [levar as parcelas em aberto
ao ano seguinte](docs/project.md#parcelas-entre-exercícios) e conferir
[quanto falta entregar](docs/project.md#entregas-entre-exercícios),
inclusive quando as faturas anteriores já foram pagas.

Para conferir se o estoque cobre dois contratos, escolha **Testar exemplo**
e **Testar estoque e perdas**. [Confira o saldo por produto](docs/project.md#estoque-e-perdas)
e baixe o CSV, mesmo quando a contagem ainda está pendente. Para comparar
o [saldo calculado com a contagem física](docs/project.md#contagem-física-mensal),
use **Revisar estoque de soja** e **Detalhar perdas por mês**. Registre
[consumo próprio e transferências](docs/project.md#consumo-próprio-e-transferências)
quando o volume sair da reserva dos contratos.

Para saber quanto falta entregar, use **Testar exemplo** e **Testar duas
entregas por contrato**. Confira o [volume, as faturas e os pagamentos
do contrato](docs/project.md#entregas-por-contrato) separadamente da venda avulsa.

[Produção regional do IBGE](docs/painel.html#historico) ·
[Risco de preço](docs/risco.html) · [Resultados da auditoria](docs/auditoria-2026-12-12.md).

## Instalação

Requer Python 3.10 ou superior. A versão 0.16.0 foi publicada; consulte a [página do pacote no PyPI](https://pypi.org/project/agrofinbr/) para a versão mais recente:

```bash
python -m pip install agrofinbr
```

Para desenvolvimento a partir do código-fonte, na pasta do repositório:

```bash
python -m pip install .
```

## Mercado agropecuário e ciclos

[Consultar mercado](https://viniciusncorazza.github.io/agrofinbr/mercado.html) · [Fontes e metodologia](docs/market.md). Séries por produto, praça, unidade, origem e frequência; a base estática proposta para a versão 0.17 contém 309.733 observações em 417 séries independentes, distribuídas por 34 das 63 opções do catálogo (10.403 observações Conab/Painel Commodities e 298.960 CEPEA), gráficos, relações de troca, 118 trimestres de abate bovino IBGE, progresso observado das lavouras e correção pelo IPCA incorporado. Referências nominais com confirmação nas calculadoras e importação local. Consulta CEPEA opcional, não comercial e explícita via agrobr. Não há feed público diário automático.

Para consultar o [atacado nas Ceasas](docs/market.md#atacado-nas-ceasas)
na versão em desenvolvimento, escolha o CSV diário original do Prohort
de 14/12/2026 no Mercado. O navegador verifica a edição localmente.
Os preços de atacado ficam separados do valor recebido na fazenda.
Para [farelo de soja, laranjas, ovos e outros produtos do Paraná](docs/market.md#planilhas-do-paraná),
o Mercado também lê três XLS do DERAL diretamente no navegador.
As edições verificadas ficam fora da distribuição.

## Hedge agropecuário e comercialização

Dimensionamento hipotético de contratos BGI e CCM, proteção de venda e compra de insumos, comparação de futuro e opção, gráfico de resultado, prêmio-limite e estresse de liquidez. [Simulador](https://viniciusncorazza.github.io/agrofinbr/hedge.html) · [Metodologia, especificações e pesquisa de aplicativos](docs/hedge.md). Não executa ordens, não fornece cotações nem recomenda operações.

## Proteção, alimentação e benchmarks

Simule proteção de produtividade e preço, custo alimentar de uma dieta informada e diferenças em relação a referências comparáveis. [Abrir ferramentas](https://viniciusncorazza.github.io/agrofinbr/decisoes.html) · [Métodos e limites](docs/decision.md) · [Roteiro de revisão independente](docs/review-protocol.md).

## Projetos integrados de caixa e relatório

Em [Conciliar vendas](docs/projeto.html#conciliar), aproveite as previsões das
71 atividades do plano e separe parcelas a preço fixado e livre. Compare o caixa da venda física com e sem
futuros vendidos de milho ou boi. Registre ajustes anteriores à liquidação e
elimine repasses entre atividades. Confira o [calendário de vendas e
ajustes](docs/project.md#calendário-de-vendas-e-ajustes) para localizar
o mês em que os futuros mais aumentam a falta para a reserva.

[Combine safra e leite](docs/project.md) usando calendários em reais com os
12 meses identificados. Confira o impacto na reserva antes de confirmar.
O relatório mostra quanto cada atividade alivia ou aumenta a falta de caixa
e qual queda dos recebimentos ainda preserva a reserva.

No [Projeto](docs/projeto.html#simular), compare uma venda em dia com um atraso,
variando também preço, volume e despesas. Importe os calendários da
[Safra](docs/safra.html#safra-caixa) e da [Pecuária](docs/pecuaria.html#pec-caixa)
e o cronograma datado de Investimentos. A [etapa 5](docs/project.md) salva a base
e as hipóteses para reabrir no navegador e imprimir juntas.

Salve períodos, atividades, financiamentos, demais desembolsos e
referências públicas da CONAB via agrobr em um arquivo local versionado.
Consolide componentes em centavos e compare exercícios nominais.
[Formato e comandos](docs/project.md). A consulta opcional `agrobr-fetch-conab` usa agrobr instalado separadamente, apenas quando invocada.

## Prioridades e evidências

O núcleo do projeto é orçamento, custos, caixa e planejamento de crédito rural.
[Revisão de necessidade do setor e limites de validação](docs/market-validation.md).
Os módulos especializados permanecem experimentais; ainda não há comprovação de adoção ou homologação externa.

## Comece pelas tarefas centrais

[Orçamento de safra](https://viniciusncorazza.github.io/agrofinbr/safra.html) · [Pecuária](https://viniciusncorazza.github.io/agrofinbr/pecuaria.html) · [Fluxo de caixa](https://viniciusncorazza.github.io/agrofinbr/liquidez.html) · [Crédito sazonal](https://viniciusncorazza.github.io/agrofinbr/investimentos.html#credito-sazonal).

Para ajudar a verificar utilidade e facilidade de uso, consulte o [piloto voluntário](docs/pilot.md). A participação é opcional; não envie dados privados.

## Estudo comparativo de uma propriedade

Reúna até quatro alternativas de caixa com premissas opcionais de risco conjunto
e continuidade patrimonial, em um arquivo local versionado. Compare exercícios
e gere relatórios para produtor ou analista, sem inferir aprovação de crédito.
[Comparar no navegador](https://viniciusncorazza.github.io/agrofinbr/comparar.html) · [Formato, comandos e exemplos](docs/study.md).

## Risco conjunto e continuidade patrimonial

Simule resultados de atividades simultâneas sob choques comuns explicitamente
definidos e analise o caixa necessário para uma divisão econômica hipotética
do patrimônio rural. O relatório de projetos também pode ser exportado em HTML
local e imprimível. [Abrir simuladores no navegador](https://viniciusncorazza.github.io/agrofinbr/continuidade.html) · [Métodos e exemplos](docs/integrated-differentials.md).
Sem inferir direitos hereditários, impostos, correlação calibrada ou aprovação de crédito.

## Integração local: safra, crédito e caixa

Transforme recebimentos e pagamentos explicitamente datados em CSV de
12 meses. Importe apenas colunas de safra ou crédito, sem somá-las duas
vezes. [Método e fluxo de trabalho](docs/integration.md).

## Orçamento de safra por hectare

Produtividade comercializável, preço por unidade, custos por hectare,
COE/COT/CT, ponto de equilíbrio e cenário de quebra de safra.
[Calcular safra no navegador](https://viniciusncorazza.github.io/agrofinbr/safra.html) · [Metodologia e comandos](docs/crop-season.md). Consulte a
[revisão de usabilidade e prioridades](docs/usability.md).

## Exemplo: orçamento de uma atividade agrícola

```python
from agrofinbr import farm_budget, loan_payment, productivity

# Exemplo hipotético: 1.000 sacas, preço e custo variável por saca.
b = farm_budget(quantity=1000, price=120, variable_cost_per_unit=75, fixed_cost=20000)
print(b.revenue)            # 120000
print(b.operating_result)   # 25000
print(b.break_even_price)   # 95
print(round(b.margin_pct, 2)) # 20.83
print(round(loan_payment(10000, 1, 12), 2)) # 888.49
print(productivity(60000, 10)) # 6000 kg/ha
```

O resultado operacional considera apenas os custos informados. Não equivale necessariamente a lucro líquido. A prestação usa o sistema Price com taxa mensal percentual constante; não inclui CET, IOF, tarifas, seguro ou carência. Utilize uma única unidade de quantidade e uma única moeda por cenário.

## Indicadores práticos e crédito sazonal

Custo de ganho na terminação, custos detalhados do leite, conversão de
serviços por hectare e cronograma sazonal de amortização. [Métodos](docs/practical.md).
[Protocolo proposto de teste com usuários](docs/user-validation.md).

## Pecuária de corte e leite

O código-fonte inclui orçamento de confinamento (ganho médio diário, rendimento de carcaça, arrobas vendidas, custos e preço de equilíbrio) e indicadores de produção leiteira (litros/vaca/dia, custo por litro comercializado, resultado e preço de equilíbrio). Os modelos usam entradas explícitas, sem preços de mercado presumidos.

[Calculadoras de corte e leite no navegador](https://viniciusncorazza.github.io/agrofinbr/pecuaria.html) · [Metodologia, exemplos e limitações](docs/livestock.md) · [Exemplo executável](examples/livestock_budgets.py).

Estas funções estão disponíveis na versão 0.5.0 publicada.

## Viabilidade econômica e financiamento

Compare projetos com prazos iguais por VPL, TIR convencional e payback simples e descontado. O código em revisão também mostra o maior déficit acumulado, quando ele ocorre e se o projeto volta a perder caixa após recuperar o investimento. Os cronogramas PRICE e SAC detalham a amortização. A [comparação mensal](docs/investment.md#comparação-mensal-no-navegador) mostra o aporte inicial e a maior falta de caixa do projeto A com SAC, Price ou crédito sazonal.

```bash
agrofinbr investment 12 -100000 28000 30000 32000 34000 36000
agrofinbr financing 12000 1 12 --method SAC
```

O site permite exportar fluxos e cronogramas comparativos em CSV. No código-fonte 0.5.1, os comandos `investment` e `financing` aceitam `--csv` para exportar fluxos e cronogramas.

[Simuladores de investimento e financiamento no navegador](https://viniciusncorazza.github.io/agrofinbr/investimentos.html) · [Metodologia e limitações](docs/investment.md) · [Exemplo de comparação](examples/investment_comparison.py). Disponível na versão 0.5.0 publicada.

## Capacidade de pagamento e liquidez sazonal

Orçamento mensal de caixa rural, cobertura simplificada do serviço da dívida, necessidade de reserva e cenários determinísticos de estresse. Separa fluxos operacionais de novas entradas de financiamento. Não atribui score ou aprova crédito.

[Simulador de liquidez sazonal](https://viniciusncorazza.github.io/agrofinbr/liquidez.html) · [Metodologia e exemplo calculado](docs/cashflow.md) · [Exemplo Python](examples/seasonal_credit.py).

## Risco probabilístico e comparação de sistemas

Simulação de Monte Carlo de orçamento rural com distribuições triangulares,
associação explícita entre preço e quantidade, resultados reproduzíveis por
semente, percentis, frequência de prejuízo e comparação pareada de sistemas.
Não utiliza previsões, scores ou probabilidades calibradas automaticamente.

[Simulador de risco online](https://viniciusncorazza.github.io/agrofinbr/risco.html) · [Metodologia e limites](docs/risk.md) · [Exemplo Python](examples/risk_comparison.py) · [Critérios de qualidade e roadmap](docs/roadmap.md).

## Importação local de orçamento CSV

Importe os 12 meses de uma planilha em CSV UTF-8, valide as categorias e gere
relatórios de liquidez e estresse, sem enviar arquivos a um servidor.
O formato fixo rejeita fórmulas, campos ausentes, meses fora de ordem e
valores ambíguos. [Importe no navegador](https://viniciusncorazza.github.io/agrofinbr/liquidez.html) ou consulte [modelo, comandos e contrato CSV](docs/budget-csv.md).

## Custos econômicos e orçamento parcial

COE, COT, CT, margens, custos por unidade, depreciação linear, remuneração
alternativa do capital próprio e análise incremental de mudanças.
Implementação própria inspirada em referências públicas, sem estimar
preços ou aprovar crédito. [Calculadora no navegador](https://viniciusncorazza.github.io/agrofinbr/custos.html) · [Metodologia](docs/economics.md).

## Propriedade integrada e diagnóstico financeiro

Consolide atividades, elimine transferências internas, rateie custos comuns
com reconciliação exata de centavos e calcule indicadores de balanço e
rentabilidade anual. Importação JSON local, sem score ou aprovação de crédito.
[Simulador no navegador](https://viniciusncorazza.github.io/agrofinbr/propriedade.html) · [Metodologia e exemplos](docs/whole-farm.md).

## Máquinas agrícolas e serviços terceirizados

Capacidade de campo em ha/h, depreciação, custo de capital e operação por
hora, comparação de custos próprios e contratados e horas de igualdade.
[Calculadora no navegador](https://viniciusncorazza.github.io/agrofinbr/maquinas.html) · [Metodologia e comandos](docs/machinery.md).

## Planejamento de recursos e uso da terra

Otimização linear contínua de até oito atividades e oito recursos, com
certificado exato de otimalidade e déficits de mínimos inviáveis. Compare
pagamentos econômicos pela terra em reais, unidades de produto e participação
na receita, sem inferir validade de contratos. [Calculadora no navegador](https://viniciusncorazza.github.io/agrofinbr/planejamento.html) · [Métodos e comandos](docs/planning.md).

## Painel agrofinanceiro

No [histórico do Painel](docs/painel.html#historico), escolha o produto e
o local e use **Comparar** com os anos indicados. A [comparação anual](docs/regional.md#comparar-dois-anos-sem-internet)
abre sem internet e conserva os filtros. Use [Salvar relatório regional](docs/regional.md#salvar-o-relatório-regional)
para guardar os indicadores e as observações do IBGE, sem os campos
da propriedade. São 22.819 pares com dados em comum no Brasil e nas UFs.
Para lavouras compatíveis, [escolha o ano a simular](docs/project.md#levar-um-dos-dois-anos-ao-plano)
diretamente na comparação. Para municípios, importe um relatório JSON.
Em [leite](docs/regional.md#comparar-o-leite-por-vaca-em-dois-anos), confira
o volume, o número de vacas ordenhadas e a média anual por vaca.
A demonstração de 2024 está identificada e permanece separada.

## Indicadores econômicos regionais

Consulte 81 categorias de lavouras, incluindo café total e por espécie,
cacau e frutas, além de bovinos e leite em dados anuais públicos do IBGE, com
validação de unidades, identificação do território, comparação anual e
indicadores derivados de produtividade e valor da produção. Não são preços
de mercado em tempo real. Exporte os resultados em JSON, CSV ou relatório HTML local. [Metodologia e exemplo](docs/regional.md).

## Planejamento no navegador

Abra [Início](docs/index.html) com a pasta docs completa para navegar entre
as ferramentas. Escolha uma das oito perguntas ou procure por safra, leite,
caixa ou crédito. Em [Safra](docs/safra.html), reveja os valores do exemplo
e use a margem para conferir despesas. Transfira os totais ao calendário,
confira os meses e informe caixa e reserva. É possível simular o crédito,
imprimir e salvar o projeto datado para [abrir depois](docs/projeto.html#arquivos).
[Guia de uso e limites](docs/usability.md). O site publicado acompanha a
main e pode diferir desta revisão.

### Orçamento por unidade

[Acesse a calculadora online](https://viniciusncorazza.github.io/agrofinbr/) ou [abra o orçamento por unidade](docs/index.html#orcamento) (arquivo independente) e abra no navegador para experimentar os cenários com seus próprios valores. Não requer Python, instalação ou conexão de rede para calcular. Os valores permanecem no navegador. A demonstração utiliza números de ponto flutuante; a biblioteca Python usa Decimal. [Código e testes da calculadora](tests/test_browser_demo.cjs).

## Demonstração rápida

Veja um [exemplo calculado completo, com cinco cenários fictícios](docs/demo.md), sem precisar instalar a biblioteca. Feedback de uso e contribuições são bem-vindos.

## Cenários de risco e relatório HTML

```bash
agrofinbr stress 1000 120 75 20000 --html > cenarios.html
```

Abra o relatório no navegador para comparar a receita, o resultado operacional, a margem e o ponto de equilíbrio em cinco cenários hipotéticos, com gráfico de escala comum. Funciona sem conexão de rede. Consulte [premissas e cenários personalizados](docs/scenarios.md).

## Banco Central (SGS)

```python
from agrofinbr import sgs, compound_return

ipca = sgs('ipca', '2024-01-01', '2024-12-31')
# Confirme que a série contém todos os meses antes de acumular.
assert len(ipca) == 12
print(compound_return(x.value for x in ipca))
```

Aliases: `selic_meta` (432, % ao ano), `ipca` (433, % ao mês), `usd_brl` (1, BRL por USD). Outros códigos SGS positivos também são aceitos; sua unidade será `None` se não estiver no catálogo interno. Datas são inclusivas e as consultas são divididas em janelas de até dez anos-calendário. As consultas ficam restritas a endpoints HTTPS oficiais, sem redirecionamentos, com no máximo 100 anos-calendário por chamada (0.5.1). Ausências não são preenchidas automaticamente. Valores são `Decimal`.

## Crédito rural

```bash
agrofinbr credit-year 2024 --csv > credito_2024.csv
agrofinbr credit-year 2025 --crop-year --csv > credito_2025_26.csv
agrofinbr credit-year 2026 --end-month 10 --html > credito_12_meses.html
```

O relatório usa as concessões (SGS 20701) e o saldo (SGS 20609) de crédito rural direcionado a pessoas físicas. Retorna os doze meses, a soma das concessões e o saldo de dezembro, em milhões de reais nominais. Com `--crop-year`, o ano indica o julho inicial e o saldo é o de junho seguinte. Não soma estoques nem preenche meses ausentes. Consulte [metodologia, recorte e fontes oficiais](docs/credit.md).

No [Painel](docs/credit.md#salvar-o-relatório-direto-no-painel), use
**Baixar relatório em HTML** para salvar e imprimir a comparação mensal
sem instalar Python.

Com `--end-month`, informe o ano e o mês final dos doze meses. Para
recalcular sem internet, use [o CSV do Painel](docs/credit.md#recalcular-um-período-sem-internet)
com `--from-csv`. O relatório compara períodos consecutivos quando há
histórico suficiente.

## IBGE (SIDRA)

```python
from agrofinbr import sidra

# PAM, lavouras temporárias, Brasil, ano de referência 2024.
rows = sidra('t/1612/n1/all/v/all/p/2024/c81/all')
for row in rows[:5]:
    print(row.fields, row.value, row.unit)
```

A consulta aceita caminhos da API SIDRA, preserva dimensões, rótulos, unidades e o valor bruto. Marcadores não numéricos permanecem como `None`, inclusive sinais convencionais de ausência, sigilo ou zero não numérico. Consulte os metadados antes de selecionar, somar ou comparar dados: produtos diferentes podem ter unidades diferentes. Não há conversão automática de tonelada, kg ou saca.

## Terminal

```bash
agrofinbr budget 1000 120 75 20000
agrofinbr loan 10000 1 12
agrofinbr sgs selic_meta 2024-01-01 2024-01-31
agrofinbr sidra t/1612/n1/all/v/all/p/2024/c81/all
```

JSON é emitido na saída padrão; números decimais e datas são strings para evitar perda de precisão. Erros são enviados à saída de erro com código de retorno não zero.

## Fontes e licenças dos dados

- [Banco Central: Portal de Dados Abertos](https://dadosabertos.bcb.gov.br/) e [SGS](https://www3.bcb.gov.br/sgspub/). A série de meta Selic e outras séries do catálogo têm licenças próprias, como ODbL. Verifique a ficha de cada série.
- [IBGE: SIDRA](https://sidra.ibge.gov.br/), [API SIDRA](https://apisidra.ibge.gov.br/) e [PAM 1612](https://sidra.ibge.gov.br/tabela/1612) e [PAM 1613](https://sidra.ibge.gov.br/tabela/1613).

A licença MIT se aplica ao código desta biblioteca, não altera os termos e direitos das fontes consultadas. Cite a instituição, tabela/série, data da consulta e ano de referência ao reutilizar dados. As fontes podem revisar valores, mudar códigos ou ficar temporariamente indisponíveis.

## Desenvolvimento e estado atual

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
python examples/farm_scenario.py
```

Os testes unitários usam respostas sintéticas para simular os serviços; não são garantia de disponibilidade das APIs. A biblioteca não fornece cache automático nem previsão de preços. As séries estáticas do visualizador web são mantidas separadamente da distribuição Python e das consultas opcionais a fontes externas. O relatório de cenários é um HTML estático. O workflow separado [Public data integration](https://github.com/ViniciusNCorazza/agrofinbr/actions/workflows/live-sources.yml) verifica as fontes públicas; consulte o último resultado antes de uso em produção. Testes unitários: [Unit tests](https://github.com/ViniciusNCorazza/agrofinbr/actions/workflows/tests.yml). Sugestões e contribuições são bem-vindas.

Consulte também [validação e publicação do pacote](docs/publishing.md).

Mercado histórico (desenvolvimento): importação local normalizada CSV/JSON de Conab e B3, conversão opcional de planilha DERAL, ajustes por ticker, IPCA SIDRA e sazonalidade descritiva. Veja [metodologia](docs/market.md). Não há feed automático B3 ou dados de hoje garantidos.

[Atividades produtivas](https://viniciusncorazza.github.io/agrofinbr/atividades.html) e [Minha fazenda](https://viniciusncorazza.github.io/agrofinbr/projeto.html#farm-builder) (em desenvolvimento): escolha o produto ou crie uma estrutura de caixa, preenchendo valores antes de interpretar resultados.

Histórico local DERAL (12.345 observações em 38 séries mensais de 1995 a 2025): consulte [o guia de geração de um HTML com DERAL e IPCA](docs/market.md). A revisão de boletins Conab não publica automaticamente candidatos; B3 continua dependente de acesso autorizado.


Diesel ANP (desenvolvimento): [conversor local e auditoria](scripts/convert_anp_diesel.py) para preços médios oficiais de revenda, Brasil/regiões/estados, mensais e semanais. A [validação combinada](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48314537768) dos 12 arquivos e do parser do Mercado confirmou 77.467 observações, 132 séries, 66 partições e 33 geografias em 09/12/2026. Não integram a base pública; reutilização específica e cobertura municipal pendentes. Consulte [a cobertura e as decisões de fontes](docs/market-data-017.md) e [importação local](docs/market.md).
