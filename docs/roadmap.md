# Qualidade e posicionamento do AgroFinBR

Objetivo: uma camada de análise agrofinanceira brasileira de código aberto,
reproduzível, com hipóteses auditáveis e acesso local no navegador e Python.
Não competir pelo número de fontes de dados nem afirmar superioridade sem
evidências. O projeto está em fase experimental.

## Projetos complementares e referências

| Projeto | Força reconhecida | Prioridade para o AgroFinBR |
|---|---|---|
| [agrobr](https://agrobr.dev/) | Dados agrícolas e econômicos brasileiros | Interoperar com dados tabulares públicos sem duplicar toda a infraestrutura |
| [NumPy Financial](https://pypi.org/project/numpy-financial/) | Cálculos financeiros consolidados | Validar fórmulas contra casos conhecidos, explicitar unidades e convenções |
| [FARMSIM](https://blackland.tamu.edu/models/farmsim/) | Simulação estocástica de sistemas produtivos | Análise de orçamento e risco simples, transparente, sem alegar equivalência |
| [Embrapa](https://www.embrapa.br/) | Metodologias agropecuárias e instrumentos de gestão | Documentar hipóteses zootécnicas e solicitar revisão especializada |

Esta comparação qualitativa não é um benchmark de desempenho, cobertura,
precisão ou adoção. Não há superioridade geral demonstrada.

## Critérios para evoluir

1. Precisão: casos analíticos, limites, reconciliação contábil e paridade
   entre implementações. Testes de referência independentes e revisão externa.
2. Utilidade: tarefas reais de estudantes, analistas e produtores;
   documentação de unidades, exemplos reproduzíveis e feedback público.
3. Privacidade: processamento local, proteção da distribuição, políticas
   claras, sem dados pessoais nem coleta de métricas individuais.
4. Manutenção: CI, compatibilidade Python, versões sem quebra injustificada,
   documentação, segurança de dependências e releases verificadas.
5. Integração: dados públicos com proveniência, validação de unidade,
   período, região e licenças; sem inventar séries ou dados.
6. Adoção: contribuições, issues e citações legítimas, nunca atividade
   artificial para inflar métricas.

Próximas tarefas: ampliar a importação de orçamentos tabulares além do contrato CSV fixo; ampliar os testes em navegador real para interações e acessibilidade;
comparar resultados com referências independentes; buscar revisão
metodológica e experiência de usuários. Evitar confundir número de testes
com maturidade ou relevância comprovada.

A CI também inclui comparação numérica Python/JavaScript do risco e um smoke test com Chromium instalado no ambiente de testes, sem abrir páginas externas. O teste de navegador verifica a renderização inicial, não cobre todas as interações ou acessibilidade.

A versão 0.8.0 estabelece um contrato de orçamento CSV com importação local e uma verificação em Chromium de importação válida, rejeição de fórmulas e download local. Ainda não cobre importação XLSX, acessibilidade completa ou todos os navegadores.

A interface de painel agrega navegação, amostra pública regional, importação local de JSON e comparação descritiva de produtividade. Não há sincronização de orçamentos entre calculadoras, atualização automática de indicadores ou decisão de crédito.

## Pesquisa de referências e sequência de entregas

Consulte [benchmark qualitativo e prioridades](benchmark.md) (08/12/2026).
Priorizar custos COE/COT/CT, orçamento parcial, consolidação de atividades e
indicadores de balanço antes de ampliar a quantidade de calculadoras. Integrar
fontes externas apenas com contratos, unidades e licenças validados. As próximas
entregas ainda não estão implementadas nesta revisão.

A versão 0.10.0 em desenvolvimento inicia os custos econômicos COE/COT/CT e orçamento parcial com metodologia documentada em [custos econômicos](economics.md). Consolidação de atividades e balanço patrimonial continuam pendentes.

A versão 0.11.0 reúne consolidação de atividades e diagnóstico financeiro em [propriedade integrada](whole-farm.md). A primeira versão limita-se a transferências consumidas no período, pesos comuns de rateio, balanços resumidos e indicadores de renda anual; não substitui contabilidade ou análise bancária.

A mesma versão inclui [máquinas agrícolas](machinery.md), inspirada nas referências de Iowa State, com capacidade operacional, custos anuais equivalentes e horas de igualdade. Próximas etapas: ampliar análise de arrendamento e planejamento com restrições de recursos.

A interface de máquinas inclui avisos de capacidade, cruzamento de custos e detalhamento, com validação numérica e interação Chromium. Continua sendo um modelo estático de custos anuais, não otimização de frota ou simulação de janelas climáticas.

A 0.12.0 inicia [otimização de recursos e uso econômico da terra](planning.md), com simplex racional e certificado, até oito atividades e recursos, sem variáveis inteiras, rotação, risco conjunto ou previsão de preços. O comparador de pagamentos não classifica contratos segundo a legislação brasileira.

A interface de planejamento usa um método geométrico exato independente do simplex para dois cultivos e três recursos, além de comparação de dois cenários de remuneração da terra. Próximos pontos de qualidade: confrontar instâncias maiores com solucionador externo independente, validar unidades e premissas com usuários e revisar acessibilidade em outros navegadores.

A 0.13.0 prioriza tarefas reais do usuário: [revisão heurística](usability.md) e [orçamento de safra](crop-season.md). Não equivale a teste com produtores. Priorizar compreensão e integração dos módulos antes de novos modelos.

Novos modelos de decisão e cronogramas datados: [metodologia](decision.md), [projeto](project.md). Validação técnica externa, dados comparáveis de custos e formulação nutricional por profissionais permanecem abertas.

A 0.16.0 acrescenta a interface de decisão e a comparação direta de razões econômicas com o painel IBGE. [Roteiro de revisão independente](review-protocol.md); não houve ainda revisão profissional externa.

A versão 0.16.0 em desenvolvimento amplia [decisões integradas](integrated-differentials.md): risco conjunto com choques comuns explícitos, liquidez de sucessão patrimonial hipotética e relatório HTML estático exportável. As verificações matemáticas não equivalem a revisão externa; permanecem pendentes calibração de riscos, análise jurídica, teste de impressão/acessibilidade e validação com usuários.

A interface local de continuidade patrimonial e risco conjunto inclui edição de atividades, distribuição hipotética, resultados e impressão de cada cenário. A paridade entre Python e JavaScript e a renderização Chromium são verificadas na CI; a avaliação externa de adequação permanece necessária.

O estudo comparativo versionado reúne até quatro alternativas com períodos alinhados, baseline explícito, relatórios locais para produtor e analista e preservação dos projetos V1/V2. A adequação profissional e a calibração externa continuam abertas.

## Prioridade orientada a demanda (08/12/2026)

Consulte [evidências de necessidade e critérios de validação](market-validation.md). Priorizar orçamento de safra/pecuária, liquidez sazonal, crédito, comparações simples e exportação. Manter Monte Carlo, sucessão e otimização como ferramentas avançadas experimentais; não ampliar esses módulos antes de avaliação com usuários. A comparação exibe premissas e evita diferenças de insuficiência sob reservas/choques distintos. Não confundir evidência setorial com adoção do projeto.

A comparação multicenário passou a ter interface local com importação/exportação do esquema de estudo, cálculos reutilizados dos módulos existentes e síntese imprimível. O painel prioriza custos, caixa e crédito, deixando módulos especializados em modo avançado. [Piloto voluntário](pilot.md): avaliar tarefas centrais antes de investir em novos modelos. A validação externa permanece pendente.

Hedge BRL de boi gordo e milho: [métodos e limites](hedge.md). Não incluir soja em USD ou café com entrega física como se fossem BGI/CCM. Próximas prioridades: controle de exposição comercial por vencimento, importação explícita de volume/custos, cenários de base e volume e integração de pagamentos datados. Calibração e avaliação profissional pendentes.

Mercado agropecuário: [séries, fontes e ciclos](market.md). Priorizar fonte licenciada para atualização pública automática, maior cobertura histórica, validação de adaptador real e observações de abate, rebanho e progresso regional. Não anunciar dados diários ou fase de ciclo atual sem evidência datada.

Históricos: priorizar Conab físico e B3 futuro com acesso autorizado. DERAL como complemento histórico PR. Conversão XLS, importação incremental, curva por data e contrato, filtros de longo prazo, IPCA e sazonalidade. Pendentes: cobertura completa Conab, licença e fornecimento automático B3, atualização pública e verificação externa dos ciclos. Não confundir suporte de importação com base preenchida.

Interface: painel com dois percursos, diretório por atividade e assistente de estrutura V2, alerta para componentes sem valores. Calculadoras existentes e navegação preservadas. Próximos passos: pressupostos produtivos e econômicos integrados com conversão explícita, feedback de usuários e atualização de séries autorizadas.

Cobertura histórica: revisão limitada de resumos oficiais Conab com validação de referências e unidades, sem publicação automática dos candidatos. Visualizador DERAL+IPCA gerado localmente em um único HTML, sem alterar o feed público. Atualização de contexto de mercado de 01/12/2026 separada das cotações e do ciclo biológico. A coleta pública completa permanece pendente.

A revisão de 08/12/2026 aprovou 550 preços de 30 boletins (19 séries físicas, fevereiro a outubro). Recorte incorporado à página de mercado com proveniência e lacunas explícitas. Restam dez boletins incompatíveis e ampliação para anos anteriores e publicações mais recentes; a B3 ainda depende de fornecimento autorizado.

0.17 em desenvolvimento: 9702 preços adicionais estaduais via Painel Commodities, relações de troca por data e evidência trimestral IBGE de 1997–2026. Mantidas quarentenas para divergências/unidades, atribuição dupla e fontes distintas. Solicitar exportação integral Conab e acesso autorizado B3; continuar testes externos e melhorar navegação.

Revisão 0.17: progresso nacional de lavouras de 07/12/2026; 389 meses oficiais IPCA incorporados; todas as 37 abas mensais da planilha DERAL revisada convertidas localmente em 38 séries (12.345 preços). Prioridade restante: autorização, aquisição e particionamento do acervo integral Conab/B3, atualização da produção regional, testes reais com voluntários. Sem publicação automática dos candidatos.


## Auditoria técnica e funcional — 09/12/2026

Ver [registro da auditoria](auditoria-tecnica-2026-12-09.md). Critérios: inventário automático das páginas, verificação de links/âncoras, CSP e sintaxe, matriz completa Python/JS/Chromium e conferência dos bytes das bases de preços normalizadas. Prioridades remanescentes: testes de acessibilidade com teclado, zoom e tecnologias assistivas; navegadores e dispositivos adicionais; revisão metodológica externa por módulo; normalização de custos e expansão das fontes autorizadas; centralização controlada de modelos duplicados, sem perder funcionamento offline. Não confundir testes automatizados com certificação.
