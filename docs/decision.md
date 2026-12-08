# Ferramentas de decisão: proteção, alimentação e comparação regional

Modelos ilustrativos e independentes. Valores iniciais fictícios. Não são
cotações, prescrições nutricionais, recomendações de investimento, ofertas
de crédito ou cálculo de indenização contratual.

## Seguro agrícola (produtividade)

O [MAPA](https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/seguro-rural/seguro-rural)
e a [SUSEP](https://www.gov.br/susep/pt-br/copy_of_planos-e-produtos/seguros/seguro-rural)
explicam que a proteção depende da cobertura contratada. Neste modelo
hipotético, produtividade garantida = esperada × nível de cobertura.
Perda bruta = max(0, garantida − realizada) × área × valor unitário segurado.
Se o evento é coberto, indenização = min(limite, max(0, perda bruta −
franquia fixa)); caso contrário, zero. A ordem é uma hipótese explícita,
não uma regra geral de apólices. Informe prêmio líquido total pago pelo
produtor, sem estimar subvenção. Resultado sem seguro = produção vendida
× preço físico − custos; com seguro = resultado + indenização − prêmio.
Não estima data de indenização, elegibilidade, ZARC, franquias percentuais,
vistoria, perda de qualidade ou riscos excluídos. Não use a simulação para
determinar direitos contratuais.

## Proteção de preço

Futuro vendido: quantidade protegida × (preço inicial − preço final do
futuro) − despesas. Put comprada no mesmo subjacente: quantidade protegida
× (max(0, strike − preço final do futuro) − prêmio unitário) − despesas.
São alternativas separadas, ambas somadas ao resultado físico, não
operadas simultaneamente. Base final = preço físico − futuro final.
A quantidade protegida pode superar a efetivamente vendida: o relatório
alerta, sem apagar a exposição. Não há tamanhos de lote, ordens, câmbio,
tributos, garantias, margem, ajustes diários ou custos de liquidez.
A [B3](https://www.b3.com.br/pt_br/produtos-e-servicos/negociacao/renda-variavel/mercado-de-acoes/dinamica-de-negociacao.htm)
explica os ajustes diários dos futuros; este modelo terminal não simula
essa necessidade de caixa. Não constitui recomendação de hedge.

## Alimentação

A [Embrapa](https://cloud.cnpgc.embrapa.br/sac/2016/05/24/quantos-quilos-de-materia-seca-kg-de-ms-um-animal-adulto-consome-por-dia/)
explica a diferença entre alimento natural e matéria seca. Informe uma
dieta já definida e analisada por responsável técnico. Por ingrediente:
kg consumidos na matéria natural/cabeça/dia, percentual de MS,
percentual de proteína bruta na MS, R$/kg comprado na matéria natural e
fração percentual perdida do alimento comprado. Comprado = consumido /
(1 − perda); MS = consumido × fração MS; PB = MS × fração PB;
custo = comprado × preço. Multiplique pelo total de animal-dias.
Opcionalmente informe litros vendidos ou kg de ganho do período para
o custo alimentar por unidade, usando um único denominador. Não estima
exigências, energia, fibra efetiva, minerais, segurança alimentar ou
desempenho e não formula dietas. Não conclua adequação pela PB e MS.
Não inclui custos não alimentares.

## Benchmark

A [University of Minnesota](https://extension.umn.edu/agriculture/farm-operations-and-systems/agricultural-business-management/farm-finance/benchmark-your-farm-to-improve-your-profitability-and-financial-position)
destaca comparabilidade dos dados. Compare cultura, período, unidade e
conceito iguais. Diferença = propriedade − referência; percentual =
diferença / referência × 100, indefinido com referência zero ou ausente.
Indicadores regionais IBGE de valor da produção por tonelada/litro/hectare
não são cotações, lucro ou custos. Para custos, use uma referência externa
comparável obtida legitimamente, com a mesma camada de custo. Não há
classificação automática de desempenho.

## Validação

Testes de referência verificam limites, eventos não cobertos, sobreproteção,
perdas de alimento, denominadores zero e unidades. Não representam
validação profissional, pesquisa de mercado ou auditoria independente.

[Interface de decisões](https://viniciusncorazza.github.io/agrofinbr/decisoes.html): aceita vírgula ou ponto decimal, insumos múltiplos e campos independentes. A CI compara os resultados com Python e testa as interações do navegador. Os resultados não são automaticamente lançados no caixa; confirme os fluxos e datas para evitar dupla contagem.

O [painel regional](https://viniciusncorazza.github.io/agrofinbr/painel.html) também permite comparar valor anual da produção por tonelada, hectare ou litro usando a referência IBGE selecionada. A entrada da propriedade é valor nominal anual dividido pela produção ou área compatível. O painel mantém ano, território e unidade explícitos, não usa cotações e invalida resultados ao alterar entradas ou fonte. A amostra inicial é de 2024; outras referências requerem JSON obtido explicitamente. A autenticidade de um JSON importado não é certificada.
