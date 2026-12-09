# Auditoria técnica e funcional — rodada de 09/12/2026

## Escopo e método

Baseline: commit `4ea83711e39e1225698ecc0da65555355a9ab978` (PR #10).
Inventário: 38 arquivos Python em src/agrofinbr (inclui inicialização e CLI),
18 páginas HTML, 40 arquivos de testes Python, 20 testes CJS, 30 scripts e
16 workflows. A revisão foi conduzida por inspeção de código e evidências
automatizadas, sem acesso a dados pessoais, infraestrutura administrativa
ou dispositivos físicos. Não constitui auditoria por uma empresa externa,
certificação de segurança, revisão agronômica, contábil ou bancária.

Baseline: [unitários](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48300136309),
[navegador](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48300136471),
[privacidade](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48300136337),
[distribuição](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48300136433),
[fontes históricas](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48300136234),
[deploy](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48300134206):
conclusão success no GitHub. Esses resultados são anteriores às novas correções.

## Matriz de escopo

| Grupo | Módulos/páginas | Verificações e limites |
|---|---|---|
| Orçamento e custos | finance, economics, crop, livestock, practical; index, custos, safra, pecuaria | Cálculos, casos extremos, paridade quando implementada, importação de referência Conab |
| Crédito e investimento | credit, investment, seasonal_credit, debt_schedule, integration, cashflow, budget_io; investimentos, liquidez | Amortização, fluxo, insuficiência, cenários e arquivos |
| Planejamento e propriedade | planning, machinery, leasing, diagnosis, wholefarm, farm_io; planejamento, maquinas, propriedade | Certificado exato do simplex, alocação, capacidade, custos e diagnóstico |
| Risco e decisão | risk, portfolio, succession, decision, scenarios, hedge; risco, continuidade, decisoes, hedge | Dependência, simulação, estresse, resultado, limites de proteção; sem calibração externa |
| Projetos e relatórios | project, study, reporting; projeto, comparar | Esquemas, reconciliação, duplicação de modelos, transferências, relatórios |
| Fontes e mercado | http, bcb, sidra, regional, market, market_history, market_intelligence, price_profile; mercado, painel | Contratos, tipos, unidades, datas, procedência, arquivos, gráficos, índices |
| Entrada e navegação | __init__, __main__, cli; atividades e todas as páginas | Inventário de API e rotas, testes unitários e de integração, distribuição e política de privacidade |

A matriz identifica o escopo e os testes existentes, não afirma inspeção
exaustiva linha a linha ou validação independente de toda fórmula. O
novo teste estrutural cobre todas as páginas, inclusive a diretoria de
atividades antes ausente do smoke inicial. A inspeção estática preliminar
encontrou 265 links internos e uma âncora ausente; não encontrou IDs
duplicados, atributos de evento inline ou labels explícitos sem destino.

## Achados e ações

| ID | Prioridade | Falha / risco | Correção nesta branch |
|---|---|---|---|
| AUD-01 | Alta | Índice CEPEA só conferia estrutura, contagem, limites temporais e último valor. Alteração de um valor interior podia passar. | SHA-256 dos bytes de cada um dos 31 JSON normalizados, distinto do hash da fonte bruta; verificar antes de parsear, sem alteração das observações. |
| AUD-02 | Alta | Resposta histórica sem tamanho declarado podia ser acumulada antes de rejeição. | Leitura em fluxo com limite de 2 MiB efetivos e limite de 30 s por requisição; rejeição do produto se uma partição falhar. |
| AUD-03 | Média | JSON numérico podia transbordar para infinito ou subfluir para zero; Python 3.10 não tem o mesmo limite padrão de comprimento de inteiro. Erros de leitura HTTP podiam vazar detalhes. | Limite explícito de token, rejeitar overflow/underflow e sanitizar HTTPException. |
| AUD-04 | Média | SIDRA convertia valor e unidade de tipos incorretos em texto; ausência indevidamente confundida com erro de esquema. | Exigir strings para V/MN, preservando marcadores legítimos de ausência. |
| AUD-05 | Média | Fórmula de Fisher subtraía 1 de fator muito próximo de 1, eliminando retornos pequenos. | Expressão algebricamente estável com 40 dígitos; comparação com razões exatas Fraction. |
| AUD-06 | Média | Filtros enumerados de CI podiam omitir mudanças em módulos novos ou não listados; diretório de atividades fora do smoke inicial. | Gatilhos abrangentes e inventário dinâmico obrigatório; adicionar smoke de atividades. |
| AUD-07 | Baixa | Âncora de algodão em pluma ausente no HTML, apesar de seleção por JS. | Completar âncoras estáticas de todo catálogo, validar todos os destinos internos e rótulos. |

## Verificação e critérios de aceitação

- `python -m unittest discover -s tests -v` nas versões Python 3.10 a 3.13.
- Novos oráculos: 504 pares de taxas via Fraction exato; 120 cenários de PRICE
  via soma independente dos fluxos descontados. Dados sintéticos, não cotações.
- `python scripts/check_site_structure.py`: todas as páginas, destinos e
  âncoras locais, rótulos, CSP e hash dos scripts, sintaxe de JS.
- Testes de mercado: hashes SHA-256 dos 31 arquivos, regressão de uma
  observação intermediária alterada, resposta em fluxo acima do limite,
  recuperação após erro, 417 séries e 63 categorias.
- Testes existentes: paridade numérica, casos extremos, gráficos, benchmark,
  responsividade em cinco larguras, E2E local, build e privacidade.
- A branch só poderá ser integrada após os quatro grupos de CI concluírem
  com sucesso; resultados do head final serão registrados no PR. Não
  declarar aprovação antes de evidência.

## Limitações e prioridades

Não houve verificação manual de todos os caminhos de interação, todas as
combinações de parâmetros, tecnologias assistivas, zoom, impressão ou
outros motores de navegador. Sem auditoria de dependências externas
opcionais em todas as versões ou teste de penetração de infraestrutura;
não afirmar ausência de vulnerabilidades. Os limites do hash são
correspondência com a base versionada, não autenticação da fonte original.
O processamento local permanece; modelos e fórmulas continuam experimentais.
Não foram adquiridos novos preços. 29 categorias sem preços e 724 abas de
custos em revisão permanecem pendentes; validação do diesel ANP e
normalização pecuária exigem análise própria. A base de custos local não é
publicada. O calendário exato de vencimentos e direitos de B3/DERAL
continuam condicionados à fonte/autorização. Próxima rodada: revisão
metodológica independente de cálculos por domínio, acessibilidade e
matriz Firefox/WebKit, análise dos limites de consumo e da duplicação de
código com preservação offline, revisão de fontes/dados e desempenho em
dispositivos reais. Sem nova versão PyPI.

Referências técnicas: [OWASP Input Validation](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html),
[MDN Web Crypto SHA-256](https://developer.mozilla.org/en-US/docs/Web/API/SubtleCrypto/digest),
[Python JSON](https://docs.python.org/3.13/library/json.html),
[WCAG Reflow](https://www.w3.org/WAI/WCAG22/Understanding/reflow),
[roteiro de revisão independente](review-protocol.md).
