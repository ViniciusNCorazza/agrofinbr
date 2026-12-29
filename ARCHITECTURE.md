# Arquitetura do AgroFinBR

## 2026-12-29 · complemento da PPM 94

`dairyComparison` só aceita a seleção local de leite do histórico.
Alinha o volume anual em litros da PPM 74 com as vacas ordenhadas
da PPM 94 por código territorial e ano. Exige contagem positiva e
produção numérica nos dois anos. A razão de cada ano e a variação
são calculadas diretamente dos inteiros. O quadro e o relatório
estático compartilham o mesmo conteúdo e a consulta da tabela 94.
O complemento não integra o vetor de indicadores da tabela 74.
A CLI, os JSONs e os municípios não recebem contagens da UF.
Ao trocar de origem, a seção e a segunda consulta são removidas.

## 2026-12-29 · referência pública de uma coluna do quadro

`planReference` valida o mesmo fragmento público no histórico e em cada
coluna. `pairPlanLinks` usa o par ativo de origem histórica. Os filtros
do gráfico podem apontar para outro ano. Sem área e toneladas positivas
ou sem mapeamento no Plano, omitir o atalho correspondente. Reconstruir
os links ao mudar a referência e removê-los na demonstração ou importação.

O destino abre isolado da aba de origem com `noopener noreferrer`.
Somente cultura, território e ano identificam a observação. O Plano
recalcula a média a partir dos inteiros da PAM e da massa da unidade de
venda. O valor exibido em kg/ha no quadro não é uma entrada na conversão.
A aplicação da referência é explícita e deixa preço, área e custo em branco
em uma nova simulação.

## 2026-12-29 · precisão e exportação dos pares do IBGE

A função `historyReport` reconstrói o par por categoria, código público
e ano final validados. O HTML estático recebe os indicadores e os dados
originais, sem serializar a página, o arquivo importado ou os campos
da propriedade. Sem scripts, formulários, ativos remotos ou consulta
automática. A URL do SIDRA é texto. Uma tabela preserva a escala da
fonte e os marcadores. A outra usa as mesmas conversões do quadro.
O mapa de variáveis e escalas também valida os relatórios da CLI.

Em Python, `_ratio_indicator` usa os mesmos produtos cruzados da
comparação local antes de dividir. A escala de unidade é comum aos
dois anos e se cancela na variação. As divisões continuam em Decimal
com 40 dígitos significativos. O HTML usa `ROUND_HALF_UP` em contexto
local, sem afetar CSV, JSON ou o modo de arredondamento do chamador.
Mudanças nos últimos dígitos de variações calculadas podem alterar
assinaturas derivadas sem revisão das observações.

## 2026-12-29 · do histórico para o comparador regional

`historyPair` aceita somente categoria, território público local e ano
final inteiro. Reúne séries pelo ano civil e preserva os limites da API.
Mil litros e mil reais passam para litros e reais. Para haver quadro,
um indicador precisa ser numérico nos dois anos. Bases nulas ou zero
não geram percentual. As razões compartilham os denominadores com
`derive`. A variação usa produtos cruzados inteiros e arredonda somente
a apresentação a centésimos, com empates para longe de zero.

A referência ativa pode ser demonstração, histórico ou arquivo. Mudar
filtros não substitui o quadro. Reabrir o mesmo par mantém entradas.
`replaceReport` verifica os quatro campos no momento da troca, inclusive
após validar um JSON. Cada mudança invalida leituras pendentes. Cancelar
mantém entradas, resultados e seleção. Mudar só a unidade do indicador
econômico preserva o total e confirma o descarte do denominador. Nenhum
valor da propriedade entra em URLs ou armazenamento.

## 2026-12-29 · limites dos pares regionais

O primeiro ano de cada vetor da PAM 1613 é compartilhado entre o
validador de séries e a biblioteca. `_first_crop_year` limita o ano
anterior do par pela unidade e pela janela examinada. O auditor conectado
agrupa por esse limite antes de dividir em lotes. No Painel, `firstPairYear`
calcula o ano final mínimo pela extensão da série nacional encerrada em 2025.
As seis categorias tardias mantêm o limite 2012/2013, mesmo com vetores
iniciados em 2002. Café total começa em grão em 2002. Nunca inferir
compatibilidade pela legenda genérica de toneladas.

## 2026-12-29 · unidades das frutas e versões de referências

A PAM 1612 usa toneladas para melancia e melão desde 2001. Os códigos
2709 e 2710 entram juntos nas séries físicas e monetárias, com primeiro
par em 2001/2002. O Plano calcula kg/ha e mantém preço manual. A conciliação
exige a unidade específica do produto, mesmo quando ambos usam kg. Ausência
de quantidade ou área não gera rendimento nem referência substituta.

A edição 29/12 agrupa rendimentos e preços na mesma assinatura, calculada
contra o HTML anterior. Mudanças sucessivas da mesma chave são resolvidas
pela edição do plano, inclusive no CSV. A data da coleta identifica a
origem da série, separada do ano agrícola e da semana da cotação.

## 2026-12-29 · relatório portátil do Painel

