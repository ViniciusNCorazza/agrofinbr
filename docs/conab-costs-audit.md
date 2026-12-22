# Custos de produção Conab — auditoria de fontes (0.18)

## Identificação das abas de soja

Em 2026-12-15, nova leitura do [XLS de soja da Conab](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/custos-de-producao/arquivos-custo-de-producao/agricolas/serie-historica-custos-soja-1997-a-2026.xls/@@download/file).
SHA-256 `3b8f36e9e444464ddfe218431583ca54035b95b981659e12c4906f2bcbcb8477`.
Com `scripts/normalize_conab_costs.py`, 516 abas, das quais 298 aceitas
localmente em 13 UFs entre abr/1997 e mar/2026, 217 em revisão e um índice.
Sem redistribuição do arquivo ou das séries de custos.

No Paraná há 74 abas aceitas e 27 anos de referência. Dois pares requerem
conferência na fonte, ainda que os custos por hectare e saca conciliem.

- Maio de 2010. Campo Mourão com e sem prefixo OGM no nome da aba tem
  a mesma identificação nos campos normalizados e valores diferentes.
- Março de 2025. As abas de Cascavel e Guarapuava declaram Guarapuava.
  Os valores e a identificação coincidem. Confirmar o município na fonte
  antes de usar a referência de Cascavel.

