# Revisão de segurança — 2026-12-08

Escopo: snapshot público anterior à revisão 0.5.1 (52 arquivos rastreados), metadados de autoria dos 13 commits então presentes, clientes HTTP, calculadoras e workflows.

Resultados: a triagem de texto não encontrou formatos comuns de credenciais, chaves privadas, e-mails, CPF formatado ou caminhos locais pessoais. Os metadados de autoria/committer dos commits consultados usavam e-mail noreply. As páginas não apresentavam chamadas de rede para envio de valores, armazenamento de navegador, recursos remotos executáveis ou atribuição de innerHTML. Não foram examinados arquivos locais do mantenedor, informações privadas da conta ou todos os blobs históricos.

Ações corretivas: limitar conexões HTTPS aos endpoints públicos documentados, recusar redirecionamentos, sanitizar mensagens de erro, limitar requisições, ignorar arquivos locais potencialmente sensíveis, reforçar validação de pacotes, fixar referências de ações a commits dos repositórios upstream, desabilitar persistência de credenciais do checkout e documentar privacidade.

Ações dependentes do mantenedor: conferir 2FA, proteção de branch, secret scanning/push protection, reporte privado de vulnerabilidades e proteção do ambiente PyPI. A triagem não é uma auditoria independente ou certificação de segurança. Dados técnicos podem ser tratados pelos provedores de hospedagem e de APIs; arquivos exportados podem conter dados digitados pelo usuário.

Referências: [GitHub — Secure use reference](https://docs.github.com/en/actions/reference/security/secure-use), [PyPI — Trusted Publishing security model](https://docs.pypi.org/trusted-publishers/security-model/), [política de privacidade do projeto](../PRIVACY.md).

Atualização da versão 0.6.0: uma referência acadêmica com segmento de URL `/home/` acionou um falso positivo na heurística de caminho local. A regra foi ajustada para exigir início de texto ou delimitador de caminho; os testes cobrem URLs públicas e caminhos locais sintéticos. A inspeção continua ativa.

## Auditoria de entrada de dados — desenvolvimento 0.18

O cliente HTTP passa a rejeitar tokens numéricos JSON com mais de 256 caracteres/dígitos (limite próprio, inclusive Python 3.10), números que transbordam para infinito ou cujo valor não nulo se torna zero em binary64. Respostas HTTP truncadas ou com linha de status inválida geram erro de fonte sanitizado. Campos de valor e unidade do SIDRA devem ser strings conforme o contrato de observações; marcadores textuais de ausência continuam preservados, sem confundir tipos inválidos com ausência. A conversão de números JSON comuns continua compatível; valores de séries oficiais continuam processados a partir de strings decimais. Não é uma prova de autenticidade da resposta ou auditoria de infraestrutura dos provedores. Referências: [Python JSON](https://docs.python.org/3.13/library/json.html) e [OWASP Input Validation](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html).
