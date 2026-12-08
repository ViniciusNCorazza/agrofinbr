# Demonstração: orçamento e estresse de uma atividade rural

Exemplo inteiramente fictício, em reais, para avaliar o funcionamento do AgroFinBR sem instalar Python. Não representa uma fazenda específica, nem preços atuais de mercado.

## Premissas

- Produção: 1.000 unidades (por exemplo, sacas).
- Preço: R$ 120,00 por unidade.
- Custo variável: R$ 75,00 por unidade.
- Custos fixos: R$ 20.000,00.

## Resultado calculado

| Cenário | Receita (R$) | Custo total (R$) | Resultado (R$) | Diferença para base (R$) |
|---|---:|---:|---:|---:|
| Base | 120.000,00 | 95.000,00 | 25.000,00 | 0,00 |
| Preço menor | 102.000,00 | 95.000,00 | 7.000,00 | -18.000,00 |
| Custos maiores | 120.000,00 | 106.250,00 | 13.750,00 | -11.250,00 |
| Choque combinado | 81.600,00 | 90.000,00 | -8.400,00 | -33.400,00 |
| Cenário favorável | 145.200,00 | 98.375,00 | 46.825,00 | +21.825,00 |

Os choques são hipóteses didáticas. Veja [as variações percentuais e a metodologia](scenarios.md). No cenário base, o preço de equilíbrio é R$ 95,00/unidade, e a margem operacional é aproximadamente 20,83%. Não equivale necessariamente ao lucro líquido.

## Reprodução independente

Com Python 3.10+ e o código-fonte do projeto:

```bash
git clone https://github.com/ViniciusNCorazza/agrofinbr.git
cd agrofinbr
python -m pip install .
agrofinbr stress 1000 120 75 20000
agrofinbr stress 1000 120 75 20000 --html > cenarios.html
```

Abra `cenarios.html` localmente para consultar o gráfico e as premissas. Experimente alterar um único parâmetro e conferir manualmente os resultados. Para cenários personalizados, consulte a API Python descrita na metodologia.

## Como ajudar a melhorar

Se você trabalha com ensino, análise agrofinanceira ou desenvolvimento de software, convidamos você a testar o exemplo e relatar o que funcionou ou o que faltou. [Envie feedback](https://github.com/ViniciusNCorazza/agrofinbr/issues/new/choose) com dados fictícios, sem anexar planilhas reais, credenciais, informações bancárias ou dados pessoais. Críticas e sugestões de melhoria são bem-vindas.

A biblioteca é experimental; não substitui avaliação profissional. Não há promessa de desempenho comercial ou financeiro.
