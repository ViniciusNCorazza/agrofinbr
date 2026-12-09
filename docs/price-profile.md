# Perfil histórico de preços — proposta 0.18

O novo painel usa exclusivamente as observações da série e do recorte
selecionados: produto, praça, moeda/unidade, nível comercial, frequência
e fonte permanecem independentes. Não há preenchimento de lacunas,
interpolação de datas ou recomendação de operação. Os números hipotéticos
deste documento servem apenas para testar as fórmulas.

## Indicadores

| Indicador | Definição | Mínimo |
|---|---|---|
| Posição percentual | 100 × (quantidade menor que o último valor + metade dos empates) / n, incluindo o próprio último valor | 2 observações |
| P10, P50 (mediana), P90 | Ordenar preços; posição (n-1) × p, com interpolação linear entre valores adjacentes | 2 observações |
| Média das últimas 12 observações | Média aritmética dos 12 últimos preços, não 12 dias ou meses | 12 observações |
| Recuo atual | 100 × (maior preço observado até a última data − último preço) / maior preço | 2 observações |
| Maior recuo | Máximo recuo calculado em cada ponto contra seu pico observado anterior | 2 observações |
| Dispersão das variações | Desvio padrão amostral dos retornos simples percentuais entre observações próximas | 2 retornos válidos |

A posição percentual descreve frequência empírica, não probabilidade
de alta ou baixa. Preços constantes produzem posição 50%, recuos zero
e dispersão zero se houver retornos suficientes. Zero é valor legítimo;
estatística indefinida não gera card. Quantis são estatísticas derivadas
e não novas cotações históricas. O recuo é magnitude não negativa, não
rentabilidade de uma operação. Ele pode subestimar picos ou vales entre
observações; não supõe continuidade de preços.

Para cada par consecutivo, o retorno simples é 100 × (preço seguinte /
preço anterior − 1). Incluem-se intervalos de até 4 dias (diário),
9 (semanal), 35 (mensal) ou 370 (anual), os mesmos limites usados
para traçar o gráfico sem cruzar grandes lacunas. Na frequência irregular
não há dispersão. Não são retornos de duração uniforme; o desvio padrão
não é anualizado e não deve ser comparado diretamente entre frequências
ou amostras diferentes. O painel informa o número de retornos incluídos.

## API Python

```python
from agrofinbr import historical_price_profiles
# Arquivo normalizado validado pelo esquema agrofinbr-market-v1.
# Exemplo sintético, não preço de mercado:
data = ["agrofinbr-market-v1", [
    ["milho", "MG", "BRL/sc60kg", "producer", "daily", "local",
     [["2026-01-01", "100"], ["2026-01-02", "120"], ["2026-01-03", "80"]]]
]]
profile = historical_price_profiles(data, as_of="2026-12-08", days=0)[0]
assert profile.median == 100
```

O argumento days=0 inclui todo o histórico. Um recorte positivo é
ancorado na data da última observação da série, não na data do dispositivo.
A função valida o esquema, unidades, duplicatas, datas e preços antes
de calcular com Decimal e precisão local de 40 dígitos. Valores
indefinidos são None.

No navegador, os indicadores seguem o recorte mostrado e a seleção
nominal/real. O preço corrigido pelo IPCA usa os índices disponíveis;
datas sem índice são omitidas. A API Python recebe os valores do
arquivo fornecido e não corrige automaticamente pelo IPCA.
O valor de referência transferível para outras calculadoras continua
nominal. Resultados do navegador usam Number com tolerância explícita
nos testes de paridade, não se declaram exatos em centavos.

## Critérios de aceitação

- Testes unitários de ordenação, empates, constantes, lacunas,
  recorte, poucos dados, recuperação após queda e entradas inválidas.
- Teste Python/JavaScript de todos os 417 históricos e cinco recortes:
  0, 30, 90, 365 e 1825 dias; comparação de campos e valores.
- Chromium: cada série precisa manter a contagem integral de preços,
  unidade, data, cotação nominal, gráficos e perfil, sem cards vazios.
- Preservar política de segurança e processamento local.
- Medição de desempenho, revisão manual e testes responsivos antes
  de integrar à branch principal. Sem release ou publicação automática.
