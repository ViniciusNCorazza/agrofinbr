# Revisão orientada à decisão do usuário

Revisão heurística em 08/12/2026 do código HTML das dez páginas em 0.12.0.
Não constitui pesquisa com usuários nem teste de acessibilidade formal.
Referências: [Embrapa — gestão leiteira](https://www.atermaisdigital.cnptia.embrapa.br/web/bovino-de-leite/gestao-da-propriedade),
[Embrapa — custos leiteiros](https://www.atermaisdigital.cnptia.embrapa.br/web/bovino-de-leite/custos-de-producao),
[Campo Futuro](https://cnabrasil.org.br/projetos-e-programas/campo-futuro),
[Ag Decision Maker](https://www.extension.iastate.edu/AGDm/decisiontools.html),
[FINPACK — indicadores financeiros](https://extension.umn.edu/agriculture/farm-operations-and-systems/agricultural-business-management/farm-finance/ratios-and-measurements).
As implementações são próprias; referências não representam endosso.

| Tarefa | O que já existe | Lacuna |
|---|---|---|
| Planejar safra | Orçamento por quantidade e custo unitário | Entrada por área e produtividade, custos por grupo, equilíbrio por ha |
| Terminação | Peso, rendimento, custos e venda do lote | Distinguir custo por arroba vendida e custo de ganho, diferentes sistemas de corte |
| Leite | Produção, venda, custo e equilíbrio | Categorias de custo, separar produzido/vendido e receitas acessórias, indicadores da mão de obra e terra |
| Pagar contas e dívidas | Fluxo mensal, estresse, cobertura | Destacar primeiro déficit, valor mínimo necessário e mês crítico, explicar que não é crédito aprovado |
| Investir/financiar | VPL, TIR, SAC/Price | Entrada de investimento com datas, carência e parcelas sazonais, custos explícitos |
| Risco | Distribuições triangulares e simulação | Linguagem inicial clara, explicar probabilidade condicional e hipóteses |
| Diagnóstico | Balanço e razões de renda | Interpretar índices e indicar dados necessários sem score arbitrário |
| Máquinas | Custo/hora equivalente, capacidade | Conversão do preço terceirizado por ha, disponibilidade |
| Planejamento | Otimização exata e pagamentos pela terra | Explicar objetivos e limites, ajudar a levantar premissas |
| Dados regionais | Dados públicos e JSON local | Consulta mais acessível, data e fonte visíveis |

## Próximas entregas

Primeira entrega 0.13.0: fluxo guiado de orçamento de safra por hectare,
com modo rápido e detalhamento opcional, resultado por unidade e por área,
camadas de custo, estresse e ponto de equilíbrio. Navegação por pergunta,
não sigla. As demais lacunas ainda não estão resolvidas.

Para cada nova ferramenta: indicar unidade e período em todas as entradas;
deixar claro se exemplo é fictício; mostrar primeiro resposta direta e
depois detalhes; distinguir caixa, lucro, estoque, dívida e premissas;
tratar zeros, erros e dados ausentes; verificar matemática, paridade e
interação no navegador. Manter entradas localmente e não registrar dados
pessoais ou orçamentos reais em issues públicas.

## Validação externa ainda necessária

Convidar voluntariamente produtores, técnicos e analistas a testar cenários
fictícios representativos, sem exigir cadastro. Tarefas: calcular custo/saca,
reconhecer falta de caixa, comparar pagamento pela terra, interpretar
uma margem negativa. Observar se sabem selecionar a ferramenta, inserir
unidades e interpretar a resposta sem ajuda; registrar somente dificuldades
e resultados sintéticos, com consentimento. Não coletar documentos,
nomes, valores financeiros privados ou credenciais. Não alegar adoção,
superioridade ou validação profissional antes de evidência independente.

Implementação: navegação do painel por perguntas práticas; fluxo de safra com COE total ou por sete grupos, interpretação das camadas, custo unitário e equilíbrio, vírgula decimal, cenário de estresse, CSV e encaminhamento para fluxo de caixa. Ainda é necessário testar com usuários reais e aprofundar os demais módulos.

A revisão adicional torna explícitos o primeiro mês negativo, o recurso adicional para saldo não negativo e a falta para a reserva no fluxo de caixa. No risco, destaca frequência simulada de resultados negativos, resultado médio e média dos piores 5%. Resultados e exportações antigos são removidos ao editar premissas de liquidez, risco e investimento/financiamento; o usuário recalcula explicitamente. A pecuária distingue as bases de custo e orienta a classificação de despesas, sem ainda acrescentar indicadores de arroba produzida. O financiamento continua mensal e sem carência, sazonalidade ou CET completo.

A 0.14.0 desenvolve os [indicadores práticos e crédito sazonal](practical.md). O [protocolo de validação](user-validation.md) define tarefas e resultados esperados para futuros testes voluntários; não foram recrutados participantes.

A 0.14.0 organiza a navegação por níveis prático/avançado, introduz orçamento leiteiro detalhado, ganho de terminação, crédito sazonal, conversão por hectare e interpretação patrimonial. O teste com usuários externos ainda é uma tarefa proposta.

A CI verifica também larguras de viewport de 360 e 768 pixels em Chromium, IDs únicos, rótulos dos controles e links internos. Este é um teste automatizado de layout básico, não uma auditoria WCAG ou teste em aparelho físico.

A 0.15.0 conecta safra, crédito e caixa com componentes CSV locais, separação explícita entre custos econômicos e pagamentos, escolha de liberação, e substituição de grupos completos. A validação com usuários ainda é proposta.
