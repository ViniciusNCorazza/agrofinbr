# AGENTS.md — regras permanentes do AgroFinBR

## Princípios permanentes de produto

- **Simplicidade para o usuário.** Garanta um caminho curto para uma primeira
  resposta, com linguagem do campo, exemplo identificado e dados próprios
  inicialmente separados. Um iniciante deve poder começar sem ler o manual.
- **Profundidade para o especialista.** Preserve acesso direto, unidades,
  premissas, fórmulas, cenários e exportação. Revele opções avançadas sob demanda.
- **Integração.** Reutilize o que já foi informado. Prefira transferência
  local confirmada em memória. Arquivos devem servir à guarda e à portabilidade
  sempre que for possível evitar o transporte intermediário pelo usuário.
- **Confiabilidade dos dados.** Distinga observação, exemplo, projeção e
  realizado. Explique ausências, origem, abrangência, período e comparabilidade.
- **Precisão dos cálculos.** Concilie totais, datas e unidades. Diferencie
  venda, entrega, recebimento, margem e caixa livre. Verifique arredondamento,
  duplicidade e paridade usando casos independentes.
- **Privacidade e segurança.** Minimize dados. Não leve informações privadas
  em URLs. Valide cópias antes da substituição. Preserve o trabalho em caso de erro.
- **Acessibilidade.** Projete primeiro a tarefa no celular, com texto legível,
  alvos confortáveis, foco, rótulos, erros acionáveis e uso por teclado.
  Verifique impressão, conexão limitada e alternativas textuais aos gráficos.
- **Utilidade prática.** Antes de implementar, declare a decisão que melhora
  e como reproduzir o ganho. Compare esforço, informação visível e resultado
  com a versão anterior. Diferencie teste técnico de validação por pessoas.

## Simplicidade de uso como requisito permanente

- Comece pela pergunta e pela decisão do usuário. Preserve o acesso direto,
  apresente primeiro os dados essenciais com unidades e informe o que falta
  para interpretar o resultado. Identifique exemplos e efeitos de premissas.
- Agrupe parâmetros avançados por tarefa. Mantenha o mesmo cálculo para
  premissas equivalentes. Não preencha lacunas com valores fictícios ocultos.
  Ao reaproveitar dados, explique a origem, permita revisão e invalide
  estimativas antigas. Confirme antes de substituir valores manuais.
- Compare a jornada anterior e a nova em celular e computador. Registre ações,
  digitação repetida, transferências, campos expostos e requisitos efetivos.
  Verifique teclado, erros, links antigos, impressão e modo local. Diferencie
  observação em navegador de pesquisa com pessoas. Consulte [o roteiro](docs/usability.md).
- Edite a parte comum em `scripts/interface/` e `scripts/sync_interface.py`.
  Sincronize e revise o diff e os hashes conforme [a arquitetura](ARCHITECTURE.md).

Escopo: todo o repositório. Complementa [CONTRIBUTING.md](CONTRIBUTING.md), [SECURITY.md](SECURITY.md) e [PRIVACY.md](PRIVACY.md). Instruções explícitas do mantenedor prevalecem; não relaxar integridade, segurança ou licenças.

## Antes de trabalhar

1. Leia [HANDOFF.md](HANDOFF.md), [PROJECT_STATE.md](PROJECT_STATE.md), [ARCHITECTURE.md](ARCHITECTURE.md), [ROADMAP.md](ROADMAP.md), [TESTS.md](TESTS.md), [DATA_SOURCES.md](DATA_SOURCES.md) e a seção em desenvolvimento do [CHANGELOG.md](CHANGELOG.md).
2. Confira branch, HEAD, status, divergências, PRs e CI reais. Não presuma que o último registro ainda é atual; não sobrescreva mudanças alheias nem force push. Trabalhe em mudanças pequenas e revisáveis; mantenha o escopo solicitado.
3. Leia o código e os documentos específicos do domínio antes de alterar. Reproduza problemas, identifique causa, preserve comportamento válido e estabeleça critérios de aceitação. Priorize correções verificáveis antes de novas funcionalidades.

## Engenharia e qualidade

