# Estado do projeto — AgroFinBR

## 2026-12-29 · leite por vaca em anos consecutivos

`integration/farm-planning` no PR #24 sobre main `1795b80`, versão
0.17.0. Os 700 pares locais de leite, 25 por território em Brasil
e UFs, agora incluem vacas ordenhadas e litros por vaca. O quadro
e o relatório usam as duas fontes e preservam a precisão até a
apresentação. Contratos da API e dos relatórios importados mantidos.
A medida anual inclui produção sem venda. A integração com o Plano
não preenche volume comercializável ou receita.

## 2026-12-29 · comparação regional integrada ao Plano

`integration/farm-planning`, #24 em rascunho sobre main `1795b80`.
Versão 0.17.0. Entre 22.819 pares locais, há 20.354 com atalhos para
os dois anos e dois só para o anterior. São 21.448 referências anuais
distintas em 55 lavouras. O Plano abre em outra aba, identifica a fonte
e aguarda aplicação. Nenhum dado da propriedade é transferido.
A simulação direta dos anos isolados permanece disponível no histórico.
Leite e bovinos conservam seus fluxos próprios.

## 2026-12-29 · relatório regional portátil

Branch `integration/farm-planning`, #24 em rascunho sobre main `1795b80`.
A versão permanece 0.17.0. Cada um dos 22.819 pares disponíveis no
histórico regional pode gerar um HTML offline com dados públicos,
escalas originais e identificação da fonte. A opção não aparece em
demonstrações ou arquivos importados. Para municípios, usar o relatório
Python. Os percentuais derivados mantêm a precisão até a apresentação,
com o mesmo arredondamento no Painel e no HTML da CLI. O histórico é
uma edição local e pode divergir de consultas posteriores ao IBGE.

## 2026-12-29 · quadro regional offline

