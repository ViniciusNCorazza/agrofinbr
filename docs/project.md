# Projeto integrado de caixa e relatório de crédito

## Safra, leite e reserva da fazenda

1. Em [Safra](safra.html#safra-caixa), confira o calendário, informe o mês
   inicial, caixa, reserva e o eventual custeio. Calcule e salve o **projeto**
   com as dívidas. [Abra o projeto](projeto.html#arquivos) como base.
2. Em [Pecuária](pecuaria.html#pec-caixa), copie um período de leite ou um
   lote, confira os valores, defina os meses e use o mesmo mês inicial.
   Baixe a **atividade datada**. Safra também oferece esta opção separada
   para acrescentar outra lavoura sem copiar outra vez a dívida.
3. Em [Atividades](projeto.html#dated-file), selecione o JSON da atividade.
   Confira a prévia, os 12 meses e as advertências. Um identificador opcional
   diferencia lotes. Confirme a inclusão ou substituição e salve a fazenda.
   Ao trocar o arquivo, a base ou o identificador, confira a prévia de novo.
4. No relatório, compare a contribuição de cada atividade. “Simular limite”
   transfere a queda para Simular vendas com os outros choques zerados.
   Se houver mudanças em curso, confirme a substituição das hipóteses.
   A base permanece intacta.

### Como interpretar

A falta para preservar a reserva é o máximo entre zero e a reserva menos
o menor saldo, incluindo abertura e os 12 fechamentos. Retiramos apenas
os recebimentos e gastos operacionais de uma atividade e recalculamos o
mínimo. O alívio é a falta sem a atividade menos a falta da base. Um
valor positivo indica redução. As dívidas, impostos, despesas externas,
investimentos e demais lançamentos permanecem. Não some os efeitos, pois
o mês crítico pode mudar. Saldo operacional de caixa não mede lucro ou
retorno sobre capital. A comparação não estima correlação nem prevê perdas.

A queda máxima é a maior redução uniforme dos recebimentos daquela atividade
que ainda preserva a reserva. Testamos passos de 0,01 ponto percentual entre
0% e 100%. A cada mês arredondamos o recebimento remanescente ao centavo,
com meio centavo para cima. Despesas, demais recebimentos e datas ficam
fixos. Como só há entradas não negativas, a viabilidade nunca melhora ao
aumentar a queda. Isso permite busca binária. Sem vendas ou com a reserva
já violada na base, o limite não é calculado. Meses sem lançamentos não
proporcionam informação sobre saldos entre as datas. Itens zerados e
componentes fora de `activity` não recebem um limite próprio.

**Exemplo fictício** de 07/2026 a 06/2027. Abertura de R$ 3 mil e reserva
de R$ 1 mil. A safra paga R$ 100 mil nos meses 1 a 5 e recebe R$ 900 mil no
mês 6. O custeio libera R$ 350 mil no mês 1 e cobra R$ 392 mil no mês 12.
O menor saldo é −R$ 147 mil. Para manter a reserva faltam R$ 148 mil.
Acrescentar leite com recebimentos mensais de R$ 80 mil e despesas de
R$ 50 mil eleva o saldo do mês 5 para R$ 3 mil. No limite de 0,50% de
queda no leite, o saldo desse mês é R$ 1 mil. Com 0,51% fica em R$ 960.
O saldo final sem choque é R$ 721 mil. O custo de reposição de um rebanho
ou um investimento só entra se for lançado.

### Arquivo datado e automação

O JSON UTF-8 tem até 4 KiB. É uma lista com `agrofinbr-activity-v1`,
origem (`safra`, `corte`, `leite` ou `leite_detalhado`), moeda `BRL` e
12 listas com mês `AAAA-MM`, recebimentos e despesas. São textos decimais
não negativos, com ponto e duas casas, até R$ 1 trilhão por coluna mensal
incluindo os outros componentes. O período deve coincidir integralmente.
A origem é declarada, sem autenticação. O código é a origem, com sufixo
opcional de até oito letras minúsculas ASCII ou algarismos após sublinhado.
Não use identificadores pessoais. A edição manual posterior do código pode
remover essa indicação. O JSON do projeto mantém o modelo v2 no navegador,
com o calendário em reais. Quantidades físicas e a ficha técnica não são
parte da transferência. O CSV anterior continua relativo, sem datas.

Com o código desta revisão, a CLI aceita o mesmo arquivo. Use uma saída
nova para não truncar o original. Para substituir uma atividade existente,
acrescente `--replace`. Outra opção é `--suffix lote2` para um lote distinto.
Um código financeiro nunca é substituído por esta operação.

```bash
agrofinbr apply-activity safra.json 2026-07 leite.json > fazenda.json
agrofinbr project-report fazenda.json --html > relatorio.html
agrofinbr project-report fazenda.json > indicadores.json
```

A API expõe `apply_activity` e `activity_impacts`. A segunda recebe um
`PeriodReport`. A saída JSON de `project-report` inclui `activity_impacts`
em cada período. Campos de queda sem cálculo são nulos.

### Referências de produto e método conferidas em 2026-12-12

- [Aegro](https://aegro.com.br/) relaciona custos por área ao financeiro.
  [Cotripal](https://www.cotripal.com.br/) reúne cotações, produção e
  recebimento. Isso reforça a distinção entre preço de referência e entrada datada.
- [FINPACK](https://finpack.umn.edu/) apresenta fluxo projetado e estresse
  na análise de crédito. [Oklahoma State University](https://extension.okstate.edu/fact-sheets/developing-a-cash-flow-plan)
  descreve um orçamento por meses. A análise de retirada de uma atividade
  e o limite de recebimentos são cálculos do AgroFinBR, sem endosso externo.
- A [B3](https://www.b3.com.br/pt_br/produtos-e-servicos/negociacao/commodities/)
  distingue contratos de café. Não convertemos a PAM anual em preços de
  contratos ou ajustes diários. As consultas foram a material público.

## Outros caminhos

Para começar com uma única lavoura, calcule os saldos em [Safra](safra.html),
informe o mês inicial e salve o projeto. Use [Abrir ou salvar](projeto.html#arquivos)
para retomar os fluxos e simular vendas. O relatório abre após a importação.
É possível editar cada tarefa ou escolher “Ver tudo”. O JSON não inclui
a ficha produtiva. [Escopo do calendário e do crédito](crop-season.md).

A biblioteca funciona sem dependências obrigatórias.
O arquivo de projeto reúne até seis períodos independentes de 12 meses,
com até 16 componentes de fluxo de caixa por período. Não contém o estado
de cada calculadora econômica, balanços patrimoniais ou contratos completos:
contém todos os lançamentos e premissas usados no planejamento de caixa.

## Da venda ao mês de maior aperto

1. Em [Mercado](mercado.html), confira data, praça, produto, nível e unidade.
   Aplique uma referência nominal compatível na calculadora apenas após revisão.
2. Em [Safra](safra.html#safra-caixa) ou [Pecuária](pecuaria.html#pec-caixa),
   revise o que será efetivamente pago e recebido. Baixe o calendário de cada
   atividade. Guarde os originais e a origem das premissas em local privado.
3. Abra [Projeto](projeto.html), crie a estrutura e confira o mês de início.
   Importe cada CSV como Atividade com código próprio. Confirme a prévia.
   Em Investimentos exporte o cronograma datado e aplique uma só vez.
4. Na [etapa 5](projeto.html#simular), escolha a atividade e compare com a base.
   O relatório inclui também o estresse geral independente. Os dois cenários
   nunca se acumulam. Salve a comparação para reabri-la na etapa 1.
   O botão normal de projeto e o CSV consolidado continuam exportando a base.

O cenário altera somente o componente de escopo `activity` escolhido.
Recebimento ajustado = original × (1 + Δpreço/100) × (1 + Δvolume/100).
Despesa ajustada = original × (1 + Δdespesa/100). Intervalo de −100% a
+1000% com até duas casas. Cada lançamento é arredondado uma vez para
centavos, com empate para cima, antes da soma. O estresse geral mantém
sua precisão histórica de milionésimo até a apresentação. Variações de
volume só representam produtividade com área e fração vendida constantes.
Separe receitas não vinculadas ao produto antes de variar preço ou volume.

O atraso inteiro de 0 a 12 meses desloca apenas recebimentos. Valores
posteriores aparecem com mês e valor, fora do caixa do exercício. Não há
rolagem de dívida, novo aporte, correção monetária ou lançamento automático
no exercício seguinte. A falta para reserva inclui a abertura. Um mês
negativo com parcela merece revisão, sem inferir inadimplência. A ordem
dos pagamentos dentro de um mês pode alterar o pico efetivo.

A contribuição por atividade é o caixa operacional direto em 12 meses.
A margem é essa contribuição dividida pelos recebimentos do período e
fica indefinida sem recebimentos. Compare escalas e custos comuns antes
de interpretar diferenças. Essa análise não mede lucro econômico ou TIR.

O arquivo opcional do navegador tem a forma
`["agrofinbr-comparison-v1", projeto, inicio, [codigo, preco, volume, despesa, atraso]]`.
Os cinco parâmetros são strings. Base e hipóteses são validadas antes de substituir
o projeto. Os resultados são recalculados. Para usar a CLI, salve o projeto
normal. O CSV não carrega a unidade física, os parâmetros anteriores da
calculadora, a fonte da cotação ou uma data absoluta de início.

## Referências de produto consultadas em 2026-12-11

- [Aegro](https://aegro.com.br/) aproxima safra e gestão de custos.
  [Campo Futuro da CNA](https://cnabrasil.org.br/projetos-e-programas/campo-futuro)
  descreve custos de propriedades modais. Daí a separação entre referência
  regional e orçamento efetivo editado pelo produtor.
- [Cotripal](https://www.cotripal.com.br/) oferece cotações e informações
  meteorológicas. A [Scot Consultoria](https://www.scotconsultoria.com.br/)
  acompanha preços pecuários. O fluxo exige conferir a referência antes de
  levar a venda líquida ao calendário do lote.
- [FINPACK, Universidade de Minnesota](https://finpack.umn.edu/) descreve
  projeções mensais e testes de estresse para credores. A
  [Oklahoma State University](https://extension.okstate.edu/fact-sheets/developing-a-cash-flow-plan)
  aborda o calendário de caixa. O Projeto confronta atrasos com parcelas
  datadas e separa recebíveis futuros.
- [AgManager, Kansas State](https://www.agmanager.info/) e
  [CME](https://www.cmegroup.com/education/courses/introduction-to-grains-and-oilseeds)
  tratam de risco de preço. Conciliar volume vendido e protegido por data,
  incluindo fluxo de ajustes, é uma próxima etapa. Uma queda hipotética
  de preço não simula por si só um contrato de hedge.

A pesquisa usou materiais públicos, sem acesso às áreas privadas, pesquisa
com produtores ou inferência de licença para copiar bases.

## Formato versionado

O JSON utiliza exclusivamente arrays de tamanho fixo e strings, evitando
chaves duplicadas, metadados livres e campos pessoais. Limite de 256 KiB.

```text
["agrofinbr-project-v2", [periodo, ...], [referencia_conab, ...]]
periodo = [inicio_YYYY_MM, caixa_inicial, reserva, choque_receitas, choque_custos, [componente, ...]]
componente = [codigo_generico, escopo, [linha_mes_1, ..., linha_mes_12], dividas_apos_horizonte]
linha = [recebimentos, custos_operacionais, impostos_retiradas, investimentos, dividas, aportes]
referencia_conab = ["conab", produto, safra, uf, produtividade_kg_ha, levantamento, data_publicacao]
```

Início de período é YYYY-MM, entre 1900 e 2199; não há transferência
automática do caixa final para outro exercício, nem inflação automática.
Valores monetários são strings decimais com ponto e exatamente duas casas
(até R$ 1e12 por campo mensal); choques são strings de -100.00 a 1000.00.
Códigos genéricos de componentes são letras minúsculas, números e
sublinhados, começando com letra (até 24 caracteres). Cada código é único
dentro de um período. Escopos: activity (recebimentos e custos),
credit (dívidas/aportes), other (impostos/retiradas/investimentos),
general (orçamento inteiro). Valores fora do escopo precisam ser zero.
Não duplique um orçamento inteiro em componentes separados. Transferências
internas devem ser removidas antes da importação. O código único evita
duplicação por substituição do mesmo identificador, não detecta contratos
ou atividades economicamente duplicados com códigos diferentes.

O relatório consolida somas mensais, saldo mínimo, necessidade de caixa,
reserva, cobertura simplificada do serviço da dívida, saldos e estresse,
e compara períodos nominalmente. Não é balanço, DRE, parecer bancário,
score de crédito ou avaliação de garantia. Financiamentos vencendo além
do horizonte não são inferidos a partir de CSV. A V2 permite informar
explicitamente, para cada componente credit/general, a soma nominal
estimada de principal e juros a pagar depois dos 12 meses (string de
centavos ou string vazia quando desconhecida). Zero declarado é distinto
de informação ausente. Atividades e outros custos exigem string vazia.
A soma conhecida é parcial se houver componentes sem informação; não é
saldo devedor atual nem altera o caixa de 12 meses. Mantenha cronogramas
originais e confira compromissos futuros. Arquivos V1 são aceitos e os
valores posteriores ao horizonte são tratados como desconhecidos. Choques incidem sobre as
receitas e despesas de todas as atividades, não modelam risco conjunto.

```bash
agrofinbr project-report projeto.json
agrofinbr project-budget projeto.json 2026-01 > consolidado.csv
```

O relatório JSON é recalculado; o projeto não guarda resultados calculados.
O CSV consolidado pode ser importado na liquidez existente. O arquivo
JSON é privado e deve ser guardado localmente, fora do repositório público.

## Referências públicas via agrobr

A integração usa o contrato documentado de [agrobr conab.safras](https://github.com/bruno-portfolio/agrobr/blob/main/docs/api/conab.md)
e a [documentação de licenças](https://agrobr.dev/docs/licenses/).
Não redistribuímos bases de terceiros nem instalamos agrobr automaticamente.
Em ambiente separado, após conferir os termos da CONAB e do agrobr,
o usuário pode instalar agrobr e executar explicitamente:

```python
from agrobr.sync import conab
df = conab.safras("soja", safra="2025/26", uf="MG", levantamento=12)
cols = ["fonte", "produto", "safra", "uf", "produtividade",
        "levantamento", "data_publicacao"]
out = df.loc[:, cols].copy()
# Converter datas publicadas e levantamentos não nulos para o formato estreito.
out["data_publicacao"] = out["data_publicacao"].astype(str).str[:10]
out["levantamento"] = out["levantamento"].astype("Int64")
out.to_csv("conab-referencia.csv", index=False)
```

`agrofinbr agrobr-conab conab-referencia.csv` valida o arquivo local.
Aceita até 24 registros do levantamento estadual com fonte conab, safra
bienal, UF, produtividade positiva em kg/ha, número de levantamento e
data ISO de publicação. Não aceita linhas de série histórica com
publicação ausente, revisões duplicadas, nacional agregado ou outras fontes.
Não usa o indicador como previsão de produtividade comercializável da
propriedade. Dados podem ser revisados; guarde proveniência e consulte
a publicação original. CEPEA não foi incluído por suas condições de uso
comercial. Testes de contrato usam dados sintéticos; não foi efetuada
uma consulta real via agrobr nesta etapa.

## Interface e relatório imprimível

[Abrir projeto integrado](https://viniciusncorazza.github.io/agrofinbr/projeto.html). Permite inserir componentes manualmente ou ler os CSVs existentes, conferir, substituir por código, excluir, comparar até seis exercícios, salvar/reabrir o JSON e baixar o consolidado. A impressão usa somente os dados confirmados, mostra o exercício selecionado, comparação e referências. O navegador calcula os fluxos em unidades inteiras de 1/1.000.000 BRL, preservando centavos e choques de duas casas percentuais; razões e apresentação usam conversão numérica. O relatório PDF é gerado pelo diálogo de impressão do navegador, não pelo servidor. A CI testa a restauração e a paridade monetária com Python. O arquivo não salva rascunhos não confirmados.

O relatório impresso discrimina os componentes e exibe alertas quando dois fluxos não vazios são idênticos ou quando um orçamento geral está ao lado de outros componentes. São verificações heurísticas, não detecção de fraude ou reconciliação contábil. A interface oferece projeto vazio e exemplo fictício. A CI verifica que a impressão local produz PDF e mantém o detalhamento visível, sem enviar arquivo ao servidor.

### Consulta opcional direta

Com agrobr instalado separadamente, o comando abaixo consulta somente as dimensões públicas selecionadas e produz um CSV pronto para importar no projeto. Não lê nem transmite o JSON de planejamento.

```bash
agrofinbr agrobr-fetch-conab soja 2025/26 MG 12 --csv > conab-referencia.csv
```

Exige uma edição explícita, um único registro estadual compatível, produtividade finita positiva e data de publicação. Não instala dependências automaticamente. A biblioteca opcional pode acessar rede, manter caches ou emitir avisos conforme suas próprias configurações; verifique seus termos e comportamento. O adaptador foi testado com um substituto sintético da interface documentada, não com coleta real. Se a consulta falhar, não inventa valores nem troca de fonte. O CSV local continua disponível sem agrobr instalado.

A evolução V2 preserva leitura de V1: o arquivo antigo tem três campos por componente e nenhuma informação pós-horizonte. Não há necessidade de converter manualmente. A atualização no navegador salva V2. Valores declarados são hipóteses do usuário, não confirmação de dívida contratual. A comparação entre exercícios não soma dívidas futuras de períodos diferentes, pois o mesmo contrato pode aparecer em vários exercícios.

A interface informa o primeiro mês de insuficiência de caixa e quantos meses terminam negativos, separadamente por cenário. O total conhecido após o horizonte aparece com indicação dos componentes sem informação. O navegador mantém centavos exatos mesmo em valores grandes, arredondando somente a exibição. Edições pendentes bloqueiam exportações e troca de projeto/período; aplique ou descarte. Os controles de premissas e componentes são editados separadamente para não perder rascunhos ao confirmar outro formulário. A impressão pelo atalho do navegador ainda pode mostrar o relatório confirmado, mas a advertência permanece visível.

A matriz de regressão compara também 64 projetos sintéticos gerados com semente fixa, nas versões V1 e V2, além de um cenário extremo próximo ao limite de R$ 1 trilhão por lançamento mensal. Não há dados reais nesses testes. Os montantes pós-horizonte são conferidos separadamente.

## Cronograma completo de dívidas

```bash
agrofinbr dated-credit 120000 10 12 12 3 --release-start 2026-01 --disbursement include > cronograma.csv
agrofinbr apply-debt-schedule projeto.json cronograma.csv credito_1 > atualizado.json
```

O CSV tem cabeçalho `mes,servico_divida,financiamentos_aportes`, meses AAAA-MM consecutivos (até 600), números com ponto e duas casas. O primeiro mês relativo coincide com o mês de liberação. A importação substitui um código de crédito em todos os exercícios existentes, que precisam ser consecutivos e não sobrepostos. Não cria períodos, transporta caixa, sobrescreve atividades ou admite liberação futura fora do horizonte. As parcelas posteriores são somadas em cada período como compromissos futuros, sem dupla contagem no caixa. Preserve o cronograma completo separado; o projeto armazena componentes e totais posteriores, não contratos. O arredondamento individual das parcelas pode diferir do ajuste final contratual. Confira os vencimentos reais.

No navegador, a calculadora sazonal exporta o cronograma datado após escolha da liberação e do mês de calendário. O projeto oferece leitura, prévia por exercício e confirmação de substituição. Períodos não consecutivos são rejeitados. A data de calendário e o mês relativo da exportação de 12 meses são entradas independentes; confira a correspondência.

### Financiamento mensal SAC ou Price no mesmo projeto

Em [Investimentos](https://viniciusncorazza.github.io/agrofinbr/investimentos.html), escolha **um** sistema, mês de liberação e inclusão/exclusão do principal na exportação opcional. Recalcule, confira o primeiro/último mês, número de parcelas, soma arredondada e entrada de caixa, então importe o CSV datado no projeto. Não importe os dois sistemas como se fossem contratos simultâneos. Alterar uma premissa invalida o resultado anterior. A exportação é local e usa o mesmo esquema do crédito sazonal.

```bash
agrofinbr dated-financing 24000 1 24 --method SAC --release-start 2026-07 --disbursement include > cronograma-sac.csv
agrofinbr apply-debt-schedule projeto.json cronograma-sac.csv credito_1 > atualizado.json
```

Os números acima são fictícios. A API `financing_dated_schedule_csv(financing_schedule(...), release_start, include_disbursement=True/False)` exporta uma única simulação. Primeiro mês = liberação no início e primeira prestação no fim; não equivale a liberação no final do mês. Prazo até 600 meses, datas 1900–2199, lançamentos até R$ 1 trilhão; arredondamento individual HALF_UP a centavos. O navegador utiliza valores derivados em ponto flutuante, não um motor contratual Decimal; pode haver diferença em fronteiras de arredondamento. O Python preserva a precisão da exportação mesmo sob contexto Decimal reduzido, também no crédito sazonal. Preserve contratos reais e confirme os vencimentos; não há transporte automático de caixa nem cálculo de CET.

## Alternativas completas da propriedade

Use o envelope separado [estudo comparativo](study.md) para combinar até quatro projetos V1/V2 e premissas opcionais de risco e continuidade. O formato do caixa permanece inalterado e os resultados dos módulos não são adicionados automaticamente a ele.
