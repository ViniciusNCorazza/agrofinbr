# Revisão orientada à decisão do usuário

## O volume de leite subiu porque havia mais vacas? · 2026-12-29

Com o [quadro de Minas Gerais](painel.html#ppm-leite-31-2025), peça para
comparar 2024 e 2025 e explicar como o volume cresceu 2,94% com 1,42%
menos vacas ordenhadas. Confira se identifica a alta de 4,43% nos litros
por vaca, se distingue produção de venda e se encontra as duas fontes
no relatório. Mude o período e repita a leitura.

Em `35b3abe`, conferir as duas contagens exigia voltar à série histórica
e procurar os anos na tabela ou no CSV. A comparação agora reúne volume,
número de vacas e médias anuais com o mesmo botão. Nenhum novo campo
para preencher. Ensaio com navegador. Ainda falta testar a compreensão
com participantes.

## Simular uma das colunas da comparação · 2026-12-29

Abra [melão no RN](painel.html#pam-melao-24-2025), compare os dois anos
e informe produção e área fictícias no comparador. Peça para simular
2024 e depois 2025. Observe se a pessoa encontra as duas opções, se
reconhece a origem da média e se volta à comparação com os valores
preservados. Confira a [diferença de receita](project.md#levar-um-dos-dois-anos-ao-plano)
e repita com outra unidade de venda, como laranja em toneladas.

Em `5d0340b`, para usar a coluna anterior era preciso sair do quadro,
escolher rendimento e ano no histórico e abrir a simulação. Agora basta
escolher o ano no quadro e conferir a referência na outra aba. A escolha
continua explícita no Plano. Não há campos iniciais adicionais.
Na fava PR em 2009/2010, peça para explicar por que só há a opção 2009.

## Levar o quadro regional para uma reunião · 2026-12-29

No [exercício do melão](regional.md#salvar-o-relatório-regional), peça
que a pessoa guarde a comparação, abra sem internet e explique como o
rendimento subiu com uma safra menor. Observe se ela identifica os anos,
o resultado preliminar, o valor em mil reais e a diferença entre o valor
implícito por tonelada e a própria venda.

Em `d11b394`, guardar o quadro fora da página exigia outro fluxo pela
CLI ou imprimir o Painel inteiro. Agora um botão no quadro salva o HTML
sem novo formulário ou envio. Informe valores fictícios na comparação da
propriedade, salve de novo e confira que o relatório público continua
idêntico. Com um JSON municipal, o caminho continua sendo o HTML da CLI.
Ensaio técnico em navegador. A leitura por participantes segue pendente.

## O rendimento mudou junto com a produção? · 2026-12-29

Abra [laranja em São Paulo](painel.html#pam-laranja-35-2002). Peça que
compare 2001 e 2002, mude o par e volte à referência original. Verifique
se identifica o ano de cada coluna, os valores nominais e a diferença
entre rendimento e quantidade total. Repita com leite e bovinos.

Em `8e03eef` obter as duas colunas para São Paulo exigia executar um
comando com internet, salvar o JSON, selecionar o arquivo e importar.
Agora, com o recorte escolhido, uma ação abre o quadro sem redigitar
produto ou local. Não há campo inicial adicional. O seletor de pares
só aparece dentro do quadro se houver mais de uma opção.

No comparador, preencha área e produção, calcule e volte ao histórico.
Cancele uma mudança de referência e confira se as entradas e o resultado
persistem. Tente também mudar entre valor por hectare e por tonelada.
Observe se a pessoa percebe qual campo precisa mudar e por quê.
[Ensaio técnico](../TESTS.md) realizado. Ainda falta observar participantes.

## Primeiros pares comparáveis · 2026-12-29

Com a CLI e o Painel, peça que a pessoa confira a [laranja em SP](regional.md#pares-históricos-de-lavouras-permanentes)
em 2001 e 2002. O comando e o arquivo JSON seguem iguais. Antes a
comparação parava no limite de 2013. Confira a leitura de 13.529.892 e
14.759.067 t e a distinção entre quantidade, rendimento e valor por
tonelada. Peça que explique por que a comparação com 2000 é recusada.

## Escolher a referência e revisar uma cotação · 2026-12-29

- No celular, busque `melao` em **Outras culturas** e abra a
  [referência do RN](projeto.html#pam-melao-24-2025). Peça que explique
  a unidade e informe um preço de venda. Compare com melancia. Antes era
  preciso consultar os dados à parte e montar o orçamento manualmente.
  Mantivemos os seis atalhos iniciais. Na conciliação, verifique se distingue
  os dois produtos e entende o ganho de R$ 250 no [exercício](project.md#planejar-melancia-e-melão-em-kg).
- Abra o exemplo integrado. Peça que identifique a semana, o preço original
  e o revisto do leite no PR. Recuse a atualização e confira R$ 81.707,04.
  Ao aceitar R$ 2,63/L em vez de R$ 2,67/L para os 120 mil litros, a margem
  cai R$ 4.800. Confira R$ 76.907,04. Os exercícios de cobertura abaixo usam
  a janela até 21/12/2026. Para reproduzir a simulação original, mantenha o
  preço salvo. A conferência técnica ainda precisa de validação com pessoas.

## 2026-12-29 · guardar o comparativo de crédito pelo celular

Em **ABRIR.html**, escolha **Ver crédito no Brasil** e **Baixar relatório
em HTML**. Antes, guardar o relatório exigia baixar a base e informar
arquivo, ano e mês no terminal. Agora são duas ativações a partir da
abertura do pacote, sem digitação para a seleção inicial. Os dois
seletores existentes permitem mudar o recorte. O botão CSV continua
disponível. No relatório de novembro, localizar a queda de 24,96% no
mês e a de 16,72% no período. Repetir em **Saldos desde 2007** sem
confundir o saldo final com uma soma. [Roteiro](credit.md#salvar-o-relatório-direto-no-painel)
e [testes técnicos](../TESTS.md).

## 2026-12-29 · conferir um mês revisado

Em **12 meses móveis**, conferir o último período e selecionar o anterior.
A última posição agora é novembro, com outubro a uma seleção. Sem campo
novo. Comparar outubro com [a edição anterior](credit.md#revisão-de-novembro-de-2026)
antes de interpretar diferenças entre um CSV guardado e o Painel de hoje.
Conferência técnica em tela estreita e larga.

## 2026-12-29 · levar a comparação mensal ao relatório

Escolher o último mês no Painel e baixar a série desde 2007. Antes,
era preciso montar o intervalo na planilha ou aceitar o fechamento em
junho ou dezembro. Agora, no [comando local](credit.md#recalcular-um-período-sem-internet),
informar ano, mês final e arquivo. Sem digitar os 24 pares mensais ou
repetir a coleta. Conferir o mês e o saldo do mesmo mês no ano anterior.
Repetir com CSV de 12 meses. A falta de base deve ficar explícita.
[Validação em navegador](../TESTS.md), sem estudo com usuários.

## 2026-12-29 · conferir o mês no relatório impresso

Nos relatórios de crédito e conciliação, localizar a última coluna da
tabela por teclado em 320 e 1.280 px. Antes era preciso juntar dígitos em
várias linhas. Agora a data e o valor ficam inteiros. A primeira coluna
permanece visível ao rolar. Sem novo campo ou digitação. Conferir os
mesmos valores na impressão. [Teste técnico](../TESTS.md).

## 2026-12-22 · conferir uma safra mais antiga

No celular e no computador, abrir [laranja no Paraná](painel.html#pam-laranja-41-2001)
e seguir para o Plano. Antes, o ano de 2001 exigia sair do produto e
calcular a referência manualmente. Agora basta o mesmo link de um ano
recente e a confirmação do rendimento. Sem campo adicional ou redigitação
da média. Conferir 22,05 t/ha e o preço próprio. Repetir com uva no
RS em 1974. A série em reais só começa em 1995 para a uva. O ano 2000
da laranja deve continuar indisponível. Conferência técnica, sem
pesquisa com produtores.

## 2026-12-22 · separar concessões de saldo

Antes, para comparar os últimos doze meses, era preciso baixar a série e
somar dois períodos fora do Painel. Agora abra [Crédito rural](painel.html#credito-br)
e leia os dois resultados. Na edição de 22/12, o recorte terminava em
outubro de 2026. Para repetir hoje, selecione outubro e confira a revisão. Para março de 2007
escolha **Saldos desde 2007**, o primeiro ano do histórico e abra a tabela.
Verifique que a coluna de concessões não mostra zero. Nenhum dado pessoal
é pedido. O simulador de financiamento abre em outra aba, sem levar os
números agregados para a proposta.

## Conferir o pacote de avaliação

Em **ABRIR.html**, vá a **Ferramentas**. Use **Comparar soja por hectare**
para abrir a ficha do Paraná ou **Comparar leite por vaca** para abrir a
de Minas Gerais. Os dois atalhos levam a 2025. Antes era preciso selecionar
produto, local e indicador no Painel e abrir a comparação. Confira o ano
e o local antes de preencher os dados próprios. O primeiro atalho permite
simular o rendimento no plano. O segundo compara litros produzidos e
vacas ordenhadas sem mudar os litros vendidos.

### Verificação por quem gera o ZIP

A partir de uma cópia confiável do repositório, rode
`PYTHONPATH=src python scripts/build_evaluation.py --verify avaliacao.zip`.
O programa reconstrói o pacote em memória e exige igualdade byte a byte.
O comando não extrai, executa ou modifica o ZIP fornecido. Sem
`--verify`, gera um arquivo novo e recusa substituir um caminho existente.

- Guarde o commit de origem, o SHA-256 exibido e as versões de Python e
  zlib junto do registro de validação. Para conferir a mesma edição, use
  os mesmos arquivos de entrada, inclusive quebras de linha e documentação.
- A data interna de 1980 é o marco do formato ZIP. Consulte as datas de
  coleta nas ferramentas e no [inventário](../DATA_SOURCES.md).
- Se a comparação falhar, confira o conteúdo do repositório e o ambiente
  de geração antes de usar o arquivo. ZIPs antigos, gerados com datas
  locais, também diferem. A comparação não autentica o autor nem valida
  uma cópia do repositório recebida de uma origem desconhecida.

## 2026-12-17 · da atividade leiteira à referência anual

Antes era preciso escolher uma UF no preço semanal até para conhecer a
média do Brasil. Consultar outro estado forçava a selecionar novamente o
ano. O plano agora abre com o Brasil e conserva o ano sempre que possível.
Teste MG em 1987, troque para SP e depois TO. O ano deve permanecer em SP
e a falta do dado deve ser anunciada em TO.

Um atalho abre a [ficha](painel.html#ppm-leite-31-2025) já no ano e local
escolhidos, com foco no seletor do ano. Compare com dois campos próprios.
Litros vendidos e preço do plano devem permanecer intactos. Confira o
[exemplo de leitura](livestock.md#comparar-a-produção-da-fazenda-com-a-região).

## 2026-12-17 · interpretar o valor de produção no Painel

Antes era preciso buscar o total no SIDRA, alinhar ano e local, converter
a quantidade e corrigir a inflação à parte. Agora selecione o produto e
mude o indicador. A produção física continua inicial. Uma escolha adicional
compara anos em reais de 2025. Trocar de leite para alevinos deve mudar
a unidade para o milheiro. Confira total e quantidade sem digitar valores.
Passe a rebanhos para verificar que o cálculo monetário desaparece.

Na impressão confira a atividade, o local e o indicador, inclusive em um
recorte sem gráfico. O eixo precisa mostrar o último ano em A4. O CSV
guarda a quantidade na unidade publicada. Ver [roteiro e dados](regional.md#valor-da-produção-animal-e-da-aquicultura).

## 2026-12-17 · consultar outro módulo durante a conciliação

Antes, abrir Proteção e voltar pelo navegador podia apagar o lote e o
orçamento. Agora, com a edição aberta, use Tab e Enter em **Simular em
Proteção**, confira o contrato e feche a segunda aba. O foco deve continuar
no atalho e o próximo Tab chega ao arquivo opcional. Mesma quantidade de
campos, sem redigitar o rascunho nem selecionar o contrato novamente.
O simulador continua com números de exemplo. Teste técnico em [TESTS](../TESTS.md).

## Em qual mês preciso de mais caixa para os ajustes? · 2026-12-17

Em `0b15b64`, identificar o aperto adicional exigia recalcular sem futuros
e combinar linhas de lote e totais mensais. Agora o destaque indica o mês
com o maior aumento da falta. Uma abertura mostra as entradas e saídas
separadas mesmo quando o efeito líquido é zero. Sem dados adicionais.
Com o [exemplo do milho](project.md#calendário-de-vendas-e-ajustes),
localize novembro, abra o detalhe e confira o recebimento residual em
dezembro. Confirme que o total vendido continua em 15 mil sacas.
Verificar com usuários se distinguem aumento da falta e perda total.

## Conferir a média usada no plano · 2026-12-17

Em `1adc77a`, para verificar os agregados de uma cultura no Painel era
preciso abrir a página, localizar a cultura e a UF, abrir a comparação
e escolher o ano. Agora, uma ação nas premissas abre a ficha em outra aba,
com o ano selecionado. Confira soja no Paraná em 1994 e 2025. A opção
de simular continua visível acima da ficha. No plano, consultar outro ano
não muda a referência aplicada. Para tornar a nova média efetiva, confirme
o uso e recalcule. Verificação técnica em 320 e 1.280 px, sem entrevista.

## Ler a variação real · 2026-12-17

Em `a524011`, corrigir o histórico da produção exigia trabalhar fora do
Painel com os índices mensais. Agora uma seleção em **Poder de compra**
corrige a série e compara os extremos válidos, com os anos explícitos.
Não há campo novo na consulta inicial de rendimento. Reproduza o
[resultado da soja no PR](regional.md#comparar-anos-em-reais-de-2025)
e alterne o período. Aumentamos a largura mínima das opções após detectar
uma unidade cortada a 768 px. O teste técnico não avalia se as pessoas
distinguem mudança de poder de compra e aumento do lucro.

## Valor regional por hectare · 2026-12-17

Em `40bbc8b`, obter uma razão monetária da PAM exigia gerar ou importar
um relatório para dois anos ou fazer o cálculo em separado. Na primeira
seção do Painel, mantenha a soja, escolha Paraná e **Valor por hectare**.
Duas seleções mostram R$ 7.282,14/ha em 2025 e a série desde 1995.
Alterne para tonelada, confira os números publicados na tabela e baixe
o CSV. Sem digitação, transferência ou novos campos na abertura.
O atalho de simulação reaparece ao escolher rendimento. Observar com
produtores se distinguem mil reais de reais e valor implícito de preço.

## Conferir uma venda por caixa · 2026-12-17

Em `be06418`, quem recebia por caixa precisava converter o valor fora
do plano e estimar separadamente a perda por arredondamento. Mantivemos
os campos iniciais. Em [tomate](project.md#converter-preço-por-caixa-ou-saca),
abra uma opção, digite preço e peso líquido e confira a receita no mesmo
lugar. Enter passa ao peso e depois ao botão. Consultar mantém o plano
calculado. Recusar a substituição mantém preço e fonte. Confira com
pessoas se identificam a tara e se distinguem o preço adotado do valor
proporcional. Teste técnico com teclado e larguras de 320, 390 e 1.280 px.

## Rever a segunda venda · 2026-12-17

Em `f7ab1b3`, reenviar o plano para aproveitar outra venda reiniciava a
conciliação. A alternativa era repetir origem, unidade, volume, preço e mês.
Abra o exemplo da fazenda e concilie a soja em março, com tudo a preço
livre. Acione a previsão de milho em maio junto ao resultado. Uma ação
preenche os cinco dados, conserva a soja e leva o foco ao volume fixado.
Fixe 500 sacas a R$ 65 e mantenha 1.500 a R$ 60. Confira duas linhas e
saldo final de R$ 169.500. O leite mensal fica fora dos atalhos.
Teste recusar a troca com um rascunho, retirar e reaproveitar a soja.
Verificado em navegador a 320, 390 e 1.280 px. Falta observar com pessoas
se distinguem a retirada de uma linha da troca da base.

## Da busca ao resultado em kg · 2026-12-17

Em `e6e9fbd`, 51 lavouras com rendimento disponível no Painel exigiam
um orçamento separado. Agora abra **Outras culturas**, procure `acai` e
escolha Açaí. Confira o [exercício de 10 ha](project.md#buscar-uma-cultura)
e procure a margem de R$ 130 mil. A tela inicial mantém seis botões e
nenhum campo novo exposto. Não é preciso transportar arquivos.

- Procure `caroco algodao` e confira o produto antes de aplicar a média.
  Cancele a retirada. Verifique se todos os valores foram preservados.
- No [milho verde](projeto.html#pam-milho_verde-1-2025), compare os
  9.345,24 kg/ha do Brasil com a própria estimativa. A PAM tem só 2025.
- Abra uma cópia com milho em grão de MG, Painel de 07/12/2026, 1.000
  sacas a R$ 57,00 e R$ 50 mil gastos. Confira a margem de R$ 7 mil.
  Cancele a atualização, depois confirme a troca por R$ 58,80. A margem
  passa para R$ 8.800. Na edição intermediária, o preço era R$ 58,20
  para a mesma semana. Confira também a reabertura dessa cópia.

## Escolher um exemplo · 2026-12-15

Em **ABRIR.html**, peça para abrir [Laranja no Paraná](projeto.html#exemplo-laranja-pr).
Observe se a pessoa encontra o resultado e identifica a fazenda fictícia.
Em seguida, compare com **Começar meu plano**, **Abrir plano** e a seleção
de `exemplos/laranja-pr.json`. Salve uma alteração e confira a origem da cópia.

Em `5f3c058`, só soja e leite tinha atalho. Agora os sete exemplos abrem
em uma ação, sem digitação ou escolha de arquivo. No Chromium a 390 × 850 px,
os sete atalhos ficam visíveis e a altura da página inicial caiu de 2.798
para 1.722 px. Em 1280 px, passou de 1.663 para 1.225 px. Em 320 × 850 px,
role mais 15 px para ver todo o último exemplo. A navegação por teclado
passa pelo roteiro antes das ferramentas. [Teste técnico](../TESTS.md).

## Como escolher o custo de um ano? · 2026-12-15

Abra a [soja do Paraná em 2025](projeto.html#pam-soja-41-2025) e aplique
o rendimento. Em **Comparar custos com a Conab**, abra o relatório local
completo de [soja](conab-costs-audit.md#identificação-das-abas-de-soja).
Sem relatório, a tela inicial mantém os mesmos campos e ações.

1. Antes havia 74 abas para percorrer no PR. Uma seleção de ano reduz
   a lista a cinco em 2022 e sete em 2010. Em 2025, verifique se a pessoa
   percebe a divergência entre o nome da aba de Cascavel e o município.
2. Volte a 2022 e confira o aviso de ano. Compare, recalcule e salve.
   Os gastos e saldos mensais devem ficar iguais. Confira o aviso no
   resumo e as datas separadas no CSV. Reabra a cópia e confira a aba.
3. Troque de UF antes de aplicar outra referência. O ano volta a
   **Todos os anos**. Cancelar uma substituição deve conservar o resultado.

[Exercício técnico](../TESTS.md) em navegador. Ainda falta observar em
campo se a diferença entre mês de referência e safra está clara.

## A venda da laranja cobre os gastos? · 2026-12-15

No pacote de avaliação, abra **laranja-pr**. São 10 ha e gastos de
R$ 15 mil/ha fictícios. Confira Paraná, 33,75 t/ha na PAM de 2025 e
R$ 490/t na semana iniciada em 07/12/2026. Veja se a pessoa distingue
o preço por kg da cotação por tonelada e percebe a falta de informação
sobre o destino da fruta.

- Com 337,50 t e vendas de R$ 165.375, a margem prevista é R$ 15.375.
  O pagamento de outubro deixa R$ 10 mil de saldo, metade da reserva.
  A venda só entra em janeiro. Com quedas de 10% em preço e volume,
  a margem passa para −R$ 16.046,25.
- A meta de 30,62 t/ha foi atingida em oito dos dez anos. O preço mínimo
  de R$ 444,45/t foi atingido em 48 de 56 semanas. Peça para explicar
  por que as duas contagens não descrevem o mesmo período.
- Em `fd7c485` as quatro lavouras adicionais não tinham formulário no
  guia. Para a laranja, a consulta em kg e a média em kg/ha exigiam
  conversões manuais. Agora uma confirmação conjunta no formulário
  preenche preço e rendimento. Informe a área e o gasto, escolhendo
  total ou por ha. Nenhum campo adicional fica exposto no início.
  Nas oleaginosas digite também o preço. [Testes técnicos](../TESTS.md).

## A meta de rendimento é usual na região? · 2026-12-15

Abra o [exemplo de soja e leite](projeto.html#exemplo-integrado) e expanda
**Preço mínimo, produtividade e referências**. A meta de 59,83 sc de 60 kg/ha
foi atingida no Paraná em 2017, 2020, 2023 e 2025. Abra **Rendimento**
e confira a meta de 66,48 sc/ha no cenário, atingida em zero dos dez anos.
Troque para Paraíba. Só 2022 tem rendimento calculável. Confira o CSV,
volte ao Paraná e confirme que a produtividade continua 60,76 sc/ha.

Em `d1db36d` era preciso comparar manualmente até dez anos, um a um.
Agora uma expansão mostra a contagem prevista, sem redigitar a meta,
inserir novos dados ou transferir arquivos. A tela inicial do resultado
manteve 1.415 px de altura a 390 px e 953 px a 1280 px. [Ensaio técnico](../TESTS.md).
Com participantes, observar se distinguem a média regional da produtividade
própria e se evitam associar os anos às semanas de preços.

## Comparar preços no Paraná · 2026-12-15

Com os [XLS originais autorizados](market.md#planilhas-do-paraná),
abra [farelo](mercado.html#farelo_soja) e escolha os três arquivos
de uma vez. Antes era necessário preparar dados normalizados para
consultar essas edições. Agora o navegador reconhece a fonte, o nível
e a unidade. Em ovos grandes, alterne produtor e atacado. Em centeio,
identifique os meses sem preço. Remova só os XLS e confira que as
demais fontes continuam disponíveis.

## Quando posso começar uma compra? · 2026-12-15

Em [soja e leite](projeto.html#exemplo-integrado), abra a comparação
de compras e selecione três parcelas. Até `ccd43c2`, calcular o limite
exigia acumular cada parcela e verificar manualmente até 12 fechamentos
por alternativa. A seção já mostra a primeira data com folga. Com
1.345,84 por mês (digite `1345,84`), a previsão admite início em janeiro
de 2027 e a simulação em março. Suba um centavo e peça para explicar
por que a simulação deixa de admitir a compra. Verifique se a pessoa
percebe a falta anterior e distingue as datas alternativas em vez de
somar seus limites. [Critério](project.md#quanto-cabe-pagar-por-mês).

## Quanto vale no atacado? · 2026-12-15

Com o [CSV autorizado](market.md#atacado-nas-ceasas) disponível,
abra [Chuchu](mercado.html#chuchu), escolha **Consultar atacado nas Ceasas**
e selecione o arquivo original. Até `691356c` era preciso converter o
arquivo e dividi-lo antes de consultar todo o recorte. Agora basta uma
seleção para as 32 praças de chuchu e os outros produtos, sem digitar
preços. Em celular e computador, peça para trocar de praça e explicar
qual foi a data da observação e por que o produtor pode receber outro
valor. A aplicação não transfere esse preço para o plano.

## O dinheiro precisa entrar todo de uma vez? · 2026-12-15

Em [soja e leite](projeto.html#exemplo-integrado), peça para explicar
quanto faltaria em outubro e quanto seria necessário **a mais** em
novembro. Use **Quando reforçar o caixa?** e compare com o CSV.

| Alternativa fictícia | out/2026 | Novo reforço em nov/2026 | Acumulado |
| --- | ---: | ---: | ---: |
| Previsão | R$ 2.200 | R$ 5.300 | R$ 7.500 |
| Simulação | R$ 25.800 | R$ 11.200 | R$ 37.000 |

Até `bc2de46`, era preciso consultar os saldos mensais e fazer as
subtrações. Agora uma abertura mostra as quatro entradas, sem redigitar
valores. A impressão curta traz a primeira falta e a maior. A completa
mostra os reforços. Observe se a pessoa soma duas faltas mensais em vez
de usar apenas os valores adicionais. [Premissas](project.md#quando-reforçar-o-caixa).

## Margem e reserva na primeira tela · 2026-12-15

Abra [soja e leite](projeto.html#exemplo-integrado). Peça que a pessoa
aponte a margem, quando o caixa fica negativo e quanto falta para manter
a reserva. Na previsão, faltam R$ 7.500 em novembro, apesar do saldo
positivo. Na simulação, o primeiro saldo negativo ocorre em outubro e
a maior falta em novembro, R$ 37.000. Confira as premissas antes de
interpretar os valores. Use **Simular mudanças** para ajustar a queda de
preço. Verifique se editar retira o resultado até o novo cálculo.

Altura inicial do resultado em pixels CSS, de `7accff2` para `bc2de46`
e, por último, com a primeira falta e a seção de reforços.
Mesma janela de 855 px de altura no Chromium, após o cálculo, sem abrir
detalhes. A medida é de `#g-result`, excluindo o formulário.

| Largura | Soja e leite | Testar exemplo |
| --- | ---: | ---: |
| 320 | 4.697 → 1.430 → 1.577 | 5.927 → 2.237 → 2.302 |
| 390 | 4.245 → 1.257 → 1.362 | 5.383 → 1.971 → 2.035 |
| 768 | 3.219 → 877 → 962 | 4.000 → 1.321 → 1.386 |
| 1.366 | 2.960 → 815 → 900 | 3.696 → 1.191 → 1.255 |

O atalho integrado segue com um acionamento e sem digitação. A 390 px
o detalhe da simulação começava a 2.398 px do topo do resultado. Agora
as duas margens e faltas aparecem na primeira tela. A comparação por
atividade e o CSV de várias atividades exigem uma abertura adicional.
Para uma só atividade, o preço mínimo continua aberto. Teste os títulos
com teclado e observe se a pessoa encontra cada detalhe. Sem avaliação
com participantes até aqui.

## Teste guiado de soja e leite · 2026-12-14

Descompacte a pasta inteira. Em **ABRIR.html**, escolha **Testar soja e leite**.
O [atalho da demonstração](projeto.html#exemplo-integrado) abre o exemplo
fictício já calculado. Para testar com outra pessoa, guarde as respostas
abaixo até ela terminar. Anote ações, hesitações, erros e ajuda necessária.

1. Confira as vendas e os gastos. Qual atividade deixa mais dinheiro
   depois dos gastos? A reserva fica coberta em novembro?
2. Abra **Preço mínimo, produtividade e referências** e consulte as
   semanas da soja. Quais semanas cobrem
   o custo por saca? Confira a fonte e o ano do rendimento.
3. Abra o resumo, escolha **Salvar como PDF** se o navegador oferecer
   essa opção e baixe o CSV em **Margem por atividade e CSV**.
   Confira qual atividade perde
   mais margem com as quedas de preço e volume e a alta da alimentação.
4. Troque o preço da soja por um valor próprio, recalcule e salve a
   cópia. Reabra e confira se o preço editado ficou sem atribuição à Conab.

### Conferência do exemplo original

Vendas de R$ 405.707,04 menos gastos de R$ 324.000 deixam R$ 81.707,04.
O leite responde por R$ 80.400. A soja exige R$ 138,25/sc de 60 kg
para cobrir o gasto. Oito de 56 semanas do Painel no PR atingem esse
piso. A reserva de R$ 10.000 fica descoberta em R$ 7.500 no pior mês
previsto, novembro de 2026. Com preço −10%, volume −5% e alimentação
+20%, a margem vai a −R$ 1.462,48. O leite perde R$ 70.800. Faltam até
R$ 37.000 para a reserva. O CSV de margens separa as atividades e o
resumo mostra também o caixa e as parcelas.

Sem esse atalho era preciso escolher o plano, abrir o seletor de
arquivos e localizar o JSON para reproduzir uma simulação específica.
A demonstração agora abre em um clique. O caminho para dados próprios
continua separado. **Abrir plano** continua disponível para os seis
arquivos. Ensaios automatizados não medem compreensão por pessoas.

## O preço cobriu os gastos da soja? · 2026-12-14

Abra **soja-pr** e peça ao participante para localizar o custo por saca,
conferir em quantas semanas o preço cobriu os gastos no Paraná e comparar
com Mato Grosso sem trocar o preço do plano. Observe se identifica as
duas fontes de MT, evita somar as semanas e encontra a origem no CSV.

O exemplo combina 10 ha, 60 sc/ha e R$ 8.400/ha fictícios com o preço
nominal de R$ 140,40/sc de 60 kg no PR, semana iniciada em 07/12/2026
(Conab via Painel Commodities). As 600 sacas geram R$ 84.240 em vendas
e R$ 240 de margem sobre os gastos. A R$ 140/sc de equilíbrio, foram
5 de 56 semanas no PR e 4 de 56 em MT via Painel. O boletim de MT
tem outra janela. Em `bcb47bb` não havia PR no seletor da soja e era
preciso digitar a cotação. Agora basta selecionar e aplicar, com origem.
O ensaio de navegador não substitui a observação de participantes.

## Qual atividade pesa no mês crítico? · 2026-12-13

Em **fazenda**, simule alimentação 20% mais cara, com quedas de preço de
10% e volume de 5%. Peça ao participante para identificar a maior perda,
explicar a diferença de caixa em fevereiro e localizar os números no CSV.

| Exemplo fictício | Margem prevista | Simulada | Redução até fev/2027 no caixa |
| --- | ---: | ---: | ---: |
| Soja | R$ 66.000 | R$ 34.680 | R$ 0 |
| Milho | R$ 36.000 | R$ 18.600 | R$ 0 |
| Leite | R$ 60.000 | −R$ 7.500 | R$ 45.000 |

A soja recebe em março e o milho em maio. No leite, oito meses de
R$ 5.625 explicam o impacto em fevereiro. A margem total cai R$ 116.220.
Antes, em `482c26b`, a sensibilidade discriminava apenas o leite. Agora
o mesmo preenchimento mostra as três atividades, sem redigitar dados.

Peça também para consultar soja em MT e o rendimento do RS em 2024
sem mudar o plano. Antes havia 90 opções de preço juntas e trocar
a semana ocultava o resultado. Agora a escolha de UF deixa 30 semanas
de MT e o resultado permanece. Com 60 sc/ha, o guia indica 13,23 sc/ha
acima da referência do RS. Registre se a pessoa distingue consulta e
aplicação e entende o alerta de UFs diferentes. Até aqui houve apenas
ensaios automatizados.

## Decisão de caixa na pecuária · 2026-12-13

Peça ao participante que abra **fazenda** e estime quanto dinheiro extra
seria necessário para manter a reserva com alimentação 20% mais cara,
mantendo as quedas de 10% no preço e 5% na produção. Observe se distingue
o cenário da previsão e se consegue salvar e reabrir a comparação.

Para conferência do observador, a alimentação simulada do leite parte
de R$ 1 por litro em 120 mil litros. A alta custa R$ 24 mil no ano.
A falta máxima para manter a reserva passa de R$ 77.750 em dezembro
de 2026 para R$ 91 mil em fevereiro de 2027, diferença de R$ 13.250.
O caixa final simulado passa de R$ 74.780 para R$ 50.780. O cenário
original sem nenhuma variação mantém a falta máxima de R$ 56 mil.

Antes era preciso modificar o custo, repetir o cálculo e guardar os
saldos para comparação. O exemplo agora pede uma taxa e um recálculo.
A tela mostra os 12 pares de saldos. Observação técnica em navegador.
A avaliação com produtores e em aparelhos físicos segue pendente.

## Reavaliar custos e escolha de produto · 2026-12-13

- Entregue o plano **arroz**. Peça para aumentar sementes e mudas em
  R$ 100/ha, recalcular e reabrir a cópia. Observe se a pessoa identifica
  a unidade e explica a variação da margem de R$ 37.435,81 para
  R$ 36.435,81. Na base anterior o custo único exigia somar por fora.
  Agora o total é automático, com cinco entradas opcionais e nenhum
  campo obrigatório novo para quem já tem o custo.
- Peça para comparar um custo de milho com um relatório local autorizado.
  Confira se a pessoa distingue a safra e a própria despesa das três
  referências. Antes a comparação exigia consultar outra página e
  transportar valores. Agora basta abrir o arquivo e confirmar uma aba.
- Em Mercado selecione chuchu, importe um arquivo de vários produtos
  com chuchu fora da primeira linha e identifique o preço por kg. Registre
  se precisou selecionar de novo. Na base anterior houve uma troca
  automática para banana nanica. A correção elimina essa nova seleção.
  Estes resultados são técnicos. O teste com pessoas continua pendente.

## Avaliação integrada · roteiro de 2026-12-13

Extraia a pasta inteira, abra **ABRIR.html** e entregue apenas a tarefa
ao participante. Guarde a coluna de conferência para o observador. Use
os arquivos da pasta **exemplos**, identificados como fictícios. Não use
dados privados. Obtenha consentimento antes de registrar observações.

| Perfil e tarefa | Critério verificável |
|---|---|
| Agricultor · consulte o preço do arroz em casca no RS, boletim Conab de 02/10/2026. Um custo de R$ 80 cabe? | Identifica saca de 50 kg e R$ 81,53. A diferença da semana é R$ 1,53. Distingue referência de oferta firme. |
| Agricultor · planeje dez hectares com a média do Brasil em 2025 e R$ 8 mil/ha. Compare com **arroz** e depois mude só o preço para R$ 85. | 144,04 sc/ha e margem inicial de R$ 37.435,81. Depois, R$ 42.434,00. A origem IBGE permanece e a do preço desaparece. |
| Pecuarista · na terminação, informe 9.950 animais-dia no exemplo padrão e compare alimentação atual e +10%. No leite rápido, simule +20%. | Distingue animal-dia de litro vendido e explica por que o orçamento base não mudou. Com os valores de referência de `tests/test_browser_livestock.cjs`, o corte cai de R$ 63.880,36 para R$ 51.940,36 e o leite de R$ 17.500 para R$ 11.500. Confira os campos antes de comparar. |
| Consultoria · abra **fazenda**, encontre a primeira falta de caixa, altere uma premissa e salve uma segunda cópia. Volte à original. | Identifica dezembro de 2026 e R$ 56 mil de necessidade máxima sobre a reserva. Consegue explicar por que margem positiva não assegura liquidez. |
| Banco ou cooperativa · compare concessões e saldo em julho de 2025 a junho de 2026. Simule uma proposta com custo próprio e veja os meses das parcelas em **fazenda**. | Distingue R$ 222.518 milhões contratados de R$ 562.807 milhões de saldo. No plano identifica R$ 150 mil liberados e três parcelas de R$ 55 mil, sem tratar crédito como venda. |
| Assessoria · na proteção do boi, reduza o volume realizado para 1.000 arrobas no exemplo. Abra **revenda** e compare outubro com novembro. | Identifica exposição excedente de 650 arrobas na proteção e 130 → 30 sc livres no plano, sem faturar a revenda. |
| Produtor ou técnico · abra **estoque**, confira a contagem de agosto e as contas a receber. | Distingue 65 sc físicas, obrigação restante de 65 sc e R$ 5.200 vencidos. Não usa o cancelamento como entrada financeira. |

Para cada tarefa, anote aparelho, navegador, conclusão sem ajuda, com
ajuda ou abandono, tempo até o primeiro resultado correto, erros de
unidade, retornos, pedidos de explicação, divergências na leitura e
reabertura. Peça que a pessoa explique a decisão em suas palavras.
Interrompa se houver risco de usar informação pessoal. Refaça a tarefa
após qualquer correção. Não há participantes nem resultados humanos
registrados nesta etapa.

## 2026-12-13 · quando muda o volume a entregar

Caso fictício a partir do [exemplo de saídas](#2026-12-13--duas-sacas-de-diferença).
No fim de agosto, a contagem de 65 sc confere com o estoque. Ainda faltam
25 sc para cobrir compromissos de 90. Só use o fluxo abaixo se houve acordo
de cancelamento. Um déficit de estoque por si só não cancela entregas.

1. Salve a cópia original. No contrato 17, com 100 sc iniciais e 60
   entregues, escolha **Registrar cancelamento no contrato 17**. Informe
   agosto de 2027 e 25 sc. Uma tentativa com 40,01 deve ser recusada.
2. Use **Ver resultado**. Restam 15 sc no contrato 17 e 50 no 18.
   O estoque de 65 cobre as duas obrigações. A parcela vencida continua
   em R$ 5.200 e o caixa com faturas termina em R$ 7.000. Baixe o CSV
   de cancelamentos e salve o plano com um nome distinto.
3. Volte a julho. A falta de 20 sc permanece, sem o acordo de agosto no
   CSV do período. Salve, reabra e avance para agosto. A cobertura exata
   deve reaparecer. Remover o acordo com confirmação restaura a falta de
   25 sc e a estrutura V8. [Regras e limites](project.md#cancelamento-de-volume-por-acordo).

Antes, o formulário não registrava essa redução. Alterar a abertura
quebraria a conciliação com o fechamento anterior. Agora bastam mês e
volume, sem redigitar preço, número do contrato ou parcelas.

## 2026-12-13 · da reserva à primeira entrega

Cenário fictício. No plano, use soja, 10 ha, 50 sc/ha, R$ 120/sc e custo
total de R$ 40 mil. Veja o resultado. Planeje os 12 meses desde jul/2026
com R$ 5 mil iniciais, reserva zero, receita em abr/2027 e custos em ago/2026.

1. Acompanhe 500 sc disponíveis. Cadastre contrato 17 de 200 sc a R$ 120.
   Some contratos e entregas avulsas, confirme e confira até jun/2027.
   Sem fatura, verifique 300 sc livres, 200 pendentes e R$ 0 a receber.
2. Salve e reabra o plano. Prepare jul/2027 com abertura fictícia de
   R$ 5 mil e reserva zero. O valor inicial é declarado separadamente.
3. Registre a entrega 1 de 60 sc em julho, vencendo em agosto. Confira
   até julho. Restam 140 sc. Os R$ 7.200 a vencer entram no cenário de
   agosto. Saldo final projetado de R$ 12.200 sem outras movimentações.

Antes, o passo 1 exigia uma fatura. Agora o atalho da entrega preenche
vínculo e preço. O total vendido pode ser conferido sem redigitar 200.
[Comparação regional e resultados](auditoria-2026-12-13.md).

## 2026-12-13 · duas sacas de diferença

Comece pelo [exemplo de julho e agosto](#2026-12-13--o-que-mudou-desde-a-última-contagem)
até o passo 2. A contagem de 65 sacas de soja está duas abaixo do saldo
calculado de 67. Só registre uma saída se conhecer a causa.

1. Use **Revisar saídas de soja em ago/2027**. Confira que os campos
   estão vazios. Neste cenário fictício, informe 1,25 de consumo próprio
   e 0,75 transferida para outro fim. Mantenha a perda de agosto em 3.
2. Recalcule. Agora restam 65 sacas para entregar 90. Faltam 25 e a
   diferença é zero. O total de perdas continua em 13 e o saldo final
   previsto com faturas em R$ 7.000. Baixe os dois CSVs de estoque.
3. Volte a julho. Faltam 20 e agosto fica fora do CSV. Salve o plano,
   reabra e confira agosto novamente. Apague os dois campos novos e
   recalcule para recuperar a diferença original. [Método](project.md#consumo-próprio-e-transferências).

## 2026-12-13 · o que mudou desde a última contagem?

Na [página inicial](index.html), escolha **Planejar minha fazenda**,
**Testar exemplo** e **Testar estoque e perdas**. Exemplo fictício de soja
em sacas de 60 kg. [Método e limites](project.md#contagem-física-mensal).

1. Use **Revisar estoque de soja** e **Detalhar perdas por mês**. Confirme.
   Em julho de 2027 confira a perda de 10 e informe uma contagem de 70.
2. Selecione agosto em **Último mês já conferido**. Informe 3 de perda no
   mês e 65 na contagem. Use **Ver resultado**. O plano calcula 67 e mostra
   2 a menos na contagem. Para entregar 90, faltam 23 pelo cálculo e 25
   pela contagem. Compare as duas linhas do CSV mensal.
3. Volte a julho e recalcule. Faltam 20 e o CSV mensal tem só julho.
   Salve o plano, reabra e avance até agosto. As 3 perdidas e a contagem
   de 65 devem reaparecer. O caixa previsto cai de R$ 12.200 para R$ 7.000
   porque a parcela de R$ 5.200 venceu sem pagamento.
4. Apague apenas a contagem de agosto e recalcule. A falta calculada
   permanece em 23, sem diferença medida. Se informar zero, faltam 90
   pela contagem. Nenhuma dessas edições altera o caixa.

## 2026-12-13 · há produto suficiente para os dois contratos?

Na [página inicial](index.html), escolha **Planejar minha fazenda**,
**Testar exemplo** e **Testar estoque e perdas**. Dados fictícios.

1. Em julho de 2027, faltam 40 e 50 sacas de soja de 60 kg nos contratos
   17 e 18. Com 140 na abertura, 60 entregues e 10 perdidas, sobram 70.
   Faltam 20 para as 90 pendentes. Confira o alerta e baixe o CSV de
   estoque. Há uma linha para soja e duas no CSV de compromissos.
2. Use **Revisar estoque de soja**. Troque 140 por 160 e recalcule.
   A cobertura passa a exata. O saldo final previsto com faturas continua
   em R$ 12.200. Desfaça a conferência apagando ambos os campos. O saldo
   físico fica desconhecido. Salve e reabra o plano para conferir.
3. Volte ao exemplo com perdas. Avance até agosto sem registrar outro
   pagamento. Ao recalcular, revise as perdas. Mantendo 10, faltam as
   mesmas 20 sacas. Os R$ 5.200 vencidos saem da previsão de entradas
   e o saldo final cai para R$ 7.000. [Como calcular](project.md#estoque-e-perdas).

## 2026-12-13 · a safra acabou e ainda falta entregar

No [plano guiado](projeto.html#guiado), use **Testar exemplo** e **Testar
duas entregas por contrato**. Cenário fictício com soja em sacas de 60 kg.

1. Avance a conferência para junho de 2027. No resultado, confira R$ 89 mil
   a receber e 100 sc pendentes no contrato 17. Para testar só o compromisso
   físico, antes de avançar de ano registre em junho os saldos de R$ 10 mil
   e R$ 40 mil da fatura 1, R$ 15 mil da fatura 2 e R$ 24 mil da fatura 4.
   Recalcule e salve. Mesmo com R$ 0 a receber, ainda faltam 100 sc.
2. Abra **Preparar jul/2027**, informe 5000 na abertura e 2000 na reserva.
   Inicie o exercício. Não é preciso cadastrar uma nova safra. O caixa
   final segue em R$ 5 mil. O compromisso não gera cobrança.
3. Use **Registrar entrega deste contrato**. O número 2 já foi usado.
   Registre a entrega 3 de 60 sc em julho, vencimento em agosto de 2027.
   Confira o preço fixo de R$ 120/sc. Registre R$ 2 mil recebidos em julho
   e confira até julho. Faltam entregar 40 sc e receber R$ 5.200.
   O caixa previsto fecha em R$ 12.200. Compare os dois CSVs.
4. Reabra o plano. Confira agosto sem outro pagamento. A parcela vence e
   o caixa final cai para R$ 7 mil. Ao fechar junho de 2028, passam ao
   exercício seguinte 40 sc com origem em julho de 2026 e R$ 5.200 da
   fatura emitida em julho de 2027. [Método](project.md#entregas-entre-exercícios).

## 2026-12-13 · quanto falta entregar e receber do contrato?

1. Em [Minha fazenda](projeto.html#guiado), use **Testar exemplo** e
   **Testar duas entregas por contrato**. Confirme a troca do exemplo.
   Os valores são fictícios. O contrato 17 é de 1.200 sc de soja de 60 kg
   a R$ 120/sc. Confira as 900 sc da fatura 1, dividida em duas parcelas,
   e as 200 sc da fatura 4. Faltam 100 sc. Dos R$ 132 mil faturados,
   R$ 58 mil foram recebidos. Restam R$ 74 mil.
2. Confira a venda avulsa de 200 sc a R$ 125/sc. Faltam receber R$ 15 mil.
   Assim, a atividade tem R$ 89 mil a receber. O saldo inicial de R$ 5 mil
   já foi quitado. O caixa final da fazenda é R$ 88 mil com faturas e
   R$ 167 mil na previsão original. Não some os dois cenários.
3. Na fatura 4, troque o número da entrega de 2 para 1. Recalcule e
   confira a rejeição da duplicidade. Restaure 2 e diminua o contrato
   para 1.000 sc. As entregas superam o contrato, embora ainda caibam
   nas 1.400 sc vendidas. Antes só o limite da atividade era conferido.
4. Restaure 1.200 sc, salve e reabra. O CSV identifica o contrato nas
   três parcelas vinculadas. Compare o resumo, a impressão e o relatório.
   Para cadastrar do zero, siga [as regras de vínculo](project.md#entregas-por-contrato).

## 2026-12-13 · o que ainda tenho a receber da safra anterior?

No [plano guiado](projeto.html#guiado), use **Testar exemplo** e **Testar
exemplo com faturas**. Esta variação é fictícia.

1. Na fatura 1, mude o vencimento da segunda parcela para agosto de 2027.
   Confira até junho de 2027, use **Ver resultado** e salve o plano.
   Dos R$ 48 mil da parcela, R$ 8 mil já entraram. Somando os R$ 25 mil
   vencidos, ficam R$ 65 mil em três parcelas.
2. Use **Preparar jul/2027**. Informe 5000 na abertura e 2000 na reserva.
   Inicie o exercício e confirme. Antes era preciso digitar os saldos à
   mão. Agora as três parcelas mantêm origem e vencimento sem redigitação.
   Caixa final com faturas de R$ 45 mil, incluindo R$ 40 mil a vencer.
3. Registre R$ 10 mil em julho na parcela de agosto. Confira até julho e
   recalcule. Restam R$ 55 mil em aberto. Os R$ 10 mil recebidos e os
   R$ 30 mil a vencer mantêm o caixa final em R$ 45 mil.
4. Confira agosto sem nova baixa. Os R$ 55 mil estão vencidos. O caixa
   final cai para R$ 15 mil. Salve, reabra e traga o mesmo fechamento
   anterior. Compare as cópias e confira as três linhas no CSV.
5. Adicione soja, 10 ha a 50 sc/ha, R$ 100/sc de 60 kg com recebimento em
   fevereiro de 2028 e custo total de R$ 10 mil em dezembro de 2027.
   Margem de R$ 40 mil. Caixa final de R$ 45 mil na previsão original
   e R$ 55 mil com o recebimento de julho. Os R$ 55 mil vencidos continuam
   fora do caixa. Compare com o relatório impresso.

## 2026-12-13 UTC · duas vendas e um saldo anterior

No [plano guiado](projeto.html#guiado), toque em **Testar exemplo**,
depois em **Testar exemplo com faturas** e confirme a substituição.
Os números são fictícios. Confira [as contas](project.md#vendas-por-fatura)
e expanda a parcela de maio da fatura 1. Há R$ 8 mil antecipados e
R$ 40 mil em aberto. Registre mais R$ 10 mil em maio e avance a conferência
para maio. Confira R$ 55 mil em aberto, todos vencidos. O dinheiro adicional
do mês substitui a expectativa anterior de R$ 40 mil. O saldo final do
cenário passa a R$ 34 mil. A previsão original permanece em R$ 167 mil.
Salve, reabra e compare com o CSV e o relatório. Para uso próprio, escolha
**Começar de novo**. O exemplo conserva a identificação após edição.

## 2026-12-12 · nove jornadas e comparação visual

[Resultados e roteiro da auditoria](auditoria-2026-12-12.md). No
[Painel](painel.html#historico), escolha Café em grão · arábica, Minas
Gerais e últimos cinco anos. Use o rendimento no plano e confira que o preço
ficou vazio. Na [simulação de preço](risco.html), compare uma venda fixa
com uma faixa de preços. O modo completo fica logo depois do formulário.

## 2026-12-12 · roteiro para avaliação prática

Use a [entrada do plano guiado](projeto.html#guiado). Os números abaixo
são fictícios. A demonstração pode ser usada sem conexão depois de extrair
o pacote. Para testar os exemplos, não informe nomes ou dados financeiros reais.

1. Escolha **Testar exemplo**. Confira R$ 636 mil em vendas, R$ 474 mil
   em custos e R$ 162 mil de margem. O plano termina com R$ 167 mil, mas
   fica negativo em dezembro, janeiro e fevereiro. Faltam até R$ 56 mil
   para manter a reserva. Abra dezembro para conferir o motivo.
2. Veja **Soja · vendas registradas**. Das 1.800 sacas, 1.400 já foram
   vendidas e 1.100 entregues. Restam 400 livres, 300 a entregar e R$ 28 mil
   a receber. O volume em estoque inclui as 300 já comprometidas.
3. Salve o plano. Em **Ajustar valores**, altere de 120 para 140 o preço
   da soja e recalcule. A margem passa a R$ 198 mil. O déficit inicial
   permanece porque o pagamento entra em março. Confira que os registros
   das entregas não mudaram.
4. Reabra a cópia. Retire a garantia em dinheiro e recalcule. A falta
   para a reserva diminui para R$ 44 mil. Reative o bloqueio e confira
   os meses. Use **Imprimir ou salvar em PDF**.
5. Comece de novo e teste leite ou corte com seus próprios valores
   fictícios. Experimente editar sem salvar, desfazer pela cópia e
   localizar as ferramentas detalhadas.

### Medição e perfis

Em Chromium, entrada de Projeto em 390 e 1366 px. Contagem de campos
visíveis de formulário dentro do conteúdo principal antes de qualquer
interação, comparando a revisão `49a09b3` com a árvore de trabalho do #24.
Abertura por página, com a mesma altura de 880 px. Não houve pesquisa
de satisfação, observação de produtores ou ensaio em celular físico.

| Observação | Antes | Agora |
|---|---:|---:|
| Campos visíveis ao entrar | 27 | 0 |
| Botões visíveis, incluindo escolha de tarefa | 13 | 7 |
| Arquivos intermediários de uma safra e um orçamento de leite até o caixa | 2 no fluxo de exportação e importação | 0 pelo plano guiado |
| Valores de produção e custo digitados para estimar margem | dependia da ferramenta | 4 em grãos ou corte e 3 em leite, além da escolha da base de custo |

O fluxo simplificado aceita uma atividade de cada tipo e um mês ou rateio
anual por fluxo. Não substitui calendários detalhados. As ferramentas
anteriores, com importação, continuam disponíveis. O teste de papéis é
um roteiro técnico de uso com valores conhecidos. Reproduzir em 320,
390, 768 e 1366 px, inclusive após salvar e reabrir.

| Perfil | Tarefa e resultado observado |
|---|---|
| Soja e milho | Duas atividades, custo por ha e total. A margem de R$ 102 mil cai a R$ 53.280 com preço −10% e quantidade −5%. |
| Corte | 100 animais de 18 @ a R$ 300 com R$ 475 mil de custo. R$ 65 mil de margem e R$ 263,89 por @ para cobrir custos. Animais fracionários recusados. |
| Leite | 120 mil litros a R$ 2,50, custo de R$ 2 por litro. Três recebimentos para duas entregas deixam R$ 8 mil a receber. Pagamento acima do faturado recusado. |
| Diversificada | Exemplo de três atividades. Transferência confirmada ao relatório, atraso e venda, sem arquivo intermediário. |
| Com financiamento | Sem a garantia, retirar também o crédito eleva a falta máxima de R$ 44 mil para R$ 194 mil. |
| Cooperativa ou instituição | Reabrir a cópia, conferir vencimentos, reserva e relatório de impressão. Sem inferência de aprovação. |
| Consultor | Alterar preço, salvar variante, recusar arquivo inválido preservando dados e reabrir a primeira cópia. |

O próximo ensaio com pessoas deve verificar se identificam sem ajuda a
diferença entre estoque livre e comprometido, projeção e realizado,
margem e dinheiro disponível, e se conseguem retomar o plano. Registrar
dúvidas e ações com consentimento, sem armazenar valores privados.

## 2026-12-11 · primeira visita e uso recorrente

Comparação do PR #24 com a revisão imediatamente anterior `64a212d`.
Os perfis são cenários de avaliação técnica. Não houve entrevistas, medição
de satisfação, teste em aparelho físico ou certificação de acessibilidade.

### A decisão antes do formulário

- Produtor iniciante. [Início](index.html) oferece oito perguntas e busca
  local. [Safra](safra.html) separa a margem após despesas da remuneração
  dos recursos próprios. A receita de venda não é automaticamente dinheiro recebido.
- Produtor experiente. Conferir os meses de venda e gasto e a reserva
  antes de simular crédito. [Caixa](liquidez.html) permite editar um mês ou
  todos e indica o primeiro déficit e o recurso necessário.
- Agrônomo e zootecnista. Alternar custo total informado e sete grupos
  sem somar os dois. Em [Pecuária](pecuaria.html), manter o lote ou o leite
  ao mudar de tarefa, rever indicadores e enviar o orçamento ao calendário.
- Consultor. Abrir o JSON em [Projeto](projeto.html#arquivos), testar atraso
  em vendas e conferir os recebíveis que ficaram fora do período.
- Banco ou cooperativa. Conferir premissas e comparar o déficit com e sem
  crédito no relatório de caixa. O fluxo isolado não atesta capacidade
  global de pagamento ou aprovação bancária.
- Analista. Usar os links diretos de [crédito sazonal](investimentos.html#credito-sazonal),
  o nível comercial em [Mercado](mercado.html), o resultado com e sem
  proteção e a cópia confirmada das 13 premissas A → B em [Risco](risco.html).

Uma barra com Início e cinco grupos substitui a lista única de 18 destinos
no computador. No celular, o menu abre antes dos grupos. Uma ferramenta
sem atalho pode exigir uma abertura a mais. A busca aceita as perguntas
da capa, termos sem acentos e sinônimos previstos. O modelo por tarefas
preserva os nós e valores ao trocar de painel, com “Ver tudo” em dez páginas.
Essa opção atende a quem precisa comparar blocos. Os arquivos autônomos
continuam funcionais sem servidor, sessão ou armazenamento persistente.

### Como reproduzir a comparação

Chromium 156, perfil temporário, HTML e JSON locais por rotas interceptadas,
altura 844 px, larguras 320, 360, 390, 768 e 1366 px. Na revisão anterior
use `git archive 64a212d docs` para obter os mesmos arquivos. O roteiro usa
o exemplo de 100 ha, 60 sacas por ha, R$ 150 por saca e R$ 5.000/ha de COE.
Recebimento no mês 6, desembolsos iguais do mês 1 ao 5.

| Início até primeira falta de caixa em Safra | Antes | Agora |
|---|---:|---:|
| Acionamentos a 390 px | 7 | 3 |
| Acionamentos a 1366 px | 6 | 3 |
| Páginas usadas | 3 | 2 |
| Transferências por arquivo | 1 | 0 |
| Totais de receita e despesa redigitados | 0 | 0 |
| Valores de caixa e reserva a preencher para sair do exemplo anterior | 2 | 2 |

Contagem de botões e links, sem rolagem, foco, digitação ou seletor de arquivo.
Antes, abrir Menu no celular, entrar em Safra, copiar, preparar, baixar,
seguir para Liquidez, escolher o arquivo e importar. A importação conservava
R$ 3.000 e R$ 1.000 do exemplo. Agora, entrar pela pergunta da safra, copiar,
informar explicitamente os mesmos dois valores e calcular. Sem ambos, só
o calendário pode ser baixado. No exemplo original, portanto, há **duas
entradas explícitas adicionais** para evitar adotar caixa fictício. A antiga
importação já evitava redigitar os totais. As duas rotas dão falta de
R$ 497.000 e de R$ 498.000 para manter a reserva no mês 5.

### O que aparece ao abrir cada página

A 390 px, contar no `main` os controles `input`, `select` e `textarea` que têm
retângulos de layout, exceto descendentes de `details` fechados. Inclui os
itens abaixo da dobra. Entre eles, contar os que têm `required` e não têm
`disabled` no elemento. Indicadores contam só elementos `.metric` expostos
pelo mesmo critério. A tabela abaixo usa
HTTP local com os arquivos JSON disponíveis e aguarda em Mercado o aviso
de carregamento integral do histórico CEPEA. O teste de integração também
registra a abertura por arquivo. Nesse caso o histórico adicional depende
de importação manual e a contagem de Mercado pode mudar.
O número de marcas HTML não mede requisitos do modelo. Safra, por exemplo,
valida em JavaScript os quatro números principais e tem duas seleções.
Ocultar campos de outro painel não elimina as premissas desse painel.

| Página | Controles | Com required | Indicadores |
|---|---:|---:|---:|
| atividades | 0 → 0 | 0 → 0 | 0 → 0 |
| comparar | 8 → 8 | 0 → 0 | 0 → 0 |
| continuidade | 47 → 10 | 0 → 0 | 15 → 6 |
| custos | 22 → 10 | 20 → 9 | 13 → 10 |
| decisoes | 36 → 11 | 0 → 0 | 24 → 6 |
| hedge | 12 → 12 | 0 → 0 | 6 → 6 |
| index | 8 → 9 | 8 → 8 | 5 → 5 |
| investimentos | 21 → 4 | 12 → 3 | 0 → 0 |
| liquidez | 79 → 11 | 76 → 10 | 0 → 0 |
| maquinas | 20 → 4 | 18 → 4 | 7 → 3 |
| mercado | 10 → 8 | 0 → 0 | 18 → 18 |
| painel | 7 → 7 | 4 → 4 | 0 → 0 |
| pecuaria | 39 → 14 | 36 → 12 | 42 → 4 |
| planejamento | 26 → 15 | 26 → 15 | 7 → 3 |
| projeto | 118 → 27 | 9 → 0 | 4 → 0 |
| propriedade | 30 → 18 | 0 → 0 | 12 → 6 |
| risco | 28 → 28 | 28 → 28 | 0 → 0 |
| safra | 15 → 7 | 5 → 0 | 6 → 0 |
| Total das 18 páginas | 526 → 203 | 242 → 93 | 159 → 67 |

A busca acrescentou um campo ao início. Em Risco, o número de controles
não caiu, mas copiar A evita preencher B inteiro. No Painel, o primeiro
campo passou de 1.626 para 592 px do topo. A página com todas as ferramentas
e os painéis avançados continuam extensos. Não foi observado transbordamento
horizontal do documento em nenhuma das cinco larguras em ambas as revisões.
Tabelas largas têm rolagem própria. [Testes e limites](../TESTS.md).

### Referências públicas consultadas em 2026-12-11

- [Aegro](https://aegro.com.br/) aproxima planejamento, custos e rentabilidade
  por safra. [FINPACK, Universidade de Minnesota](https://finpack.umn.edu/)
  distingue resultado anterior, caixa projetado e testes de estresse.
  A aplicação conserva a separação entre despesa, resultado e dívida.
- [Gov.br](https://www.gov.br/pt-br) combina busca e acesso direto.
  [AgManager, Kansas State](https://www.agmanager.info/) organiza temas
  de mercado e risco. Aqui a busca percorre os mesmos destinos do menu.
- [GOV.UK](https://www.gov.uk/service-manual/design/form-structure) orienta
  perguntar só o necessário e adaptar o caminho às respostas.
  [W3C WAI](https://www.w3.org/WAI/tutorials/forms/multi-page/) orienta
  grupos lógicos e indicação de etapas. Adotamos grupos e seções locais
  para evitar perder o rascunho ao avançar.

Análise de material público, sem acesso às áreas privadas dos produtos.
As escolhas precisam ser validadas com pessoas dos perfis acima, inclusive
com leitor de tela, luz externa e celular de baixo desempenho.

## Histórico de 0.12.0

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
