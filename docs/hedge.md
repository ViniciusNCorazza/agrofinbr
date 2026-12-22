# Proteção de preços agropecuários

Modelo experimental de resultados terminais em reais. Não é recomendação,
cotação, avaliação de adequação, cálculo de margem oficial, previsão ou
garantia de lucro. Não envia ordens nem consulta corretoras. Compare
alternativas separadas de futuro e opção comprada.

## Instrumentos e escopo

| Contrato B3 | Unidade por contrato | Moeda | Tratamento |
|---|---:|---|---|
| BGI boi gordo | 330 arrobas de carcaça | BRL/@ | Simulador |
| CCM milho | 450 sacas de 60 kg | BRL/saca | Simulador |
| SOY soja FOB Santos | 34 toneladas | USD/t | Educacional, não calculado |
| SJC mini soja | 450 sacas de 60 kg | USD/saca | Educacional, não calculado |
| ICF café arábica | 100 sacas de 60 kg | USD/saca | Educacional, entrega física no vencimento |

Fontes oficiais consultadas em 08/12/2026: [BGI](https://www.b3.com.br/pt_br/produtos-e-servicos/negociacao/commodities/ficha-do-produto-8AA8D0CC9D71B1D8019D78950B2F5D64.htm),
[CCM](https://www.b3.com.br/pt_br/produtos-e-servicos/negociacao/commodities/ficha-do-produto-8AA8D0CC9D71B1D8019D78950BC35DE2.htm),
[SOY](https://www.b3.com.br/pt_br/produtos-e-servicos/negociacao/commodities/ficha-do-produto-8AA8D0CC9DBDCB54019DC0DEE55D520D.htm),
[SJC](https://www.b3.com.br/pt_br/produtos-e-servicos/negociacao/commodities/ficha-do-produto-8AA8D0CC95C8AC5601961606A59A4AD3.htm),
[ICF](https://www.b3.com.br/pt_br/produtos-e-servicos/negociacao/commodities/ficha-do-produto-8AA8D0CD9D71B9A3019D787AB50D4B69.htm),
[opções BGI](https://www.b3.com.br/pt_br/produtos-e-servicos/negociacao/commodities/ficha-do-produto-8AE490C99D724062019D78B32C6504F4.htm),
[opções CCM](https://b3.com.br/pt_br/produtos-e-servicos/negociacao/commodities/ficha-do-produto-8AA8D0CC95C8AC560196116132DF7F74.htm).
Confirme disponibilidade de séries, vencimento, liquidez e especificações
com o intermediário. Não presumimos opções de todos os produtos.
A soja em dólar e o café com entrega física requerem modelos adicionais,
não conversão por câmbio constante. 
## Método

Use exposição física líquida ainda não contratada/protegida, na mesma unidade
do contrato. Para boi, animais esperados para venda × peso vivo em kg ×
rendimento percentual / 1500; para milho, sacas vendáveis ou compráveis.
Contratos inteiros = piso(volume conservador × percentual / 100 / lote).
Volume protegido H = contratos × lote. O volume conservador não é
estimado pela ferramenta. Sinal d = +1 para vendedor, -1 para comprador.
Se Q é volume físico realizado e B a base local (físico menos referência),
P = preço futuro final F + B. Seja N o resultado das demais receitas
menos demais custos (sem o valor da exposição física e hedge).

- Sem hedge = N + d × Q × P.
- Futuro = sem hedge + d × H × (Fentrada − F) − taxas por contrato × contratos.
- Opção comprada = sem hedge + H × máximo(0, d × (K − F)) − H × prêmio − taxas.
- Preço efetivo = P + d × ajuste líquido/Q; indefinido se Q = 0.
- Prêmio-limite condicionado ao alvo = (sem hedge + payoff bruto − taxas − alvo)/H.
  Ausente se H = 0 ou se o alvo é inalcançável mesmo com prêmio zero.
- Estresse de caixa = garantia informada + movimento adverso × H + taxas do futuro.
  Garantia não é custo do resultado; não equivale à margem oficial nem perda máxima.

Todas as entradas aceitam até duas casas decimais e valores absolutos de
até 1 bilhão. A API usa Decimal e o navegador inteiros BigInt para
produtos e somas; apresentação, razões e gráfico usam número aproximado.
O gráfico varia apenas a referência final com base, quantidade e custos
fixos. Não estima probabilidade, preço justo de opção, volatilidade,
gregas, impostos, custo de oportunidade, ajustes diários reais ou
restrições de liquidez. A opção é modelada no encerramento econômico;
exercício, série, vencimento e possíveis futuros resultantes precisam
ser confirmados. O uso de preço final negativo não é suportado.

Exemplo BGI: Q=1800, volume conservador=1800, cobertura=100%, H=1650
(5 contratos); futuro inicial R$300, final R$250, base -R$10, demais
custos R$450.000, strike R$290, prêmio R$8, taxas R$20 por contrato.
Resultado sem hedge -R$18.000, futuro R$64.400, put R$34.700.
Garantia hipotética R$3000/contrato e movimento adverso de R$40/@
produzem estresse de caixa R$81.100. Valores fictícios.

## Transferência de futuro vendido ao caixa

Em um cenário vendedor com posição positiva dentro do volume realizado e
preços positivos, use **Baixar futuro vendido**. O arquivo local traz
`["agrofinbr-short-v1", instrumento, volumeRealizado, preçoFísico, contratos, entrada, saída, taxa]`.
Use [Conciliar vendas](projeto.html#conciliar) em Projeto. O volume realizado
no cenário de proteção precisa ser exatamente o que resta sem preço fixado.
Selecione o mesmo produto, marque o futuro e confira o arquivo. A confirmação
preenche o preço físico da parcela livre e os quatro campos do futuro.
O mês de liquidação e os eventuais ajustes anteriores são declarados na
conciliação. Confira o [exemplo com ajustes](project.md#cálculo-e-limites).

Não são transferidos o resultado total da estratégia, os outros custos,
o alvo, a garantia, a opção ou as hipóteses de estresse. O arquivo de até
1 KiB é uma hipótese local, sem autenticação. Alterar as premissas exige
recalcular antes de gerar novo arquivo.

## Comercialização

Consultar [participantes B3](https://sistemaswebb3-listados.b3.com.br/participantsPage/)
e [registro CVM](https://www.gov.br/cvm/pt-br/assuntos/regulados/consultas-por-participante/corretoras-e-distribuidoras).
Não há ranking ou recomendação de corretora. Solicite cotação, garantias,
spread, vencimentos, exercício, taxas e procedimentos à mesa habilitada.
Compare com contrato físico e cooperativas/tradings/frigoríficos.
Não trate hedge como cobertura de quebra de produção, doença, mortalidade,
qualidade ou inadimplência. Revise volumes já comprometidos e cenários de
produção baixa, base adversa, preço alto e falta de liquidez.

## Pesquisa de aplicativos e prioridades

[Aegro](https://aegro.com.br/solucoes/gestao-rural/) oferece comparação
orçado/realizado, custos por talhão e integração estoque-financeiro;
[contratos de venda](https://aegro.com.br/suporte/financeiro/controle-e-acompanhamento-de-contratos-de-venda/)
acompanham entregas e valores. [JetBov](https://jetbov.com/lp-custos/)
integra custos por arroba, pesagens e simulação de venda de lotes.
[Grão Direto](https://www.graodireto.com.br/) divulga cotações e organiza
comercialização de grãos; [OpçõesBR](https://opcoesbr.com.br/hedge)
tem simulador de hedge, portanto não afirmar exclusividade da ideia.
São descrições dos fornecedores, não testes independentes.

Priorizar: posição física livre e comprometida, comparações orçado/realizado,
custo por unidade, exposição por mês, simulação de preços e margens,
integração explícita ao caixa, exportação local e experiência móvel.
Não reproduzir ERP, marketplace, coleta automática de preços, negociação
real ou estratégia complexa antes de validar demanda e licenças.
A página hedge.html é a primeira etapa; a integração automática com
orçamentos e o módulo cambial permanecem pendentes. A validação
profissional e testes com produtores/mesas de commodities são necessários.
