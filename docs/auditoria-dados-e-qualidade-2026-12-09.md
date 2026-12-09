# Auditoria completa de dados, fontes, cálculos e interface (09/12/2026)

Revisão integral executada na branch `feature/site-and-market-quality-018` sobre a abrangência, proveniência, consistência, integridade de arquivos, cálculos e apresentação visual do AgroFinBR.

## 1. Inventário e integridade das bases publicadas (`docs/mercado.html` + `docs/market-data/`)

| Camada | Escopo verificado | Período | Contagem auditada | Observações e licença |
| --- | --- | --- | ---: | --- |
| CEPEA arquivos normalizados (`docs/market-data/*.json`) | 31 arquivos em 17 subprodutos/grupos | 1996-06-28 a 2026-12-08 | 191 séries · 271.480 obs. | CC BY-NC 4.0 (CEPEA/ESALQ/USP). 0 duplicatas, 0 preços não positivos, 0 erros de data; `data_sha256` validado em bytes LF via `.gitattributes`. |
| CEPEA embutido (`CEPEA_HISTORY`) | Café arábica e robusta (BRL e USD) | 1996-09-02 a 2026-12-08 | 4 séries · 27.480 obs. | CC BY-NC 4.0. Recuperação somente leitura de OLE verificada na CI. |
| Conab boletins oficiais (`SNAPSHOT`) | 30 boletins semanais validados | fev–out/2026 | 19 séries · 550 obs. | Uso não comercial com atribuição à Conab. |
| Conab estadual via Painel Commodities (`SUPPLEMENTAL`) | 15 CSV estaduais revisados | 2024–2026 | 203 séries · 9.702 obs. | Atribuição dupla (Conab + Painel Commodities); 106 linhas divergentes mantidas fora. |
| **Total de preços publicados no navegador** | **34 de 63 categorias do catálogo** | **1996 a 2026-12-08** | **417 séries · 309.212 obs.** | **0 chaves duplicadas.** |
| IBGE IPCA (`PUBLIC_IPCA`, SIDRA 1737 v. 2266) | Índice oficial pós-Real | 1994-07 a 2026-10 | 388 meses | Usado para deflacionamento sem inventar índice para meses futuros/ausentes. |
| IBGE Abate bovino (`SLAUGHTER`, SIDRA 1092) | Total inspecionado Brasil, vacas e novilhas | 1997-Q1 a 2026-Q2 | 118 trimestres | Participação móvel de fêmeas com ressalva explícita de escopo. |
| Conab Progresso de Safra (`CROP_PROGRESS`) | Soja, milho 1ª, arroz, feijão 1ª, trigo | 07/12/2026 | 5 culturas | Percentual nacional observado; não inferido para UFs. |

### Séries curtas e históricas interrompidas identificadas na auditoria
- **29 séries** possuem menos de 12 observações (por exemplo: `feijao_generico PB` com 1 ponto, `mandioca_fecula SOP a vista/a prazo` com 1 ponto em 2004-10-01, `leite PE` com 7 meses em 2019). Nenhuma recebeu interpolação ou preenchimento sintético; a nota do gráfico em `docs/mercado.html` foi ajustada para alertar explicitamente quando há apenas 1 observação (`"Apenas 1 observação disponível neste recorte; um ponto isolado não forma tendência histórica."`).
- **26 séries** têm última observação anterior a 2026 (séries CEPEA encerradas na fonte em 2004–2021, como `leite MS/CE/PE` e `mandioca_fecula AIC/LSC/SOP`). São mantidas com rótulo explícito de histórico desatualizado/encerrado.
- **1 série em quarentena documentada** em `docs/market-data/index.json`: `leitec` (`Conflicting duplicate 2023-10-31 MG`), mantida excluída até verificação na fonte.

## 2. Cobertura das 29 categorias sem histórico público no site

Nenhuma dessas 29 categorias foi preenchida com estimativas ou séries substitutas incompatíveis:

| Grupo | Categorias no catálogo | Evidência oficial e caminho verificado | Situação de distribuição |
| --- | --- | --- | --- |
| DERAL/SEAB-PR (23 categorias) | `boi_magro`, `amendoim`, `cafe_beneficiado`, `cafe_coco`, `aveia`, `centeio`, `batata_lisa`, `beterraba`, `cebola`, `cenoura`, `chuchu`, `couve_flor`, `repolho`, `tomate`, `abacate`, `banana_nanica`, `erva_mate`, `fumo_estufa`, `fumo_galpao`, `casulo_primeira`, `ovo_grande`, `ovo_medio`, `vaca_em_pe` | Conversor local validado para todas as 37 abas mensais (38 séries, 12.345 observações 1995–2025, mantendo separação de unidade da batata). | Uso local (`scripts/build_market_offline.py`); aguarda confirmação expressa de redistribuição ([minuta](market-source-requests.md)). |
| ANP Combustíveis (1 categoria) | `diesel` | 12 planilhas oficiais agregadas (77.467 obs., 132 séries, 66 partições, 33 geografias; Brasil/regiões/UFs). Dados abertos federais regidos pelo Decreto 8.777/2016; rodapé do portal menciona CC BY-ND 3.0. | Conversor e validador locais prontos; aguarda revisão jurídica final do fundamento de reutilização e auditoria municipal antes da publicação pública. |
| Específicos / atacado / derivados (4 categorias) | `acucar_refinado`, `laranja_industria`, `laranja_in_natura`, `farelo_soja` | CEPEA publica indicadores de citros/laranja, açúcar e derivados de soja sob CC BY-NC 4.0; Prohort/Conab publica preços de atacado (Ceasas, distintos de preço ao produtor) em `arquivos-de-dados`. | Pendente de aquisição dirigida, validação de nível comercial e verificação de compatibilidade de unidades. |
| Reservada (1 categoria) | `outro` | Categoria local para importações CSV/JSON do usuário. | Sem série pública própria por definição. |

## 3. Fontes oficiais, custos Conab e APIs sob demanda

- **Custos de produção Conab:** 12 planilhas agrícolas validadas na CI com hashes preservados (**1.086 abas aceitas**, **622 em revisão**, **12 índices**, 0 `R$/t` misturado em `60 kg`). Pecuária (avicultura, leite, caprinos/ovinos, suínos — 18 arquivos / 503 abas, além de cooperações técnicas Conab/MAPA/Embrapa CIAS) e sociobiodiversidade (37 arquivos / 1.851 abas) exigem normalizadores dedicados por unidade nativa.
- **APIs públicas sob demanda (`src/agrofinbr/bcb.py`, `sidra.py`, `regional.py`, `credit.py`):** restritas a HTTPS oficial, sem redirecionamentos, limites de payload/tempo, validação estrita de tipos e preservação de marcadores de ausência como `None`.
- **B3 UP2DATA (`hedge.html` / `mercado.html`):** sem feed público automatizado; importação local exige simultaneamente `source="b3"` e `kind="future_settlement"` além de datas válidas até o mês de vencimento do ticker.

## 4. Cálculos, apresentação visual e padronização nas 18 páginas

- **Correção de integridade multiplataforma:** criado `.gitattributes` impondo finais de linha `LF` em `docs/market-data/*.json`, eliminando divergências falsas de `data_sha256` em checkouts Windows.
- **Padronização monetária (`-R$` antes do símbolo):** corrigidos `docs/comparar.html` e `docs/continuidade.html` para formatar valores negativos de ponto flutuante como `-R$ ...` / `−R$ ...` (em consonância com `Intl.NumberFormat("pt-BR", {style: "currency", currency: "BRL"})` e BigInt em todo o site).
- **Eliminação de cards vazios (`"—"`):** `docs/safra.html`, `docs/pecuaria.html` e `docs/decisoes.html` passaram a omitir cards de indicadores indefinidos quando o denominador é zero ou não há referência informada, alinhando-se a `index.html`, `custos.html`, `painel.html` e `mercado.html`.
- **Gráficos e escalas:** todas as 4 calculadoras de barras CSS (`index.html`, `investimentos.html`, `liquidez.html`, `maquinas.html`), o relatório HTML estático (`scenario_html` em `src/agrofinbr/scenarios.py`) e os gráficos SVG (`mercado.html`, `custos.html`, `hedge.html`, `risco.html`) possuem legendas visuais com amostras reais e escala numérica explícita.
- **Proteção automatizada contínua:** adicionado `tests/test_data_and_site_integrity.py` validando os 31 hashes `data_sha256`, 417 séries / 309.212 observações, 0 duplicidades, IPCA, abate, progresso de safra, estrutura/CSP/links das 18 páginas e sincronização do modelo em `comparar.html`.