`creditReport` recebe apenas modo e mês final. Resolve o par em
`creditWindows` antes de gerar o HTML. A tabela usa a chave ano e mês
para obter a observação de um ano antes. A comparação do resumo exige
doze fluxos anteriores, mesmo se algumas linhas mensais já tiverem
comparação. O modo de saldos omite concessões. Os valores vêm somente
da base pública. Sem cópia do DOM, formulários, scripts ou recursos
externos no arquivo. A CSP desativa a rede e permite o estilo embutido.
Mesma ação de download local do CSV. [Uso](docs/credit.md#salvar-o-relatório-direto-no-painel).

## 2026-12-29 · revisão de séries do Banco Central

A revisão de agosto e outubro e os pares de novembro atualizam a
impressão de `CREDIT` de forma explícita. `CREDIT_EARLY` segue intacto.
O verificador compara cada mês, inclusive os anteriores ao último
publicado. A [tabela de revisões](docs/credit.md#revisão-de-novembro-de-2026)
registra o efeito da troca da base sem alterar arquivos já exportados.

## 2026-12-29 · janelas de crédito pelo SGS ou CSV

`RuralCreditWindow` guarda doze pares mensais em milhões de reais,
dois totais de fluxo e dois saldos de fechamento. A consulta e a leitura
local compartilham as datas e a agregação. A API do BCB recebe intervalos
delimitados por série. Ausência de observação solicitada invalida a
consulta. No CSV do Painel ou da biblioteca, os meses anteriores são
opcionais. Campo de comparação ausente é `None`, diferente de zero.
A leitura é local, limitada e sem consulta alternativa. `source`
distingue `csv`, `sgs` e objeto manual. A reexportação preserva as três
colunas e recorta apenas os 12 meses. A CLI e o HTML anteriores mantêm
os modos civil e julho a junho. [Contrato](docs/credit.md#recalcular-um-período-sem-internet).

## 2026-12-29 · consistência dos relatórios mensais

Antes de renderizar o crédito, validar doze meses consecutivos desde
janeiro ou julho, soma das concessões e saldo final. A divisão para
participação ocorre no contexto decimal local com 40 dígitos e
ROUND_HALF_UP. O gerador comum aplica regras de apresentação específicas
aos dois relatórios. Datas e valores ficam inteiros com rolagem da
tabela. Na impressão, o calendário de exposição permite quebra de linha
nas colunas de identificação e unidade.

## 2026-12-22 · início da série por categoria

A [PAM 1613](docs/regional.md#lavouras-permanentes-antes-de-2002) usa
anos iniciais por código de cultura. O verificador exige a extensão
correta em cada território. O último ano comum de 2025 ancora os vetores.
O deslocamento entre 215 e o par 216/214 preserva o ano de referência.
As séries com mudança de unidade usam apenas anos comparáveis. O guia
recebe os mesmos pares físicos das culturas elegíveis. Na edição de
22/12, o delta inverso retira exatamente as chaves novas ao reconstruir
a edição de 17/12. A impressão das edições anteriores continua exigida.

## 2026-12-22 · períodos móveis de crédito

No Painel, `CREDIT_EARLY` é o prefixo de pares mês e saldo. A composição
local usa concessão nula antes de `CREDIT`, sem alterar os dados da
interseção ou seu CSV. `creditWindows` acumula apenas fluxos de doze
meses completos e compara o saldo final com o de doze meses atrás.
O agrupamento de saldos por ano admite períodos parciais e nunca soma
a carteira. As porcentagens usam razão inteira com arredondamento a
centésimos. O verificador confere datas, cobertura, hashes e códigos do
catálogo. A consulta online é opcional e não atualiza a edição.

## 2026-12-17 · relatório HTML de crédito rural PF (`credit-year`)

`rural_credit_report_html` (`src/agrofinbr/reporting.py`, exportado em
`src/agrofinbr/__init__.py` e exposto por `agrofinbr credit-year --html [--title]`)
gera um relatório HTML autônomo e imprimível com CSP estrita (`default-src 'none'`)
para `RuralCreditYear` e `RuralCreditCropYear`. Os valores permanecem em milhões
de reais nominais (`R$ mi`), com gráfico de barras horizontais não negativas
(`#rural-credit-chart`) apenas para concessões (SGS 20701) e tabela mensal de
12 observações separando fluxo (concessões) de estoque (saldo SGS 20609).

## 2026-12-17 · relatório HTML de conciliação e scripts UTF-8

`reconciliation_report_html` (`src/agrofinbr/reporting.py`, exportado em
`src/agrofinbr/__init__.py` e exposto por `agrofinbr reconcile --html [--title]`)
gera um relatório HTML autônomo e imprimível com CSP estrita (`default-src 'none'`),
apenas um bloco de gráfico assinado (`#reconciliation-chart`), resumo executivo,
fluxo mensal de 12 meses e calendário de exposição por lote. Resumos herdados
construídos com os 10 argumentos originais omitem as colunas brutas de ganhos/perdas
e não exibem tabela vazia de eventos. `price_protection_report_html` passa a ativar
`include_warn=True` para estilizar avisos `.warn`. Nenhuma alteração no JSON V1 ou
nas 18 páginas `docs/*.html`. `scripts/sync_interface.py` e
`scripts/check_production_history.py` leem e gravam HTML explicitamente em UTF-8
(LF na escrita).

## 2026-12-17 · compatibilidade do resumo de conciliação

A classe pública `Reconciliation` mantém os dez parâmetros originais.
Em um resumo antigo, as tuplas mensais vazias indicam que o calendário
é desconhecido. Um mês sem movimento em um relatório recalculado tem
zero explícito. Só o ajuste líquido não permite separar entradas e saídas
simultâneas. A exportação exige doze meses de cada lado e recusa vendas
sem nenhum evento. Uma planilha só de repasses internos, recalculada com
`reconcile`, pode ter doze fechamentos sem eventos de venda.

## 2026-12-17 · avaliação reproduzível

`scripts/build_evaluation.py` monta os arquivos permitidos em ordem
estável, sem varrer diretórios. Cada entrada é arquivo regular 0644,
com data mínima do formato ZIP, sistema Unix e Deflate nível 9. A
montagem termina em memória antes de criar o destino em modo exclusivo.
A conferência reconstrói os mesmos bytes e lê no máximo o tamanho
esperado mais um byte do candidato. Não interpreta o diretório ou extrai
membros do arquivo fornecido. [Escopo da verificação](docs/usability.md#conferir-o-pacote-de-avaliação).

## 2026-12-17 · produtividade anual do leite

O indicador físico 7 é restrito a leite. `PPM_COWS` guarda o vetor de
vacas da tabela 94 da edição do plano e usa o volume existente no Painel.
A conferência confronta as duas páginas e a impressão digital da edição.
A ligação `#ppm-leite-31-2025` requer par observado e território válido.
Sem referência, a página avisa e não liga a seleção inicial ao plano.

Comparação em litros por vaca por ano. Volume com até seis decimais e
limite de 10¹² L, contagem inteira positiva até 999.999.999. Diferença
absoluta, percentual e médias calculadas com razões inteiras, arredondadas
somente na apresentação a centésimos, com empate afastado de zero.
Sem extrapolar para litros comercializados ou dias de lactação. A série
física e a média monetária por litro mantêm os CSVs anteriores.

## 2026-12-17 · séries anuais da PPM

O Painel compartilha a aritmética racional da PAM. `PPM_VALUES` contém
apenas a variável 215 das tabelas 74 e 3940. A chave é categoria,
território e ano, alinhados em 2025. A métrica 3 mantém mil reais e a
6 usa o [divisor próprio do produto](docs/regional.md#valor-da-produção-animal-e-da-aquicultura).
O CSV monetário inclui `quantidade_original` e `unidade_quantidade`.
Nenhum ajuste na série física, no CSV da PAM ou nos modelos de venda.

Cada grupo inicia no indicador físico. O seletor mantém a métrica entre
produtos da PPM compatíveis e atualiza a unidade. Rebanhos não têm
indicador monetário. Um denominador nulo não invalida o total.

## 2026-12-17 · consultas no formulário de projeto

O rascunho pertence à aba de origem. Os links de consulta do formulário
usam outra aba com `noopener noreferrer`. A conciliação reutiliza o código
do contrato em `hedge.html#CCM` ou `#BGI`, sem transportar a posição. Trocar
para produto inelegível remove o fragmento. A importação permanece explícita.

## 2026-12-17 · eventos da conciliação

V1 preservado. `reconcile` registra eventos por lote enquanto calcula
as mesmas parcelas físicas e ajustes. Um pagamento de ajuste é negativo
no evento e positivo na coluna de saídas. Fechamento com futuros menos
fechamento sem eles coincide com a soma acumulada dos ajustes. A ordem
por mês, lote e tipo é determinística. A liquidação residual permanece
mesmo a zero. A única subdivisão de volume é a da parcela livre.
`exposure_csv` e `exposureCsv` separam movimentos e saldos de fim de
mês. O CSV de orçamento e a leitura dos arquivos anteriores não mudam.

## 2026-12-17 · caminho de volta ao Painel

As duas páginas leem `#pam-<atividade>-<território>-<ano>` na abertura.
O Painel resolve a atividade por `guidedCrops` e exige área colhida e
tonelagem positivas no mesmo ano e local. Um fragmento de referência
inválido gera aviso e não oferece para transferência a seleção padrão.
O guia abre a consulta com `noopener noreferrer` em outra aba. O link da
consulta acompanha a escolha atual. O das premissas é gerado com a
referência gravada. A ficha não importa dados do plano.

## 2026-12-17 · base monetária dos indicadores anuais

O quinto argumento de `annual` e `historyCsv` admite `nominal` por padrão
e `2025` apenas para os indicadores monetários. `PAM_IPCA` contém as somas
dos doze números-índice em centésimos de ponto. `annual_ipca` reconstrói
cada soma de `PUBLIC_IPCA` no Mercado e rejeita mês ausente, repetido ou
fora de ordem. O quociente e a variação real preservam as frações inteiras
até a última operação. A base real nunca substitui a série de origem.

## 2026-12-17 · valor anual separado dos volumes

`PAM_VALUES` cobre a variável 215 em um vetor por categoria e local.
`annual` alinha os anos ao fim comum de 2025 e mantém as janelas originais
em `PRODUCTION`. Indicadores 3, 4 e 5 significam mil reais, reais por
hectare e reais por tonelada. Apenas seu CSV inclui a coluna nominal.
As duas razões usam inteiros para converter mil reais a centavos e
arredondar sem duplo arredondamento. O gráfico usa os mesmos valores da
tabela. Somente a série de rendimento positivo oferece o atalho ao plano.

## 2026-12-17 · equivalência por peso líquido

`packageQuote` aceita apenas lavouras. Reutiliza a massa da unidade de
venda de `kgPerUnit` e o produto arredondado do guia para volume e receita.
Com preço da embalagem P em centavos, peso W em centésimos de kg, K kg
por unidade e Q centésimos de unidade, a taxa é P × K × 100 ÷ W.
A receita proporcional usa P × K × Q ÷ W sem arredondar a taxa.
Cada total arredonda ao centavo, elevando empates. Valores acima do
limite do guia e taxas convertidas nulas são rejeitados. Alterar área
ou rendimento atualiza a prévia. A aplicação segue o fluxo de edição
manual do preço, preservando a referência de rendimento. Sem novo formato.

## 2026-12-17 · previsões na conciliação

A venda física V1 mantém o identificador da atividade guiada. Os 69
identificadores e o genérico `kg` têm o mesmo contrato monetário em Python
e JavaScript. Só `milho_sc60` e `boi_arroba` admitem futuros. Trocar a
unidade invalida quantidades e preços anteriores, sem conversão implícita.
O guia associa uma previsão de mês explícito a cada par atividade/mês
em memória. A identidade inclui origem, base e previsões, pois quantidades
e preços diferentes podem gerar o mesmo total. Reenvio idêntico preserva
linhas e exclui origens ocupadas, inclusive repasses. A inicialização de
outra base ou a leitura do arquivo independente descarta os atalhos.

## 2026-12-17 · catálogo comum e revisão do guia

[guide_crops.py](scripts/guide_crops.py) liga a categoria PAM ao código
do plano. O sincronizador da interface usa os nomes e as classes do Painel
e gera os atalhos e unidades. A seleção de 2025 é explícita. Uma nova safra
não apaga culturas antigas. A busca local por tokens ignora acentos, não
entra nos dados e não invalida o cálculo. A URL aceita só chaves públicas
conhecidas, inclusive códigos compostos com sublinhado.

Além das diferenças ponto a ponto, `guide_versions.py` permite um quarto
campo opcional com as culturas PAM inteiras que entraram nessa edição.
Recuar uma edição retira só as chaves PAM desses produtos e reverte os
demais pontos. Produto duplicado, sobreposição ou digest divergente
interrompem a verificação. A revisão de milho continua individual. A
prévia enumera cada diferença antes da escrita. [Procedimento](#2026-12-15--sincronização-de-preços-e-rendimentos-do-guia).

## 2026-12-15 · exemplos diretos e pacote offline

`scripts/sync_interface.py --write` sincroniza o bloco de exemplos do
guia e a CSP. A lista de sete nomes vem de `EXAMPLES`. Cada JSON de
`scripts/evaluation` precisa da marca `demo` e de listas de campos
simples. Objetos, marcação HTML e planos próprios são recusados.
O fragmento `#exemplo-<nome>` só resolve chaves próprias na abertura.
O leitor normal valida o plano antes de mostrar o resultado. Trocar
o fragmento durante a edição não carrega outro exemplo.

[Gerador](scripts/build_evaluation.py) e [teste de pacote](tests/test_evaluation.py)
conferem atalhos, exemplos, arquivos e documentação. Referências a
arquivos exclusivos do repositório aparecem em texto no Markdown
empacotado. Os destinos externos permanecem intactos. O ZIP inclui
`SECURITY.md` junto de `PRIVACY.md`. Nenhuma coleta na abertura.

## 2026-12-15 · seleção local de custos no guia

A seleção por UF e ano usa apenas abas aceitas para a atividade e a etapa,
em ordem decrescente de `reference_month`. O ano vem desse campo validado.
O texto de safra fica intacto. A identidade segue `normalize_conab_costs.py`
com produto, município, UF, safra, mês, descrições, base de cálculo, tipo,
etapa e produtividade original. Nome da aba e valores de custo ficam fora
da chave. Coincidências geram aviso contextual no relatório completo.

A busca e as contagens são transitórias. Só a referência individual validada
entra no JSON de sempre. O guia recalcula avisos de período e UF com as
origens aplicadas. O [CSV de margens](docs/project.md#margem-por-atividade)
acrescenta UF e mês se houver custo de referência. Nenhum texto livre do
relatório passa ao CSV. O custo local continua fora dos fluxos do plano.

## 2026-12-15 · sincronização de preços e rendimentos do guia

Após rever as séries, preserve o HTML anterior e execute
`PYTHONPATH=src python scripts/check_production_history.py --write-panel --write-yields`.
As opções funcionam também isoladamente. `GUIDED` associa atividade e
categoria da PAM. O gerador copia os vetores originais de área e produção,
inclusive lacunas, e recalcula o CSP uma vez. O atalho do Painel passa
apenas chaves conhecidas pelo guia. Para um recorte alterado, o comando
interrompe a execução e exige [revisão da edição](#2026-12-14--edições-das-referências-no-guia).
A edição de 2026-12-15 registra 2.003 inclusões reversíveis.

O mapeamento de custos liga cada arquivo à cultura elegível. O guia
guarda `laranja_t`, `canola_sc60`, `girassol_sc60` e `mamona_sc60`
nos contratos e nas saídas de estoque. A conciliação separada de preços
mantém as unidades anteriores. Atualize também Comparar após editar
o modelo comum. [Unidades e hipóteses](docs/project.md).

## 2026-12-15 · metas e histórico regional

`yieldCoverage` usa os centésimos de `regionalYield` e as metas de
`marginComparison`. Mantém dez posições, inclusive ausências. A região em
consulta é transitória. `yieldCsv` revalida a cópia e a chave territorial.
O resumo curto, o fluxo V2 e as cópias V1–V10 permanecem iguais.
[Método](docs/project.md#em-quantos-anos-a-região-atingiu-a-meta-de-rendimento).

## 2026-12-15 · DERAL mensal verificado

`readDeralFiles` valida tamanho e SHA-256 antes de extrair os intervalos
BIFF8 revisados. `combineDeral` reúne só chaves idênticas, rejeita preços
divergentes na mesma data e preserva os nomes das edições. A troca do
conjunto em memória é posterior à validação do lote. O prefixo de chave
separa os originais dos CSVs declarados. Meses usam o último dia da
competência. A unidade `BRL/40.8kg` fica distinta de `BRL/cx40.8kg` em
Python e JavaScript. [Notas de manutenção](docs/deral-pr.md).

## 2026-12-15 · compras no plano guiado

`paymentWindows` calcula em centavos o limite por pagamento para cada
início possível. Considera os saldos livres originais até o último mês.
`paymentOptions` separa os cenários e exclui meses já conferidos.
`paymentCsv` revalida a cópia. A consulta é temporária, fora das cópias
V1–V10 e dos fluxos transferidos. [Método](docs/project.md#quanto-cabe-pagar-por-mês).

## 2026-12-15 · arquivo de atacado no Mercado

`readProhort` verifica tamanho e SHA-256 sobre os bytes originais antes
de validar todas as linhas. `parseProhort` agrupa o recorte por produto
e entreposto. A tela só troca o conjunto após validar a edição inteira.
A consulta usa um mapa em memória separado de `mergeSeries`, com chaves
próprias e uma edição por vez. Os limites de importação geral permanecem.
O CSV nominal usa `wholesale/daily/local` e preserva a unidade, inclusive
`BRL/un` em Python e JavaScript. Uma reimportação não recupera o selo de
verificação do original. [Contrato e limites](docs/market.md#atacado-nas-ceasas).

## 2026-12-15 · reforços para manter a reserva

No guia, `liquidity` deriva `funding` em centavos para cada alternativa
de caixa. O vetor começa na abertura e segue os 12 saldos já líquidos da
garantia. A cada data o total acumulado equivale à maior diferença positiva
entre reserva e saldo até então. A conferência em Decimal refaz os fluxos
e compara os mínimos de cada trecho. [Método e CSV](docs/project.md#quando-reforçar-o-caixa).

A tela e as impressões usam o resultado em memória. `fundingCsv` revalida
a cópia antes de exportar. Os reforços não entram no JSON, no fluxo V2
ou na dívida. O contrato das cópias V1–V10 permanece o mesmo.

## 2026-12-14 · edições das referências no guia

O fragmento do Mercado identifica apenas um ponto público. O guia
resolve o valor local, confirma a aplicação e invalida a atribuição
em edição manual. O exemplo integrado é carregado só na abertura da
página. O resumo usa a mesma cópia calculada da tela e do CSV.
O leitor V1–V10 aceita valores atribuídos à fonte quando comprovados
pela edição atual ou anterior. [Contrato e limites](docs/project.md).

`scripts/guide_versions.py` indexa 19.090 preços e rendimentos iniciais
por produto, fonte, local e data. Valores em centésimos na unidade do
guia. SHA-256 do mapa canônico por edição e diferenças reversas para
reconstruir cada antecessora até a âncora de `936f475`. Uma inclusão
tem valor anterior nulo. A conferência protege contra perda acidental
de histórico. Não autentica a autoria de arquivos. O histórico cobre
os valores aplicáveis ao guia, não os arquivos brutos das fontes.

1. Antes de atualizar, guarde o HTML revisado com
   `git show HEAD:docs/projeto.html > anterior.html` fora dos arquivos a
   incluir no commit. Atualize os dados após a revisão das fontes.
2. Para o Painel, use o comando de sincronização abaixo. Ao alterar o
   recorte ele interrompe a verificação e pede a revisão das diferenças.
3. Execute `python scripts/guide_versions.py anterior.html AAAA-MM-DD`
   com data posterior à edição vigente. Examine inclusões, alterações,
   exclusões e unidades. Se a unidade, definição ou origem mudou,
   trate a nova série separadamente. Não aprove como revisão numérica.
4. Após a revisão repita com `--write` para atualizar histórico e CSP.
   Rode `PYTHONPATH=src python scripts/check_production_history.py`,
   testes de cópias, paridade e navegador. Sem alteração de valores,
   mantenha a edição. Não renove a âncora nem descarte as diferenças.

## 2026-12-14 · séries semanais no plano

O Mercado guarda os pontos do Painel Commodities e o registro de
aquisição. Após revisar novas edições, executar
`PYTHONPATH=src python scripts/check_production_history.py --write-panel`
para sincronizar o recorte do guia e seu CSP. Sem a opção, o script
compara as páginas offline. A conversão em Decimal exige centavos
exatos na unidade de venda. Cada vetor usa as datas observadas em comum
como índice e campos vazios para lacunas. O navegador decodifica sob
demanda por atividade. A cópia guarda [a chave de origem](docs/project.md#preço-da-semana)
e o leitor exige correspondência exata. Antes de revisar preços futuros,
testar as cópias antigas, inclusive referências a valores retificados.

## 2026-12-13 · comparação de atividades

O guia preserva o formato salvo. `guidePlan` calcula os dois conjuntos
de volumes, preços, gastos e fluxos. `marginComparison` deriva indicadores
em inteiros para tela e CSV, inclusive a contribuição de cada atividade
na mesma data. O exportador revalida o plano e só inclui dimensões e
valores controlados. CSV em UTF-8 com BOM, CRLF, separador ponto e vírgula
e vírgula decimal. Células vazias preservam ausência ou inaplicabilidade.
O seletor de consulta é transitório. Apenas aplicar ou editar muda a
premissa. [Método](docs/project.md#margem-por-atividade).

## 2026-12-13 · alimentação e preços mínimos

O quarto campo do guia aceita a lista de variações anterior ou três
percentuais em texto decimal. O terceiro é opcional, positivo e até
100. Ele requer corte ou leite e alimentação explícita em cada um.
Quando não há alta, o gravador preserva o formato anterior. Leitores
antigos podem rejeitar o terceiro percentual. `guidePlan` separa o
acréscimo por atividade e recalcula apenas o calendário simulado.

Em Pecuária, `cashLimits` representa as entradas decimais do navegador
em escala inteira comum. A divisão de valores inteiros define preços
mínimos e tetos de gastos em centavos. A análise de desempenho mantém
seus indicadores sem o arredondamento comercial. A paridade verifica
os dois lados do limite com frações exatas em Python.

## 2026-12-13 · orçamento e referências locais

- A atividade do guia preserva os formatos de seis a oito campos. O nono
  opcional é `[itens, referência]`. Nas posições sete e oito use nulo
  para origens ausentes. Pelo menos um componente do nono precisa existir.
  Cinco textos decimais ou vazios seguem a ordem de `costNames`. A soma
  em centavos precisa conferir com o custo do plano antes da restauração.
  Leitores antigos podem rejeitar o campo adicional.
- O teste de paridade do leitor Conab inclui Projeto, Custos, Liquidez
  e Safra. Só uma aba validada por atividade pode viajar no plano. A
  origem é declarada, sem autenticação. A comparação mantém a receita
  e o custo próprios separados das três camadas. Valores decimais são
  arredondados a centavos antes da diferença por hectare.
- O conversor opcional do Incaper usa entrada por hash e saída de
  `market_json` com fonte local. Somente o script usa Poppler. A página
  conserva a seleção importada mesmo ao terminar a carga do CEPEA.

## 2026-12-13 · referências e planejamento

- SIDRA → vetores compactos da produção → Painel e subconjunto de
  rendimento do guia. Cada medida ocupa uma sequência com separador
  vírgula. Campo vazio representa `...`, zero e traço são distintos.
  A reconstrução ocorre uma vez. O verificador Python compara valores
  decodificados, locais, unidades e hash canônico.
- Boletins Conab do Mercado → seleção por produto e unidade → [plano](docs/project.md).
  Somente o usuário aplica uma semana. A cópia guarda a referência
  pública e revalida o valor ao abrir. Nenhuma entrada da fazenda vai
  para a URL. A base mensal do BCB é independente das hipóteses de crédito.
- Contratos V10 → compromissos no mês da assinatura → entrega e fatura
  simultâneas → parcelas e baixas. A validação inclui os contratos
  posteriores para detectar duplicidades. Os totais do corte os excluem.
- [Gerador da avaliação](scripts/build_evaluation.py) → lista fechada de
  páginas e exemplos. O Mercado do ZIP passa os mesmos bytes normalizados
  ao leitor com hash, sem requisições. CSP recalculada e conexão bloqueada.
  O site usual continua carregando somente os arquivos necessários.

## 2026-12-13 · redução do compromisso físico

O guia V9 amplia os contratos atuais e transportados com pares mensais
opcionais. `releases` valida o conjunto salvo, calcula a redução no corte
e separa meses posteriores. A reconciliação das vendas parte do bruto.
A redução afeta o compromisso pendente, sem alterar o livro de parcelas.
`stockHistory` desconta o cancelamento apenas na obrigação do mês e
`openDeliveries` transfere o restante líquido. A chave de reimportação
continua sendo a abertura original. [Formato](docs/project.md#cancelamento-de-volume-por-acordo).

## 2026-12-13 · comparação e compromisso de entrega

O histórico usa os códigos da API regional. O verificador consulta lotes
de até dez categorias, valida cada grade e reconstrói o mesmo conjunto
normalizado. A comparação reutiliza `annual` e `compareYield`. A referência
do plano continua restrita ao subconjunto conferido em `YIELDS`.

`reconcileContracts` distingue o estado explícito `"pending"` de vínculos
inválidos. Só a linha com contratos admite zero faturas. A virada conserva
esse estado até a primeira entrega, quando passa a guardar identificadores
reais. A soma auxiliar exige confirmação e não substitui as verificações de
volume, preço e unicidade. [Formato e compatibilidade](docs/project.md#entregas-por-contrato).

## Destinação do estoque reservado · 2026-12-13

`stockVersion` escolhe a menor versão compatível de V5 a V8 e confere
a versão recebida. No V8, `stockHistory` aceita meses com duas quantidades
adicionais em centésimos. `null` preserva ausência de declaração. O resumo
usa o último saldo mensal até a conferência. Só entregas das faturas
reduzem o compromisso. `stockColumns` acrescenta as mesmas colunas aos dois
CSVs de estoque quando há registro no período. O histórico posterior
permanece no JSON. Os módulos financeiros não recebem esses movimentos.

## Histórico do estoque anterior · 2026-12-13

`guidePlan` distingue o V7 pela presença de ao menos um histórico mensal.
`priorStock` delega a `stockHistory` a validação da sequência e o cálculo
em centésimos. A primeira parcela de cada fatura identifica a entrega
física e sua data. As demais parcelas não duplicam volume. O acumulado
até a conferência segue no resumo V6. Meses posteriores são validados e
preservados na entrada, fora dos resultados e de `monthlyStockCsv`.
`showStockHistory` compara cada contagem com o saldo calculado. Divergências
não alimentam o mês seguinte. `reviewLosses` continua atendendo apenas aos
produtos no modo acumulado.

## Estoque anterior e perdas · 2026-12-13

`priorStock` agrupa as linhas validadas de `previousDeliveries` por atividade
em centésimos de unidade com BigInt. Lê o campo opcional de contagens do
V6 e rejeita produto estranho, repetido, unidade divergente ou saídas sem
saldo. `null` indica ausência de contagem. `showStock` e `stockCsv` usam
o mesmo resultado. Nenhum saldo físico entra em `invoiceLedger` ou no
projeto financeiro. `reviewLosses` pede confirmação ao mudar a conferência
sem alterar o acumulado. A virada exige nova contagem.

## Obrigações físicas e caixa · 2026-12-13

`openDeliveries` extrai só compromissos com volume pendente. O fechamento
V5 separa parcelas, compromissos e novas faturas. `previousDeliveries`
confere unidade, origem e chaves históricas e reutiliza `invoiceLedger` e
`reconcileContracts` para entregas efetivas. O caixa soma pagamentos e
previsões válidas em `entregas_anteriores`. Nenhuma atividade é criada
na abertura. A comparação para reimportação desconsidera baixas e entregas
do destino. [Esquema e limites](docs/project.md#entregas-entre-exercícios).

## Conferência física por contrato · 2026-12-13

`invoiceLedger` segue como única origem dos valores faturados, pagos e
previstos por parcela. `reconcileContracts` indexa suas linhas por fatura,
consome cada referência uma vez e soma o volume uma vez por entrega.
A comparação com o vendido usa o entregue total mais o saldo físico dos
contratos. As referências ficam nas linhas para impressão e CSV.
[Plano V4](docs/project.md#entregas-por-contrato) apenas quando há vínculo.
A versão do projeto financeiro permanece V2.

## Transporte de parcelas · 2026-12-13

`closingBalances` recalcula o plano de origem e extrai só saldos positivos
ao fim dos 12 meses. `attachBalances` valida o destino antes da alteração.
A [cópia guiada V3](docs/project.md#parcelas-entre-exercícios) preserva
a chave composta por início original, atividade, fatura e parcela. A
comparação inclui corte, vencimento e saldo inicial, excluindo baixas novas.
`carriedLedger` e faturas correntes usam `instalmentBook` em centavos.
O componente `saldos_anteriores` soma apenas pagamentos e previsões ainda
válidas ao caixa com faturas. O projeto de caixa continua V2. Não há
persistência automática nem autenticação da origem.

## Faturas e caixa comparável · 2026-12-13 UTC

O [contrato do plano guiado](docs/project.md#vendas-por-fatura) continua em V1
para totais mensais. V2 acrescenta o corte e as faturas. `invoiceLedger`
recalcula cada parcela em centavos com BigInt. Um pagamento pertence a
uma única parcela. Para a mesma atividade, os dois modos são exclusivos.
A validação acontece antes de substituir o plano em memória.

`guidePlan` clona o projeto original e troca a coluna de entradas das
atividades com faturas. O prefixo `faturas_` distingue o recorte. Os demais
fluxos passam pelo mesmo motor `analyze`. O cenário preserva a garantia
apenas na prévia guiada. A aba de relatório usa totais do projeto V2 e
continua sem cadastro de faturas. O CSV não alimenta o cálculo. Não há
novo serviço, banco de dados, envio ou armazenamento automático.

## Séries regionais e risco · 2026-12-12

[Histórico de produção](docs/regional.md) usa vetores por categoria, território
e variável. A cópia reduzida do Projeto deve ser idêntica ao recorte do Painel.
A chave pública no fragmento contém atividade, código IBGE e ano. O plano
recalcula, pede confirmação e guarda a referência. Editar o rendimento retira
a atribuição. Não há consulta remota ou dados da fazenda no fragmento.

Os módulos de risco tratam as [faixas fixas](docs/risk.md) antes da simulação.
Em casos mistos o gerador mantém a ordem dos sorteios. Edite os blocos comuns
em `scripts/interface/fixed_budget.js` e `responsive_axes.js`. Execute
`python scripts/sync_interface.py --write` e depois
`node scripts/sync_study_browser.cjs --write`. A comparação de projetos
embute o modelo de carteira. Cada página conserva sua política de scripts.

## Plano guiado · 2026-12-12

O [fluxo guiado](docs/project.md) está em Projeto. O modelo puro
`guidePlan` valida listas e textos do arquivo local `agrofinbr-guide-v1`.
Usa inteiros para quantidades e centavos. A previsão gera os componentes
V2 consumidos por `analyze`. A mesma função calcula a alternativa com
preço e produção reduzidos. Caixa disponível desconta apenas a parcela
ainda bloqueada da garantia. Entregas, cobranças e pagamentos registrados
não são lançados de novo na previsão.

A navegação preserva a cópia em memória. Só a confirmação substitui o
projeto detalhado. A transferência indica os campos que não cabem em V2.
Nenhum dado da fazenda é colocado em URL ou armazenamento de navegador.
A edição invalida os resultados. Arquivos inválidos não substituem a base.
O backup guiado é específico do navegador. V2 continua sendo o formato
de intercâmbio com a biblioteca Python.

## Conciliação de vendas e liquidez · 2026-12-12

A [conciliação](docs/project.md) encapsula o projeto original e instruções
locais por período. Recalcula a base, o físico sem futuros e o cenário
completo, sem modificar V1/V2. Uma origem por atividade/mês e contrapartidas
limitadas pelos custos originais tornam o resultado independente da ordem.
Receitas revistas nunca financiam outra eliminação. A soma dos ajustes
mensais é o resultado líquido do futuro. O saldo terminal desconta os
adiantamentos com sinal. Abertura, dívida e reserva são preservadas.
`reconciliation.py` usa Decimal e o contrato de `hedge.py`. Projeto usa
inteiros em centavos e o modelo de caixa em milionésimos. O [arquivo de
Proteção](docs/hedge.md) é opcional. Não há persistência automática nem rede.

## Atividade datada e reserva · 2026-12-12

`agrofinbr-activity-v1` separa dois fluxos operacionais do projeto completo.
[Formato, limites e modelo](docs/project.md). A transferência local não leva
valores na URL nem instala armazenamento. O calendário exige 12 datas que
coincidem com o período ativo, origem enumerada e BRL. O rascunho é
recalculado e invalidado se o arquivo, o identificador ou o estado da
fazenda mudar. Mesma chave substitui só uma atividade com confirmação.
Os leitores de projeto v1/v2 e CSV mantêm os contratos anteriores.

`activity_impacts` usa diferenças acumuladas em Decimal. O navegador
recalcula a fazenda sem cada atividade e reaproveita `simulate` no teste
de queda. As duas implementações procuram o maior passo viável na grade
inteira de centésimos de ponto percentual. A saída é derivada, sem
armazenar resultados no projeto. Compare o código embarcado de Safra e
Pecuária e sincronize Comparar ao alterar o motor de Projeto.

O Painel valida também a classificação 82 da tabela 1613. As categorias
e os pares de anos são verificados por `scripts/check_regional_history.py`.
Não combinar café total com as espécies nem substituir preços de venda
pelo valor médio anual.

## Interface e caixa de uma safra · 2026-12-12

O menu em `scripts/sync_interface.py` define os destinos das 18 páginas.
A busca lê os links desse menu. O script comum em `scripts/interface/`
preserva os nós dos formulários ao alternar tarefas, revela o destino dos
fragmentos e devolve o foco ao fechar menus com Escape. Estilos e script
são incorporados ao HTML para que cada arquivo funcione isoladamente.

O gerador também extrai de Investimentos o cálculo sazonal e de Projeto o
caixa em milionésimos de real. Em Safra, uma ação explícita copia os dois
totais do orçamento base em centavos. O calendário revisado gera o cenário
sem dívida e, opcionalmente, outro com um crédito. Os componentes do JSON
v2 são separados. Não há transmissão de valores privados na URL, gravação
automática ou dependência de servidor. [Contrato e limites](docs/crop-season.md).

Após revisar os scripts de origem e seus hashes CSP, execute
`python scripts/sync_interface.py --write`. Confira o diff, inclusive o
segundo hash fixado em `scripts/build_market_offline.py` se o script comum
mudou. Verifique com `python scripts/sync_interface.py`,
`python scripts/check_site_structure.py` e a suíte de navegador. A sincronização
de Comparar continua independente.

## Integração da fazenda · 2026-12-11

Safra e Pecuária produzem o mesmo CSV relativo de 12 meses para o escopo
`activity`. Projeto reúne componentes confirmados e cronogramas datados.
A [comparação local](docs/project.md) deriva da base validada e substitui
só as entradas e despesas da atividade escolhida. Os outros lançamentos
permanecem iguais. Recebíveis após o período ficam em lista independente.
Trocar de base invalida a simulação. O JSON opcional encapsula o projeto e
as cinco hipóteses, sem resultados ou persistência automática. A CLI continua
usando o projeto simples. Sincronize o modelo embutido de Comparar com
`node scripts/sync_study_browser.cjs --write` e confira o diff e o CSP.

O Painel valida JSON regional pelas dimensões da tabela e refaz as razões
econômicas. O conjunto de produtos importáveis independe dos quatro exemplos
estáticos. Os dados do SIDRA não substituem preços de venda do produtor.

O pacote Python e as 18 páginas estáticas executam os modelos localmente. O pacote expõe funções em [src/agrofinbr](src/agrofinbr) e comandos em [cli.py](src/agrofinbr/cli.py). O navegador usa JavaScript embutido, com hashes CSP. Os validadores em [scripts](scripts) comparam resultados das implementações. [Estado das branches](PROJECT_STATE.md) · [Como reproduzir os testes](TESTS.md)

## Comparação financiada

Em `investimentos.html`, a seção 4 lê as premissas atuais de 1 e do crédito selecionado em 2 ou 3. O fluxo de A é anterior à dívida. A função `datedRows` fornece os mesmos meses e centavos à exportação datada e à comparação. A primeira linha mensal do cronograma contém dois eventos. A liberação pertence ao instante zero e a prestação ao fim do mês 1. A projeção cobre todo o empréstimo e mantém meses posteriores com dívida zero. A taxa exigida do capital próprio é independente da taxa do projeto e da taxa do crédito.

O CSV de conciliação tem finalidade analítica. Para importar no projeto, usar apenas o CSV datado de 2B ou 3B. O mês relativo de 3B define o início do crédito no orçamento de 12 meses. A comparação começa no mês civil da liberação. São duas referências com origens diferentes. A coluna `saldo_apos_aporte_inicial_brl` começa em zero e acumula os fluxos após o instante inicial. Alterações nas premissas invalidam a comparação e o download. [Método](docs/investment.md#comparação-mensal-no-navegador)

## Fluxos de decisão

| Etapa | Implementação e limite | O que verificar na passagem |
| --- | --- | --- |
| Mercado e séries | `market_history`, `market_intelligence`, `price_profile`, `mercado.html` | Produto, praça, unidade, nível comercial, frequência, fonte e data identificam a observação. Corrigir pela inflação exige uma base de referência explícita. |
| Custos e produção | `cost_reference`, `economics`, `crop`, `livestock`, `machinery`, `leasing` | COE, COT e CT são camadas alternativas. Distinguir depreciação, remuneração de capital e desembolsos. Respeitar a unidade declarada, inclusive massa da saca. |
| Planejamento e atividade | `planning`, `wholefarm`, `integration` | Conferir limites de recursos, rateios por mês e transferências internas antes de consolidar as atividades. |
| Crédito e liquidez | `seasonal_credit`, `debt_schedule`, `cashflow`, `project` | Identificar aportes, principal e juros. Meses fora da janela de 12 meses exigem conferência no cronograma datado. Projetos v1 e v2 têm informação diferente sobre dívidas. |
| Risco e proteção | `risk`, `portfolio`, `hedge`, `decision`, `study` | Distinguir cenários determinísticos, amostras simuladas, exposição física, eventos cobertos e custo da proteção. Verificar os efeitos no caixa. |
| Investimento | `investment`, `investimentos.html`, `reporting` | Confirmar horizonte regular, perspectiva do fluxo, moeda e taxa por período. O VPL mede valor presente. O déficit máximo mede a necessidade acumulada de caixa sem desconto. |
| Relatórios e distribuição | `reporting`, CLI, CSV, JSON, páginas estáticas e pacote | Conferir o arredondamento e a identificação de resultados ausentes. A versão em [pyproject.toml](pyproject.toml) e a publicada no PyPI têm ciclos próprios. |

## Investimento e liquidez

A avaliação começa com um fluxo assinado no instante zero. Uma linha por período alimenta o VPL, as duas recuperações, a tabela e o CSV. A CLI serializa o resultado da biblioteca e o relatório HTML consome esse mesmo objeto. No navegador, editar qualquer premissa invalida o resultado e a exportação anteriores. O CSV preserva as colunas de fluxo e acumulados. [Fórmulas e campos](docs/investment.md)

Em 12 meses, com desembolso inicial, reserva zero e os mesmos fluxos líquidos, o déficit máximo do investimento equivale ao desembolso inicial mais o caixa de abertura requerido pelo módulo de liquidez. Ambos incluem o instante zero e escolhem a primeira ocorrência em caso de empate. Comparar as duas saídas exige excluir dupla contagem de investimento, principal e serviço da dívida. [Teste de integração](tests/test_investment.py) · [Modelo de caixa](docs/cashflow.md)

## Fronteiras de validação

Os conectores e scripts consultam as fontes indicadas em [DATA_SOURCES.md](DATA_SOURCES.md). Os arquivos de custos locais e os planos do usuário ficam fora das séries públicas. Disponibilidade, termos de uso, versão e unidade devem ser verificados antes de atualizar dados. Uma alteração nos cálculos precisa ser verificada na biblioteca, nas saídas da CLI, na página, no relatório e nos formatos que consomem o resultado. O [oráculo de investimentos](scripts/check_core_parity.py) calcula as somas descontadas diretamente por frações para evitar que duas implementações concordem no mesmo erro.
