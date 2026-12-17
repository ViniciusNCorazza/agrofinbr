# Preços mensais do Paraná · fontes primárias e conferência

## Leitura local de 2026-12-15

[Como usar](market.md#planilhas-do-paraná). Recorte dirigido às opções do
catálogo sem preço incorporado. Os três arquivos indicados abaixo cobrem
26 dessas opções. Ficam fora diesel, açúcar refinado e a opção genérica
para dados próprios. As outras mercadorias das planilhas não foram
incorporadas por semelhança. As séries de produtor de `sh95recebido.xls`
permanecem em seu conversor próprio, sem união automática.

| Arquivo | Nível | Séries | Observações válidas | Lacunas marcadas |
| --- | --- | ---: | ---: | ---: |
| pmrp.xls | produtor | 25 | 305 | 20 |
| pmva.xls | atacado | 6 | 78 | 0 |
| sh95atacado.xls | atacado | 3 | 1.116 | 0 |
| Conjunto após conciliação | separados por nível | 31 | 1.493 | 20 |

Em `pmrp.xls`, as lacunas são de amendoim (1), centeio (7), batata lisa
(2), cebola (6) e fumo estufa (4). O histórico soma as abas de ovos
`OVO GRANDE - TIPO 2` e `OVO MÉDIO - TIPO 3` à de farelo. C9:N39 trazem
372 valores em cada aba. Mesma classificação e unidade das linhas 40,
41 e 17 de `pmva.xls`, respectivamente. As seis sobreposições em
2025-11 e 2025-12 são idênticas. Três séries de 383 meses cada.

O leitor BIFF8 é restrito aos arquivos verificados integralmente. Os
intervalos em bytes e linhas do Excel ficam em `DERAL_XLS` no Mercado.
A aba de ovo grande atravessa dois trechos do fluxo Workbook. O leitor
reúne os trechos antes de ler NUMBER, RK e MULRK. Somente o índice 10
de LABELSST da edição recebida corresponde ao traço de ausência nas
células de interesse. Registro faltante é erro. Não executar fórmulas,
objetos, vínculos ou macros. Nova edição requer nova conferência dos
setores, registros, textos, meses, variedades, níveis e períodos comuns.

Com xlrd 2.x e Node com suporte a File, use o [verificador independente](../scripts/check_deral_xls.py)
sobre cópias locais autorizadas. O script reconstrói as datas pelos
cabeçalhos, compara todos os pontos e relê os CSVs nominais.

```bash
PYTHONPATH=src python scripts/check_deral_xls.py sh95atacado.xls pmva.xls pmrp.xls
```

## 2026-12-15 · Farelo de soja no atacado do Paraná

[SEAB/DERAL](https://www.agricultura.pr.gov.br/deral/precos). Nos arquivos
de atacado há preço nominal mensal em R$/t de farelo com 48% de proteína.
O preço semanal é coletado junto aos Núcleos Regionais, ponderado pela
concentração da comercialização regional. A média mensal é aritmética simples.
É uma referência de atacado estadual. O frete à propriedade, o custo da ração
e o preço do grão seguem separados.

- [Histórico](https://www.agricultura.pr.gov.br/system/files/publico/Precos/sh95atacado.xls)
  SHA-256 `4d09a4d0831e655d15283483202c237ac6a77471a853fc01160a8737fa57bccd`.
  Aba `FARELO SOJA 48% PROT`, título B4, produto D6, unidade N6,
  moeda B40, meses C8:N8 e anos B9:B39. Jan/1995 a dez/2025.
- [Mensal](https://www.agricultura.pr.gov.br/system/files/publico/Precos/pmva.xls)
  SHA-256 `deb6b1ba3d1ab2259634b2b3af4ff7cd101205762dad22b62c5f58928f6b2dd2`.
  Aba `Rav`, B17:C17, meses D2:P2 decrescentes e valores D17:P17,
  nov/2026 a nov/2025. Nota metodológica na linha 56.
  Excluir médias anuais e variações.
- [Ipeadata](https://www.ipeadata.gov.br/api/odata4/ValoresSerie(SERCODIGO='DERAL12_ATFSO12'))
  código `DERAL12_ATFSO12`, SHA-256 `622c26b9f95172de48db448936966f948e0b2d6b51d109a127d26a7e00eb12b1`.
  443 meses de jan/1990 a nov/2026, ficha de 11/12/2026, SEAB-PR.
  A ficha identifica o farelo e a unidade nominal, sem teor proteico
  explícito. Conferir a moeda antes do Plano Real e não estender o
  rótulo de 48% a esses períodos por semelhança.

Releitura com xlrd e Decimal. Os 372 meses históricos e 13 meses
do arquivo mensal são positivos, com até quatro casas armazenadas.
Os dois meses em comum conferem exatamente. Há 383 meses únicos
de 1995-01 a 2026-11. Exibir duas casas não justifica apagar a precisão
original. Ainda sem licença específica confirmada de redistribuição
da série normalizada. Usar apenas sob autorização de processamento local.

[Ficha Ipeadata](https://www.ipeadata.gov.br/api/odata4/Metadados('DERAL12_ATFSO12'))
SHA-256 `fe457d79d9259da6a1c72e9a83d6f5f57f4f3598d1d01cd765913b9bad9ba2d9`.
O intermediário reproduz os 13 meses de Rav. Frente ao histórico, 161
meses coincidem na precisão armazenada, 210 outros coincidem a centavos
e maio de 2024 diverge em R$ 39,5681/t. Manter as fontes separadas, sem
preencher um arquivo com dados de outro nem presumir revisão. A ficha
não explica essa divergência. Confirmar a memória de maio de 2024 com o
DERAL antes de usar o intermediário para substituir o histórico.

### Laranjas recebidas pelo produtor e diferenças de nível

[Mensal recebido do DERAL/PR](https://www.agricultura.pr.gov.br/system/files/publico/Precos/pmrp.xls)
SHA-256 `c88775c4217af9e7317040193a4468dff35517d59e1c3b32222fc236a3f7b1a5`.
Aba `Rav`, moeda R$ em T1. B43:C43 identifica Laranja Industria por
40,8 kg, sem especificar a embalagem. B44:C44 identifica Laranja Pera
de Mesa por 20 kg. D2:P2 são meses de nov/26 a nov/25 em ordem decrescente,
D43:P44 contêm 26 observações positivas com até quatro casas. Excluir Q:U
(médias anuais) e W:Y (comparativos). São médias nominais mensais recebidas
no Paraná. A nota na linha 71 descreve preço semanal ponderado pela participação
do núcleo na produção estadual e média aritmética simples para o mês.
O nível e as unidades diferem do Prohort, sem relação de substituição. As
duas séries permitem comparação histórica local por destino. Não inferir
uma caixa se apenas a massa for declarada. Os meses recentes vêm de outro arquivo, separado do histórico de 1995–2025. A página do catálogo não
apresenta permissão específica para distribuição das normalizações.

Conferência de descrição nos arquivos semanais, sem concatenar com os
mensais. Ambos indicam semana 50, 2026-12-07 a 2026-12-11. A média da
semana anterior não é uma nova observação com datas exatas confirmadas.

- [Recebido](https://www.agricultura.pr.gov.br/system/files/publico/Precos/prp.xls)
  SHA-256 `54d2ce1264ccc75e130bbb4b489f25fc5b9e98c4d2a709f30a8770d3f37df36e`.
  Rav linhas 37 e 38 confirmam os dois destinos e as unidades. Somente
  um núcleo com observação da indústria e quatro de mesa nessa semana.
- [Atacado](https://www.agricultura.pr.gov.br/system/files/publico/Precos/pva.xls)
  SHA-256 `cac6498ef603a5389834753c7928226b07d2d0978226fef164552a45b68c34cd`.
  Rav linha 17 confirma o teor de 48% e a tonelada no farelo, com oito
  núcleos com preços. Os campos vazios não representam preço zero.

[CitrusBR](https://citrusbr.com/estatisticas/) identifica produção, volumes,
estoques e exportações de suco e [Fundecitrus/PES](https://www.fundecitrus.com.br/pes/)
informa colheita e inventário. Os catálogos consultados não confirmaram
cotações pagas pela fruta para indústria. Não converter preço de exportação
de suco em valor recebido por produtores de fruta.

O [catálogo de preços](https://www.agricultura.pr.gov.br/deral/precos),
SHA-256 HTML consultado `ea4d304a1f4001c16874f87328e20ea9ab10fcd7e0021e18afee9fbcacaab85f`,
informa que os preços recebidos referem-se à venda à vista livre de
impostos. Os preços de atacado são pagos por varejistas ou industriais
a atacadistas, cerealistas, cooperativas e distribuidoras, com ICMS Paraná.
A descrição geral fala em últimos 12 meses, mas D2:P2 identifica 13 meses
nas duas planilhas analisadas. Preservar todos os rótulos publicados.