PR #24 em rascunho, `integration/farm-planning`, main `1795b80`, 0.17.0.
O Painel oferece [22.819 comparações](docs/regional.md#comparar-dois-anos-sem-internet)
com anos consecutivos no Brasil e nas UFs. São 65 lavouras, leite e
bovinos com ao menos um par. Os outros 16 produtos da PAM ficam fora
por período insuficiente ou anterior ao limite. Seis pares são parciais.
O quadro usa valores nominais e mantém os filtros do histórico ao trocar
o período. Para municípios continua necessária a consulta do SIDRA pela CLI.

## 2026-12-29 · pares anteriores a 2013

PR #24 em rascunho em `integration/farm-planning`, main `1795b80`,
0.17.0. Desde `804e401`, as janelas regionais de 32 permanentes foram
ampliadas conforme a unidade. Em Brasil e UFs há 4.814 pares completos
entre 10.276 recortes adicionais até o ano final de 2012. As ausências
continuam explícitas. Municípios dependem do SIDRA. Sem mudança de versão.

## 2026-12-29 · ampliação agrícola e revisão de preços

`integration/farm-planning` sobre main `1795b80`, #24 em rascunho, 0.17.0.
São 120 produtos no histórico regional, 81 lavouras, 226.940 células físicas
e 66.080 valores anuais da PAM incluindo ausências. O Plano cobre 69 lavouras
e duas atividades pecuárias, 33.710 referências de rendimento e 9.668 preços.
A conciliação distingue 72 unidades. Melancia e melão exigem preço próprio.
O Mercado tem 309.733 observações em 417 séries. A última semana varia
conforme a praça. As [14 revisões](docs/market.md#semanas-até-21-de-dezembro-de-2026)
não alteram planos guardados sem confirmação. Sem mudança de versão ou publicação.

## 2026-12-29 · relatório mensal direto no navegador

#24 sobre `2c64731`. Os 227 recortes do Painel têm relatório local
independente com comparação mês a mês. O pacote não comercial inclui
atalho em **Ferramentas**. A série de novembro é a mesma da biblioteca
quando consultada em 29/12. Os relatórios gravados mantêm a data
daquela edição. Sem alteração na versão 0.17.0.

## 2026-12-29 · edição de novembro do BCB

#24 sobre `07eeaeb`, main `1795b80`. A [base de crédito PF](docs/credit.md#revisão-de-novembro-de-2026)
agora cobre 189 concessões e 237 saldos. A variação anual até novembro
é de −16,72% nas concessões e −1,70% no saldo. Houve quatro revisões
desde o último arquivo. Uma cópia antiga continua reproduzindo a
edição em que foi salva.

## 2026-12-29 · relatório de doze meses por mês final

#24, base `31008d0`. API e CLI com dados do SGS ou CSV do Painel.
[Como reproduzir](docs/credit.md#recalcular-um-período-sem-internet).
Comparação de concessões em dois blocos de doze meses e de saldos no
mesmo mês de anos consecutivos. O arquivo local pode corresponder a outra
edição da fonte. A biblioteca continua sem dependências obrigatórias.

## 2026-12-29 · relatórios de crédito e conciliação

#24 sobre `aaeed74`. Tabelas navegáveis com meses e valores íntegros em
tela estreita. Validação do calendário e dos totais de crédito também
para objetos construídos em Python. Impressão em A4 paisagem para a
conciliação. A exportação CSV permanece compatível.

## 2026-12-22 · PAM de lavouras permanentes

#24, `integration/farm-planning`, base da etapa `84e9aea`. O Painel
totaliza 224.140 células físicas da PAM e PPM e 64.680 monetárias da PAM.
São 32.562 rendimentos elegíveis para o Plano. As consultas do IBGE e os
limites das séries constam no [registro de fontes](DATA_SOURCES.md).
As culturas disponíveis, os preços semanais e a base municipal não mudaram.

## 2026-12-22 · saldo e concessões de crédito

PR #24 sobre `d70a154`. [Painel de crédito](docs/credit.md#comparar-os-últimos-doze-meses)
com 236 saldos, 188 concessões mensais e 177 intervalos móveis, além dos
recortes civil e julho–junho. Dados nominais até outubro de 2026.

## 2026-12-17 · relatório HTML de crédito rural PF

No [PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24) sobre
`f6588f8`, `rural_credit_report_html` e `agrofinbr credit-year --html [--title]`
geram relatório HTML autônomo e imprimível para ano civil e `--crop-year`
(julho–junho), preservando a unidade em milhões de reais nominais (`R$ mi`) e a
distinção entre concessões (fluxo, SGS 20701) e saldo da carteira (estoque,
SGS 20609). Nenhuma alteração nas 18 páginas `docs/*.html` ou na versão `0.17.0`.

## 2026-12-17 · relatório HTML de conciliação e compatibilidade Windows

No [PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24) sobre
`83da2f7`, `reconciliation_report_html` e `agrofinbr reconcile --html [--title]`
geram relatório HTML autônomo e imprimível da conciliação de vendas e futuros,
mantendo compatibilidade com resumos herdados de 10 argumentos sem inventar
calendário de exposição. `price_protection_report_html` inclui o estilo `.warn`.
`scripts/sync_interface.py` e `scripts/check_production_history.py` passam a
usar UTF-8 explícito no Windows (`PYTHONUTF8=0`). Nenhuma alteração nas 18
páginas `docs/*.html`, no modelo JSON ou na versão `0.17.0`.

## 2026-12-17 · conciliação Python

Sobre `fe115bc`, o construtor de dez argumentos volta a aceitar resumos
anteriores. Recalcule a planilha V1 com `reconcile` para gerar o extrato
completo. Nenhuma mudança nos modelos JSON, no CLI ou no pacote offline.

## 2026-12-17 · verificação do pacote local

No #24 sobre `2c25dd6`, [ZIP reproduzível](docs/usability.md#conferir-o-pacote-de-avaliação)
e conferência local com `--verify`. Sete planos fictícios e dois novos
atalhos para fichas públicas no Painel. A geração mantém a lista fechada
de arquivos e as condições de uso não comercial. Sem release.

## 2026-12-17 · leite por vaca no plano e no Painel

No #24 sobre `56a48be`, a [comparação anual](docs/livestock.md#comparar-a-produção-da-fazenda-com-a-região)
cobre 1.435 pares de local e ano. O plano abre a mesma referência,
incluindo Brasil sem selecionar preço. Dados próprios da comparação em
memória e no relatório impresso quando visíveis, fora do histórico CSV.

## 2026-12-17 · 108 categorias com histórico de valores

No #24 sobre `734107e`, as 79 categorias PAM e 29 da [PPM](docs/regional.md#valor-da-produção-animal-e-da-aquicultura)
têm recortes monetários para Brasil e UFs, nominais e em reais de 2025.
Os dez efetivos seguem físicos. Impressão ajustada para identificar a
seleção e preservar o eixo completo. Nenhum preenchimento de preços.

## 2026-12-17 · rascunho e consultas do projeto

Sobre `0781a1b`, oito atalhos do formulário preservam a aba de trabalho,
incluindo a [consulta por contrato](docs/project.md#consultar-a-calculadora-sem-perder-o-lote).
Sem persistência em recarga ou fechamento. PR #24 em rascunho.

## 2026-12-17 · ajustes e falta para a reserva no PR #24

Sobre `0b15b64`, [calendário](docs/project.md#calendário-de-vendas-e-ajustes)
por lote com saldos da fazenda, ajustes brutos e aumento mensal da falta
para a reserva. Disponível na conciliação, Python e CLI. Mesmo cenário
V1, sem inferência de posição aberta, margem ou ordem intramensal.

## 2026-12-17 · plano e Painel nos dois sentidos

Sobre `1adc77a`, as 67 lavouras têm [ficha por ano](docs/regional.md#conferir-a-referência-do-plano).
São 29.835 referências válidas nas duas direções. O acesso à ficha não
muda a origem, a produtividade ou o preço do plano. A série monetária
começa depois do histórico físico em parte das culturas.

## 2026-12-17 · poder de compra de 2025 no PR #24

Sobre `a524011`, o [Painel](docs/regional.md#comparar-anos-em-reais-de-2025)
usa o IPCA do Mercado para comparar a produção entre anos, tanto o valor
total como os valores por ha e por t. Estimativa anual sem ajuste sazonal
ou aplicação automática a preços do plano. O recorte nominal é o padrão.

## 2026-12-17 · histórico monetário da PAM no PR #24

Sobre `40bbc8b`, [Painel](docs/regional.md#valor-da-produção-no-painel)
com 61.124 células monetárias adicionais, das quais 23.176 numéricas, nas
79 categorias agrícolas. A consulta local mostra o valor anual e as razões
por hectare ou tonelada, com tabela, gráfico e CSV. As 202.132 células
físicas permanecem intactas. Referências nominais sem atribuição de preço.

## 2026-12-17 · preço por embalagem no PR #24

Na árvore sobre `be06418`, as 67 lavouras aceitam [consulta por peso
líquido](docs/project.md#converter-preço-por-caixa-ou-saca). O plano
mostra a diferença entre a receita proporcional e a do preço com dois
decimais. Só o valor unitário aplicado segue para a conciliação. Não há
inferência de tara, qualidade, frete ou cotação.

## 2026-12-17 · vendas de todo o plano no PR #24

Sobre `f7ab1b3`, [conciliação](docs/project.md#conciliar-vendas-físicas-futuros-e-transferências)
das 69 atividades, com várias previsões do mesmo plano em sequência e
proteção exclusiva para milho em grão e boi gordo. Receitas distribuídas
exigem volume próprio do mês. Arquivos anteriores continuam legíveis.
O plano e o cenário de vendas seguem independentes.

## 2026-12-17 · plano de 67 lavouras no PR #24

Árvore sobre `e6e9fbd` em `integration/farm-planning`. O [plano](docs/project.md#buscar-uma-cultura)
aceita dez atividades entre 67 lavouras, boi e leite. Os 29.835 rendimentos
são derivados da PAM. Há 9.320 preços de 13 atividades. As 51 lavouras
em kg exigem preço próprio. Na década 2016–2025, 755 das 1.876 séries
têm os dez rendimentos, 339 são parciais e 782 não têm par positivo.

A [terceira edição](DATA_SOURCES.md) conserva cópias com a cotação anterior
do milho de MG. A escolha de atualizar cabe ao usuário. São 417 séries e
309.363 preços no Mercado. [Validações](TESTS.md).

## 2026-12-15 · pacote de avaliação do PR #24

Sobre `5f3c058` em `integration/farm-planning`, há [sete exemplos diretos](docs/project.md#abrir-um-exemplo)
no ZIP, com alternativa por arquivo. O formulário próprio continua
separado. A [verificação](TESTS.md) abrange inclusive a página de entrada,
a correspondência dos JSON e as referências internas da documentação
offline. Validação em dispositivos físicos e com pessoas ainda pendente.

## 2026-12-15 · comparação por período no PR #24

Sobre `332761c` em `integration/farm-planning`, o [plano](docs/project.md#como-conferir-os-gastos)
filtra as abas locais por UF e ano do custo. Avisa sobre identificações
repetidas no arquivo e preserva os avisos de anos e estados diferentes
na impressão. Só a referência escolhida viaja no JSON. O CSV de margens
distingue custo e cotação. [Validação com soja](TESTS.md). A equivalência
entre sistemas e safras ainda exige conferência na origem.

## 2026-12-15 · quatro culturas no PR #24

Sobre `fd7c485` em `integration/farm-planning`, o [plano](docs/project.md)
oferece 16 lavouras, boi e leite, até dez atividades por plano.
São 11.773 rendimentos da PAM e 9.320 preços em 197 séries de 13 atividades.
A janela 2016–2025 cobre 448 pares de cultura e local, 257 completos,
45 parciais e 146 sem rendimento positivo calculável. Sem preencher
lacunas. A [segunda edição](DATA_SOURCES.md) preserva a primeira.

O exemplo **laranja-pr** é o sétimo do ZIP. A cotação geral não identifica
destino. Canola, girassol e mamona dependem de preço próprio. Com as três,
11 lavouras aceitam comparação de custos via relatório local da Conab.
O Mercado segue com 309.363 pontos. [Validação](TESTS.md).

## 2026-12-15 · metas regionais no PR #24

Sobre `d1db36d` em `integration/farm-planning`, o [plano](docs/project.md)
compara previsão e cenário com o rendimento anual da PAM entre 2016 e
2025. São 218 séries completas, 32 parciais e 86 sem rendimento positivo
calculável. Comparação, impressão e CSV não modificam as referências salvas.
A recusa do SIDRA no push de origem e a conferência local estão em [TESTS](TESTS.md).

## 2026-12-15 · leitura local do DERAL

Em `integration/farm-planning`, base `3b290b4`, o [Mercado](docs/market.md#planilhas-do-paraná)
abre até três planilhas verificadas por seleção. 1.493 pontos únicos nas
31 séries do recorte. O arquivo primário prevalece sobre o intermediário.
Permanecem 29 categorias sem série incorporada, das quais 26 cobertas
localmente por esses originais. Os preços não alteram planos anteriores.

## 2026-12-15 · compra à vista ou parcelada

Em `integration/farm-planning`, base `ccd43c2`, [primeira data e limite
por pagamento](docs/project.md#quanto-cabe-pagar-por-mês) na previsão, no
cenário e nas faturas. Cada início é independente. Parcelas niveladas
dentro do horizonte, sem inferência de taxa ou aprovação de crédito.

## 2026-12-15 · preços das Ceasas no PR #24

Sobre `691356c` em `integration/farm-planning`, o [Mercado](docs/market.md#atacado-nas-ceasas)
abre uma edição diária verificada do Prohort, sem conversor externo.
48 produtos em 15 UFs. O preço de atacado não alimenta o planejamento.
A base incorporada continua cobrindo 34 de 63 categorias. A leitura local
depende do CSV exato e de Web Crypto. Versão 0.17.0 sem alteração.

## 2026-12-15 · reserva no PR #24

Sobre `bc2de46` em `integration/farm-planning`, o plano calcula
[quando e quanto acrescentar ao caixa](docs/project.md#quando-reforçar-o-caixa).
Abertura e doze fechamentos por alternativa, com CSV e impressão. Recursos
extras permanecem disponíveis até o fim da simulação. Uma linha de crédito
real exige inserir custos, liberação e pagamentos. Sem mudança de fontes
ou versão. [Roteiro e medições](docs/usability.md).

## 2026-12-15 · resultado do plano no PR #24

Em `integration/farm-planning` sobre `7accff2`, o [guia](docs/usability.md)
mostra no início a previsão, a simulação e, quando houver, o caixa com
faturas. A impressão completa inclui os detalhes recolhidos. Mantidos
os cálculos, as cópias V1–V10 e o acesso à análise detalhada. A avaliação
com usuários em celulares físicos segue pendente.

## 2026-12-14 · avaliação integrada no PR #24

Em `integration/farm-planning`, sobre `936f475`, a [demonstração](docs/usability.md)
reúne produção, compras, vendas previstas, crédito, garantia e cenário.
Mercado e Painel oferecem atalhos por referência pública. O plano
compara margens, limiares de equilíbrio e meses críticos, preserva
referências de edições anteriores e imprime resumo. A PPM acrescenta
1.435 comparações anuais calculáveis para Brasil e UFs. Custos Conab
dependem de relatório local validado, sem incorporação automática.
O exemplo mantém hipóteses separadas dos dados públicos.

[Validação local](TESTS.md) sobre a branch. [Critérios de revisão](ROADMAP.md).
Sem validação humana ou homologação comercial. Main verificada em
`1795b80`. Pacote 0.17.0, sem merge, release ou publicação.

## 2026-12-14 · preços no PR #24

Sobre `bcb47bb` em `integration/farm-planning`, o Mercado passou a
309.363 preços. A cobertura do [plano](docs/project.md#preço-da-semana)
passou de nove para 12 atividades com cotações. A referência de preço
sobrevive à reabertura e aparece no CSV. O ZIP contém cinco exemplos.
Continuam sem histórico incorporado 29 categorias do Mercado.
A validação com pessoas e as revisões de custos seguem pendentes.

## 2026-12-13 · margens e referências do PR #24

Em `integration/farm-planning`, sobre `482c26b`, o [guia](docs/project.md#margem-por-atividade)
mostra quais atividades perdem margem e quanto dessa redução já atinge
o caixa no mês crítico. A consulta regional preserva a estimativa e a
cópia restaura as origens aplicadas. Sem expansão de fontes ou mudança
de versão. [Validação com pessoas](docs/usability.md) ainda pendente.

## 2026-12-13 · alimentação e caixa do PR #24

Revisão sobre `2e6a513` em `integration/farm-planning`. A página
[Pecuária](docs/livestock.md) passa a arredondar preços mínimos para
cima e tetos para baixo. O guia antes mantinha os gastos fixos. Agora
recalcula os 12 saldos com a alta alimentar de corte e leite sem editar
o orçamento original. [Exemplo e resultado](docs/usability.md).

A [auditoria leiteira](docs/conab-costs-audit.md#leite-estadual)
separa consistência aritmética e identificação. Pendem evidências de
origem e manejo. Versão 0.17.0 sem merge ou publicação.

## 2026-12-13 · custos e séries estaduais do PR #24

Sobre `18c2c49` em `integration/farm-planning`, main `1795b80`.
Versão 0.17.0. [Demonstração](README.md#comece-pela-sua-fazenda)
de 18 páginas e quatro planos para revisão, sem publicação.

| Decisão | Base | Candidato |
|---|---|---|
| Orçar 14 atividades | Custo único | Opção de cinco itens, total e volume mínimo |
| Comparar o sistema produtivo | Consultar custos separadamente | Referência Conab por ha em oito culturas, sem alterar caixa |
| Conferir preços ao produtor no ES | Normalização manual | Conversão local de 67 edições compatíveis, sem redistribuição |
| Abrir arquivo com vários produtos | Primeiro produto do arquivo | Prioridade à série ou ao produto em consulta |

A [verificação online](TESTS.md) do BCB e IBGE passou. Faltam
validação com pessoas, esclarecimento das divergências de fonte e
permissão de redistribuição das séries adicionais.

## 2026-12-13 · avaliação integrada do PR #24

Base da revisão `cb2453b`, main `1795b80`, branch
`integration/farm-planning`. [Demonstração](README.md#comece-pela-sua-fazenda)
com 18 páginas e quatro planos. Candidato para revisão técnica e uso
assistido. Versão do pacote 0.17.0 inalterada.

| Decisão | Antes | Agora |
|---|---|---|
| Produção por local e ano | 95 categorias | 118, incluindo 23 de aquicultura |
| Planejar com a PAM | 4 de 6 atividades | 12 de 14, com 3 unidades agrícolas |
| Consultar concessões e saldo PF | Python | Também no Painel, 188 meses |
| Simular preço e alimentação | Digitação no guia e orçamento base | 400 preços aplicáveis, frequência de cobertura do custo no Mercado e equilíbrio alimentar em corte e leite |
| Rever venda no mês anterior | Sem mês de assinatura | Reserva a partir do contrato datado, inclusive revenda |
| Abrir históricos de arquivos no computador | Importação manual ou servidor | ZIP com 31 arquivos históricos incorporados ao Mercado |

Permanecem abertas validação humana e metodológica independente, condições
de uso comercial, compatibilidade de séries futuras e origem dos custos
retidos. Não se propõe lançamento estável nesta rodada. [Evidências](TESTS.md).

## 2026-12-13 · cancelamento de volume

Candidato #24 em `integration/farm-planning` sobre `b2a750b`, main
`1795b80`. Contratos de preço fixo atuais e anteriores aceitam redução
parcial ou integral do saldo sem entrega. O estoque físico, as faturas e
o caixa permanecem independentes. [Cenário reproduzível](docs/usability.md).
Os acordos são declaratórios. Preço, multas e devoluções continuam fora.
Versão 0.17.0 sem publicação.

## 2026-12-13 · histórico e contratos antes de entregar

Candidato #24 em `integration/farm-planning` sobre `d937cfe`, main
`1795b80`. Versão 0.17.0 sem publicação. [Auditoria e limites](docs/auditoria-2026-12-13.md).
O Painel fornece 95 categorias de produção, 79 de lavouras. A comparação
por ano dispensa relatório externo. O plano guiado mantém seis atividades
e aceita quatro referências agrícolas do Painel. O contrato pode aguardar
a primeira entrega durante a virada sem gerar recebível. A reserva exige
produção disponível. Não abrange venda de produção futura sem cobertura.

## 2026-12-13 · destino das saídas

[PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24) sobre
`ab0409d`, main `1795b80`. [Consumo e transferência](docs/project.md#consumo-próprio-e-transferências)
opcionais por produto e mês, com revisão da última diferença, impressão,
CSV e plano V8. V1–V7 legíveis. Sem lançamento no destino nem ajuste
automático da diferença. Contratos físicos ainda exigem entrega faturada.

## 2026-12-13 · perdas e contagens mensais

[PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24) sobre
`337a351`, main `1795b80`. [Histórico por produto](docs/project.md#contagem-física-mensal)
no plano guiado, impressão e CSV. O V7 preserva os meses posteriores à
conferência. V1–V6 continuam legíveis. A contagem é declarada e opcional.
Ainda não há alocação por lote, ajuste contábil ou classificação de outras
saídas. O calendário financeiro continua limitado aos fatos já conferidos.

## 2026-12-13 · disponibilidade física por produto

[PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24) sobre
`0136d09`, main `1795b80`. [Estoque declarado e perdas](docs/project.md#estoque-e-perdas)
opcionais para contratos de exercícios anteriores. O V6 compartilha uma
contagem por produto, exibe a falta na impressão e exporta CSV. Sem
contagem, a disponibilidade fica desconhecida. V1–V5 continuam legíveis.
Não há conciliação de lotes nem histórico mensal das perdas.

## 2026-12-13 · compromissos entre exercícios

[PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24) sobre
`618cf8a`, main `1795b80`. [Transporte de entregas](docs/project.md#entregas-entre-exercícios)
com ou sem saldo financeiro. O V5 preserva origem e entregas anteriores,
separa cobranças novas e exporta volumes por contrato. V1–V4 continuam
legíveis. A disponibilidade do estoque depende de conferência externa.
[Validação](TESTS.md) · [Fila operacional](ROADMAP.md).

## 2026-12-13 · contratos físicos e faturas

[PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24) sobre
`a0414e2`, main `1795b80`. [Conferência opcional por contrato](docs/project.md#entregas-por-contrato)
para entregas já faturadas a preço fixo. O resumo destaca o caixa com
faturas, o CSV identifica as entregas e a cópia V4 preserva os vínculos.
A troca de exercício continua limitada às parcelas financeiras.
[Testes](TESTS.md) · [Fila operacional](ROADMAP.md).

## 2026-12-13 · recebimentos entre safras

[PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24) sobre
`040514d`, base `1795b80`. [Transporte confirmado](docs/project.md#parcelas-entre-exercícios)
em memória ou por arquivo, inclusive para uma safra já planejada. A cópia
V3 mantém a origem e preserva pagamentos ao repetir a importação. V1 e V2
continuam legíveis. O fechamento cobre apenas parcelas de faturas.
[Validação](TESTS.md) · [Próximas entregas](ROADMAP.md).

## 2026-12-13 UTC · recebimentos por fatura

[PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24) sobre
`461d274`, base `1795b80`. [Vendas por fatura](docs/project.md#vendas-por-fatura)
adiciona parcelas, saldo de abertura, pagamentos parciais, atraso por mês
fechado, CSV e cenário com substituição de entradas. Os demais fluxos
permanecem previstos. Não há vínculo bancário, transporte automático de
saldos ou vencimento por dia. A versão continua em 0.17.0.

## 2026-12-12 · auditoria integrada

[PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24), sobre
`3176e02`, main `1795b80`. [Auditoria e limites](docs/auditoria-2026-12-12.md).
O painel oferece 38 categorias de produção em 28 recortes territoriais sem
rede. O plano aceita seis atividades, quatro com referência de produtividade.
A conciliação permite escolher a venda. Café somente físico em BRL. Risco
oferece simulação de preço com cinco entradas e trata o equilíbrio de
orçamentos fixos em base decimal. Dados locais ANP e DERAL fora do pacote.

## 2026-12-12 · plano guiado para avaliação prática

Em `integration/farm-planning` sobre `49a09b3`, o [PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24)
oferece entrada progressiva para quatro atividades. Margem, preço mínimo,
queda de produção e preço, parcelas, investimento, garantia, estoque e
entregas usam o mesmo plano. A [demonstração](docs/usability.md) contém
dados fictícios. Uma linha mensal por atividade para o realizado. Sem
conciliação automática de faturas, margens diárias ou previsão de preço.
O plano e a proposta de financiamento usam um calendário
de 12 meses. Versão 0.17.0 sem publicação.

## 2026-12-12 · caixa de vendas e futuros

Em `integration/farm-planning` sobre `1f13d6c`, o [PR #24](https://github.com/ViniciusNCorazza/agrofinbr/pull/24)
reúne Projeto, Proteção e o CSV de Liquidez. Concilia vendas, elimina pares
internos e compara o efeito mensal dos futuros vendidos de milho e boi.
JSON local reaberto pelo navegador e pela CLI. A reconciliação depende das
declarações do usuário. Não há importação de extratos ou identificação
automática de contratos equivalentes. [Escopo e exemplo](docs/project.md).
Versão 0.17.0 sem publicação.

## 2026-12-12 · fazenda com atividades datadas

Na branch do PR #24 sobre `d7b499e`, Safra e Pecuária geram calendários
mensais em reais. Projeto mostra o efeito antes da confirmação e preserva
dívidas e demais componentes. O relatório e a CLI comparam o caixa com e
sem cada atividade e medem o limite individual de queda nos recebimentos.
O Painel aceita 22 categorias PAM, bovinos e leite. A extensão é sob demanda,
com validação por dimensão. As quatro amostras estáticas continuam as mesmas.

Um orçamento geral não permite atribuir risco a atividades desconhecidas.
Não há autenticação dos arquivos, inferência de recebimentos a partir de
cotações, nem análise intramensal. [Contrato](docs/project.md) e
[escopo regional](docs/regional.md). Versão 0.17.0 sem publicação.

## 2026-12-12 · experiência de uso no rascunho #24

Sobre `64a212d` em `integration/farm-planning`, as 18 páginas compartilham
navegação e estilos. O início reúne busca, oito perguntas e o orçamento
original. Dez páginas alternam tarefas sem descartar os valores. Safra
calcula margem, cenários econômicos, caixa de 12 meses, um pagamento
de crédito e relatório. O JSON datado segue para Projeto por arquivo local.
Os dados e a versão 0.17.0 permanecem iguais. Sem publicação ou merge.

[Comparação medida](docs/usability.md) e [limites dos testes](TESTS.md).
A edição não persiste ao fechar a página. A rota integrada cobre uma
atividade. Operações com mais parcelas ou várias atividades continuam
nas ferramentas completas. A validação em campo permanece aberta.

## 2026-12-11 · candidato em integration/farm-planning

A main conferida é `1795b80`, versão 0.17.0. A [pilha reconciliada](HANDOFF.md)
até `b5c5a26` reúne os PRs #16–#23. O Mercado preserva nível comercial, CSV
nominal integral, referências por unidade e IPCA até novembro de 2026.
Os custos de trigo incluem 15 abas reconciliadas em R$/t. A memória original
de Londrina continua ausente. Investimentos calcula recuperação sustentada
e necessidade de capital após financiamento. Crédito rural PF admite
janelas julho–junho sem misturar estoque e fluxo.

Nesta entrega a [fazenda](docs/project.md) reúne Safra, corte, leite e crédito
datado. O produtor compara uma atividade com a base, mede faltas mensais
e reabre premissas privadas. O [Painel](docs/regional.md) aceita mais oito
culturas via SIDRA. O relatório não guarda a proveniência detalhada das
cotações ou o modelo zootécnico. Hipóteses locais não são séries observadas.
Consulte [TESTS](TESTS.md) para distinguir CI, ambientes e evidência anterior.

## Finalidade e arquitetura

Biblioteca experimental de análise agrofinanceira brasileira, CLI e calculadoras estáticas locais; não é feed em tempo real, recomendação financeira ou análise de crédito certificada. [README.md](README.md) descreve uso e módulos.

| Componente | Localização e responsabilidade |
| --- | --- |
| Pacote Python | src/agrofinbr/ — API, CLI (cli.py, __main__.py), cálculos e adaptadores públicos; Python >=3.10, sem dependência obrigatória. |
| Orçamento e produção | finance, economics, crop, livestock, practical; custos, produtividade, cenários e indicadores. |
| Crédito e caixa | credit, investment, seasonal_credit, debt_schedule, integration, cashflow, budget_io; cronogramas, importação/exportação e insuficiência de caixa. |
| Planejamento e propriedade | planning, machinery, leasing, diagnosis, wholefarm, farm_io; recursos, custos de máquinas, arrendamento e consolidação. |
| Risco e decisão | risk, portfolio, succession, decision, scenarios, hedge; hipóteses explícitas, sem calibração externa garantida. |
| Projetos e estudos | project, study, reporting, cost_reference; arquivos versionados, cenários, custos locais Conab × preços compatíveis e relatórios HTML locais. |
| Mercado e fontes | http, bcb, sidra, regional, market, market_history, market_intelligence, price_profile; contratos de dados, referências e análises históricas. |
| Interface | docs/ — 18 páginas HTML estáticas, JavaScript local, GitHub Pages; docs/market-data/ contém arquivos de histórico e índice. Sem backend de contas ou telemetria. |
| Validação e aquisição | tests/, scripts/, .github/workflows/; testes Python, JavaScript, Chromium, paridade, privacidade, pacote e workflows específicos de dados. |

## Capacidades e decisões verificadas no levantamento

- Base histórica publicada no site conforme documentação: 309.212 observações, 417 séries, 34/63 categorias; 29 sem histórico. Não confundir com um feed atualizado ou cobertura total de fontes. [Mercado](docs/market.md) e [fontes](DATA_SOURCES.md).
- Perfil de preços, correlação em períodos comparáveis, custos regionais importados localmente, filtros, gráficos condicionados à comparabilidade e transferência confirmada de produtividade para Safra; Liquidez recebe contexto sem preencher caixa. O custo econômico Conab não se converte automaticamente em COE/COT/CT ou caixa. [Auditoria Conab](docs/conab-costs-audit.md).
- PR #11 contém correções de integridade SHA-256 do acervo normalizado, limites de leitura, tipos SIDRA/JSON, precisão Fisher, inventário/âncoras/CSP e cobertura de regressão. Dados originais não alterados conforme auditoria. Essas correções foram integradas na main pela cadeia de PRs #11–#13. [Relatório](docs/auditoria-tecnica-2026-12-09.md).
- Decisões vigentes: processamento local; fontes/licenças separadas; nenhuma substituição inventada de ausências; confirmação explícita para aplicar referência; centavos/precisão e paridade por módulo; publicação manual autorizada. [Privacidade](PRIVACY.md), [segurança](SECURITY.md), [publicação](docs/publishing.md).

## Limitações conhecidas

A revisão metodológica independente, os testes em dispositivos físicos e a avaliação com leitores de tela estão pendentes. Há 639 abas Conab em revisão na matriz de 13 arquivos. As referências de leite e os históricos locais de DERAL, B3 e diesel ANP têm condições próprias de uso e cobertura. Consulte a [fila operacional](ROADMAP.md), o [registro das fontes](DATA_SOURCES.md) e a [auditoria dos custos](docs/conab-costs-audit.md).

## Como manter

Atualize este arquivo quando mudar arquitetura, estado, decisões ou limitações; detalhes de fórmula e evidências permanecem nos documentos de domínio. O histórico de alterações é o [CHANGELOG.md](CHANGELOG.md).
