# AgroFinBR 0.17 — complete coverage, evidence and distribution

## Data decisions (review 2026-12-08)

- [CONAB price portal](https://consultaprecosdemercado.conab.gov.br/):
  physical weekly/monthly prices since 2014, attributed reproduction,
  no commercialization, maximum four weeks per interactive request.
  The existing bulletins are a subset. Request the complete structured
  historical export (all available dates, locations, levels, varieties,
  grades and units) from CONAB through its official information channel.
  Do not automate around the portal limit or call a private endpoint.
- [Painel Commodities CSV catalog](https://painelcommodities.com.br/dados/)
  explicitly permits reuse with attribution to the original source AND
  Painel Commodities. [Methodology](https://painelcommodities.com.br/metodologia/)
  identifies weekly state-level CONAB producer prices. Inspect all available
  files relevant to the existing activities, not a sample, and preserve
  source identity and date definitions. Its history is not necessarily
  the entire CONAB archive. Never label a generic product as a specific
  grade, live animal as processed meat, or blend series with the bulletins.
  Only use noncommercially in accordance with the upstream CONAB conditions.
- [DERAL](https://www.agricultura.pr.gov.br/deral/precos): the previous
  converter now validates all 37 monthly worksheets of the reviewed producer-price workbook (38 series, 12,345 numeric positive observations in 1995–2025).
  Confirm permission for republication of this particular dataset rather
  than treating general transparency portal terms as its license. Local
  viewer remains available. Seek more recent monthly files and distinct
  varieties/grades, never replace one with another.
- [B3 UP2DATA](https://www.b3.com.br/pt_br/market-data-e-indices/servicos-de-dados/up2data/dados-disponiveis/):
  instrument registrations, trades, settlements, positions and options.
  [B3 FAQ](https://www.b3.com.br/pt_br/market-data-e-indices/servicos-de-dados/market-data/distribuidores/perguntas-frequentes/)
  distinguishes D-1/history obtained via Market Data platforms by distributors
  from public-hub access and real-time distribution. Obtain authorized
  delivery and written terms covering the specific public application;
  no hub scraping, tokens in the repository or invented settlement data.
  Preserve contract, native currency, unit, expiry and publication date.
- [IBGE SIDRA 1092](https://sidra.ibge.gov.br/tabela/1092): cattle slaughter
  by category, total of quarter and all inspection types. Female slaughter
  share = (cows + heifers) / total inspected cattle slaughter, not a share
  of all herd inventory. Compare the same quarter one year earlier and
  rolling 4-quarter shares. Revisions and missing categories matter.
- [CONAB crop progress](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/safras/progresso-de-safra):
  plant/harvest and phenology by crop/state. The report of 2026-12-07 is
  listed; do not infer exact percentages from the listing alone.

## Acceptance criteria

Every supported product: disclose available source, region, unit, first
and last dates, count, gaps, update frequency and provenance. No arbitrary
date truncation of an approved file; no unsupported "complete" label.
Compare nominal prices with nominal prices, matching date and region.
For ratios use exact matching periods, compatible commercial levels and
explicit unit conversion only. Don't imply a profitable trade from a ratio.
For cycle indicators use documented observations, not guaranteed forecasts.
Keep the farm budgets local; transfer a selected quote only after explicit
confirmation and unit/product validation, never automatically overwrite costs.
Check phone-width navigation, accessible tables and all prior math.
Run actual-source tests separately from deterministic unit tests; publish
only the data that passed review. External pilot responses must be real,
voluntary and anonymized; don't claim adoption until measured.

The 0.16.0 main branch has passed six workflows. The 0.17 work remains
unreleased until the new checks and source reviews are complete.

## Source acquisition outcome

The five source-review jobs passed: 9,808 rows of 15 candidate CSVs; 803 eggs records held separately. 106 rows excluded from the public secondary subset owing to discrepancies. 9702 retained, with source metadata and direct CSV links. 118 quarterly IBGE records normalized. All observations in approved series are retained; the review cannot assert full national history or validate series without overlapping official observations. B3 access and full Conab export remain outstanding. Public noncommercial viewer only; no licensed feed or claim of current-day trading prices.

## Refresh and external acceptance

A read-only weekly GitHub Actions review is configured, active only once the workflow is present on the default branch. It compares incoming rows with the retained archive, reports new and revised observations, points absent from the rolling source that must be retained, and quarantines. It does not publish, commit, overwrite or imply that an unlicensed feed is available. Review source terms and exact changes before release. Full long-run data exceeds a single import; use activity-specific partitions until a reviewed partitioned archive is implemented.

The 07/12/2026 Conab monitoring report supplies observed national planting/harvest progress for five crop groups. The public page also embeds all 388 verified post-Real IPCA index months through October 2026. DERAL remains local. Full Conab exports and B3 distribution rights remain unresolved.

## Ampliação com os históricos oficiais do CEPEA (08/12/2026)

Os dois XLS oficiais do [CEPEA/ESALQ — café](https://cepea.org.br/br/indicador/cafe.aspx) foram baixados diretamente e conferidos no [GitHub Actions](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48202674180). A licença declarada é [CC BY-NC 4.0](https://cepea.esalq.usp.br/br/licenca-de-uso-de-dados.aspx). Apenas reprodução não comercial com atribuição; não se aplica MIT aos preços. O leitor xlrd encontrou inconsistência na estrutura OLE; a recuperação em modo somente leitura foi validada por cabeçalho, sequência de datas, tipo e precisão dos valores, contagem integral, ausência de duplicatas e comparação de valores de 04/09/2026 com a página original. Os valores não foram estimados. Arábica: 7537 datas (1996-09-02 a 2026-12-08). Robusta: 6203 datas (2001-11-08 a 2026-12-08), 106 registros zerados excluídos. Cada data fornece BRL e USD por saca de 60 kg, sem conversão. Total: 27.480 valores em quatro séries. Com as bases anteriores, 226 séries e 37.732 observações. O navegador agora permite 60 mil pontos agregados, mantendo 30 mil por arquivo. Todos os pontos do recorte são desenhados em caminhos SVG compactos, sem amostragem. O padrão para café escolhe o histórico CEPEA em BRL, mas a série MG Conab permanece selecionável. Sazonalidade continua exigindo 12 meses observados. FAOSTAT foi inspecionada, mas não integrada nesta rodada: unidades e comparabilidade devem ser revisadas (especialmente café); não usar flags de estimação/imputação. Pink Sheet é internacional, não preço do produtor brasileiro e não foi misturada à base. Ainda faltam as demais séries completas de CEPEA, a exportação integral Conab, permissões DERAL/B3 e verificação de outras fontes. Não há preços fictícios.

## Revisão de cobertura e validação de 09/12/2026

### Cobertura das 29 opções sem histórico público

Atualização de 2026-12-15. Além do levantamento histórico abaixo,
os [XLS do DERAL](deral-pr.md) permitem consulta direta local em
26 das 29 opções, incluindo farelo de soja e as duas laranjas por
destino. Sem autorização específica para incluir os preços na base.

| Categoria | Evidência e decisão |
|---|---|
| Boi magro | DERAL PR: 372 preços, R$/cabeça. |
| Amendoim em casca | DERAL PR: 357 preços, R$/25 kg. |
| Café beneficiado | DERAL PR: 236 preços, R$/saca de 60 kg; tipo não especificado. |
| Café em coco | DERAL PR: 372 preços, R$/kg/renda, sem conversão. |
| Aveia | DERAL PR: 361 preços, R$/saca de 60 kg. |
| Centeio | DERAL PR: 154 preços, R$/saca de 60 kg. |
| Batata lisa | DERAL PR: 282 preços R$/50 kg e 23 R$/25 kg, séries separadas. |
| Beterraba | DERAL PR: 372 preços, R$/23 kg. |
| Cebola | DERAL PR: 288 preços, R$/20 kg. |
| Cenoura | DERAL PR: 372 preços, R$/23 kg. |
| Chuchu | DERAL PR: 372 preços, R$/22 kg. |
| Couve-flor | DERAL PR: 372 preços, R$/dúzia. |
| Repolho | DERAL PR: 372 preços, R$/28 kg. |
| Tomate | DERAL PR: 372 preços, R$/23 kg. |
| Abacate | DERAL PR: 372 preços, R$/20 kg. |
| Banana nanica/caturra | DERAL PR: 371 preços, R$/22 kg. |
| Erva-mate verde | DERAL PR: 240 preços, R$/arroba. |
| Fumo estufa | DERAL PR: 229 preços, R$/arroba. |
| Fumo galpão | DERAL PR: 194 preços, R$/arroba. |
| Casulo de primeira | DERAL PR: 372 preços, R$/kg. |
| Ovo grande | DERAL PR: 372 preços, R$/30 dúzias. |
| Ovo médio | DERAL PR: 372 preços, R$/30 dúzias. |
| Vaca em pé | DERAL PR: 144 preços, R$/arroba. |
| Diesel | Doze planilhas agregadas oficiais da ANP baixadas e inspecionadas; conversão e integração pendentes. |
| Açúcar refinado | Buscar exportação específica no portal Conab ou CEPEA; não substituir por cristal. |
| Laranja indústria | Buscar histórico específico Conab/CEPEA; não substituir por laranja genérica. |
| Laranja in natura | Buscar histórico específico Conab/CEPEA/Prohort; distinguir atacado de produtor. |
| Farelo de soja | Buscar preços de venda da indústria na Conab e arquivo estruturado; não usar preço do grão ou volume de produção. |
| Outro produto | Categoria reservada a arquivos locais, sem série pública própria por definição. |

Os 23 históricos DERAL da tabela foram conferidos na execução
[48207465160](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48207465160).
O arquivo completo contém 38 séries e 12.345 observações, incluindo outras
categorias já cobertas. Mantido para uso local até confirmar condições de
redistribuição. [Metodologia e arquivos DERAL](https://www.agricultura.pr.gov.br/deral/precos).

O [Prohort/Conab](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/hortigranjeiros-prohort)
oferece preços das Ceasas, não preços recebidos pelo produtor. A
[página de arquivos](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/hortigranjeiros-prohort/arquivo-de-dados/arquivos-de-dados)
estendeu o CSV diário até 2026-12-14. [Consulta local e revisão de
2026-12-15](market.md#atacado-nas-ceasas) para os 48 produtos, com nove
correspondências na tabela acima. A variedade pera não resolve o destino
da laranja. Continuam pendentes o histórico anterior a 2026-10-08 e o
direito de redistribuir as séries transformadas.
O [portal Conab](https://consultaprecosdemercado.conab.gov.br/) autoriza
reprodução atribuída, veda comercialização e limita consultas interativas
a quatro semanas. Não contornar esse limite.

### Diesel ANP

[Origem oficial, atualização 04/12/2026](https://www.gov.br/anp/pt-br/assuntos/precos-e-defesa-da-concorrencia/precos/precos-revenda-e-de-distribuicao-combustiveis/serie-historica-do-levantamento-de-precos).
Na execução [48282911379](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48282911379),
12/12 arquivos XLSX (Brasil, regiões, estados, semanal e mensal, períodos
anteriores e posteriores a 2013) foram baixados e inspecionados com SHA-256.
O script de auditoria limita tamanho/expansão e origem HTTPS. As planilhas
nacionais mais antigas começam em julho de 2001 (mensal) e maio de 2004
(semanal); as séries posteriores distinguem OLEO DIESEL de OLEO DIESEL S10.
Não confundir o diesel histórico genérico com uma especificação atual,
nem misturar frequência, praça, revenda e distribuição. Usar os preços médios
publicados, não recalcular médias de postos. Verificar período inicial/final,
metodologia de ponderação, campos ausentes, duplicatas, precisão e unidade R$/L.
Municípios ainda não foram auditados. A reutilização de dados públicos federais
é prevista no [Decreto 8.777/2016](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2016/decreto/d8777.htm);
o rodapé do portal ANP menciona CC BY-ND 3.0. Documentar o fundamento de
reutilização dos dados específicos, distinto de textos e material editorial,
antes de republicar uma versão transformada.

### Testes e desempenho

A execução [48282699201](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48282699201)
confirmou 6.672 campos em 417 séries Python/JavaScript e 90/90 combinações
página/largura (18 páginas em 320, 360, 390, 768 e 1280 px).
Falhou depois na interpretação do fragmento de seção relacoes, corrigida
no commit f0feff1. A nova auditoria Chromium percorre cada série e verifica
quantidade de pontos SVG, cotação, unidade, data, seletor e sazonalidade.
Otimizações do gráfico preservam todos os pontos: resumo em uma passagem,
sazonalidade por acumuladores, paginação sem copiar o histórico inteiro,
formatação de coordenadas uma vez. Os testes comparam 2.085 combinações
de série/recorte à implementação anterior. A validação do último commit
e a medição de desempenho ainda são necessárias; não publicar ou alegar
ganho de velocidade somente com base na revisão do algoritmo.


### ANP — revisão da validação combinada (09/12/2026)

A consulta ao portal oficial distingue planilhas agregadas de microdados abertos. A página agregada indica semanal atualizado 27/11/2026 e mensal 10/11/2026; documenta a alteração de metodologia de ponderação em 2004 e a média simples municipal. Preservar os valores agregados originais, sem recomputar média de postos. As condições de reutilização do recorte exato ainda precisam de revisão, sem presumir licença dos CSV por posto para o XLSX agregado.

O conversor local agora valida serialização e reimportação Python dentro dos limites do formato, registra data de corte e SHA-256 de cada partição além da origem. O [validador JS](../scripts/check_anp_market_partitions.cjs) utiliza o parser real do Mercado, confere as 12 origens, 33 geografias, ausência de série duplicada, inventário de arquivos e contagens, compara cada data/valor observado, unidade e frequência. A execução combinada usa pasta temporária; não cria dados públicos. A validação individual anterior de 77.467 observações não é resultado do novo teste combinado. Não ampliar cobertura pública até revisão específica de fonte e aprovação.


### Resultado combinado ANP e regressão offline

A [execução 48314537768](https://github.com/ViniciusNCorazza/agrofinbr/actions/runs/48314537768) do dcd4c8e concluiu os 12 jobs individuais e o combinado: ANP_VALIDATED_TOTAL 66 132 77467; ANP_PARTITION_BROWSER_VALIDATION confirmou 66 partições, 132 séries, 77.467 observações e 33 geografias. São referências locais, não observações publicadas adicionais. Não inclui municípios. Condições de reutilização continuam distintas da validação técnica.

O workflow 48314537732 confirmou fontes DERAL/IPCA até o gerador HTML, que rejeitou o novo auxiliar de navegação por exigir um único script. Correção preserva o script auxiliar revisado e seu hash, verifica a política original, recalcula somente o hash do modelo com dados, mantém connect-src none. Testes sintéticos do HTML em navegador e unitários novos exigem aprovação do próximo HEAD; nenhum dado da base foi alterado.

### Revisão de licenciamento R05/R06 (10/12/2026)

- **ANP Diesel:** a licença padrão `CC BY-ND 3.0` do portal Gov.br veda redistribuir obras derivadas sem autorização específica; as 12 planilhas agregadas e eventuais recortes municipais permanecem restritos ao uso local (`scripts/normalize_anp_diesel.py`), sem publicação em `docs/market-data/`.
- **CEPEA/ESALQ (`CC BY-NC 4.0`):** indicadores de **Laranja Indústria** e **Açúcar Cristal** (sem misturar com açúcar refinado) permanecem candidatos imediatos para aquisição oficial auditada em fluxo futuro, respeitando a atribuição obrigatória e o uso não comercial.
