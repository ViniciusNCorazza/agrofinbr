# Custos de produção Conab — auditoria de fontes (0.18)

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