- Preserve Python 3.10+ e a biblioteca sem dependências obrigatórias; ferramentas opcionais devem ser isoladas e justificadas. Não introduza rede, coleta de dados pessoais, armazenamento persistente ou dependências nas calculadoras locais sem aprovação.
- Defina unidades, moeda, datas, convenções de sinais, precisão e arredondamento. Use a precisão monetária estabelecida por módulo; compare Python/JavaScript, tabelas, gráficos, relatórios e exportações. Não deduza aprovação de crédito, recomendação financeira, probabilidade calibrada ou homologação.
- Revise entradas inválidas, faltantes, extremos, limites de recursos, importações CSV/JSON, segurança, responsividade, teclado e acessibilidade. Preserve CSP e política de privacidade. Use casos sintéticos identificados somente em testes/exemplos.
- Verifique todos os produtos/séries e páginas afetados, não apenas o caso padrão. A cada etapa relevante de implementação, execute também a suíte de regressão do site inteiro: inventário, renderização, navegação, cinco larguras, foco de teclado e contraste básico em todas as páginas. Não confunda esse conjunto com validação funcional integral, certificação WCAG ou teste em dispositivos físicos. Mostre unidade, origem, período e lacunas; não mostre cards/gráficos sem evidência suficiente (indique a ausência em contexto). Use amostras de traços nas legendas, escalas legíveis e sem alterar observações. Não confunda renderização com validação.
- Execute testes proporcionais ao risco, incluindo regressão, oráculos independentes, paridade, integração e navegador real quando aplicável. Alterações em HTML, modelos embutidos, CSP ou arquivos locais devem também verificar geradores/exportadores que reutilizam esses templates, inclusive a versão offline do Mercado, com fixture sintética independente da rede e verificação das fontes reais quando aplicável. Leia [TESTS.md](TESTS.md). Registre comando, commit, ambiente, resultado e limites; jamais declare sucesso de execução ausente ou de outro commit. Não desative testes para obter CI verde.

## Fontes e segurança

- Consulte [DATA_SOURCES.md](DATA_SOURCES.md) antes de adquirir, transformar ou distribuir dados. Prefira fontes oficiais/primárias e referências autorizadas. Busque cobertura completa acessível, sem amostrar silenciosamente. Não invente preços, custos, datas, séries, unidades, permissões ou resultados; não complete ausências com zero, extrapolação ou outra série.
- Rastreie URL, provedor, licença/termos, data de coleta, período, unidade, localidade, metodologia, versão/hash e disposições aceitas/rejeitadas. Não contorne limites de acesso ou publique bases locais sem autorização específica. Diferencie dado bruto, normalizado, hipótese e cálculo.
- Nunca inclua credenciais, tokens, senhas, identificadores pessoais, dados financeiros privados, chaves ou caminhos pessoais em arquivos, commits, issues, logs ou relatórios. Não leia nem exponha segredos. Se houver suspeita de exposição, siga SECURITY.md; não copie o valor para a documentação.
- Não faça publicação no PyPI, alteração de versão, release, merge não autorizado, comunicação externa ou envio de dados sem autorização pertinente. Não modifique controles de publicação/segurança para contornar aprovação.

## Contrato de continuidade (obrigatório)

- Para PRs empilhados, registre o HEAD e a base reais de cada PR, a ordem de integração e os bloqueios, distinguindo branch, main e publicação. Não misture evidência de diferentes SHAs. Se o acesso não permitir executar um teste, indique `não executado`; consulte Actions quando disponível.
- Mantenha o ponto de retomada compacto e acionável: estado mais recente primeiro, referência ao log/arquivo/teste falho, reprodução e próximo passo verificável. Mova evidências históricas para TESTS.md ou o relatório de domínio em vez de replicá-las no handoff. Use o checklist de PR em [.github/pull_request_template.md](.github/pull_request_template.md).

Ao terminar uma etapa relevante, antes de commit/PR ou handoff, atualize **no mesmo conjunto de mudanças** o que foi afetado:

| Arquivo | Responsabilidade |
| --- | --- |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Contratos entre módulos, fronteiras de dados e invariantes quando essas decisões mudarem. |
| [PROJECT_STATE.md](PROJECT_STATE.md) | Capacidades verificadas, branch/base, decisões técnicas vigentes e limitações atuais. |
| [ROADMAP.md](ROADMAP.md) | Prioridades, status, dependências e critérios de aceitação. |
| [CHANGELOG.md](CHANGELOG.md) | Registro cronológico do que mudou; preserve as versões anteriores. |
| [HANDOFF.md](HANDOFF.md) | Último ponto verificável, próximos passos concretos, bloqueios e retomada. |
| [TESTS.md](TESTS.md) | Evidência de execução, falhas, testes não executados e pendências. |
| [DATA_SOURCES.md](DATA_SOURCES.md) | Inventário e condições de fontes quando alteradas; link para metodologia específica. |
| AGENTS.md | Atualize somente quando uma regra permanente mudar. |

Não replique relatórios longos: mantenha a metodologia no documento de domínio em docs/ e a decisão/resumo no arquivo responsável. Use data ISO, referências a commits/PRs, links relativos e status inequívocos. Uma etapa é relevante quando altera comportamento, dados, arquitetura, testes, segurança, release ou prioridades. Se nada mudou em uma área, não fabrique entradas; registre no handoff a revisão e a ausência de alteração quando pertinente.

Antes de encerrar: confira diff, links internos, testes, segurança, dados e inconsistências entre os documentos; registre o que falta e o próximo comando/ação. Para o commit que inclui o próprio handoff, não tente gravar seu hash dentro dele: registre a base verificada e use HEAD/git log para recuperar o novo hash. O agente seguinte deve conseguir prosseguir sem histórico de chat.
