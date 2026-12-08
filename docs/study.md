# Estudo comparativo de uma propriedade

A versão em desenvolvimento permite reunir até quatro alternativas de um
mesmo planejamento rural, preservando arquivos de caixa V1/V2 existentes.
O estudo é um novo envelope versionado: não altera a estrutura do projeto
de caixa nem torna as calculadoras antigas incompatíveis.

## Fluxo local

1. Crie e salve cada alternativa de caixa em projeto.html; mantenha os
   mesmos inícios de períodos (até seis exercícios de 12 meses).
2. Em continuidade.html, calcule o risco conjunto e/ou a continuidade
   patrimonial e baixe as premissas confirmadas (JSON), escolhendo o mesmo
   período de referência para todos os módulos. Não inclua dados pessoais.
3. Combine os arquivos pelo comando local abaixo. Use "-" no lugar do
   arquivo de módulos se não quiser incluir essas análises em uma alternativa.

    agrofinbr study-pack --baseline base --case base caixa-base.json modulos-base.json --case alternativa caixa-alt.json modulos-alt.json > estudo.json

4. Gere o relatório detalhado ou a visão de produtor. Abra o HTML localmente
   e use a impressão do navegador para gerar PDF, se desejar.

    agrofinbr study-report estudo.json --html --audience analyst > analise.html
    agrofinbr study-report estudo.json --html --audience producer > produtor.html

Para testar sem dados privados:

    agrofinbr study-template > exemplo-estudo.json
    agrofinbr study-report exemplo-estudo.json

O estudo contém apenas premissas; resultados são recalculados e nunca
considerados como lançamentos de caixa. O comando não sobrescreve os arquivos
de origem. Não envie arquivos de propriedades reais ao repositório.

## Contrato de arquivos

JSON exclusivamente de arrays e strings, até 2 MiB por estudo, 256 KiB
por projeto incorporado, 64 KiB por arquivo de módulos avulso, quatro
alternativas e dois milhões de avaliações atividade-amostra por estudo.
Códigos de cenário seguem o padrão do projeto de caixa. O cenário base
é indicado explicitamente e precisa existir.

    ["agrofinbr-study-v1", "base", [[codigo, projeto_caixa, modulos_ou_array_vazio], ...]]
    modulos = ["agrofinbr-modules-v1", periodo_AAAA_MM, risco_ou_array_vazio, sucessao_ou_array_vazio]
    risco = [amostras, semente, alvo, [custo_min, custo_moda, custo_max], [atividade, ...]]
    atividade = [codigo, [[q_min,q_moda,q_max],[p_min,p_moda,p_max],[cv_min,cv_moda,cv_max],[cf_min,cf_moda,cf_max]], acoplamento, peso_comum]
    sucessao = [[ativos_liquidos, ativos_nao_liquidos, passivos, divida_imediata, custos, reserva], [[codigo, participacao_pb, fracao_em_dinheiro_pb], ...]]

Todos os números são strings decimais sem expoente, ponto decimal; amostras,
semente e pontos-base são inteiros. Limites numéricos são os dos respectivos
módulos, exceto o alvo do estudo, limitado a 1e16 em valor absoluto.
Os módulos devem apontar para um início de período presente no projeto
e igual entre alternativas. Não são fluxos anuais ou direitos legais inferidos.
A sucessão usa uma data de referência indicada, não datas de vencimento
ou alocação automática dos pagamentos.

## Interpretação

A comparação calcula caixa final, insuficiência frente à reserva, primeiro
mês com saldo negativo, cobertura simplificada e dívida futura conhecida,
preservando informação ausente. Variações são alternativa menos base, sem
ranking de crédito. Não se presume continuidade do caixa entre exercícios.

As frequências de prejuízo e de resultado abaixo de alvo são diferenças
descritivas de simulações, não probabilidades de uma alternativa superar
outra. Apenas alvos idênticos permitem diferença da frequência abaixo do
alvo; ausência de um módulo permanece desconhecida. Sementes, amostras e
hipóteses aparecem em cada detalhamento. A necessidade de caixa na
sucessão é apresentada separadamente dos orçamentos. Compare unidades,
períodos e condições equivalentes; nenhuma avaliação legal ou aprovação
de crédito é realizada.

O relatório para produtor destaca perguntas práticas e caixa; a visão
de analista explicita cobertura e compromissos futuros na síntese. Ambas
preservam os detalhamentos, premissas e limites. Os testes verificam
aritmética manual, comparabilidade, ausência de módulos, limites de
trabalho, roundtrip de JSON e saída local. Revisão externa profissional
e validação de uso real continuam pendentes.

A comparação explicita caixa inicial, reserva e choques. A diferença de fluxo líquido exclui o caixa inicial. A diferença de insuficiência no estresse não é calculada se reserva ou choques diferirem; a diferença de insuficiência patrimonial requer reserva igual. Os valores individuais continuam visíveis. Igualdade de premissas não comprova equivalência de riscos ou adequação profissional.

## Comparação diretamente no navegador

Abra [Comparar cenários](https://viniciusncorazza.github.io/agrofinbr/comparar.html) pelo painel. Substitua os projetos fictícios por arquivos de caixa locais, acrescente módulos opcionais e selecione a referência. Após cada edição, calcule novamente para habilitar impressão e download. O JSON exportado usa o mesmo esquema do comando study-report. O resumo visual mostra caixa, reserva, dívida, comparabilidade e módulos, enquanto o relatório HTML da API preserva detalhamento adicional. Os modelos internos de caixa e módulos são reutilizados dos simuladores existentes, com verificação de sincronização e paridade em CI. Limites de trabalho permanecem explícitos. Não há comunicação de rede pelo código.

O assistente Minha fazenda cria componentes vazios a partir das atividades escolhidas no próprio projeto de caixa V2. Preencha os lançamentos e confira os componentes sem valores antes de interpretar ou comparar cenários; nenhum custo, receita, endividamento ou recomendação é inferido.
