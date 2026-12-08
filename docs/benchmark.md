# Referências de produto e prioridades de implementação

Levantamento qualitativo em 08/12/2026. A seleção combina software livre,
software licenciado e metodologias institucionais públicas. Não constitui
teste comparativo de precisão, desempenho, cobertura, adoção ou segurança.
Estrelas e forks são sinais de interesse, não contagem de usuários.

## Software livre: interesse público no GitHub

Dados consultados pela API pública do GitHub na data do levantamento.

| Repositório | Estrelas | Forks | Licença indicada |
|---|---:|---:|---|
| [farmOS](https://github.com/farmOS/farmOS) | 1398 | 374 | GPL-2.0 |
| [Pyomo](https://github.com/Pyomo/pyomo) | 2580 | 617 | NOASSERTION na API; conferir texto de licença antes de integrar |
| [numpy-financial](https://github.com/numpy/numpy-financial) | 417 | 112 | BSD-3-Clause |
| [agrobr](https://github.com/bruno-portfolio/agrobr) | 125 | 23 | MIT |
| [AgroFinBR](https://github.com/ViniciusNCorazza/agrofinbr) | 0 | 0 | MIT |

- [Modelo farmOS](https://farmos.org/model/): separar registros produtivos,
  ativos, quantidades e planos. Aplicar a ideia com esquema local mínimo e
  interoperável, sem copiar implementação GPL para o pacote MIT.
- [Pyomo](https://github.com/Pyomo/pyomo): inspiração para modelar alocação de
  terra, capital, trabalho e outros recursos sujeitos a restrições. Caso uma
  integração seja feita, que seja opcional, com solver e licença verificados.
  Não prometer solução global para modelos fora do escopo do solver.
- [numpy-financial](https://github.com/numpy/numpy-financial): referência
  independente para confrontar VPL, TIR convencional e prestações. Testes
  diferenciais devem comparar períodos, sinais e arredondamento equivalentes.
  Dependência de desenvolvimento opcional, não de execução.
- [agrobr](https://agrobr.dev/docs/): interoperar com exportações tabulares e
  proveniência de dados; validar contrato da versão 2.x e unidades antes de
  aceitar entradas. A licença do código não se estende automaticamente às
  fontes de preços e demais dados; consultar a documentação de licenças e
  termos dos provedores. Não redistribuir conjuntos restritos.

## Referências institucionais e adoção

- [FINPACK / FINBIN](https://cffm.umn.edu/tools), Universidade de Minnesota:
  planejamento, demonstrações financeiras, crédito e benchmarking.
  O [programa de benchmarking](https://cffm.umn.edu/about/initiatives/benchmarking)
  informa mais de 4000 propriedades participantes em mais de 20 estados.
  Aprender com [indicadores financeiros](https://extension.umn.edu/agriculture/farm-operations-and-systems/agricultural-business-management/farm-finance/ratios-and-measurements):
  capital de giro, liquidez, solvência, rentabilidade e eficiência.
  Não importar limiares de classificação de crédito dos EUA.
- [RuralInvest](https://www.fao.org/investment-centre/solutions/capacity-development-CD4I/ruralinvest/en),
  FAO: ferramenta de planejamento de negócios e investimentos rurais. A FAO
  relata apoio a mais de mil agronegócios em 15 países no período de cinco
  anos mencionado na página. Inspirar um roteiro de premissas, projeções,
  sensibilidade e relatório, sem copiar o software ou alegar aprovação da FAO.
- [Campo Futuro](https://cnabrasil.org.br/projetos-e-programas/campo-futuro),
  CNA/Senar: levantamento de custos de sistemas típicos, com participação de
  produtores em mais de 410 municípios, e metodologia de COE, COT e CT.
  Inspirar cálculos originais com referência e premissas explícitas: COE
  para desembolsos operacionais pertinentes; COT acrescenta depreciação e
  pró-labore; CT acrescenta custos de oportunidade. Não reproduzir planilhas,
  bases restritas ou presumir que o modelo é oficial/certificado.
- [Ag Decision Maker](https://www.extension.iastate.edu/Agdm/decisiontools.html),
  Iowa State University: orçamento por atividade, arrendamento, máquinas
  e [orçamento parcial](https://www.extension.iastate.edu/Agdm/wholefarm/html/c1-50.html).
  Calcular o efeito incremental de receitas adicionadas, custos evitados,
  custos adicionais e receitas perdidas, sem misturar caixa e resultado
  econômico. Não importar preços ou coeficientes dos EUA como padrões brasileiros.
- [ATeG](https://cnabrasil.org.br/noticias/senar-ultrapassa-500-mil-propriedades-atendidas-pela-ateg):
  Senar informa mais de 500 mil propriedades atendidas cumulativamente até
  março de 2026. Não é um concorrente de software: demonstra demanda por
  acompanhamento técnico e gerencial. Priorizar uso didático por técnicos
  e produtores, com revisão real de metodologia e usabilidade.

## Sequência recomendada (não implementada nesta revisão)

| Prioridade | Entrega | Critério de aceitação |
|---|---|---|
| P0 | Custos COE/COT/CT e orçamento parcial | Separar despesas de caixa, depreciação, trabalho do gestor e oportunidade; reconciliar margens, evitar dupla contagem e testar caso com margem de caixa positiva e lucro econômico negativo |
| P0 | Propriedade com várias atividades | Consolidação de receitas e despesas, custos comuns explícitos, transferências internas eliminadas; reconciliar total com atividades; manter período e unidade |
| P0 | Balanço e indicadores financeiros | Ativos e passivos correntes/não correntes, patrimônio, capital de giro, liquidez corrente e endividamento; denominadores zero indefinidos; não inventar score |
| P1 | Orçamentos de máquinas, arrendamento e capacidade de pagamento | Custo incremental e de oportunidade, cronogramas e testes contra valores de referência; não presumir regras oficiais de crédito |
| P1 | Interoperabilidade com agrobr | Adaptador opcional, contrato de campos/unidades/períodos e proveniência; dados permitidos; nenhum orçamento privado enviado |
| P1 | Relatório consolidado local | Hipóteses, unidades, fonte, demonstrativos, limitações e exportação; validar acessibilidade, entrada inválida e segurança |
| P2 | Otimização de recursos e risco conjunto | Restrições de terra/trabalho/capital, resultados verificáveis, casos inviáveis, alternativas; dependência entre atividades explícita e não calibrada automaticamente |

## Limites

O AgroFinBR está em fase inicial. A vantagem pretendida é a união de métodos
econômicos brasileiros, análise financeira e ferramentas locais acessíveis,
não superioridade já demonstrada. Não foi realizado benchmark independente
ou medição de usuários ativos. Ideias e fórmulas públicas podem orientar
implementações próprias; código, dados, imagens, planilhas, textos e marcas
exigem respeito às licenças e direitos aplicáveis. Não há endosso, parceria
ou certificação de nenhuma das instituições citadas.
