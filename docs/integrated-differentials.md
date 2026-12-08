# Risco conjunto, continuidade patrimonial e relatório

Módulos experimentais (0.16.0 em desenvolvimento). Todos os dados e hipóteses são
declarados pelo usuário; não são recomendações financeiras, pareceres jurídicos
ou análises de crédito aprovadas. Não há dependências novas.

## Risco conjunto de atividades

Simule de uma a vinte atividades simultâneas, no mesmo período e moeda.
Cada resultado usa quantidade × (preço − custo variável unitário) − custo fixo.
Some os resultados e deduza o custo compartilhado apenas uma vez. Exclua
transferências internas dos componentes. Use distribuições triangulares e
pesos de choque comum entre 0 e 1. A cada simulação, cada atividade seleciona
independentemente o vetor compartilhado ou um vetor próprio conforme seu peso.
Peso 1 significa ranks compartilhados, não necessariamente resultados iguais;
peso 0 significa ranks privados. O acoplamento interno preço/quantidade é
preservado. Esses pesos não são correlações de Pearson nem estimativas
estatísticas de risco climático. A distribuição do custo compartilhado é
independente. A frequência abaixo do alvo usa comparação estrita.

A simulação retorna percentis, média dos piores 5%, frequências empíricas
de prejuízo, frequência de alguma atividade negativa, resultado por atividade,
erro padrão de Monte Carlo e parâmetros para reproduzir a análise. Não
estima insolvência, liquidez mensal, probabilidade de inadimplência ou
probabilidade calibrada de eventos. O ordenamento das atividades integra
o contrato de reprodução (gerador xorshift32-portfolio-v1, até 50 mil amostras).

## Continuidade patrimonial

Informe ativos líquidos e não líquidos, passivos totais, parcela de dívida
a liquidar imediatamente, custos de transferência já estimados, reserva
mínima e participações econômicas hipotéticas. Use códigos genéricos,
não nomes. Um ponto percentual corresponde a 100 pontos-base; a soma
das participações deve ser 10.000 pontos-base. A parcela em dinheiro de
cada participação também é expressa em pontos-base.

Patrimônio líquido após custos = ativos − passivos − custos informados.
Só o patrimônio positivo é distribuível; caso negativo, o déficit é
evidenciado. A divisão usa centavos e maiores restos; o pagamento em
dinheiro é arredondado a centavos e o restante é equivalente não monetário.
Caixa após usos imediatos = ativos líquidos − dívida devida agora − custos
− pagamentos em dinheiro. A insuficiência frente à reserva não presume
venda de terra, financiamento ou distribuição de ativos específicos.

Exemplo manual: R$ 100.000 em ativos líquidos, R$ 900.000 não líquidos,
R$ 200.000 em passivos (R$ 100.000 imediatos), R$ 50.000 em custos e reserva
de R$ 20.000. Duas participações de 50%, uma paga integralmente em dinheiro:
patrimônio após custos R$ 750.000; pagamento R$ 375.000; caixa após usos
−R$ 425.000; insuficiência frente à reserva R$ 445.000.

Não calcula ITCMD, legítima, meação, impostos, avaliação de terra ou efeitos
societários. As participações são hipóteses financeiras, não direitos
hereditários. Procure profissionais habilitados para casos reais.

## Relatório profissional local

O comando abaixo gera HTML autônomo em UTF-8 com indicadores base/estresse,
saldos mensais, componentes, referências CONAB e pagamentos futuros
conhecidos ou desconhecidos. Abra o arquivo localmente para visualizar ou
imprimir; ele não carrega recursos externos.

    agrofinbr project-report projeto.json --html > relatorio.html

A API project_report_html aceita um ProjectReport calculado por analyze_project
e, opcionalmente, PortfolioRisk e SuccessionReport. Os módulos opcionais
são apresentados separadamente: não pressupõem reconciliação com os dados
de caixa. O relatório inclui hipóteses de risco e limitações de sucessão.

Exemplo executável: examples/integrated_differentials.py.

## Verificação independente da implementação

Os testes de referência utilizam aritmética manual e relações analíticas,
sem chamar o algoritmo de produção para obter o valor esperado. A variância
teórica da soma de duas triangulares (0,1,2) é 1/3 sob independência e 2/3
sob ranks idênticos. Um problema de planejamento com três recursos tem
limite superior manual de 15 e solução (5,3,7), demonstrada por soma das
restrições. Esses casos, limites, reconciliação de centavos e escaping do
HTML são verificações internas com referências independentes do algoritmo;
não constituem validação por profissional externo.

Ainda são necessários: revisão de sucessão por profissionais contábil/jurídico,
calibração de risco em estudos reais, teste de impressão e acessibilidade
em navegadores e avaliação com usuários. Consulte review-protocol.md.

## Interface local no navegador

Abra continuidade.html pelo painel agrofinanceiro. As participações são exibidas
em percentual e convertidas em pontos-base com duas casas decimais. O cálculo
patrimonial usa centavos inteiros (BigInt). O risco usa os mesmos ranks e semente
do modelo Python, com somas compensadas. A impressão de cada cenário inclui
premissas e resultados; alterações invalidam resultados anteriores. O HTML do
projeto integrado continua disponível pelo comando project-report --html.
Nenhum dado é enviado, persistido ou utilizado para criar um cadastro.

## Comparar alternativas completas

O [estudo comparativo](study.md) incorpora projetos de caixa existentes e premissas opcionais dos módulos, em arquivo versionado separado, com relatórios para produtor e analista. Não confunde risco operacional, saldo de caixa e liquidação patrimonial.
