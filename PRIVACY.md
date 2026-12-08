# Privacidade / Privacy

## Calculadoras e relatórios

Os formulários do site AgroFinBR executam os cálculos localmente no navegador. O código das calculadoras não contém formulários de envio, analytics, cookies próprios, armazenamento local ou scripts externos. Os relatórios exportados são gerados localmente e podem conter os valores que você digitou. O arquivo salvo fica sob seu controle; não publique relatórios com dados de clientes ou da sua propriedade sem autorização.

A hospedagem é oferecida pelo GitHub Pages. O acesso ao site pode gerar dados técnicos de conexão (por exemplo, IP, horário, navegador) tratados pelo provedor, conforme sua [declaração de privacidade](https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement). Os links externos levam a serviços com políticas próprias.

## Biblioteca Python

Os módulos de cálculos financeiros e produtivos funcionam sem internet. As funções de dados públicos do BCB e IBGE fazem requisições HTTPS aos servidores oficiais. Esses servidores podem receber dados técnicos de conexão e os parâmetros públicos da consulta (série, tabela, período, região). Os parâmetros das calculadoras não são enviados a essas APIs. A biblioteca não exige conta, chaves de API, telemetria ou cadastro e não grava os resultados automaticamente. A configuração de proxy do sistema pode afetar o transporte das consultas. Consulte as políticas dos provedores oficiais.

## Projeto público

Código, commits, issues e pull requests são públicos, inclusive seus metadados de autoria. Use um e-mail noreply do GitHub, dados sintéticos e exemplos mínimos. Não inclua CPFs, endereços, informações bancárias, credenciais, documentos ou registros produtivos privados em issues, código, exemplos ou logs. O arquivo .gitignore reduz o risco de inclusão acidental de arquivos locais, mas não protege arquivos já rastreados ou enviados de forma deliberada.

Para questões de segurança, consulte [SECURITY.md](SECURITY.md).

## English summary

Calculations run locally, without application analytics, tracking scripts, browser storage, or submission of financial inputs. GitHub Pages and linked services may process technical access data under their own policies. The Python library makes HTTPS requests only when public data functions are called; public query parameters and technical connection information reach the corresponding BCB or IBGE service. Exported files stay under the user's control. Never include private records or credentials in the public repository or its issue tracker. This notice describes project behavior, not a guarantee concerning third-party infrastructure.

A importação de orçamento CSV (0.8.0) lê apenas o arquivo selecionado pelo usuário. O parser aceita campos numéricos e cabeçalho fixo, limita o tamanho e não avalia fórmulas. As mensagens de validação não repetem valores inválidos nem o caminho local informado ao leitor. Os arquivos editados ou exportados continuam sob controle do usuário.

Os indicadores regionais consultam somente códigos públicos de território, produto e ano. Não detectam localização do usuário nem enviam valores de orçamentos.

O painel agrofinanceiro permite selecionar um JSON regional local. O arquivo é limitado a 128 KiB, validado em memória e não enviado; a interface não verifica a autenticidade da origem nem persiste o relatório ou os valores da comparação. A demonstração contém apenas dados públicos agregados.

A consolidação e o diagnóstico financeiro (0.11.0) aceitam JSON local de até 128 KiB com campos fixos. As rotinas não enviam dados à rede, rejeitam chaves duplicadas e não repetem o caminho do arquivo nas mensagens de leitura. Use códigos genéricos e mantenha relatórios de propriedades reais privados.

O otimizador de recursos (0.12.0) lê JSON local de até 128 KiB, com campos fixos e códigos genéricos. As comparações de uso da terra e otimização não consultam serviços externos nem enviam premissas.

O orçamento de safra (0.13.0) calcula premissas por hectare localmente. Não estima preços por geolocalização nem envia valores de produção e custos.

A integração da versão 0.15.0 usa apenas CSVs locais selecionados e salvos explicitamente. Não usa armazenamento persistente do navegador, URL com valores ou transmissão de premissas. Os CSVs podem conter informações financeiras privadas; mantenha-os fora do repositório público.

Projetos integrados guardam fluxos e premissas em JSON local, sem cadastro, nome de propriedade ou campos pessoais. Referências da CONAB podem ser importadas de CSV preparado explicitamente pelo usuário via agrobr. O projeto não instala ou executa agrobr, não transmite dados financeiros e não registra arquivos de projeto no repositório. O código não pode impedir que um usuário escolha um código identificável: use apenas identificadores genéricos.

Exceção explícita: o comando opcional agrobr-fetch-conab, quando invocado pelo usuário com agrobr instalado, realiza consulta de dados públicos por produto, safra, UF e levantamento. Não lê nem transmite o projeto. O pacote de terceiros tem seu próprio comportamento de rede, cache e logs; confira suas condições. A importação de CSV permanece local.

O formato V2 pode armazenar a soma nominal estimada de pagamentos posteriores ao horizonte por componente de crédito; ausente é desconhecido, nunca preenchido automaticamente. Não inclui dados identificadores de contratos, credores ou garantias. Mantenha o arquivo local privado.

Cronogramas datados são CSVs locais com meses e valores apenas, sem identificação de credores. Guarde os originais privadamente. Modelos de proteção, alimentação e comparação não requerem transmissão de valores.