O [guia](project.md#como-conferir-os-gastos) preserva as quatro opções
com aviso prévio. A contagem de abas não mede praças ou sistemas distintos.

## Oleaginosas no plano guiado

Releitura de 2026-12-15 dos [arquivos agrícolas da Conab](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/custos-de-producao/arquivos-custo-de-producao/agricolas).
Usar `scripts/normalize_conab_costs.py` com os códigos abaixo e autorização
de uso local. As abas aceitas conferem os custos por hectare e por saca de
60 kg. Conferir as condições do sistema, mês e safra antes da comparação.

| Fonte e período aceito | UF | Aceitas | Em revisão | Índices | SHA-256 do original |
| --- | --- | ---: | ---: | ---: | --- |
| canola, mar/2016 a nov/2023 | RS | 9 | 7 | 1 | `306b3cbd6d9de51cea1ca519f7f6f31b30becfeca900372ae7e1a68a64102f92` |
| girassol, mar/2014 a mar/2024 | MT e RS | 21 | 4 | 1 | `df674cef53cab82685662bcde8c93f927e3e9d94ed9c93971054454cfdde0ff1` |
| mamona, mar/2017 a mar/2025 | BA | 9 | 17 | 1 | `9d2958e0761c3ae0cb6f37d4ffcb4cce3fc3ddedb6762f81fb5921cfa4738ba5` |

Na mamona, 14 abas de 50 kg e três sem sistema identificado ficam
retidas. Na canola, a primeira observação da PAM é de 2025. A série de
custos aceita termina antes. A correspondência de cultura não resolve
diferenças de período ou tecnologia.

## Fonte primária

[Custos de produção](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/custos-de-producao/),
[arquivos agrícolas](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/custos-de-producao/arquivos-custo-de-producao/agricolas),
[norma 30.302](https://www.gov.br/conab/pt-br/acesso-a-informacao/institucional/atos-normativos/normas-da-organizacao/operacoes/30-302_norma_metodologia_de_custo_de_producao.pdf/view).
A coleta de 09/12/2026 identificou 46 entradas nas três páginas agrícolas
(20+20+6). Entradas são links de arquivos, não necessariamente culturas
distintas; algumas são edições anteriores da mesma série. Pastas de
milho e pecuária demandam verificação própria.

A execução [48289422840](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48289422840)
passou em 7/7 jobs. Cada planilha foi aberta e todas as abas foram
inspecionadas em modo leitura; o SHA-256 do original é registrado.

| Arquivo | Período declarado no portal | Abas (inclui índice) |
|---|---|---:|
| Soja | 1997–2026 | 516 |
| Milho 1ª safra | 1997–2026 | 255 |
| Milho 2ª safra | 2005–2026 | 264 |
| Café arábica | 2003–2025 | 198 |
| Café conilon | 2007–2025 | 89 |
| Avicultura de corte | 2023–2026 | 13 |
| Total | | 1335 |

Não se deve interpretar 1335 abas como 1335 custos completos.
A auditoria identifica leiautes, cabeçalhos, datas e rótulos candidatos.
Nenhuma planilha de custos foi adicionada ao site nesta rodada.

## Diferenças reais entre formatos

- Séries antigas de soja/milho/café têm colunas R$/ha e R$/60 kg em
  linhas próprias de cabeçalho, data de preços às vezes como serial Excel.
- Formatos intermediários usam células mescladas, com dados e rótulos
  em colunas diferentes. Cabeçalhos visuais não bastam para inferir
  uma coluna numérica correta.
- Formatos recentes têm título técnico, safra e município, tipo de
  relatório, mês/ano, produtividade kg/ha, custo por hectare e saca.
- A própria pasta milho 1ª safra contém aba Carira-SE-2024 cuja
  descrição declara 3ª safra. O índice também registra mudanças de
  safra para municípios. O tipo de safra deve vir do conteúdo da aba,
  nunca ser deduzido somente pelo nome do arquivo.
- Café permanente exige distinguir etapa de cultivo/produção; amostras
  de tecnologia, produtividade e sistemas devem permanecer distintas.
- Avicultura tem custos mensais por UF, componentes diferentes e
  algumas células de texto em colunas esperadas como preço (por exemplo
  a expressão "2023 a 2026"). Não transformar em zero nem preencher.
- O custo econômico de referência não é o desembolso efetivo de uma
  propriedade. Manter custos variáveis, operacionais e totais nas
  definições originais da Conab, sem chamar automaticamente de COE/COT.

## Critérios antes de normalizar e publicar

1. Inventariar os arquivos agrícolas, pecuários e de sociobiodiversidade
   aplicáveis; preservar edições anteriores sem contar duplicatas como
   observações independentes. Revisar a licença dos dados específicos.
2. Para cada leiaute, validar o cabeçalho, o município/UF, a safra
   declarada, o sistema, a produtividade e unidade, o mês/ano dos preços
   e as posições exatas dos componentes. Guardar origem, aba, célula
   e hash. Excluir índices da contagem de observações.
3. Preservar todos os valores observados, inclusive zeros legítimos em
   componentes. Ausência, texto em campo numérico e divergência entre
   totais devem gerar revisão explícita, não estimativa.
4. Validar custo por hectare e unidade de venda com produtividade
   publicada e tolerância explicada pela precisão da planilha. Não
   converter custo com produtividade presumida.
5. Só cruzar custos e preços quando unidade, localidade, produto,
   período, nível comercial e interpretação econômica sejam compatíveis.
   Se houver referência de preço estadual e custo municipal, apresentar
   como cenário explicitamente distinto, não margem histórica observada.
6. Não publicar custos não validados nem afirmar cobertura integral
   a partir dos seis arquivos iniciais. A próxima etapa é construir
   normalizadores por leiaute e produzir relatório de aceitos/rejeitados
   para todas as abas, seguido de revisão humana dos casos ambíguos.

## Execução local e auditoria reproduzível

`python -m pip install xlrd==2.0.2 openpyxl==3.1.5` em ambiente separado;
`python scripts/inspect_conab_costs.py catalog` ou escolha `soja`,
`milho1`, `milho2`, `arabica`, `conilon`, `frango`.
A biblioteca principal continua sem dependências obrigatórias.
O script não grava, publica ou redistribui os dados.


## Normalização local: resultados de 09/12/2026

Foi criado `scripts/normalize_conab_costs.py`, com leitura dos seis arquivos
originais e relatório de aceitação/revisão para todas as abas. A primeira
[execução, 48292371579](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48292371579)
validou 503 abas, encaminhou 826 à revisão e identificou seis índices.
A segunda [execução, 48292720930](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48292720930)
revalidou os mesmos hashes, após tratamento dos leiautes intermediários
e variantes legadas conferidas nas planilhas.

| Arquivo | Aceitas localmente | Revisão | Índice |
|---|---:|---:|---:|
| Soja | 275 | 240 | 1 |
| Milho 1ª safra (nome do arquivo) | 161 | 93 | 1 |
| Milho 2ª safra (nome do arquivo) | 184 | 79 | 1 |
| Café arábica | 83 | 114 | 1 |
| Café conilon | 53 | 35 | 1 |
| Avicultura de corte | 0 | 12 | 1 |
| Total | 756 | 573 | 6 |

Cada aba aceita contém seis valores originais de resumo (custos variável,
operacional e total, por hectare e por saca de 60 kg), produtividade,
município/UF, safra declarada, sistema técnico, mês de referência,
etapa de cultivo quando exigida, origem, hash e células. Não confundir
756 abas com 756 séries contínuas, nem com custos efetivamente incorridos
por produtores específicos. Doze registros pertencem a grupos de possíveis
duplicidades internas; permanecem separados. Não foi validada ainda a
deduplicação semântica entre diferentes edições ou arquivos.

A tolerância do confronto entre custos por hectare e por saca é de
R$ 0,02 por saca mais R$ 0,01 por hectare convertido pela produtividade.
Essa é uma regra conservadora de triagem do projeto, não uma tolerância
oficial da Conab. Mantêm-se os números originais, sem corrigir totais
nem ajustar dados discrepantes. Os rótulos seguem a
[metodologia Conab](https://www.gov.br/conab/pt-br/acesso-a-informacao/institucional/atos-normativos/normas-da-organizacao/operacoes/30-302_norma_metodologia_de_custo_de_producao.pdf/view),
sem equivalência automática com COE/COT.

Em determinados relatórios intermediários de 13 ou mais colunas, a
produtividade é escrita como um valor em kg em uma célula separada
(por exemplo, o leiaute Resumo identificado na auditoria de soja, milho
e café). O normalizador exige o título Resumo, o ciclo, a indicação
Ex-Ant/Ex-Post e as colunas monetárias explicitamente por hectare e por
60 kg. Só aceita a interpretação kg/ha se os três níveis de custo
publicados forem reconciliáveis com a quantidade original.
O campo productivity_unit_as_written preserva kg, e productivity_basis
distingue a base por hectare verificada pela reconciliação da declaração
explícita. Não se calcula produtividade faltante a partir dos custos.
O manual oficial de levantamento confirma a estrutura de comparação
entre R$/ha e R$/60 kg; essa interpretação do leiaute é documentada,
não representa uma alteração da célula de origem.

Também foram admitidos formatos explícitos de município/UF com barra,
parênteses, espaço ou travessão, médias identificadas em faixas de
produtividade e etapa declarada no título técnico. Localidades com
abrangência regional ambígua, unidades não comprovadas, datas
indeterminadas, custo textual e valores incompatíveis continuam em
revisão. As 12 abas de avicultura ainda exigem um leitor mensal próprio.
O relatório registra o primeiro bloqueador por aba; resolver um
bloqueador pode revelar outros. Nenhum valor faltante é preenchido.

### Como gerar um arquivo de trabalho local

Em uma cópia do repositório, com o ambiente opcional de leitura instalado:

```bash
python -m pip install xlrd==2.0.2 openpyxl==3.1.5
python scripts/normalize_conab_costs.py soja --output conab-soja-local.json --confirm-local-use
```

As opções são soja, milho1, milho2, arabica, conilon e frango. A saída
JSON é gerada somente com uma confirmação explícita de uso local e
um caminho inexistente. A execução sem output imprime apenas o resumo
e as disposições de abas. Não adicionar esses arquivos ao repositório,
não publicar no site e não incluir no pacote PyPI antes da revisão
das condições de redistribuição. Os seis valores por aba são estimativas
de referência, não novas cotações de mercado. A importação na interface
e o cruzamento financeiro continuam etapas distintas, ainda pendentes.


## Quarta revisão: cobertura ampliada e painel de referências locais

### Cobertura validada

A [auditoria de normalização 48293567301](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48293567301)
inclui seis novos arquivos oficiais identificados no catálogo da Conab:
trigo, sorgo, aveia, cevada, canola e girassol. A revisão torna mais estrita
a identificação do sistema produtivo, da localidade e da variedade de café;
também admite algumas variantes explícitas de unidade e tecnologia legadas.
Não se relaxou a tolerância de reconciliação de custos.

| Arquivo | Aceitas | Revisão | Índice |
|---|---:|---:|---:|
| Soja | 268 | 247 | 1 |
| Milho 1ª safra | 160 | 94 | 1 |
| Milho 2ª safra | 182 | 81 | 1 |
| Café arábica | 82 | 115 | 1 |
| Café conilon | 56 | 32 | 1 |
| Avicultura | 0 | 12 | 1 |
| Trigo | 151 | 98 | 1 |
| Sorgo | 28 | 25 | 1 |
| Aveia | 9 | 3 | 1 |
| Cevada | 14 | 10 | 1 |
| Canola | 9 | 7 | 1 |
| Girassol | 19 | 6 | 1 |
| Total | 978 | 730 | 12 |

Os seis arquivos anteriores agora somam 748 aceitos, 581 em revisão
e seis índices. Portanto oito registros líquidos retornaram à revisão,
apesar de algumas variantes recuperadas. Os seis novos somam 230 aceitos,
149 em revisão e seis índices. Não confundir 978 referências com séries
históricas independentes ou 978 propriedades. Doze registros anteriores
continuam sinalizados como possíveis duplicidades. As diferenças entre
edições e arquivos não foram deduplicadas automaticamente.

A [auditoria ampliada 48293359036](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48293359036)
abriu as 46 edições agrícolas e 37 edições de sociobiodiversidade
listadas pelo portal, com 3.267 e 1.851 abas respectivamente (5.118 no
total, incluindo índices e edições sobrepostas). Isso é inventário e
inspeção de leiaute, não normalização das 5.118 abas. A pasta pecuária
geral retornou sem arquivos; quatro jobs de descoberta falharam
explicitamente. A fonte avícola já conhecida continua acessível.
Não se afirma cobertura integral da Conab: há pastas/arquivos de
produtos que precisam de aquisição dirigida, e outras unidades de venda
que demandam normalizadores próprios.

### Uso no navegador

A página custos.html inclui um painel de referência regional. Gere os
relatórios locais como descrito anteriormente (inclusive as opções trigo,
sorgo, aveia, cevada, canola e girassol). Selecione os JSON em conjunto.
O navegador valida contagens, chaves de origem/aba, campos obrigatórios,
unidades, datas e reconciliação dos custos. Não autentica o arquivo nem
o conteúdo do hash informado; importa somente as referências classificadas
como aceitas pelo normalizador. Limites: 20 arquivos, 16 MiB por relatório,
32 MiB no conjunto e 5.000 referências. Não há rede ou armazenamento
persistente na página.

Filtros: produto/arquivo, UF, município, safra declarada, texto de
tecnologia, intervalo de produtividade e de meses. A tabela é paginada
em 50 linhas. O gráfico só é exibido quando existem ao menos dois meses
em um grupo comparável (mesmos produto/arquivo, município/UF, tipo de
safra, produtividade, descrição técnica, cultura, etapa, base e tipo de
relatório). Cada ponto é uma observação nominal, sem interpolação,
média de duplicações ou mistura de unidades. Um gráfico vazio fica oculto.

A comparação de preços exige um JSON de mercado local com preço mensal
nominal ao produtor em BRL/sc60kg, mesmo produto, município/UF explícito
e mês de referência. Não converte unidades nem aceita preço estadual
como municipal. A qualidade e a safra de comercialização não são campos
da série de mercado, portanto o usuário deve confirmar sua compatibilidade
antes de ver a diferença entre preço e os custos. Não é margem histórica
realizada. Não há novas cotações embutidas no site.

O cenário de safra usa área explicitamente informada, produtividade e
custos por hectare da referência escolhida e preço informado ou
selecionado após confirmação. A receita é área × produtividade kg/ha ÷ 60
× preço por saca. Resultados são condicionais e econômicos; não são
fluxo de caixa. A cobertura da dívida usa caixa disponível para serviço
da dívida e serviço de dívida informados separadamente, com denominador
zero ocultando o índice. Não usa lucro econômico como caixa nem trata
custo operacional Conab como COE. Links para Safra, Liquidez e Propriedade
apoiam a conferência e transferência manual. A integração automática
entre essas páginas permanece pendente.

A [validação 48294287130](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48294287130)
gerou relatórios dos 12 arquivos em diretórios temporários do CI, verificou
a leitura pelo modelo JavaScript e eliminou as cópias locais. Os 12 jobs
passaram e preservaram as contagens acima. Testes sintéticos de filtro,
coorte, cotação, cenário e cobertura de dívida também passaram. O primeiro
teste Chromium completo das novas interações falhou por colisão de nome
de variável de teste (não por cálculo); corrigida no commit 8960ab0,
com checagem de sintaxe antecipada no a1cd5cb. A nova execução precisa
ser confirmada antes de integrar. Nenhum custo foi redistribuído e
nenhum pacote foi publicado.


## Quinta revisão: integração validada e transferência de referências

O [PR #7](https://github.com/ViniciusNCorazza/agrofinbr/pull/7) foi integrado
à main no commit e7040a8 após aprovação de navegador, testes unitários,
privacidade e distribuição. Isso inclui o perfil histórico, correlações
e painel regional, sem mudar a versão do pacote ou publicar custos.

### Fontes e formatos legados

A [nova auditoria 48295318823](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48295318823)
resolveu a descoberta de pecuária por meio das quatro páginas específicas
do portal, em vez da pasta geral vazia. As quatro partições agrícolas
passaram: 48 arquivos e 3.786 abas, incluindo os dois arquivos de milho
da subpasta. As quatro partições pecuárias passaram: 18 arquivos e 503 abas,
distribuídos em 3 edições de avicultura, 12 de leite, 1 de caprinos/ovinos
e 2 de suínos. Isso inclui índices e edições anteriores, não custos
normalizados ou propriedades distintas. A reauditoria da sociobiodiversidade
é separada; a execução anterior aprovou 37 edições e 1.851 abas.

Há diferenças de unidade: as abas avícolas 2020–2022 apresentam
explicitamente R$/frango, enquanto o arquivo 2023–2026 não apresenta
um cabeçalho explícito R$/unidade reconhecido pela auditoria. Não se
presume R$/kg a partir da magnitude ou de outro arquivo. Os históricos
leiteiros apresentam R$/ano e R$/L; os de suínos incluem referências
por animal de pesos distintos. São necessários leitores separados
e documentação da unidade e metodologia. Nenhum desses custos foi
normalizado nesta revisão.

A normalização agrícola foi refinada para aceitar datas textuais com
ano de dois dígitos somente se o ano completo for único no intervalo
de dois anos para cada lado da safra declarada de quatro dígitos.
A data deve ser válida e não futura. Cabeçalhos de safra/local repetidos
com texto normalizado idêntico não são considerados conflito; todos
os endereços de células repetidas são preservados. Cabeçalhos
divergentes, localidades sem UF declarada, regiões sem município
comprovado, valores não numéricos e discrepâncias de custo por unidade
continuam em revisão. A tolerância monetária não foi alterada.

A [execução 48295907233](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48295907233)
aprovou os 12 arquivos e seus relatórios locais através do modelo JS:
984 aceitos, 724 em revisão, 12 índices, 1.720 abas. Seis referências
foram recuperadas em relação à quarta revisão: soja 269 (antes 268),
milho 2ª safra 187 (antes 182). Os demais números permanecem iguais.
Nos seis arquivos originais são 754 aceitos, 575 em revisão, seis índices.
Não se alterou nenhum custo original.

### Transferência entre Custos, Safra e Liquidez

Na página Custos, selecione uma referência local e use "Salvar referência
individual (JSON)". O arquivo conserva os seis valores monetários e
produtividade como strings decimais originais, identidade da fonte,
hash declarado, aba, células monetárias e metadados selecionados.
Não leva área, preço escolhido pelo usuário, caixa, dívida ou campos
desconhecidos do arquivo de entrada. O navegador não autentica o hash
nem prova a origem da planilha; o arquivo é para uso local.

As páginas Safra e Liquidez aceitam somente um relatório individual,
até 32 KiB, revalidado pelo mesmo modelo de Custos. A Safra mostra a
referência separadamente. Mediante confirmação de que produtividade,
perdas, autoconsumo, qualidade e unidade são compatíveis com a quantidade
vendável, preenche **apenas** o campo de produtividade. A conversão de
kg/ha para sc60kg/ha ou t/ha usa até seis casas decimais, com prévia
e confirmação renovada se a unidade mudar. Preço, área, COE e acréscimos
de COT/CT não são alterados. Liquidez exibe a referência como contexto,
sem preencher nenhum valor de caixa, dívida ou reserva. O arquivo não
é incorporado ao JSON do projeto, e a referência permanece na memória
da página até limpar ou fechar. Não há transmissão ou persistência
automática.

O [teste 48295635780](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48295635780)
confirmou roundtrip das strings originais, paridade dos três parsers
e exclusão de campos desconhecidos. O [teste Chromium 48295686955](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48295686955)
confirmou o download e a reimportação reais, a alteração exclusiva
de produtividade após confirmação, a preservação integral do caixa
e a rejeição de arquivos inválidos; as 90 verificações responsivas
também passaram. Fixtures sintéticas existem apenas nos testes,
não na base de mercado. As alterações desta quinta revisão permanecem
em branch separada até checks finais e revisão. Não houve publicação
PyPI nem redistribuição pública de custos.


## Sexta revisão: classificação integral da quarentena e variantes explícitas (09/12/2026)

A leitura dos 12 logs da [execução 48295907233](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48295907233) confirmou os motivos primários das 724 abas em revisão, sem alterar os dados:

| Motivo | Abas |
|---|---:|
| Inconsistência unidade: variável / operacional / total | 224 / 61 / 19 |
| Custo não numérico | 160 |
| Localidade não verificada / ausente | 55 / 31 |
| Etapa do café não declarada | 47 |
| Colunas de custo não verificadas | 44 |
| Sistema técnico ausente | 35 |
| Produtividade ambígua | 15 |
| Leiaute pecuário não normalizado | 12 |
| Total ausente ou repetido | 11 |
| Safra ambígua | 7 |
| Cultura incompatível | 2 |
| Tipo de relatório ausente | 1 |
| Total | 724 |

Um motivo primário por aba, não contagem de todos os erros. Os 304 erros de reconciliação não justificam aumentar a tolerância. Custos não numéricos não viram zero.

No [log de inspeção milho2](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48289422840/job/148252664307), o SHA-256 do arquivo é o mesmo do log de normalização [milho2](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48295907233/job/148275109612). A aba Francisco Beltrão-PR-2019 declara "SEGUNDA SAFRA - 2019/2019"; P. do Leste-MT-1998 declara "CUSTO DE PRODUÇÃO EFETIVO". São rótulos explícitos, antes rejeitados pelo reconhecimento de metadados. O novo leitor reconhece também primeira/terceira por extenso e preserva o texto original, sem assumir que a safra é a do nome do arquivo. Custo efetivo permanece distinto do estimado; o título sozinho não comprova sistema produtivo. Identidade de candidatos a duplicidade inclui o tipo de relatório, em alinhamento com os grupos do painel. Não há deduplicação automática.

Para as abas com erro em banda/célula, camada ausente/repetida ou reconciliação, o relatório local inclui review_details com endereços/linhas, tipo de célula e, quando aplicável, residual assinado em R$/sc60kg e tolerância aplicada. Mantém status review; não gera referência utilizável, não muda a tolerância nem imprime valores adicionais nos logs. Cabeçalho com produtividade em "ha" sem kg, região sem município comprovado, ausência de etapa ou custos não reconciliados continuam exigindo revisão.

Os testes sintéticos cobrem aceitação de variantes e rejeições; a nova execução dos 12 arquivos deve comparar hashes, disposições, contagens e leitura JS. Não declarar novos números antes da evidência. Nenhuma planilha ou custo adicional foi publicado.


## Sétima revisão: validação real e diagnóstico de múltiplos erros

A [execução 48310134630](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48310134630), commit 75a7c8c, concluiu 12/12 jobs, inclusive leitura pelo modelo JavaScript. Os SHA-256 dos 12 arquivos coincidem com 48295907233. Total: 985 aceitas localmente, 723 em revisão e 12 índices (1.720 abas). Milho2: 188 aceitas e 75 revisões; as contagens dos outros arquivos permanecem iguais. No [job milho2](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48310134630/job/148324796763), P. do Leste-MT-1998 passou a accepted_local; Assis Chateaubriand-PR-2019 passou de ambiguous_harvest a missing_technical_system e Francisco Beltrão-PR-2019 a inconsistent_unit_variavel, ambas ainda em revisão. Os motivos primários agora incluem 305 inconsistências de unidade (225 variável, 61 operacional, 19 total) e 160 custos não numéricos.

Na [auditoria de catálogo](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48295318823/job/148273065386), o arquivo trigo possui o mesmo hash da normalização e 34 ocorrências de "(R$/T)". São ocorrências de cabeçalho, não número de abas aceitas. A normalização existente é para R$/ha e R$/sc60kg; não confundir tonelada, massa não declarada e saca. Nos logs agrícolas os títulos de custo por 60 kg observados são CUSTO / 60KG, CUSTO / 60 KG e CUSTO / SACO (JUTA) - 60 KG, além do R$/60 kg legado. O teste anterior de sufixo poderia confundir 160 kg ou 260 kg com 60 kg; agora há correspondência exata das formas verificadas, preservando a regra de massa de saca explicitamente declarada em outro cabeçalho. Outros formatos ficam em revisão.

Quando cabeçalhos e metadados permitem localizar colunas, o leitor analisa as duas bandas monetárias de todas as três camadas independentemente. Conserva o primeiro motivo histórico, acrescenta review_issues no JSON local com coordenadas e residual quando aplicável, e verifica ordem das camadas quando todos os valores são numéricos. Se qualquer falha ocorrer, não emite costs aceitos. Quando o cabeçalho não é reconhecido, registra coordenadas e categorias de unidade, sem conversão. O log COST_REVIEW_DIAGNOSTICS contém somente contagens por motivo, camada, unidade, presença de cabeçalho não verificado e quantidade de abas com múltiplos problemas; contagens de ocorrências podem exceder o número de abas e não abrangem erros de camadas cujos metadados não foram validados. Não imprime valores monetários, residual ou conteúdo das células.

Os novos testes são sintéticos; nova execução dos 12 arquivos e verificação JS necessárias para confirmar manutenção das disposições. Nenhuma tolerância, custo original, base pública ou versão foi alterada. Próxima análise: usar os agregados e os relatórios temporários para distinguir as causas das divergências; desenvolver contrato de unidade diferente em etapa própria, com metadados e reconciliação independentes.


## Oitava revisão: produtividade explícita e custo nativo por tonelada

A [execução 48311126633](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48311126633), commit 5b2c027, passou nos 12 jobs, com os mesmos SHA-256 e contagens 985/723/12. Foram registradas 316 abas com diagnóstico de camadas e 253 com múltiplos erros. Ocorrências de inconsistência: 225 variável, 254 operacional, 257 total (736); 19 camadas totais ausentes/repetidas. São ocorrências e não novas abas. No [trigo](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48311126633/job/148328265685), 30 abas rejeitadas por cabeçalho apresentam R$/t e 22 apresentam saca de massa não declarada, com sobreposição possível. Não contar as 34 ocorrências de cabeçalho do catálogo como 34 referências.

Os 160 motivos non_numeric_cost não aparecem nos contadores de erros das bandas monetárias (unit_occurrences vazios). Inspeção histórica com hashes correspondentes mostra produtividade explicitamente escrita em célula distinta: [soja](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48289422840/job/148252664720), [arábica](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48289422840/job/148252665235) e [milho2](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48289422840/job/148252664307). Exemplos: rótulo Produtividade em B7, texto com quantidade e kg/ha em D7, Ex-Ant em L7. O leitor passa a aceitar essa declaração explícita, preserva célula/unidade, exige ausência de outro valor concorrente na linha (exceto Ex-Ant/Ex-Post) e continua proibindo texto numérico nas células monetárias. Erro de leitura de produtividade tem motivo próprio. Não atribuir todos os 160 casos a essa causa sem a execução real.

O comando local opcional `python scripts/normalize_conab_costs.py trigo --output report.json --tonne-output native-tonne.json --confirm-local-use` mantém o relatório de sacas e gera um sidecar com schema agrofinbr-conab-native-tonne-v1, disposições de todas as abas e custos originais R$/ha e R$/t somente nas aceitas. Exige cabeçalho inequívoco de tonelada sem coluna monetária concorrente, kg/ha ou t/ha declarado, todos os metadados e camadas, sem inferir unidade nem converter custo para saca. Produtividade em t/ha é convertida exatamente para kg/ha (1 t = 1.000 kg); valores monetários permanecem nas unidades publicadas. Critério nativo: diferença absoluta de custo/ha dividido por toneladas/ha e custo/t até R$0,02/t mais R$0,01/ha convertido em R$/t; ordem das camadas preservada. A tolerância de saca não muda. O verificador separado usa Fraction com aritmética racional exata, valida identidade do arquivo, contagens, disposições, ausência de mistura e reconciliação, sem reutilizar o algoritmo Decimal. Comando: `python scripts/check_conab_tonne_report.py report.json native-tonne.json`.

Sidecar não é importável no painel atual, não entra na contagem aceita de sacas e não é publicado. Os 12 jobs devem testar os dois relatórios temporários e eliminá-los. Nenhuma nova referência real está confirmada até consultar a nova execução.


## Nona revisão: resultados parciais e confiabilidade dos validadores

A [execução 48311864051](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48311864051), commit 76e24d1, aprovou dez jobs com hashes iguais à baseline. Soja 298 (+29), milho1 191 (+31), trigo 163 (+12), arábica 85 (+3), conilon 61 (+5), sorgo 32 (+4); aveia, canola, cevada e frango mantiveram suas contagens. Total parcial 862 aceitas versus 778 nas mesmas dez fontes (+84), 558 revisões e 10 índices. Os jobs milho2 e girassol falharam no download com URLError/ENETUNREACH, sem resultado novo. Não extrapolar nem somar resultados de revisões diferentes. Trigo nativo: 30 revisões (29 unverified_cost_columns, uma missing_location), zero aceitas, verificador independente passou no relatório. Não há dados R$/t prontos para o navegador.

O leitor de arquivos oficiais agora tenta até três vezes apenas em erros transitórios de transporte selecionados (inclui ENETUNREACH), HTTP 502/503/504 sem Retry-After e DNS temporário; pausa de 1/2 segundos. Não repete 403/404/429, limites explícitos ou payloads inválidos; esgotamento continua erro, sem substituição ou dados presumidos. Logs distinguem retentativa e falha final sem imprimir corpo/valores. Testes sintéticos cobrem essas condições. A rodada também aprimora o diagnóstico do teste de processo Chromium e amplia teclado/contraste a todas as páginas conforme TESTS.md. Os resultados do novo HEAD ainda precisam ser consultados. Nenhuma redistribuição de custos, alteração de tolerância, versão ou merge.


## Décima revisão: baseline completa após correção de disponibilidade

[48312919166](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48312919166), HEAD 443a34a: 12/12 jobs success, hashes originais iguais. 1.086 aceitas, 622 revisões, 12 índices; ganho de 101 sobre 985. Milho2 203 (+15), girassol 21 (+2), as outras dez fontes reproduziram a melhoria de +84. Motivos primários de reconciliação: 247 variável, 65 operacional, 20 total (332). Ocorrências por camada: 247, 278 e 280 (805); não confundir com abas. Produtividade não numérica: 31. Trigo nativo: 30 revisões, zero aceitas. Não houve nova transformação de custos na etapa transversal seguinte.


## Revisão de apresentação dos pontos de custo

Mantém o grupo comparável, os meses reais, a unidade selecionada e cada observação original, sem criar série contínua. Variável: círculo azul; operacional: quadrado ocre; total: losango verde. A legenda reproduz as formas e cores reais, e a ordem de desenho dos símbolos maiores para menores ajuda a distinguir camadas com custo igual. A tabela acessível, 50 referências por página, lista mês, safra, aba, origem (hash abreviado, completo no título) e strings decimais originais por camada com célula; alternar a unidade recomeça a paginação. Quando não houver pelo menos dois meses comparáveis, ocultar gráfico/tabela; ao limpar ou remover seleção, limpar os resultados. Critérios e valores da normalização não mudaram. Testes sintéticos verificam duas referências e grupo de 51, formas, células, unidade, páginas e ausência. A aprovação depende do novo CI.

## Ampliação controlada — mamona (10/12/2026)

O [log da auditoria oficial de catálogo de 09/12](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48295318823/job/148273065757) abriu o [arquivo de mamona 2008–2025](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/custos-de-producao/arquivos-custo-de-producao/agricolas/serie-historica-custos-mamona-2008-a-2025.xlsx/view), SHA-256 `9d2958e0761c3ae0cb6f37d4ffcb4cce3fc3ddedb6762f81fb5921cfa4738ba5`, 27 abas. Identificou 12 ocorrências de cabeçalho explicitamente por 60 kg (3 R$/60 KG + 1 CUSTO / 60KG + 4 CUSTO / 60 KG + 4 CUSTO / SACO (JUTA) - 60 KG) e 14 de R$/50 KG. Ocorrências não equivalem a referências reconciliadas ou abas aceitas. Há 26 rótulos de custo variável, 26 operacional e 23 total. Nova leitura restrita à unidade explícita de 60 kg e R$/ha, sem coluna concorrente no cabeçalho; 50 kg, massa indefinida, divergências, unidade não comprovada ou metadados faltantes permanecem review. Não converter monetariamente custos de 50 kg nem deduzir produtividade ou preço. A classificação diagnóstica `sc50kg` não habilita aceitação dessa unidade. Aumentada a matriz de normalização local para 13 fontes; Custos/Safra/Liquidez e o leitor Python passam a reconhecer mamona. Não há mapeamento automático para uma série de preços. Nenhuma redistribuição ou publicação de planilha; novas contagens serão registradas somente após execução real e verificação de hash/disposições. Baseline 1.086/622/12 permanece a última contagem confirmada.

O primeiro CI de `5f546e3` ([unitários](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48535073580), Python 3.12: 371 testes, uma falha; [normalização](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48535062655) interrompida no teste sintético anterior à leitura real) detectou expectativa antiga `other_cost_unit` para `CUSTO / 50 kg`. A classificação diagnóstica intencional agora é `sc50kg`; ajustada a expectativa e acrescentada variante `R$/50 KG`, mantendo assertions de status review, motivo unverified_cost_columns, coordenada e ausência de costs. Nenhum critério de aceitação mudou. CI do commit corretivo pendente.

## Leite estadual

Consulta de 2026-12-10. As 12 edições do [catálogo oficial](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/custos-de-producao/arquivos-custo-de-producao/pecuarios/bovinocultura-de-leite/bovinocultura-de-leite) totalizam 222 abas. O leitor específico reconhece 168 layouts de custo estimado, 11 índices e mantém outras 43 abas em revisão (20 produto/método, 12 cabeçalhos, 10 localidade, 1 mês). O relatório local preserva município, UF, mês de referência, litros/dia e células das três camadas originais de custo. A coluna anual se refere à atividade e a unitária ao leite. Comprovar o rateio, a duração da produção e o sistema declarado no índice antes de qualquer reconciliação. Nenhuma referência foi aceita ou transferida. Executar `python scripts/inspect_conab_dairy.py ARQUIVO.xls` com xlrd. A opção `--output` grava os valores somente em um novo arquivo local.

| Arquivo oficial | Abas | SHA-256 |
| --- | ---: | --- |
| serie_historica_leite_ce_2015-2025.xls | 12 | `a6fc8e8e5dd13aa3627bcaa03bdfaa66e832efcea505986fcfc15f81d78f6cda` |
| serie_historica_leite_go_2014-2025.xls | 13 | `19cee0c71cfb5163d106241f532f1c4bfe3b5a8bfb32aeb75176565b61015bcd` |
| serie_historica_leite_ma_2024-2025.xls | 3 | `59d8967b4feccf69a365edb3c4b3dc3e4622fd1a9bc7ba81d8e5d2b3c40ed600` |
| serie_historica_leite_mg_2014-2025-1.xls | 74 | `fb96f4f31f80c70384a824197444eb9baad51e9cbd3aa9bd4cd7251b11bf7039` |
| serie_historica_leite_pa_2024-2025.xls | 3 | `7628c0e9540b071b2c63af552dcf393be3cfd651d0c30d9cbe9763b856de51a6` |
| serie_historica_leite_pe_2023-2025.xls | 4 | `234ffb2fa7e7b57ceba443731db086ccefae9182eb53e4b9958831f9755a395b` |
| serie_historica_leite_pr_2018-2025.xls | 20 | `c8acd61fbb8e483c772b6f5d6ffff87a5b1f10d36b0120b767dd739e896f6521` |
| serie_historica_leite_rn_2015-2018.xls | 4 | `6fa050b73db5b1a782dc94f2ce6558a0d60709a1e6e1ede0e3be8380c9afa2cc` |
| serie_historica_leite_ro_2014-2025.xls | 13 | `e9fcdcb4e3db376a7c71511ef8467e9a0aae8da27d7161032432806e6aa751f1` |
| serie_historica_leite_rs_2014-2025.xls | 37 | `c4d8c8c7398e4da3a5f3bd05d5b552de496047b7b1b04c673770bad795bc8fc4` |
| serie_historica_leite_sc_2014-2025.xls | 13 | `68494d3b0e6fd8abfb13fee983c35e31846f7017d3e82b5b6bfe5030585197a4` |
| serie_historica_leite_sp_2014-2025.xls | 26 | `03c0b4adc51adfa251d1d0fedaecdc3307b78b7ac4409d8bbc0ac0dcd39599b2` |

Em separado, a [matriz Conab](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48535273330) do commit `0d65183` registrou 1.095 aceitas localmente, 639 em revisão e 13 índices. Mamona contribuiu com 9/17/1 nas mesmas categorias. O diagnóstico leiteiro acima constitui outro recorte.

### Identidade das abas de leite em 2026-12-13

O auditor reprocessou as doze edições acima com os mesmos hashes. Nas
222 abas há 11 índices, 187 conciliações numéricas e 24 outras pendências.
Os alertas de identidade são uma dimensão separada. Podem ocorrer juntos
e não autorizam nenhuma importação de custo para o plano.

| Evidência | Tratamento |
|---|---|
| SP, Itapetininga e Cunha de 2024 | O índice separa os municípios nas linhas 13 e 14. A4 indica Cunha nas duas abas. As 55 linhas extraídas nas colunas A a C coincidem, incluindo mês e valores. Sinalizar as duas e não atribuir o perfil pelo índice. |
| PR, Francisco Beltrão de 2023 | A3 indica 2024, A4 Marechal Cândido Rondon e a linha 6 não traz o mês esperado. Conservar os dois conflitos mesmo quando a data impede a leitura dos custos. |
| PR, Marechal Cândido Rondon de 2020 a 2022 | A4 traz o qualificador “Familiar”. Mantê-lo como pendência de identificação, sem deduzir o perfil pelo sufixo. |
| MG, Muriaé de 2025 | A1 contém a UF em vez do título do método. Manter a rejeição. |

Os alertas ficam em `identity_flags` e os totais por tipo em
`identity_alerts`. A repetição de município, UF e mês aciona revisão
mesmo com valores diferentes. A marca de duplicação exige ainda igualdade
dos valores extraídos de A a C. Isso não prova igualdade de fórmulas
ou de arquivos. O auditor reconhece abreviações verificadas da aba e
remove a UF entre parênteses somente quando coincide com a da ficha.
Nas 187 conciliadas, sete identificações de RO passam a corresponder ao
índice e as duas de SP ficam retidas. O perfil atribuído passa de 167
para 172. Não somar as duas abas paulistas como observações independentes.

## Reconciliacao do leite

Em 2026-12-10 foram confrontados os 12 XLS oficiais do inventário acima. No índice de Goiás, a linha 10 classifica Orizona como agricultura familiar de 2014 a 2025. A classificação identifica o tipo de empreendimento. Pastagem, confinamento, suplementação e dias efetivos de lactação exigem documentação específica.

**Como reproduzir.** Executar `python scripts/inspect_conab_dairy.py ARQUIVO.xls --output revisao.json`. O relatório preserva custos, células e cálculos intermediários para uso local. Em cada aba compatível, as somas B32/B35/B36/B42/B47/B48/B49/B53/B54 e as correspondentes em C devem coincidir com suas parcelas dentro de meio centavo em R$/ano e 0,00000001 R$/L. B refere-se à atividade e C ao leite. Para um insumo exclusivo do leite positivo (material de ordenha ou transporte), B/C fornece o volume anual implícito. Divide-se pelo volume diário da B7 para obter os dias equivalentes. Em uma rubrica compartilhada positiva, C × volume anual / B fornece a fração atribuível ao leite. Confere-se cada rubrica, incluindo energia diretamente atribuída ou rateada conforme a aba. Valores que não diferenciam esses tratamentos ficam indeterminados. Custos, produtividade e fórmulas externas não são atualizados pelo leitor.

**Orizona.** Nas 12 abas não há registros de fórmulas de célula BIFF8. A reconstrução com as células B23/C23 (material de ordenha) e as rubricas compartilhadas confirma 365 dias equivalentes em cada base anual. Em 2014–2016 o volume diário é 168,666… L e a fração compartilhada é 65%; em 2017–2025, 406 L e 85%. Energia acompanha a fração compartilhada. As despesas específicas recebem atribuição integral, portanto aplicar um único percentual ao custo total gera diferença. Não se infere o motivo econômico da mudança de perfil de custos a partir desses números.

**Conferência independente das fórmulas.** Em cinco abas, a fórmula BIFF8 de C12 multiplica B12 pelo valor da referência externa absoluta C51 e divide pelo da referência externa absoluta C6. As referências podem apontar para abas externas distintas. Os valores numéricos em cache (SUPBOOK/EXTERNSHEET e XCT/CRN, sem abrir links externos) confirmam os fatores e volumes abaixo. C23/C24 dividem o gasto anual pelo volume sem aplicar o fator. C25 (energia) é direta nas quatro primeiras linhas e rateada na última. O volume dividido pela produção diária da B7 dá 365 em cada uma. As fórmulas não identificam o critério econômico que deu origem ao multiplicador.

| Aba com fórmula | Fração compartilhada | Volume anual em cache (L) |
| --- | ---: | ---: |
| Pompéu-MG-2020 | 0,9076279774 | 559.362,5 |
| Prata-MG-2021 | 0,7874060367 | 96.725 |
| Prata-MG-2025 | 0,80 | 91.250 |
| Buíque-PE-2024 | 0,80 | 88.147,5 |
| Passo Fundo-RS-2020 | 0,85 | 169.725 |

**Cobertura.** Todas as 157 conciliações reproduzem 365 dias equivalentes à precisão de quatro casas. A classificação por empreendimento só é atribuída quando o cabeçalho da aba ou o índice coincide com município, UF e período sem conflito. Em Prata, a nota do índice marca mudança em 2025; o leitor deixa o perfil anterior em aberto se a aba não o informa. Em Patos de Minas (2025), o volume implícito resultaria em 375,86 dias; a aba permanece em revisão. Outros bloqueios incluem unidades anuais ambíguas, ausência de item exclusivo positivo e divergência no transporte ou energia. A falta de uma âncora impede identificar separadamente o percentual e o volume. A [norma geral 30.302](https://www.gov.br/conab/pt-br/acesso-a-informacao/institucional/atos-normativos/normas-da-organizacao/operacoes/30-302_norma_metodologia_de_custo_de_producao.pdf/view) consultada não fornece as memórias anuais desses painéis.

| UF | Abas (inclui índices) | Conciliação numérica | Dessas, empreendimento identificado |
| --- | ---: | ---: | ---: |
| CE | 12 | 4 | 4 |
| GO | 13 | 12 | 12 |
| MA | 3 | 0 | 0 |
| MG | 74 | 58 | 52 |
| PA | 3 | 0 | 0 |
| PE | 4 | 3 | 3 |
| PR | 20 | 17 | 14 |
| RN | 4 | 4 | 0 |
| RO | 13 | 11 | 4 |
| RS | 37 | 17 | 17 |
| SC | 13 | 6 | 6 |
| SP | 26 | 25 | 25 |

## Patos de Minas em 2025

Reconsulta em 2026-12-10. O [XLS oficial de Minas Gerais](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/custos-de-producao/arquivos-custo-de-producao/pecuarios/bovinocultura-de-leite/serie_historica_leite_mg_2014-2025-1.xls/view) conservou o hash do inventário. O índice classifica Patos de Minas como agricultura familiar em 2014–2025. Na aba de março de 2025, B7 traz 986,458333… L/dia. Em B23/C23, material de ordenha, R$ 7.248,92/ano divididos por R$ 0,0195509053…/L dão 370.771,57738 em unidades de volume. B24 e C24 (transporte) valem zero. A aba não contém registros de fórmula de célula BIFF8 nem notas de célula que identifiquem o denominador anual ou a fração.

**Interpretação.** Em 2014–2018, B7 informava 140 L/dia, o material de ordenha e o transporte sustentavam 51.100 L/ano e as rubricas compartilhadas tinham fração de 80%. Em 2019–2024, B7 passou a 539,583333… L/dia, com 196.947,9167 L/ano e rateio variável por período. Em 2025, todas as 25 rubricas positivas reproduzem a mesma razão entre valor anual da atividade e valor por litro do leite. As duas colunas fecham separadamente em todas as nove somas verificadas, inclusive no custo total (B54/C54). Se V é o volume anual e f a fração atribuída ao leite, as colunas identificam V/f. Tomar f=1 transforma a razão em volume e implica 375,86137 dias ao dividi-la por B7. Fixar 365 dias implica 360.057,29167 L e f=97,110273%. Ambas são hipóteses matemáticas. Usar o percentual ou a produção do ano anterior como correção alteraria a fonte. A referência continua em revisão.

Conferido também o [consolidado do Portal de Informações](https://portaldeinformacoes.conab.gov.br/downloads/arquivos/CustoProducao.txt), SHA-256 `762c53afdf5b69660b9d7c1c4fd88ed222dc80d50e3905a519ad3bfbe813d987`. Dos 1.542 registros, nenhum é de leite ou de Patos de Minas. Falta um registro primário de volume anual ou de rateio para identificar os dois parâmetros separadamente.

**Outras abas.** O leitor usa transporte positivo como item integral de referência e testa o material de ordenha separadamente. Com transporte zerado, testa a hipótese de material integral. A conciliação exige a conferência das demais rubricas e subtotais. O tratamento do material pode variar por painel. Entraram 14 abas com transporte integral e material rateado: Unaí-MG (2014–2019), Teutônia-RS (2014–2016) e São Miguel do Oeste-SC (2014–2018). As variações explícitas de cabeçalho permitiram mais três: Passos-MG e São Miguel do Oeste-SC em 2025 e Jaru-RO em 2023 (produção diária em B6 e custo total da atividade em B53). As 17 novas conciliações dão 365 dias equivalentes. Resultado atual: 174 conciliações numéricas, 37 pendências e 11 índices. As 37 compreendem 15 unidades ambíguas, 13 casos sem rubrica de referência positiva, 6 divergências em energia, uma data, uma identificação de produto/método e Patos de Minas 2025.

## Energia em Unaí e unidades ambíguas

Reconsulta em 2026-12-10. Os quatro arquivos oficiais de MG, CE, PR e RS coincidem com os hashes registrados acima. Nas seis abas de Unaí de 2020–2025, B10 indica R$/ano, C10 indica R$/l e B7 informa 178,785 L/dia. Transporte (B24/C24) está zerado. Material de ordenha (B23/C23) tem o mesmo rateio das despesas compartilhadas. Usá-lo como despesa integral induzia 456,25 dias e uma divergência em C25. Energia e combustível (B25/C25) reproduzem 65.256,525 L, equivalentes a 365 dias em todos os seis anos. O leitor só usa essa rubrica alternativa com transporte zerado, energia positiva nas duas colunas e confirmação numérica pelo volume diário. Verifica cada item, os nove subtotais nas duas colunas e a presença de razões distintas.

Aplicando 100% à energia e 80% às demais despesas positivas, o custo do leite em cada camada se obtém por `[0,80 × (custo anual da atividade − energia anual) + energia anual] / 65.256,525`. As 18 comparações contra C36, C49 e C54 tiveram diferença absoluta inferior a 0,000000000001 R$/L com os valores não arredondados. Nos seis anos a energia foi conferida diretamente contra C25. As abas trazem valores, sem fórmula BIFF8 de célula; as notas existentes dizem respeito a capatazia ou seguro. As participações são reconstruídas numericamente. O índice do arquivo indica agricultura familiar. O mesmo teste fechou Santa Luzia-MA (2024–2025) e Ijuí-RS (2017–2021), cada qual com sua própria participação. Há 187 conciliações numéricas e 24 abas de custos pendentes além dos 11 índices.

**Unidade da coluna da atividade.** Em todas as 15 abas, C10 declara R$/l para o leite. Para B10, onze dizem R$/l; em quatro, o rótulo R$ omite o período. Nenhuma dessas 15 abas contém fórmula de célula ou nota identificando uma unidade anual para B. As edições anteriores do município e o fechamento dos valores permitem testar hipóteses. O relatório conserva o texto original, coordenadas e o resultado condicional em `if_activity_column_is_annual`, separado das referências com unidade anual expressa.

| Município | Período | B10 | Resultado supondo B anual |
| --- | --- | --- | --- |
| Passo Fundo-RS | 2022–2025 | R$ | Quatro fechamentos a 365 dias, 85% compartilhados. O painel de 2021 declara R$/ano e o de 2020 contém fórmulas. |
| Ijuí-RS | 2022–2025 | R$/l | Quatro fechamentos com energia integral, 365 dias e 85%. Em 2021 B10 declara R$/ano. |
| Teutônia-RS | 2022–2024 | R$/l | Três fechamentos com 365 dias; 85% em 2022 e 2024 e cerca de 84,8153% em 2023. Em 2021 B10 declara R$/ano. |
| Castro-PR | 2022 | R$/l | Fechamento com 365 dias e cerca de 92,9562%. As abas de 2021 e 2023 declaram R$/ano. |
| Morada Nova-CE | 2023–2025 | R$/l | Três abas com ordenha, transporte e energia zerados. Mesmo supondo B anual, os valores identificam apenas uma razão comum. Fixar também 365 dias implica 80%. B7 mudou frente a 2022. |

A classificação de todas as 15 permanece em revisão. Exigir confirmação da unidade e do período na memória correspondente antes de utilizar B como custo anual.

## Conferência das 13 planilhas em 2026-12-11

Foram reprocessados os 13 arquivos oficiais da matriz de normalização com o leitor da branch baseada em `da019b1`. Para cada arquivo, os quatro resumos JSON de custos e tonelada nativa, incluindo o SHA-256 da planilha, coincidiram com os do [workflow 48544614852, commit 84da4f4](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48544614852). Os 12 arquivos em comum com a [rodada 48312919166](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48312919166) conservaram hashes e contagens. Cada linha abaixo corresponde a um arquivo. As classificações são de abas e a aceitação vale para uso local.

| Arquivo | Abas | Aceitas | Em revisão | Índices |
| --- | ---: | ---: | ---: | ---: |
| Arábica | 198 | 85 | 112 | 1 |
| Aveia | 13 | 9 | 3 | 1 |
| Canola | 17 | 9 | 7 | 1 |
| Cevada | 25 | 14 | 10 | 1 |
| Conilon | 89 | 61 | 27 | 1 |
| Frango | 13 | 0 | 12 | 1 |
| Girassol | 26 | 21 | 4 | 1 |
| Mamona | 27 | 9 | 17 | 1 |
| Milho 1ª safra | 255 | 191 | 63 | 1 |
| Milho 2ª safra | 264 | 203 | 60 | 1 |
| Soja | 516 | 298 | 217 | 1 |
| Sorgo | 54 | 32 | 21 | 1 |
| Trigo | 250 | 163 | 86 | 1 |
| **Total** | **1.747** | **1.095** | **639** | **13** |

Na mamona, 9 abas com unidade de 60 kg passaram e 3 ficaram sem sistema técnico identificado. As 14 com cabeçalho de 50 kg continuam em revisão. No relatório paralelo de tonelada nativa, 30 abas de trigo ficaram em revisão, 1.704 abas foram classificadas como não aplicáveis e 13 como índices. Esse relatório examina as mesmas planilhas.

Das 639 abas em revisão, 343 têm apontamentos por camada de custo e 277 destas têm mais de um apontamento. Houve 805 divergências classificadas por magnitude. Em 669, o resíduo absoluto por saca de 60 kg foi de até R$ 0,05. Em 566 das 805, o desvio ficou até duas vezes a tolerância vigente. A razão entre a quantidade implícita e a produtividade declarada ficou entre 0,95 e 1,05 em 799 ocorrências. Proximidade numérica por si só é insuficiente para reclassificar uma aba.

As seis razões fora dessa faixa estão em quatro abas. No arábica, revisar o custo operacional em B51/C51 de Franca-SP em 2014 e 2015. No conilon, revisar B67/C67 de Rio Bananal-ES em 2019 e B43/C43, B57/C57 e B63/C63 de Nova Brasilândia-RO em 2025. Para os cabeçalhos rejeitados, houve 34 ocorrências de massa de saca não declarada, 22 de ausência da unidade-alvo e 2 de coluna de participação ausente.

### Quatro abas de café com razão fora da faixa

Nas duas edições oficiais XLS, as 12 células de custos indicadas acima contêm valores numéricos gravados. A inspeção dos registros BIFF8 das quatro abas não encontrou fórmulas nessas coordenadas. Conferimos as identidades dos subtotais descritas na coluna A diretamente em B (por hectare) e C (por 60 kg).

| Aba | Custeio + pós-colheita/outras + financeiro | Depreciação + outros fixos | Variável + fixo | Operacional + renda de fatores |
| --- | --- | --- | --- | --- |
| Franca 2014 e 2015 | 23+33+36 → 37 | 44+49 → 50 | 37+50 → 51 | 51+56 → 57 |
| Rio Bananal 2019 | 35+50+53 → 54 | 60+65 → 66 | 54+66 → 67 | 67+73 → 74 |
| Nova Brasilândia 2025 | 27+39+42 → 43 | 49+55 → 56 | 43+56 → 57 | 57+62 → 63 |

As 32 somas (quatro identidades × duas colunas × quatro abas) fecharam dentro de meio centavo por parcela e pelo total. Para reproduzir, some os valores gravados nas linhas à esquerda da seta, na mesma coluna, e compare com a linha à direita. O limite do teste é (número de parcelas + 1) × 0,005, na unidade da coluna. Essa verificação de soma é independente da regra que decide se um custo por hectare reconcilia com o custo por saca.

Tomando a produtividade em kg/ha declarada na linha 6 e dividindo por 60, reaparece a divergência entre colunas. Em Franca, ela já está presente nas linhas de depreciação de implementos (40) e seguro do capital fixo (48). Em Rio Bananal, aparece nas linhas de depreciação e exaustão do cultivo (56, 58 e 59). Em Nova Brasilândia ela alcança também insumos e mão de obra, entre eles as linhas 16, 19 e 20. A edição registra os subtotais, mas não esclarece qual base de produção foi usada em cada rubrica. As quatro abas continuam em revisão. O próximo documento necessário é a memória de cálculo do painel correspondente, com o denominador por rubrica.

### Reprodução local

Em ambiente com `xlrd==2.0.2`, `openpyxl==3.1.5` e Node, o comando abaixo reproduz os dois relatórios e verifica os leitores para cada fonte. Os arquivos temporários contêm dados para uso local. A URL da fonte e o hash completo aparecem em cada resumo.

```sh
set -e
destino=$(mktemp -d)
for fonte in arabica aveia canola cevada conilon frango girassol mamona milho1 milho2 soja sorgo trigo
do
  python scripts/normalize_conab_costs.py "$fonte" --confirm-local-use \
    --output "$destino/$fonte.json" --tonne-output "$destino/$fonte-t.json" > "$destino/$fonte.log"
  node tests/test_browser_economics.cjs "$destino/$fonte.json"
  python scripts/check_conab_tonne_report.py "$destino/$fonte.json" "$destino/$fonte-t.json"
done
rg --no-filename '^COST_NORMALIZATION_SUMMARY ' "$destino" | sed 's/^COST_NORMALIZATION_SUMMARY //' | jq -s 'map(.counts) | {aceitas: map(.accepted_local // 0) | add, revisao: map(.review // 0) | add, indices: map(.index // 0) | add}'
```

## Trigo em toneladas

Em 2026-12-11 foi conferida a série histórica de custo do trigo de 1998 a 2025, SHA-256 `b9b97fe929cb851f209f1aa3fe7a3323994c5f90f05d6fa3363cdc283afa2899`. As 250 abas incluem 30 com cabeçalho R$/t, 219 fora desse formato e um índice. O relatório em toneladas é de uso local. [Planilha oficial da Conab](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/custos-de-producao/arquivos-custo-de-producao/agricolas/seriehistoricacustostrigo1998a2025.xls/@@download/file)

| Município | Anos das abas aceitas | Evidência |
| --- | --- | --- |
| Toledo-PR | 1998, 1999, 2000 | Município e UF em A6, logo abaixo da safra, confirmados pelo nome e ano da aba. |
| Londrina-PR | 1999, 2000, 2001 | Campo explícito de localidade em A6. |

Nas seis abas, A7:C7 declaram a produtividade em kg/ha e B9:C9 identificam R$/ha e R$/t. O mês de preços vem da célula de referência. Em cinco abas, D8:D9 compõem a palavra PARTICIPAÇÃO. Em Toledo em 1998, D9 contém o sinal %. Os custos variável, operacional e total foram reconciliados com a produtividade declarada. As 36 células dos seis pares de colunas foram conferidas diretamente no XLS. O relatório principal de sacas segue com 163 aceitas, 86 em revisão e um índice.

Das 24 abas em revisão para toneladas, 18 têm uma coluna monetária adicional na mesma linha. Quatro de Cascavel (2004–2007) também repetem as unidades em B10:C10 e acrescentam R$/sc em D10. As duas restantes (Toledo-PR-2001 e Passo Fundo-RS-2001) trazem localidades compostas. Para avançar em Cascavel, verificar a definição e os limites das três colunas em todas as camadas antes de admitir esse layout. A confirmação da praça para as duas localidades compostas requer documentação do painel.

Com xlrd 2.0.2, em um diretório privado, execute a partir da raiz do projeto, substituindo `DIRETORIO` pelo caminho de saída.

```sh
python scripts/normalize_conab_costs.py trigo --output DIRETORIO/sacas.json --tonne-output DIRETORIO/toneladas.json --confirm-local-use
python scripts/check_conab_tonne_report.py DIRETORIO/sacas.json DIRETORIO/toneladas.json
node tests/test_browser_economics.cjs DIRETORIO/sacas.json
```

### Colunas de hectare, tonelada e saca

No mesmo XLS oficial, 22 das 30 abas com R$/t têm três cabeçalhos monetários contíguos. A unidade de produto no alto da tabela é 1.000 kg. B declara R$/ha, C declara R$/t e D declara R$/sc. A participação vem em E. Nas quatro abas de Cascavel, as duas primeiras unidades também aparecem na linha imediatamente anterior e nas mesmas colunas. O leitor de trigo confere essa geometria e guarda o endereço do cabeçalho de D em `excluded_sack_header`. Somente as células de B e C entram na reconciliação. O cálculo usa a produtividade declarada em kg/ha, independentemente do peso da saca.

| Município | Anos das abas adicionais reconciliadas | Camadas verificadas |
| --- | --- | --- |
| Cascavel-PR | 2004, 2005, 2006 e 2007 | Variável, operacional e total em B/C nas linhas 30, 42 e 47 |
| Londrina-PR | 2002, 2003, 2005, 2006 e 2007 | As mesmas três camadas nas linhas 30, 42 e 47 |

O relatório de 250 abas passa a ter 15 aceitas em R$/t, 15 em revisão, 219 fora do formato e um índice. O relatório por saca de trigo coincide integralmente com o do commit `ad4d666`. Os [comandos acima](#trigo-em-toneladas) reproduzem ambos.

Quatorze abas em revisão precisam de uma definição territorial do painel. São sete de Passo Fundo (2001–2007), quatro com o nome de Toledo (2001–2004) e três com o nome de Ubiratã (2005–2007). A localidade escrita na tabela prevalece sobre o nome da aba.

Em Londrina-PR-2004, a conversão entre B e C excede a tolerância vigente somente nas linhas 42 (operacional) e 47 (total), entre as linhas com valores numéricos em ambas as colunas. Já as somas internas das linhas 30 + 41 e 42 + 46 fecham nas colunas B e C, com diferença de até R$ 0,015 na unidade de cada coluna. Para esclarecer a divergência entre unidades, é necessária a memória de cálculo com a precisão original dos componentes. A aba segue em revisão.

### Londrina 2004

A aba `Londrina-PR-2004` informa preços de 29/10/2004 em C8 e produtividade de 3.200 kg/ha em B7:C7. Em 2026-12-11, um novo download da série histórica reproduziu o SHA-256 registrado acima. A aba contém valores numéricos nas quatro células B42, C42, B47 e C47. A inspeção dos registros BIFF8 da aba encontrou zero fórmulas de célula, fórmulas compartilhadas, fórmulas matriciais e notas. As colunas após E estão vazias e a aba não tem hiperlinks. A ficha atribui a elaboração à Conab/Digem/Suinf/Gecup. [XLS oficial](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/custos-de-producao/arquivos-custo-de-producao/agricolas/seriehistoricacustostrigo1998a2025.xls/@@download/file)

Para reproduzir a diferença em R$/t, calcule, em cada linha, `C − B / 3,2`, usando os números armazenados. As 21 rubricas individuais (linhas 12–19, 22–25, 28, 32–34, 37–39 e 44–45) coincidem em C com a conversão de B arredondada ao centavo, inclusive no empate arredondado para cima. A soma dos pequenos desvios de conversão das 19 rubricas operacionais dá +0,015625 R$/t. A inclusão das duas rubricas de renda de fatores eleva a soma para +0,01759375 R$/t.

O subtotal de **outros custos fixos, C40**, acrescenta mais 0,01 R$/t à soma das rubricas C37:C39. B40 fecha com B37:B39. A conversão de B40 em toneladas cai exatamente a meio centavo e o arredondamento para cima reproduz C40. Todas as demais somas imediatas de subtotais em C fecham exatamente. Esta sequência reproduz os números publicados. O arquivo não identifica o algoritmo original de arredondamento do subtotal.

| Camada | Identidade observada em C | Soma dos desvios das rubricas | Diferença adicional em C40 | Diferença final em R$/t |
| --- | --- | ---: | ---: | ---: |
| Operacional, linha 42 | C42 = C30 + C41 | +0,015625 | +0,01 | +0,025625 |
| Total, linha 47 | C47 = C42 + C46 | +0,01759375 | +0,01 | ≈ +0,02759375 |

Na linha 47, a diferença entre B47 e a soma B42 + B46 é inferior a 0,000000000001 R$/ha na leitura do XLS. As duas diferenças em R$/t excedem a tolerância do normalizador de 0,023125 R$/t (`0,02 + 0,01 / 3,2`). A aba continua em revisão.

Nas três páginas do catálogo agrícola da Conab, 46 arquivos foram conferidos pelos títulos e links. A entrada de trigo aponta para o mesmo XLS. O consolidado do Portal de Informações contém 1.542 registros, com 16 de trigo em Londrina, todos de 2022 a 2025. A busca nessas fontes não localizou a memória original do painel de 2004. Para confirmar o procedimento utilizado, o documento a procurar é a ficha de cálculo de 29/10/2004 da unidade indicada na aba, com a precisão e o estágio de arredondamento das rubricas e do subtotal de outros custos fixos. [Catálogo agrícola](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/custos-de-producao/arquivos-custo-de-producao/agricolas) · [Consolidado oficial](https://portaldeinformacoes.conab.gov.br/downloads/arquivos/CustoProducao.txt)

A Norma 30.302 identifica a Gerência de Custos de Produção (Gecup) como área gestora. Sua publicação em 18/08/2020 é posterior à ficha de Londrina. Ela ajuda a identificar a área responsável pela consulta ao acervo. [Norma de metodologia do custo de produção, capítulo I](https://www.gov.br/conab/pt-br/acesso-a-informacao/institucional/atos-normativos/normas-da-organizacao/operacoes/30-302_norma_metodologia_de_custo_de_producao.pdf/@@download/file)
