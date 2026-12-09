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
