# Importação local de orçamento rural (0.8.0)

[Abrir o simulador de liquidez](https://viniciusncorazza.github.io/agrofinbr/liquidez.html).

O formato CSV conecta planilhas existentes à análise de liquidez. Não é um
importador genérico de Excel, extratos bancários ou arquivos de clientes.
Não exige acesso a contas ou serviços de nuvem.

## Como usar

1. Gere o modelo fictício com o comando abaixo ou baixe o modelo no simulador de liquidez.
2. Abra o CSV na planilha, mantenha o cabeçalho e os meses 1 a 12 em ordem.
3. Substitua os seis campos numéricos de cada mês pelos totais da atividade.
4. Salve em CSV UTF-8 e importe pelo simulador ou pelo terminal.
5. Informe caixa inicial, reserva e choques separadamente e confira os resultados.

```bash
agrofinbr budget-template > modelo.csv
agrofinbr liquidity modelo.csv --opening-cash 3000 --reserve 1000
agrofinbr liquidity modelo.csv --opening-cash 3000 --reserve 1000 --csv > cenarios.csv
```

A API Python oferece `parse_budget_csv(text)`, `read_budget_csv(path)`,
`budget_csv(months)`, `budget_template_csv()` e `liquidity_csv(reports)`.
O parser não abre arquivos; apenas `read_budget_csv` lê o caminho explicitamente
informado, com tamanho limitado.

## Contrato do formato

Cabeçalho exato, nesta ordem:

```text
mes;recebimentos;despesas_operacionais;impostos_retiradas;investimentos;servico_divida;financiamentos_aportes
1;0,00;1000,00;0,00;0,00;500,00;0,00
```

São necessárias exatamente 12 linhas após o cabeçalho, em ordem. Use
UTF-8, com ou sem BOM, e quebras LF ou CRLF. O formato aceita ponto e vírgula
com vírgula ou ponto decimal, ou vírgula como separador com ponto decimal.
Aspas simples de CSV (aspas duplas ao redor de um campo) são opcionais.
Não há campos com quebras de linha ou texto livre. Os valores são
não negativos, limitados a 1 trilhão e a duas casas decimais.
Não use separador de milhares, símbolos monetários, células vazias,
notação científica, fórmulas, totais ou colunas adicionais.

As seis categorias seguem [a metodologia de liquidez](cashflow.md).
Não duplique juros, investimentos ou entradas de financiamento em outras
categorias. O orçamento representa valores pagos ou recebidos no mês, não
faturamento por competência. A exportação de cenários é um relatório de saída,
não um arquivo para reimportação; use a exportação do orçamento de entrada
para salvar um modelo editado.

## Privacidade

O navegador lê exclusivamente o arquivo escolhido pelo usuário, localmente.
O parser rejeita formatos incorretos antes de substituir o orçamento mensal.
Não avalia fórmulas ou conteúdo executável, não mostra valores inválidos
nas mensagens de erro e não transmite os dados. O limite de leitura é
32 KiB. A biblioteca usa Decimal; a demonstração web usa ponto flutuante.
Os arquivos resultantes podem conter dados financeiros privados. Não os
publique em issues ou commits. Consulte [privacidade](../PRIVACY.md).

O modelo não coleta informações de identificação, nem toma decisões de crédito.
É responsabilidade de quem usa conferir os valores e a categorização.

## Verificação

Os testes Python e JavaScript usam orçamentos fictícios. A CI também testa
seleção e importação de arquivos, rejeição de uma fórmula com preservação
do orçamento anterior e download local em Chromium, em perfil temporário.
Nenhum arquivo pessoal é usado. Para editar em Excel, selecione CSV UTF-8
(com ponto e vírgula quando configurado no padrão brasileiro). Em terminais
que redirecionam texto em outra codificação, salve explicitamente em UTF-8
ou prefira o modelo baixado no navegador.

A 0.15.0 acrescenta componentes de safra e crédito e substituição de grupos de colunas, sem alterar o cabeçalho existente. Veja [integração](integration.md).
