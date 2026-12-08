# Evidências de necessidade e limites de validação

Revisão documental em 08/12/2026. Avalia problemas do setor, não estima
mercado endereçável, disposição a pagar ou número de usuários do AgroFinBR.
O repositório não apresentava estrelas ou forks no momento da consulta.
Testes de software aprovados não são homologação profissional.

| Área | Evidência documental | Decisão |
|---|---|---|
| Custos, margens, ponto de equilíbrio | CNA Campo Futuro; Conab; planilha Embrapa | Núcleo prioritário; conferir definições de custo e denominadores |
| Caixa, financiamento, cenários | Embrapa, Sebrae, MCR 2-2, soluções comerciais | Núcleo prioritário; cronograma e reservas explícitos |
| Comparação de atividades e referências | Embrapa, Conab e CNA | Priorizar fontes comparáveis e evitar preços presumidos |
| Pecuária e alimentação | Campo Futuro e funcionalidades comerciais de custeio | Priorizar custo por unidade e resultado; sem prescrição |
| Máquinas e arrendamento | Decisões econômicas recorrentes em parte do setor | Manter calculadoras transparentes; validar frequência |
| Seguro e proteção de preço | MAPA mantém programa e dados de seguro | Especializado; não simular apólice real sem contrato |
| Risco conjunto e otimização | Aplicações técnicas; hipóteses ainda não calibradas | Experimental; validar necessidade antes de expansão |
| Sucessão patrimonial | SENAR oferece formação sucessória | Complementar, episódico; não calcular direitos ou impostos |

## Fontes consultadas

- [Sebrae, Embrapa e INPE, pesquisa de 2020](https://agenciasebrae.com.br/inovacao-e-tecnologia/pesquisa-inedita-revela-comportamento-do-produtor-rural-841-acessam-tecnologias-digitais/):
  67,1% dos entrevistados apontaram planejamento como área desejada,
  59,7% gestão rural, 22,2% utilizavam aplicações de gestão da propriedade
  e produção. São resultados históricos de entrevistados, não taxas de 2026.
- [Campo Futuro, CNA/SENAR](https://cnabrasil.org.br/projetos-e-programas/campo-futuro):
  levantamento de custos e metodologia COE/COT com instituições de pesquisa.
  [Levantamento de pecuária e banana de junho de 2026](https://cnabrasil.org.br/noticias/campo-futuro-levanta-custos-de-pecuaria-de-corte-e-banana).
- [Conab, custos de produção](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/custos-de-producao):
  referências para produtos agrícolas e pecuários. Não redistribuir dados
  sem verificar condições, período, região, sistema e unidade.
- [Embrapa, planilha de gerenciamento rural](https://www.embrapa.br/en/busca-de-solucoes-tecnologicas/-/produto-servico/5671/planilha-eletronica-de-gerenciamento-rural):
  análise econômica integrada de cultivos e criações sem internet.
- [Banco Central, Resolução CMN 4.883, MCR 2-2](https://www.bcb.gov.br/estabilidadefinanceira/exibenormativo?numero=4883&tipo=Resolu%C3%A7%C3%A3o+CMN):
  orçamento de aplicação com espécie, valor e época dos gastos, discriminação
  de empreendimentos. Referência de estrutura, não atestado de atendimento
  regulatório; consultar redação vigente e política da instituição.
- [MAPA, Programa de Seguro Rural](https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/seguro-rural/produtores-beneficiados/):
  existência de contratação real, não demanda comprovada pelo simulador.
- [SENAR-SP, sucessão familiar](https://cnabrasil.org.br/noticias/senar-sp-lanca-programa-de-sucessao-familiar-rural):
  formação específica desde 2024.
- [Aegro, gestão rural](https://aegro.com.br/solucoes/gestao-rural/) e
  [JetBov, funcionalidades](https://jetbov.com/planos-e-precos-v2/):
  produtos comerciais oferecem orçamento, custos, caixa e relatórios.
  Páginas de fornecedores não demonstram participação de mercado.

## Validação matemática e metodológica

Aritmética de custos: COE = custos operacionais e administrativos
desembolsáveis mais juros de giro; COT acrescenta depreciação e remuneração
não contabilizada; CT acrescenta custos de oportunidade. Os critérios
devem ser explicitados e não confundidos com metodologia específica de
cada fonte. Caixa não é margem; juros, principal, aportes, custos imputados
e receitas precisam ser reconciliados separadamente.

A cobertura de dívida calculada pelo AgroFinBR é uma razão simplificada
de caixa, não um índice bancário padronizado. Simulações de juros usam
taxas efetivas e calendário hipotético, sem CET, tarifas, regras de linhas
ou datas contratuais. Risco triangular e choques comuns são premissas,
não previsões calibradas. Sucessão econômica não é partilha legal.

A comparação multicenário deixa explícito caixa inicial e diferenças de
premissas. Não atribui causalidade às diferenças, nem classifica crédito.
Resultados de módulos não são adicionados ao fluxo de caixa.

## Critérios antes de novas funcionalidades

Revisar casos com referências independentes e teste com usuários reais
voluntários, conforme user-validation.md e review-protocol.md. Medir
conclusão correta de tarefas, tempo, necessidade recorrente e intenção
de repetir o uso. Validar preços/unidades, conciliar com planilhas de
referência e documentar divergências. Não publicar dados privados, não
comprar métricas, não afirmar certificação ou demanda validada sem evidência.

## Comercialização e proteção de preços

[Revisão de produtos B3 e aplicativos de comercialização](hedge.md). A oferta existente de ferramentas de custos, venda e hedge confirma relevância do problema, não adoção do AgroFinBR. Priorizar preço efetivo, volume livre, contratos inteiros, riscos de base/volume/caixa e explicações em linguagem prática. Validar com produtores e profissionais de commodities.
