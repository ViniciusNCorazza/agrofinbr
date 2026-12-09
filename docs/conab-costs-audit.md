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
